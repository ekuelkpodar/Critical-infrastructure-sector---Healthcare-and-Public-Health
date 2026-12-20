# Interoperability with the unified Critical Infrastructure Intelligence platform

The Healthcare and Public Health Atlas is **sector 12 of 16** in a planned federated platform. Each sector atlas is a standalone application that also exposes the same read-only, versioned interchange endpoints, so the unified platform and the analytical systems around it can consume every sector the same way. This file describes those endpoints and the conventions behind them. It describes what this repository provides today; the consuming systems are not part of this repository and have not been integrated or tested against it.

## Conventions shared with the other sector atlases

| Convention | Rule |
|---|---|
| Keys | `<prefix>:<slug>`, for example `regulation:hipaa-security-rule`, `control:asset-inventory`, `condition:diabetes-mellitus`, `industry:622`, `sector:healthcare-and-public-health` |
| Sector registry | The 16 CISA sectors with stable slugs, in `packages/sector-core/sector_core/sectors.py`; this sector is `healthcare-and-public-health`, number 12 |
| Entity types | `ENTITY_TYPES` in `sector_core/registry.py` (for example `CareSetting`, `Payer`, `Condition`, `OntologyClass`, `AdministrativeJourney`, `Regulation`, `SecurityControl`, `ThreatCategory`) |
| Relationship types | `REL_TYPES` in `sector_core/registry.py` (for example `REGULATED_BY`, `MITIGATED_BY`, `DEPENDS_ON_CATEGORY`, `EXCHANGES_DATA_WITH`, `PAYS_FOR`, `MAPPED_TO`) |
| Envelope | Every interchange response is `{schema, schema_version, sector, sector_number, publisher, count, items, …}` |
| Versioning | `schema_version` is semantic (currently `1.0.0`). Additive fields are minor versions; renamed or removed fields are major versions |
| Disclosure | Published, public records only; state is the finest geography; no facility- or patient-level data. The same `public_filter` and `scrub` rules as the public API apply |

## Endpoints (all `GET`, no authentication, read-only)

| Endpoint | Contents | Primary consumer |
|---|---|---|
| `/api/v1/interop/manifest` | Sector identity, guarantees, endpoint list, vocabularies, public record counts per content type, and which endpoints each consumer is expected to read | Unified 16-sector platform (discovery) |
| `/api/v1/interop/graph` | Typed nodes and edges of the knowledge graph. Each edge has `confidence`, `provenance` (source slug), `citation`, `verification_status` and `review_date` | Unified platform, Cloud Ontologies |
| `/api/v1/interop/dependencies` | Cross-sector and supply-chain relationships between **categories** (`from`, `to`, `kind`, `type`, what is exchanged, `confidence`, `evidence_status`, sources). Qualitative only: no flow quantities | Network Dynamics Engine |
| `/api/v1/interop/regulations` | Regulatory documents with `legal_status`, `last_verified` date, publication/effective/revision dates and version history | Regulatory Intelligence Knowledge Graph |
| `/api/v1/interop/controls` | Defensive controls with framework references and related threats | Autonomous Cyber Defense platform, AEGIS-T2A |
| `/api/v1/interop/threats` | Threat categories described defensively (impact, indicators, mitigations) | AEGIS-T2A |
| `/api/v1/interop/datasets` | Dataset registry with every published version (label, retrieval date, row count, checksum) | Unified platform (provenance) |
| `/api/v1/interop/mappings.sssom.tsv` | Reviewed condition-to-MONDO mappings in [SSSOM](https://mapping-commons.github.io/sssom/) TSV | Cloud Ontologies, Disease Intelligence Graph |
| `/api/v1/observations` | Statistical observations with full provenance (JSON or `format=csv`) | Any analytical consumer |

## Consumer notes

- **Unified 16-sector platform.** Read the manifest, then the graph. Cross-sector edges point at `sector:<slug>` keys from the shared registry, so edges from different sector atlases join on the same nodes.
- **Network Dynamics Engine.** `dependencies` gives direction (`from`/`to`) and a confidence level for each edge. Link weights are not asserted; an engine that needs quantities must source them separately (for example from BEA input-output tables) and keep them distinct from these qualitative edges.
- **Regulatory Intelligence Knowledge Graph.** Each regulation has a status and a verification date. Proposed rules (for example the January 2025 HIPAA Security Rule proposal and CIRCIA) are recorded as proposed, not in force. Consumers should carry `last_verified` forward rather than treat the status as current indefinitely.
- **Cloud Ontologies.** Node `type` values come from the closed `ENTITY_TYPES` vocabulary and edge `type` values from `REL_TYPES`; both are listed in the manifest. Condition nodes link to MONDO through `MAPPED_TO` edges and the SSSOM export.
- **AEGIS-T2A and the Autonomous Cyber Defense platform.** Threats and controls are educational and defensive. There are no indicators of compromise, exploit details, vulnerability data or security posture of real organisations, and by policy there never will be (see `DISCLOSURE_POLICY.md`).

## Placeholder identifiers

The SSSOM export uses `https://appliedinsight.example/hph/…` as the namespace for Atlas condition identifiers and the mapping set id. `.example` is a reserved, non-resolving domain, so replace it with the platform's real namespace when one is chosen. The mapping set's licence is declared as unspecified (`https://w3id.org/sssom/license/unspecified`) until the owner chooses one.

## Tests

`tests/api/test_public_api.py` requests every interchange endpoint, checks that no response contains a forbidden field, and checks that the manifest reports sector 12 and that the SSSOM export has its metadata header and MONDO rows.
