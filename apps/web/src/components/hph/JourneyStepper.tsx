"use client";
import Link from "next/link";
import { ChevronLeft, ChevronRight } from "lucide-react";
import { Badge, Button, Card, cx } from "@atlas/ui";
import { useUrlState } from "@/lib/urlstate";

type Ref = { key: string; label: string; route: string | null };
export type Step = { slug: string; title: string; actor: string | null; description: string | null; data_exchanged: string | null; position: number; typical_issues: string[];
  systems: Ref[]; standards: Ref[]; regulations: Ref[]; risks: Ref[]; controls: Ref[] };

const GROUPS: [keyof Step, string, "accent" | "neutral" | "caution"][] = [["systems", "Systems", "neutral"], ["standards", "Standards", "accent"], ["regulations", "Rules", "neutral"], ["risks", "Cyber risks", "caution"], ["controls", "Defensive controls", "accent"]];

/** Interactive walk-through of an administrative journey. The current step is kept in the URL so a step can be shared. */
export function JourneyStepper({ steps }: { steps: Step[] }) {
  const [s, set] = useUrlState({ step: "1" });
  const i = Math.min(Math.max(1, Number(s.step) || 1), steps.length) - 1;
  const st = steps[i];
  if (!st) return null;
  const go = (n: number) => set({ step: String(n + 1) });
  return (
    <section aria-label="Journey steps" className="space-y-4">
      <ol className="flex gap-1 overflow-x-auto pb-1" aria-label="Steps">
        {steps.map((x, n) => (
          <li key={x.slug} className="shrink-0">
            <button type="button" onClick={() => go(n)} aria-current={n === i ? "step" : undefined}
              className={cx("flex items-center gap-2 rounded-md border px-2.5 py-1.5 text-left text-xs", n === i ? "border-accent bg-accent-soft font-semibold text-fg" : "border-line bg-surface text-muted hover:border-accent")}>
              <span className="num grid h-5 w-5 place-items-center rounded-full bg-surface-2 text-[11px]">{n + 1}</span><span className="max-w-[12rem] truncate">{x.title}</span>
            </button>
          </li>
        ))}
      </ol>
      <Card>
        <div className="flex flex-wrap items-start justify-between gap-3">
          <div>
            <p className="text-xs font-semibold uppercase tracking-wider text-muted">Step {i + 1} of {steps.length}{st.actor ? ` · ${st.actor}` : ""}</p>
            <h2 className="mt-0.5 text-lg font-semibold">{st.title}</h2>
          </div>
          <div className="flex gap-2">
            <Button size="sm" onClick={() => go(i - 1)} disabled={i === 0} aria-label="Previous step"><ChevronLeft size={14} aria-hidden />Previous</Button>
            <Button size="sm" variant="primary" onClick={() => go(i + 1)} disabled={i === steps.length - 1} aria-label="Next step">Next<ChevronRight size={14} aria-hidden /></Button>
          </div>
        </div>
        {st.description && <p className="mt-3 max-w-[75ch] text-[0.95rem] leading-relaxed">{st.description}</p>}
        {st.data_exchanged && <p className="mt-3 text-sm"><span className="font-semibold">Information exchanged: </span>{st.data_exchanged}</p>}
        <div className="mt-4 grid grid-cols-1 gap-4 md:grid-cols-2">
          {GROUPS.map(([k, label, tone]) => {
            const refs = st[k] as Ref[];
            if (!refs.length) return null;
            return (
              <div key={k}><h3 className="mb-1 text-sm font-semibold">{label}</h3>
                <ul className="flex flex-wrap gap-1.5">{refs.map((r) => <li key={r.key} className="max-w-full">{r.route ? <Link href={r.route}><Badge tone={tone} className="whitespace-normal! hover:underline">{r.label}</Badge></Link> : <Badge tone={tone} className="whitespace-normal!">{r.label}</Badge>}</li>)}</ul></div>
            );
          })}
        </div>
        {st.typical_issues.length > 0 && (
          <div className="mt-4"><h3 className="mb-1 text-sm font-semibold">Where it commonly goes wrong</h3>
            <ul className="list-disc space-y-0.5 pl-5 text-sm text-muted">{st.typical_issues.map((t) => <li key={t}>{t}</li>)}</ul></div>
        )}
      </Card>
    </section>
  );
}
