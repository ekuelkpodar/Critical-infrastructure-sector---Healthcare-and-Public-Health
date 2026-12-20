import type { Metadata } from "next";
import { Badge, Callout } from "@atlas/ui";
import { ContentBrowser } from "@/components/ContentBrowser";
import { getList } from "@/components/content";
import { PageHeader, crumbsFor } from "@/components/PageHeader";

export const metadata: Metadata = { title: "Care Setting Taxonomy", description: "Educational profiles of the kinds of places care is delivered — hospitals, clinics, nursing facilities, laboratories, pharmacies and public health departments — with their systems, payers, safety and resilience considerations." };

export default async function Page() {
  const list = await getList("facility_types");
  return (
    <div>
      <PageHeader title="Care Setting Taxonomy" crumbs={crumbsFor("/facilities")} badges={<Badge>{list.count} care settings</Badge>} description="Educational profiles of the kinds of places care is delivered: what each setting is for, the services and staff it typically has, the systems it runs on, how it is paid, and its patient safety, cybersecurity and resilience considerations." />
      <div className="mb-4"><Callout title="Generic types, not real sites">Every profile describes a category of care setting. The Atlas does not map, list or describe individual hospitals or clinics, their capacity, layouts, systems or security.</Callout></div>
      <ContentBrowser items={list.items} noun="care settings" />
    </div>
  );
}
