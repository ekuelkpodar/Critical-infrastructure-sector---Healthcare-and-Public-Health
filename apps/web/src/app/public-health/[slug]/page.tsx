import { ContentDetailPage, detailMetadata } from "@/components/content";

type P = { params: Promise<{ slug: string }> };
export async function generateMetadata({ params }: P) { return detailMetadata("public_health_programs", (await params).slug); }
export default async function Page({ params }: P) {
  const { slug } = await params;
  return <ContentDetailPage table="public_health_programs" slug={slug} moduleHref="/public-health" order={["purpose", "how_it_works", "data_flows", "partners", "legal_basis", "resilience_considerations"]} />;
}
