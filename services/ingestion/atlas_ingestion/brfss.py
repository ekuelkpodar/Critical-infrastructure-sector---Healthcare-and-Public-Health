"""CDC Behavioral Risk Factor Surveillance System: state prevalence estimates for selected indicators.

Source: "BRFSS Prevalence Data (2011 to present)" on data.cdc.gov (Socrata dataset dttw-5yxu), keyless SoQL API.
Only crude prevalence, overall population (no demographic break-outs), state level. The row CDC labels "US" is
the *median* of participating states, DC and territories - not a national estimate - and is stored with that flag.
"""
from __future__ import annotations

from datetime import date

from .core import ObservationRecord, Snapshot, http_client, request_with_retry
from .regions import ABBREV_TO_FIPS

API = "https://data.cdc.gov/resource/dttw-5yxu.json"
LANDING = "https://data.cdc.gov/Behavioral-Risk-Factors/BRFSS-Prevalence-Data-2011-to-present-/dttw-5yxu"
# question id -> (response id counted, short label). Labels describe the share of adults with that response.
INDICATORS = {
    "_HLTHPL2": ("RESP234", "Adults without any health insurance"),
    "_HCVU654": ("RESP234", "Adults aged 18-64 without health care coverage"),
    "PERSDOC3": ("RESP054", "Adults without a personal health care provider"),
    "MEDCOST1": ("RESP046", "Adults who could not see a doctor because of cost (past 12 months)"),
    "CHECKUP1": ("RESP063", "Adults with a routine checkup within the past year"),
    "_RFHLTH": ("RESP062", "Adults reporting fair or poor health"),
    "DIABETE4": ("RESP046", "Adults ever told they have diabetes"),
    "CVDCRHD4": ("RESP046", "Adults ever told they have angina or coronary heart disease"),
    "CVDSTRK3": ("RESP046", "Adults ever told they had a stroke"),
    "CHCCOPD3": ("RESP046", "Adults ever told they have COPD"),
    "_CASTHM1": ("RESP046", "Adults who currently have asthma"),
    "CHCKDNY2": ("RESP046", "Adults ever told they have kidney disease"),
    "ADDEPEV3": ("RESP046", "Adults ever told they have a depressive disorder"),
    "_BMI5CAT": ("RESP039", "Adults with obesity (BMI 30 or higher)"),
    "_DRDXAR2": ("RESP046", "Adults ever told they have arthritis"),
    "_RFHYPE6": ("RESP046", "Adults ever told they have high blood pressure (odd years only)"),
    "_RFSMOK3": ("RESP046", "Adults who currently smoke cigarettes"),
    "_FLSHOT7": ("RESP046", "Adults aged 65+ with a flu shot in the past year"),
}


def parse_brfss(rows: list[dict]) -> list[ObservationRecord]:
    """Convert API rows into observation records (pure function; unit-tested)."""
    out: list[ObservationRecord] = []
    seen: set[tuple[str, str, str]] = set()
    for r in rows:
        qid = r.get("questionid")
        if qid not in INDICATORS or r.get("responseid") != INDICATORS[qid][0]:
            continue
        if r.get("break_out") not in (None, "Overall") or r.get("data_value_type") not in (None, "Crude Prevalence"):
            continue
        ab = (r.get("locationabbr") or "").strip()
        region = "US" if ab == "US" else ABBREV_TO_FIPS.get(ab)
        if region is None:
            continue  # territories and the "UW" aggregate are outside the Atlas geography
        year = str(r.get("year"))
        key = (qid, region, year)
        if key in seen:
            continue
        seen.add(key)
        raw = r.get("data_value")
        v = float(raw) if raw not in (None, "") else None
        lo, hi, n = r.get("confidence_limit_low"), r.get("confidence_limit_high"), r.get("sample_size")
        median = region == "US"
        note_parts = []
        if v is not None and lo and hi:
            note_parts.append(f"95% CI {lo}-{hi}")
        if n:
            note_parts.append(f"unweighted sample {n}")
        if v is None:
            note_parts.append((r.get("data_value_footnote") or "Estimate not available").strip())
        out.append(ObservationRecord(
            metric="brfss-prevalence", entity_type="indicator", entity_key=f"brfss:{qid}", entity_label=INDICATORS[qid][1],
            region_code=region, period=year, value=v, unit="percent",
            suppression_status="none" if v is not None else "suppressed_by_source",
            quality_flag="median of states, DC and territories" if median else None,
            coverage=("BRFSS crude prevalence, adults 18+, " + ("median of participating jurisdictions (not a national estimate)" if median else "state estimate")),
            note="; ".join(note_parts) or None))
    return out


def fetch(start_year: int = 2019) -> Snapshot:
    snap = Snapshot(dataset="cdc-brfss-state-indicators", adapter="brfss", version_label=date.today().isoformat(), retrieved_at=date.today(),
                    source_urls=[LANDING, API])
    ids = ",".join(f"'{q}'" for q in INDICATORS)
    params = {"$where": f"questionid in({ids}) AND break_out='Overall' AND data_value_type='Crude Prevalence' AND year >= '{start_year}'",
              "$limit": "50000", "$order": "year,locationabbr,questionid"}
    with http_client(120) as client:
        rows = request_with_retry(client, "GET", API, params=params).json()
    snap.records = parse_brfss(rows)
    snap.notes.append(f"{len(rows)} API rows read; crude prevalence, overall population, {start_year} onward. Territories excluded.")
    snap.notes.append("Estimates CDC withholds (small samples or high relative standard error) are stored as suppressed by source, never as zero.")
    return snap
