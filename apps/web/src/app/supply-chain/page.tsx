import type { Metadata } from "next";
import { Suspense } from "react";
import { Badge, Loading } from "@atlas/ui";
import { PageHeader, crumbsFor } from "@/components/PageHeader";
import { api } from "@/lib/api";
import { SupplyChainExplorer } from "./SupplyChainExplorer";

export const metadata: Metadata = { title: "Medical Supply Chain", description: "How drugs, devices and supplies move from raw materials and manufacturers through distributors to care settings, shown as industry-level relationships with evidence status." };

export default async function Page() {
  const d = await api<any>("/supply-chain");
  return (
    <div>
      <PageHeader title="Medical Supply Chain" crumbs={crumbsFor("/supply-chain")} badges={<><Badge>{d.nodes.length} industry categories</Badge><Badge>{d.links.length} relationships</Badge><Badge tone="accent">No company-to-company links</Badge></>}
        description="How drugs, devices and supplies move from manufacturers through distributors and group purchasing to hospitals, pharmacies and patients. Relationships are between industry categories, each labelled with its confidence and evidence status." />
      <Suspense fallback={<Loading />}><SupplyChainExplorer data={d} /></Suspense>
    </div>
  );
}
