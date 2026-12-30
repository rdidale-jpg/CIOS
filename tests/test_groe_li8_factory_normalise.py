"""Lossless real backlog routing and closed independently reviewed rich groups."""
from collections import Counter
from copy import deepcopy
from dataclasses import replace
import json
import pytest

from tools.research import groe_factory_normalise as normalise, groe_factory_reviewer as reviewer
from tools.research import groe_factory_inventory as inv, groe_factory_verify as ver, groe_factory_delivery as factory
from tests.test_groe_li8_factory_reviewer import catalogued
from tests.test_groe_li6_factory_delivery import example, CHECKPOINT, BLOB
from tests.test_groe_li6_keyless import keyless, bundle, isolated, authority, provider
from tests.test_groe_li6_control import action, raw, snapshot
from cios.applications.flora import integration_control as control
from cios.applications.flora.research_intelligence import source_lifecycle
from cios.applications.flora.storage import atomic_write_json


def rich_example(sector,**kwargs):
    g,row,p,c=example(sector,**kwargs)
    # Representative current legacy shape: named metric, exact original
    # locator, group-level scope, qualified narrative, no candidate authority.
    m=row["metrics"][0]
    m["name"]=m.pop("metric").title()
    m["source_id"]="S";m["source_revision_sha256"]=p.sources[0].pair[1]
    m["locator"]="Revenue";m["metric_disposition"]="new_candidate"
    row["scope"]=m.pop("scope")
    row["observation"]="Example plc reported revenue of 12 GBP million."
    row["limitations"]="Statutory Example Group; year ended 31 December 2025."
    row["presentation"]={"explanatory_wording":row["observation"]}
    row["source_status"]="candidate_not_admitted"
    g=replace(g,digest=inv.canonical_digest(row))
    p=replace(p,semantics=replace(p.semantics,group_digest=g.digest))
    policy,bindings=catalogued(g,p)
    d=normalise.docket(g,row,BLOB)
    coverage=[]
    for f in d.fields:
        if f.role in ("routing","source_dependency"):
            disp="no_additional_claim";atoms=[]
        elif f.role=="measurement":
            disp="all_measures";atoms=[0]
        else:
            disp="fully_represented";atoms=[0]
        coverage.append(dict(field=f.name,sha256=f.digest,disposition=disp,atoms=atoms))
    b=bindings[0]
    proof=dict(group_sha256=g.digest,group_id=g.id,review_ref=b["review_ref"],
        coverage=dict(docket_sha256=d.digest,fields=coverage),
        measures=[dict(value_pointer=["metrics",0,"value"],
                       raw_axes=[ver.pointer(row,path) for path in d.measures[0].axes],
                       binding={k:b[k] for k in ("field","scope","period","basis","unit","url","sha256")})])
    config=dict(schema=reviewer.LEGACY_SCHEMA,policies=[policy],bindings=bindings,legacy_reviews=[proof])
    return g,row,p,c,config


def test_all_sectors_independently_reviewed_legacy_group():
    entries=[rich_example(s) for s in inv.SECTORS]
    config=dict(schema=reviewer.LEGACY_SCHEMA,policies=[],bindings=[],legacy_reviews=[])
    groups=[];rows={};originals={}
    for g,row,p,c,cfg in entries:
        groups.append(g);rows[g.digest]=(row,BLOB); originals[p.sources[0].pair]=c
        for key in ("policies","bindings","legacy_reviews"):config[key].extend(cfg[key])
    pre={g.digest:inv.canonical_digest(row) for g,row,p,c,cfg in entries}
    result=reviewer.run(groups,rows,config,checkpoint=CHECKPOINT,read_original=lambda u,h:originals[u,h])
    assert result["outcomes"]=={"verified_unsigned":6}
    assert all(x=={"verified_unsigned":1} for x in result["sectors"].values())
    assert pre=={g.digest:inv.canonical_digest(row) for g,row,p,c,cfg in entries}


@pytest.mark.parametrize("tamper",["missing_narrative","false_metadata","bad_digest","unverified_alias","extra_claim","wrong_source","wrong_coverage","alternate_measurement"])
def test_legacy_review_fails_closed(tamper):
    g,row,p,c,cfg=rich_example("banking")
    proof=cfg["legacy_reviews"][0]
    if tamper=="missing_narrative":
        proof["coverage"]["fields"]=[f for f in proof["coverage"]["fields"] if f["field"]!="observation"]
    elif tamper=="false_metadata":
        next(f for f in proof["coverage"]["fields"] if f["field"]=="observation").update(disposition="no_additional_claim",atoms=[])
    elif tamper=="bad_digest":proof["coverage"]["docket_sha256"]="a"*64
    elif tamper=="unverified_alias":proof["measures"][0]["raw_axes"][0]="Injected label"
    elif tamper=="wrong_source":proof["measures"][0]["binding"]["sha256"]="a"*64
    elif tamper=="wrong_coverage":next(f for f in proof["coverage"]["fields"] if f["field"]=="metrics")["atoms"]=[]
    else:
        if tamper=="extra_claim":row["metrics"][0]["prior_period_value"]=11
        else:row["number_unit_basis"]="Unreviewed extra free text claim"
        g=replace(g,digest=inv.canonical_digest(row));proof["group_sha256"]=g.digest
        # Even a refreshed exact docket and apparent complete coverage must
        # not make an unsupported additional measure disappear.
        docket=normalise.docket(g,row,BLOB)
        proof["coverage"]["docket_sha256"]=docket.digest
        if tamper=="extra_claim":
            next(f for f in proof["coverage"]["fields"] if f["field"]=="metrics")["sha256"]=inv.canonical_digest(row["metrics"])
        else:
            proof["coverage"]["fields"].append(dict(field="number_unit_basis",sha256=inv.canonical_digest(row["number_unit_basis"]),
                                                    disposition="fully_represented",atoms=[0]))
    report=reviewer.run([g],{g.digest:(row,BLOB)},cfg,checkpoint=CHECKPOINT,read_original=lambda *_:c)
    assert report["outcomes"]=={"no_independent_semantic_plan":1}


def test_rich_original_required_and_closed_v1_does_not_accept():
    g,row,p,c,cfg=rich_example("aviation")
    result=reviewer.run([g],{g.digest:(row,BLOB)},cfg,checkpoint=CHECKPOINT,read_original=lambda *_:c+b" ")
    assert result["outcomes"]=={"independent_review_hold":1}
    del cfg["legacy_reviews"];cfg["schema"]=reviewer.SCHEMA
    assert reviewer.run([g],{g.digest:(row,BLOB)},cfg,checkpoint=CHECKPOINT,read_original=lambda *_:c)["outcomes"]=={"no_independent_semantic_plan":1}


@pytest.mark.real_security_boundary
def test_legacy_complete_original_real_signed_policy(isolated,bundle,keyless):
    original,token,record=keyless
    current=original["review"]
    g,row,p,c,cfg=rich_example("technology",scope=current["scope"],policy=current["policy_id"],url=record["url"])
    lifecycle=source_lifecycle.lifecycle_path()
    state=json.loads(lifecycle.read_text());url,digest=p.sources[0].pair
    state["revisions"]=[x for x in state["revisions"] if x["url"]!=url]+[dict(url=url,sha256=digest,lifecycle="current")]
    atomic_write_json(lifecycle,state);record["integration_factual_operations"]["original_sha256"]=digest
    def signed(packet):
        assert packet["review"]["group_sha256"]==g.digest and packet["review"]["research_blob"]==BLOB
        packet["attestation"]=token(packet);return control.submit(raw(packet))
    args=dict(checkpoint=CHECKPOINT,read_original=lambda *_:c,submit_reviewed=signed)
    before=snapshot()
    assert reviewer.run([g],{g.digest:(row,BLOB)},cfg,mode="proposal",**args)["outcomes"]=={"awaiting_owner_activation":1}
    assert before==snapshot()
    action(isolated,bundle,"activate")
    assert reviewer.run([g],{g.digest:(row,BLOB)},cfg,mode="deliver",**args)["outcomes"]=={"promoted":1}
    after=snapshot()
    assert reviewer.run([g],{g.digest:(row,BLOB)},cfg,mode="deliver",**args)["outcomes"]=={"replayed":1}
    assert after==snapshot()


def test_actual_checkpoint_dockets_all_six_without_authority():
    # Preserve the historical exact checkpoint and its frozen observations.
    # Portfolio activation may advance its independently reviewed data pin.
    groups,rows=factory.load_cycle_checkpoint("187fbd9cd45ccec114af5f9e2c52cf483bbfdf79")
    result=normalise.inventory(groups,rows)
    assert result["counts"]["review_dockets"]==1888
    assert result["counts"]["measurement_positions"]==13250
    assert result["counts"]["exact_candidate_scalar"]==12213
    assert all(v["review_dockets"]>0 for v in result["sectors"].values())
    assert result["blockers"]["complete_narrative_review_required"]==1888
    assert result["promoted_groups"]==0
    # Rich review dockets identify original fields, not an altered candidate.
    for s in inv.SECTORS:
        g=next(g for g in groups if g.sector==s and g.digest in rows)
        row,blob=rows[g.digest];d=normalise.docket(g,row,blob)
        assert {f.name for f in d.fields}==set(row)
        assert all(f.digest==inv.canonical_digest(row[f.name]) for f in d.fields)
        assert d.group_digest==inv.canonical_digest(row)


def test_worklist_reuses_source_without_splitting_or_duplicate_admission():
    entries=[rich_example(s) for s in inv.SECTORS]
    groups=[g for g,r,p,c,cfg in entries];rows={g.digest:(r,BLOB) for g,r,p,c,cfg in entries}
    work,by_source=normalise.review_worklist(groups,rows)
    assert [w.group.sector for w in work]==list(inv.SECTORS)
    assert len(work)==6 and len(by_source)==1
    assert set(next(iter(by_source.values())))=={g.digest for g in groups}
    assert all(w.docket.group_digest==w.group.digest for w in work)
    report=normalise.inventory(groups,rows)
    assert report["counts"]["distinct_source_revision_pairs"]==1
    assert report["counts"]["group_source_dependencies"]==6
