import type { Metadata } from "next";
import { Callout } from "@atlas/ui";
import { Library } from "@/components/Library";
import { BowTie, HierarchyOfControls, ProtectionLayers, SwissCheese } from "@/components/SafetyDiagrams";

export const metadata: Metadata = { title: "Patient Safety", description: "How health care prevents harm: safety culture, medication safety, infection prevention, diagnostic safety, handoffs, device safety and learning from events." };
export default function Page() {
  return <Library href="/patient-safety" table="safety_controls" title="Patient Safety" noun="topics"
    description="Patient safety is the work of preventing avoidable harm during care by designing safer systems, building a just culture and learning from what goes wrong. Start with four ideas, then explore each topic."
    notice={<Callout title="Education, not clinical guidance">This module explains safety principles at the system level. It is not clinical advice and does not replace an organisation's policies, professional judgement or the cited guidance.</Callout>}
    before={() => <section aria-label="Core concepts" className="grid gap-5 lg:grid-cols-2"><SwissCheese /><BowTie /><ProtectionLayers /><HierarchyOfControls /></section>} />;
}
