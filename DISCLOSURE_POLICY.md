# Disclosure policy

The Atlas exists for education, patient safety, defensive cybersecurity and resilience. It must never become a tool for reconnaissance or attack planning. Public availability of a source does not make every combination of its data appropriate to republish; this policy describes what the platform publishes, what it refuses to hold, and how that is enforced.

## What the Atlas publishes

- National, regional and state-level statistics from public sources, with source suppression preserved.
- Educational descriptions of industries, generic care-setting *types*, payers and programs, conditions, health IT standards and technologies, generic administrative workflows, threat *categories*, defensive controls, patient-safety practices, regulations and documented public incidents.
- Reviewed mappings from conditions to public ontology classes (MONDO).
- Relationships between **categories** (industries, care settings, product classes, sectors), each labelled with its evidence status.
- Synthetic simulations of fictional systems.

## What the Atlas does not hold or publish

- Locations, coordinates or addresses of real hospitals, clinics, laboratories, pharmacies or other facilities; any map layer below state level; facility-level rows of any kind (names, identifiers, ratings), even where the source publishes them.
- Patient-level or protected health information of any kind, real or realistic.
- Inventories or stockpile locations of medicines, countermeasures or supplies tied to a place or organisation.
- Site layouts, network diagrams, medical-device or EHR configurations, credentials, or connectivity information.
- Assessments, rankings or labels of the security or safety weaknesses of real organisations or facilities.
- Supplier–customer relationships between named companies or sites.
- Exploit or bypass techniques for medical devices or health IT, procedures for disrupting care, synthesis or enhancement of pathogens or toxins, or hazardous-combination guidance.
- Medical advice for an individual (diagnosis, treatment, dosing).
- Users' private assessment results.

## Enforcement in the system

| Control | Where |
|---|---|
| Regions restricted to nation / region / state; other codes rejected at load | `atlas_ingestion.core.validate_records`, database check constraint |
| Observation entities restricted to industries, nutrients, series and similar categories — no facility entity type | `sector_core.disclosure.ALLOWED_OBSERVATION_ENTITIES` |
| Facility-level source data (CMS Care Compare hospital list) counted in memory; no name, identifier, address or rating is stored | `atlas_ingestion.cms_hospitals` |
| Minimum cell size of 3 reporting units for platform aggregates (`ATLAS_MIN_CELL_SIZE`) | `sector_core.disclosure.cell_is_disclosable` |
| Source suppression flags preserved; suppressed values are NULL | loader + API |
| Only `published` records with a public classification are served | `public_filter` on every public query |
| Deny-list of sensitive field names stripped from all public responses | `sector_core.disclosure.scrub` |
| Nothing is published automatically; an administrator approves each dataset version | review queue |
| Shared collections limited to an allow-list of public routes | `routers/private.py` |
| Assistant declines hazardous-procedure, offensive (including medical devices and clinical networks), targeting, health-record lookup, personal medical-advice and prompt-injection requests; answers only from published content | `atlas_research.assistant` |
| Ontology mappings published only when reviewed and verified against the ontology release | `atlas_api.seed` |
| Interchange endpoints for other platforms serve the same public, published records | `routers/interop.py` |
| Simulations accept only bounded abstract parameters; sensitivity limited to defensive levers | `atlas_simulation.models` |

Automated tests in `tests/api` cover each of these.

## Reviewing new data or content

Before approving anything in the review queue, a reviewer should ask: Does it stay at or above state level? Could it be combined with other Atlas data to profile a specific site? Does it preserve the source's suppression? Does it describe how to defend rather than how to attack? Could it identify a patient? Is every claim sourced and dated? If any answer is unsatisfactory, reject it; rejected versions are retained but can never be published.

## Reporting a concern

If you believe something in the Atlas could enable harm, or reveals information about a specific facility or organisation, report it to the maintainers privately (see `SECURITY.md`). Content of concern is withdrawn first and assessed second.
