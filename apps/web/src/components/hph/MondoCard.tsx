import { Badge, Card, CardTitle } from "@atlas/ui";
import { ExternalLinkRow } from "@/components/content";

export type Mapping = { subject_key: string; subject_label: string; predicate_id: string; object_id: string; object_label: string; object_source_version: string | null;
  mapping_justification: string; review_status: string; reviewer: string | null; review_date: string | null; label_verified: boolean; comment: string | null;
  evidence: { dig_sssom_rows: { subject_id: string; predicate_id: string; object_id: string; object_label: string }[]; dig_commit: string | null; ols_label: string | null };
  links: { disease_intelligence_graph: string; ontology: string } };

const PRED: Record<string, string> = { "skos:exactMatch": "Exact match", "skos:closeMatch": "Close match", "skos:broadMatch": "Broader class", "skos:narrowMatch": "Narrower class" };

/** A reviewed condition-to-MONDO mapping with its evidence and a read-only link into the Disease Intelligence Graph. */
export function MondoCard({ mappings }: { mappings: Mapping[] }) {
  if (!mappings.length) return <Card><CardTitle>Disease ontology</CardTitle><p className="text-sm text-muted">No reviewed MONDO mapping is published for this condition.</p></Card>;
  return (
    <>{mappings.map((m) => (
      <Card key={m.object_id}>
        <CardTitle sub="Reviewed mapping to the MONDO Disease Ontology">Disease ontology</CardTitle>
        <p className="font-mono text-sm">{m.object_id}</p>
        <p className="font-semibold">{m.object_label}</p>
        <div className="mt-2 flex flex-wrap gap-1.5"><Badge tone="accent">{PRED[m.predicate_id] ?? m.predicate_id}</Badge><Badge tone="positive">Reviewed {m.review_date}</Badge>{m.label_verified && <Badge>Label verified · MONDO {m.object_source_version}</Badge>}</div>
        {m.comment && <p className="mt-2 text-sm text-muted">{m.comment}</p>}
        {m.evidence.dig_sssom_rows.length > 0 && (
          <details className="mt-2 text-sm"><summary className="cursor-pointer text-accent">Supporting ICD-10 cross-references ({m.evidence.dig_sssom_rows.length})</summary>
            <ul className="mt-1 space-y-0.5 text-xs text-muted">{m.evidence.dig_sssom_rows.map((r) => <li key={r.subject_id + r.object_id}>{r.subject_id} → {r.object_id} ({r.predicate_id})</li>)}</ul>
            <p className="mt-1 text-xs text-muted">From the Disease Intelligence Graph SSSOM file{m.evidence.dig_commit ? ` at commit ${m.evidence.dig_commit.slice(0, 12)}` : ""}.</p></details>
        )}
        <div className="mt-3 flex flex-col gap-1">
          <ExternalLinkRow href={m.links.disease_intelligence_graph}>Open in Disease Intelligence Graph</ExternalLinkRow>
          <ExternalLinkRow href={m.links.ontology}>MONDO term page</ExternalLinkRow>
        </div>
        <p className="mt-2 text-xs text-muted">Reviewer: {m.reviewer}. Research use only; not for clinical decisions.</p>
      </Card>
    ))}</>
  );
}
