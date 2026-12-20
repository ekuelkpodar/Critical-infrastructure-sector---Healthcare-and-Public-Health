"""Ingestion parsers (pure functions), simulations and assessment scoring."""
from atlas_analytics.assessment import score
from atlas_ingestion.bls import SERIES, parse_bls
from atlas_ingestion.brfss import parse_brfss
from atlas_ingestion.cbp import parse_cbp
from atlas_ingestion.cms_hospitals import aggregate_hospitals
from atlas_ingestion.dig import parse_sssom
from atlas_ingestion.nhe import parse_service_file
from atlas_simulation.models import MODELS, parameter_schema, run_model, sensitivity

CBP = """fipstate,naics,lfo,emp_nf,emp,qp1_nf,qp1,ap_nf,ap,est
48,62////,-,G,1500000,G,1,G,9000000,70000
48,6222//,-,D,0,D,0,D,0,40
48,62////,C,G,100,G,1,G,1,5
48,311///,-,G,5,G,1,G,1,9
"""


def test_cbp_parser_keeps_health_care_totals_and_marks_withheld_cells_missing():
    rows = parse_cbp(CBP, 2023, national=False)
    assert rows and all(not r.entity_key.startswith("naics:311") for r in rows)      # food manufacturing (311) is ignored
    tx = [r for r in rows if r.region_code == "48"]
    est = [r for r in tx if r.metric == "establishments" and r.entity_key == "naics:62"]
    assert len(est) == 1 and est[0].value == 70000          # the legal-form sub-row (lfo=C) is not double counted
    emp = [r for r in tx if r.metric == "employment" and r.entity_key == "naics:6222"]
    assert emp and emp[0].value is None and emp[0].suppression_status == "suppressed_by_source"   # withheld is missing, never zero
    # states the source file omits are recorded as withheld-by-source, not silently dropped and not zero
    absent = [r for r in rows if r.region_code == "01"]
    assert absent and all(r.value is None and r.suppression_status == "suppressed_by_source" for r in absent)


HOSPITALS = """Facility ID,Facility Name,Address,City/Town,State,ZIP Code,Telephone Number,Hospital Type,Hospital Ownership,Emergency Services,Meets criteria for birthing friendly designation
000001,Example General,1 Main St,Town,TX,75001,5550100,Acute Care Hospitals,Proprietary,Yes,Y
000002,Example Regional,2 Main St,Town,TX,75002,5550101,Acute Care Hospitals,Voluntary non-profit - Private,Yes,
000003,Example Rural,3 Main St,Town,TX,75003,5550102,Critical Access Hospitals,Government - Local,No,
000004,Example Island,4 Main St,Town,GU,96910,5550103,Acute Care Hospitals,Government - Federal,Yes,
000005,Example Valley,5 Main St,Town,VT,05001,5550104,Critical Access Hospitals,Voluntary non-profit - Private,Yes,
"""


def test_hospital_aggregation_keeps_counts_only_and_suppresses_small_state_cells():
    recs, summary = aggregate_hospitals(HOSPITALS, "2026-11-01", min_cell=3)
    text = " ".join(f"{r.entity_key} {r.entity_label} {r.note or ''} {r.coverage}" for r in recs)
    for leaked in ("Example", "Main St", "000001", "5550100", "75001"):          # no facility attribute survives aggregation
        assert leaked not in text
    get = lambda metric, region, key: next(r for r in recs if r.metric == metric and r.region_code == region and r.entity_key == key)
    assert get("hospitals-listed", "US", "hosp:all").value == 5                 # the national total includes territories
    assert get("hospitals-listed", "48", "hosp:all").value == 3
    tx_cah = get("hospitals-listed", "48", "hosp-type:critical-access")
    assert tx_cah.value is None and tx_cah.suppression_status == "suppressed_by_platform"   # one hospital is never published
    assert get("hospitals-listed", "01", "hosp:all").value == 0                 # zero describes no facility, so it is published
    assert get("hospitals-with-emergency-services", "US", "hosp:all").value == 4
    assert summary["territory_rows"] == 1


def test_brfss_parser_keeps_overall_crude_prevalence_and_labels_the_median():
    rows = [
        {"questionid": "DIABETE4", "responseid": "RESP046", "break_out": "Overall", "data_value_type": "Crude Prevalence", "locationabbr": "TX",
         "year": 2024, "data_value": "12.9", "confidence_limit_low": "12.1", "confidence_limit_high": "13.7", "sample_size": "9000"},
        {"questionid": "DIABETE4", "responseid": "RESP046", "break_out": "Female", "data_value_type": "Crude Prevalence", "locationabbr": "TX",
         "year": 2024, "data_value": "12.0"},
        {"questionid": "DIABETE4", "responseid": "RESP046", "break_out": "Overall", "data_value_type": "Crude Prevalence", "locationabbr": "US",
         "year": 2024, "data_value": "11.5"},
        {"questionid": "DIABETE4", "responseid": "RESP046", "break_out": "Overall", "data_value_type": "Crude Prevalence", "locationabbr": "VT",
         "year": 2024, "data_value": "", "data_value_footnote": "Data not available"},
        {"questionid": "DIABETE4", "responseid": "RESP046", "break_out": "Overall", "data_value_type": "Crude Prevalence", "locationabbr": "PR",
         "year": 2024, "data_value": "15.0"},
        {"questionid": "NOT_AN_INDICATOR", "responseid": "RESP046", "break_out": "Overall", "locationabbr": "TX", "year": 2024, "data_value": "1"},
    ]
    recs = {r.region_code: r for r in parse_brfss(rows)}
    assert set(recs) == {"48", "US", "50"}                                     # sub-groups, territories and unknown questions are dropped
    assert recs["48"].value == 12.9 and "95% CI" in recs["48"].note
    assert recs["US"].quality_flag and "median" in recs["US"].coverage        # the BRFSS US figure is a median, not a national estimate
    assert recs["50"].value is None and recs["50"].suppression_status == "suppressed_by_source"


NHE = """Expenditure Amount (Millions),2023,2024
Total National Health Expenditures,"4,866,500","5,263,000"
 Out of pocket,"505,700",-
 Medicare,"1,029,800","1,118,000"
Unrelated Line,1,2
"""


def test_nhe_parser_scales_millions_and_keeps_missing_cells_missing():
    recs = parse_service_file(NHE, "2025")
    tot = {r.period: r.value for r in recs if r.entity_key == "nhe:total"}
    assert tot == {"2023": 4_866_500e6, "2024": 5_263_000e6}
    oop = {r.period: r for r in recs if r.entity_key == "nhe:total|payer:out-of-pocket"}
    assert oop["2023"].value == 505_700e6 and oop["2024"].value is None and oop["2024"].suppression_status == "not_available"
    assert not any("unrelated" in r.entity_label.lower() for r in recs)


def test_sssom_parser_reads_header_and_rows():
    text = "# curie_map:\n#   MONDO: http://purl.obolibrary.org/obo/MONDO_\n# mapping_set_id: https://example.org/set\nsubject_id\tpredicate_id\tobject_id\nMONDO:0005015\tskos:exactMatch\tICD10CM:E11\n"
    meta, rows = parse_sssom(text)
    assert meta["curie_map"]["MONDO"].startswith("http") and meta["mapping_set_id"]
    assert rows == [{"subject_id": "MONDO:0005015", "predicate_id": "skos:exactMatch", "object_id": "ICD10CM:E11"}]


def test_bls_parser_ignores_unknown_series_and_missing_values():
    sid = next(iter(SERIES))
    payload = {"status": "REQUEST_SUCCEEDED", "message": [], "Results": {"series": [
        {"seriesID": sid, "data": [{"year": "2026", "period": "M10", "value": "377.385", "footnotes": [{}]}, {"year": "2026", "period": "M09", "value": "-", "footnotes": [{}]},
                                   {"year": "2026", "period": "M13", "value": "370.0", "footnotes": [{}]}]},
        {"seriesID": "UNKNOWN", "data": [{"year": "2026", "period": "M10", "value": "1", "footnotes": [{}]}]}]}}
    records, _ = parse_bls(payload)
    assert {r.period for r in records if r.value is not None} == {"2026-10"}
    assert all(r.value is None or r.value > 0 for r in records)


def test_every_simulation_is_reproducible_and_labelled_synthetic():
    for slug in MODELS:
        a, b, c = run_model(slug, {}, 7), run_model(slug, {}, 7), run_model(slug, {}, 8)
        assert a["series"] == b["series"] and a["summary"] == b["summary"], slug
        assert a["synthetic"] is True and "synthetic" in a["notice"].lower()
        assert a["seed"] == 7 and a["headline"]["label"]
        if slug != "inventory-dynamics":                    # the system-dynamics model is deterministic
            assert a["series"] != c["series"], slug


def test_simulation_parameters_are_bounded_and_levers_are_defensive():
    import pytest
    for slug in MODELS:
        schema = parameter_schema(slug)
        assert schema and all(p["min"] <= p["default"] <= p["max"] for p in schema)
        with pytest.raises(Exception):
            run_model(slug, {schema[0]["name"]: schema[0]["max"] * 1000 + 1e9}, 1)
        s = sensitivity(slug, {}, 3)
        levers = {p["name"] for p in schema if p["lever"]}
        assert {r["parameter"] for r in s["rows"]} <= levers and s["rows"]


def test_surge_levers_do_not_increase_days_over_capacity():
    base = run_model("hospital-surge", {}, 5)["headline"]["value"]
    levers = run_model("hospital-surge", {"surge_beds": parameter_schema_max("hospital-surge", "surge_beds")}, 5)["headline"]["value"]
    assert levers <= base


def parameter_schema_max(slug: str, name: str) -> float:
    return next(p["max"] for p in parameter_schema(slug) if p["name"] == name)


def test_more_reserve_inventory_does_not_reduce_service_level():
    low = run_model("supply-disruption", {"reserve_days": 0}, 11)["headline"]["value"]
    high = run_model("supply-disruption", {"reserve_days": 20}, 11)["headline"]["value"]
    assert high >= low


TEMPLATE = {"scale": [{"level": i, "name": n} for i, n in enumerate(["Not assessed", "Initial", "Developing", "Defined", "Managed", "Continuously improving"])],
            "disclaimer": "educational", "domains": [
                {"key": "a", "name": "A", "practices": [{"key": "a1", "text": "A1", "evidence": "doc"}, {"key": "a2", "text": "A2"}]},
                {"key": "b", "name": "B", "practices": [{"key": "b1", "text": "B1"}]}]}


def test_assessment_scoring_treats_unrated_as_missing_not_zero():
    r = score(TEMPLATE, {"a1": {"level": 4, "evidence_checked": True}, "ghost": {"level": 5}})
    a, b = r["domains"]
    assert a["average"] == 4 and a["assessed"] == 1          # a2 is unrated and excluded, not averaged in as 0
    assert b["average"] is None and b["level_name"] == "Not assessed"
    assert r["overall"] == 4 and r["completion"]["assessed"] == 1 and r["completion"]["practices"] == 3
    empty = score(TEMPLATE, {})
    assert empty["overall"] is None and all(not v for v in empty["roadmap"].values())


def test_assessment_roadmap_prioritises_lowest_practices():
    r = score(TEMPLATE, {"a1": {"level": 1}, "a2": {"level": 2}, "b1": {"level": 3}})
    assert [x["practice"] for x in r["roadmap"]["Now"]] == ["A1"]
    assert [x["practice"] for x in r["roadmap"]["Next"]] == ["A2"]
    assert [x["practice"] for x in r["roadmap"]["Later"]] == ["B1"]
