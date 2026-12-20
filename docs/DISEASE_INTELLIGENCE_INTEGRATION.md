# Disease Intelligence Graph integration

The Atlas connects to the [Disease Intelligence Graph](https://github.com/ekuelkpodar/Disease-Intelligence-Graph) (DIG) as a **read-only research integration**. The two applications share one identifier space, the [MONDO Disease Ontology](https://mondo.monarchinitiative.org/). The Atlas never writes to DIG, never calls it at request time and never imports its clinical content.

## What flows where

```
DIG repository (pinned commit)                 EMBL-EBI Ontology Lookup Service (OLS4)
  reports/mappings/icd10_mondo.sssom.tsv          MONDO term records: label, obsolescence, release
            │                                                  │
            └──────────── atlas ingest dig ────────────────────┘
                                  │  keeps only the SSSOM rows whose ICD-10 subject is an Atlas condition code,
                                  ▼  plus the term record for every MONDO class the Atlas maps to
          data/seeds/snapshots/dig-mondo-mappings/<date>.json         (evidence snapshot, committed)
                                  │
data/seeds/integrations/mondo_mappings.yaml ──► atlas seed ──► ontology_mappings table ──► public API, UI, SSSOM export
  (editorial mapping decisions)                    publishes a mapping only if it is reviewed, its MONDO
                                                   label matches the ontology release and the class is not obsolete
```

| Item | Value in the committed snapshot |
|---|---|
| DIG commit | `7c84e04c8787c301ec8c612f50967d9b7336d235` (pinned in `services/ingestion/atlas_ingestion/dig.py`) |
| SSSOM file | `reports/mappings/icd10_mondo.sssom.tsv`: 1,297 rows read, 32 kept |
| MONDO release used to verify labels | 2026-12-01 (from OLS) |
| MONDO terms verified | 42 |
| Atlas mappings | 17 conditions, all `reviewed` and published: 13 `skos:exactMatch`, 4 `skos:closeMatch` |

## Mapping decisions

Each Atlas condition (a BRFSS or surveillance topic, such as "adults ever told they have diabetes") maps to one MONDO class. Where the survey or surveillance concept is wider or narrower than the closest MONDO class, the predicate is `skos:closeMatch` and the comment says why:

| Atlas condition | MONDO class | Predicate | Why not exact |
|---|---|---|---|
| Coronary heart disease | MONDO:0005010 coronary artery disorder | close | BRFSS asks about angina *or* coronary heart disease |
| Hypertension | MONDO:0005044 hypertensive disorder | close | Survey self-report of being told of high blood pressure |
| Arthritis | MONDO:0005578 arthritic joint disease | close | BRFSS groups arthritis, gout, lupus and fibromyalgia |
| Opioid use disorder | MONDO:0005530 opiate dependence | close | MONDO's nearest class is dependence |

The full list, with the ICD-10 basis and the DIG SSSOM rows that support each decision, is on the **Disease Intelligence** page (`/disease-intelligence`), on each condition page, and in the API.

## Review status: please read

The mappings are marked `reviewed` with the reviewer **"Applied Insight editorial (AI-assisted curation; labels checked against EBI OLS)"**. That means the identifiers and labels were checked automatically against OLS, and the DIG SSSOM rows were used as evidence. **No clinical terminologist has reviewed them.** Before the mappings are relied on for research, a qualified person should review `data/seeds/integrations/mondo_mappings.yaml`. To withhold any mapping, set its `review_status` to `proposed` and re-run `atlas seed`: it disappears from every public surface (`unreviewed_count` on `/disease-intelligence` reports how many are withheld).

## Where it appears

- **API**: `GET /api/v1/disease-intelligence` (all mappings, conditions with and without a mapping, snapshot metadata); `GET /api/v1/conditions/{slug}/mappings`; `GET /api/v1/interop/mappings.sssom.tsv` (SSSOM TSV for other tools).
- **UI**: `/disease-intelligence` (the integration page), the "Disease ontology" card on every condition page, and `OntologyClass` nodes in the knowledge graph (`MAPPED_TO` edges).
- **Deep links**: each mapping links to `https://diseaseintelligencegraph.com/#/disease/<MONDO curie>` and to the MONDO term page on OLS.

## Guarantees

- Read-only: the adapter issues GET requests to a pinned raw-file URL and to OLS, and nothing else.
- Reproducible: the commit is pinned and the evidence rows are committed in the snapshot. Bumping the commit is a deliberate change that needs re-review.
- No clinical use: the integration links surveillance topics to ontology classes for research navigation. It does not provide diagnosis, treatment or risk information, and the UI says so.
- No patient data: neither application holds patient-level records in this integration.

## Refreshing

```bash
uv run atlas ingest dig            # writes a new dated snapshot (validated, waits in the review queue)
uv run atlas review                # an administrator approves it
uv run atlas seed                  # re-checks every mapping against the new term records
```

If a MONDO class is made obsolete or relabelled in a later release, the seed loader withholds that mapping and reports it as a warning, so it cannot silently drift.
