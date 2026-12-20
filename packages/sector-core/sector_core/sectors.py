"""The 16 U.S. critical infrastructure sectors and the per-sector configuration object.

Adding a sector to the platform means: add a SectorConfig, add seed files under data/seeds/<sector>/,
and (optionally) sector-specific adapters. Models, API routers and UI shells are shared.
"""
from __future__ import annotations

from dataclasses import dataclass

# (slug, name, Sector Risk Management Agency) as listed by CISA.
SECTORS: list[tuple[str, str, str]] = [
    ("chemical", "Chemical", "Cybersecurity and Infrastructure Security Agency (DHS)"),
    ("commercial-facilities", "Commercial Facilities", "Cybersecurity and Infrastructure Security Agency (DHS)"),
    ("communications", "Communications", "Cybersecurity and Infrastructure Security Agency (DHS)"),
    ("critical-manufacturing", "Critical Manufacturing", "Cybersecurity and Infrastructure Security Agency (DHS)"),
    ("dams", "Dams", "Cybersecurity and Infrastructure Security Agency (DHS)"),
    ("defense-industrial-base", "Defense Industrial Base", "Department of Defense"),
    ("emergency-services", "Emergency Services", "Cybersecurity and Infrastructure Security Agency (DHS)"),
    ("energy", "Energy", "Department of Energy"),
    ("financial-services", "Financial Services", "Department of the Treasury"),
    ("food-and-agriculture", "Food and Agriculture", "Department of Agriculture and Department of Health and Human Services"),
    ("government-services-and-facilities", "Government Services and Facilities", "General Services Administration and Federal Protective Service (DHS)"),
    ("healthcare-and-public-health", "Healthcare and Public Health", "Department of Health and Human Services"),
    ("information-technology", "Information Technology", "Cybersecurity and Infrastructure Security Agency (DHS)"),
    ("nuclear", "Nuclear Reactors, Materials, and Waste", "Cybersecurity and Infrastructure Security Agency (DHS)"),
    ("transportation-systems", "Transportation Systems", "Department of Homeland Security and Department of Transportation"),
    ("water-and-wastewater", "Water and Wastewater Systems", "Environmental Protection Agency"),
]


@dataclass(frozen=True)
class SectorConfig:
    slug: str
    name: str
    number: int
    classification_roots: tuple[str, ...]   # roots in the statistical classification (NAICS)
    description: str


HEALTHCARE = SectorConfig(
    slug="healthcare-and-public-health",
    name="Healthcare and Public Health",
    number=12,
    classification_roots=("62", "3254", "3391", "334510", "423450", "424210", "456110", "524114", "541714", "923120"),
    description=(
        "The Healthcare and Public Health (HPH) Sector protects the health of the population: it delivers care in "
        "hospitals, clinics and homes, finances it through public and private payers, supplies the medicines, devices "
        "and materials care depends on, keeps the health information systems that connect it running, and carries out "
        "the public health work of surveillance, prevention and emergency response. NAICS 62 (Health Care and Social "
        "Assistance) is its largest statistical footprint, but the sector also includes payers, manufacturers, "
        "distributors, laboratories, health IT, mass fatality management and governmental public health that official "
        "statistics classify elsewhere. Its Sector Risk Management Agency is the Department of Health and Human Services."
    ),
)

# Sectors implemented by this repository. The unified platform registers one SectorConfig per sector repository.
SECTOR_CONFIGS: dict[str, SectorConfig] = {HEALTHCARE.slug: HEALTHCARE}
