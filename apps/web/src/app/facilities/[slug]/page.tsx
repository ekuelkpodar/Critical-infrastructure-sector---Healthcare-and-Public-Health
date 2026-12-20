import { Callout } from "@atlas/ui";
import { ContentDetailPage, detailMetadata } from "@/components/content";

type P = { params: Promise<{ slug: string }> };
export async function generateMetadata({ params }: P) { return detailMetadata("facility_types", (await params).slug); }
export default async function Page({ params }: P) {
  const { slug } = await params;
  return <ContentDetailPage table="facility_types" slug={slug} moduleHref="/facilities" 
    order={["purpose", "role_in_system", "services", "typical_staffing", "payer_mix_notes", "patient_safety_practices", "cybersecurity_considerations", "resilience_considerations"]}
    notice={<Callout title="A generic care setting">This profile is a teaching model. It does not describe any real hospital or clinic.</Callout>} />;
}
