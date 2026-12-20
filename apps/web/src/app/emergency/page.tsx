import type { Metadata } from "next";
import { Callout } from "@atlas/ui";
import { Library } from "@/components/Library";

export const metadata: Metadata = { title: "Emergency Preparedness", description: "How hospitals, health systems and public health agencies prepare for, respond to and recover from emergencies: incident command, surge capacity, coalitions, evacuation, mass casualty triage, pandemics and crisis standards of care." };
export default function Page() {
  return <Library href="/emergency" table="guidance_topics" qs="?module=emergency-preparedness" title="Emergency Preparedness" noun="topics" description="How hospitals, health systems and public health agencies prepare for, respond to and recover from emergencies: incident command, surge capacity, coalitions, evacuation, mass casualty triage, pandemics and crisis standards of care."
    notice={<Callout title="General principles">Educational material about preparedness. In an emergency, call 911 and follow local authorities and your organisation's own plan. Try surge planning on a fictional hospital in the Simulation Laboratory.</Callout>} />;
}
