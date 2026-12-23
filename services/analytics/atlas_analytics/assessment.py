"""Scoring for the educational self-assessment. Pure functions: nothing here stores or logs responses."""
from __future__ import annotations

from typing import Any

LEVELS = ["Not assessed", "Initial", "Developing", "Defined", "Managed", "Continuously improving"]
# Where to read more for each domain (application routes).
DOMAIN_LINKS = {
    "governance": "/cyber-defense?category=Governance", "asset-management": "/cyber-defense?category=Asset%20management",
    "identity-security": "/cyber-defense?category=Identity%20and%20access", "email-security": "/cyber-defense?category=Messaging%20protection",
    "vulnerability-management": "/cyber-defense?category=Platform%20security", "network-protection": "/cyber-defense?category=Network%20protection",
    "medical-device-security": "/cyber-defense?category=Medical%20devices", "data-protection": "/cyber-defense?category=Data%20protection",
    "monitoring": "/cyber-defense?category=Detection", "incident-response": "/cyber-defense?category=Response", "recovery": "/resilience",
    "third-party": "/cyber-defense?category=Supply%20chain", "workforce": "/academy", "physical-security": "/physical-security",
    "emergency-preparedness": "/emergency",
}
TARGET = 3  # "Defined" is the illustrative baseline the roadmap works towards


def score(template: dict[str, Any], responses: dict[str, dict[str, Any]]) -> dict[str, Any]:
    domains_out, actions = [], []
    total_practices = assessed = evidenced = 0
    for d in template["domains"]:
        levels = []
        for p in d["practices"]:
            total_practices += 1
            r = responses.get(p["key"]) or {}
            lvl = int(r.get("level") or 0)
            lvl = max(0, min(5, lvl))
            if lvl > 0:
                assessed += 1
                levels.append(lvl)
                evidenced += bool(r.get("evidence_checked"))
                if lvl < TARGET:
                    actions.append({"domain": d["name"], "domain_key": d["key"], "practice_key": p["key"], "practice": p["text"], "level": lvl,
                                    "level_name": LEVELS[lvl], "evidence_to_build": p.get("evidence"), "gap": TARGET - lvl,
                                    "horizon": "Now" if lvl == 1 else "Next", "read_more": DOMAIN_LINKS.get(d["key"])})
                elif lvl < 5 and not r.get("evidence_checked"):
                    actions.append({"domain": d["name"], "domain_key": d["key"], "practice_key": p["key"], "practice": p["text"], "level": lvl,
                                    "level_name": LEVELS[lvl], "evidence_to_build": p.get("evidence"), "gap": 0, "horizon": "Later",
                                    "read_more": DOMAIN_LINKS.get(d["key"]), "reason": "Rated Defined or better but evidence is not yet confirmed."})
        avg = round(sum(levels) / len(levels), 2) if levels else None
        domains_out.append({"key": d["key"], "name": d["name"], "average": avg, "assessed": len(levels), "practices": len(d["practices"]),
                            "level_name": LEVELS[int(round(avg))] if avg is not None else LEVELS[0], "read_more": DOMAIN_LINKS.get(d["key"])})
    order = {"Now": 0, "Next": 1, "Later": 2}
    actions.sort(key=lambda a: (order[a["horizon"]], -a["gap"], a["domain"]))
    scored = [d["average"] for d in domains_out if d["average"] is not None]
    return {
        "domains": domains_out,
        "overall": round(sum(scored) / len(scored), 2) if scored else None,
        "completion": {"practices": total_practices, "assessed": assessed, "evidence_confirmed": evidenced,
                       "percent_assessed": round(100 * assessed / total_practices) if total_practices else 0},
        "roadmap": {h: [a for a in actions if a["horizon"] == h] for h in ("Now", "Next", "Later")},
        "recommendations": actions[:10],
        "target_level": TARGET, "levels": LEVELS,
        "disclaimer": template.get("disclaimer"),
    }
