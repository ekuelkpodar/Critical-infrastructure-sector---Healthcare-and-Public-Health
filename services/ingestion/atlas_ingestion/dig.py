"""Read-only research integration with the Disease Intelligence Graph (DIG) through reviewed MONDO mappings.

What it reads (never writes):
1. DIG's published SSSOM mapping set "ICD-10 three-character codes to MONDO" at a *pinned commit*, so the evidence
   behind every Atlas mapping is reproducible even when DIG moves on;
2. the current MONDO term record (label, obsolescence, release) for every MONDO class the Atlas maps to, from the
   EMBL-EBI Ontology Lookup Service.

The snapshot keeps only the SSSOM rows whose ICD-10 subject belongs to an Atlas condition, plus the term records.
Editorial mapping decisions live in data/seeds/integrations/mondo_mappings.yaml; the seed loader publishes a mapping
only when it is marked reviewed *and* its identifier and label check out against this snapshot.
"""
from __future__ import annotations

import csv
import io
from datetime import date
from pathlib import Path

import yaml

from sector_core.settings import get_settings

from .core import RateLimiter, Snapshot, http_client, request_with_retry

DIG_REPO = "ekuelkpodar/Disease-Intelligence-Graph"
DIG_COMMIT = "7c84e04c8787c301ec8c612f50967d9b7336d235"  # main on 2026-12-20; bump deliberately and re-review
SSSOM_PATH = "reports/mappings/icd10_mondo.sssom.tsv"
RAW = "https://raw.githubusercontent.com/{repo}/{commit}/{path}"
OLS_TERM = "https://www.ebi.ac.uk/ols4/api/ontologies/mondo/terms"
OLS_ONTOLOGY = "https://www.ebi.ac.uk/ols4/api/ontologies/mondo"
DIG_SITE = "https://diseaseintelligencegraph.com/#/disease/{curie}"


def parse_sssom(text: str) -> tuple[dict, list[dict]]:
    """Split an SSSOM TSV into its YAML metadata header and its rows (pure function; unit-tested)."""
    header_lines = [ln[1:] for ln in text.splitlines() if ln.startswith("#")]
    meta = yaml.safe_load("\n".join(header_lines)) or {}
    body = "\n".join(ln for ln in text.splitlines() if not ln.startswith("#"))
    rows = [dict(r) for r in csv.DictReader(io.StringIO(body), delimiter="\t")]
    return meta, rows


def condition_codes(content_dir: Path) -> set[str]:
    doc = yaml.safe_load((content_dir / "conditions.yaml").read_text())
    return {str(c).strip() for item in doc.get("items") or [] for c in item.get("icd10_codes") or []}


def mapped_objects(mappings_path: Path) -> set[str]:
    if not mappings_path.exists():
        return set()
    return {m["object_id"] for m in (yaml.safe_load(mappings_path.read_text()) or {}).get("mappings") or []}


def ols_term(client, curie: str) -> dict:
    r = request_with_retry(client, "GET", OLS_TERM, params={"obo_id": curie}, retries=3)
    terms = (r.json().get("_embedded") or {}).get("terms") or []
    defining = [t for t in terms if t.get("is_defining_ontology")] or terms
    if not defining:
        return {"found": False}
    t = defining[0]
    return {"found": True, "label": t.get("label"), "obsolete": bool(t.get("is_obsolete")), "iri": t.get("iri"),
            "definition": (t.get("description") or [None])[0]}


def fetch() -> Snapshot:
    settings = get_settings()
    url = RAW.format(repo=DIG_REPO, commit=DIG_COMMIT, path=SSSOM_PATH)
    snap = Snapshot(dataset="dig-mondo-mappings", adapter="dig", version_label=date.today().isoformat(), retrieved_at=date.today(),
                    source_urls=[url, OLS_ONTOLOGY])
    codes = condition_codes(settings.seeds_dir / "content")
    objects = mapped_objects(settings.seeds_dir / "integrations" / "mondo_mappings.yaml")
    limiter = RateLimiter(4)
    with http_client(60) as client:
        text = request_with_retry(client, "GET", url).text
        meta, rows = parse_sssom(text)
        keep = [r for r in rows if r["subject_id"].split(":", 1)[-1] in codes]
        onto = request_with_retry(client, "GET", OLS_ONTOLOGY).json()
        terms: dict[str, dict] = {}
        for curie in sorted(objects | {r["object_id"] for r in keep}):
            limiter.wait()
            terms[curie] = ols_term(client, curie)
    snap.extra = {
        "dig_repo": DIG_REPO, "commit": DIG_COMMIT, "mapping_set_id": meta.get("mapping_set_id"), "mapping_date": str(meta.get("mapping_date")),
        "mapping_license": meta.get("license"), "mapping_comment": meta.get("comment"), "sssom_rows_total": len(rows), "sssom_rows": keep,
        "mondo_version": (onto.get("config") or {}).get("version"), "ols": terms, "dig_link_template": DIG_SITE,
    }
    snap.notes.append(f"Read {len(rows)} SSSOM rows from DIG at commit {DIG_COMMIT[:12]}; kept {len(keep)} whose ICD-10 subject is an Atlas condition code.")
    snap.notes.append(f"Verified {len(terms)} MONDO terms against OLS (MONDO release {snap.extra['mondo_version']}). Nothing is written to DIG.")
    return snap
