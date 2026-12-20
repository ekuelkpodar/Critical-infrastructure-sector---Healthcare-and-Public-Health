import type { Metadata } from "next";
import Link from "next/link";
import { Badge, Callout, Card, CardTitle, SourceList } from "@atlas/ui";
import { ExternalLinkRow } from "@/components/content";
import type { Mapping } from "@/components/hph/MondoCard";
import { PageHeader, crumbsFor } from "@/components/PageHeader";
import { api } from "@/lib/api";

export const metadata: Metadata = { title: "Disease Intelligence", description: "A read-only research integration with the Disease Intelligence Graph: reviewed mappings from Atlas conditions to MONDO disease ontology classes, with their evidence." };

type D = { mappings: Mapping[]; conditions: { slug: string; name: string; icd10_codes: string[]; mapped: boolean }[]; unreviewed_count: number;
  snapshot: { label: string; retrieved_at: string; source_urls: string[]; dig_commit: string | null; mondo_version: string | null; mapping_set_id: string | null } | null;
  integration: { mode: string; site: string; link_template: string; description: string; review_policy: string }; sources: any[] };

const PRED: Record<string, string> = { "skos:exactMatch": "exact", "skos:closeMatch": "close", "skos:broadMatch": "broader", "skos:narrowMatch": "narrower" };

export default async function Page({ searchParams }: { searchParams: Promise<{ mondo?: string }> }) {
  const { mondo } = await searchParams;
  const d = await api<D>(`/disease-intelligence${mondo ? `?mondo=${encodeURIComponent(mondo)}` : ""}`);
  return (
    <div className="space-y-6">
      <PageHeader title="Disease Intelligence" crumbs={crumbsFor("/disease-intelligence")}
        badges={<><Badge tone="accent">Read-only integration</Badge><Badge>{d.mappings.length} reviewed mappings</Badge>{d.snapshot?.mondo_version && <Badge>MONDO {d.snapshot.mondo_version}</Badge>}</>}
        description="How the Atlas connects public health conditions to the Disease Intelligence Graph. Each condition is linked to one MONDO disease class after review, with the evidence that supports it." />
      <Callout title="How the integration works">{d.integration.description} <span className="mt-1 block">{d.integration.review_policy}</span></Callout>
      {mondo && <Callout tone="caution" title={`Filtered to ${mondo.replace("_", ":")}`}><Link className="link" href="/disease-intelligence">Show all mappings</Link></Callout>}
      <Card>
        <CardTitle sub="Atlas condition → MONDO class. Predicates follow SKOS; every label was checked against the ontology release." action={<a className="link text-sm" href="/api/v1/interop/mappings.sssom.tsv">Download SSSOM</a>}>Reviewed mappings</CardTitle>
        <div className="overflow-x-auto"><table className="w-full text-sm">
          <caption className="sr-only">Reviewed condition to MONDO mappings</caption>
          <thead><tr className="border-b border-line text-left"><th scope="col" className="py-1.5">Condition</th><th scope="col">Match</th><th scope="col">MONDO class</th><th scope="col">Evidence</th><th scope="col">Reviewed</th><th scope="col"><span className="sr-only">Links</span></th></tr></thead>
          <tbody>{d.mappings.map((m) => (
            <tr key={m.subject_key + m.object_id} className="border-b border-line/60 align-top">
              <th scope="row" className="py-1.5 text-left font-normal"><Link className="link" href={`/conditions/${m.subject_key.replace("condition:", "")}`}>{m.subject_label}</Link></th>
              <td>{PRED[m.predicate_id] ?? m.predicate_id}</td>
              <td><span className="font-mono text-xs">{m.object_id}</span><br />{m.object_label}</td>
              <td className="text-xs text-muted">{m.evidence.dig_sssom_rows.length ? `${m.evidence.dig_sssom_rows.length} ICD-10 cross-reference(s) in DIG` : "Curated; no direct ICD-10 cross-reference to this class"}</td>
              <td className="text-xs">{m.review_date}</td>
              <td className="whitespace-nowrap"><ExternalLinkRow href={m.links.disease_intelligence_graph}>DIG</ExternalLinkRow></td>
            </tr>
          ))}</tbody></table></div>
        {d.unreviewed_count > 0 && <p className="mt-2 text-xs text-muted">{d.unreviewed_count} proposed mapping(s) await review and are not shown.</p>}
      </Card>
      <div className="grid gap-5 lg:grid-cols-2">
        <Card><CardTitle>Snapshot provenance</CardTitle>
          {d.snapshot ? <dl className="space-y-1 text-sm">
            <div><dt className="inline text-muted">Retrieved: </dt><dd className="inline">{d.snapshot.retrieved_at}</dd></div>
            {d.snapshot.dig_commit && <div><dt className="inline text-muted">Disease Intelligence Graph commit: </dt><dd className="inline font-mono text-xs">{d.snapshot.dig_commit}</dd></div>}
            {d.snapshot.mondo_version && <div><dt className="inline text-muted">MONDO release verified against: </dt><dd className="inline">{d.snapshot.mondo_version}</dd></div>}
            {d.snapshot.mapping_set_id && <div><dt className="inline text-muted">Mapping set: </dt><dd className="inline break-all text-xs">{d.snapshot.mapping_set_id}</dd></div>}
          </dl> : <p className="text-sm text-muted">No snapshot is loaded.</p>}
          <p className="mt-3 text-xs text-muted">Refresh with <code>uv run atlas ingest dig</code>; new mappings load as validated and need an administrator to publish.</p>
        </Card>
        <Card><CardTitle>Conditions</CardTitle>
          <ul className="grid gap-1 text-sm sm:grid-cols-2">{d.conditions.map((c) => <li key={c.slug} className="flex items-center justify-between gap-2"><Link className="link" href={`/conditions/${c.slug}`}>{c.name}</Link>{c.mapped ? <Badge tone="positive">Mapped</Badge> : <Badge tone="caution">Not mapped</Badge>}</li>)}</ul>
        </Card>
      </div>
      <Card><SourceList sources={d.sources} /><div className="mt-3"><ExternalLinkRow href={d.integration.site}>Visit the Disease Intelligence Graph</ExternalLinkRow></div>
        <p className="mt-2 text-xs text-muted">Research use only. Ontology mappings support navigation between datasets; they are not clinical coding guidance.</p></Card>
    </div>
  );
}
