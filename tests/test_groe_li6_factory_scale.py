"""Whole-inventory and independent source verification regression."""
import hashlib
import json
from dataclasses import replace
import pytest
from tools.research import groe_factory_inventory as inv
from tools.research import groe_factory_preflight as pf
from tools.research import groe_factory_verify as ver
from tools.research import groe_factory_native as native
from tests.test_mundara_p5_exploration import native_server

RAW = b'{"issuer":"Example","perimeter":"Group","period":"2025","basis":"reported","unit":"GBP million","value":12}'
URL = "https://example.invalid/report.json"
REV = hashlib.sha256(RAW).hexdigest()
PAIR = (URL, REV)


def row(i):
    return {"id": i, "enterprise": "Example", "classification": "reported fact",
            "novelty": "new_candidate", "source_refs": [{"source_id": "S", "locator": "value"}],
            "value": 12}


def documents():
    return {f"2026-12-30-run-{i+1:02d}-{s}-observations.json": {
        "records": [row(f"G-{i}")], "sources": [{"id": "S", "url": URL, "sha256": REV}]}
        for i, s in enumerate(inv.SECTORS)}


def test_all_sectors_no_permission_inference():
    groups, errors = inv.inventory(documents())
    assert not errors
    assert list(x.sector for x in inv.fair_queue(groups)) == list(inv.SECTORS)
    assert all(x.lane == "independent_review" for x in groups)
    result = pf.preflight(groups, {"banking": [{"url": URL}]}, {PAIR})
    assert result["canonical_admissions"] == 0 and result["operation_fields"] == 0
    assert sum(sum(v.values()) for v in result["sectors"].values()) == 6
    assert all(v == {"missing_effective_operation_decision": 1} for v in result["sectors"].values())


def test_duplicate_conflict_incomplete_and_mixed_groups_are_held():
    docs = documents()
    p = next(iter(docs))
    docs[p]["records"] += [row("G-0"), row("G-bad"), row("G-mixed")]
    docs[p]["records"][2]["source_refs"][0]["sha256"] = "a"*64
    docs[p]["records"][3]["classification"] = "reported fact and inference"
    groups, _ = inv.inventory(docs)
    assert [g.reason for g in groups if g.id == "G-0"] == ["duplicate_group_id"]*2
    assert next(g for g in groups if g.id == "G-bad").reason == "unresolved_complete_source_linkage"
    assert next(g for g in groups if g.id == "G-mixed").reason == "mixed_or_unclassified_candidate"


def test_independent_rule_matches_each_semantic_axis_and_exact_original():
    groups, _ = inv.inventory(documents())
    g = groups[0]
    r = ver.Rule("income", "Example", "Group", "2025", "reported", "GBP million", "decimal",
                 PAIR, "json", ("value",), ((("issuer",), "Example"), (("perimeter",), "Group"),
                 (("period",), "2025"), (("basis",), "reported"), (("unit",), "GBP million")), ("value",))
    p = ver.Plan(g.digest, g.id, "independent-semantic-review-1", (r,), (("value",),))
    result = ver.verify(g, row(g.id), p, lambda *_: RAW)
    assert result["matched_fields"] == 1 and result["status"] == "independently_matched_exact_fields"
    for bad in (replace(p, group_digest="x"), replace(p, complete_claim_set=()),
                replace(p, rules=(replace(r, context=r.context[:-1]),)),
                replace(p, rules=(replace(r, scope="Company"),))):
        with pytest.raises(ver.ReviewHold):
            ver.verify(g, row(g.id), bad, lambda *_: RAW)
    with pytest.raises(ver.ReviewHold):
        ver.verify(g, row(g.id), p, lambda *_: RAW.replace(b"12", b"13"))
    with pytest.raises(ver.ReviewHold):
        ver.verify(g, row(g.id) | {"value": 13}, p, lambda *_: RAW)


def test_scope_planning_uses_exact_native_routes_and_coalesces():
    paths = [p for pair in native.SUBJECTS.values() for p in pair]
    planned = native.affected_sectors(paths + paths + ["lloyds", "/private"])
    assert set(planned["sectors"]) == set(inv.SECTORS)
    assert planned["held_routes"] == ("lloyds", "/private")


def test_native_http_all_six_industries_and_enterprise_shells(native_server):
    def get(path):
        status, raw = native_server(path)
        assert status == 200, path
        return raw
    actual = native.capture(lambda p: get(p).decode(), get)
    assert len(actual) == 36
    # Some existing native warm views currently lack the full benchmark
    # structure. Report those as held, never silently weaken the contract.
    assert sum(v["status"] == "native_structure_present" for v in actual.values()) == 28
    assert {r for r, v in actual.items() if v["status"] == "HOLD"} == {
        r for s, routes in native.ROUTES.items() if s not in ("banking", "aviation")
        for r in routes if r.endswith("?view=forces")
    }
    bank = native.ROUTES["banking"][0]
    assert actual[bank]["status"] == "native_structure_present"
    result = native.compare(actual, actual)
    assert result["routes"][bank] == "UNCHANGED_STRUCTURE"
    altered = dict(actual)
    altered[bank] = {"status": "HOLD"}
    assert native.compare(actual, altered)["routes"][bank] == "HOLD"

def test_pinned_real_research_checkpoint_complete_inventory():
    checkpoint = "187fbd9cd45ccec114af5f9e2c52cf483bbfdf79"
    groups, unresolved = inv.inventory(inv.read_checkpoint(checkpoint))
    result = inv.summary(groups, unresolved)
    assert not unresolved and result["groups"] == 3704
    assert len({g.id for g in groups}) == 3704
    assert set(result["sectors"]) == set(inv.SECTORS)
    assert result["reasons"] == {
        "not_verified_or_authorised": 1888,
        "unresolved_complete_source_linkage": 666,
        "check_retained_revision": 38,
        "mixed_or_unclassified_candidate": 1112,
    }
    assert result["queue_digest"] == "d0cf2f35678d4cedfa3940e7dde727b2fe0cb868736bb3161f6ecec9e685f492"
