"""New manifest review inventory cannot mint admission authority or split groups."""
from copy import deepcopy
import pytest
from tools.research.groe_li7_review_queue import candidate_queue

URL="https://issuer.example/report"
SHA="a"*64
RECORD={"id":"R51-EZJ-01","subject":"EZJ","source_refs":[{"source_id":"S",
        "exact_sha256":SHA,"original_url":URL,"locator":"p 3"}],
        "metrics":[{"name":"reported unit","unit":"GBP million","period":"2025-01-01/2025-12-31",
                    "metric_disposition":"new_candidate","value":50}]}
MANIFEST={"exact_revision_pairs":[{"exact_original_url":URL,"sha256":SHA,
          "aliases":[{"strand":"EZJ","source_alias":"S"}],"used_by_group_ids":["R51-EZJ-01"]}]}


def run(record=RECORD,manifest=MANIFEST):
    return candidate_queue({"records":[record]},manifest,checkpoint="b"*40,
                           path="p.json",blob="c"*40,manifest_blob="d"*40)[0]


def test_compatible_looking_new_schema_is_still_held_and_exactly_bound():
    row=run()
    assert row["disposition"]=="HOLD"
    assert "later_schema_not_reviewed_by_LI6" in row["reasons"]
    assert "independent_scope_and_source_review_pending" in row["reasons"]
    assert row["dependencies"]==[{"url":URL,"sha256":SHA}]
    assert len(row["group_sha256"])==64
    assert not {"archive","scope","credential","signed","eligible","source_grant"} & row.keys()
    assert run()==row


def test_mixed_or_oversized_group_never_splits():
    group=deepcopy(RECORD)
    group["metrics"]*=21
    group["metrics"][0]={"unit":"passengers","period":"2026","metric_disposition":"retained"}
    row=run(group)
    assert row["metric_count"]==21 and row["disposition"]=="HOLD"
    assert set(row["reasons"]) >= {"nonmonetary_or_incompatible_unit","not_exact_LI6_duration_format",
                                    "outside_LI6_complete_group_atom_bound","mixed_or_unresolved_novelty"}
    assert row["group_sha256"]!=run()["group_sha256"]


def test_group_binding_and_manifest_ambiguity_are_fails_closed():
    group=deepcopy(RECORD)
    group["source_refs"][0]["exact_sha256"]="f"*64
    row=run(group)
    assert "conflicting_source_ref" in row["reasons"] and not row["dependencies"]
    bad=deepcopy(MANIFEST)
    other=deepcopy(bad["exact_revision_pairs"][0]);other["sha256"]="b"*64
    bad["exact_revision_pairs"].append(other)
    row=run(manifest=bad)
    assert "unresolved_source_ref" in row["reasons"] and not row["dependencies"]
    with pytest.raises(ValueError):
        candidate_queue({"records":[RECORD,RECORD]},MANIFEST,checkpoint="b"*40,
                        path="p",blob="c"*40,manifest_blob="d"*40)
