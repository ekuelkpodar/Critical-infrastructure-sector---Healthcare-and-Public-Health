"""BLS Public Data API v1 (keyless): health care employment (CES), medical care consumer prices (CPI) and hospital producer prices (PPI)."""
from __future__ import annotations

from datetime import date

from .core import ObservationRecord, Snapshot, http_client, request_with_retry

API = "https://api.bls.gov/publicAPI/v1/timeseries/data/"
# series id -> (metric, entity_key, label, unit, scale)
SERIES = {
    "CES6562000001": ("employment", "naics:621-623", "Health care (NAICS 621, 622 and 623)", "employees", 1000),
    "CES6562100001": ("employment", "naics:621", "Ambulatory health care services", "employees", 1000),
    "CES6562200001": ("employment", "naics:622", "Hospitals", "employees", 1000),
    "CES6562300001": ("employment", "naics:623", "Nursing and residential care facilities", "employees", 1000),
    "CUUR0000SAM": ("consumer-price-index", "cpi:medical-care", "Medical care (CPI-U, U.S. city average)", "index", 1),
    "CUUR0000SAM2": ("consumer-price-index", "cpi:medical-care-services", "Medical care services (CPI-U)", "index", 1),
    "CUUR0000SEMC01": ("consumer-price-index", "cpi:physicians-services", "Physicians' services (CPI-U)", "index", 1),
    "CUUR0000SEMD": ("consumer-price-index", "cpi:hospital-services", "Hospital and related services (CPI-U)", "index", 1),
    "CUUR0000SEMF01": ("consumer-price-index", "cpi:prescription-drugs", "Prescription drugs (CPI-U)", "index", 1),
    "CUUR0000SEME": ("consumer-price-index", "cpi:health-insurance", "Health insurance (CPI-U)", "index", 1),
    "CUUR0000SA0": ("consumer-price-index", "cpi:all-items", "All items (CPI-U, for comparison)", "index", 1),
    "PCU622---622---": ("producer-price-index", "naics:622", "Hospitals (PPI)", "index", 1),
    "PCU6211--6211--": ("producer-price-index", "naics:6211", "Offices of physicians (PPI)", "index", 1),
    "PCU6231--6231--": ("producer-price-index", "naics:6231", "Nursing care facilities (PPI)", "index", 1),
    "PCU6215--6215--": ("producer-price-index", "naics:6215", "Medical and diagnostic laboratories (PPI)", "index", 1),
}



def parse_bls(payload: dict) -> tuple[list[ObservationRecord], list[str]]:
    records: list[ObservationRecord] = []
    notes: list[str] = [str(x) for x in payload.get("message", [])]
    for series in payload.get("Results", {}).get("series", []):
        sid = series["seriesID"]
        if sid not in SERIES:
            continue
        metric, key, label, unit, scale = SERIES[sid]
        if not series.get("data"):
            notes.append(f"{sid}: no data returned")
        for d in series.get("data", []):
            if not d["period"].startswith("M") or d["period"] == "M13":
                continue
            raw = d["value"].strip()
            codes = [f.get("code") for f in d.get("footnotes", []) if f and f.get("code")]
            texts = [f.get("text", "") for f in d.get("footnotes", []) if f and f.get("text")]
            missing = raw in ("", "-")
            is_ces = sid.startswith("CES")
            sa = "seasonally adjusted, all employees" if is_ces else "not seasonally adjusted"
            records.append(ObservationRecord(
                metric=metric, entity_type="industry", entity_key=key, entity_label=label, region_code="US",
                period=f"{d['year']}-{d['period'][1:]}", period_type="month", unit=unit,
                value=None if missing else float(raw) * scale,
                suppression_status="not_available" if missing else "none",
                quality_flag=("; ".join(texts)[:60] or None) if codes else None,
                coverage=f"BLS series {sid}, {sa}; index values as published (base period differs by series)",
                verification_status="verified"))
    return records, notes


def fetch(start_year: int | None = None, end_year: int | None = None) -> Snapshot:
    end_year = end_year or date.today().year
    start_year = start_year or end_year - 9  # API v1 returns at most ten years per request
    snap = Snapshot(dataset="bls-healthcare-series", adapter="bls", version_label=date.today().isoformat(), retrieved_at=date.today(),
                    source_urls=[API + sid for sid in SERIES])
    with http_client(60) as client:
        r = request_with_retry(client, "POST", API, json={"seriesid": list(SERIES), "startyear": str(start_year), "endyear": str(end_year)})
        payload = r.json()
    if payload.get("status") != "REQUEST_SUCCEEDED":
        raise RuntimeError(f"BLS API did not succeed: {payload.get('status')} {payload.get('message')}")
    snap.records, snap.notes = parse_bls(payload)
    snap.notes.append("Employment (CES) converted from thousands to persons. CPI and PPI index series are stored as published; their base periods differ, so compare changes, not levels, across series.")
    return snap
