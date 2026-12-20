import type { Metadata } from "next";
import { Callout } from "@atlas/ui";
import { Library } from "@/components/Library";

export const metadata: Metadata = { title: "Resilience Intelligence", description: "Operational resilience for health care organisations: continuity of care, EHR downtime, supply resilience, third-party concentration, workforce, revenue cycle continuity and cyber recovery." };
export default function Page() {
  return <Library href="/resilience" table="guidance_topics" qs="?module=resilience" title="Resilience Intelligence" noun="topics" description="Operational resilience for health care organisations: continuity of care, EHR downtime, supply resilience, third-party concentration, workforce, revenue cycle continuity and cyber recovery."
    notice={<Callout title="General principles">Concepts and prompts for planning. Try the ideas on fictional systems in the Simulation Laboratory, for example the EHR downtime backlog and medical supply shortage models.</Callout>} />;
}
