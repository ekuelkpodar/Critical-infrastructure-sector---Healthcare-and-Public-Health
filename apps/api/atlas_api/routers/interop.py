"""Read-only, versioned interchange endpoints for the future unified Critical Infrastructure Intelligence platform.

Consumers (the 16-sector platform, Network Dynamics Engine, Regulatory Intelligence Knowledge Graph, Cloud Ontologies,
AEGIS-T2A and the Autonomous Cyber Defense platform) read published, public records only. The shapes are documented in
INTEROPERABILITY.md and are sector-neutral: every key is ``<prefix>:<slug>`` and every record names its sector.
"""
from __future__ import annotations

import csv
import io

from fastapi import APIRouter, Response
from sqlalchemy import func, select

from sector_core import models as m
from sector_core.disclosure import public_filter
from sector_core.registry import CONTENT_TYPES, ENTITY_TYPES, REL_TYPES

from ..deps import Db
from .public import public_mappings

router = APIRouter(prefix="/interop", tags=["interoperability"])

SCHEMA_VERSION = "1.0.0"
SECTOR = "healthcare-and-public-health"
SECTOR_NUMBER = 12


def _envelope(kind: str, items: list, **extra) -> dict:
    return {"schema": f"ci-atlas/{kind}", "schema_version": SCHEMA_VERSION, "sector": SECTOR, "sector_number": SECTOR_NUMBER,
            "publisher": "Applied Insight", "count": len(items), "items": items, **extra}


@router.get("/manifest")
def manifest(db: Db) -> dict:
    """What this sector node offers to a federating platform."""
    counts = {ct.table: db.scalar(select(func.count()).select_from(ct.model).where(public_filter(ct.model))) or 0 for ct in CONTENT_TYPES.values()}
    return {
        "schema": "ci-atlas/manifest", "schema_version": SCHEMA_VERSION,
        "sector": {"slug": SECTOR, "number": SECTOR_NUMBER, "name": "Healthcare and Public Health", "framework": "CISA critical infrastructure sectors (PPD-21 / NSM-22)"},
        "application": {"name": "Healthcare and Public Health Intelligence Atlas", "publisher": "Applied Insight", "api_base": "/api/v1"},
        "guarantees": ["published and public records only", "state is the finest geography", "no facility-level or patient-level data",
                       "every observation carries period, source and dataset version", "regulatory claims carry status and verification date"],
        "endpoints": {
            "graph": "/api/v1/interop/graph", "regulations": "/api/v1/interop/regulations", "controls": "/api/v1/interop/controls",
            "threats": "/api/v1/interop/threats", "dependencies": "/api/v1/interop/dependencies", "datasets": "/api/v1/interop/datasets",
            "ontology_mappings": "/api/v1/interop/mappings.sssom.tsv", "observations": "/api/v1/observations",
        },
        "vocabularies": {"entity_types": list(ENTITY_TYPES), "relationship_types": list(REL_TYPES),
                         "key_prefixes": sorted({ct.prefix for ct in CONTENT_TYPES.values()} | {"industry", "sector", "mondo", "region"})},
        "consumers": {
            "unified-16-sector-platform": "manifest, graph, dependencies",
            "network-dynamics-engine": "dependencies (cross-sector edges with direction and confidence), graph",
            "regulatory-intelligence-knowledge-graph": "regulations (status, verification date, version history), graph REGULATED_BY edges",
            "cloud-ontologies": "graph (typed nodes and edges), ontology mappings (SSSOM)",
            "aegis-t2a": "threats and controls (defensive descriptions only)",
            "autonomous-cyber-defense": "controls with framework references and the threats they mitigate",
        },
        "record_counts": counts,
    }


@router.get("/graph")
def graph(db: Db) -> dict:
    nodes = [{"id": n.key, "type": n.type, "label": n.label, "sector": SECTOR, "route": n.route}
             for n in db.scalars(select(m.KnowledgeGraphNode).where(public_filter(m.KnowledgeGraphNode)).order_by(m.KnowledgeGraphNode.key))]
    ids = {n["id"] for n in nodes}
    edges = [{"source": e.source_key, "target": e.target_key, "type": e.rel_type, "confidence": e.confidence, "provenance": e.source_slug,
              "citation": e.citation_url, "verification_status": e.verification_status,
              "review_date": e.review_date.isoformat() if e.review_date else None}
             for e in db.scalars(select(m.KnowledgeGraphEdge).where(public_filter(m.KnowledgeGraphEdge)))
             if e.source_key in ids and e.target_key in ids]
    return _envelope("graph", nodes, edges=edges, edge_count=len(edges))


@router.get("/regulations")
def regulations(db: Db) -> dict:
    items = [{"id": f"regulation:{r.slug}", "name": r.name, "summary": r.summary, "issuing_authority": r.issuing_authority,
              "jurisdiction": r.jurisdiction, "doc_type": r.doc_type, "legal_status": r.legal_status,
              "publication_date": r.publication_date, "effective_date": r.effective_date, "revision_date": r.revision_date,
              "official_url": r.official_url, "last_verified": r.last_verified.isoformat() if r.last_verified else None,
              "versions": [{"label": v.label, "date": v.date, "change_summary": v.change_summary} for v in r.versions],
              "related": r.related or []}
             for r in db.scalars(select(m.RegulatoryDocument).where(public_filter(m.RegulatoryDocument)).order_by(m.RegulatoryDocument.slug))]
    return _envelope("regulations", items)


def _simple(db, model, prefix: str) -> list[dict]:
    return [{"id": f"{prefix}:{r.slug}", "name": r.name, "category": r.category, "summary": r.summary,
             "details": r.details or {}, "related": r.related or [], "last_verified": r.last_verified.isoformat() if r.last_verified else None}
            for r in db.scalars(select(model).where(public_filter(model)).order_by(model.slug))]


@router.get("/controls")
def controls(db: Db) -> dict:
    return _envelope("controls", _simple(db, m.SecurityControl, "control"),
                     note="Defensive controls only. Descriptions are educational summaries; consult the cited frameworks for normative text.")


@router.get("/threats")
def threats(db: Db) -> dict:
    return _envelope("threats", _simple(db, m.ThreatCategory, "threat"),
                     note="Threat categories are described defensively (impact, indicators, mitigations). No exploit or bypass methods.")


@router.get("/dependencies")
def dependencies(db: Db) -> dict:
    sectors = {s.id: s.slug for s in db.scalars(select(m.Sector))}
    items = [{"from": r.from_key, "from_label": r.from_label, "to": r.to_key, "to_label": r.to_label, "kind": r.kind, "type": r.rel_type,
              "exchanged": r.exchanged, "description": r.description, "confidence": r.confidence, "evidence_status": r.evidence_status,
              "sources": r.source_refs or []}
             for r in db.scalars(select(m.IndustryRelationship).where(public_filter(m.IndustryRelationship)))]
    return _envelope("dependencies", items, sectors=sorted(sectors.values()),
                     note="Qualitative dependencies. Quantities (input-output coefficients, flows) are not asserted.")


@router.get("/datasets")
def datasets(db: Db) -> dict:
    items = []
    for ds in db.scalars(select(m.Dataset).order_by(m.Dataset.slug)):
        pub = [v for v in ds.versions if v.status == "published"]
        items.append({"id": f"dataset:{ds.slug}", "name": ds.name, "source": ds.source.slug, "update_frequency": ds.update_frequency,
                      "versions": [{"label": v.version_label, "retrieved_at": v.retrieved_at.isoformat(), "rows": v.row_count, "checksum": v.checksum} for v in pub]})
    return _envelope("datasets", items)


SSSOM_COLUMNS = ["subject_id", "subject_label", "predicate_id", "object_id", "object_label", "mapping_justification",
                 "object_source", "object_source_version", "reviewer_label", "mapping_date", "comment"]


@router.get("/mappings.sssom.tsv")
def sssom(db: Db) -> Response:
    """Reviewed condition-to-MONDO mappings as an SSSOM TSV (metadata block + table)."""
    buf = io.StringIO()
    meta = ["# curie_map:", "#   atlas: https://appliedinsight.example/hph/condition/", "#   MONDO: http://purl.obolibrary.org/obo/MONDO_",
            "#   semapv: https://w3id.org/semapv/vocab/", "#   skos: http://www.w3.org/2004/02/skos/core#",
            "# mapping_set_id: https://appliedinsight.example/hph/mappings/condition-mondo.sssom.tsv",
            "# mapping_set_description: Reviewed mappings from Healthcare and Public Health Atlas conditions to MONDO classes.",
            "# license: https://w3id.org/sssom/license/unspecified"]
    buf.write("\n".join(meta) + "\n")
    w = csv.writer(buf, delimiter="\t", lineterminator="\n")
    w.writerow(SSSOM_COLUMNS)
    for x in public_mappings(db):
        w.writerow([x["subject_key"].replace("condition:", "atlas:"), x["subject_label"], x["predicate_id"], x["object_id"], x["object_label"],
                    x["mapping_justification"], x["object_source"], x["object_source_version"], x["reviewer"], x["review_date"], x["comment"] or ""])
    return Response(buf.getvalue(), media_type="text/tab-separated-values",
                    headers={"Content-Disposition": 'attachment; filename="hph-condition-mondo.sssom.tsv"'})
