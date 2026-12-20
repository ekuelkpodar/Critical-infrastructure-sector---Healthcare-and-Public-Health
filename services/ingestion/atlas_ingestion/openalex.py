"""OpenAlex works metadata for the Research Intelligence module."""
from __future__ import annotations

from datetime import date

from sector_core.settings import get_settings

from .core import RateLimiter, Snapshot, http_client, request_with_retry

API = "https://api.openalex.org/works"
QUERIES = {
    "Healthcare cybersecurity": "hospital cybersecurity ransomware",
    "Health information exchange": "health information exchange interoperability",
    "Electronic health records": "electronic health record adoption outcomes",
    "Hospital surge capacity": "hospital surge capacity disaster preparedness",
    "Medical supply chain": "medical supply chain drug shortages resilience",
    "Public health surveillance": "public health surveillance systems",
    "Health care spending": "national health expenditures health care spending",
    "Patient safety": "patient safety adverse events hospitals",
    "Disease ontologies": "disease ontology knowledge graph biomedical",
    "Critical infrastructure": "critical infrastructure interdependencies healthcare",
}
FIELDS = "id,doi,title,publication_year,cited_by_count,primary_location,authorships,open_access,topics,type"


def parse_work(w: dict, theme: str, query: str) -> dict | None:
    if not w.get("title") or not w.get("id"):
        return None
    loc = w.get("primary_location") or {}
    return {
        "openalex_id": w["id"].rsplit("/", 1)[-1], "doi": w.get("doi"), "title": w["title"], "year": w.get("publication_year"),
        "venue": ((loc.get("source") or {}).get("display_name")), "cited_by_count": w.get("cited_by_count"),
        "authors": [a["author"]["display_name"] for a in (w.get("authorships") or [])[:8] if a.get("author", {}).get("display_name")],
        "topics": [t["display_name"] for t in (w.get("topics") or [])[:3]],
        "is_open_access": (w.get("open_access") or {}).get("is_oa"),
        "url": w.get("doi") or w["id"], "theme": theme, "query": query,
    }


def fetch(per_query: int = 15) -> Snapshot:
    snap = Snapshot(dataset="openalex-healthcare-works", adapter="openalex", version_label=date.today().isoformat(),
                    retrieved_at=date.today(), source_urls=[API])
    key = get_settings().openalex_api_key
    limiter = RateLimiter(2)
    works: dict[str, dict] = {}
    with http_client(60) as client:
        for theme, q in QUERIES.items():
            limiter.wait()
            params = {"search": q, "per-page": per_query, "select": FIELDS, "sort": "cited_by_count:desc", "filter": "type:article|review|book-chapter,from_publication_date:2005-01-01"}
            if key:
                params["api_key"] = key
            try:
                data = request_with_retry(client, "GET", API, params=params, retries=2).json()
            except Exception as exc:  # budget exhausted or network issue: keep what we have, record the gap
                snap.notes.append(f"{theme}: request failed ({type(exc).__name__})")
                continue
            for w in data.get("results", []):
                rec = parse_work(w, theme, q)
                if rec and rec["openalex_id"] not in works:
                    works[rec["openalex_id"]] = rec
    snap.extra["works"] = list(works.values())
    snap.notes.append("Ranked by citation count within each fixed query; inclusion is automated and not an endorsement.")
    return snap
