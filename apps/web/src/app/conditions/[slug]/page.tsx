import Link from "next/link";
import { Card, CardTitle } from "@atlas/ui";
import { LineChart } from "@/components/charts";
import { ContentDetailPage, detailMetadata } from "@/components/content";
import { MondoCard } from "@/components/hph/MondoCard";
import { getObs, sourceLine } from "@/lib/series";

type P = { params: Promise<{ slug: string }> };
export async function generateMetadata({ params }: P) { return detailMetadata("conditions", (await params).slug); }

async function Trend({ q }: { q: string | null }) {
  if (!q) return <p className="rounded-lg border border-dashed border-line bg-surface p-4 text-sm text-muted">No BRFSS state estimate is loaded for this condition, so no prevalence is shown. This is missing data, not zero.</p>;
  const res = await getObs(`metric=brfss-prevalence&region=US&entity=${encodeURIComponent(`brfss:${q}`)}&limit=100`);
  if (!res.rows.length) return <p className="rounded-lg border border-dashed border-line bg-surface p-4 text-sm text-muted">No BRFSS estimates are loaded for question {q}.</p>;
  return (
    <Card><CardTitle sub={`${res.rows[0].entity_label}: median of state estimates, percent of adults (CDC BRFSS)`} action={<Link className="link text-sm" href={`/public-health?indicator=${encodeURIComponent(`brfss:${q}`)}`}>By state</Link>}>Self-reported prevalence</CardTitle>
      <LineChart title={`${res.rows[0].entity_label}, median of states`} unit="percent" height={220} series={[{ name: "State median", data: res.rows.map((r) => [r.period, r.value] as [string, number | null]) }]} source={sourceLine(res.provenance["cdc-brfss-state-indicators"])} />
      <p className="mt-2 text-xs text-muted">Survey estimates of adults who report being told they have the condition. Not a count of diagnosed cases, and not comparable across question changes.</p></Card>
  );
}

export default async function Page({ params }: P) {
  const { slug } = await params;
  return <ContentDetailPage table="conditions" slug={slug} moduleHref="/conditions" order={["what_it_is", "public_health_significance", "prevention", "surveillance_and_data", "care_settings", "programs"]}
    before={(d) => <Trend q={d.brfss_question ?? null} />}
    aside={(d) => <><Card><CardTitle>Classification</CardTitle><p className="text-sm">ICD-10 categories: <span className="font-mono">{(d.icd10_codes ?? []).join(", ") || "—"}</span></p></Card><MondoCard mappings={d.ontology_mappings ?? []} /></>} />;
}
