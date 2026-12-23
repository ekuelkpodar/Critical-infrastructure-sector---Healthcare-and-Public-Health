import { ContentDetailPage, detailMetadata } from "@/components/content";
import { SegmentStats } from "@/components/SegmentStats";

type P = { params: Promise<{ slug: string }> };
export async function generateMetadata({ params }: P) { return detailMetadata("segments", (await params).slug); }
const SEGMENT_ORDER = ["what_it_is", "why_it_matters", "major_service_lines", "value_chain", "key_actors", "trends", "resilience", "sections"];

export default async function Segment({ params }: P) {
  const { slug } = await params;
  return <ContentDetailPage table="segments" slug={slug} moduleHref={`/segments/${slug}`} order={SEGMENT_ORDER} before={(d) => <SegmentStats codes={d.naics ?? []} />} />;
}
