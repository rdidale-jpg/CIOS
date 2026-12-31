"""New clean groups + linked rich context; all authority and data synthetic."""
from copy import deepcopy
from datetime import date
from decimal import Decimal
from dataclasses import replace
from hashlib import sha256
import base64
import io
import json
import zipfile

import pytest
from cios.applications.flora.memory import structured_facts as vocabulary
from tools.research import (
    groe_atomic_research_handoff as handoff, groe_atomic_review_compiler as compiler, groe_factory_inventory as inv,
    groe_factory_reviewer as reviewer, groe_factory_delivery as delivery,
    groe_factory_verify as ver,
)
from tests.test_groe_li6_factory_delivery import example, CHECKPOINT, BLOB
from tests.test_groe_li8_factory_reviewer import catalogued
from tests.test_groe_li9_mixed_promotion import PREDICATES, mixed_authority
from tests.test_groe_li8_factory_owner import structured_authority
from tests.test_groe_li6_keyless import keyless, bundle, isolated, authority, provider
from tests.test_groe_li6_control import action, raw, snapshot
from cios.applications.flora import integration_control as control
from cios.applications.flora.research_intelligence import source_lifecycle
from cios.applications.flora.storage import atomic_write_json

TODAY = date(2026, 12, 31)


def clean(sector, lane="mixed", *, scope=None, policy=None, url="https://www.gov.uk/example-report"):
    g,row,p,_=example(sector,scope=scope,policy=policy,url=url)
    row["id"]="new-handoff-"+sector+"-"+lane
    money=row["metrics"][0]|{"value":"12.125"}
    fact=money|dict(metric=PREDICATES[sector], unit=vocabulary.PREDICATES[PREDICATES[sector]][2],
                    value="12")
    row["metrics"]=[money] if lane=="monetary" else [fact] if lane=="structured" else [money,fact]
    original={}
    for m in row["metrics"]:
        original[m["metric"]]=dict(
            issuer=row["enterprise"], measure=m["metric"], period="Year ended 31 Dec 2025",
            scope="Consolidated original perimeter", basis="Original reporting basis",
            unit="£000" if m["metric"]=="revenue" else m["unit"],
            value="12,125" if m["metric"]=="revenue" else "12",
        )
    content=json.dumps(original).encode();pair=(g.pairs[0][0],sha256(content).hexdigest())
    g=replace(g,id=row["id"],digest=inv.canonical_digest(row),pairs=(pair,))
    rules=[];source_bindings=[];allowed=[]
    for i,m in enumerate(row["metrics"]):
        field=m["metric"];src=original[field];money_rule=field=="revenue"
        axis=tuple(m[k] for k in reviewer.AXES)
        context=tuple(((field,k),src[k]) for k in ("issuer","measure","scope","period","basis","unit"))
        sa=tuple(src[k] for k in ("issuer","measure","scope","period","basis","unit"))
        norm=ver.MoneyNormalization(axis,sa,"signed") if money_rule else ver.StructuredNormalization(axis,sa)
        r=ver.Rule(field,g.subject,m["scope"],m["period"],m["basis"],m["unit"],"decimal",pair,"json",
                   (field,"value"),context,("metrics",i,"value"),
                   norm if money_rule else None,norm if not money_rule else None)
        rules.append(r);source_bindings.append(replace(p.sources[0],pair=pair,label=src["measure"]))
        allowed.append((m["scope"],field,m["basis"],"actual","GBP" if money_rule else m["unit"]))
    p=replace(p,semantics=replace(p.semantics,group_id=g.id,group_digest=g.digest,rules=tuple(rules),
                                  complete_claim_set=tuple(r.candidate_pointer for r in rules)),
              sources=tuple(source_bindings),allowed_axes=tuple(allowed))
    policy,bindings=catalogued(g,p,lane=lane)
    policy["version"]=vocabulary.policy_for_lane(lane)
    for r,b in zip(rules,bindings):
        norm=r.money or r.structured
        b["money_normalization" if r.money else "structured_normalization"]=dict(
            candidate_axes=list(norm.candidate_axes),source_axes=list(norm.source_axes))
        if r.money:b["money_normalization"]["source_sign"]=r.money.source_sign
    cfg=dict(schema=reviewer.SCHEMA,policies=[policy],bindings=bindings)
    mission=dict(schema=handoff.SCHEMA,mission_id="mission-"+sector,sector=sector,
                 enterprise=g.subject,mode="gap_closure",requirement_ids=["economics","operations","model"])
    manifest=dict(sources=[dict(source_id="S",url=pair[0],sha256=pair[1])])
    ctx=dict(schema=handoff.SCHEMA,mission_id=mission["mission_id"],
             group_links=[dict(group_id=row["id"],requirement_ids=["economics","operations"])],
             context_items=[dict(id="context-"+sector,kind="analysis",group_ids=[row["id"]],
                                 requirement_ids=["model"],source_refs=[],text="Analytical interpretation; not yet accepted.")])
    return g,row,content,cfg,manifest,ctx,mission


@pytest.mark.parametrize("sector",inv.SECTORS)
@pytest.mark.parametrize("lane",["monetary","structured","mixed"])
def test_clean_handoff_and_reusable_reviewed_source_normalization(sector,lane):
    g,row,content,cfg,manifest,ctx,mission=clean(sector,lane)
    before=deepcopy((row,manifest,ctx,mission))
    result=handoff.validate({"records":[row]},manifest,ctx,mission,today=TODAY)
    assert result["candidate_lanes"]=={lane:1} and result["canonical_mutations"]==0
    assert not result["verified_gap_closure"] and not result["production_authority"]
    assert result["planned_requirements_without_candidate"]==[]
    assert before==(row,manifest,ctx,mission)
    # Candidate output is usable in the existing inventory as written,
    # without a backfill/legacy coverage assertion or a candidate-rights field.
    groups,unresolved=inv.inventory({g.path:{"records":[row]},
        g.path.replace("-observations.json","-source-manifest.json"):manifest})
    assert not unresolved and len(groups)==1 and groups[0].digest==g.digest and groups[0].pairs==g.pairs
    assert groups[0].lane=="independent_review"
    # The deployed immutable reviewer continues to hold uncompiled raw
    # normalization. The independent compiler supplies exact coverage using
    # the existing legacy review schema, without changing immutable code.
    no_proof=reviewer.run(groups,{g.digest:(row,BLOB)},cfg,checkpoint=CHECKPOINT,read_original=lambda *_:content)
    assert no_proof["outcomes"]=={"no_independent_semantic_plan":1}
    compiled=compiler.compile_batch(groups,{g.digest:(row,BLOB)},cfg,lambda *_:content)
    assert compiled["outcomes"]=={"independently_verified_proposal":1}
    assert not compiled["production_authority"] and compiled["canonical_mutations"]==0
    assert compiled["original_revisions_read"]==1
    cfg=cfg|dict(schema=reviewer.LEGACY_SCHEMA,legacy_reviews=compiled["legacy_review_proposals"])
    report=reviewer.run(groups,{g.digest:(row,BLOB)},cfg,checkpoint=CHECKPOINT,
                        read_original=lambda *_:content,submit_reviewed=lambda _:pytest.fail("dry submitted"))
    assert report["outcomes"]=={"verified_unsigned":1}
    policies,bindings,proofs=reviewer.legacy_catalogue(cfg)
    plan=reviewer.legacy_plan_for(groups[0],row,BLOB,proofs[g.digest],policies,bindings)
    packet=delivery.prepare(groups[0],row,plan,lambda *_:content,checkpoint=CHECKPOINT,blob=BLOB)
    assert packet["review"]["group_sha256"]==g.digest and packet["review"]["research_blob"]==BLOB
    assert "attestation" not in packet and packet["offer"] is None
    assert len(packet["review"]["claim_fingerprints"])==len(row["metrics"])
    with zipfile.ZipFile(io.BytesIO(base64.b64decode(packet["archive"]))) as z:
        e=[json.loads(line)["payload"] for line in z.read("records/evidence.ndjson").splitlines()]
    if lane in ("monetary","mixed"):
        money=next(x for x in e if "reported_amount" in x)
        assert money["reported_amount"]=="12.125" and Decimal(money["normalised_amount"])==Decimal("12125000")
        assert "source unit £000" in money["page_range"]


@pytest.mark.parametrize("fault",["extra_prose","scope","raw_unit","raw_value","duplicate","missing_rule",
                                  "extra_source","context","changed_bytes","wrong_alias","candidate_permission"])
def test_no_new_bypass_of_independent_review_or_whole_group(fault):
    g,row,content,cfg,manifest,ctx,mission=clean("banking","mixed")
    if fault=="extra_prose":row["observation"]="Additional unsupported material"
    elif fault=="scope":row["metrics"][0]["scope"]="Different scope"
    elif fault=="raw_unit":row["metrics"][0]["unit"]="GBP"
    elif fault=="raw_value":row["metrics"][0]["value"]="12125"
    elif fault=="duplicate":row["metrics"].append(dict(row["metrics"][0]))
    elif fault=="missing_rule":cfg["bindings"].pop()
    elif fault=="extra_source":g=replace(g,pairs=g.pairs+(("https://example.com/other","a"*64),))
    elif fault=="context":cfg["bindings"][0]["context"][0][1]="Different issuer"
    elif fault=="changed_bytes":content+=b" "
    elif fault=="wrong_alias":cfg["bindings"][0]["money_normalization"]["candidate_axes"][2]="FY25"
    elif fault=="candidate_permission":row["source_permission"]="approved"
    g=replace(g,digest=inv.canonical_digest(row))
    try:
        result=compiler.compile_batch([g],{g.digest:(row,BLOB)},cfg,lambda *_:content)
    except ver.ReviewHold:
        return
    assert not result["legacy_review_proposals"]


@pytest.mark.parametrize("fault",["legacy_prose","malformed_period","target","unknown_gap","orphan_group",
                                  "unused_source","source_rights","unknown_context_group","certified","wrong_subject",
                                  "noncanonical_number","wrong_scope","context_permission"])
def test_authoring_lint_holds_bad_links_without_changing_research(fault):
    g,row,content,cfg,manifest,ctx,mission=clean("government")
    if fault=="legacy_prose":row["observation"]="Unseparated legacy claim"
    elif fault=="malformed_period":row["metrics"][0]["period"]="FY25"
    elif fault=="target":row["metrics"][0]["basis"]="forecast target"
    elif fault=="unknown_gap":ctx["group_links"][0]["requirement_ids"]=["other"]
    elif fault=="orphan_group":ctx["group_links"]=[]
    elif fault=="unused_source":manifest["sources"].append(dict(source_id="N",url="https://example.com/x",sha256="a"*64))
    elif fault=="source_rights":manifest["sources"][0]["rights"]="approved"
    elif fault=="unknown_context_group":ctx["context_items"][0]["group_ids"]=["not-known"]
    elif fault=="certified":mission["certified"]=True
    elif fault=="wrong_subject":row["enterprise"]="Other company"
    elif fault=="noncanonical_number":row["metrics"][0]["value"]="1.2e1"
    elif fault=="wrong_scope":row["metrics"][1]["scope"]="Subsidiary"
    elif fault=="context_permission":ctx["context_items"][0]["policy_id"]="owner"
    before=deepcopy((row,manifest,ctx,mission))
    with pytest.raises(handoff.HandoffError):
        handoff.validate({"records":[row]},manifest,ctx,mission,today=TODAY)
    assert before==(row,manifest,ctx,mission)


def test_maintenance_revalidation_is_never_a_new_append_candidate():
    g,row,content,cfg,manifest,ctx,mission=clean("aviation","monetary")
    mission["mode"]="maintenance";row["novelty"]="revalidation_candidate"
    result=handoff.validate({"records":[row]},manifest,ctx,mission,today=TODAY)
    groups,errors=inv.inventory({g.path:{"records":[row]},
        g.path.replace("-observations.json","-source-manifest.json"):manifest})
    assert not errors and groups[0].lane=="refresh_review"
    assert result["mode"]=="maintenance" and not result["verified_gap_closure"]
    report=reviewer.run(groups,{groups[0].digest:(row,BLOB)},cfg,checkpoint=CHECKPOINT,
                        read_original=lambda *_:pytest.fail("refresh did not go to original append verification"))
    assert report["outcomes"]=={"held_or_revalidation":1}


def test_qualitative_only_research_is_preserved_not_counted_as_factual_admission():
    g,row,content,cfg,manifest,ctx,mission=clean("technology")
    ctx["group_links"]=[]
    item=ctx["context_items"][0]
    item.update(kind="fact_requiring_other_route",group_ids=[],source_refs=row["source_refs"],
                text="Relationship and mechanism.\nRequires independent model review.")
    result=handoff.validate({"records":[]},manifest,ctx,mission,today=TODAY)
    assert result["candidate_factual_groups"]==0 and result["linked_context_items"]==1
    assert result["planned_requirements_without_candidate"]==["economics","operations"]
    assert not result["production_authority"]


@pytest.mark.real_security_boundary
@pytest.mark.parametrize("sector",inv.SECTORS)
def test_new_clean_record_source_operation_owner_activation_append_and_replay(isolated,bundle,keyless,sector):
    """Actual protected owner in isolated storage, never production."""
    original,token,record=keyless
    current=original["review"]
    g,row,content,cfg,manifest,ctx,mission=clean(sector,scope=current["scope"],
        policy=current["policy_id"],url=record["url"])
    lifecycle=source_lifecycle.lifecycle_path()
    state=json.loads(lifecycle.read_text())
    url,digest=g.pairs[0]
    state["revisions"]=[r for r in state["revisions"] if r["url"]!=url]+[
        dict(url=url,sha256=digest,lifecycle="current")]
    atomic_write_json(lifecycle,state)
    record["integration_factual_operations"]["original_sha256"]=digest
    structured_authority(record)
    before=snapshot()
    def signed(packet):
        assert packet["review"]["group_sha256"]==g.digest
        packet["attestation"]=token(packet)
        return control.submit(raw(packet))
    compiled=compiler.compile_batch([g],{g.digest:(row,BLOB)},cfg,lambda *_:content)
    assert compiled["outcomes"]=={"independently_verified_proposal":1}
    cfg=cfg|dict(schema=reviewer.LEGACY_SCHEMA,legacy_reviews=compiled["legacy_review_proposals"])
    args=dict(checkpoint=CHECKPOINT,read_original=lambda *_:content,submit_reviewed=signed)
    # Existing separate monetary and structured grants do not grant the
    # combined lane; no weakened Source authority.
    out=reviewer.run([g],{g.digest:(row,BLOB)},cfg,mode="proposal",**args)
    assert out["outcomes"]=={"hold_or_denied":1} and snapshot()==before
    mixed_authority(record)
    out=reviewer.run([g],{g.digest:(row,BLOB)},cfg,mode="proposal",**args)
    assert out["outcomes"]=={"awaiting_owner_activation":1} and snapshot()==before
    action(isolated,bundle,"activate")
    out=reviewer.run([g],{g.digest:(row,BLOB)},cfg,mode="deliver",**args)
    assert out["outcomes"]=={"promoted":1}
    after=snapshot()
    out=reviewer.run([g],{g.digest:(row,BLOB)},cfg,mode="deliver",**args)
    assert out["outcomes"]=={"replayed":1} and snapshot()==after


def test_six_sector_fair_batch_shared_original_cache_and_bounded_review():
    cases=[clean(s,"monetary") for s in inv.SECTORS]
    cfg=dict(schema=reviewer.SCHEMA,policies=[],bindings=[])
    gs=[];rs={};originals={};calls=[]
    for g,row,content,conf,*_ in cases:
        gs.append(g);rs[g.digest]=(row,BLOB);originals[g.pairs[0]]=content
        cfg["policies"].extend(conf["policies"]);cfg["bindings"].extend(conf["bindings"])
    def read(u,h):
        calls.append((u,h));return originals[u,h]
    out=compiler.compile_batch(gs,rs,cfg,read,budget=6)
    assert out["outcomes"]=={"independently_verified_proposal":6}
    assert list(out["sectors"])==list(inv.SECTORS)
    assert out["original_revisions_read"]==1 and len(calls)==1  # exact common synthetic original
    assert [p["group_id"] for p in out["legacy_review_proposals"]]==[g.id for g in gs]
    out=compiler.compile_batch(gs,rs,cfg,read,budget=3)
    assert out["outcomes"]=={"independently_verified_proposal":3,"deferred_cycle_capacity":3}
    out=compiler.compile_batch([gs[0],gs[0]],rs,cfg,read)
    assert out["outcomes"]=={"duplicate_group_hold":2} and out["original_revisions_read"]==0


def test_preexisting_independent_proof_unchanged_and_public_only_catalogue():
    g,row,content,cfg,*_=clean("banking","monetary")
    public=deepcopy(cfg)
    public["schema"]=reviewer.PUBLIC_SCHEMA
    public["legacy_reviews"]=[]
    public["policies"][0].pop("scope");public["policies"][0].pop("policy_id")
    before=deepcopy(public)
    out=compiler.compile_batch([g],{g.digest:(row,BLOB)},public,lambda *_:content)
    assert out["outcomes"]=={"independently_verified_proposal":1}
    assert public==before
    public["legacy_reviews"]=out["legacy_review_proposals"]
    out=compiler.compile_batch([g],{g.digest:(row,BLOB)},public,lambda *_:pytest.fail("already reviewed"))
    assert out["outcomes"]=={"existing_independent_proof_unchanged":1} and not out["legacy_review_proposals"]
