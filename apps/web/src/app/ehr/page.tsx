import type { Metadata } from "next";
import Link from "next/link";
import { Callout } from "@atlas/ui";
import { RecordGrid, SegmentModule } from "@/components/hph/Segment";

export const metadata: Metadata = { title: "Electronic Health Records", description: "EHRs and the clinical and administrative systems around them: what they do, how they exchange data, certification, downtime and security." };
export default function Page() {
  return <SegmentModule slug="health-information-technology" href="/ehr" stats={false}
    notice={<Callout title="No adoption statistics are loaded">National EHR adoption and interoperability rates (ASTP/ONC, from the AHA IT Supplement) are not yet ingested, so none are shown. For the standards these systems use, see <Link className="link" href="/interoperability">Interoperability and Standards</Link>; for outages, see <Link className="link" href="/resilience/ehr-downtime-planning">EHR downtime planning</Link>.</Callout>}
    after={<><RecordGrid table="technologies" title="Clinical systems" categories={["Clinical systems"]} />
      <RecordGrid table="technologies" title="Administrative and data exchange systems" categories={["Administrative and financial systems", "Data exchange"]} /></>} />;
}
