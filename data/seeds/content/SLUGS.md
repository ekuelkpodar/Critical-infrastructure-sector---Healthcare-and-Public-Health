# Slug registry (Healthcare and Public Health, Sector 12)

The knowledge graph is built from cross-references between records. Every `related` entry and every
slug-valued `details` field must point at a slug listed here (or added to this file by the author of the
owning file). The seed loader reports dangling references and the test suite requires zero.

Format of a key: `<prefix>:<slug>`. Prefix -> table -> file:

| prefix | table | file |
|---|---|---|
| regulation | regulatory_documents | regulations.yaml |
| threat | threat_categories | threats.yaml |
| control | security_controls | controls.yaml |
| technology | technologies | technologies.yaml |
| standard | health_it_standards | standards.yaml |
| payer | payer_programs | payers.yaml |
| program | public_health_programs | programs.yaml |
| condition | conditions | conditions.yaml |
| journey | admin_journeys | journeys.yaml |
| facility | facility_types | facility_types.yaml (care settings) |
| segment | segments | segments.yaml |
| category | industry_categories | ecosystem.yaml |
| org | organizations | organizations.yaml |
| safety | safety_controls | safety.yaml (patient safety topics) |
| guidance | guidance_topics | guidance.yaml |
| incident | incidents | incidents.yaml |
| course | learning_courses | courses.yaml |
| industry | industries (NAICS) | ../taxonomy.yaml — key is `industry:<code>` |
| sector | sectors | built in — `sector:<slug>` for the 16 CISA sectors |

Sector slugs: chemical, commercial-facilities, communications, critical-manufacturing, dams,
defense-industrial-base, emergency-services, energy, financial-services, food-and-agriculture,
government-services-and-facilities, healthcare-and-public-health, information-technology, nuclear,
transportation-systems, water-and-wastewater.

## regulation
hipaa-privacy-rule, hipaa-security-rule, hipaa-breach-notification-rule, hipaa-security-rule-nprm-2025,
hipaa-transactions-code-sets, hitech-act, cures-act-information-blocking, onc-hti-1,
cms-interoperability-patient-access-rule, cms-interoperability-prior-authorization-rule,
cms-conditions-of-participation, cms-emergency-preparedness-rule, emtala, fdca-524b-cyber-devices,
fda-premarket-cybersecurity-guidance, fda-postmarket-cybersecurity-guidance, tefca, 42-cfr-part-2,
no-surprises-act, affordable-care-act, ssa-title-xviii-medicare, ssa-title-xix-medicaid, pahpa, prep-act,
nist-csf-2, nist-sp-800-66r2, nist-sp-800-61r3, hhs-cpgs, hicp-405d, cisa-cpg, circia,
joint-commission-accreditation, ftc-health-breach-notification-rule, clia, iec-80001-1

## threat
ransomware, phishing, credential-compromise, third-party-compromise, medical-device-vulnerabilities,
ehr-outage, data-exfiltration, insider-misuse, ddos, business-email-compromise, cloud-misconfiguration,
software-supply-chain, legacy-systems, help-desk-social-engineering

## control
(csf_function in Govern / Identify / Protect / Detect / Respond / Recover)
cybersecurity-governance, risk-analysis, asset-inventory, medical-device-inventory, vendor-risk-management,
business-associate-agreements, multifactor-authentication, privileged-access-management,
identity-lifecycle, access-reviews, network-segmentation, secure-configuration, patch-management,
vulnerability-management, email-security, encryption, data-loss-prevention, security-awareness-training,
help-desk-verification, sbom-management, clinical-engineering-it-collaboration, cloud-security-posture,
logging-monitoring, endpoint-detection-response, information-sharing, incident-response-plans,
cyber-incident-exercises, downtime-procedures, offline-backups, restoration-testing, contingency-planning

## technology
(category: Clinical systems / Administrative and financial systems / Data exchange / Medical devices /
Facility systems / Infrastructure / Emerging technologies)
ehr-systems, practice-management-systems, revenue-cycle-systems, laboratory-information-systems,
radiology-pacs, pharmacy-information-systems, clinical-decision-support, patient-portals,
telehealth-platforms, health-information-exchange, healthcare-clearinghouses, fhir-apis,
iomt-devices, infusion-pumps, patient-monitoring, medical-imaging-equipment, implantable-devices,
medication-dispensing-cabinets, building-automation, nurse-call-systems, real-time-location-systems,
cloud-hosting, identity-access-management,
ai-clinical-documentation, remote-patient-monitoring, predictive-analytics, precision-medicine,
robotic-surgery, hospital-at-home, digital-therapeutics

## standard
hl7-fhir, hl7-v2, hl7-cda, x12-transactions, ncpdp-script, dicom, loinc, snomed-ct, icd-10-cm, icd-10-pcs,
cpt, hcpcs, rxnorm, ieee-11073, ihe-profiles, smart-on-fhir, cds-hooks, bulk-fhir, uscdi,
direct-secure-messaging, npi

## payer
medicare, medicare-advantage, medicare-part-d, medicaid, chip, employer-sponsored-insurance,
aca-marketplace, tricare, va-health-care, indian-health-service, out-of-pocket, workers-compensation

## program
nndss, immunization-programs, hospital-preparedness-program, strategic-national-stockpile,
laboratory-response-network, syndromic-surveillance, vital-statistics, brfss, wastewater-surveillance,
chronic-disease-prevention, maternal-child-health, environmental-health, injury-prevention,
tobacco-control, overdose-prevention

## condition
diabetes-mellitus, coronary-heart-disease, stroke, hypertension, copd, asthma, chronic-kidney-disease,
depression, obesity, influenza, covid-19, measles, tuberculosis, hiv-infection, opioid-use-disorder,
alzheimer-disease, arthritis

## journey
outpatient-revenue-cycle, hospital-admission-discharge, prior-authorization, claims-adjudication-appeals,
medicare-enrollment, public-health-case-reporting, e-prescribing, referral-information-exchange,
provider-credentialing-enrollment, breach-response

## facility (care settings)
general-acute-care-hospital, critical-access-hospital, rural-emergency-hospital, childrens-hospital,
psychiatric-hospital, long-term-care-hospital, inpatient-rehabilitation-facility, ambulatory-surgical-center,
physician-office, federally-qualified-health-center, urgent-care-center, freestanding-emergency-department,
skilled-nursing-facility, home-health-agency, hospice, dialysis-facility, clinical-laboratory,
retail-pharmacy, public-health-department, blood-establishment

## segment
hospitals-health-systems, outpatient-ambulatory, post-acute-long-term-care, health-insurance,
medical-technology, pharmaceutical-supply, health-information-technology, public-health-system,
clinical-laboratories, telehealth

## category (ecosystem; the seven HPH subsectors first)
direct-patient-care, health-information-technology-subsector, health-plans-payers,
mass-fatality-management, medical-materials, laboratories-blood-pharmaceuticals, public-health,
research-academic-medicine, workforce-education, medical-supply-distribution, emergency-medical-services

## org
hhs, cms, cdc, fda, aspr, hrsa, ahrq, nih, nlm, astp-onc, hhs-ocr, samhsa, ihs, va-vha, dha, cisa, fbi,
hl7-international, x12, ncpdp, ihe-international, regenstrief-institute, snomed-international, ama,
aami, ieee-sa, joint-commission, aha, naccho, astho, aphl, cste, health-isac, sequoia-project, who

## safety (patient safety)
swiss-cheese-model, root-cause-analysis, healthcare-associated-infections, medication-safety,
diagnostic-safety, falls-prevention, surgical-safety-checklist, hand-hygiene, sepsis-recognition,
alarm-safety, high-reliability-organizations, just-culture, health-it-safety, safety-reporting-systems

## guidance
physical-security: workplace-violence-prevention, hospital-access-control, infant-abduction-prevention,
controlled-substance-security, active-threat-preparedness, visitor-management, critical-utilities-protection
emergency-preparedness: hospital-incident-command-system, surge-capacity-planning, healthcare-coalitions,
evacuation-shelter-in-place, emergency-communications, mass-casualty-triage, pandemic-preparedness,
medical-countermeasure-dispensing, crisis-standards-of-care, extreme-weather-utility-loss
resilience: business-continuity-healthcare, ehr-downtime-planning, drug-device-supply-resilience,
third-party-concentration-risk, workforce-resilience, revenue-cycle-continuity, cyber-recovery-planning,
community-resilience

## incident
change-healthcare-2024, wannacry-nhs-2017, universal-health-services-2020, scripps-health-2021,
ascension-2024, crowdstrike-outage-2024, baxter-north-cove-2024, synnovis-2024, anthem-breach-2015,
hse-ireland-2021, dallas-ebola-2014, oncology-drug-shortage-2023

## course
(about 20; owned by courses.yaml) hph-sector-foundations, us-healthcare-system-101, hospital-operations,
health-economics-nhe, health-insurance-coverage, public-health-foundations, disease-ontologies-mondo,
ehr-foundations, interoperability-fhir, healthcare-admin-journeys, revenue-cycle-claims,
healthcare-cybersecurity-foundations, ransomware-resilience-hospitals, medical-device-security,
hipaa-security-rule-essentials, patient-safety-foundations, emergency-preparedness-hospitals,
medical-supply-chain, healthcare-data-statistics, health-it-regulation
