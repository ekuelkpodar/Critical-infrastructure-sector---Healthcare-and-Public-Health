import Link from "next/link";
import { Card, CardTitle } from "@atlas/ui";
import { ContentDetailPage, detailMetadata } from "@/components/content";

type P = { params: Promise<{ slug: string }> };
export async function generateMetadata({ params }: P) { return detailMetadata("health_it_standards", (await params).slug); }
export default async function Page({ params }: P) {
  const { slug } = await params;
  return <ContentDetailPage table="health_it_standards" slug={slug} moduleHref="/interoperability" order={["what_it_is", "used_for", "where_it_appears", "version_notes", "regulatory_references", "security_considerations", "resources"]}
    aside={(d) => <Card><CardTitle>Steward</CardTitle>{d.steward_link ? <Link className="link text-sm" href={d.steward_link.route ?? "#"}>{d.steward_link.label}</Link> : <p className="text-sm text-muted">The steward is not profiled in the Atlas; see the cited sources.</p>}</Card>} />;
}
