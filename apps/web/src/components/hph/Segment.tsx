import type { ReactNode } from "react";
import { Card, CardTitle } from "@atlas/ui";
import { ContentDetailPage, LinkCard, getList } from "@/components/content";
import { SegmentStats } from "@/components/SegmentStats";

export const SEGMENT_ORDER = ["what_it_is", "why_it_matters", "major_service_lines", "value_chain", "key_actors", "trends", "resilience"];

/** Published records of one table, optionally limited to some categories, as a grid of links. Renders nothing when empty. */
export async function RecordGrid({ table, title, sub, categories, limit = 24, empty }: { table: string; title: string; sub?: string; categories?: string[]; limit?: number; empty?: string }) {
  const list = await getList(table);
  const items = list.items.filter((i) => !categories || (i.category != null && categories.includes(i.category))).slice(0, limit);
  if (!items.length) return empty ? <p className="rounded-lg border border-dashed border-line bg-surface p-4 text-sm text-muted">{empty}</p> : null;
  return (
    <Card>
      <CardTitle sub={sub}>{title}</CardTitle>
      <div className="grid gap-3 sm:grid-cols-2">{items.map((i) => <LinkCard key={i.slug} href={i.route ?? "#"} title={i.name}>{i.summary}</LinkCard>)}</div>
    </Card>
  );
}

/** A dedicated module page built on a segment record: statistics first, then the editorial profile and related records. */
export function SegmentModule({ slug, href, before, after, stats = true, notice }: { slug: string; href: string; before?: ReactNode; after?: ReactNode; stats?: boolean; notice?: ReactNode }) {
  return <ContentDetailPage table="segments" slug={slug} moduleHref={href} order={SEGMENT_ORDER} notice={notice}
    before={(d) => <>{before}{stats && <SegmentStats codes={d.naics ?? []} />}</>} after={() => after} />;
}
