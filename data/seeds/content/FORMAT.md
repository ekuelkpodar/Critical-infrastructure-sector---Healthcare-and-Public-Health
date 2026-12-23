# Seed content format

Each file in this directory is YAML with this shape:

```yaml
table: <table name>            # see list below
sources:                       # OPTIONAL extra sources not already in ../sources.yaml
  - {slug: some-slug, name: "...", publisher: "...", url: "https://...", license: "...", access_method: manual}
items:
  - slug: kebab-case-unique-within-table
    name: Display name
    category: Grouping label used for filters
    summary: One or two plain-language sentences a beginner can follow.
    details:                   # ordered mapping; values are a string or a list of strings
      some_field: text
      other_field: [item, item]
    sources: [source-slug, ...]          # at least one; slugs from ../sources.yaml or this file's `sources`
    related: ["control:network-segmentation", "GUIDED_BY regulation:nist-csf-2"]
    last_verified: 2026-12-20
    # plus table-specific top-level fields listed below
```

`related` entries are knowledge-graph keys `<prefix>:<slug>`, optionally preceded by a relationship
type (default `RELATED_TO`). Allowed types: BELONGS_TO, CLASSIFIED_AS, USED_IN, PRODUCES_CATEGORY,
DEPENDS_ON_CATEGORY, SUPPLIES_CATEGORY, RELATED_TO, REGULATED_BY, GUIDED_BY, PROTECTED_BY,
MITIGATED_BY, ASSOCIATED_WITH, REPORTED_BY, STUDIED_IN, DOCUMENTED_IN, LOCATED_IN_REGION, EXCHANGES_DATA_WITH,
PAYS_FOR, SURVEILS, MAPPED_TO.

All valid slugs are listed in `SLUGS.md`. A key that points at a slug that does not exist is reported by
the loader and dropped; the test suite requires zero such warnings.

## Tables and their fields

| table | file | prefix | top-level extras | `details` keys (in order) |
|---|---|---|---|---|
| technologies | technologies.yaml | technology | — | layer (clinical / administrative / data_exchange / medical_device / facility / infrastructure / emerging), what_it_does, why_it_matters, role_in_care_delivery, related_systems[], patient_safety_considerations, defensive_practices[], standards_and_resources[] |
| health_it_standards | standards.yaml | standard | steward (org slug) | what_it_is, used_for[], where_it_appears[], version_notes, regulatory_references[] (regulation slugs), security_considerations[], resources[] |
| threat_categories | threats.yaml | threat | — | care_delivery_consequences[], defensive_principles[], prevention[], detection[], incident_response[], recovery[], workforce_education[], guidance[] |
| security_controls | controls.yaml | control | — | csf_function, objective, threats_addressed[] (threat slugs), description, implementation_considerations[], roles[], evidence[], verification[], standards[], hhs_cpg (essential / enhanced / none), limitations, patient_safety_note |
| safety_controls | safety.yaml | safety | — | what_it_is, why_it_matters, key_elements[], common_pitfalls[], related_requirements[] |
| guidance_topics | guidance.yaml | guidance | module (physical-security / emergency-preparedness / resilience) | principles[], checklist[], training_points[] |
| facility_types | facility_types.yaml | facility | — | purpose, role_in_system, services[], typical_staffing[], key_systems[] (technology slugs), payer_mix_notes, patient_safety_practices[], cybersecurity_considerations[], regulations[] (regulation slugs), resilience_considerations[] |
| regulatory_documents | regulations.yaml | regulation | issuing_authority, jurisdiction, doc_type (law / regulation / proposed_rule / voluntary_standard / guidance / program), publication_date, revision_date, effective_date, legal_status, official_url, versions[] ({label, date, change_summary}) | scope, applicability, key_requirements[], relevant_controls[] |
| incidents | incidents.yaml | incident | date, incident_category, investigation_status, official_url, lessons[] ({lesson, kind: safety_lesson / defensive_recommendation, evidence_status: verified / preliminary / unverified}) | documented_facts[], consequences, findings[], unknowns[], remediation |
| segments | segments.yaml | segment | naics[] (codes) | what_it_is, why_it_matters, major_service_lines[], value_chain[], key_actors[], trends[], resilience, sections[] (optional `Heading :: paragraph` strings) |
| organizations | organizations.yaml | org | website, hq_country, org_type, parent (org slug) | role_in_sector[], programs_and_products[], data_and_standards[], educational_resources[] |
| industry_categories | ecosystem.yaml | category | crosswalk[] ({system, code, title, note}) | role, examples[], relationship_to_naics_62 |
| payer_programs | payers.yaml | payer | nhe_key (NHE payer key, e.g. `payer:medicare`) | who_it_covers, how_it_is_financed, administered_by, key_features[], transactions[] (standard slugs), program_integrity, resilience_considerations |
| public_health_programs | programs.yaml | program | — | purpose, how_it_works[], data_flows[], partners[] (org slugs), legal_basis[], resilience_considerations |
| conditions | conditions.yaml | condition | icd10_codes[] (ICD-10 three-character codes), brfss_question (BRFSS question id or null) | what_it_is, public_health_significance, prevention[], surveillance_and_data[], care_settings[] (facility slugs), programs[] (program slugs) |
| admin_journeys | journeys.yaml | journey | steps[] (see below) | purpose, actors[], outcome, common_failure_points[], resilience_considerations |
| learning_courses | courses.yaml | course | level (beginner / intermediate / advanced), modules[] ({slug, title, body[] paragraphs, key_terms[] ({term, definition}), see_also[] (app routes)}), quiz[] ({q, options[], answer (0-based index), explain}) | objectives[], further_reading[] |

Journey steps: `{slug, title, actor, description, systems[] (technology slugs), standards[] (standard slugs),
regulations[] (regulation slugs), risks[] (threat slugs), controls[] (control slugs), data_exchanged,
typical_issues[]}`.

Ontology mappings (MONDO) are not written here: they live in `../integrations/mondo_mappings.yaml` and are
reviewed separately (see `docs/DISEASE_INTELLIGENCE_INTEGRATION.md`).

Dates are ISO `YYYY-MM-DD` (or `YYYY` when only the year is certain); use `null` when unknown.
Never invent statistics, citations, case counts, dollar amounts or URLs. Omit what you cannot support.
