"""CMS Care Compare "Hospital General Information": hospitals listed by type and ownership, aggregated to state and nation.

The source file lists individual hospitals (name, address, telephone...). This adapter reads it in memory, counts
hospitals per state and category, and discards every facility attribute: no name, identifier, address or rating of
any single hospital is stored, published or exported. State cells describing one or two hospitals are suppressed
by the platform; a zero is published because it describes no facility.
"""
from __future__ import annotations

import csv
import io
from collections import defaultdict
from datetime import date

from sector_core.settings import get_settings

from .core import ObservationRecord, Snapshot, download, http_client, request_with_retry, sha256_file
from .regions import ABBREV_TO_FIPS

DATASET_ID = "xubh-q36u"
METASTORE = f"https://data.cms.gov/provider-data/api/1/metastore/schemas/dataset/items/{DATASET_ID}"
LANDING = f"https://data.cms.gov/provider-data/dataset/{DATASET_ID}"

TYPES = {
    "Acute Care Hospitals": ("hosp-type:acute-care", "Acute care hospitals"),
    "Critical Access Hospitals": ("hosp-type:critical-access", "Critical access hospitals"),
    "Psychiatric": ("hosp-type:psychiatric", "Psychiatric hospitals"),
    "Childrens": ("hosp-type:childrens", "Children's hospitals"),
    "Rural Emergency Hospital": ("hosp-type:rural-emergency", "Rural emergency hospitals"),
    "Acute Care - Veterans Administration": ("hosp-type:veterans-affairs", "Acute care - Veterans Affairs"),
    "Acute Care - Department of Defense": ("hosp-type:defense", "Acute care - Department of Defense"),
    "Dedicated Cancer Care": ("hosp-type:cancer", "Dedicated cancer hospitals"),
    "Long-term": ("hosp-type:long-term", "Long-term care hospitals"),
}
OWNERSHIP = {
    "Voluntary non-profit - Private": ("own:nonprofit", "Voluntary non-profit"),
    "Voluntary non-profit - Other": ("own:nonprofit", "Voluntary non-profit"),
    "Voluntary non-profit - Church": ("own:nonprofit", "Voluntary non-profit"),
    "Proprietary": ("own:proprietary", "Proprietary (for-profit)"),
    "Physician": ("own:physician", "Physician-owned"),
    "Government - Hospital District or Authority": ("own:state-local-government", "State or local government"),
    "Government - Local": ("own:state-local-government", "State or local government"),
    "Government - State": ("own:state-local-government", "State or local government"),
    "Government - Federal": ("own:federal-government", "Federal government"),
    "Veterans Health Administration": ("own:federal-government", "Federal government"),
    "Department of Defense": ("own:federal-government", "Federal government"),
    "Tribal": ("own:tribal", "Tribal"),
}
ALL = ("hosp:all", "All hospitals listed")


def aggregate_hospitals(text: str, release: str, min_cell: int) -> tuple[list[ObservationRecord], dict]:
    """Count hospitals per state and category (pure function; unit-tested). Returns records and a summary."""
    reader = csv.DictReader(io.StringIO(text))
    counts: dict[tuple[str, str], int] = defaultdict(int)
    labels: dict[str, tuple[str, str]] = {ALL[0]: ("hospital_type", ALL[1])}
    emergency: dict[str, int] = defaultdict(int)
    birthing: dict[str, int] = defaultdict(int)
    unknown: dict[str, int] = defaultdict(int)
    territories = 0
    for row in reader:
        st = (row.get("State") or "").strip()
        fips = ABBREV_TO_FIPS.get(st)
        if fips is None:
            territories += 1
        regions = ["US"] + ([fips] if fips else [])
        keys = [ALL[0]]
        t = TYPES.get((row.get("Hospital Type") or "").strip())
        o = OWNERSHIP.get((row.get("Hospital Ownership") or "").strip())
        if t:
            keys.append(t[0])
            labels[t[0]] = ("hospital_type", t[1])
        else:
            unknown["type:" + (row.get("Hospital Type") or "")] += 1
        if o:
            keys.append(o[0])
            labels[o[0]] = ("ownership", o[1])
        else:
            unknown["ownership:" + (row.get("Hospital Ownership") or "")] += 1
        for region in regions:
            for k in keys:
                counts[(region, k)] += 1
            if (row.get("Emergency Services") or "").strip().lower() == "yes":
                emergency[region] += 1
            if (row.get("Meets criteria for birthing friendly designation") or "").strip().upper() == "Y":
                birthing[region] += 1
    cov = f"CMS Care Compare Hospital General Information ({release}); hospitals listed on Care Compare, counted by the Atlas"
    out: list[ObservationRecord] = []
    regions = ["US", *sorted(ABBREV_TO_FIPS.values())]

    def emit(metric: str, region: str, key: str, etype: str, label: str, n: int) -> None:
        ok = region == "US" or n == 0 or n >= min_cell
        out.append(ObservationRecord(
            metric=metric, entity_type=etype, entity_key=key, entity_label=label, region_code=region, period=release[:10],
            period_type="release", unit="hospitals", value=float(n) if ok else None,
            suppression_status="none" if ok else "suppressed_by_platform", coverage=cov,
            note=(f"Suppressed by the Atlas: fewer than {min_cell} hospitals in this state and category." if not ok else
                  ("National total includes hospitals in U.S. territories." if region == "US" else None))))

    for region in regions:
        for key, (etype, label) in labels.items():
            emit("hospitals-listed", region, key, etype, label, counts.get((region, key), 0))
        emit("hospitals-with-emergency-services", region, ALL[0], "hospital_type", ALL[1], emergency.get(region, 0))
        emit("hospitals-birthing-friendly", region, ALL[0], "hospital_type", ALL[1], birthing.get(region, 0))
    summary = {"facility_rows_read": sum(v for (r, k), v in counts.items() if r == "US" and k == ALL[0]),
               "territory_rows": territories, "unmapped_categories": dict(unknown)}
    return out, summary


def fetch() -> Snapshot:
    snap = Snapshot(dataset="cms-hospitals-by-state", adapter="cms_hospitals", version_label=date.today().isoformat(),
                    retrieved_at=date.today(), source_urls=[LANDING])
    with http_client() as client:
        meta = request_with_retry(client, "GET", METASTORE).json()
        url = next(d["downloadURL"] for d in meta["distribution"] if d.get("downloadURL", "").endswith(".csv"))
        release = str(meta.get("modified") or meta.get("released") or date.today().isoformat())
        path = download(client, url, get_settings().raw_dir / "cms" / f"hospital_general_information_{release}.csv")
    snap.source_urls.append(url)
    snap.raw_checksums[path.name] = sha256_file(path)
    min_cell = get_settings().min_cell_size
    snap.records, summary = aggregate_hospitals(path.read_text(encoding="utf-8-sig", errors="replace"), release, min_cell)
    snap.notes.append(f"Source file last modified {release} (CMS metastore). {summary['facility_rows_read']} hospital rows counted; "
                      f"{summary['territory_rows']} in U.S. territories count toward the national total only.")
    snap.notes.append(f"Facility rows were aggregated in memory and discarded. State cells with 1 to {min_cell - 1} hospitals are suppressed by the platform.")
    if summary["unmapped_categories"]:
        snap.notes.append(f"Unmapped categories (counted in the total only): {summary['unmapped_categories']}")
    return snap
