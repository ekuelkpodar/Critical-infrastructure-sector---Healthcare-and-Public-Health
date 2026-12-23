import type { Metadata } from "next";
import Link from "next/link";
import { Callout } from "@atlas/ui";
import { Library } from "@/components/Library";

export const metadata: Metadata = { title: "Conditions and Disease Burden", description: "Chronic and infectious conditions that shape health care demand and public health work, with surveillance data and reviewed MONDO disease ontology mappings." };
export default function Page() {
  return <Library href="/conditions" table="conditions" title="Conditions and Disease Burden" noun="conditions"
    description="The chronic and infectious conditions that drive much of health care demand and public health work. Each profile explains why the condition matters at population level, how it is prevented and monitored, and links to state survey estimates and the disease ontology."
    notice={<Callout title="Population health, not medical advice">These profiles describe conditions at the level of populations and systems. They do not give diagnostic or treatment advice. Each condition with a reviewed ontology mapping links to its MONDO class in the <Link className="link" href="/disease-intelligence">Disease Intelligence</Link> integration.</Callout>}
    metaKeys={[{ key: "icd10_codes", label: "ICD-10" }]} />;
}
