import { Suspense } from "react";
import { Callout, Loading } from "@atlas/ui";
import { ContentDetailPage, detailMetadata } from "@/components/content";
import { JourneyStepper } from "@/components/hph/JourneyStepper";

type P = { params: Promise<{ slug: string }> };
export async function generateMetadata({ params }: P) { return detailMetadata("admin_journeys", (await params).slug); }
export default async function Page({ params }: P) {
  const { slug } = await params;
  return <ContentDetailPage table="admin_journeys" slug={slug} moduleHref="/journeys" order={["purpose", "actors", "outcome", "common_failure_points", "resilience_considerations"]}
    notice={<Callout title="An educational walk-through">Use Previous and Next, or pick a step. Systems, standards, rules, risks and controls link to their profiles in the Atlas.</Callout>}
    before={(d) => <Suspense fallback={<Loading />}><JourneyStepper steps={d.steps ?? []} /></Suspense>} />;
}
