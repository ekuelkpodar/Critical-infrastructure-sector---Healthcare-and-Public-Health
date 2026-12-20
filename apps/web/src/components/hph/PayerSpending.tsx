import { Card, CardTitle } from "@atlas/ui";
import { BarChart, LineChart } from "@/components/charts";
import { api } from "@/lib/api";
import { getObs, sourceLine, toSeries } from "@/lib/series";

type Spending = { loaded: boolean; year: string; by_payer: { key: string; label: string; value: number | null }[]; provenance: any };

/** NHE by source of funds for the latest year (all payers). */
export async function PayerMix() {
  const s = await api<Spending>("/spending");
  if (!s.loaded) return null;
  const rows = s.by_payer.filter((p) => p.value != null);
  return (
    <Card>
      <CardTitle sub={`National health expenditure by source of funds, ${s.year}, U.S. dollars (CMS National Health Expenditure Accounts)`}>Who pays for health care</CardTitle>
      <BarChart title={`National health expenditure by payer, ${s.year}`} unit="USD" horizontal labels categories={rows.map((r) => r.label)} series={[{ name: s.year, data: rows.map((r) => r.value) }]} source={sourceLine(s.provenance)} />
      <p className="mt-2 text-xs text-muted">CMS source-of-funds categories do not line up one-to-one with programs: for example Medicare Advantage spending sits under Medicare, and CHIP is reported separately from Medicaid.</p>
    </Card>
  );
}

/** One payer's share of national health expenditure over time, by CMS source-of-funds key. */
export async function PayerTrend({ nheKey, name }: { nheKey: string | null | undefined; name: string }) {
  if (!nheKey) return <p className="rounded-lg border border-dashed border-line bg-surface p-4 text-sm text-muted">CMS does not report a separate source-of-funds line for this program, so no spending series is shown. This is missing data, not zero.</p>;
  const res = await getObs(`metric=health-expenditure-by-payer&region=US&dataset=cms-nhe&entity=${encodeURIComponent(`nhe:total|${nheKey}`)}&limit=200`);
  if (!res.rows.length) return <p className="rounded-lg border border-dashed border-line bg-surface p-4 text-sm text-muted">No national health expenditure series is loaded for this payer.</p>;
  return (
    <Card>
      <CardTitle sub={`Annual spending recorded under the CMS source of funds “${res.rows[0].entity_label}”, nominal U.S. dollars`}>Spending over time</CardTitle>
      <LineChart title={`National health expenditure paid by ${name}`} unit="USD" area series={toSeries(res.rows, "entity_key", { [`nhe:total|${nheKey}`]: name })} source={sourceLine(res.provenance["cms-nhe"])} />
    </Card>
  );
}
