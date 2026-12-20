# Methodology

## Principles

1. **Observed, dated, sourced.** Every statistic is an observation published by a named source for a stated period. The Atlas stores it with that period and never relabels it as "current".
2. **No invention.** The platform does not estimate, interpolate, forecast or back-fill missing values. An indicator without verified data is shown as *not available*, with the reason.
3. **Missing is not zero.** A withheld or absent value is stored as NULL with a suppression status and is rendered as a dash, excluded from totals and rankings, and drawn in a separate "no data" colour on maps.
4. **Like with like.** Figures from different programs are never combined into one series, even when they share a name.

## Indicators and their caveats

- **National health expenditure (CMS National Health Expenditure Accounts, 1960–2025).** Calendar-year spending in nominal dollars (not adjusted for inflation), by type of service and by source of funds, plus per capita spending and the share of GDP, as published by the CMS Office of the Actuary. The most recent year is subject to revision in the next release; each release is loaded as a new dataset version. Payer categories follow the NHE definitions (for example "private health insurance" includes employer and individual-market premiums net of administration), which differ from survey-based coverage categories. CMS publishes zero for programmes in years before they existed; those zeros are kept and annotated.
- **Hospitals listed (CMS Care Compare, Hospital General Information).** A count of hospitals listed on Care Compare, by state, hospital type and ownership, and the number reporting emergency services. The listing covers hospitals that participate in Medicare and appear on Care Compare; it is not the American Hospital Association's universe and does not measure beds or capacity. The national total includes U.S. territories; state figures cover the 50 states and DC. The source lists individual hospitals; the Atlas counts them in memory and stores only the counts.
- **Establishments, employment, payroll (County Business Patterns, 2022 and 2023).** Establishments with paid employees, mid-March employment and annual payroll for NAICS 62 health care industries and selected health-related industries classified elsewhere (pharmaceutical and medical device manufacturing, drug and medical supply wholesalers, direct health insurers). CBP applies noise infusion and withholds some cells; source flags are preserved. 2022 uses the NAICS 2017 basis and 2023 the NAICS 2022 basis; only codes that are identical in both are loaded, so pharmacies (whose code changed) are excluded. CBP excludes most government-operated establishments, so public hospitals are under-represented.
- **Change indicators** (for example percent change in establishments) are computed only between two observations of the same metric from the same program, are stored with an interval period and use the `percent-change` unit, which is shown with a sign.
- **Employment and prices (BLS, 2017–2026).** Current Employment Statistics monthly employment for health care (NAICS 621–623), seasonally unadjusted; CPI-U medical care indexes; producer price indexes for hospitals, physician offices, nursing care and laboratories. Index levels are relative to each series' base period and are not comparable across series. Recent months are preliminary and are revised; each refresh is a new dataset version.
- **Self-reported prevalence (CDC BRFSS, 2019–2025).** Crude prevalence among adults 18+ for selected questions (diabetes, coronary heart disease, stroke, COPD, current asthma, kidney disease, depression, obesity, arthritis, high blood pressure, smoking, no health coverage, cost barriers, no personal provider and others), with the 95% confidence interval and unweighted sample size kept in the note. **The "United States" BRFSS figure is the median of participating states and territories, not a national estimate**, and is labelled as such. These are survey estimates of adults reporting a diagnosis, not counts of diagnosed cases. Some questions are asked only in some years (for example high blood pressure in odd years), and question wording changes break comparability; missing years stay missing.
- **Research index (OpenAlex).** Bibliographic metadata only; see below.

Different programs are never merged: CMS hospital counts and CBP establishment counts measure different things, NHE spending and BLS prices are separate series, and the BRFSS median is never mixed with a national estimate from another survey. Indicators the sector would want but that are not loaded (staffed beds and occupancy, survey-based insurance coverage rates, EHR adoption, reported breaches, workforce by occupation) are shown on the overview as **not available**, with the reason.

## Disclosure control

State is the finest geography. Platform-computed cells built from fewer than three reporting units are suppressed (147 state cells in the current hospital-count snapshot); cells withheld by the source stay withheld. A zero is published because it describes no facility. No complementary-suppression analysis is performed beyond this rule, which is a known limitation recorded in the plan.

## Content

Explanatory content (care settings, payers, programs, conditions, standards, technologies, journeys, controls, regulations, incidents, courses) is original summary text written for the Atlas, each record citing registry sources. Standards are summarised, never reproduced. Incident case studies report findings from official statements and investigations and separate documented facts from unknowns. Regulatory entries record a legal status and the date it was last verified; proposed rules (for example the January 2025 HIPAA Security Rule proposal) and enacted-but-not-effective requirements (CIRCIA reporting) are recorded as such. Administrative journeys describe typical, generic workflows for education; they are not the process of any particular organisation or payer.

Content was drafted with AI assistance and checked against the cited sources and, for source URLs, by `scripts/verify_sources.py`. It has **not** been reviewed by clinicians, health-information professionals or counsel.

## Ontology mappings

Conditions map to MONDO classes through an SSSOM-shaped record: predicate (`skos:exactMatch` or `skos:closeMatch`), justification (`semapv:ManualMappingCuration`), reviewer, review date and evidence. The evidence is the Disease Intelligence Graph's ICD-10-to-MONDO SSSOM rows at a pinned commit and the MONDO term record from EBI OLS. A mapping is published only when it is marked reviewed **and** its MONDO label matches the ontology release **and** the class is not obsolete. See `docs/DISEASE_INTELLIGENCE_INTEGRATION.md`.

## Knowledge graph

Nodes are published records and categories; edges are derived from the cross-references in the seed content. Each edge stores its source, an evidence statement, a confidence level, a verification status and a review date. Supply-chain and cross-sector edges link **categories** (industries, product classes, care settings, sectors), labelled *documented*, *widely accepted* or *illustrative*; widths in diagrams are uniform because no flow quantities are loaded.

## Simulations

All five models are synthetic teaching models on fictional systems with abstract units (a fictional hospital, a fictional drug supply network, a fictional EHR downtime). None is calibrated to, or can be pointed at, a real facility. Results depend on the stated assumptions, are reproducible from the seed, and are labelled synthetic in the UI and in exports. Monte Carlo outputs show the median with a 5th–95th percentile band. Sensitivity analysis varies defensive levers one at a time (for example surge beds, elective deferral, reserve inventory, redundant links, downtime staffing); the models do not search for damaging scenarios.

## Maturity self-assessment

Thirteen domains, four practices each, rated 0–5 (0 = not assessed). A domain score is the mean of its **rated** practices; unrated practices are excluded rather than counted as zero. The overall score is the mean of rated domains. The roadmap lists practices at level 1 ("Now"), level 2 ("Next") and level 3 without confirmed evidence ("Later"). The baseline shown on the radar chart (level 3) is illustrative. The domains are aligned with the HHS Cybersecurity Performance Goals and the 405(d) Health Industry Cybersecurity Practices, but this is an educational instrument designed for this platform: it is not an HHS, OCR, CISA or NIST assessment, a certification, or a HIPAA compliance determination.

## Assistant

Requests are screened for unsafe or out-of-scope intent (including requests for medical advice about a person, lookups of individuals' health information, attacks on medical devices or health IT, and biological or chemical weapons), then answered from the top-ranked passages of published Atlas content. Without an API key the answer is the passages themselves; with one, a model writes a short answer restricted to those passages and must cite them. Citations are registry sources attached to the retrieved records, so they cannot be invented. Retrieved text is treated as data, not instructions.

## Research index

Publications are retrieved from OpenAlex by fixed topic queries and ranked by citation count. This is a bibliographic convenience, not a systematic review: some highly cited results are only loosely related to the sector, and inclusion is not endorsement.
