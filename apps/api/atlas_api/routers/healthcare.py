"""Healthcare and Public Health endpoints: spending, hospitals, public health indicators, workforce, prices and the
read-only Disease Intelligence Graph integration. Every value comes from an ingested, published observation; missing
values stay missing (None) and are rendered as an em dash by the frontend."""
from __future__ import annotations

from collections import defaultdict

from fastapi import APIRouter, HTTPException
from sqlalchemy import select

from atlas_analytics import observations as obs
from sector_core import models as m
from sector_core.disclosure import public_filter

from ..deps import Db
from .public import _sources, public_mappings

router = APIRouter()

DIG_SITE = "https://diseaseintelligencegraph.com"


def _series(rows) -> list[dict]:
    return [{"period": o.period, "value": o.value, "suppression_status": o.suppression_status, "quality_flag": o.quality_flag} for o in rows]


def _latest_period(rows) -> str | None:
    periods = sorted({o.period for o in rows if o.value is not None})
    return periods[-1] if periods else None


def _provenance(db, rows) -> dict | None:
    return obs.provenance(rows[0]) if rows else None


# ----------------------------------------------------------------------------- spending (CMS NHE)
@router.get("/spending", tags=["healthcare"])
def spending(db: Db, year: str | None = None) -> dict:
    """National Health Expenditure Accounts: totals over time, by service and by payer for one year."""
    totals = obs.fetch(db, dataset="cms-nhe", metric="health-expenditure", entity_key="nhe:total", region="US")
    if not totals:
        return {"loaded": False, "message": "CMS National Health Expenditure data is not loaded."}
    year = year or _latest_period(totals)
    by_service = [o for o in obs.fetch(db, dataset="cms-nhe", metric="health-expenditure", region="US", period=year)]
    by_payer = [o for o in obs.fetch(db, dataset="cms-nhe", metric="health-expenditure-by-payer", region="US", period=year)
                if o.entity_key.startswith("nhe:total|")]
    regions = obs.region_names(db)
    return {
        "loaded": True, "year": year, "years": sorted({o.period for o in totals}),
        "total": _series(totals),
        "per_capita": _series(obs.fetch(db, dataset="cms-nhe", metric="nhe-per-capita", region="US")),
        "share_of_gdp": _series(obs.fetch(db, dataset="cms-nhe", metric="nhe-share-of-gdp", region="US")),
        "by_service": [{"key": o.entity_key, "label": o.entity_label, "value": o.value} for o in by_service if o.entity_key != "nhe:total"],
        "by_payer": [{"key": o.entity_key.split("|", 1)[1], "label": o.entity_label, "value": o.value} for o in by_payer],
        "headline": obs.full(next(o for o in totals if o.period == year), regions) if any(o.period == year for o in totals) else None,
        "provenance": _provenance(db, totals),
        "notes": ["Values are nominal U.S. dollars, not adjusted for inflation.",
                  "NHE service categories are CMS definitions; 'hospital care' includes hospital-based professional services billed by the hospital."],
    }


@router.get("/spending/service/{key}", tags=["healthcare"])
def spending_service(key: str, db: Db) -> dict:
    """One NHE service category over time, split by payer."""
    ek = key if ":" in key else f"service:{key}"
    total = obs.fetch(db, dataset="cms-nhe", metric="health-expenditure", entity_key=ek, region="US")
    if not total:
        raise HTTPException(404, "Unknown or unloaded service category")
    payer_rows = [o for o in obs.fetch(db, dataset="cms-nhe", metric="health-expenditure-by-payer", region="US") if o.entity_key.startswith(f"{ek}|")]
    payers: dict[str, dict] = {}
    for o in payer_rows:
        p = o.entity_key.split("|", 1)[1]
        payers.setdefault(p, {"key": p, "label": o.entity_label, "series": []})["series"].append({"period": o.period, "value": o.value})
    return {"key": ek, "label": total[0].entity_label, "series": _series(total), "payers": list(payers.values()), "provenance": _provenance(db, total)}


# ----------------------------------------------------------------------------- hospitals (CMS Care Compare, aggregated)
@router.get("/hospitals/stats", tags=["healthcare"])
def hospital_stats(db: Db) -> dict:
    rows = obs.fetch(db, dataset="cms-hospitals-by-state", metric="hospitals-listed")
    if not rows:
        return {"loaded": False, "message": "The CMS hospital directory aggregate is not loaded."}
    period = _latest_period(rows)
    regions = obs.region_names(db)
    us = [o for o in rows if o.region_code == "US" and o.period == period]
    states = [o for o in rows if o.region_code != "US" and o.period == period and o.entity_key == "hosp:all"]
    ed = {o.region_code: o.value for o in obs.fetch(db, dataset="cms-hospitals-by-state", metric="hospitals-with-emergency-services",
                                                     entity_key="hosp:all", period=period)}
    return {
        "loaded": True, "period": period,
        "by_type": [{"key": o.entity_key, "label": o.entity_label, "value": o.value} for o in us if o.entity_key.startswith("hosp-type:")],
        "by_ownership": [{"key": o.entity_key, "label": o.entity_label, "value": o.value} for o in us if o.entity_key.startswith("own:")],
        "total": next((obs.full(o, regions) for o in us if o.entity_key == "hosp:all"), None),
        "states": sorted([{"code": o.region_code, "name": regions[o.region_code].name if o.region_code in regions else o.region_code,
                           "hospitals": o.value, "emergency_services": ed.get(o.region_code), "suppression_status": o.suppression_status}
                          for o in states], key=lambda r: r["name"]),
        "provenance": _provenance(db, rows),
        "notes": ["Counts are hospitals listed in the CMS Hospital General Information file on the release date, aggregated to state. "
                  "Facility rows are not stored or served.",
                  "Listing on Care Compare is not the same as licensure; some federal and specialty hospitals are not listed.",
                  "State cells of 1 or 2 hospitals in a breakdown are suppressed by the Atlas; the U.S. total includes territories."],
    }


# ----------------------------------------------------------------------------- public health (CDC BRFSS)
@router.get("/public-health/indicators", tags=["healthcare"])
def public_health_indicators(db: Db, indicator: str | None = None, year: str | None = None) -> dict:
    rows = obs.fetch(db, dataset="cdc-brfss-state-indicators", metric="brfss-prevalence")
    if not rows:
        return {"loaded": False, "message": "CDC BRFSS indicators are not loaded."}
    labels: dict[str, str] = {}
    latest_us: dict[str, m.StatisticalObservation] = {}
    for o in rows:
        labels[o.entity_key] = o.entity_label or o.entity_key
        if o.region_code == "US" and o.value is not None and (o.entity_key not in latest_us or o.period > latest_us[o.entity_key].period):
            latest_us[o.entity_key] = o
    conditions = {c.brfss_question: c for c in db.scalars(select(m.Condition).where(public_filter(m.Condition))) if c.brfss_question}
    indicators = [{"key": k, "label": labels[k], "latest_period": latest_us[k].period if k in latest_us else None,
                   "us_median": latest_us[k].value if k in latest_us else None,
                   "condition": ({"slug": conditions[k.split(":", 1)[1]].slug, "name": conditions[k.split(":", 1)[1]].name}
                                 if k.split(":", 1)[1] in conditions else None)} for k in sorted(labels, key=lambda x: labels[x])]
    indicator = indicator or (indicators[0]["key"] if indicators else None)
    sel = [o for o in rows if o.entity_key == indicator]
    year = year or _latest_period(sel)
    regions = obs.region_names(db)
    return {
        "loaded": True, "indicators": indicators, "indicator": indicator, "year": year,
        "years": sorted({o.period for o in sel}),
        "us_trend": _series([o for o in sel if o.region_code == "US"]),
        "states": sorted([{"code": o.region_code, "name": regions[o.region_code].name if o.region_code in regions else o.region_code,
                           "value": o.value, "quality_flag": o.quality_flag, "suppression_status": o.suppression_status}
                          for o in sel if o.period == year and o.region_code != "US"], key=lambda r: r["name"]),
        "provenance": _provenance(db, sel or rows),
        "notes": ["BRFSS is a telephone survey of adults; values are CDC's weighted state prevalence estimates (crude, percent).",
                  "The 'U.S.' figure is the median of participating states and territories as published by CDC, not a national estimate.",
                  "Methods changed in 2011; questions and response definitions change between years, so check comparability before trending."],
    }


# ----------------------------------------------------------------------------- workforce and prices (BLS, CBP)
@router.get("/workforce", tags=["healthcare"])
def workforce(db: Db) -> dict:
    ces = obs.fetch(db, dataset="bls-healthcare-series", metric="employment", region="US")
    series: dict[str, dict] = {}
    for o in ces:
        series.setdefault(o.entity_key, {"key": o.entity_key, "label": o.entity_label, "series": []})["series"].append({"period": o.period, "value": o.value})
    cbp = obs.fetch(db, dataset="census-cbp-healthcare", region="US")
    cbp_year = _latest_period(cbp)
    table: dict[str, dict] = defaultdict(dict)
    for o in cbp:
        if o.period == cbp_year:
            table[o.entity_key].update({"key": o.entity_key, "label": o.entity_label, o.metric.slug: o.value})
    return {"monthly": list(series.values()), "monthly_provenance": _provenance(db, ces),
            "annual_year": cbp_year, "annual": sorted(table.values(), key=lambda r: r["key"]), "annual_provenance": _provenance(db, cbp),
            "notes": ["Monthly employment is the BLS Current Employment Statistics survey (seasonally adjusted, thousands of jobs).",
                      "Annual counts are Census County Business Patterns (mid-March employment, private establishments). The two programs are kept separate."]}


@router.get("/prices", tags=["healthcare"])
def prices(db: Db) -> dict:
    out = {}
    for metric in ("consumer-price-index", "producer-price-index"):
        rows = obs.fetch(db, dataset="bls-healthcare-series", metric=metric, region="US")
        groups: dict[str, dict] = {}
        for o in rows:
            groups.setdefault(o.entity_key, {"key": o.entity_key, "label": o.entity_label, "series": []})["series"].append({"period": o.period, "value": o.value})
        out[metric] = {"series": list(groups.values()), "provenance": _provenance(db, rows)}
    out["notes"] = ["Index levels are not prices. Base periods differ by series, so compare changes over time, not levels across series."]
    return out


# ----------------------------------------------------------------------------- Disease Intelligence Graph (read-only)
@router.get("/disease-intelligence", tags=["research integration"])
def disease_intelligence(db: Db, mondo: str | None = None) -> dict:
    """Reviewed condition-to-MONDO mappings and the provenance of the Disease Intelligence Graph snapshot they were checked against."""
    mappings = public_mappings(db)
    if mondo:
        curie = mondo.replace("_", ":")
        mappings = [x for x in mappings if x["object_id"] == curie]
    ds = db.scalar(select(m.Dataset).where(m.Dataset.slug == "dig-mondo-mappings"))
    version = None
    if ds:
        pub = [v for v in ds.versions if v.status == "published"]
        if pub:
            v = pub[-1]
            q = v.quality_report or {}
            ev = (public_mappings(db) or [{}])[0]
            version = {"label": v.version_label, "retrieved_at": v.retrieved_at.isoformat(),
                       "source_urls": [u for u in (v.source_url or "").split("\n") if u],
                       "dig_commit": q.get("commit") or (ev.get("evidence") or {}).get("dig_commit"),
                       "mondo_version": q.get("mondo_version") or ev.get("object_source_version"),
                       "mapping_set_id": q.get("mapping_set_id") or (ev.get("evidence") or {}).get("dig_mapping_set")}
    conditions = list(db.scalars(select(m.Condition).where(public_filter(m.Condition)).order_by(m.Condition.name)))
    mapped = {x["subject_key"] for x in mappings} if not mondo else {x["subject_key"] for x in public_mappings(db)}
    pending = db.scalars(select(m.OntologyMapping).where(m.OntologyMapping.review_status != "reviewed")).all()
    return {
        "mappings": mappings,
        "conditions": [{"slug": c.slug, "name": c.name, "icd10_codes": c.icd10_codes or [], "mapped": f"condition:{c.slug}" in mapped} for c in conditions],
        "unreviewed_count": len(pending),
        "snapshot": version,
        "integration": {
            "mode": "read-only", "site": DIG_SITE, "link_template": f"{DIG_SITE}/#/disease/{{mondo_curie}}",
            "description": "The Atlas links each public health condition to one reviewed MONDO class. It reads Disease Intelligence Graph's published "
                           "ICD-10-to-MONDO SSSOM file at a pinned commit as supporting evidence and verifies every MONDO label against EBI OLS. "
                           "Nothing is written back to the Disease Intelligence Graph, and no patient-level or facility-level data crosses the link.",
            "review_policy": "A mapping is public only when review_status is 'reviewed', a named reviewer and date are recorded, and the MONDO label "
                             "and non-obsolete status were confirmed against the ontology release.",
        },
        "sources": _sources(db, ["disease-intelligence-graph", "mondo", "ebi-ols", "who-icd"]),
    }


@router.get("/conditions/{slug}/mappings", tags=["research integration"])
def condition_mappings(slug: str, db: Db) -> dict:
    return {"subject_key": f"condition:{slug}", "mappings": public_mappings(db, f"condition:{slug}")}
