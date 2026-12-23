import type { Metadata } from "next";
import { RecordGrid, SegmentModule } from "@/components/hph/Segment";

export const metadata: Metadata = { title: "Post-Acute and Long-Term Care", description: "Skilled nursing, home health, hospice, rehabilitation and long-term care: the settings people move to after a hospital stay, and their resilience needs." };
export default function Page() {
  return <SegmentModule slug="post-acute-long-term-care" href="/post-acute"
    after={<RecordGrid table="facility_types" title="Post-acute and long-term care settings" sub="Generic educational profiles, not real facilities" categories={["Post-acute care"]} />} />;
}
