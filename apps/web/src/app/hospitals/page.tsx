import type { Metadata } from "next";
import Link from "next/link";
import { Callout } from "@atlas/ui";
import { HospitalStats } from "@/components/hph/HospitalStats";
import { RecordGrid, SegmentModule } from "@/components/hph/Segment";

export const metadata: Metadata = { title: "Hospitals and Health Systems", description: "Acute care hospitals and health systems: types, ownership, state counts from CMS, employment and the systems and rules they run on." };
export default function Page() {
  return <SegmentModule slug="hospitals-health-systems" href="/hospitals"
    notice={<Callout title="Aggregates only">Hospital counts are aggregated to state from the CMS Hospital General Information file. The Atlas does not list, map or rank individual hospitals. For the admission-to-discharge workflow see the <Link className="link" href="/journeys/hospital-admission-discharge">administrative journey</Link>.</Callout>}
    before={<HospitalStats />}
    after={<RecordGrid table="facility_types" title="Hospital care settings" sub="Generic educational profiles, not real facilities" categories={["Hospitals"]} />} />;
}
