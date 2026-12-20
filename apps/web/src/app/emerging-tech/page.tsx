import type { Metadata } from "next";
import { Callout } from "@atlas/ui";
import { Library } from "@/components/Library";

export const metadata: Metadata = { title: "Emerging Technologies", description: "Technologies shaping the future of health care: clinical AI, ambient documentation, remote patient monitoring, hospital at home, telehealth, genomics and more." };
export default function Page() {
  return <Library href="/emerging-tech" table="technologies" title="Emerging Technologies" noun="technologies" filter={(i) => i.category === "Emerging technologies"} facets={[]}
    description="Where health care technology is heading, with what each could change for patients and providers, its safety and security considerations, and what still has to be proven."
    notice={<Callout title="Maturity varies">These technologies are at different stages, from commercial to experimental. Profiles describe potential and open questions and are not forecasts, endorsements or clinical advice.</Callout>} />;
}
