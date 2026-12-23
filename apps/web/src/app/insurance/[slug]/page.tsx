import { ContentDetailPage, detailMetadata } from "@/components/content";
import { PayerTrend } from "@/components/hph/PayerSpending";

type P = { params: Promise<{ slug: string }> };
export async function generateMetadata({ params }: P) { return detailMetadata("payer_programs", (await params).slug); }
export default async function Page({ params }: P) {
  const { slug } = await params;
  return <ContentDetailPage table="payer_programs" slug={slug} moduleHref="/insurance"
    order={["who_it_covers", "how_it_is_financed", "administered_by", "key_features", "transactions", "program_integrity", "resilience_considerations"]}
    before={(d) => <PayerTrend nheKey={d.nhe_key} name={d.name} />} />;
}
