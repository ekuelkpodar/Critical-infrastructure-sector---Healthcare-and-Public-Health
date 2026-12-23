import type { Metadata } from "next";
import { Badge, Card, CardTitle, SourceList } from "@atlas/ui";
import { BarChart } from "@/components/charts";
import { PageHeader, crumbsFor } from "@/components/PageHeader";
import { IndustryTable } from "@/components/tables";
import { api } from "@/lib/api";
import { sourceLine } from "@/lib/series";

export const metadata: Metadata = { title: "Industry Classification", description: "The NAICS 62 health care and social assistance taxonomy, from the sector to six-digit industries, with establishment counts." };

export default async function Industries() {
  const d = await api<any>("/industries");
  const groups = d.industries.filter((i: any) => i.level === 4);
  return (
    <div className="space-y-6">
      <PageHeader title="Industry Classification" crumbs={crumbsFor("/industries")} badges={<><Badge tone="accent">NAICS 2022 · Sector 62</Badge><Badge>{d.industries.length} categories</Badge></>}
        description="Establishments that provide health care and social assistance: ambulatory care, hospitals, nursing and residential care, and social assistance. Browse the official industry classification from the sector down to individual industries." />
      <Card>
        <CardTitle sub={`Establishments with paid employees, ${d.establishments_period}. Select a bar to open the industry group.`}>Industry groups compared</CardTitle>
        <BarChart title={`Establishments by NAICS 62 industry group, ${d.establishments_period}`} unit="establishments" horizontal labels categories={groups.map((g: any) => `${g.code} ${g.title.replace(/ Manufacturing$/, "")}`)}
          series={[{ name: "Establishments", data: groups.map((g: any) => g.establishments) }]} links={groups.map((g: any) => `/industries/${g.code}`)} source={sourceLine(d.establishments_provenance)} />
      </Card>
      <Card>
        <CardTitle sub="Sortable. A dash means the count is not in the loaded extract — it does not mean zero.">Full taxonomy</CardTitle>
        <IndustryTable rows={d.industries} period={d.establishments_period} />
      </Card>
      <Card><SourceList sources={d.sources} /></Card>
    </div>
  );
}
