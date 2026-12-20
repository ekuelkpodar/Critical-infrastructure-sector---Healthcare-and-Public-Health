"""Census County Business Patterns: health care industries by state, from the official bulk "complete" files.

The Census Data API now requires a key, so this adapter uses the keyless bulk downloads instead.
"""
from __future__ import annotations

import csv
import io
import zipfile
from datetime import date

from sector_core.settings import get_settings

from .core import ObservationRecord, Snapshot, download, http_client, sha256_file
from .regions import STATE_FIPS

BASE = "https://www2.census.gov/programs-surveys/cbp/datasets/{year}/cbp{yy}{geo}.zip"
# Industries extracted: NAICS 62 health care subsectors and groups, plus health-related industries classified
# elsewhere. Only codes that are identical in NAICS 2017 and NAICS 2022 are used, so 2022 (NAICS 2017 basis) and
# 2023 (NAICS 2022 basis) can sit side by side. Pharmacies (446110 -> 456110) changed code and are excluded.
INDUSTRIES = {
    "62": "Health care and social assistance",
    "621": "Ambulatory health care services",
    "6211": "Offices of physicians",
    "6212": "Offices of dentists",
    "6213": "Offices of other health practitioners",
    "6214": "Outpatient care centers",
    "6215": "Medical and diagnostic laboratories",
    "6216": "Home health care services",
    "6219": "Other ambulatory health care services",
    "622": "Hospitals",
    "6221": "General medical and surgical hospitals",
    "6222": "Psychiatric and substance abuse hospitals",
    "6223": "Specialty (except psychiatric and substance abuse) hospitals",
    "623": "Nursing and residential care facilities",
    "6231": "Nursing care facilities (skilled nursing facilities)",
    "6232": "Residential intellectual and developmental disability, mental health, and substance abuse facilities",
    "6233": "Continuing care retirement communities and assisted living facilities for the elderly",
    "3254": "Pharmaceutical and medicine manufacturing",
    "3391": "Medical equipment and supplies manufacturing",
    "423450": "Medical, dental, and hospital equipment and supplies merchant wholesalers",
    "424210": "Drugs and druggists' sundries merchant wholesalers",
    "524114": "Direct health and medical insurance carriers",
}
NAICS_VINTAGE = {2017: "NAICS 2017", 2021: "NAICS 2017", 2022: "NAICS 2017", 2023: "NAICS 2022"}
NOISE = {"G": "noise infusion under 2%", "H": "noise infusion 2% to under 5%", "J": "noise infusion 5% or more",
         "D": "withheld by source", "S": "withheld by source (quality)", "N": "not available"}


def _clean(code: str) -> str:
    return code.replace("/", "").replace("-", "").strip()


def parse_cbp(text: str, year: int, national: bool) -> list[ObservationRecord]:
    """Parse one CBP complete file into observation records (pure function; unit-tested)."""
    reader = csv.DictReader(io.StringIO(text))
    reader.fieldnames = [f.lower() for f in (reader.fieldnames or [])]
    cov = f"County Business Patterns {year}, {NAICS_VINTAGE.get(year, 'NAICS')} basis, all legal forms of organization"
    out: list[ObservationRecord] = []
    present: set[tuple[str, str]] = set()
    for row in reader:
        code = _clean(row["naics"])
        if code not in INDUSTRIES or row.get("lfo", "-") != "-":
            continue
        # Aggregate rows are padded ("62////", "6211//"); 6-digit industries appear unpadded and are kept only
        # when listed above.
        region = "US" if national else row["fipstate"].zfill(2)
        if region != "US" and region not in STATE_FIPS:
            continue
        present.add((region, code))
        common = dict(entity_type="industry", entity_key=f"naics:{code}", entity_label=INDUSTRIES[code],
                      region_code=region, period=str(year), coverage=cov)

        def flag(col: str) -> str | None:
            f = (row.get(col) or "").strip()
            return f"{f}: {NOISE.get(f, 'source flag')}" if f else None

        def num(col: str) -> float | None:
            v = (row.get(col) or "").strip()
            return float(v) if v not in ("", "N", "D") else None

        out.append(ObservationRecord(metric="establishments", value=num("est"), unit="establishments", **common))
        for metric, col, fcol, unit, scale in (("employment", "emp", "emp_nf", "employees", 1), ("annual-payroll", "ap", "ap_nf", "USD", 1000)):
            f = (row.get(fcol) or "").strip()
            v = num(col)
            withheld = f in ("D", "S") or v is None or (v == 0 and f in ("D", "S", "N"))
            out.append(ObservationRecord(
                metric=metric, unit=unit, quality_flag=flag(fcol),
                value=None if withheld else v * scale,
                suppression_status="suppressed_by_source" if withheld else "none", **common))
    if not national:
        # CBP omits cells with fewer than three establishments. Record them as suppressed - never as zero.
        for fips in STATE_FIPS:
            for code, label in INDUSTRIES.items():
                if (fips, code) not in present:
                    for metric, unit in (("establishments", "establishments"), ("employment", "employees"), ("annual-payroll", "USD")):
                        out.append(ObservationRecord(
                            metric=metric, unit=unit, entity_type="industry", entity_key=f"naics:{code}", entity_label=label,
                            region_code=fips, period=str(year), value=None, suppression_status="suppressed_by_source",
                            note="No row published for this state and industry: either no establishments or fewer than three (withheld by Census). The file does not distinguish the two.",
                            coverage=cov))
    return out


def fetch(years: tuple[int, ...] = (2022, 2023)) -> Snapshot:
    raw = get_settings().raw_dir / "cbp"
    snap = Snapshot(dataset="census-cbp-healthcare", adapter="cbp", version_label=date.today().isoformat(), retrieved_at=date.today())
    with http_client() as client:
        for year in years:
            for geo, national in (("us", True), ("st", False)):
                url = BASE.format(year=year, yy=str(year)[2:], geo=geo)
                path = download(client, url, raw / f"cbp{year}{geo}.zip")
                snap.source_urls.append(url)
                snap.raw_checksums[path.name] = sha256_file(path)
                with zipfile.ZipFile(path) as zf:
                    text = zf.read(zf.namelist()[0]).decode("latin-1")
                snap.records.extend(parse_cbp(text, year, national))
    snap.notes.append("Extracted NAICS 62, 621-623 and their industry groups, plus 3254, 3391, 423450, 424210 and 524114. Payroll converted from $1,000 to dollars.")
    return snap
