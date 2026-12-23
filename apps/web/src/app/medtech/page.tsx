import type { Metadata } from "next";
import Link from "next/link";
import { Callout } from "@atlas/ui";
import { RecordGrid, SegmentModule } from "@/components/hph/Segment";

export const metadata: Metadata = { title: "Medical Technology", description: "Medical devices and equipment: how they are made, regulated and connected, and how hospitals keep connected devices safe and secure." };
export default function Page() {
  return <SegmentModule slug="medical-technology" href="/medtech"
    notice={<Callout title="Defensive focus">Device security content covers inventory, patching coordination, segmentation and procurement requirements. It contains no vulnerability details for any real product. See the guided path <Link className="link" href="/graph?path=devices-at-the-bedside">Devices at the bedside</Link>.</Callout>}
    after={<><RecordGrid table="technologies" title="Medical device categories" categories={["Medical devices"]} />
      <RecordGrid table="regulatory_documents" title="Device and laboratory oversight" sub="Regulations and guidance on device cybersecurity and laboratory quality" categories={["Medical device cybersecurity", "Laboratory regulation"]} /></>} />;
}
