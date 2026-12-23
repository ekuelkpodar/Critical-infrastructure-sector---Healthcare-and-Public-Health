import type { Metadata } from "next";
import { Callout } from "@atlas/ui";
import { Library } from "@/components/Library";

export const metadata: Metadata = { title: "Administrative Journeys", description: "Step-by-step journeys through healthcare administration: the revenue cycle, admission and discharge, prior authorization, claims and appeals, enrollment, public health reporting, e-prescribing, referrals, credentialing and breach response." };
export default function Page() {
  return <Library href="/journeys" table="admin_journeys" title="Administrative Journeys" noun="journeys"
    description="Health care runs on administrative workflows that most people never see. Each journey walks through the steps, who does them, the systems and standards involved, the rules that apply, and where things commonly go wrong — including the cyber risks and controls at each step."
    notice={<Callout title="Generic workflows">Journeys describe typical U.S. processes in general terms. Real organisations, payers and states differ; the cited sources and the Regulations module give the authoritative requirements.</Callout>}
    metaKeys={[{ key: "steps", label: "Steps:", tone: "neutral" }]} />;
}
