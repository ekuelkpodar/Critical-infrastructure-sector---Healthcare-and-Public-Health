# Implementation plan and status

Source of truth for what is **done and tested**, **done but not fully tested**, **pending** and **blocked** in the Healthcare and Public Health Intelligence Atlas (CISA Sector 12). Last updated 2026-12-20.

Legend: ✅ implemented and covered by automated tests · 🟡 implemented, checked by hand or only partly tested · ⬜ not implemented · ⛔ blocked on something external.

## Brief and blueprint

The request referred to a specification file, `Healthcare-and-Public-Health-Atlas-Claude-Code.md`, which was not present in this repository or in either reference repository. The Chemical Intelligence Atlas (sector 1) was therefore used as the architectural, visual and functional blueprint, and the modules named in the request (hospitals, health systems, outpatient, public health, economics, insurance, medical technology, EHR, interoperability, statistics, geography, administrative journeys, knowledge graph, cyber defense, regulatory intelligence, simulation, academy, Disease Intelligence Graph integration and platform interoperability) define the scope below. If the specification file turns up, compare it against this plan.

## Verification performed (2026-12-20)

| Check | Result |
|---|---|
| `uv run pytest tests/api` on SQLite | 92 passed |
| Same suite on PostgreSQL 16 (`ATLAS_TEST_DATABASE_URL`) | 92 passed |
| `pnpm test:web` (Vitest) | 12 passed |
| `pnpm test:e2e` (Playwright, Chromium, against a production build) | 96 passed: 58 routes render without errors; 9 user flows (overview provenance, search to a condition with its MONDO mapping, journey stepping, atlas URL state, seeded simulation, quiz, guest assessment, assistant answer and refusal, account lifecycle); axe WCAG 2.2 AA scan of 9 pages in light and dark themes with no serious or critical violations; 9 mobile-viewport layout checks and the mobile navigation drawer |
| `pnpm typecheck`, `uv run ruff check .` | clean |
| `pnpm build` (Next.js production build) | succeeds |
| `atlas seed` on a fresh database | 0 warnings, 0 dangling references; 17 of 17 MONDO mappings verified and published |
| `scripts/verify_sources.py --wayback` | 239 distinct source URLs: 233 reachable, 0 broken, 6 blocked by bot protection (Joint Commission ×3, ISO, GitHub's HTML page for the Disease Intelligence Graph repository, and the Internet Archive capture now used for Ascension's removed incident page); archive captures listed for manual confirmation. Report: `docs/SOURCE_VERIFICATION.md` |
| Manual review of screenshots | Overview, condition, journey, economy, atlas, graph, disease intelligence, cyber defense, simulation, assessment and regulations pages |

Not verified: Docker images and `docker compose up` (no Docker daemon in the authoring environment); GitHub Actions on this repository (the workflow is unchanged from the blueprint and has not run here yet); Firefox and Safari; screen-reader testing; the generative assistant path (no API key configured, so only the retrieval path is tested); load testing.

## Phase 1 — Foundation

| Item | Status |
|---|---|
| Monorepo (uv + pnpm workspaces), settings, CLI (`migrate`, `seed`, `ingest`, `review`, `set-role`, `serve`) | ✅ |
| Schema: 48 tables + 6 healthcare views (expenditure, care capacity, population health, workforce, prices, economic indicators), including `ontology_mappings`, `admin_journeys`, `payer_programs`, `public_health_programs`, `conditions` and `health_it_standards`; Alembic migration; SQLite and PostgreSQL | ✅ |
| Publication workflow, classifications, roles; disclosure layer (state geography, entity allow-list, minimum cell size 3, field deny-list) | ✅ |
| Source registry (258 sources, 7 datasets, 13 metrics) and seed loader | ✅ |
| Applied Insight design system, app shell ("Sector 12 of 16"), 8 groups / 39 modules, breadcrumbs, command palette, light/dark, guided tour | ✅ (tour: 🟡 manual only) |
| CI workflow | 🟡 present, not yet run on this repository |
| Docker Compose, Dockerfiles | 🟡 written, **not run** |

## Phase 2 — Care delivery, economics and statistics

| Item | Status |
|---|---|
| National overview: 18 KPIs (spending, coverage, care delivery, workforce, prices) with definition, value, unit, period, source, verification date, methodology and limitations; 5 indicators shown as not available | ✅ |
| Healthcare economics: NHE 1960–2025 by service and payer, per capita, share of GDP; payer mix and trends | ✅ |
| Hospitals and health systems: Care Compare counts by type, ownership and emergency services, by state | ✅ |
| Outpatient, post-acute, care-setting taxonomy (20 generic settings), 10 segment profiles | ✅ |
| Insurance and payers (12 programs) | ✅ |
| Public health (15 programs) and conditions (17, each with a BRFSS trend where the question exists) | ✅ |
| Workforce (BLS CES monthly, CBP annual) and prices (CPI medical care, PPI) | ✅ |
| National statistics explorer and CSV export with provenance | ✅ |
| Geographic atlas: state choropleth for CBP, hospital counts and BRFSS layers, ranking, region panel, accessible table | ✅ |
| Industry classification (60 NAICS categories: sector 62 and health-related codes elsewhere) | ✅ |
| Staffed beds and occupancy (AHA or HCRIS cost reports) | ⬜ not available — HCRIS is facility-level and would need aggregation with suppression |
| Survey-based insurance coverage rate (ACS / NHIS) | ⬜ not available — the Census Data API now requires a key; BRFSS "no health coverage" is shown instead and labelled |
| EHR adoption (ASTP/ONC), breach counts (HHS OCR breach portal), workforce by occupation (BLS OEWS) | ⬜ not available |
| NHE projections, state health expenditure accounts, Medicare/Medicaid enrolment series | ⬜ |

## Phase 3 — Health technology and administrative journeys

| Item | Status |
|---|---|
| Medical technology, EHR, health IT systems (30 technologies in six layers), emerging technologies | ✅ |
| Interoperability and standards (21 standards: FHIR, HL7 v2, CDA, X12, NCPDP, DICOM, terminologies, Direct, USCDI, TEFCA and others) with stewards | ✅ (steward recorded as unknown for DICOM and Direct Secure Messaging) |
| Interactive administrative journeys: 10 journeys, 75 steps, each step with actor, information exchanged, systems, standards, rules, cyber risks and defensive controls as links; URL-addressable steps | ✅ |

## Phase 4 — Relationships

| Item | Status |
|---|---|
| Knowledge graph (700 nodes, 3,963 edges) with per-edge source, evidence, confidence and review date; filters, search, neighbourhoods, 5 guided paths, list view, JSON export | ✅ |
| Medical supply chain: 27 categories, 41 links with evidence status, 7 resilience strategies | ✅ |
| Cross-sector dependencies (15, with direction) for all 16 sectors | ✅ |
| Quantified flows | ⬜ widths are uniform and labelled as such |

## Phase 5 — Security, safety, resilience and regulation

| Item | Status |
|---|---|
| Cybersecurity intelligence (14 threat categories with care-delivery consequences), cyber defense center (31 controls mapped to HHS CPGs and NIST CSF 2.0) | ✅ |
| Physical security, emergency preparedness, resilience (32 guidance topics) | ✅ |
| Patient safety (14 practices; Swiss-cheese, medication-error bow-tie, medication-safety layers, ISMP hierarchy diagrams) | ✅ |
| Incident library (12 case studies, 40 lessons with evidence status) | ✅ |
| Regulatory intelligence (35 documents, 117 version entries, legal status + verification date; proposed rules flagged as not in force) | ✅ |
| Private maturity self-assessment (13 domains, 52 practices aligned with HHS CPGs and 405(d) HICP; radar, roadmap, guest and saved modes) | ✅ |

Content in this phase is original educational summary text citing public sources, drafted with AI assistance. It has **not** been reviewed by clinicians, health-information professionals, security practitioners or counsel; that review is a prerequisite for relying on it.

Facts flagged for re-verification before release (fast-moving at the 2026-12-20 review): the status of the HIPAA Security Rule proposal (no final rule; final action listed for 2027 in the regulatory agenda); CIRCIA reporting requirements (not in effect); the current version of FDA's premarket cybersecurity guidance (a revision dated February 2026 is cited); ASTP/ONC HTI rules after HTI-1 (HTI-5 is cited as October 2026); CMS interoperability and prior-authorization compliance dates; and program-specific rules in the payer and public-health records.

## Phase 6 — Research, simulation and learning

| Item | Status |
|---|---|
| Disease Intelligence Graph integration: read-only, pinned DIG commit, MONDO labels verified against EBI OLS, 17 reviewed mappings with evidence, deep links, SSSOM export, graph `MAPPED_TO` edges | ✅ (mappings: 🟡 AI-assisted curation, **no human terminologist review yet**; see `docs/DISEASE_INTELLIGENCE_INTEGRATION.md`) |
| Simulation lab: hospital surge (Monte Carlo), supply disruption (Monte Carlo), inventory dynamics (system dynamics), network redundancy, EHR-downtime recovery (discrete-event); seeds, uncertainty bands, scenario comparison, sensitivity over defensive levers, CSV/JSON export | ✅ |
| Agent-based modelling, forecasting, optimisation | ⬜ listed as planned in the UI |
| Research index (60 OpenAlex records in 10 themes) | ✅; 🟡 relevance — queries are topical and citation-ranked |
| Learning academy: 20 courses, 60 lessons, 88 quiz questions, server-checked quizzes, browser-stored progress | ✅ |
| Healthcare Intelligence Assistant: retrieval mode with citations and request screening (hazardous procedures, attacks on devices and clinical networks, targeting, health-record lookups, personal medical advice, prompt injection) | ✅ |
| Assistant: generated answers via the Anthropic API | 🟡 implemented, **never exercised** (no key) |
| Semantic (embedding) search | ⬜ TF-IDF only |

## Phase 7 — Platform interoperability, sharing and administration

| Item | Status |
|---|---|
| `/api/v1/interop/*`: manifest, graph, regulations, controls, threats, dependencies, datasets, SSSOM; schema version 1.0.0; documented in `INTEROPERABILITY.md` | ✅ (endpoints and disclosure tested; 🟡 not yet consumed by the unified platform, Network Dynamics Engine, Regulatory Intelligence Knowledge Graph, Cloud Ontologies, AEGIS-T2A or the Autonomous Cyber Defense platform, none of which is in this repository) |
| Accounts, sessions, CSRF, roles, rate limiting, audit log, account deletion | ✅ |
| Review queue and publication (CLI and `/admin`) | ✅ |
| Share links with URL state, citations, print briefs, chart SVG/PNG/CSV, public collections restricted to public routes | ✅ (chart image export 🟡 manual) |
| Source verification script and report | ✅ |
| Project page (`docs/index.html`) with screenshot tour | 🟡 static page written; GitHub Pages not yet enabled for this repository. There is no hosted live demo (the app needs its API and database) |
| Password reset, e-mail verification, MFA; shared rate-limit store; background jobs | ⬜ |
| OpenAPI → TypeScript generation | ⛔ `openapi-typescript` does not run under TypeScript 7; hand-written types are used |

## Known limitations

- Statistical coverage is national and state-level only, from seven datasets. There is no capacity (beds), quality, utilisation or outcomes data.
- The BRFSS "United States" value is a median of states, not a national estimate.
- CBP excludes most government establishments, so public hospitals and health departments are under-represented; 2022 and 2023 sit on different NAICS vintages and only identical codes are loaded.
- Care Compare counts only hospitals listed on Care Compare.
- Hospital-count suppression is a single small-cell rule with no complementary suppression.
- Unused schema tables carried over from the blueprint: `reports`, `bookmarks`.
- Data snapshots are dated 2026-12-20; nothing refreshes them automatically.
- Regulatory statuses were verified on 2026-12-20 and will go stale; each page shows its verification date.

## Next steps, in priority order

1. Human review of the 17 MONDO mappings and of the regulatory, clinical-adjacent and security content; re-verify the flagged facts above.
2. Run CI on GitHub and `docker compose up --build`; fix whatever they reveal.
3. Add capacity and coverage data: HCRIS cost-report beds aggregated to state with suppression; ACS or NHIS coverage with a Census API key.
4. Add OCR breach-portal counts aggregated to state and year, OEWS occupational employment, and ASTP/ONC adoption indicators.
5. Enable GitHub Pages for `docs/` once the repository is public.
6. Exercise the generative assistant with an API key, including adversarial prompts.
7. Connect a first consumer (the unified platform or the Network Dynamics Engine) to `/interop` and freeze schema 1.0.
