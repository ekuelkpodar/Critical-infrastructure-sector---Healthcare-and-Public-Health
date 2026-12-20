"""Load reference content and committed data snapshots into the database (idempotent).

Reference content (YAML under data/seeds) is the source of truth for encyclopedia-style records, so those
tables are rebuilt on every run. Statistical dataset versions are append-only: a version that is already
loaded is skipped, and nothing is ever overwritten. User-owned tables are never touched.
"""
from __future__ import annotations

import logging
from datetime import date
from pathlib import Path
from typing import Any

import yaml
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from atlas_ingestion.core import Snapshot, load_snapshot
from atlas_ingestion.regions import CENSUS_REGIONS, STATE_FIPS
from atlas_kg.build import build_graph
from sector_core import models as m
from sector_core.registry import CONTENT_TYPES
from sector_core.sectors import SECTOR_CONFIGS, SECTORS
from sector_core.settings import get_settings

log = logging.getLogger("atlas.seed")


def _date(v: Any) -> date | None:
    if isinstance(v, date):
        return v
    if isinstance(v, str) and len(v) >= 10:
        try:
            return date.fromisoformat(v[:10])
        except ValueError:
            return None
    return None


def _s(v: Any) -> str | None:
    return None if v is None else str(v)


def _upsert(session: Session, model: type, slug: str, **values: Any):
    obj = session.scalar(select(model).where(model.slug == slug))
    if obj is None:
        obj = model(slug=slug, **values)
        session.add(obj)
    else:
        for k, v in values.items():
            setattr(obj, k, v)
    return obj


def seed_core(session: Session) -> None:
    cfg = SECTOR_CONFIGS[get_settings().sector]
    for i, (slug, name, srma) in enumerate(SECTORS, start=1):
        primary = slug == cfg.slug
        _upsert(session, m.Sector, slug, number=i, name=name, srma=srma, is_primary=primary,
                description=cfg.description if primary else None, source_refs=["cisa-sectors"])

    def region(code: str, **v: Any) -> None:
        r = session.scalar(select(m.GeographicRegion).where(m.GeographicRegion.code == code))
        if r is None:
            session.add(m.GeographicRegion(code=code, **v))
    region("US", abbrev="US", name="United States", level="nation")
    for r in CENSUS_REGIONS:
        region(f"R-{r}", name=f"{r} (Census region)", level="region", parent_code="US")
    for fips, (ab, name, reg) in STATE_FIPS.items():
        region(fips, abbrev=ab, name=name, level="state", parent_code="US", census_region=reg)
    session.flush()


def seed_registry(session: Session, extra_sources: list[dict] | None = None) -> None:
    data = yaml.safe_load((get_settings().seeds_dir / "sources.yaml").read_text())
    for s in data["sources"] + (extra_sources or []):
        s = dict(s)
        _upsert(session, m.Source, s.pop("slug"), **{k: s.get(k) for k in ("name", "publisher", "url", "license", "access_method", "notes")})
    session.flush()
    src = {s.slug: s.id for s in session.scalars(select(m.Source))}
    for d in data["datasets"]:
        d = dict(d)
        _upsert(session, m.Dataset, d.pop("slug"), source_id=src[d.pop("source")], **d)
    for mt in data["metrics"]:
        mt = dict(mt)
        _upsert(session, m.Metric, mt.pop("slug"), **mt)
    session.flush()


def _load_content_file(session: Session, path: Path, sector_id: int, report: dict) -> list[dict]:
    doc = yaml.safe_load(path.read_text())
    ct = CONTENT_TYPES[doc["table"]]
    seen: set[str] = set()
    for item in doc.get("items") or []:
        item = dict(item)
        slug = item["slug"]
        if slug in seen:
            report["warnings"].append(f"{path.name}: duplicate slug {slug} skipped")
            continue
        seen.add(slug)
        values: dict[str, Any] = dict(
            sector_id=sector_id, name=item["name"], category=item.get("category"), summary=item.get("summary"),
            details=item.get("details") or {}, source_refs=item.get("sources") or [], related=item.get("related") or [],
            last_verified=_date(item.get("last_verified")), status="published",
            classification=item.get("classification", "synthetic" if ct.table == "simulation_models" else "public_educational"),
            extra={k: item[k] for k in ct.extras if item.get(k) is not None} | (item.get("extra") or {}),
        )
        for col in ct.columns:
            v = item.get(col)
            if col in ("publication_date", "revision_date", "effective_date", "date"):
                v = _s(v)
            if col == "icd10_codes" and v is None:
                v = []
            if v is not None or col not in ("module", "level"):
                values[col] = v
        if ct.table == "organizations":
            values["parent_slug"] = item.get("parent")
        obj = ct.model(slug=slug, **values)
        if ct.table == "regulatory_documents":
            obj.versions = [m.RegulatoryVersion(position=i, label=str(v.get("label")), date=_s(v.get("date")), change_summary=v.get("change_summary"))
                            for i, v in enumerate(item.get("versions") or [])]
        elif ct.table == "incidents":
            obj.lessons = [m.IncidentLesson(position=i, lesson=l["lesson"], kind=l.get("kind", "safety_lesson"), evidence_status=l.get("evidence_status", "verified"))
                           for i, l in enumerate(item.get("lessons") or [])]
        elif ct.table == "learning_courses":
            obj.modules = [m.LearningModule(position=i, slug=mod["slug"], title=mod["title"], body=mod.get("body") or [],
                                            key_terms=mod.get("key_terms") or [], see_also=mod.get("see_also") or [])
                           for i, mod in enumerate(item.get("modules") or [])]
            obj.quizzes = [m.Quiz(position=i, question=q["q"], options=q["options"], answer_index=int(q["answer"]), explanation=q.get("explain"))
                           for i, q in enumerate(item.get("quiz") or []) if 0 <= int(q["answer"]) < len(q["options"])]
        session.add(obj)
        session.flush()
        if ct.table == "industry_categories":
            for cw in item.get("crosswalk") or []:
                session.add(m.IndustryClassification(industry_category_id=obj.id, system=str(cw.get("system", "NAICS2022")), code=str(cw["code"]),
                                                     title=cw.get("title"), note=cw.get("note")))
        report["content"][ct.table] = report["content"].get(ct.table, 0) + 1
    return doc.get("sources") or []


def seed_content(session: Session, report: dict) -> None:
    settings = get_settings()
    sector = session.scalar(select(m.Sector).where(m.Sector.is_primary.is_(True)))
    files = sorted((settings.seeds_dir / "content").glob("*.yaml")) + sorted(settings.synthetic_dir.glob("*.content.yaml"))
    extra_sources: list[dict] = []
    for f in files:
        extra_sources.extend(yaml.safe_load(f.read_text()).get("sources") or [])
    seed_registry(session, extra_sources)

    # Reference tables are rebuilt from the files (children cascade through the ORM).
    session.execute(delete(m.KnowledgeGraphEdge))
    session.execute(delete(m.KnowledgeGraphNode))
    for model in (m.IndustryClassification, m.RegulatoryVersion, m.IncidentLesson, m.LearningModule, m.Quiz, m.IndustryRelationship, m.Industry, m.OntologyMapping):
        session.execute(delete(model))
    for ct in CONTENT_TYPES.values():
        session.execute(delete(ct.model))
    session.flush()
    for f in files:
        _load_content_file(session, f, sector.id, report)

    tax = settings.seeds_dir / "taxonomy.yaml"
    if tax.exists():
        doc = yaml.safe_load(tax.read_text())
        for ind in doc["industries"]:
            session.add(m.Industry(sector_id=sector.id, classification_system=doc.get("system", "NAICS2022"), code=str(ind["code"]), title=ind["title"],
                                   level=int(ind["level"]), parent_code=_s(ind.get("parent")), description=ind.get("description"),
                                   examples=ind.get("examples") or [], source_refs=["census-naics"]))
            report["content"]["industries"] = report["content"].get("industries", 0) + 1

    rel = settings.seeds_dir / "relationships.yaml"
    if rel.exists():
        doc = yaml.safe_load(rel.read_text())
        names = {s.slug: s.name for s in session.scalars(select(m.Sector))}
        home = sector.slug
        for cs in doc.get("cross_sector") or []:
            other = cs["sector"]
            if other not in names:
                report["warnings"].append(f"relationships.yaml: unknown sector {other}")
                continue
            profile = {k: cs.get(k) for k in ("direct_dependencies", "indirect_dependencies", "economic_significance", "shared_infrastructure",
                                              "resilience_considerations", "cooperation_opportunities", "public_research")}
            for i, fl in enumerate(cs.get("flows") or []):
                inbound = fl.get("direction") in ("to_sector", "to_healthcare")
                a, b = (other, home) if inbound else (home, other)
                session.add(m.IndustryRelationship(
                    kind="cross_sector", from_key=f"sector:{a}", from_label=names[a], to_key=f"sector:{b}", to_label=names[b],
                    rel_type="SUPPLIES_CATEGORY", exchanged=fl.get("exchanged"), description=fl.get("description"),
                    confidence=cs.get("confidence", "medium"), evidence_status=cs.get("evidence_status", "widely_accepted"),
                    source_refs=cs.get("sources") or [], details={"sector": other, "declared_type": fl.get("type"), "profile": profile if i == 0 else None},
                    status="published", classification="public_educational"))
        sc = doc.get("supply_chain") or {}
        labels = {n["key"]: n for n in sc.get("nodes") or []}
        for n in sc.get("nodes") or []:
            session.add(m.IndustryRelationship(kind="supply_chain_node", from_key=n["key"], from_label=n["label"], to_key="", to_label="",
                                               description=n.get("description"), details={"layer": n["layer"]}, status="published", classification="public_educational"))
        for ln in sc.get("links") or []:
            if ln["from"] not in labels or ln["to"] not in labels:
                report["warnings"].append(f"relationships.yaml: link {ln['from']} -> {ln['to']} has an unknown endpoint")
                continue
            session.add(m.IndustryRelationship(
                kind="supply_chain", from_key=ln["from"], from_label=labels[ln["from"]]["label"], to_key=ln["to"], to_label=labels[ln["to"]]["label"],
                exchanged=ln.get("exchanged"), description=ln.get("description"), confidence=ln.get("confidence", "medium"),
                evidence_status=ln.get("evidence_status", "widely_accepted"), source_refs=ln.get("sources") or [],
                details={"from_layer": labels[ln["from"]]["layer"], "to_layer": labels[ln["to"]]["layer"]}, status="published", classification="public_educational"))
        for st in sc.get("strategies") or []:
            session.add(m.GuidanceTopic(sector_id=sector.id, slug=f"sc-{st['slug']}", name=st["name"], category="Supply chain strategy", module="resilience",
                                        summary=st.get("summary"), details=st.get("details") or {}, source_refs=st.get("sources") or ["applied-insight-editorial"],
                                        related=[], status="published", classification="public_educational"))
    session.flush()

    known = {s.slug for s in session.scalars(select(m.Source))}
    for ct in CONTENT_TYPES.values():
        for rec in session.scalars(select(ct.model)):
            bad = [s for s in (rec.source_refs or []) if s not in known]
            if bad:
                report["warnings"].append(f"{ct.table}/{rec.slug}: unknown source slugs {bad} removed")
                rec.source_refs = [s for s in rec.source_refs if s in known]
            if not rec.source_refs:
                report["warnings"].append(f"{ct.table}/{rec.slug}: no source reference")


def seed_statistics(session: Session, report: dict) -> None:
    settings = get_settings()
    manual = settings.seeds_dir / "manual_observations.yaml"
    snaps: list[tuple[Snapshot, Path | None]] = []
    if manual.exists():
        for doc in yaml.safe_load(manual.read_text()):
            snaps.append((Snapshot(adapter="manual", **doc), manual))
    for p in sorted((settings.seeds_dir / "snapshots").glob("*/*.json")):
        snaps.append((Snapshot.read(p), p))
    dig_snaps: list[Snapshot] = []
    for snap, path in snaps:
        if snap.adapter == "openalex":
            n = apply_openalex(session, snap)
            report["statistics"][f"openalex:{snap.version_label}"] = n
        elif snap.adapter == "dig":
            dig_snaps.append(snap)
        if snap.adapter in ("openalex", "dig") and not snap.records:
            _ensure_version(session, snap, path)
            continue
        v = load_snapshot(session, snap, publish=True, snapshot_path=path)
        report["statistics"][f"{snap.dataset}:{snap.version_label}"] = "already loaded" if v is None else v.row_count
        if v is not None and v.quality_report.get("rows_rejected"):
            report["warnings"].append(f"{snap.dataset}: {v.quality_report['rows_rejected']} rows rejected {v.quality_report['rejections']}")
    report["ontology_mappings"] = apply_mondo_mappings(session, dig_snaps[-1] if dig_snaps else None, report)


def _ensure_version(session: Session, snap: Snapshot, path: Path | None) -> None:
    ds = session.scalar(select(m.Dataset).where(m.Dataset.slug == snap.dataset))
    if ds is None:
        return
    exists = session.scalar(select(m.DatasetVersion).where(m.DatasetVersion.dataset_id == ds.id, m.DatasetVersion.version_label == snap.version_label))
    if exists is None:
        root = get_settings().seeds_dir.parent.parent
        n = len(snap.extra.get("works") or snap.extra.get("sssom_rows") or [])
        session.add(m.DatasetVersion(dataset_id=ds.id, version_label=snap.version_label, retrieved_at=snap.retrieved_at, verified_at=snap.retrieved_at,
                                     source_url="\n".join(snap.source_urls), row_count=n, quality_report={"notes": snap.notes},
                                     snapshot_path=str(path.relative_to(root)) if path else None, status="published", classification="public_educational"))


def apply_openalex(session: Session, snap: Snapshot) -> int:
    n = 0
    for w in snap.extra.get("works") or []:
        if session.scalar(select(m.ResearchPublication).where(m.ResearchPublication.openalex_id == w["openalex_id"])) is None:
            session.add(m.ResearchPublication(**w, retrieved_at=snap.retrieved_at, status="published", classification="public_educational"))
            n += 1
    return n


def apply_mondo_mappings(session: Session, snap: Snapshot | None, report: dict) -> dict:
    """Load reviewed MONDO mappings and attach evidence from the Disease Intelligence Graph snapshot.

    A mapping is published only when (1) an editor marked it `reviewed`, (2) its subject exists, and (3) the
    MONDO identifier and label were verified against the ontology release recorded in the snapshot (not obsolete,
    label matches). Anything else is stored as `validated` and never reaches a public query.
    """
    path = get_settings().seeds_dir / "integrations" / "mondo_mappings.yaml"
    if not path.exists():
        return {"loaded": 0}
    doc = yaml.safe_load(path.read_text())
    ols = (snap.extra.get("ols") if snap else None) or {}
    rows = (snap.extra.get("sssom_rows") if snap else None) or []
    by_object: dict[str, list[dict]] = {}
    for r in rows:
        by_object.setdefault(r["object_id"], []).append(r)
    labels = {f"condition:{c.slug}": c for c in session.scalars(select(m.Condition))}
    counts = {"loaded": 0, "published": 0, "withheld": 0}
    for mp in doc.get("mappings") or []:
        subj = mp["subject"]
        cond = labels.get(subj)
        if cond is None:
            report["warnings"].append(f"mondo_mappings.yaml: unknown subject {subj}")
            continue
        term = ols.get(mp["object_id"]) or {}
        verified = bool(term) and not term.get("obsolete") and term.get("label", "").strip().lower() == str(mp["object_label"]).strip().lower()
        codes = set(cond.icd10_codes or [])
        support = [r for r in by_object.get(mp["object_id"], []) if r["subject_id"].split(":", 1)[-1] in codes]
        publish = mp.get("review_status") == "reviewed" and verified
        if mp.get("review_status") == "reviewed" and not verified:
            report["warnings"].append(f"mondo mapping {subj} -> {mp['object_id']}: label/obsolescence not verified against the ontology snapshot; withheld")
        session.add(m.OntologyMapping(
            subject_key=subj, subject_label=cond.name, predicate_id=mp["predicate_id"], object_id=mp["object_id"],
            object_label=mp["object_label"], object_source="MONDO", object_source_version=(snap.extra.get("mondo_version") if snap else None),
            mapping_justification=mp.get("mapping_justification", "semapv:ManualMappingCuration"), review_status=mp.get("review_status", "proposed"),
            reviewer=mp.get("reviewer"), review_date=_date(mp.get("review_date")), label_verified=verified, comment=mp.get("comment"),
            evidence={"dig_sssom_rows": support, "dig_commit": snap.extra.get("commit") if snap else None,
                      "dig_mapping_set": snap.extra.get("mapping_set_id") if snap else None,
                      "ols_label": term.get("label"), "ols_obsolete": term.get("obsolete"), "ols_iri": term.get("iri"),
                      "icd10_basis": sorted(codes)},
            status="published" if publish else "validated", classification="public_educational"))
        counts["loaded"] += 1
        counts["published" if publish else "withheld"] += 1
    session.flush()
    return counts


def run_seed(session: Session) -> dict:
    report: dict = {"content": {}, "statistics": {}, "warnings": []}
    seed_core(session)
    seed_content(session, report)
    seed_statistics(session, report)
    kg = build_graph(session)
    report["graph"] = {"nodes": kg["nodes"], "edges": kg["edges"], "dangling_references": len(kg["dangling"])}
    report["warnings"].extend(f"graph: dropped {d}" for d in kg["dangling"])
    session.add(m.AuditLog(action="seed.run", detail={k: report[k] for k in ("content", "graph")}))
    return report
