"use client";
import Link from "next/link";
import { Card, CardTitle, ErrorState, Loading, Select } from "@atlas/ui";
import { BarChart, LineChart } from "@/components/charts";
import { useApi } from "@/lib/client";
import { sourceLine } from "@/lib/series";
import { useUrlState } from "@/lib/urlstate";

type Ind = { key: string; label: string; latest_period: string | null; us_median: number | null; condition: { slug: string; name: string } | null };
type Data = { loaded: boolean; message?: string; indicators: Ind[]; indicator: string; year: string; years: string[]; notes: string[]; provenance: any;
  us_trend: { period: string; value: number | null }[]; states: { code: string; name: string; value: number | null; suppression_status: string }[] };

/** CDC BRFSS state estimates: pick an indicator and year; states are sorted by value with withheld estimates listed, never zero-filled. */
export function BrfssExplorer({ initialIndicator }: { initialIndicator?: string }) {
  const [s, set] = useUrlState({ indicator: initialIndicator ?? "", year: "" });
  const qs = new URLSearchParams();
  if (s.indicator) qs.set("indicator", s.indicator);
  if (s.year) qs.set("year", s.year);
  const d = useApi<Data>(`/public-health/indicators?${qs.toString()}`);
  if (d.loading && !d.data) return <Loading label="Loading indicators" />;
  if (d.error) return <ErrorState message={d.error} onRetry={d.reload} />;
  if (!d.data?.loaded) return <p className="rounded-lg border border-dashed border-line bg-surface p-4 text-sm text-muted">{d.data?.message ?? "Not loaded."}</p>;
  const x = d.data;
  const ind = x.indicators.find((i) => i.key === x.indicator);
  const withValue = x.states.filter((r) => r.value != null).sort((a, b) => (b.value ?? 0) - (a.value ?? 0));
  const withheld = x.states.filter((r) => r.value == null);
  const src = sourceLine(x.provenance);
  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-end gap-3">
        <Select label="Indicator" value={x.indicator} onChange={(v) => set({ indicator: v, year: "" })} options={x.indicators.map((i) => ({ value: i.key, label: i.label }))} className="min-w-72" />
        <Select label="Year" value={x.year} onChange={(v) => set({ year: v })} options={x.years.slice().reverse().map((y) => ({ value: y, label: y }))} />
        <Link className="link text-sm" href={`/atlas?metric=brfss-prevalence&entity=${encodeURIComponent(x.indicator)}&period=${x.year}`}>Show on the map</Link>
        {ind?.condition && <Link className="link text-sm" href={`/conditions/${ind.condition.slug}`}>About {ind.condition.name.toLowerCase()}</Link>}
      </div>
      <div className="grid gap-5 xl:grid-cols-[minmax(0,2fr)_minmax(0,1fr)]">
        <Card><CardTitle sub={`${ind?.label ?? x.indicator}, percent of adults, ${x.year}, by state (crude prevalence)`}>States</CardTitle>
          <BarChart title={`${ind?.label ?? x.indicator}, ${x.year}`} unit="percent" horizontal categories={withValue.map((r) => r.name)} series={[{ name: x.year, data: withValue.map((r) => r.value) }]} source={src} />
          {withheld.length > 0 && <p className="mt-2 text-xs text-muted">No published estimate for: {withheld.map((r) => r.name).join(", ")}. These are withheld or not collected, not zero.</p>}
        </Card>
        <Card><CardTitle sub="Median of state estimates published by CDC, by year">Median across states</CardTitle>
          <LineChart title={`${ind?.label ?? x.indicator}, median of states`} unit="percent" height={240} series={[{ name: "State median", data: x.us_trend.map((p) => [p.period, p.value] as [string, number | null]) }]} source={src} />
          <ul className="mt-3 list-disc space-y-1 pl-5 text-xs text-muted">{x.notes.map((n) => <li key={n}>{n}</li>)}</ul>
        </Card>
      </div>
    </div>
  );
}
