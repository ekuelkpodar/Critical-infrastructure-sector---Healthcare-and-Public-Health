import Link from "next/link";
import type { Metadata } from "next";
import { Callout } from "@atlas/ui";
import { Library } from "@/components/Library";

export const metadata: Metadata = { title: "Regulatory Intelligence", description: "Laws, regulations, programs, standards and guidance relevant to the Healthcare and Public Health sector, each with its current status, issuing authority and official source." };
const TYPES = [["law", "Law"], ["regulation", "Regulation"], ["proposed_rule", "Proposed rule"], ["program", "Program"], ["voluntary_standard", "Voluntary standard"], ["guidance", "Guidance"]];
export default function Page() {
  return <Library href="/regulations" table="regulatory_documents" title="Regulatory Intelligence" noun="documents" metaKeys={[{ key: "issuing_authority", tone: "neutral" }]}
    facets={[{ key: "doc_type", label: "Type", values: TYPES.map(([value, label]) => ({ value, label })) }, { key: "category", label: "Area" }]}
    description="The laws, regulations, programs, voluntary standards and guidance that shape health care privacy, security, interoperability, payment, quality and preparedness. Every entry records its current status and when that status was last verified."
    notice={<>
      <Callout tone="danger" title="Proposed is not in force">The January 2025 proposal to overhaul the HIPAA Security Rule is a proposed rule only; the 2003 rule (as amended in 2013) remains in force. CIRCIA's incident-reporting requirements are likewise not yet in effect. Each record states its status and verification date: see <Link className="link" href="/regulations/hipaa-security-rule-nprm-2025">the HIPAA Security Rule proposal</Link> and <Link className="link" href="/regulations/circia">CIRCIA</Link>.</Callout>
      <Callout tone="caution" title="Not legal advice">Summaries are educational. Standards are described, not reproduced. Nothing in the Atlas determines whether an organisation complies with any requirement.</Callout>
    </>} />;
}
