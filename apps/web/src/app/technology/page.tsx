import Link from "next/link";
import type { Metadata } from "next";
import type { ContentListItem } from "@atlas/types";
import { Callout, Card } from "@atlas/ui";
import { Library } from "@/components/Library";

export const metadata: Metadata = { title: "Health IT Systems", description: "How clinical systems, administrative and financial systems, data exchange, medical devices, facility systems and infrastructure fit together in health care - an educational overview." };

const LAYERS: [string, string, string][] = [
  ["clinical", "Clinical systems", "Systems clinicians use to document, order, review results and give medicines: the EHR and the departmental systems around it."],
  ["administrative", "Administrative and financial systems", "Scheduling, registration, billing and the revenue cycle. Failures stop payment and can delay care."],
  ["data_exchange", "Data exchange", "Interfaces, APIs, clearinghouses and exchange networks that move information between organisations."],
  ["medical_device", "Medical devices", "Equipment that monitors, treats or diagnoses patients. Patient safety comes first; changes need manufacturer coordination."],
  ["facility", "Facility systems", "Building automation, nurse call and location systems that keep the environment of care running."],
  ["infrastructure", "Infrastructure", "Identity, networks, data centres and cloud hosting that everything else depends on."],
];
const COMPARE: [string, string, string][] = [
  ["Main purpose", "Manage information for the organisation", "Diagnose, monitor or treat a patient"],
  ["Top priority", "Confidentiality, integrity and availability of data", "Patient safety and availability, then data protection"],
  ["Who controls changes", "The organisation's IT team", "Often the manufacturer; FDA-cleared configurations limit changes"],
  ["Typical lifetime", "A few years", "Often ten years or more"],
  ["Effect of a failure", "Lost or exposed data, interrupted operations", "Can directly affect a patient's care"],
];

export default function Page() {
  return <Library href="/technology" table="technologies" title="Health IT Systems" noun="technologies" filter={(i) => i.category !== "Emerging technologies"}
    description="How clinical, administrative, data exchange, device, facility and infrastructure systems fit together to deliver and pay for care."
    facets={[{ key: "category", label: "Category" }, { key: "layer", label: "Layer", values: LAYERS.map(([value, label]) => ({ value, label })) }]}
    notice={<Callout title="A teaching model, not a blueprint">Everything here is generic. The Atlas does not hold network diagrams, device configurations, vendor deployments or connectivity information for any real hospital or clinic.</Callout>}
    before={(items: ContentListItem[]) => (
      <div className="grid gap-5 xl:grid-cols-[minmax(0,1.1fr)_minmax(0,1fr)]">
        <Card>
          <h2 className="text-base font-semibold">How the layers fit together</h2>
          <p className="mt-1 text-sm text-muted">A simplified reference model. Real organisations vary; the point is the roles each layer plays.</p>
          <ol className="mt-3 space-y-2">
            {LAYERS.map(([key, label, what], n) => (
              <li key={key} className="rounded-lg border border-line p-3" style={{ borderLeft: `4px solid var(--series-${[1, 7, 3, 4, 8, 2][n]})` }}>
                <h3 className="text-sm font-semibold">{label}</h3>
                <p className="text-sm text-muted">{what}</p>
                <ul className="mt-2 flex flex-wrap gap-1.5">{items.filter((i) => (i as any).layer === key).map((i) => <li key={i.slug}><Link href={i.route} className="rounded-full border border-line bg-surface-2 px-2.5 py-0.5 text-xs font-medium hover:border-accent">{i.name.replace(/\s*\(.+\)$/, "")}</Link></li>)}</ul>
              </li>
            ))}
          </ol>
        </Card>
        <Card>
          <h2 className="text-base font-semibold">Medical devices are not ordinary IT</h2>
          <p className="mt-1 text-sm text-muted">Security practices from office IT cannot be applied unchanged to devices at the bedside. The differences below explain why.</p>
          <div className="mt-3 overflow-x-auto"><table className="w-full border-collapse text-sm">
            <caption className="sr-only">Comparison of enterprise IT and medical devices</caption>
            <thead><tr className="text-left text-xs text-muted"><th scope="col" className="py-1.5 pr-3 font-semibold"> </th><th scope="col" className="py-1.5 pr-3 font-semibold">Enterprise IT</th><th scope="col" className="py-1.5 font-semibold">Medical devices</th></tr></thead>
            <tbody>{COMPARE.map(([k, a, b]) => <tr key={k} className="border-t border-line align-top"><th scope="row" className="py-2 pr-3 text-left font-medium">{k}</th><td className="py-2 pr-3 text-muted">{a}</td><td className="py-2 text-muted">{b}</td></tr>)}</tbody>
          </table></div>
          <p className="mt-3 text-sm">Go deeper: <Link className="link" href="/regulations/fdca-524b-cyber-devices">FD&amp;C Act section 524B</Link> · <Link className="link" href="/medtech">Medical Technology</Link> · <Link className="link" href="/cyber-defense">defensive controls</Link></p>
        </Card>
      </div>
    )} />;
}
