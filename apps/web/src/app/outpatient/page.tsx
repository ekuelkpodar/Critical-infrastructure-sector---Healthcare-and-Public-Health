import type { Metadata } from "next";
import Link from "next/link";
import { Callout } from "@atlas/ui";
import { RecordGrid, SegmentModule } from "@/components/hph/Segment";

export const metadata: Metadata = { title: "Outpatient and Ambulatory Care", description: "Physician offices, clinics, ambulatory surgery, urgent care, laboratories and telehealth: what they do, how they are paid and what they depend on." };
export default function Page() {
  return <SegmentModule slug="outpatient-ambulatory" href="/outpatient"
    notice={<Callout title="Follow a visit">Most care happens outside hospitals. To see how a clinic visit turns into a claim and a payment, open the <Link className="link" href="/journeys/outpatient-revenue-cycle">outpatient revenue cycle journey</Link>.</Callout>}
    after={<><RecordGrid table="facility_types" title="Outpatient and diagnostic care settings" sub="Generic educational profiles, not real facilities" categories={["Outpatient care", "Diagnostics", "Pharmacy"]} />
      <RecordGrid table="segments" title="Related segments" categories={["Care delivery", "Diagnostics", "Information and data"]} /></>} />;
}
