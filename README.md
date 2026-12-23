# Healthcare and Public Health Intelligence Atlas

**Understanding, visualizing and protecting America's Healthcare and Public Health critical infrastructure** · Applied Insight · Sector 12 of the 16 U.S. critical infrastructure sectors

A working web application for learning about the U.S. Healthcare and Public Health (HPH) sector: how care is delivered, how it is paid for, the technology and standards that move health information, the public health system, and how organisations keep care safe, secure and resilient. It is built for students, health administrators, defenders, researchers and policymakers.

It shares its architecture, design system and rules with the [Chemical Intelligence Atlas](https://github.com/ekuelkpodar/Critical-infrastructure-sector---Chemical) (sector 1) and is built to join a future unified 16-sector platform (see [INTEROPERABILITY.md](INTEROPERABILITY.md)). It connects read-only to the [Disease Intelligence Graph](https://github.com/ekuelkpodar/Disease-Intelligence-Graph) through reviewed MONDO ontology mappings (see [docs/DISEASE_INTELLIGENCE_INTEGRATION.md](docs/DISEASE_INTELLIGENCE_INTEGRATION.md)).

It is deliberately **not** a facility directory, a patient-data system or a reconnaissance tool. State is the finest geography; there are no facility-level rows, patient records, network details or security assessments of real organisations anywhere in it. It gives no medical advice. See [DISCLOSURE_POLICY.md](DISCLOSURE_POLICY.md).

![National overview: KPI cards with period, scope, source and verification date](docs/screenshots/overview.png)

## Screenshots

All screenshots are of the running application with the data committed in this repository. Regenerate them with `node scripts/capture-screenshots.mjs` while the app is running.

| | |
|---|---|
| **Condition profile**: BRFSS prevalence trend and a reviewed MONDO mapping linked to the Disease Intelligence Graph.<br>![Diabetes condition profile](docs/screenshots/condition.png) | **Administrative journey**: step through prior authorization with the systems, standards, rules, risks and controls at each step.<br>![Prior authorization journey](docs/screenshots/journey.png) |
| **Healthcare economics**: national health expenditure by service and payer (CMS NHE).<br>![Healthcare economics](docs/screenshots/economy.png) | **Geographic atlas**: state-level choropleth, ranking and accessible table. No facility locations.<br>![Geographic atlas](docs/screenshots/atlas.png) |
| **Knowledge graph**: guided paths such as "from ransomware to recovery"; every relationship carries its source.<br>![Knowledge graph](docs/screenshots/graph.png) | **Disease intelligence**: the read-only MONDO integration with evidence and review status.<br>![Disease intelligence](docs/screenshots/disease-intelligence.png) |
| **Cyber defense center**: defensive controls mapped to HHS CPGs and NIST CSF 2.0.<br>![Cyber defense](docs/screenshots/cyber-defense.png) | **Simulation laboratory**: seeded synthetic models (here, hospital surge) with uncertainty bands and sensitivity analysis.<br>![Simulation laboratory](docs/screenshots/simulation.png) |
| **Maturity self-assessment**: private, 13 domains, radar profile and roadmap.<br>![Self-assessment](docs/screenshots/assessment.png) | **Regulatory library**: each entry carries a legal status and the date it was verified.<br>![Regulatory library](docs/screenshots/regulations.png) |

Light and dark themes are both supported ([overview in the light theme](docs/screenshots/overview-light.png)).

## What is in it

39 modules in eight groups:

| Group | Modules |
|---|---|
| Explore | National overview (18 KPIs with full provenance), sector ecosystem, state-level geographic atlas, knowledge graph, cross-sector dependencies, **interactive administrative journeys** (10 journeys, 75 steps: revenue cycle, admission and discharge, prior authorization, claims and appeals, Medicare enrollment, public health case reporting and more) |
| Care delivery | Hospitals and health systems (CMS Care Compare counts by type and ownership), outpatient and ambulatory care, post-acute and long-term care, public health (15 programs), conditions and disease burden (17 conditions with CDC BRFSS state data), care-setting taxonomy (20 generic settings), organizations, NAICS 62 industry classification |
| Economics and coverage | Healthcare economics (CMS National Health Expenditure Accounts by service and payer), insurance and payers (12 programs), national statistics explorer, healthcare workforce (BLS CES and Census CBP), medical supply chain (27 categories, 41 links) |
| Health technology | Medical technology, electronic health records, interoperability and standards (21 standards: FHIR, X12, NCPDP, DICOM, terminologies), health IT systems (30 technologies), emerging technologies |
| Security and safety | Healthcare cybersecurity intelligence (14 threat categories, described defensively), cyber defense center (31 controls mapped to HHS CPGs and NIST CSF 2.0), physical security, patient safety (14 practices), incident case studies (12, including Change Healthcare 2024), regulatory intelligence (35 documents with legal status and verification date), emergency preparedness, resilience |
| Research and simulation | Simulation laboratory (5 synthetic models: hospital surge, supply disruption, inventory dynamics, network redundancy, EHR downtime recovery), research index (OpenAlex), **Disease Intelligence Graph integration** |
| Learn | Learning academy (20 courses, 60 lessons, 88 quiz questions), reports and shareable collections |
| Data and platform | Source registry and datasets, **interoperability endpoints** for the 16-sector platform; plus the Healthcare Intelligence Assistant and the private security maturity self-assessment |

Real data loaded today: CMS National Health Expenditure Accounts (1960–2025), CMS Care Compare hospital counts aggregated to state, Census County Business Patterns (2022–2023), BLS employment and price series, CDC BRFSS state prevalence (2019–2025), OpenAlex publications, and the Disease Intelligence Graph SSSOM evidence with MONDO term records. What is **not** loaded (bed capacity, survey-based insurance coverage rates, EHR adoption, breach counts, occupational workforce) is listed in [IMPLEMENTATION_PLAN.md](IMPLEMENTATION_PLAN.md) and shown in the app as "not available" rather than estimated.

## Quick start

Requirements: [uv](https://docs.astral.sh/uv/) (it installs Python 3.11 for you), Node 22 and pnpm.

```bash
pnpm setup        # uv sync, pnpm install, create the database, load seeds and data snapshots
pnpm dev:api      # terminal 1 - API on http://127.0.0.1:8000  (docs at /api/docs)
pnpm dev:web      # terminal 2 - web app on http://localhost:3000
```

No configuration or API key is needed: the default database is a SQLite file at `data/atlas.db` and all data comes from snapshots committed under `data/seeds/`. To use PostgreSQL or an AI model for the assistant, copy `.env.example` to `.env`.

```bash
ATLAS_DATABASE_URL=postgresql://localhost/atlas uv run atlas migrate && uv run atlas seed
docker compose up --build      # PostgreSQL + API + web (see infrastructure/README.md for its status)
```

To get an administrator account, set `ATLAS_BOOTSTRAP_ADMIN_EMAIL` before registering with that address, or run `uv run atlas set-role <email> administrator`.

Refreshing data: `uv run atlas ingest <nhe|hospitals|cbp|bls|brfss|openalex|dig>` writes a new dated snapshot that waits in the review queue until an administrator publishes it.

## Tests

```bash
pnpm test:api     # 92 pytest tests: rules, parsers, API, interop, MONDO integration, auth, privacy isolation
                  #   (SQLite by default; set ATLAS_TEST_DATABASE_URL to run on PostgreSQL)
pnpm test:web     # 12 Vitest unit tests
pnpm test:e2e     # 96 Playwright tests: 58 routes, 9 key flows, axe accessibility (light and dark), mobile layout
pnpm typecheck && uv run ruff check .
uv run python scripts/verify_sources.py --wayback   # check every cited source URL; writes docs/SOURCE_VERIFICATION.md
```

To run the end-to-end tests against a particular Chromium build, set `ATLAS_E2E_CHROMIUM=/path/to/chrome`.

## Repository layout

```
apps/api            FastAPI application, CLI (`atlas`), seed loader; routers: public, healthcare, interop, interactive, private
apps/web            Next.js application (App Router)
packages/sector-core   settings, database models, publication workflow, disclosure rules, sector and content registry
packages/ui, types, visualizations   shared React primitives, TypeScript contracts, chart/map/graph components
services/ingestion  source adapters and validation      services/analytics   observation queries, assessment scoring
services/knowledge-graph  graph builder                 services/simulation  simulation models
services/research   search index and assistant
data/seeds          registry, content (YAML), MONDO mapping decisions and dated data snapshots      data/synthetic  fictional examples
database/migrations Alembic migrations                   database/schemas    exported PostgreSQL schema
tests/api, tests/e2e    automated tests                  infrastructure      Dockerfiles
docs                design system, integration notes, source verification report, screenshots, project page
```

## Documentation

[ARCHITECTURE.md](ARCHITECTURE.md) · [IMPLEMENTATION_PLAN.md](IMPLEMENTATION_PLAN.md) (status of everything, including what is unfinished) · [INTEROPERABILITY.md](INTEROPERABILITY.md) · [docs/DISEASE_INTELLIGENCE_INTEGRATION.md](docs/DISEASE_INTELLIGENCE_INTEGRATION.md) · [METHODOLOGY.md](METHODOLOGY.md) · [DATA_SOURCES.md](DATA_SOURCES.md) · [DATA_DICTIONARY.md](DATA_DICTIONARY.md) · [docs/SOURCE_VERIFICATION.md](docs/SOURCE_VERIFICATION.md) · [DISCLOSURE_POLICY.md](DISCLOSURE_POLICY.md) · [SECURITY.md](SECURITY.md) · [PRIVACY.md](PRIVACY.md) · [CONTRIBUTING.md](CONTRIBUTING.md) · [CHANGELOG.md](CHANGELOG.md) · [docs/DESIGN_SYSTEM.md](docs/DESIGN_SYSTEM.md)

## Important notices

Educational and research use. Not medical, legal, safety, security or compliance advice; in an emergency call 911. Statistics are dated observations from the cited sources with the limitations stated beside them; verify against the source before relying on a figure. The maturity self-assessment is a platform-specific educational tool, not an HHS, OCR, CISA or NIST assessment, a certification or a HIPAA compliance determination. The MONDO mappings are AI-assisted and machine-verified but have not been reviewed by a clinical terminologist.
