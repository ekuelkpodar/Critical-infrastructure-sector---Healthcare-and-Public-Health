import type { Metadata } from "next";
import Link from "next/link";
import { Callout } from "@atlas/ui";
import { Library } from "@/components/Library";
import { PayerMix } from "@/components/hph/PayerSpending";

export const metadata: Metadata = { title: "Insurance and Payers", description: "Medicare, Medicaid, CHIP, private insurance, military and veterans' coverage and out-of-pocket payment: who they cover, how they are financed and the data standards they use." };
export default function Page() {
  return <Library href="/insurance" table="payer_programs" title="Insurance and Payers" noun="payers and programs"
    description="How Americans' health care is paid for: public programs, private insurance and what people pay themselves. Each profile explains who is covered, how the program is financed and administered, and the transactions it exchanges with providers."
    notice={<Callout title="Not enrollment advice">Program rules change often and eligibility depends on individual circumstances. Check the cited program sites (for example medicare.gov, medicaid.gov and healthcare.gov) before making decisions. To see a claim move through a payer, open <Link className="link" href="/journeys/claims-adjudication-appeals">claims adjudication and appeals</Link>.</Callout>}
    before={() => <PayerMix />} />;
}
