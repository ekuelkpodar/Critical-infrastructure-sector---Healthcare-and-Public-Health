import type { Metadata } from "next";
import Link from "next/link";
import { Callout } from "@atlas/ui";
import { Library } from "@/components/Library";

export const metadata: Metadata = { title: "Interoperability and Standards", description: "The standards that let health information move: HL7 FHIR, C-CDA, X12 transactions, NCPDP, DICOM, terminologies such as SNOMED CT, LOINC, RxNorm and ICD-10, and identifiers such as the NPI." };
export default function Page() {
  return <Library href="/interoperability" table="health_it_standards" title="Interoperability and Standards" noun="standards"
    description="Health information moves between systems only when both sides agree on structure, meaning and transport. These profiles explain each major standard, where it is required by regulation, and what to watch for when securing it."
    notice={<Callout title="Summaries, not specifications">The Atlas summarises standards and points to their stewards; it does not reproduce them. Version requirements change through rulemaking (for example ASTP/ONC certification rules) — check the cited sources. Follow the guided path <Link className="link" href="/graph?path=data-follows-the-patient">Data follows the patient</Link> to see how they fit together.</Callout>}
    facets={[{ key: "category", label: "Kind of standard" }]} />;
}
