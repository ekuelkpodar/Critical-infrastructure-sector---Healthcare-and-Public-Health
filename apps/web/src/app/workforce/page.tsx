import type { Metadata } from "next";
import { Badge, Callout, Card, CardTitle, formatValue } from "@atlas/ui";
import { LineChart } from "@/components/charts";
import { PageHeader, crumbsFor } from "@/components/PageHeader";
import { api } from "@/lib/api";
import { sourceLine } from "@/lib/series";

export const metadata: Metadata = { title: "Healthcare Workforce", description: "Health care employment by setting from the BLS Current Employment Statistics, and establishments, employment and payroll by industry from Census County Business Patterns." };

type W = { monthly: { key: string; label: string; series: { period: string; value: number | null }[] }[]; monthly_provenance: any;
  annual_year: string | null; annual: { key: string; label: string; establishments?: number | null; employment?: number | null; "annual-payroll"?: number | null }[]; annual_provenance: any; notes: string[] };

export default async function Page() {
  const w = await api<W>("/workforce");
  return (
    <div className="space-y-6">
      <PageHeader title="Healthcare Workforce" crumbs={crumbsFor("/workforce")} badges={<Badge tone="accent">Public statistics</Badge>}
        description="Health care is one of the largest employers in the country. These series show how many people work in each care setting, from two federal programs that are kept separate." />
      <Callout title="Two programs, two answers">{w.notes.join(" ")} Counts by occupation (nurses, physicians, technicians) come from BLS Occupational Employment and Wage Statistics, which is not yet loaded.</Callout>
      {w.monthly.length > 0 && (
        <Card><CardTitle sub="All employees, thousands converted to persons, seasonally adjusted, monthly">Employment by care setting</CardTitle>
          <LineChart title="Health care employment by setting" unit="employees" series={w.monthly.map((m, i) => ({ key: m.key, slot: i, name: m.label, data: m.series.map((p) => [p.period, p.value] as [string, number | null]) }))} source={sourceLine(w.monthly_provenance)} /></Card>
      )}
      {w.annual.length > 0 && (
        <Card><CardTitle sub={`County Business Patterns, ${w.annual_year}: establishments with paid employees, mid-March employment and annual payroll`}>By industry</CardTitle>
          <div className="overflow-x-auto"><table className="w-full text-sm">
            <caption className="sr-only">Health care industries, County Business Patterns {w.annual_year}</caption>
            <thead><tr className="border-b border-line text-left"><th scope="col" className="py-1.5">Industry (NAICS)</th><th scope="col" className="text-right">Establishments</th><th scope="col" className="text-right">Employment</th><th scope="col" className="text-right">Annual payroll</th></tr></thead>
            <tbody>{w.annual.map((r) => (
              <tr key={r.key} className="border-b border-line/60"><th scope="row" className="py-1.5 text-left font-normal">{r.label} <span className="text-xs text-muted">({r.key.replace("naics:", "")})</span></th>
                <td className="num text-right">{formatValue(r.establishments ?? null, "establishments", { compact: false })}</td>
                <td className="num text-right">{formatValue(r.employment ?? null, "employees", { compact: false })}</td>
                <td className="num text-right">{formatValue(r["annual-payroll"] ?? null, "USD")}</td></tr>
            ))}</tbody></table></div>
          <p className="mt-2 text-xs text-muted">An em dash means the value is withheld by the source or not published, not zero. Source: {sourceLine(w.annual_provenance)}</p></Card>
      )}
    </div>
  );
}
