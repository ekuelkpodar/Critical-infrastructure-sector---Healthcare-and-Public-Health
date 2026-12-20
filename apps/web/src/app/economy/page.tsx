import type { Metadata } from "next";
import Link from "next/link";
import { Suspense } from "react";
import { Badge, Callout, Card, CardTitle, Loading } from "@atlas/ui";
import { BarChart, LineChart } from "@/components/charts";
import { PayerMix } from "@/components/hph/PayerSpending";
import { PageHeader, crumbsFor } from "@/components/PageHeader";
import { StatExplorer } from "@/components/StatExplorer";
import { api } from "@/lib/api";
import { sourceLine } from "@/lib/series";

export const metadata: Metadata = { title: "Healthcare Economics", description: "National health expenditure from the CMS National Health Expenditure Accounts: totals since 1960, spending per person, share of GDP, and spending by type of service and payer." };

type P = { period: string; value: number | null };
type Spending = { loaded: boolean; message?: string; year: string; total: P[]; per_capita: P[]; share_of_gdp: P[]; by_service: { key: string; label: string; value: number | null }[]; provenance: any; notes: string[] };

export default async function Page() {
  const s = await api<Spending>("/spending");
  const src = s.loaded ? sourceLine(s.provenance) : undefined;
  const services = s.loaded ? s.by_service.filter((r) => r.key.startsWith("service:") && r.value != null).sort((a, b) => (b.value ?? 0) - (a.value ?? 0)) : [];
  const line = (rows: P[], name: string) => [{ name, data: rows.map((r) => [r.period, r.value] as [string, number | null]) }];
  return (
    <div className="space-y-6">
      <PageHeader title="Healthcare Economics" crumbs={crumbsFor("/economy")} badges={<><Badge tone="accent">Public statistics</Badge>{s.loaded && <Badge>CMS NHEA · latest year {s.year}</Badge>}</>}
        description="How much the United States spends on health care, on what, and who pays. Figures come from the CMS National Health Expenditure Accounts, the official estimates of total national health spending." />
      {!s.loaded ? <Callout tone="caution" title="Not loaded">{s.message}</Callout> : <>
        <div className="grid gap-5 xl:grid-cols-2">
          <Card><CardTitle sub="Total national health expenditure, nominal U.S. dollars, annual">National health expenditure since 1960</CardTitle>
            <LineChart title="National health expenditure" unit="USD" area series={line(s.total, "National health expenditure")} source={src} /></Card>
          <Card><CardTitle sub="National health expenditure divided by the U.S. population (an average, not typical spending)">Spending per person</CardTitle>
            <LineChart title="National health expenditure per capita" unit="USD" series={line(s.per_capita, "Per person")} source={src} /></Card>
          <Card><CardTitle sub="National health expenditure as a percent of gross domestic product">Share of the economy</CardTitle>
            <LineChart title="National health expenditure as a share of GDP" unit="percent" series={line(s.share_of_gdp, "Share of GDP")} source={src} /></Card>
          <Card><CardTitle sub={`Spending by type of service, ${s.year}. CMS service categories; some are subtotals of others, so do not add them up.`}>Spending by service</CardTitle>
            <BarChart title={`National health expenditure by service, ${s.year}`} unit="USD" horizontal labels categories={services.map((r) => r.label)} series={[{ name: s.year, data: services.map((r) => r.value) }]} source={src} /></Card>
        </div>
        <PayerMix />
        <Callout title="Reading these numbers">
          <ul className="list-disc space-y-1 pl-5">{s.notes.map((n) => <li key={n}>{n}</li>)}<li>Recent years are revised when CMS publishes a new release; the Atlas keeps each release as its own dataset version.</li></ul>
          <p className="mt-2">For prices see the CPI and PPI series in <Link className="link" href="/statistics">National Statistics</Link>; for employment see <Link className="link" href="/workforce">Healthcare Workforce</Link>.</p>
        </Callout>
      </>}
      <section aria-labelledby="explore"><h2 id="explore" className="mb-2 text-lg font-semibold">Explore every spending series</h2>
        <Suspense fallback={<Loading />}><StatExplorer domains={["spending"]} defaultMetric="health-expenditure" /></Suspense></section>
    </div>
  );
}
