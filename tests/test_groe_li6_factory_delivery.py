"""Portfolio-scale independent preparation and existing protected delivery proof."""
from datetime import datetime,timedelta,timezone
from hashlib import sha256
from dataclasses import replace
import json
import pytest
from tools.research import groe_factory_inventory as inv, groe_factory_verify as ver
from tools.research import groe_factory_delivery as factory
from cios.applications.flora import integration_control as control, integration_delivery as d
from cios.applications.flora.storage import atomic_write_json
from cios.applications.flora.research_intelligence import source_lifecycle
from tests.test_groe_li6_keyless import keyless, bundle, isolated, authority, provider
from tests.test_groe_li6_control import action, raw, snapshot

CHECKPOINT="1"*40
BLOB="2"*40


def example(sector,*,scope=None,policy=None,url="https://www.gov.uk/example-report"):
    subject="Example plc"
    period="2025-01-01/2025-12-31"; basis="statutory"; perimeter="Example Group"
    original=dict(issuer=subject,scope=perimeter,period=period,basis=basis,unit="GBP million",revenue=12)
    content=json.dumps(original).encode()
    pair=(url,sha256(content).hexdigest())
    gid="factory-"+sector
    row=dict(id=gid,enterprise=subject,classification="reported fact",novelty="new_candidate",
        metrics=[dict(metric="revenue",scope=perimeter,basis=basis,period=period,unit="GBP million",value=12)],
        source_refs=[dict(source_id="S",location="Revenue")])
    path=inv.ROOT+"2026-12-30-run-60-"+sector+"-observations.json"
    group,err=inv.inventory({path:dict(records=[row],sources=[dict(id="S",url=url,sha256=pair[1])])})
    assert not err and len(group)==1
    rule=ver.Rule("revenue",subject,perimeter,period,basis,"GBP million","decimal",pair,"json",("revenue",),
        ((("issuer",),subject),(("scope",),perimeter),(("period",),period),(("basis",),basis),(("unit",),"GBP million")),
        ("metrics",0,"value"))
    review=ver.Plan(group[0].digest,gid,"synthetic-independent-review",(rule,),(rule.candidate_pointer,))
    plan=factory.GroupPlan(review,(factory.SourceBinding(pair,subject,"2026-02-02","2026-02-03","Revenue row","Revenue"),),
        scope or dict(owner_id="owner",workspace_id="workspace",enterprise_id="enterprise-"+sector),policy or "policy-"+sector,
        ((perimeter,"revenue",basis,"actual","GBP"),),20,90,(datetime.now(timezone.utc)+timedelta(days=1)).isoformat().replace("+00:00","Z"))
    return group[0],row,plan,content


def test_portfolio_cycle_covers_all_sectors_and_isolates_holds():
    examples=[example(s) for s in inv.SECTORS]
    groups=[x[0] for x in examples]
    rows={g.digest:(r,BLOB) for g,r,p,c in examples}
    plans={g.digest:p for g,r,p,c in examples}
    data={p.sources[0].pair:c for _,_,p,c in examples}
    seen=[]
    def submit(packet):
        s=packet["review"]["group_id"].removeprefix("factory-");seen.append(s)
        assert packet["offer"] is None and "attestation" not in packet
        if s=="government":
            return {"status":"held","promoted_groups":0,"canonical_mutations":0}
        if s=="energy":raise OSError("no response")
        return {"status":"promoted","promoted_groups":1,"canonical_mutations":2}
    result=factory.cycle(groups,rows,plans,lambda u,h:data[(u,h)],submit,checkpoint=CHECKPOINT)
    assert seen==list(inv.SECTORS)
    assert result["outcomes"]=={"promoted":4,"held":1,"uncertain_delivery":1}
    assert result["attempted"]==6


def test_verify_before_packet_and_existing_axis_gate():
    g,r,p,c=example("government")
    packet=factory.prepare(g,r,p,lambda *_:c,checkpoint=CHECKPOINT,blob=BLOB)
    assert packet["review"]["complete_group"] and packet["review"]["group_sha256"]==g.digest
    assert len(packet["review"]["claim_fingerprints"])==1
    for bad in (replace(p,allowed_axes=(("other","revenue","statutory","actual","GBP"),)),
                replace(p,semantics=replace(p.semantics,complete_claim_set=())),
                replace(p,scope={"owner_id":"workspace-all","workspace_id":"workspace","enterprise_id":"test"})):
        with pytest.raises(ver.ReviewHold):
            factory.prepare(g,r,bad,lambda *_:c,checkpoint=CHECKPOINT,blob=BLOB)
    with pytest.raises(ver.ReviewHold):
        factory.prepare(g,r,p,lambda *_:c+b" ",checkpoint=CHECKPOINT,blob=BLOB)


def test_generic_packet_real_isolated_keyless_owner_promotion(isolated,bundle,keyless):
    old_packet,token,record=keyless
    current=old_packet["review"]
    # New generic issuer sample, using synthetic source bytes and explicit
    # synthetic existing owner scope; no real production Source or identity.
    g,r,p,c=example("technology",scope=current["scope"],policy=current["policy_id"],url=record["url"])
    packet=factory.prepare(g,r,p,lambda *_:c,checkpoint=CHECKPOINT,blob=BLOB)
    dep=packet["review"]["dependencies"][0]
    lifecycle=source_lifecycle.lifecycle_path()
    state=json.loads(lifecycle.read_text())
    # Keep old accepted evidence current. The candidate uses the fixture's
    # new document URL; replace only that synthetic document revision.
    state["revisions"]=[x for x in state["revisions"] if x["url"]!=dep["url"]]+[
        dict(url=dep["url"],sha256=dep["sha256"],lifecycle="current")]
    atomic_write_json(lifecycle,state)
    record["integration_factual_operations"]["original_sha256"]=dep["sha256"]
    offer=old_packet["offer"].copy()
    offer.update(complete_group_sha256=packet["review"]["group_sha256"],archive_sha256=packet["review"]["archive_sha256"],
                 review_reference=packet["review"]["review_reference"],allowed_axes=[list(a) for a in p.allowed_axes])
    packet["offer"]=offer;packet["attestation"]=token(packet)
    before=snapshot()
    assert control.submit(raw(packet))["status"]=="awaiting_owner_activation"
    assert snapshot()==before
    action(isolated,bundle,"activate")
    packet["offer"]=None;packet["attestation"]=token(packet)
    outcome=control.submit(raw(packet))
    assert outcome=={"status":"promoted","promoted_groups":1,"canonical_mutations":2}
    after=snapshot()
    assert control.submit(raw(packet))["status"]=="replayed"
    assert snapshot()==after


def test_alternate_dot_schema_exact_selectors():
    g,row,p,c=example("technology")
    metric=row.pop("metrics")[0]
    row["profile"]=row.pop("enterprise")
    row["observed_measure"]=metric
    g=replace(g,digest=inv.canonical_digest(row))
    rule=replace(p.semantics.rules[0],candidate_pointer=("observed_measure","value"))
    semantic=replace(p.semantics,group_digest=g.digest,rules=(rule,),complete_claim_set=(rule.candidate_pointer,))
    candidate_axes=(tuple(("observed_measure",k) for k in ("metric","scope","period","basis","unit")),)
    plan=replace(p,semantics=semantic,candidate_axes=candidate_axes)
    packet=factory.prepare(g,row,plan,lambda *_:c,checkpoint=CHECKPOINT,blob=BLOB)
    assert packet["review"]["group_sha256"]==g.digest
    with pytest.raises(ver.ReviewHold):
        factory.prepare(g,row,replace(plan,candidate_axes=()),lambda *_:c,checkpoint=CHECKPOINT,blob=BLOB)


def test_nonmonetary_fact_proposal_never_enters_current_monetary_lane():
    from tools.research import groe_factory_facts as facts
    g,row,p,c=example("aviation")
    metric=row["metrics"][0]
    metric.update(metric="aircraft_fleet",unit="aircraft")
    orig=json.loads(c);orig["unit"]="aircraft";c=json.dumps(orig).encode()
    pair=(p.sources[0].pair[0],sha256(c).hexdigest())
    g=replace(g,digest=inv.canonical_digest(row),pairs=(pair,))
    old=p.semantics.rules[0]
    rule=replace(old,field="aircraft_fleet",unit="aircraft",source=pair,
        context=tuple((sel,"aircraft" if sel==("unit",) else value) for sel,value in old.context))
    semantic=replace(p.semantics,group_digest=g.digest,rules=(rule,))
    source=replace(p.sources[0],pair=pair,label="Fleet")
    plan=facts.FactPlan(semantic,(source,),(tuple(("metrics",0,k) for k in ("metric","scope","period","basis","unit")),),
        p.scope["enterprise_id"],((rule.scope,rule.field,rule.basis,"actual",rule.unit),))
    out=facts.prepare(g,row,plan,lambda *_:c,checkpoint=CHECKPOINT)
    assert out["status"]=="protected_owner_evolution_required" and out["authority"] is False
    e,o=out["pairs"][0]
    assert e["fact_value"]=="12" and o["observation_type"]=="reported_factual_attribute"
    assert o["supporting_evidence_ids"]==[e["evidence_id"]]
    with pytest.raises(ver.ReviewHold):
        factory.prepare(g,row,replace(p,semantics=semantic,sources=(source,)),lambda *_:c,checkpoint=CHECKPOINT,blob=BLOB)
    assert facts.prepare(g,row,replace(plan,owner_axes=()),lambda *_:c,checkpoint=CHECKPOINT)["status"]=="HOLD"


def test_actual_checkpoint_group_and_blob_binding():
    checkpoint="187fbd9cd45ccec114af5f9e2c52cf483bbfdf79"
    groups,rows=factory.load_cycle_checkpoint(checkpoint)
    assert len(groups)==3704 and len(rows)==1888
    selected=next(g for g in groups if g.digest in rows)
    row,blob=rows[selected.digest]
    raw_data,exact_blob=factory.prep.git_blob(checkpoint,selected.path)
    assert blob==exact_blob and inv.canonical_digest(row)==selected.digest
    assert all(g.digest not in rows for g in groups if g.lane!="independent_review")
