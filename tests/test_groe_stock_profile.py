"""Prospective profile tests; no actual Source decisions or canonical writes."""
from copy import deepcopy
from dataclasses import replace
from datetime import date

import pytest

from tools.research import groe_stock_profile as stock
from tools.research import groe_li6_candidate_preparation as prep


SCOPE="Scoped prudential return"
AXIS=stock.Axis("Gross reported exposure","proposed_gross_exposure","reported stock","nonnegative")
ASOF=date(2026,12,30)
URL="https://issuer.example/report"
REV="a"*64
GROUP="R50-LBG-04"


def metric(at="2026-06-30"):
    return dict(name=AXIS.reported_label,basis=AXIS.basis,scope=SCOPE,unit="GBP million",
        metric_disposition="new_candidate",period=at,value=123,source_id="S",locator="table row",
        source_revision_sha256=REV)


def test_stock_contract_retains_explicit_instant_and_precise_amount():
    mapped=stock.stock_atom(metric(),AXIS,SCOPE,as_of=ASOF)
    assert mapped["period"]==dict(kind="instant",label="2026-06-30",as_at="2026-06-30")
    assert mapped["reported_value"]==dict(kind="numeric",amount="123",scale="millions",unit="currency",currency="GBP")
    assert mapped["normalised_amount"]=="123000000"
    assert mapped["proposed_state"]=="actual" and mapped["original_measurement_kind"]=="reported_candidate"
    assert "enterprise_id" not in mapped and "observation_id" not in mapped


@pytest.mark.parametrize("changes",[
    {"period":"2026-01-01/2026-06-30"},{"period":"2027-01-01"},{"period":"FY2026"},
    {"unit":"GBP thousand"},{"unit":"percent"},{"value":True},{"value":1.25},{"value":-10},
    {"scope":"Different legal entity"},{"basis":"IFRS statutory"},{"metric_disposition":"retained"},
    {"measurement_state":"forecast"},{"state":"target"},
])
def test_wrong_dates_perimeter_unit_state_or_sign_hold(changes):
    with pytest.raises(ValueError):
        stock.stock_atom(metric()|changes,AXIS,SCOPE,as_of=ASOF)


def test_signed_measure_is_not_abs_or_rounded():
    signed=replace(AXIS,sign="signed")
    result=stock.stock_atom(metric()|{"value":-77},signed,SCOPE,as_of=ASOF)
    assert result["reported_value"]["amount"]=="-77"
    assert result["normalised_amount"]=="-77000000"


@pytest.fixture
def case(monkeypatch):
    row=dict(id=GROUP,subject="LBG",scope=SCOPE,source_refs=[
        dict(source_id="S",exact_sha256=REV,original_url=URL,locator="original table")],
        metrics=[metric(at) for at in stock.DATES])
    manifest=dict(exact_revision_pairs=[dict(exact_original_url=URL,sha256=REV,
        aliases=[dict(strand="LBG",source_alias="S")],used_by_group_ids=[GROUP])])
    def bind(row):
        monkeypatch.setattr(stock,"EXAMPLES",{GROUP:stock.Example(prep.h(row),SCOPE,(AXIS,))})
    bind(row)
    monkeypatch.setattr(stock,"MANIFEST_CANONICAL_DIGEST",prep.h(manifest))
    return row,manifest,bind


def project(row,manifest,**kwargs):
    return stock.project_group(row,manifest,**(dict(checkpoint=stock.CHECKPOINT,path=stock.PATH,
        blob=stock.BLOB,manifest_blob=stock.MANIFEST_BLOB)|kwargs))


def test_complete_profile_is_mapped_but_not_admitted(case):
    row,manifest,_=case
    outcome=project(row,manifest)
    assert outcome==project(row,manifest)
    assert outcome["mapped_metrics"]==4 and outcome["disposition"]=="HOLD"
    assert len(outcome["dependencies"])==1
    assert not {"scope","signature","archive","owner_id","credential","eligibility"} & outcome.keys()


def test_changed_object_group_and_missing_atom_hold(case):
    row,manifest,bind=case
    assert "changed" in project(row,manifest,blob="f"*40)["reason"]
    changed=deepcopy(manifest);changed["exact_revision_pairs"][0]["sha256"]="b"*64
    assert "changed" in project(row,changed)["reason"]
    shorter=deepcopy(row);shorter["metrics"].pop()
    assert "changed" in project(shorter,manifest)["reason"]
    bind(shorter)
    assert "Complete mapped group" in project(shorter,manifest)["reason"]
    duplicated=deepcopy(row)
    duplicated["metrics"][-1]=duplicated["metrics"][0]
    bind(duplicated)
    assert "Duplicate" in project(duplicated,manifest)["reason"]


def test_old_duration_adapter_does_not_accept_stock_shape(case):
    row,manifest,_=case
    r=stock.review.review_later(dict(records=[row]),manifest,checkpoint=stock.CHECKPOINT,path=stock.PATH,
        blob=stock.BLOB,manifest_blob=stock.MANIFEST_BLOB,planning_subject="lloyds")[0]
    assert "not_exact_LI6_duration_format" in r["reasons"]
    assert r["disposition"]=="HOLD"
    assert r["self_review_route"]==stock.review.CAPABILITY


def _event_metric():
    return dict(name="Issuer-reported completed live tokenised deposit test transactions",
        unit="transactions",period="reported 2026-07-30",scope=stock.EVENT_SCOPE,basis=stock.EVENT_BASIS,
        metric_disposition="new_candidate",value=3,source_id="S",locator="reported test cases",
        source_revision_sha256=REV)


def test_operating_count_retains_disclosure_vs_actual_event_semantics():
    candidate=stock.operational_count(_event_metric())
    assert candidate["reported_disclosure_date"]=="2026-07-30"
    assert candidate["actual_event_date"] is None
    assert candidate["reported_value"]==dict(kind="numeric",amount="3",scale="units",unit="transactions",currency=None)
    assert "not production deployment" in candidate["limitation"]
    assert "financial_performance" not in str(candidate)


@pytest.mark.parametrize("fields",[{"period":"2026-07-30"},{"unit":"GBP million"},{"state":"target"},{"value":True}])
def test_operational_count_is_not_general_financial_or_event_admission(fields):
    with pytest.raises(ValueError):
        stock.operational_count(_event_metric()|fields)
