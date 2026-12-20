# Architecture

## Shape of the system

```
Browser ──► Next.js (apps/web, port 3000) ──/api/* rewrite──► FastAPI (apps/api, port 8000) ──► PostgreSQL or SQLite
              server components fetch the API;                 routers: public / healthcare / interop / interactive / private
              client components call /api through the rewrite  services: ingestion, analytics, knowledge-graph, simulation, research
```

The browser only ever talks to the web origin; Next.js proxies `/api/*` to the API. That keeps cookies first-party, lets the Content-Security-Policy stay at `connect-src 'self'`, and means there is one public hostname.

## Backend

| Package | Responsibility |
|---|---|
| `packages/sector-core` | Settings (`ATLAS_*` env), SQLAlchemy models (48 tables, 6 views), engine/session, **publication workflow** (`publication.py`), **disclosure rules** (`disclosure.py`), sector registry (`sectors.py`), content-type and vocabulary registry (`registry.py`: `CONTENT_TYPES`, `ENTITY_TYPES`, `REL_TYPES`) |
| `services/ingestion` | One adapter per source (`nhe`, `cms_hospitals`, `cbp`, `bls`, `brfss`, `openalex`, `dig`). Each has a pure `parse_*`/`aggregate_*` function and a `fetch()` that returns a `Snapshot`. `core.py` validates records and loads a snapshot as an immutable dataset version. `dig` reads the Disease Intelligence Graph SSSOM file at a pinned commit and MONDO term records from EBI OLS (read-only) |
| `services/analytics` | Observation queries with provenance (`observations.py`), assessment scoring (`assessment.py`) |
| `services/knowledge-graph` | Builds graph nodes and edges from published content at seed time; every edge carries source, evidence, confidence and review date |
| `services/simulation` | Five seeded models on fictional systems (hospital surge and supply disruption as Monte Carlo, inventory system dynamics, network redundancy, EHR-downtime recovery as discrete-event) plus one-at-a-time sensitivity over defensive levers |
| `services/research` | In-process TF-IDF search index over published content; the assistant (request screening → retrieval → extractive answer, or a generated answer when an API key is configured) |
| `apps/api` | FastAPI app, routers, auth/session/CSRF/rate-limit dependencies, the `atlas` CLI, the idempotent seed loader. `routers/healthcare.py` serves the sector dashboards (spending, hospitals, public health indicators, workforce, prices, disease intelligence); `routers/interop.py` serves the versioned interchange endpoints described in `INTEROPERABILITY.md` |

### Data model in one paragraph

Reference content (industries, care settings, payers, conditions, standards, journeys, controls, regulations, courses, …) lives in typed tables that share a `PublishMixin` (`status`, `classification`, `last_verified`, `source_refs`). All statistics live in **one fact table**, `statistical_observations`: metric × entity × region × period → value, with unit, suppression status, quality flag, coverage note, and foreign keys to the **dataset version** and **source** it came from. Loading new data creates a new `dataset_versions` row; nothing is updated in place, and public queries serve the latest *published* version of each dataset. Six SQL views (`health_expenditure_statistics`, `care_capacity_statistics`, `population_health_statistics`, `workforce_statistics`, `price_statistics`, `economic_indicators`) expose a flat, public-only picture. Reviewed ontology mappings live in `ontology_mappings` (SSSOM-shaped: subject, predicate, object, justification, reviewer, review date, evidence). See `DATA_DICTIONARY.md`.

### Why one fact table

It makes provenance uniform (every number answers "what, where, when, from whom, which version, with what caveats" the same way), makes "missing" a first-class state (NULL value + suppression status), and lets a new dataset appear across the dashboard, atlas, explorers and CSV export without new endpoints.

### Public / private separation

- Public routers apply `public_filter(Model)` (`status == 'published'` and a public classification) to every query and run responses through `scrub()`, which strips a deny-list of field names (coordinates, addresses, and similar) as defence in depth.
- Private data (`user_profiles`, `user_sessions`, `private_assessments`, `assessment_responses`, `saved_views`) is only reachable through `routers/private.py`, always filtered by the session's user id. The search index, knowledge graph, exports and assistant are built exclusively from published public tables and cannot reach private tables.
- Shared collections store *paths*, validated against an allow-list of public routes on write and again on read.

### Ingestion pipeline

Source discovery (registry YAML) → ingestion (rate-limited download with retries and checksums) → validation (known metric, permitted region and entity type, unit, sign, duplicates, missing-vs-suppressed) → normalisation → aggregation (CMS Care Compare lists individual hospitals; the adapter counts them by state, type and ownership in memory and discards every facility attribute) → disclosure review (state cells describing one or two hospitals are suppressed) → storage as a new version (`validated`) → review queue → publication by an administrator. Snapshots committed in `data/seeds/snapshots/` are loaded as published by `atlas seed`, so a fresh clone works offline.

## Frontend

- **Next.js App Router**, React server components for data pages, client components for explorers. All pages render on request (`dynamic = "force-dynamic"`) with a 30-second fetch cache, so the build needs no API and no statistic is baked into a build.
- `packages/ui` — primitives (cards, badges, callouts, tables, provenance card, states). `packages/visualizations` — `EChart` (theme-aware, table view, CSV/SVG/PNG export), `ChoroplethMap` (MapLibre with a bundled state geometry: no tile server, no external requests), `GraphView` (Cytoscape). `packages/types` — API contracts.
- `src/lib/nav.ts` is the single source of truth for the 8 groups and 39 modules (sidebar, breadcrumbs, browse pages, command palette, tests).
- Shareable state lives in the URL (`useUrlState`); guest bookmarks, course progress and guest assessments live in `localStorage` and never leave the browser.
- Generic content modules are built from two components: `Library` (searchable, faceted list) and `ContentDetailPage` (sections, slug fields resolved to labelled links, sources, related records from the knowledge graph). Sector-specific components live in `src/components/hph/` (journey stepper, BRFSS explorer, payer mix, hospital statistics, MONDO card).

## Extending to another sector

Sector identity is data, not code: `sector_core/sectors.py` holds the registry of 16 sectors and a `SectorConfig` for the primary one. This repository implements sector 12, Healthcare and Public Health; sector 1, Chemical, is a separate repository built on the same skeleton. Content, metrics, datasets and sources are seed files. The schema, publication workflow, disclosure layer, graph builder, search, assistant, simulation framework and UI kit are sector-neutral, and the `/interop` endpoints give every sector atlas the same interchange shape for the future unified platform (see `INTEROPERABILITY.md`).

## Technology choices and deviations from the brief

Used as recommended: Next.js, React, TypeScript, Tailwind, Lucide, ECharts, Cytoscape, MapLibre, FastAPI, Pydantic, SQLAlchemy, Alembic, PostgreSQL, Docker Compose, GitHub Actions, Pytest, Vitest, Playwright.

Deliberately not used (yet), and why:

| Recommended | Decision |
|---|---|
| shadcn/ui, TanStack Table, React Flow, D3 | A small in-house kit (`packages/ui`) and ECharts cover the current needs with fewer dependencies. The Sankey and flow views use ECharts; the sortable table is ~100 lines |
| Redis, Celery/queue | Ingestion is a CLI command; the rate limiter is in-process. Needed only when the API runs as several processes |
| pgvector / embeddings | Search and retrieval use an in-process TF-IDF index, which works with no API key and no extension. Adequate for the ~700 content records |
| Neo4j | The graph (700 nodes, 3,963 edges) is stored relationally and served by Cytoscape; `/interop/graph` exports it for graph databases |
| PostGIS, DuckDB, Polars | State-level choropleths need no spatial database; data volumes are small |
| Object storage | Snapshots are JSON files in the repository |

These are recorded as pending options in `IMPLEMENTATION_PLAN.md`, not as completed work.
