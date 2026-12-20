import type { Metadata } from "next";
import { Suspense } from "react";
import { Badge, Callout, Loading } from "@atlas/ui";
import { PageHeader, crumbsFor } from "@/components/PageHeader";
import { StatExplorer } from "@/components/StatExplorer";

export const metadata: Metadata = { title: "National Statistics", description: "Every loaded healthcare and public health indicator — spending, capacity, workforce, prices, population health and the health care economy — as dated observations with provenance." };

export default function Page() {
  return (
    <div>
      <PageHeader title="National Statistics" crumbs={crumbsFor("/statistics")} badges={<Badge tone="accent">Public statistics</Badge>} description="Every indicator loaded into the Atlas, with its definition, period, source and limitations. Pick a domain, a metric and a series; download what you see." />
      <div className="mb-5"><Callout title="What is and is not here">Loaded: CMS National Health Expenditure Accounts, CMS hospital directory aggregates, Census County Business Patterns, BLS employment and price indexes, and CDC BRFSS state estimates. Not loaded: hospital beds and utilisation, insurance coverage from the Census surveys, EHR adoption rates and breach statistics. Missing values are shown as missing, never as zero.</Callout></div>
      <Suspense fallback={<Loading />}><StatExplorer domains={["spending", "capacity", "workforce", "economic", "prices", "population_health"]} defaultMetric="health-expenditure" /></Suspense>
    </div>
  );
}
