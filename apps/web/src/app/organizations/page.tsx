import type { Metadata } from "next";
import { Badge, Callout } from "@atlas/ui";
import { ContentBrowser } from "@/components/ContentBrowser";
import { getList } from "@/components/content";
import { PageHeader, crumbsFor } from "@/components/PageHeader";

export const metadata: Metadata = { title: "Organizations", description: "A directory of the federal agencies, standards bodies, accreditors, associations and information-sharing organisations of the Healthcare and Public Health sector, built from public information." };

export default async function Page() {
  const list = await getList("organizations");
  return (
    <div>
      <PageHeader title="Organizations" crumbs={crumbsFor("/organizations")} badges={<Badge>{list.count} organizations</Badge>}
        description="Who shapes the sector: federal agencies, public health associations, standards development organisations, accreditors, professional associations and information-sharing bodies." />
      <div className="mb-4"><Callout title="Public information only">Profiles summarize what organizations publish about themselves and link to official sites. The Atlas does not profile individual hospitals or companies, and does not assess, rank or infer any organization’s security, safety or quality performance.</Callout></div>
      <ContentBrowser items={list.items} noun="organizations" metaKeys={[{ key: "hq_country", tone: "neutral" }]} />
    </div>
  );
}
