import type { Metadata } from "next";
import { Badge, Callout, Card, CardTitle } from "@atlas/ui";
import { PageHeader, crumbsFor } from "@/components/PageHeader";
import { api } from "@/lib/api";

export const metadata: Metadata = { title: "Platform Interoperability", description: "Versioned, read-only interchange endpoints that let the unified 16-sector Critical Infrastructure Intelligence platform and related Applied Insight systems consume this sector's published data." };

type Manifest = { schema_version: string; sector: { slug: string; number: number; name: string; framework: string }; guarantees: string[]; endpoints: Record<string, string>;
  vocabularies: { entity_types: string[]; relationship_types: string[]; key_prefixes: string[] }; consumers: Record<string, string>; record_counts: Record<string, number> };

const NAMES: Record<string, string> = { "unified-16-sector-platform": "Unified 16-sector Critical Infrastructure Intelligence platform", "network-dynamics-engine": "Network Dynamics Engine",
  "regulatory-intelligence-knowledge-graph": "Regulatory Intelligence Knowledge Graph", "cloud-ontologies": "Cloud Ontologies", "aegis-t2a": "AEGIS-T2A", "autonomous-cyber-defense": "Autonomous Cyber Defense platform" };

export default async function Page() {
  const m = await api<Manifest>("/interop/manifest");
  return (
    <div className="space-y-6">
      <PageHeader title="Platform Interoperability" crumbs={crumbsFor("/interop")} badges={<><Badge tone="accent">Schema {m.schema_version}</Badge><Badge>Sector {m.sector.number} · {m.sector.slug}</Badge></>}
        description="This Atlas is one sector node of a planned 16-sector platform. These read-only endpoints publish its records in a sector-neutral shape so other systems can federate them without access to anything private." />
      <Callout title="What other systems can and cannot see">Interchange endpoints return only published records with a public classification — the same rule as every public page. Private assessments, collections, accounts and audit detail are never exposed.</Callout>
      <div className="grid gap-5 lg:grid-cols-2">
        <Card><CardTitle>Guarantees</CardTitle><ul className="list-disc space-y-1 pl-5 text-sm">{m.guarantees.map((g) => <li key={g}>{g}</li>)}</ul></Card>
        <Card><CardTitle sub="All GET, JSON unless noted">Endpoints</CardTitle>
          <ul className="space-y-1 text-sm">{Object.entries(m.endpoints).map(([k, v]) => <li key={k} className="flex flex-wrap justify-between gap-2"><span className="text-muted">{k.replace(/_/g, " ")}</span><a className="link font-mono text-xs" href={v}>{v}</a></li>)}</ul></Card>
      </div>
      <Card><CardTitle sub="Which endpoints each planned consumer is expected to read">Consumers</CardTitle>
        <ul className="divide-y divide-line text-sm">{Object.entries(m.consumers).map(([k, v]) => <li key={k} className="flex flex-wrap justify-between gap-2 py-1.5"><span className="font-medium">{NAMES[k] ?? k}</span><span className="text-muted">{v}</span></li>)}</ul></Card>
      <div className="grid gap-5 lg:grid-cols-3">
        <Card><CardTitle>Entity types</CardTitle><p className="text-xs leading-relaxed text-muted">{m.vocabularies.entity_types.join(" · ")}</p></Card>
        <Card><CardTitle>Relationship types</CardTitle><p className="text-xs leading-relaxed text-muted">{m.vocabularies.relationship_types.join(" · ")}</p></Card>
        <Card><CardTitle>Record counts</CardTitle><ul className="grid grid-cols-2 gap-x-3 text-xs">{Object.entries(m.record_counts).map(([k, v]) => <li key={k} className="flex justify-between gap-2"><span className="truncate text-muted">{k.replace(/_/g, " ")}</span><span className="num">{v}</span></li>)}</ul></Card>
      </div>
      <p className="text-sm text-muted">Keys take the form <code>prefix:slug</code> (for example <code>regulation:hipaa-security-rule</code>), so records from different sectors can share one graph. The full contract is documented in <code>INTEROPERABILITY.md</code> in the repository.</p>
    </div>
  );
}
