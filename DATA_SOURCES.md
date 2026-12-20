# Data sources

_Generated from the source registry by `scripts/generate_data_docs.py`; edit `data/seeds/sources.yaml`, not this file._

Every statistic and every content record in the Atlas cites one or more of the sources below. A source being listed does **not** mean all of its data is loaded: the **Datasets** table shows exactly what is in the database, and the status column is the truth about coverage.

## Datasets

| Dataset | Source | Status | Version (retrieved) | Rows | Update frequency | Coverage | Limitations |
|---|---|---|---|---|---|---|---|
| **BLS health care employment and price series** (`bls-healthcare-series`) | BLS Public Data API | Loaded | 2026-12-20 | 1,785 | Monthly | United States, monthly, January 2017 onward | CES figures are sample-based estimates and are revised. CPI medical care measures out-of-pocket prices paid by urban consumers and the retained-earnings approach to health insurance, not total spending. Index base periods differ between series. |
| **BRFSS state prevalence estimates (selected indicators)** (`cdc-brfss-state-indicators`) | Behavioral Risk Factor Surveillance System | Loaded | 2026-12-20 | 5,330 | Annual | States and DC, survey years 2019 onward | Self-reported telephone survey; crude (not age-adjusted) prevalence, so states with older populations show higher values for age-related conditions. Questionnaire changes affect trends. The 'US' figure is the median of participating jurisdictions, not a national estimate. Estimates withheld by CDC are stored as suppressed. |
| **County Business Patterns - health care industries by state** (`census-cbp-healthcare`) | County Business Patterns | Loaded | 2026-12-20 | 6,864 | Annual | United States and states, reference years 2022 and 2023 | CBP excludes most government employers (public hospitals run by governments are largely out of scope) and self-employed persons. Values may include noise infusion (flagged). 2022 is on a NAICS 2017 basis and 2023 on NAICS 2022; only codes identical in both are used. |
| **Disease Intelligence Graph mapping evidence and MONDO term verification** (`dig-mondo-mappings`) | Disease Intelligence Graph | Loaded | 2026-12-20 | 32 | On demand (re-review required when the pinned commit changes) | DIG commit 7c84e04c; MONDO release as recorded in the snapshot | DIG's ICD-10 mapping set uses oboInOwl:hasDbXref and skos:narrowMatch with unspecified matching justification; it is evidence for, not a substitute for, the Atlas's reviewed mappings. Research use; not for clinical decisions. |
| **Healthcare and public health research works (OpenAlex)** (`openalex-healthcare-works`) | OpenAlex | Loaded | 2026-12-20 | 136 | On demand | Retrieved 2026-12-20 | Automated selection by keyword and citation count; some results are only loosely related to the theme. Inclusion is not an endorsement. |
| **Hospitals listed on Care Compare, by state, type and ownership** (`cms-hospitals-by-state`) | Provider Data Catalog (Care Compare) | Loaded | 2026-12-20 | 936 | CMS refreshes Care Compare files several times a year | Snapshot of the file last modified 2026-10-26 | Counts hospitals listed on Care Compare, which is not the same as all licensed hospitals in a state. State cells with one or two hospitals are suppressed by the Atlas. National totals include U.S. territories; state figures cover the 50 states and DC. |
| **National Health Expenditure Accounts (historical, 1960 onward)** (`cms-nhe`) | National Health Expenditure Data (historical) | Loaded | 2026-12-20 | 8,646 | Annual (December) | United States, calendar years 1960-2025, release published December 2026 | Nominal dollars (not adjusted for inflation). CMS revises the full history with each release, so values from different releases must not be mixed. 'Retail prescription drugs' excludes drugs dispensed in hospitals and clinics, which are counted with those services. |

## How to refresh a dataset

```bash
uv run atlas ingest <cbp|bls|faostat|tri|pubchem|openalex|trade>   # download, validate, store as a new version (status: validated)
uv run atlas review list                                           # see the review queue
uv run atlas review approve <id>                                   # publish (administrator action; also available at /admin)
```

`trade` needs a free Census API key in `ATLAS_CENSUS_API_KEY`. Snapshots are written to `data/seeds/snapshots/<dataset>/<date>.json` so a clone can be seeded without network access. Raw downloads go to `data/raw/` (git-ignored). Facility-level source files (EPA TRI) are aggregated in memory to state and national totals; facility rows are never stored.

## Source registry

| Source | Publisher | Licence or terms | Access | Used for |
|---|---|---|---|---|
| [Association for the Advancement of Medical Instrumentation](https://www.aami.org/) | AAMI | Public web pages | manual | — |
| [Association of Public Health Laboratories](https://www.aphl.org/) | APHL | Public web pages | manual | — |
| [ASPR TRACIE Topic Collections](https://asprtracie.hhs.gov/technical-resources/topic-collection) | ASPR TRACIE | U.S. Government work (public domain) | manual | — |
| [CMS Emergency Preparedness Rule resources](https://asprtracie.hhs.gov/cmsrule) | ASPR TRACIE | U.S. Government work (public domain) | manual | — |
| [Healthcare Coalition resources](https://asprtracie.hhs.gov/hcc-resources) | ASPR TRACIE | U.S. Government work (public domain) | manual | — |
| [Association of State and Territorial Health Officials](https://www.astho.org/) | ASTHO | Public web pages | manual | — |
| [ASPR Technical Resources](https://asprtracie.hhs.gov/) | Administration for Strategic Preparedness and Response (HHS) | U.S. Government work (public domain) | manual | — |
| [Critical Infrastructure Protection for the Healthcare and Public Health Sector](https://aspr.hhs.gov/cip/Pages/default.aspx) | Administration for Strategic Preparedness and Response (HHS) | U.S. Government work (public domain) | manual | — |
| [Hospital Preparedness Program](https://aspr.hhs.gov/HealthCareReadiness/HPP/Pages/default.aspx) | Administration for Strategic Preparedness and Response (HHS) | U.S. Government work (public domain) | manual | Site returns HTTP 403 to automated clients; Internet Archive capture with HTTP 200 confirmed (2026). |
| [Agency for Healthcare Research and Quality](https://www.ahrq.gov/) | Agency for Healthcare Research and Quality | U.S. Government work (public domain) | manual | — |
| [PSNet Primer: Alert Fatigue](https://psnet.ahrq.gov/primer/alert-fatigue) | Agency for Healthcare Research and Quality | U.S. Government work (public domain) | manual | — |
| [PSNet Primer: Checklists](https://psnet.ahrq.gov/primer/checklists) | Agency for Healthcare Research and Quality | U.S. Government work (public domain) | manual | — |
| [PSNet Primer: Culture of Safety](https://psnet.ahrq.gov/primer/culture-safety) | Agency for Healthcare Research and Quality | U.S. Government work (public domain) | manual | — |
| [PSNet Primer: Diagnostic Errors](https://psnet.ahrq.gov/primer/diagnostic-errors) | Agency for Healthcare Research and Quality | U.S. Government work (public domain) | manual | — |
| [PSNet Primer: Falls](https://psnet.ahrq.gov/primer/falls) | Agency for Healthcare Research and Quality | U.S. Government work (public domain) | manual | — |
| [PSNet Primer: Health Care-Associated Infections](https://psnet.ahrq.gov/primer/health-care-associated-infections) | Agency for Healthcare Research and Quality | U.S. Government work (public domain) | manual | — |
| [PSNet Primer: High Reliability](https://psnet.ahrq.gov/primer/high-reliability) | Agency for Healthcare Research and Quality | U.S. Government work (public domain) | manual | — |
| [PSNet Primer: Medication Errors and Adverse Drug Events](https://psnet.ahrq.gov/primer/medication-errors-and-adverse-drug-events) | Agency for Healthcare Research and Quality | U.S. Government work (public domain) | manual | — |
| [PSNet Primer: Reporting Patient Safety Events](https://psnet.ahrq.gov/primer/reporting-patient-safety-events) | Agency for Healthcare Research and Quality | U.S. Government work (public domain) | manual | — |
| [PSNet Primer: Root Cause Analysis](https://psnet.ahrq.gov/primer/root-cause-analysis) | Agency for Healthcare Research and Quality | U.S. Government work (public domain) | manual | — |
| [PSNet Primer: Systems Approach](https://psnet.ahrq.gov/primer/systems-approach) | Agency for Healthcare Research and Quality | U.S. Government work (public domain) | manual | — |
| [PSNet Primer: Wrong-Site, Wrong-Procedure, and Wrong-Patient Surgery](https://psnet.ahrq.gov/primer/wrong-site-wrong-procedure-and-wrong-patient-surgery) | Agency for Healthcare Research and Quality | U.S. Government work (public domain) | manual | — |
| [Patient Safety Network (PSNet)](https://psnet.ahrq.gov/) | Agency for Healthcare Research and Quality | U.S. Government work (public domain) | manual | — |
| [American Hospital Association](https://www.aha.org/) | American Hospital Association | Public web pages | manual | — |
| [American Medical Association](https://www.ama-assn.org/) | American Medical Association | Public web pages | manual | — |
| [CPT (Current Procedural Terminology)](https://www.ama-assn.org/practice-management/cpt) | American Medical Association | Proprietary; AMA licence required for use | manual | — |
| Applied Insight editorial content | Applied Insight | Educational content written for this platform | manual | Explanatory text written for the Atlas. Not a statistical source. |
| Applied Insight synthetic data | Applied Insight | Fictional data | generated | Fictional networks and parameters used only by the Simulation Laboratory. |
| [Disease Intelligence Graph](https://github.com/ekuelkpodar/Disease-Intelligence-Graph) | Applied Insight (Ekue Kpodar) | Code MIT; mapping files CC BY 4.0 | bulk_download | Read-only. The Atlas reads the published ICD-10 to MONDO SSSOM mapping set at a pinned commit and links out; it never writes to the graph. |
| [Cybersecurity Event Update](https://about.ascension.org/cybersecurity-event) | Ascension | Public web pages | manual | Site returns HTTP 406 to automated clients; most recent Internet Archive capture with HTTP 200 is from March 2025. |
| [Certification Program Regulations](https://www.healthit.gov/topic/certification-ehrs/certification-program-regulations) | Assistant Secretary for Technology Policy / ONC | U.S. Government work (public domain) | manual | — |
| [HTI-5 Final Rule](https://www.healthit.gov/hti5) | Assistant Secretary for Technology Policy / ONC | U.S. Government work (public domain) | manual | — |
| [Information Blocking](https://www.healthit.gov/topic/information-blocking) | Assistant Secretary for Technology Policy / ONC | U.S. Government work (public domain) | manual | — |
| [Information Blocking](https://www.healthit.gov/topic/information-blocking) | Assistant Secretary for Technology Policy / ONC | U.S. Government work (public domain) | manual | — |
| [ONC's 21st Century Cures Act Final Rule](https://www.healthit.gov/topic/oncs-cures-act-final-rule) | Assistant Secretary for Technology Policy / ONC | U.S. Government work (public domain) | manual | — |
| [Trusted Exchange Framework and Common Agreement (TEFCA)](https://www.healthit.gov/topic/interoperability/policy/trusted-exchange-framework-and-common-agreement-tefca) | Assistant Secretary for Technology Policy / ONC | U.S. Government work (public domain) | manual | — |
| [HealthIT.gov](https://www.healthit.gov/) | Assistant Secretary for Technology Policy / Office of the National Coordinator for Health IT | U.S. Government work (public domain) | manual | — |
| [Interoperability Standards Platform (ISP)](https://www.healthit.gov/isp/) | Assistant Secretary for Technology Policy / Office of the National Coordinator for Health IT | U.S. Government work (public domain) | manual | — |
| [SAFER Guides](https://www.healthit.gov/topic/safety/safer-guides) | Assistant Secretary for Technology Policy / Office of the National Coordinator for Health IT | U.S. Government work (public domain) | manual | — |
| [SAFER Guides (Safety Assurance Factors for EHR Resilience)](https://www.healthit.gov/topic/safety/safer-guides) | Assistant Secretary for Technology Policy / Office of the National Coordinator for Health IT | U.S. Government work (public domain) | manual | — |
| [Standardized API for Patient and Population Services - certification test method](https://www.healthit.gov/test-method/standardized-api-patient-and-population-services) | Assistant Secretary for Technology Policy / Office of the National Coordinator for Health IT | U.S. Government work (public domain) | manual | — |
| [Trusted Exchange Framework and Common Agreement (TEFCA)](https://www.healthit.gov/topic/interoperability/policy/trusted-exchange-framework-and-common-agreement-tefca) | Assistant Secretary for Technology Policy / Office of the National Coordinator for Health IT | U.S. Government work (public domain) | manual | — |
| [United States Core Data for Interoperability (USCDI)](https://www.healthit.gov/isp/united-states-core-data-interoperability-uscdi) | Assistant Secretary for Technology Policy / Office of the National Coordinator for Health IT | U.S. Government work (public domain) | manual | — |
| [Security Risk Assessment Tool](https://www.healthit.gov/topic/privacy-security-and-hipaa/security-risk-assessment-tool) | Assistant Secretary for Technology Policy / Office of the National Coordinator for Health IT (with HHS OCR) | U.S. Government work (public domain) | manual | — |
| [APHL Informatics Messaging Services (AIMS) Platform](https://www.aphl.org/programs/informatics/Pages/aims_platform.aspx) | Association of Public Health Laboratories | Public web pages | manual | — |
| [Hospital Incident Command System (HICS) resources](https://emsa.ca.gov/disaster-medical-services-division-hospital-incident-command-system-resources/) | California Emergency Medical Services Authority | Public web pages (HICS materials free to use) | manual | — |
| [About the Laboratory Response Network](https://www.cdc.gov/laboratory-response-network/php/about/index.html) | Centers for Disease Control and Prevention | U.S. Government work (public domain) | manual | — |
| [About the National Notifiable Diseases Surveillance System (NNDSS)](https://www.cdc.gov/nndss/about/index.html) | Centers for Disease Control and Prevention | U.S. Government work (public domain) | manual | — |
| [Addressing Needs of Contacts of Ebola Patients During an Investigation of an Ebola Cluster in the United States - Dallas, Texas, 2014 (MMWR 64(5))](https://www.cdc.gov/mmwr/preview/mmwrhtml/mm6405a2.htm) | Centers for Disease Control and Prevention | U.S. Government work (public domain) | manual | — |
| [Alzheimer's Disease and Dementia](https://www.cdc.gov/alzheimers-dementia/index.html) | Centers for Disease Control and Prevention | U.S. Government work (public domain) | manual | — |
| [Arthritis](https://www.cdc.gov/arthritis/index.html) | Centers for Disease Control and Prevention | U.S. Government work (public domain) | manual | — |
| [Asthma](https://www.cdc.gov/asthma/index.html) | Centers for Disease Control and Prevention | U.S. Government work (public domain) | manual | — |
| [Behavioral Risk Factor Surveillance System](https://www.cdc.gov/brfss/index.html) | Centers for Disease Control and Prevention | U.S. Government work (public domain) | api | State prevalence estimates via the data.cdc.gov Socrata API (dataset dttw-5yxu). |
| [COPD](https://www.cdc.gov/copd/index.html) | Centers for Disease Control and Prevention | U.S. Government work (public domain) | manual | — |
| [COVID-19](https://www.cdc.gov/covid/index.html) | Centers for Disease Control and Prevention | U.S. Government work (public domain) | manual | — |
| [Centers for Disease Control and Prevention](https://www.cdc.gov/) | Centers for Disease Control and Prevention | U.S. Government work (public domain) | manual | — |
| [Chronic Kidney Disease](https://www.cdc.gov/kidney-disease/index.html) | Centers for Disease Control and Prevention | U.S. Government work (public domain) | manual | — |
| [Clinical Laboratory Improvement Amendments (CLIA)](https://www.cdc.gov/clia/index.html) | Centers for Disease Control and Prevention | U.S. Government work (public domain) | manual | — |
| [Clinical Safety - Hand Hygiene for Healthcare Workers](https://www.cdc.gov/clean-hands/hcp/clinical-safety/index.html) | Centers for Disease Control and Prevention | U.S. Government work (public domain) | manual | — |
| [Diabetes](https://www.cdc.gov/diabetes/index.html) | Centers for Disease Control and Prevention | U.S. Government work (public domain) | manual | — |
| [Ebola Virus Disease Cluster in the United States - Dallas County, Texas, 2014 (MMWR 63(46))](https://www.cdc.gov/mmwr/preview/mmwrhtml/mm6346a11.htm) | Centers for Disease Control and Prevention | U.S. Government work (public domain) | manual | — |
| [Electronic Case Reporting (eCR)](https://www.cdc.gov/ecr/index.html) | Centers for Disease Control and Prevention | U.S. Government work (public domain) | manual | — |
| [FluView](https://www.cdc.gov/fluview/index.html) | Centers for Disease Control and Prevention | U.S. Government work (public domain) | manual | — |
| [HIV](https://www.cdc.gov/hiv/index.html) | Centers for Disease Control and Prevention | U.S. Government work (public domain) | manual | — |
| [Healthcare-Associated Infections (HAIs)](https://www.cdc.gov/healthcare-associated-infections/index.html) | Centers for Disease Control and Prevention | U.S. Government work (public domain) | manual | — |
| [Heart Disease](https://www.cdc.gov/heart-disease/index.html) | Centers for Disease Control and Prevention | U.S. Government work (public domain) | manual | — |
| [High Blood Pressure](https://www.cdc.gov/high-blood-pressure/index.html) | Centers for Disease Control and Prevention | U.S. Government work (public domain) | manual | — |
| [Hospital Sepsis Program Core Elements](https://www.cdc.gov/sepsis/hcp/core-elements/index.html) | Centers for Disease Control and Prevention | U.S. Government work (public domain) | manual | — |
| [Immunization Information Systems (IIS)](https://www.cdc.gov/iis/about/index.html) | Centers for Disease Control and Prevention | U.S. Government work (public domain) | manual | — |
| [Influenza (Flu)](https://www.cdc.gov/flu/index.html) | Centers for Disease Control and Prevention | U.S. Government work (public domain) | manual | — |
| [Injury Prevention and Control](https://www.cdc.gov/injury/index.html) | Centers for Disease Control and Prevention | U.S. Government work (public domain) | manual | — |
| [Maternal and Infant Health](https://www.cdc.gov/maternal-infant-health/index.html) | Centers for Disease Control and Prevention | U.S. Government work (public domain) | manual | — |
| [Measles](https://www.cdc.gov/measles/index.html) | Centers for Disease Control and Prevention | U.S. Government work (public domain) | manual | — |
| [Mental Health](https://www.cdc.gov/mental-health/index.html) | Centers for Disease Control and Prevention | U.S. Government work (public domain) | manual | — |
| [National Center for Chronic Disease Prevention and Health Promotion](https://www.cdc.gov/nccdphp/index.html) | Centers for Disease Control and Prevention | U.S. Government work (public domain) | manual | — |
| [National Center for Environmental Health](https://www.cdc.gov/nceh/index.html) | Centers for Disease Control and Prevention | U.S. Government work (public domain) | manual | — |
| [National Center for Health Statistics](https://www.cdc.gov/nchs/index.html) | Centers for Disease Control and Prevention | U.S. Government work (public domain) | manual | — |
| [National Healthcare Safety Network (NHSN)](https://www.cdc.gov/nhsn/index.html) | Centers for Disease Control and Prevention | U.S. Government work (public domain) | manual | — |
| [National Notifiable Diseases Surveillance System](https://www.cdc.gov/nndss/index.html) | Centers for Disease Control and Prevention | U.S. Government work (public domain) | manual | — |
| [National Syndromic Surveillance Program (NSSP)](https://www.cdc.gov/nssp/index.html) | Centers for Disease Control and Prevention | U.S. Government work (public domain) | manual | — |
| [National Wastewater Surveillance System (NWSS)](https://www.cdc.gov/nwss/index.html) | Centers for Disease Control and Prevention | U.S. Government work (public domain) | manual | — |
| [Obesity](https://www.cdc.gov/obesity/index.html) | Centers for Disease Control and Prevention | U.S. Government work (public domain) | manual | — |
| [Overdose Prevention](https://www.cdc.gov/overdose-prevention/index.html) | Centers for Disease Control and Prevention | U.S. Government work (public domain) | manual | — |
| [Overdose Prevention](https://www.cdc.gov/overdose-prevention/index.html) | Centers for Disease Control and Prevention | U.S. Government work (public domain) | manual | — |
| [Pandemic Influenza](https://www.cdc.gov/pandemic-flu/index.html) | Centers for Disease Control and Prevention | U.S. Government work (public domain) | manual | — |
| [Public Health Data Modernization](https://www.cdc.gov/surveillance/data-modernization/index.html) | Centers for Disease Control and Prevention | U.S. Government work (public domain) | manual | — |
| [Public Health Infrastructure Center (Public Health Gateway)](https://www.cdc.gov/public-health-gateway/php/about/index.html) | Centers for Disease Control and Prevention | U.S. Government work (public domain) | manual | — |
| [Shortage of IV and Peritoneal Dialysis Solutions (Health Alert Network advisory and updates)](https://www.cdc.gov/healthcare-associated-infections/bulletins/shortage-of-iv-and-peritoneal-dialysis-solutions.html) | Centers for Disease Control and Prevention | U.S. Government work (public domain) | manual | — |
| [Smoking and Tobacco Use](https://www.cdc.gov/tobacco/index.html) | Centers for Disease Control and Prevention | U.S. Government work (public domain) | manual | — |
| [Stroke](https://www.cdc.gov/stroke/index.html) | Centers for Disease Control and Prevention | U.S. Government work (public domain) | manual | — |
| [Tuberculosis](https://www.cdc.gov/tb/index.html) | Centers for Disease Control and Prevention | U.S. Government work (public domain) | manual | — |
| [Vaccines and Immunizations](https://www.cdc.gov/vaccines/index.html) | Centers for Disease Control and Prevention | U.S. Government work (public domain) | manual | — |
| [Vaccines for Children Program](https://www.cdc.gov/vaccines-for-children/index.html) | Centers for Disease Control and Prevention | U.S. Government work (public domain) | manual | — |
| [ICD-10-CM](https://www.cdc.gov/nchs/icd/icd-10-cm/index.html) | Centers for Disease Control and Prevention, National Center for Health Statistics | U.S. Government work (public domain) | manual | — |
| [National Vital Statistics System](https://www.cdc.gov/nchs/nvss/index.htm) | Centers for Disease Control and Prevention, National Center for Health Statistics | U.S. Government work (public domain) | manual | — |
| [Administrative Simplification](https://www.cms.gov/medicare/regulations-guidance/administrative-simplification) | Centers for Medicare & Medicaid Services | U.S. Government work (public domain) | manual | — |
| [Administrative Simplification (HIPAA transactions](https://www.cms.gov/priorities/key-initiatives/burden-reduction/administrative-simplification) | Centers for Medicare & Medicaid Services | U.S. Government work (public domain) | manual | — |
| [CMS Interoperability and Patient Access Final Rule (CMS-9115-F)](https://www.cms.gov/priorities/key-initiatives/burden-reduction/interoperability/policies-and-regulations/cms-interoperability-and-patient-access-final-rule-cms-9115-f) | Centers for Medicare & Medicaid Services | U.S. Government work (public domain) | manual | — |
| [CMS Interoperability and Patient Access Final Rule (CMS-9115-F)](https://www.cms.gov/priorities/key-initiatives/burden-reduction/interoperability/policies-and-regulations/cms-interoperability-and-patient-access-final-rule-cms-9115-f) | Centers for Medicare & Medicaid Services | U.S. Government work (public domain) | manual | — |
| [CMS Interoperability and Prior Authorization Final Rule (CMS-0057-F)](https://www.cms.gov/priorities/key-initiatives/burden-reduction/interoperability/policies-and-regulations/cms-interoperability-and-prior-authorization-final-rule-cms-0057-f) | Centers for Medicare & Medicaid Services | U.S. Government work (public domain) | manual | — |
| [CMS Interoperability and Prior Authorization Final Rule (CMS-0057-F)](https://www.cms.gov/priorities/key-initiatives/burden-reduction/interoperability/policies-and-regulations/cms-interoperability-and-prior-authorization-final-rule-cms-0057-f) | Centers for Medicare & Medicaid Services | U.S. Government work (public domain) | manual | — |
| [CMS program history](https://www.cms.gov/about-cms/who-we-are/history) | Centers for Medicare & Medicaid Services | U.S. Government work (public domain) | manual | — |
| [Centers for Medicare & Medicaid Services](https://www.cms.gov/) | Centers for Medicare & Medicaid Services | U.S. Government work (public domain) | manual | — |
| [Children's Health Insurance Program (CHIP)](https://www.medicaid.gov/chip) | Centers for Medicare & Medicaid Services | U.S. Government work (public domain) | manual | — |
| [Clinical Laboratory Improvement Amendments (CLIA)](https://www.cms.gov/medicare/quality/clinical-laboratory-improvement-amendments) | Centers for Medicare & Medicaid Services | U.S. Government work (public domain) | manual | — |
| [Conditions for Coverage and Conditions of Participation](https://www.cms.gov/medicare/health-safety-standards/conditions-coverage-participation) | Centers for Medicare & Medicaid Services | U.S. Government work (public domain) | manual | — |
| [Critical Access Hospitals](https://www.cms.gov/medicare/health-safety-standards/certification-compliance/critical-access-hospitals) | Centers for Medicare & Medicaid Services | U.S. Government work (public domain) | manual | — |
| [E-Prescribing (CMS)](https://www.cms.gov/medicare/e-health/eprescribing) | Centers for Medicare & Medicaid Services | U.S. Government work (public domain) | manual | — |
| [Electronic Billing and EDI Transactions (Medicare)](https://www.cms.gov/medicare/coding-billing/electronic-billing) | Centers for Medicare & Medicaid Services | U.S. Government work (public domain) | manual | — |
| [Emergency Medical Treatment & Labor Act (EMTALA)](https://www.cms.gov/medicare/regulations-guidance/legislation/emergency-medical-treatment-labor-act) | Centers for Medicare & Medicaid Services | U.S. Government work (public domain) | manual | — |
| [Emergency Preparedness Rule](https://www.cms.gov/medicare/health-safety-standards/quality-safety-oversight-emergency-preparedness) | Centers for Medicare & Medicaid Services | U.S. Government work (public domain) | manual | — |
| [Emergency Preparedness Rule](https://www.cms.gov/medicare/health-safety-standards/quality-safety-oversight-emergency-preparedness) | Centers for Medicare & Medicaid Services | U.S. Government work (public domain) | manual | — |
| [Guidance for Laws & Regulations: Hospitals](https://www.cms.gov/medicare/health-safety-standards/guidance-for-laws-regulations/hospitals) | Centers for Medicare & Medicaid Services | U.S. Government work (public domain) | manual | — |
| [HIPAA Administrative Simplification](https://www.cms.gov/priorities/key-initiatives/burden-reduction/administrative-simplification/hipaa) | Centers for Medicare & Medicaid Services | U.S. Government work (public domain) | manual | — |
| [Health Insurance Marketplace](https://www.cms.gov/marketplace) | Centers for Medicare & Medicaid Services | U.S. Government work (public domain) | manual | — |
| [HealthCare.gov](https://www.healthcare.gov/) | Centers for Medicare & Medicaid Services | U.S. Government work (public domain) | manual | — |
| [Healthcare Common Procedure Coding System (HCPCS)](https://www.cms.gov/medicare/coding-billing/healthcare-common-procedure-system) | Centers for Medicare & Medicaid Services | U.S. Government work (public domain) | manual | — |
| [ICD-10 codes (CMS)](https://www.cms.gov/medicare/coding-billing/icd-10-codes) | Centers for Medicare & Medicaid Services | U.S. Government work (public domain) | manual | — |
| [Interoperability and Prior Authorization (CMS burden reduction initiatives)](https://www.cms.gov/priorities/key-initiatives/burden-reduction/interoperability) | Centers for Medicare & Medicaid Services | U.S. Government work (public domain) | manual | — |
| [Medicaid.gov](https://www.medicaid.gov/) | Centers for Medicare & Medicaid Services | U.S. Government work (public domain) | manual | — |
| [Medicare Enrollment for Providers and Suppliers](https://www.cms.gov/medicare/enrollment-renewal/providers-suppliers) | Centers for Medicare & Medicaid Services | U.S. Government work (public domain) | manual | — |
| [Medicare.gov](https://www.medicare.gov/) | Centers for Medicare & Medicaid Services | U.S. Government work (public domain) | manual | — |
| [Medicare.gov - Drug coverage (Part D)](https://www.medicare.gov/drug-coverage-part-d) | Centers for Medicare & Medicaid Services | U.S. Government work (public domain) | manual | — |
| [Medicare.gov - Get started with Medicare](https://www.medicare.gov/basics/get-started-with-medicare) | Centers for Medicare & Medicaid Services | U.S. Government work (public domain) | manual | — |
| [National Plan and Provider Enumeration System (NPPES)](https://nppes.cms.hhs.gov/) | Centers for Medicare & Medicaid Services | U.S. Government work (public domain) | manual | — |
| [No Surprises Act](https://www.cms.gov/nosurprises) | Centers for Medicare & Medicaid Services | U.S. Government work (public domain) | manual | — |
| [Original Medicare (Fee-for-Service) Appeals](https://www.cms.gov/medicare/appeals-grievances/fee-for-service) | Centers for Medicare & Medicaid Services | U.S. Government work (public domain) | manual | — |
| [Promoting Interoperability Programs](https://www.cms.gov/medicare/regulations-guidance/promoting-interoperability-programs) | Centers for Medicare & Medicaid Services | U.S. Government work (public domain) | manual | — |
| [Prospective Payment Systems - General Information](https://www.cms.gov/medicare/payment/prospective-payment-systems) | Centers for Medicare & Medicaid Services | U.S. Government work (public domain) | manual | — |
| [Provider Data Catalog (Care Compare)](https://data.cms.gov/provider-data/) | Centers for Medicare & Medicaid Services | U.S. Government work (public domain) | bulk_download | Facility-level rows are aggregated to state and nation in memory and discarded. |
| [Provider Enrollment, Chain, and Ownership System (PECOS)](https://pecos.cms.hhs.gov/) | Centers for Medicare & Medicaid Services | U.S. Government work (public domain) | manual | — |
| [Federally Qualified Health Center (FQHC) - Glossary](https://www.healthcare.gov/glossary/federally-qualified-health-center-fqhc/) | Centers for Medicare & Medicaid Services (HealthCare.gov) | U.S. Government work (public domain) | manual | — |
| [Acute Hospital Care at Home](https://qualitynet.cms.gov/acute-hospital-care-at-home) | Centers for Medicare & Medicaid Services (QualityNet) | U.S. Government work (public domain) | manual | — |
| [National Health Expenditure Data (historical)](https://www.cms.gov/data-research/statistics-trends-and-reports/national-health-expenditure-data/historical) | Centers for Medicare & Medicaid Services, Office of the Actuary | U.S. Government work (public domain) | bulk_download | — |
| [#StopRansomware](https://www.cisa.gov/stopransomware) | Cybersecurity and Infrastructure Security Agency | U.S. Government work (public domain) | manual | — |
| [Active Shooter Preparedness](https://www.cisa.gov/topics/physical-security/active-shooter-preparedness) | Cybersecurity and Infrastructure Security Agency | U.S. Government work (public domain) | manual | Site returns HTTP 403 to automated clients; Internet Archive capture with HTTP 200 confirmed (2026). |
| [Critical Infrastructure Sectors](https://www.cisa.gov/topics/critical-infrastructure-security-and-resilience/critical-infrastructure-sectors) | Cybersecurity and Infrastructure Security Agency | U.S. Government work (public domain) | manual | — |
| [Cross-Sector Cybersecurity Performance Goals](https://www.cisa.gov/cross-sector-cybersecurity-performance-goals) | Cybersecurity and Infrastructure Security Agency | U.S. Government work (public domain) | manual | — |
| [Healthcare and Public Health Sector](https://www.cisa.gov/topics/critical-infrastructure-security-and-resilience/critical-infrastructure-sectors/healthcare-and-public-health-sector) | Cybersecurity and Infrastructure Security Agency | U.S. Government work (public domain) | manual | — |
| [Widespread IT Outage Due to CrowdStrike Update](https://www.cisa.gov/news-events/alerts/2024/07/19/widespread-it-outage-due-crowdstrike-update) | Cybersecurity and Infrastructure Security Agency | U.S. Government work (public domain) | manual | Site returns HTTP 403 to automated clients; Internet Archive capture with HTTP 200 confirmed (December 2026). |
| [Military Health System and Defense Health Agency](https://www.health.mil/) | Defense Health Agency | U.S. Government work (public domain) | manual | — |
| [TRICARE](https://www.tricare.mil/) | Defense Health Agency | U.S. Government work (public domain) | manual | — |
| [Diversion Control Division](https://www.deadiversion.usdoj.gov/) | Drug Enforcement Administration | U.S. Government work (public domain) | manual | — |
| [Electronic Prescriptions for Controlled Substances](https://www.deadiversion.usdoj.gov/ecomm/e_rx/) | Drug Enforcement Administration, Diversion Control Division | U.S. Government work (public domain) | manual | — |
| [Ontology Lookup Service (OLS4)](https://www.ebi.ac.uk/ols4/) | EMBL-EBI | EMBL-EBI terms of use; MONDO content CC BY 4.0 | api | Used to verify MONDO identifiers, labels and obsolescence. |
| [Internet Crime Complaint Center (IC3)](https://www.ic3.gov/) | Federal Bureau of Investigation | U.S. Government work (public domain) | manual | — |
| [National Incident Management System](https://www.fema.gov/emergency-managers/nims) | Federal Emergency Management Agency | U.S. Government work (public domain) | manual | Site returns HTTP 403 to automated clients; Internet Archive capture with HTTP 200 confirmed (2026). |
| [Advancing Interoperability and Improving Prior Authorization Processes final rule (8 Feb 2024)](https://www.federalregister.gov/documents/2024/02/08/2024-00895/medicare-and-medicaid-programs-patient-protection-and-affordable-care-act-advancing-interoperability) | Federal Register / Centers for Medicare & Medicaid Services | U.S. Government work (public domain) | manual | — |
| [Emergency Preparedness Requirements for Medicare and Medicaid Participating Providers and Suppliers (final rule, 16 Sep 2016)](https://www.federalregister.gov/documents/2016/09/16/2016-21404/medicare-and-medicaid-programs-emergency-preparedness-requirements-for-medicare-and-medicaid-participating-providers-and) | Federal Register / Centers for Medicare & Medicaid Services | U.S. Government work (public domain) | manual | — |
| [Interoperability and Patient Access final rule (1 May 2020)](https://www.federalregister.gov/documents/2020/05/01/2020-05050/medicare-and-medicaid-programs-patient-protection-and-affordable-care-act-interoperability-and) | Federal Register / Centers for Medicare & Medicaid Services | U.S. Government work (public domain) | manual | — |
| [Cyber Incident Reporting for Critical Infrastructure Act (CIRCIA) Reporting Requirements (proposed rule, 4 Apr 2024)](https://www.federalregister.gov/documents/2024/04/04/2024-06526/cyber-incident-reporting-for-critical-infrastructure-act-circia-reporting-requirements) | Federal Register / Cybersecurity and Infrastructure Security Agency | U.S. Government work (public domain) | manual | — |
| [Health Breach Notification Rule (final rule, 30 May 2024)](https://www.federalregister.gov/documents/2024/05/30/2024-10855/health-breach-notification-rule) | Federal Register / Federal Trade Commission | U.S. Government work (public domain) | manual | — |
| [Confidentiality of Substance Use Disorder (SUD) Patient Records (final rule, 16 Feb 2024)](https://www.federalregister.gov/documents/2024/02/16/2024-02544/confidentiality-of-substance-use-disorder-sud-patient-records) | Federal Register / HHS | U.S. Government work (public domain) | manual | — |
| [HIPAA Security Rule To Strengthen the Cybersecurity of Electronic Protected Health Information (proposed rule, 6 Jan 2025)](https://www.federalregister.gov/documents/2025/01/06/2024-30983/hipaa-security-rule-to-strengthen-the-cybersecurity-of-electronic-protected-health-information) | Federal Register / HHS Office for Civil Rights | U.S. Government work (public domain) | manual | — |
| [Health Data, Technology, and Interoperability: Certification Program Updates, Algorithm Transparency, and Information Sharing (HTI-1 final rule, 9 Jan 2024)](https://www.federalregister.gov/documents/2024/01/09/2023-28857/health-data-technology-and-interoperability-certification-program-updates-algorithm-transparency-and) | Federal Register / ONC | U.S. Government work (public domain) | manual | — |
| [Anthem resolution agreement](https://www.hhs.gov/hipaa/for-professionals/compliance-enforcement/agreements/anthem/index.html) | HHS Office for Civil Rights | U.S. Government work (public domain) | manual | Site returns HTTP 403 to automated clients; Internet Archive capture with HTTP 200 confirmed (December 2026). |
| [Breach Portal - Notice to the Secretary of HHS of Breaches of Unsecured Protected Health Information](https://ocrportal.hhs.gov/ocr/breach/breach_report.jsf) | HHS Office for Civil Rights | U.S. Government work (public domain) | manual | — |
| [Change Healthcare Cybersecurity Incident Frequently Asked Questions](https://www.hhs.gov/hipaa/for-professionals/special-topics/change-healthcare-cybersecurity-incident-frequently-asked-questions/index.html) | HHS Office for Civil Rights | U.S. Government work (public domain) | manual | Site returns HTTP 403 to automated clients; Internet Archive capture with HTTP 200 confirmed (December 2026). |
| [HIPAA for Professionals](https://www.hhs.gov/hipaa/for-professionals/index.html) | HHS Office for Civil Rights | U.S. Government work (public domain) | manual | — |
| [Health-ISAC](https://health-isac.org/) | Health Information Sharing and Analysis Center | Public web pages | manual | — |
| [Bulk Data Access Implementation Guide](https://hl7.org/fhir/uv/bulkdata/) | Health Level Seven International | HL7 licence (specification free to use) | manual | — |
| [CDS Hooks specification](https://cds-hooks.hl7.org/) | Health Level Seven International | HL7 licence (specification free to use) | manual | — |
| [HL7 CDA and C-CDA resources](https://hl7.org/cda/) | Health Level Seven International | HL7 licence (specification free to use) | manual | — |
| [HL7 FHIR Release 4 (4.0.1)](https://hl7.org/fhir/R4/) | Health Level Seven International | HL7 licence (specification free to use) | manual | — |
| [HL7 FHIR specification](https://hl7.org/fhir/) | Health Level Seven International | HL7 licence (specification free to use) | manual | — |
| [HL7 Version 2 to FHIR Implementation Guide](https://hl7.org/fhir/uv/v2mappings/) | Health Level Seven International | HL7 licence (specification free to use) | manual | — |
| [Health Level Seven International](https://www.hl7.org/) | Health Level Seven International | Public web pages | manual | — |
| [SMART App Launch Implementation Guide](https://hl7.org/fhir/smart-app-launch/) | Health Level Seven International | HL7 licence (specification free to use) | manual | — |
| [US Core Implementation Guide](https://hl7.org/fhir/us/core/) | Health Level Seven International | HL7 licence (specification free to use) | manual | — |
| [Find a Health Center](https://findahealthcenter.hrsa.gov/) | Health Resources and Services Administration | U.S. Government work (public domain) | manual | — |
| [Health Sector Coordinating Council](https://healthsectorcouncil.org/) | Health Sector Coordinating Council | Public web pages | manual | — |
| [Conti cyber attack on the HSE - Independent post incident review](https://about.hse.ie/publications/conti-cyber-attack-on-the-hse-independent-post-incident-review/) | Health Service Executive (Ireland) | Public web pages | manual | Review prepared by PwC for the HSE Board; published December 2021. |
| [IEEE Standards Association](https://standards.ieee.org/) | IEEE | Public web pages | manual | — |
| [IEEE Standards Association](https://standards.ieee.org/) | IEEE Standards Association | Proprietary; standards sold by IEEE | manual | — |
| [IHE International](https://www.ihe.net/) | IHE International | Public web pages | manual | — |
| [IHE Profiles](https://www.ihe.net/resources/profiles/) | IHE International | Public web pages | manual | — |
| [IEC 80001-1:2021 Application of risk management for IT-networks incorporating medical devices - Part 1](https://www.iso.org/standard/72026.html) | ISO / IEC | Copyrighted (summarised only) | manual | iso.org blocks automated requests (HTTP 403); page identity confirmed by web search on 2026-12-20. |
| [Institute for Safe Medication Practices](https://www.ismp.org/) | Institute for Safe Medication Practices | Public web pages | manual | — |
| [SSSOM: Simple Standard for Sharing Ontological Mappings](https://mapping-commons.github.io/sssom/) | Mapping Commons | CC BY 4.0 | manual | — |
| [Mondo Disease Ontology](https://mondo.monarchinitiative.org/) | Monarch Initiative | CC BY 4.0 | manual | — |
| [National Council for Prescription Drug Programs](https://www.ncpdp.org/) | NCPDP | Proprietary; NCPDP membership or licence required for standards | manual | — |
| [National Council for Prescription Drug Programs](https://www.ncpdp.org/) | NCPDP | Public web pages | manual | — |
| [Crisis Standards of Care: A Systems Framework for Catastrophic Disaster Response (2012)](https://nap.nationalacademies.org/catalog/13351/crisis-standards-of-care-a-systems-framework-for-catastrophic-disaster-response) | National Academies of Sciences | National Academies Press terms (free PDF) | manual | — |
| [Guidance for Establishing Crisis Standards of Care for Use in Disaster Situations (2009)](https://nap.nationalacademies.org/catalog/12749/guidance-for-establishing-crisis-standards-of-care-for-use-in-disaster-situations) | National Academies of Sciences | National Academies Press terms (free PDF) | manual | — |
| [Investigation: WannaCry cyber attack and the NHS](https://www.nao.org.uk/reports/investigation-wannacry-cyber-attack-and-the-nhs/) | National Audit Office (UK) | Open Government Licence v3.0 | manual | — |
| [National Center for Missing & Exploited Children](https://www.missingkids.org/) | National Center for Missing & Exploited Children | Public web pages | manual | — |
| [DICOM Standard](https://www.dicomstandard.org/) | National Electrical Manufacturers Association (NEMA) / DICOM Standards Committee | DICOM standard free to use | manual | — |
| [COPD (health topic)](https://www.nhlbi.nih.gov/health/copd) | National Heart, Lung, and Blood Institute | U.S. Government work (public domain) | manual | — |
| [Chronic Kidney Disease (CKD)](https://www.niddk.nih.gov/health-information/kidney-disease/chronic-kidney-disease-ckd) | National Institute of Diabetes and Digestive and Kidney Diseases | U.S. Government work (public domain) | manual | — |
| [Depression](https://www.nimh.nih.gov/health/topics/depression) | National Institute of Mental Health | U.S. Government work (public domain) | manual | — |
| [AI Risk Management Framework](https://www.nist.gov/itl/ai-risk-management-framework) | National Institute of Standards and Technology | U.S. Government work (public domain) | manual | — |
| [NIST Cybersecurity Framework](https://www.nist.gov/cyberframework) | National Institute of Standards and Technology | U.S. Government work (public domain) | manual | — |
| [NIST Releases Version 2.0 of Landmark Cybersecurity Framework (26 Feb 2024)](https://www.nist.gov/news-events/news/2024/02/nist-releases-version-20-landmark-cybersecurity-framework) | National Institute of Standards and Technology | U.S. Government work (public domain) | manual | — |
| [NIST SP 800-61 Rev. 3, Incident Response Recommendations and Considerations for Cybersecurity Risk Management](https://csrc.nist.gov/pubs/sp/800/61/r3/final) | National Institute of Standards and Technology | U.S. Government work (public domain) | manual | — |
| [NIST SP 800-66 Rev. 2, Implementing the HIPAA Security Rule: A Cybersecurity Resource Guide](https://csrc.nist.gov/pubs/sp/800/66/r2/final) | National Institute of Standards and Technology | U.S. Government work (public domain) | manual | — |
| [National Institutes of Health](https://www.nih.gov/) | National Institutes of Health | U.S. Government work (public domain) | manual | — |
| [National Library of Medicine](https://www.nlm.nih.gov/) | National Institutes of Health | U.S. Government work (public domain) | manual | — |
| [LOINC (NLM overview)](https://www.nlm.nih.gov/research/umls/loinc_main.html) | National Library of Medicine | U.S. Government work (public domain) | manual | — |
| [RxNorm](https://www.nlm.nih.gov/research/umls/rxnorm/index.html) | National Library of Medicine | U.S. Government work (public domain) | manual | — |
| [SNOMED CT (NLM - U.S. member)](https://www.nlm.nih.gov/healthit/snomedct/index.html) | National Library of Medicine | U.S. Government work (public domain) | manual | — |
| [Unified Medical Language System (UMLS)](https://www.nlm.nih.gov/research/umls/index.html) | National Library of Medicine | UMLS Metathesaurus licence | manual | — |
| [Software Bill of Materials](https://www.ntia.gov/page/software-bill-materials) | National Telecommunications and Information Administration | U.S. Government work (public domain) | manual | — |
| [Guidelines for Preventing Workplace Violence for Healthcare and Social Service Workers (OSHA 3148)](https://www.osha.gov/sites/default/files/publications/osha3148.pdf) | Occupational Safety and Health Administration | U.S. Government work (public domain) | manual | Site returns HTTP 403 to automated clients; Internet Archive capture with HTTP 200 confirmed (2026). |
| [Healthcare - Workplace Violence](https://www.osha.gov/healthcare/workplace-violence) | Occupational Safety and Health Administration | U.S. Government work (public domain) | manual | Site returns HTTP 403 to automated clients; Internet Archive capture with HTTP 200 confirmed (2026). |
| [42 CFR Part 482 - Conditions of Participation for Hospitals](https://www.ecfr.gov/current/title-42/chapter-IV/subchapter-G/part-482) | Office of the Federal Register (NARA) | U.S. Government work (public domain) | manual | — |
| [45 CFR Part 164 Subpart D - Notification in the Case of Breach of Unsecured Protected Health Information](https://www.ecfr.gov/current/title-45/subtitle-A/subchapter-C/part-164/subpart-D) | Office of the Federal Register (NARA) | U.S. Government work (public domain) | manual | — |
| [Electronic Code of Federal Regulations](https://www.ecfr.gov/) | Office of the Federal Register (NARA) | U.S. Government work (public domain) | manual | — |
| [Federal Register](https://www.federalregister.gov/) | Office of the Federal Register (NARA) | U.S. Government work (public domain) | manual | — |
| [OpenAlex](https://openalex.org/) | OurResearch | CC0 | api | Keyless requests share a small daily budget per IP address; set ATLAS_OPENALEX_API_KEY for reliable use. |
| [Regenstrief Institute](https://www.regenstrief.org/) | Regenstrief Institute | Public web pages | manual | — |
| [Regenstrief Institute](https://www.regenstrief.org/) | Regenstrief Institute | Public web pages | manual | — |
| Organizations' own public websites | Respective organizations | Facts summarised; no content reproduced | manual | Name, website, headquarters country and roles as publicly described by each organization. |
| [SMART Health IT](https://smarthealthit.org/) | SMART Health IT (Boston Children's Hospital Computational Health Informatics Program) | Public web pages | manual | — |
| [SNOMED International](https://www.snomed.org/) | SNOMED International | Public web pages | manual | — |
| [SNOMED International](https://www.snomed.org/) | SNOMED International | Public web pages | manual | — |
| [Substance Abuse and Mental Health Services Administration](https://www.samhsa.gov/) | Substance Abuse and Mental Health Services Administration | U.S. Government work (public domain) | manual | — |
| [Substance Abuse and Mental Health Services Administration](https://www.samhsa.gov/) | Substance Abuse and Mental Health Services Administration | U.S. Government work (public domain) | manual | — |
| [Synnovis June 2024 Cyber Incident Updates](https://synnoviscyberupdate.co.uk/) | Synnovis Group LLP | Public web pages | manual | — |
| [National Patient Safety Goals](https://www.jointcommission.org/en-us/standards/national-patient-safety-goals) | The Joint Commission | Public web pages (standards copyrighted | manual | Site returns HTTP 403 to automated clients; Internet Archive capture with HTTP 200 confirmed (2026). |
| [R3 Report Issue 30: Workplace Violence Prevention Standards](https://jointcommission.org/standards/r3-report/r3-report-issue-30-workplace-violence-prevention-standards/) | The Joint Commission | Public web pages (standards copyrighted | manual | Site returns HTTP 403 to automated clients; most recent Internet Archive capture with HTTP 200 is from 2025, so the address may have moved. |
| [The Joint Commission](https://www.jointcommission.org/) | The Joint Commission | Public web pages (standards copyrighted | manual | Site returns HTTP 403 to automated clients; canonical address. |
| [TEFCA Recognized Coordinating Entity](https://rce.sequoiaproject.org/) | The Sequoia Project | Public web pages | manual | — |
| [TEFCA Recognized Coordinating Entity](https://rce.sequoiaproject.org/) | The Sequoia Project | Public web pages | manual | — |
| [The Sequoia Project](https://sequoiaproject.org/) | The Sequoia Project | Public web pages | manual | — |
| [BLS Public Data API](https://www.bls.gov/developers/) | U.S. Bureau of Labor Statistics | U.S. Government work (public domain) | api | Version 1 is keyless (daily query limits apply). |
| [County Business Patterns](https://www.census.gov/programs-surveys/cbp.html) | U.S. Census Bureau | U.S. Government work (public domain) | bulk_download | Keyless bulk 'complete' files; the Census Data API now requires a key. |
| [North American Industry Classification System](https://www.census.gov/naics/) | U.S. Census Bureau | U.S. Government work (public domain) | manual | — |
| [Health Industry Cybersecurity Practices (HICP) and the 405(d) Program](https://405d.hhs.gov/) | U.S. Department of Health and Human Services | U.S. Government work (public domain) | manual | — |
| [Healthcare and Public Health Sector Cybersecurity Performance Goals](https://hhscyber.hhs.gov/performance-goals.html) | U.S. Department of Health and Human Services | U.S. Government work (public domain) | manual | — |
| [Office of Workers' Compensation Programs](https://www.dol.gov/agencies/owcp) | U.S. Department of Labor | U.S. Government work (public domain) | manual | — |
| [VA Health Care](https://www.va.gov/health/) | U.S. Department of Veterans Affairs | U.S. Government work (public domain) | manual | — |
| [VA Health Care](https://www.va.gov/health-care/) | U.S. Department of Veterans Affairs | U.S. Government work (public domain) | manual | — |
| [Ethylene Oxide (hazardous air pollutants)](https://www.epa.gov/hazardous-air-pollutants-ethylene-oxide) | U.S. Environmental Protection Agency | U.S. Government work (public domain) | manual | — |
| [Artificial Intelligence-Enabled Medical Devices](https://www.fda.gov/medical-devices/software-medical-device-samd/artificial-intelligence-enabled-medical-devices) | U.S. Food and Drug Administration | U.S. Government work (public domain) | manual | — |
| [Blood & Blood Products](https://www.fda.gov/vaccines-blood-biologics/blood-blood-products) | U.S. Food and Drug Administration | U.S. Government work (public domain) | manual | — |
| [Classify Your Medical Device](https://www.fda.gov/medical-devices/overview-device-regulation/classify-your-medical-device) | U.S. Food and Drug Administration | U.S. Government work (public domain) | manual | — |
| [Cybersecurity (medical devices)](https://www.fda.gov/medical-devices/digital-health-center-excellence/cybersecurity) | U.S. Food and Drug Administration | U.S. Government work (public domain) | manual | — |
| [Cybersecurity in Medical Devices - Quality System Considerations and Content of Premarket Submissions (guidance)](https://www.fda.gov/regulatory-information/search-fda-guidance-documents/cybersecurity-medical-devices-quality-system-considerations-and-content-premarket-submissions) | U.S. Food and Drug Administration | U.S. Government work (public domain) | manual | — |
| [Cybersecurity in Medical Devices: Quality System Considerations and Content of Premarket Submissions (guidance)](https://www.fda.gov/regulatory-information/search-fda-guidance-documents/cybersecurity-medical-devices-quality-system-considerations-and-content-premarket-submissions) | U.S. Food and Drug Administration | U.S. Government work (public domain) | manual | — |
| [Device Software Functions Including Mobile Medical Applications](https://www.fda.gov/medical-devices/digital-health-center-excellence/device-software-functions-including-mobile-medical-applications) | U.S. Food and Drug Administration | U.S. Government work (public domain) | manual | — |
| [Digital Health Center of Excellence](https://www.fda.gov/medical-devices/digital-health-center-excellence) | U.S. Food and Drug Administration | U.S. Government work (public domain) | manual | — |
| [Drug Shortages](https://www.fda.gov/drugs/drug-safety-and-availability/drug-shortages) | U.S. Food and Drug Administration | U.S. Government work (public domain) | manual | — |
| [Drug Supply Chain Security Act (DSCSA)](https://www.fda.gov/drugs/drug-supply-chain-integrity/drug-supply-chain-security-act-dscsa) | U.S. Food and Drug Administration | U.S. Government work (public domain) | manual | — |
| [Medical Device Reporting (MDR): How to Report Medical Device Problems](https://www.fda.gov/medical-devices/medical-device-safety/medical-device-reporting-mdr-how-report-medical-device-problems) | U.S. Food and Drug Administration | U.S. Government work (public domain) | manual | — |
| [Medical Device Supply Chain and Shortages](https://www.fda.gov/medical-devices/medical-device-safety/medical-device-supply-chain-and-shortages) | U.S. Food and Drug Administration | U.S. Government work (public domain) | manual | — |
| [Postmarket Management of Cybersecurity in Medical Devices](https://www.fda.gov/regulatory-information/search-fda-guidance-documents/postmarket-management-cybersecurity-medical-devices) | U.S. Food and Drug Administration | U.S. Government work (public domain) | manual | — |
| [Postmarket Management of Cybersecurity in Medical Devices (guidance)](https://www.fda.gov/regulatory-information/search-fda-guidance-documents/postmarket-management-cybersecurity-medical-devices) | U.S. Food and Drug Administration | U.S. Government work (public domain) | manual | — |
| [Sterilization for Medical Devices](https://www.fda.gov/medical-devices/general-hospital-devices-and-supplies/sterilization-medical-devices) | U.S. Food and Drug Administration | U.S. Government work (public domain) | manual | — |
| [U.S. Food and Drug Administration](https://www.fda.gov/) | U.S. Food and Drug Administration | U.S. Government work (public domain) | manual | — |
| [Temporary Importation of CISplatin Injection to Address Drug Shortage (Dear Healthcare Professional letter, 30 August 2023)](https://www.fda.gov/media/172528/download) | U.S. Food and Drug Administration (letter from Fresenius Kabi USA) | Public document hosted by FDA | manual | — |
| [Statement from Universal Health Services (IT security incident)](https://uhs.com/news/statement-from-universal-health-services/) | Universal Health Services | Public web pages | manual | Site returns HTTP 403 to automated clients; Internet Archive capture with HTTP 200 confirmed (December 2026). |
| [Hand hygiene](https://www.who.int/teams/integrated-health-services/infection-prevention-control/hand-hygiene) | World Health Organization | WHO terms of use | manual | — |
| [ICD-10 Version 2019 browser](https://icd.who.int/browse10/2019/en) | World Health Organization | WHO terms of use | manual | — |
| [International Classification of Diseases](https://www.who.int/standards/classifications/classification-of-diseases) | World Health Organization | WHO terms of use | manual | — |
| [Safe Surgery: tools and resources (WHO Surgical Safety Checklist)](https://www.who.int/teams/integrated-health-services/patient-safety/research/safe-surgery/tool-and-resources) | World Health Organization | WHO terms of use | manual | — |
| [World Health Organization](https://www.who.int/) | World Health Organization | WHO terms of use | manual | — |
| [X12](https://x12.org/) | X12 | Proprietary; X12 licence required for implementation guides | manual | — |
| [X12](https://x12.org/) | X12 | Public web pages | manual | — |
