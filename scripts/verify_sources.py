"""Check that every source URL cited by the Atlas still resolves.

Reads the source registry (data/seeds/sources.yaml) and the `sources:` block of every content file, requests each
distinct URL once, and writes a dated report to docs/SOURCE_VERIFICATION.md (plus a JSON copy alongside it).

Outcomes:
  reachable          2xx or a redirect that ends in 2xx
  blocked            401/403/429 or a bot-protection page: the site refused an automated client. This is NOT
                     evidence that the page is gone. With --wayback, the latest Internet Archive capture is recorded
                     so a person can confirm the page by hand.
  broken             404/410
  error              timeouts, TLS or connection failures, other status codes

The script never changes content. A broken or blocked source must be reviewed by a person.

    uv run python scripts/verify_sources.py [--wayback] [--limit N]
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import json
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

import httpx
import yaml

ROOT = Path(__file__).resolve().parents[1]
SEEDS = ROOT / "data" / "seeds"
OUT_MD = ROOT / "docs" / "SOURCE_VERIFICATION.md"
OUT_JSON = ROOT / "docs" / "source_verification.json"
UA = "Mozilla/5.0 (compatible; atlas-source-check/1.0)"


def collect() -> dict[str, dict]:
    """url -> {"slugs": [...], "files": [...], "publisher": str}"""
    out: dict[str, dict] = defaultdict(lambda: {"slugs": set(), "files": set(), "publisher": ""})
    files = [SEEDS / "sources.yaml", *sorted((SEEDS / "content").glob("*.yaml"))]
    for f in files:
        doc = yaml.safe_load(f.read_text()) or {}
        for s in doc.get("sources") or []:
            url = (s.get("url") or "").strip()
            if not url.startswith("http"):
                continue
            e = out[url]
            e["slugs"].add(s["slug"])
            e["files"].add(f.relative_to(ROOT).as_posix())
            e["publisher"] = e["publisher"] or s.get("publisher") or ""
    return {u: {"slugs": sorted(v["slugs"]), "files": sorted(v["files"]), "publisher": v["publisher"]} for u, v in out.items()}


def check(client: httpx.Client, url: str) -> dict:
    try:
        r = client.head(url)
        if not 200 <= r.status_code < 400:
            r = client.get(url)              # many servers answer HEAD wrongly (404, 403, 405); confirm with GET
        code = r.status_code
        if 200 <= code < 400:
            body = r.text[:4000].lower() if r.request.method == "GET" else ""
            if "just a moment" in body and "cloudflare" in body:
                return {"outcome": "blocked", "status": code, "detail": "bot-protection challenge page", "final_url": str(r.url)}
            return {"outcome": "reachable", "status": code, "final_url": str(r.url)}
        if code in (401, 403, 429):
            return {"outcome": "blocked", "status": code, "detail": "refused an automated client"}
        if code in (404, 410):
            return {"outcome": "broken", "status": code}
        return {"outcome": "error", "status": code}
    except httpx.HTTPError as e:
        return {"outcome": "error", "status": None, "detail": type(e).__name__}


def wayback(client: httpx.Client, url: str) -> dict | None:
    try:
        r = client.get("https://archive.org/wayback/available", params={"url": url})
        snap = (r.json().get("archived_snapshots") or {}).get("closest")
        if snap and snap.get("available"):
            return {"url": snap["url"], "timestamp": snap["timestamp"], "status": snap.get("status")}
    except (httpx.HTTPError, ValueError):
        return None
    return None


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--wayback", action="store_true", help="look up the latest Internet Archive capture for blocked/broken URLs")
    ap.add_argument("--limit", type=int, default=0, help="check only the first N URLs (for a quick run)")
    ap.add_argument("--workers", type=int, default=8)
    args = ap.parse_args()

    sources = collect()
    urls = sorted(sources)[: args.limit or None]
    results: dict[str, dict] = {}
    with httpx.Client(follow_redirects=True, timeout=25.0, headers={"User-Agent": UA}) as client:
        with cf.ThreadPoolExecutor(args.workers) as pool:
            for url, res in zip(urls, pool.map(lambda u: check(client, u), urls)):
                results[url] = {**sources[url], **res}
        if args.wayback:
            for url, res in results.items():
                if res["outcome"] in ("blocked", "broken", "error"):
                    res["wayback"] = wayback(client, url)

    today = date.today().isoformat()
    counts = Counter(r["outcome"] for r in results.values())
    OUT_MD.parent.mkdir(exist_ok=True)
    OUT_JSON.write_text(json.dumps({"checked": today, "counts": counts, "results": results}, indent=2, sort_keys=True) + "\n")

    lines = [
        "# Source verification report", "",
        f"Generated by `scripts/verify_sources.py` on {today}. {len(results)} distinct URLs, cited by "
        f"{sum(len(r['slugs']) for r in results.values())} source records.", "",
        "| Outcome | URLs |", "|---|---|",
        *[f"| {k} | {counts.get(k, 0)} |" for k in ("reachable", "blocked", "broken", "error")], "",
        "*Blocked* means the publisher's site refused an automated request (common on hhs.gov, cisa.gov and other "
        "sites behind bot protection). It does not mean the page is gone; where an Internet Archive capture exists it is "
        "listed so the page can be confirmed by hand. *Broken* and *error* entries need human review before the next release.", "",
    ]
    for outcome in ("broken", "error", "blocked"):
        rows = [(u, r) for u, r in results.items() if r["outcome"] == outcome]
        if not rows:
            continue
        lines += [f"## {outcome.capitalize()} ({len(rows)})", "", "| URL | Status | Source slugs | Archive capture |", "|---|---|---|---|"]
        for u, r in rows:
            wb = r.get("wayback")
            cap = f"[{wb['timestamp'][:8]}]({wb['url']})" if wb else ("none found" if "wayback" in r else "not checked")
            lines.append(f"| {u} | {r.get('status') or r.get('detail', '')} | {', '.join(r['slugs'])} | {cap} |")
        lines.append("")
    OUT_MD.write_text("\n".join(lines) + "\n")
    print(json.dumps(counts), f"-> {OUT_MD.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
