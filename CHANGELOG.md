# Changelog

## 0.1.0 — 2026-12-20 (unreleased)

First working version of the Healthcare and Public Health Intelligence Atlas (CISA Sector 12), built on the Chemical Intelligence Atlas skeleton (architecture, design system, publication workflow and disclosure layer carried over; all sector content, data and modules replaced).

### Added
- Ingestion adapters for CMS National Health Expenditure Accounts, CMS Care Compare hospital listings (aggregated to state in memory), Census County Business Patterns (NAICS 62 and health-related industries), BLS employment and price series, CDC BRFSS state prevalence, OpenAlex, and the Disease Intelligence Graph SSSOM evidence with MONDO term records from EBI OLS. Committed snapshots dated 2026-12-20: 23,561 observations in 7 datasets.
- Seed content: 60 NAICS categories, 10 segments, 20 care settings, 12 payer programs, 15 public health programs, 17 conditions, 21 health IT standards, 30 technologies, 10 administrative journeys (75 steps), 14 threat categories, 31 security controls, 14 patient-safety practices, 32 guidance topics, 12 incident case studies, 35 regulatory documents (117 version entries), 35 organisations, 20 courses (60 lessons, 88 quiz questions), a 13-domain security maturity template, 15 cross-sector dependencies and a 27-category medical supply chain. Knowledge graph: 700 nodes and 3,963 edges, 0 dangling references.
- 17 reviewed condition-to-MONDO mappings, published only when verified against MONDO 2026-12-01.
- API: `routers/healthcare.py` (spending, hospitals, public health indicators, workforce, prices, disease intelligence) and `routers/interop.py` (manifest, graph, regulations, controls, threats, dependencies, datasets, SSSOM export) for the future 16-sector platform.
- Next.js application with 39 modules in 8 groups, including interactive administrative journeys, the BRFSS explorer, payer mix and NHE trends, hospital statistics, the Disease Intelligence page and the interoperability page.
- Hospital surge simulation (Monte Carlo daily census) alongside four relabelled models.
- `scripts/verify_sources.py` and `docs/SOURCE_VERIFICATION.md`.
- Documentation: `INTEROPERABILITY.md`, `docs/DISEASE_INTELLIGENCE_INTEGRATION.md`; README, architecture, methodology, disclosure policy, plan and data docs rewritten for the sector.
- Test suites: 92 API tests (SQLite and PostgreSQL), 12 unit tests, 96 end-to-end, accessibility and mobile tests.

### Fixed during verification
- The search index now notices records withdrawn from publication outside the review workflow (found by a new test).
- The assistant now declines personal medical-advice questions on the retrieval path, not only on the generative path.
- Knowledge-graph legend and type filter used the chemical node families; the "threats and controls" filter returned nothing.
- Detail pages and the journey stepper overflowed horizontally on phones.
- `scripts/verify_sources.py` treated servers that answer HEAD with 404 as broken; it now confirms with GET. One source (Ascension's incident page) was removed by its publisher and is now cited through its Internet Archive capture.
- Level percentages (for example health spending as a share of GDP) were shown with a "+" sign; change values now use a separate `percent-change` unit.

## Chemical Intelligence Atlas 0.1.0 — 2026-12-15 (inherited skeleton)

First working version.

### Added
- FastAPI backend with a 49-table schema, Alembic migration, SQLite and PostgreSQL support, and the `atlas` CLI (migrate, seed, ingest, review, set-role, serve).
- Publication workflow, data classifications, role-based access and a server-side disclosure layer.
- Ingestion adapters for Census County Business Patterns, BLS, FAOSTAT, EPA TRI, PubChem, OpenAlex and Census international trade (the last not yet run), with validation, versioned snapshots and a review queue.
- Seed content: 55 industries, 54 chemicals, 49 security controls, 29 technologies, 13 threat categories, 15 process-safety topics, 38 guidance topics, 12 incident case studies, 20 regulatory documents, 69 organisations, 24 courses; knowledge graph of 546 nodes and 2,625 edges.
- Next.js application with 36 modules: dashboard, taxonomy, encyclopedia with 3D structures, state atlas, knowledge graph, supply chain, cross-sector explorer, statistics explorers, security and safety libraries, simulation laboratory, research index, academy, reports and sharing, assistant, private self-assessment, data registry, administration.
- Accounts with sessions, CSRF protection, rate limiting, audit log and account deletion.
- Test suites: 68 API tests, 12 unit tests, 84 end-to-end, accessibility and mobile tests.
- Documentation set, CI workflow (passing on GitHub Actions) and a Docker Compose stack (not yet run).
- README screenshots (`scripts/capture-screenshots.mjs`) and a static project page for GitHub Pages (`docs/index.html`).

### Fixed during verification
- Region code columns were too narrow for census-region codes on PostgreSQL.
- Charts could take their first paint with light-theme colours in dark mode.
- The assistant's request screen missed some instruction-override phrasings.
- Small touch targets in related-link lists; horizontal overflow on the overview page at phone width.
- Uvicorn's access log recorded query strings; it is now disabled in favour of the path-only structured log.
- Deleting an account now also deletes that user's published collections.
- A fresh clone could not build the web app because `apps/web/public/` did not exist (found by the first CI run).
- Radar chart axis labels were clipped in narrow cards; long names now wrap.
