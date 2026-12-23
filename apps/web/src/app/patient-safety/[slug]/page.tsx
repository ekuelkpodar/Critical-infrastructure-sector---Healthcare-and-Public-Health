import { ContentDetailPage, ExternalLinkRow, detailMetadata } from "@/components/content";

type P = { params: Promise<{ slug: string }> };
export async function generateMetadata({ params }: P) { return detailMetadata("safety_controls", (await params).slug); }
export default async function Page({ params }: P) {
  const { slug } = await params;
  return <ContentDetailPage table="safety_controls" slug={slug} moduleHref="/patient-safety" order={["what_it_is", "why_it_matters", "key_elements", "common_pitfalls", "related_requirements"]} />;
}
