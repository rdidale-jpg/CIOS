from dataclasses import replace
from datetime import datetime, timedelta, timezone
from tools.research import groe_factory_activation as activation, groe_factory_inventory as inv
from tools.research import groe_factory_source_policy as source
from cios.applications.flora import integration_delivery as d
import pytest


def group(sector, num, pairs, lane="independent_review", priority=0):
    return inv.Group(str(num),sector,"candidate-subject", "field",1,"path",
                     f"{num:064x}",lane,"candidate_only",tuple(pairs),priority)


def test_shared_source_once_all_sectors_no_implicit_grant():
    pair=("https://example.org/report","a"*64)
    extra=("https://different.example.org/report","b"*64)
    groups=[group(s,i+1,[pair,extra] if i==0 else [pair]) for i,s in enumerate(inv.SECTORS)]
    groups.append(group("banking",7,[extra],lane="hold",priority=3))
    report=activation.plan(groups,{"banking":[{"url":pair[0],"integration_factual_operations":{"candidate_field":True}}]})
    assert len(report["source_tickets"])==2
    assert len(report["subject_tickets"])==6
    assert report["source_tickets"][0]["groups"]==sorted(g.digest for g in groups[:6])
    assert report["source_tickets"][0]["sectors"]==sorted(inv.SECTORS)
    assert report["source_tickets"][0]["route"]=="existing_operations_require_effective_recheck"
    summary=activation.aggregate(report)
    assert summary["source_dependency_edges"]==7
    assert summary["source_routes"]=={"existing_operations_require_effective_recheck":1,
        "source_owner_acquisition_and_admission_required":1}
    assert summary["effective_source_operations_verified"]==0
    assert summary["private_owner_scopes_verified"]==0
    assert summary["canonical_mutations"]==0 and summary["production_activation"]=="HOLD"
    assert summary==activation.aggregate(activation.plan(list(reversed(groups)),
        {"banking":[{"url":pair[0],"integration_factual_operations":{"candidate_field":True}}]}))


def test_ambiguous_or_incomplete_does_not_become_permission():
    pair=("https://example.org/report","a"*64)
    g=group("banking",1,[pair])
    report=activation.aggregate(activation.plan([g],{"banking":[{"url":pair[0]}],"aviation":[{"url":pair[0]}]}))
    assert report["source_routes"]=={"ambiguous_source_owner_hold":1}
    with pytest.raises(ValueError):
        activation.plan([replace(g,pairs=())],{})


def test_structured_category_proposal_is_not_monetary_permission(monkeypatch):
    now=datetime.now(timezone.utc)
    stamp=lambda days:(now+timedelta(days=days)).isoformat().replace("+00:00","Z")
    url="https://example.org/report"; sha="a"*64
    record={"url":url,"retrieval_url":url,"document_identity":{"url":url},
        "publisher":"Example issuer","source_category":"issuer_results","verification":"primary_retrieved",
        "rights":{"basis":"ordinary_public_factual_analysis","material_exceptions":[]}}
    # Isolate the proposal compiler; the actual Source owner independently
    # rechecks the real ordinary-use predicate and exact owned lifecycle.
    monkeypatch.setattr(source.source_import,"routine_factual_use",lambda _: "minimal_factual_analysis")
    category=source.Category("structured-category","existing-owner","d"*64,inv.SECTORS,
        ("Example issuer",),("issuer_results",),stamp(-1),stamp(1),
        ((d.STAGE_PURPOSE,tuple(d.FACT_STAGE_USES)),(d.CANONICAL_PURPOSE,tuple(d.FACT_CANONICAL_USES))),
        d.AUDIENCE,d.FACT_RETAINED_FORM,"structured")
    acquisition=source.Acquisition("technology",url,sha,"lawful-acquisition","cumulative-review",category.category_id)
    result=source.assess(category,acquisition,record,current_revisions={(url,sha)},now=now)
    assert result["status"]=="proposal_only_requires_existing_source_owner"
    ops=result["proposed_metadata"]["operations"]
    assert ops[d.STAGE_PURPOSE]["decision_state"]=="proposed"
    assert set(ops[d.STAGE_PURPOSE]["permitted_uses"])==d.FACT_STAGE_USES
    assert set(ops[d.CANONICAL_PURPOSE]["permitted_uses"])==d.FACT_CANONICAL_USES
    assert source.assess(replace(category,lane="monetary"),acquisition,record,current_revisions={(url,sha)},now=now)=={"status":"HOLD"}
    assert source.assess(category,acquisition,record|{"integration_structured_factual_operations":{}},
        current_revisions={(url,sha)},now=now)=={"status":"HOLD"}
    assert source.assess(category,acquisition,record,current_revisions=set(),now=now)=={"status":"HOLD"}

def test_portfolio_checkpoint_pin_is_exact_and_workflow_bound():
    from pathlib import Path
    from tools.research import groe_factory_reviewer as reviewer
    assert reviewer.CHECKPOINT=="cf9dee44799ca6852ea03cca62307b4ecbb2dbbe"
    assert Path(".github/workflows/groe-li7-review.yml").read_text().count(reviewer.CHECKPOINT)==2
