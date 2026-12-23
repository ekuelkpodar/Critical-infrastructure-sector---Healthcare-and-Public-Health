"""CMS National Health Expenditure Accounts (historical, calendar years 1960 onward).

Two official files from the CMS Office of the Actuary:
- "NHE by type of service and source of funds" (NHE<year>.csv): spending by service category, each split by payer;
- "NHE summary including share of GDP" (NHE<yy>_Summary.csv): per capita spending and the share of GDP.

Dollar amounts are nominal (current dollars). The files are revised each release, so every load is a new version.
"""
from __future__ import annotations

import csv
import io
import re
import zipfile
from datetime import date

from sector_core.settings import get_settings

from .core import ObservationRecord, Snapshot, download, http_client, sha256_file

PAGE = "https://www.cms.gov/data-research/statistics-trends-and-reports/national-health-expenditure-data/historical"
FILES = {
    "service": "https://www.cms.gov/files/zip/national-health-expenditures-type-service-source-funds-cy-1960-{year}.zip",
    "summary": "https://www.cms.gov/files/zip/nhe-summary-including-share-gdp-cy-1960-{year}.zip",
}

# Block headers in the type-of-service file -> (entity key, label)
SERVICES = {
    "total national health expenditures": ("nhe:total", "Total national health expenditures"),
    "health consumption expenditures": ("nhe:health-consumption", "Health consumption expenditures"),
    "personal health care": ("nhe:personal-health-care", "Personal health care"),
    "total hospital expenditures": ("service:hospital-care", "Hospital care"),
    "total physician and clinical expenditures": ("service:physician-clinical", "Physician and clinical services"),
    "total dental services expenditures": ("service:dental", "Dental services"),
    "total other professional services expenditures": ("service:other-professional", "Other professional services"),
    "total home health care expenditures": ("service:home-health", "Home health care"),
    "other non-durable medical products expenditures": ("service:other-nondurable", "Other non-durable medical products"),
    "total prescription drug expenditures": ("service:prescription-drugs", "Retail prescription drugs"),
    "total durable medical equipment expenditures": ("service:durable-medical-equipment", "Durable medical equipment"),
    "total nursing care facilities and continuing care retirement communities": ("service:nursing-care", "Nursing care facilities and continuing care retirement communities"),
    "total other health, residential, and personal care expenditures": ("service:other-health-residential", "Other health, residential and personal care"),
    "total administration and total non-medical insurance expenditures": ("service:administration", "Government administration and net cost of health insurance"),
    "public health activity": ("service:public-health", "Government public health activity"),
    "research": ("service:research", "Noncommercial research"),
    "total structures and equipment": ("service:structures-equipment", "Structures and equipment"),
}
# Source-of-funds lines (first occurrence inside a block) -> (entity key, label)
PAYERS = {
    "out of pocket": ("payer:out-of-pocket", "Out of pocket"),
    "private health insurance": ("payer:private-health-insurance", "Private health insurance"),
    "medicare": ("payer:medicare", "Medicare"),
    "medicaid (title xix)": ("payer:medicaid", "Medicaid (Title XIX)"),
    "chip (title xix and title xxi)": ("payer:chip", "CHIP (Titles XIX and XXI)"),
    "department of defense": ("payer:department-of-defense", "Department of Defense"),
    "department of veterans affairs": ("payer:department-of-veterans-affairs", "Department of Veterans Affairs"),
    "other third party payers and programs": ("payer:other-third-party", "Other third party payers and programs"),
}
COVERAGE = "CMS National Health Expenditure Accounts, {release} release; nominal U.S. dollars; calendar year"


def _num(v: str) -> float | None:
    v = (v or "").strip().replace(",", "").replace("$", "")
    if v in ("", "-", "--", "NA", "N/A", "*"):
        return None
    try:
        return float(v)
    except ValueError:
        return None


def _norm(label: str) -> str:
    return re.sub(r"\s+", " ", label).strip().lower()


def parse_service_file(text: str, release: str) -> list[ObservationRecord]:
    """Parse the type-of-service by source-of-funds table (pure function; unit-tested)."""
    rows = list(csv.reader(io.StringIO(text)))
    header = next(r for r in rows if r and r[0].strip().lower().startswith("expenditure amount"))
    years = [(i, c.strip()) for i, c in enumerate(header) if re.fullmatch(r"\d{4}", c.strip())]
    cov = COVERAGE.format(release=release)
    out: list[ObservationRecord] = []
    block: tuple[str, str] | None = None
    seen_payers: set[str] = set()
    for r in rows:
        if not r or not r[0].strip():
            continue
        raw = r[0]
        label = _norm(raw)
        top = not raw.startswith(" ")
        if top:
            block = SERVICES.get(label)
            seen_payers = set()
            if block is None:
                continue
            key, name = block
            for i, y in years:
                v = _num(r[i]) if i < len(r) else None
                out.append(ObservationRecord(metric="health-expenditure", entity_type="service", entity_key=key, entity_label=name,
                                             period=y, value=None if v is None else v * 1e6, unit="USD", coverage=cov,
                                             suppression_status="none" if v is not None else "not_available"))
            continue
        if block is None or label not in PAYERS or label in seen_payers:
            continue
        seen_payers.add(label)
        pkey, pname = PAYERS[label]
        skey, sname = block
        for i, y in years:
            v = _num(r[i]) if i < len(r) else None
            out.append(ObservationRecord(metric="health-expenditure-by-payer", entity_type="payer", entity_key=f"{skey}|{pkey}",
                                         entity_label=f"{sname} - {pname}", period=y, value=None if v is None else v * 1e6, unit="USD",
                                         coverage=cov, suppression_status="none" if v is not None else "not_available",
                                         note="Zero values for programmes before they existed are published as zero by CMS." if v == 0 else None))
    return out


def parse_summary_file(text: str, release: str) -> list[ObservationRecord]:
    """Per capita national health expenditure and NHE as a share of GDP from the summary table."""
    rows = list(csv.reader(io.StringIO(text)))
    header = next(r for r in rows if r and r[0].strip().lower().startswith("expenditure amount"))
    years = [(i, c.strip()) for i, c in enumerate(header) if re.fullmatch(r"\d{4}", c.strip())]
    cov = COVERAGE.format(release=release)
    wanted = {
        "national health expenditures (per capita amount)": ("nhe-per-capita", "USD"),
        "national health expenditures as a percent of gross domestic product (percent)": ("nhe-share-of-gdp", "percent"),
    }
    out: list[ObservationRecord] = []
    for r in rows:
        if not r:
            continue
        hit = wanted.get(_norm(r[0]))
        if not hit:
            continue
        metric, unit = hit
        for i, y in years:
            v = _num(r[i]) if i < len(r) else None
            out.append(ObservationRecord(metric=metric, entity_type="series", entity_key="nhe:total", entity_label="Total national health expenditures",
                                         period=y, value=v, unit=unit, coverage=cov, suppression_status="none" if v is not None else "not_available"))
    return out


def fetch(release_year: int = 2025) -> Snapshot:
    raw = get_settings().raw_dir / "nhe"
    snap = Snapshot(dataset="cms-nhe", adapter="nhe", version_label=date.today().isoformat(), retrieved_at=date.today(), source_urls=[PAGE])
    release = f"CY 1960-{release_year}"
    with http_client() as client:
        for kind, tmpl in FILES.items():
            url = tmpl.format(year=release_year)
            path = download(client, url, raw / url.rsplit("/", 1)[-1])
            snap.source_urls.append(url)
            snap.raw_checksums[path.name] = sha256_file(path)
            with zipfile.ZipFile(path) as zf:
                name = next(n for n in zf.namelist() if n.lower().endswith(".csv"))
                text = zf.read(name).decode("latin-1")
            snap.records.extend(parse_service_file(text, release) if kind == "service" else parse_summary_file(text, release))
    snap.notes.append("Amounts published in millions of dollars (service file) are stored in dollars. Per capita amounts and GDP shares are stored as published.")
    snap.notes.append("CMS revises the whole historical series with each release; compare figures only within one version.")
    return snap
