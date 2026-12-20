import type { Metadata } from "next";
import { Suspense } from "react";
import { Loading } from "@atlas/ui";
import { BrfssExplorer } from "@/components/hph/BrfssExplorer";
import { RecordGrid, SegmentModule } from "@/components/hph/Segment";

export const metadata: Metadata = { title: "Public Health", description: "The governmental public health system: surveillance, laboratories, preparedness, immunization and chronic disease prevention, with CDC BRFSS state indicators." };
export default function Page() {
  return <SegmentModule slug="public-health-system" href="/public-health" stats={false}
    before={<section aria-labelledby="brfss"><h2 id="brfss" className="mb-2 text-lg font-semibold">Population health indicators (CDC BRFSS)</h2><Suspense fallback={<Loading />}><BrfssExplorer /></Suspense></section>}
    after={<RecordGrid table="public_health_programs" title="Public health programs" sub="Surveillance, preparedness, prevention and data systems" limit={30} />} />;
}
