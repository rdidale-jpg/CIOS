"""Self-review routes full groups; never supplies authority or a fact decision."""
from copy import deepcopy

from tools.research import groe_self_review as check
from tools.research import groe_li6_candidate_preparation as prep

URL="https://issuer.example/report"
REV="a"*64
GROUP="R51-EZJ-01"
RECORD=dict(id=GROUP,subject="EZJ",source_refs=[dict(source_id="S",original_url=URL,exact_sha256=REV,locator="table 2")],
    metrics=[dict(name="Passenger revenue",value=42,unit="GBP million",period="2025-01-01/2025-12-31",
                  scope="Airline segment",basis="reported revenue",source_id="S",locator="table 2 row 1",
                  source_revision_sha256=REV,metric_disposition="new_candidate",candidate_metric_key="M1")])
MANIFEST=dict(exact_revision_pairs=[dict(exact_original_url=URL,sha256=REV,
    aliases=[dict(strand="EZJ",source_alias="S")],used_by_group_ids=[GROUP])])
BIND=dict(checkpoint="b"*40,path="research.json",blob="c"*40,manifest_blob="d"*40,planning_subject="easyjet")


def review(row=RECORD,manifest=MANIFEST,**kw):
    return check.review_later(dict(records=[row]),manifest,**(BIND|kw))[0]


def test_new_schema_is_capability_hold_not_research_failure_or_signature():
    result=review()
    assert result==review()
    assert result["self_review_route"]==check.CAPABILITY
    assert result["disposition"]=="HOLD"
    assert not result["repair_tasks"]
    assert "measurement_state_not_explicit" in result["capability_requirements"]
    assert result["group_sha256"]==prep.h(RECORD)
    assert not {"archive","credential","signature","scope","eligible","source_grant"} & result.keys()


def test_exact_metric_source_conflict_returns_whole_group_for_research():
    row=deepcopy(RECORD)
    row["metrics"].append(row["metrics"][0]|{"candidate_metric_key":"M2","source_revision_sha256":"f"*64})
    before=deepcopy(row)
    result=review(row)
    assert row==before and result["metric_count"]==2
    assert result["self_review_route"]==check.REPAIR
    assert result["repair_tasks"][0]["metric_index"]==1
    assert result["repair_tasks"][0]["code"]=="metric_conflicting_source_revision"
    assert result["group_sha256"]==prep.h(row)


def test_unresolved_metric_source_and_invalid_numeric_values_do_not_pass():
    row=deepcopy(RECORD)
    row["metrics"][0].update(source_id="unknown",value=True,scope="")
    result=review(row)
    assert result["self_review_route"]==check.REPAIR
    assert {"metric_missing_source_binding","metric_missing_semantics","metric_invalid_value"} <= set(result["reasons"])


def test_stock_and_plan_are_valid_research_types_not_admissible_duration():
    row=deepcopy(RECORD)
    row["metrics"][0].update(period="2025-12-31",basis="at year end")
    row["metrics"].append(row["metrics"][0]|dict(candidate_metric_key="M2",unit="passengers/year",period="planned 2026"))
    result=review(row)
    assert result["self_review_route"]==check.CAPABILITY
    assert not result["repair_tasks"]
    assert "not_exact_LI6_duration_format" in result["capability_requirements"]
    assert "nonmonetary_or_incompatible_unit" in result["capability_requirements"]
    assert result["metric_count"]==2


def test_novelty_holds_and_industry_class_is_separate():
    row=deepcopy(RECORD)
    row["metrics"][0]["metric_disposition"]="revalidation"
    result=review(row,planning_subject="industry")
    assert result["self_review_route"]==check.NOVELTY
    assert result["priority_class"]=="industry_depth_candidate"


def test_original_preparation_nomination_is_never_live_approval():
    manifest=dict(sources=[dict(exact_original_url=URL,sha256=REV,revision_key="rev",
        source_aliases=[dict(metadata=dict(source_id="S",original_bytes_sha256=REV,
        original_url=URL,document_date="2025-12-31",retrieval_date="2026-01-03",publisher="Example issuer"))])])
    row=dict(id="D20-LBG-01",classification="fact_attributed_to_issuer_or_regulator",
        enterprise="Lloyds Banking Group plc",source_refs=[dict(source_id="S",locator="table 2")],
        metrics=[dict(metric="income",scope="Consolidated Group",basis="statutory",
            period="2025-01-01/2025-12-31",unit="GBP million",value=42,source_id="S",locator="table 2",
            disposition=prep.NEW)])
    result=check.review_original(row,manifest,**BIND)
    assert result["self_review_route"]==check.READY
    assert result["disposition"]=="HOLD"
    assert result["metric_count"]==1 and result["dependencies"]==[dict(url=URL,sha256=REV)]
    assert not {"archive","credential","signature","scope","eligible","source_grant"} & result.keys()
    row["metrics"].append(row["metrics"][0]|dict(disposition="retained"))
    held=check.review_original(row,manifest,**BIND)
    assert held["self_review_route"]==check.NOVELTY and held["metric_count"]==2
