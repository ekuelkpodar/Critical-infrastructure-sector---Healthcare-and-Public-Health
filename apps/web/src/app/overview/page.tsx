import Link from "next/link";
import type { Metadata } from "next";
import type { Kpi, Observation } from "@atlas/types";
import { Badge, Callout, Card, CardTitle, NotAvailableCard, SourceList, StatCard, formatValue } from "@atlas/ui";
import { BarChart, LineChart, TreemapChart } from "@/components/charts";
import { PageHeader, crumbsFor } from "@/components/PageHeader";
import { Tour } from "@/components/Tour";
import { api } from "@/lib/api";
import { getObs, sourceLine, toSeries } from "@/lib/series";

export const metadata: Metadata = { title: "National Overview", description: "Executive dashboard for the U.S. Healthcare and Public Health sector: national health spending, coverage, hospitals, workforce, prices and population health, each with its source." };

const GROUPS = ["Spending", "Coverage", "Care delivery", "Workforce", "Prices"];

type Spending = { loaded: boolean; year: string; by_service: { key: string; label: string; value: number | null }[]; by_payer: { key: string; label: string; value: number | null }[]; provenance: any };
type Hospitals = { loaded: boolean; period: string; by_type: { key: string; label: string; value: number | null }[]; provenance: any };

export default async function Overview() {
  const [o, spend, hosp, nhe, cpi, ces] = await Promise.all([
    api<{ sector: any; kpis: Kpi[]; comparison: Observation[]; not_available: { label: string; reason: string }[]; coverage: any; datasets: any[] }>("/overview"),
    api<Spending>("/spending"),
    api<Hospitals>("/hospitals/stats"),
    getObs("metric=nhe-share-of-gdp&region=US&dataset=cms-nhe&limit=200"),
    getObs("metric=consumer-price-index&region=US&dataset=bls-healthcare-series&limit=5000"),
    getObs("metric=employment&region=US&dataset=bls-healthcare-series&limit=5000"),
  ]);
  const services = spend.loaded ? spend.by_service.filter((s) => s.value != null && s.key.startsWith("service:")) : [];
  const payers = spend.loaded ? spend.by_payer.filter((p) => p.value != null) : [];
  const cpiRows = cpi.rows.filter((r) => r.entity_key === "cpi:medical-care" || r.entity_key === "cpi:all-items");

  return (
    <div className="space-y-6">
      <PageHeader title="National Overview" crumbs={crumbsFor("/overview")}
        description={<>The U.S. Healthcare and Public Health sector at a glance. Every figure is a dated observation from a named public source; open <em>Definition and source</em> on any card to see how it was measured and what it does not cover.</>}
        badges={<><Badge tone="accent">Public statistics</Badge><Badge>{o.coverage.observations.toLocaleString()} observations · {o.coverage.first_year}–{o.coverage.last_year}</Badge><Badge>{o.coverage.datasets_loaded} of {o.coverage.datasets_registered} registered datasets loaded</Badge></>} />
      <Tour />

      <Card id="tour-sector">
        <div className="grid gap-4 lg:grid-cols-[1fr_auto]">
          <div>
            <h2 className="text-base font-semibold">What is the Healthcare and Public Health Sector?</h2>
            <p className="mt-1 max-w-[80ch] text-[0.95rem]">{o.sector.description}</p>
            <p className="mt-2 text-sm text-muted">Sector Risk Management Agency: {o.sector.srma}</p>
          </div>
          <dl className="grid grid-cols-3 gap-4 self-start text-center lg:w-80">
            {[[o.coverage.care_settings_profiled, "care settings profiled"], [o.coverage.conditions_mapped, "conditions mapped to MONDO"], [16, "infrastructure sectors"]].map(([v, l]) => (
              <div key={l as string} className="rounded-md bg-surface-2 px-2 py-3"><dd className="num text-xl font-semibold">{v}</dd><dt className="text-xs text-muted">{l}</dt></div>
            ))}
          </dl>
        </div>
      </Card>

      {GROUPS.map((g) => {
        const ks = o.kpis.filter((k) => k.group === g);
        if (!ks.length) return null;
        return (
          <section key={g} aria-labelledby={`g-${g}`} id={g === "Spending" ? "tour-kpis" : undefined}>
            <h2 id={`g-${g}`} className="mb-2 text-lg font-semibold">{g}</h2>
            <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">{ks.map((k) => <StatCard key={k.id} kpi={k} />)}</div>
          </section>
        );
      })}

      <Callout tone="caution" title="Different programs, different questions">
        National health expenditure (CMS), County Business Patterns establishments (Census), monthly employment (BLS) and BRFSS survey estimates (CDC) measure different things with different scopes and periods. The Atlas shows each with its own source and never combines them into one series.
      </Callout>

      <div className="grid gap-5 xl:grid-cols-2" id="tour-charts">
        {services.length > 0 && (
          <Card>
            <CardTitle sub={`National health expenditure by type of service, ${spend.year}, U.S. dollars`} action={<Link className="link text-sm" href="/economy">Healthcare Economics</Link>}>Where the money goes</CardTitle>
            <TreemapChart title={`National health expenditure by service, ${spend.year}`} unit="USD" height={300}
              data={services.map((s, n) => ({ name: s.label, value: s.value as number, slot: n % 8 }))} source={sourceLine(spend.provenance)} />
          </Card>
        )}
        {payers.length > 0 && (
          <Card>
            <CardTitle sub={`National health expenditure by source of funds, ${spend.year}, U.S. dollars`} action={<Link className="link text-sm" href="/insurance">Insurance and Payers</Link>}>Who pays</CardTitle>
            <BarChart title={`National health expenditure by payer, ${spend.year}`} unit="USD" horizontal labels height={300}
              categories={payers.map((p) => p.label)} series={[{ name: spend.year, data: payers.map((p) => p.value) }]} source={sourceLine(spend.provenance)} />
          </Card>
        )}
        <Card>
          <CardTitle sub="National health expenditure as a percent of gross domestic product, annual (CMS NHEA)">Health spending as a share of the economy</CardTitle>
          <LineChart title="National health expenditure as a share of GDP" unit="percent" series={toSeries(nhe.rows, "entity_key", { "nhe:total": "Share of GDP" })} source={sourceLine(nhe.provenance["cms-nhe"])} />
        </Card>
        <Card>
          <CardTitle sub="Consumer Price Index, U.S. city average, not seasonally adjusted. Both series use the 1982–84 = 100 base.">Medical care prices compared with all items</CardTitle>
          <LineChart title="CPI medical care and all items" unit="index" series={toSeries(cpiRows, "entity_key", undefined, ["cpi:medical-care", "cpi:all-items"])} source={sourceLine(cpi.provenance["bls-healthcare-series"])} />
        </Card>
        <Card>
          <CardTitle sub="All employees by care setting, monthly, seasonally adjusted (Current Employment Statistics)" action={<Link className="link text-sm" href="/workforce">Healthcare Workforce</Link>}>Health care employment</CardTitle>
          <LineChart title="Health care employment by setting" unit="employees" series={toSeries(ces.rows, "entity_key", undefined, ["naics:621-623", "naics:621", "naics:622", "naics:623"])} source={sourceLine(ces.provenance["bls-healthcare-series"])} />
        </Card>
        {hosp.loaded && (
          <Card>
            <CardTitle sub={`Hospitals listed in CMS Care Compare by type, release of ${hosp.period}`} action={<Link className="link text-sm" href="/hospitals">Hospitals</Link>}>Hospitals by type</CardTitle>
            <BarChart title="Hospitals listed on Care Compare by type" unit="hospitals" horizontal labels height={260}
              categories={hosp.by_type.map((t) => t.label)} series={[{ name: hosp.period, data: hosp.by_type.map((t) => t.value) }]} source={sourceLine(hosp.provenance)} />
          </Card>
        )}
      </div>

      <section aria-labelledby="na">
        <h2 id="na" className="mb-1 text-lg font-semibold">Not yet available</h2>
        <p className="mb-3 text-sm text-muted">These indicators are part of the dashboard design but have no verified data loaded. They are shown as missing, never as zero.</p>
        <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-3">{o.not_available.map((n) => <NotAvailableCard key={n.label} label={n.label} reason={n.reason} />)}</div>
      </section>

      <Card>
        <CardTitle sub="Which datasets feed this dashboard" action={<Link className="link text-sm" href="/data">Data and methodology</Link>}>Data coverage</CardTitle>
        <ul className="grid grid-cols-1 gap-x-6 gap-y-1.5 text-sm sm:grid-cols-2">
          {o.datasets.map((d) => (
            <li key={d.slug} className="flex min-w-0 flex-wrap items-baseline justify-between gap-x-3 gap-y-1 border-b border-line/60 py-1">
              <span className="min-w-0 truncate">{d.name}</span>
              {d.loaded ? <Badge tone="positive">{formatValue(d.row_count, undefined, { compact: false })} rows · {d.retrieved_at}</Badge> : <Badge tone="caution">Not loaded</Badge>}
            </li>
          ))}
        </ul>
        <div className="mt-4"><SourceList sources={o.sector.sources} title="Sector definition sources" /></div>
      </Card>
    </div>
  );
}
