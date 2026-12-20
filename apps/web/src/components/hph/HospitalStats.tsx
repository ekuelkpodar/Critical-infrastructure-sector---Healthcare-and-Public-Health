import { Card, CardTitle, StatCard, formatValue, suppressionLabel } from "@atlas/ui";
import { BarChart } from "@/components/charts";
import { api } from "@/lib/api";
import { sourceLine } from "@/lib/series";

type Row = { key: string; label: string; value: number | null };
type Hospitals = { loaded: boolean; message?: string; period: string; by_type: Row[]; by_ownership: Row[]; total: any; notes: string[]; provenance: any;
  states: { code: string; name: string; hospitals: number | null; emergency_services: number | null; suppression_status: string }[] };

/** Aggregated counts from the CMS Hospital General Information file. Facility rows are never stored or shown. */
export async function HospitalStats() {
  const h = await api<Hospitals>("/hospitals/stats");
  if (!h.loaded) return <p className="rounded-lg border border-dashed border-line bg-surface p-4 text-sm text-muted">{h.message} This is missing data, not zero.</p>;
  const src = sourceLine(h.provenance);
  return (
    <section aria-label="Hospital statistics" className="space-y-5">
      {h.total && <div className="grid gap-3 sm:grid-cols-2"><StatCard kpi={{ id: "hospitals", label: "Hospitals listed on Care Compare", group: "", note: "U.S. total includes territories.", observation: h.total }} /></div>}
      <div className="grid gap-5 xl:grid-cols-2">
        <Card>
          <CardTitle sub={`Hospitals by CMS hospital type, release of ${h.period}`}>By type</CardTitle>
          <BarChart title="Hospitals by type" unit="hospitals" horizontal labels categories={h.by_type.map((r) => r.label)} series={[{ name: h.period, data: h.by_type.map((r) => r.value) }]} source={src} />
        </Card>
        <Card>
          <CardTitle sub={`Hospitals by ownership as reported to CMS, release of ${h.period}`}>By ownership</CardTitle>
          <BarChart title="Hospitals by ownership" unit="hospitals" horizontal labels categories={h.by_ownership.map((r) => r.label)} series={[{ name: h.period, data: h.by_ownership.map((r) => r.value) }]} source={src} />
        </Card>
      </div>
      <Card>
        <CardTitle sub={`Hospitals listed and hospitals reporting emergency services, by state, release of ${h.period}`}>By state</CardTitle>
        <div className="max-h-[420px] overflow-auto">
          <table className="data-table w-full text-sm">
            <caption className="sr-only">Hospitals by state</caption>
            <thead><tr><th scope="col" className="text-left">State</th><th scope="col" className="text-right">Hospitals listed</th><th scope="col" className="text-right">With emergency services</th></tr></thead>
            <tbody>{h.states.map((s) => (
              <tr key={s.code}><th scope="row" className="text-left font-normal">{s.name}</th>
                <td className="num text-right">{s.hospitals == null ? <span title={suppressionLabel(s.suppression_status)}>—</span> : formatValue(s.hospitals, "hospitals", { compact: false })}</td>
                <td className="num text-right">{formatValue(s.emergency_services, "hospitals", { compact: false })}</td></tr>
            ))}</tbody>
          </table>
        </div>
        <ul className="mt-3 list-disc space-y-1 pl-5 text-xs text-muted">{h.notes.map((n) => <li key={n}>{n}</li>)}</ul>
        {src && <p className="mt-2 text-xs text-muted">Source: {src}</p>}
      </Card>
    </section>
  );
}
