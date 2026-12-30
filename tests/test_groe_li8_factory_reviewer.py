"""Independently configured multi-sector reviewer; all test authority synthetic."""
from copy import deepcopy
from dataclasses import replace
from hashlib import sha256
import json

import pytest
from tools.research import groe_factory_reviewer as reviewer, groe_factory_inventory as inv, groe_factory_verify as ver
from cios.applications.flora import integration_control as control
from cios.applications.flora.memory import structured_facts as vocabulary
from cios.applications.flora.research_intelligence import source_lifecycle
from cios.applications.flora.storage import atomic_write_json
from tests.test_groe_li6_factory_delivery import example, CHECKPOINT, BLOB
from tests.test_groe_li6_keyless import keyless, bundle, isolated, authority, provider
from tests.test_groe_li6_control import action, raw, snapshot


def catalogued(g,p,*,lane="monetary"):
    policy=dict(sector=g.sector,subject=g.subject,scope=p.scope,policy_id=p.policy_id,
        allowed_axes=[list(a) for a in p.allowed_axes],max_atoms=p.max_atoms,confidence=p.confidence,
        valid_until=p.valid_until,version=vocabulary.POLICY,lane=lane,max_groups_per_cycle=2,
        proposal_group=g.digest)
    bindings=[]
    for r,s in zip(p.semantics.rules,p.sources):
        bindings.append(dict(sector=g.sector,subject=g.subject,field=r.field,scope=r.scope,period=r.period,
            basis=r.basis,unit=r.unit,kind=r.kind,url=r.source[0],sha256=r.source[1],format=r.format,
            selector=list(r.selector),context=[[list(sel),expected] for sel,expected in r.context],
            publisher=s.publisher,published=s.published,retrieved=s.retrieved,locator=s.locator,label=s.label,
            review_ref=p.semantics.semantic_review_ref))
    return policy,bindings


def scenario():
    entries=[example(s) for s in inv.SECTORS]
    config=dict(schema=reviewer.SCHEMA,policies=[],bindings=[])
    for g,row,p,c in entries:
        policy,bindings=catalogued(g,p)
        config["policies"].append(policy);config["bindings"].extend(bindings)
    return entries,config


def test_six_sector_catalogue_and_dry_and_confirmed_cycle():
    entries,config=scenario()
    groups=[g for g,r,p,c in entries];rows={g.digest:(r,BLOB) for g,r,p,c in entries}
    originals={p.sources[0].pair:c for g,r,p,c in entries}
    read=lambda u,h:originals[u,h]
    def never(_):raise AssertionError("dry must not submit")
    dry=reviewer.run(groups,rows,config,checkpoint=CHECKPOINT,read_original=read,submit_reviewed=never)
    assert dry["outcomes"]=={"verified_unsigned":6}
    seen=[]
    def submit(packet):
        seen.append(packet["review"]["group_id"])
        return dict(status="promoted",promoted_groups=1,canonical_mutations=2)
    out=reviewer.run(groups,rows,config,checkpoint=CHECKPOINT,read_original=read,mode="deliver",submit_reviewed=submit)
    assert seen==["factory-"+s for s in inv.SECTORS]
    assert out["outcomes"]=={"promoted":6}
    assert all(s=={"promoted":1} for s in out["sectors"].values())


def test_no_partial_or_caller_authority_and_original_hash_required():
    g,r,p,c=example("banking");policy,bindings=catalogued(g,p)
    config=dict(schema=reviewer.SCHEMA,policies=[policy],bindings=bindings)
    for key,value in (("observation","extra unverified claim"),("source_decision","granted"),("scope",p.scope)):
        r2=deepcopy(r);r2[key]=value;g2=replace(g,digest=inv.canonical_digest(r2))
        report=reviewer.run([g2],{g2.digest:(r2,BLOB)},config,checkpoint=CHECKPOINT,read_original=lambda *_:c)
        assert report["outcomes"]=={"no_independent_semantic_plan":1}
    r2=deepcopy(r);r2["metrics"].append(dict(r2["metrics"][0],metric="unreviewed"))
    g2=replace(g,digest=inv.canonical_digest(r2))
    assert reviewer.run([g2],{g2.digest:(r2,BLOB)},config,checkpoint=CHECKPOINT,
                        read_original=lambda *_:c)["outcomes"]=={"no_independent_semantic_plan":1}
    assert reviewer.run([g],{g.digest:(r,BLOB)},config,checkpoint=CHECKPOINT,
                        read_original=lambda *_:c+b" ")["outcomes"]=={"independent_review_hold":1}
    config["bindings"].append(deepcopy(bindings[0]))
    with pytest.raises(ver.ReviewHold):reviewer.catalogue(config)


@pytest.mark.parametrize("url",["http://www.gov.uk/a","https://127.0.0.1/a","https://www.gov.uk@internal.example/a","https://www.gov.uk:443/a",
                              "https://www.gov.uk/a#fragment","https://www.gov.uk/a\n"])
def test_original_url_restricted(url):
    with pytest.raises(ver.ReviewHold):reviewer._url(url)


def test_original_private_resolution_denied(monkeypatch):
    monkeypatch.setattr(reviewer.socket,"getaddrinfo",lambda *_a,**_k:[(None,None,None,None,("127.0.0.1",443))])
    pair=("https://www.gov.uk/a","a"*64)
    with pytest.raises(ver.ReviewHold):reviewer._original(*pair,{pair})
    with pytest.raises(ver.ReviewHold):reviewer._original(*pair,set())


@pytest.mark.real_security_boundary
def test_generic_v2_proposal_and_real_signed_first_promotion(isolated,bundle,keyless):
    original,token,record=keyless
    current=original["review"]
    g,r,p,c=example("technology",scope=current["scope"],policy=current["policy_id"],url=record["url"])
    policy,bindings=catalogued(g,p)
    config=dict(schema=reviewer.SCHEMA,policies=[policy],bindings=bindings)
    lifecycle=source_lifecycle.lifecycle_path()
    state=json.loads(lifecycle.read_text());url,digest=p.sources[0].pair
    state["revisions"]=[x for x in state["revisions"] if x["url"]!=url]+[dict(url=url,sha256=digest,lifecycle="current")]
    atomic_write_json(lifecycle,state)
    record["integration_factual_operations"]["original_sha256"]=digest
    def signed(packet):
        packet["attestation"]=token(packet)
        return control.submit(raw(packet))
    args=dict(checkpoint=CHECKPOINT,read_original=lambda *_:c,submit_reviewed=signed)
    before=snapshot()
    held=reviewer.run([g],{g.digest:(r,BLOB)},config,mode="proposal",**args)
    assert held["outcomes"]=={"awaiting_owner_activation":1} and snapshot()==before
    action(isolated,bundle,"activate")
    first=reviewer.run([g],{g.digest:(r,BLOB)},config,mode="deliver",**args)
    assert first["outcomes"]=={"promoted":1}
    after=snapshot()
    again=reviewer.run([g],{g.digest:(r,BLOB)},config,mode="deliver",**args)
    assert again["outcomes"]=={"replayed":1} and snapshot()==after


def test_bounded_original_review_and_next_window():
    entries,config=scenario()
    groups=[g for g,r,p,c in entries];rows={g.digest:(r,BLOB) for g,r,p,c in entries}
    calls=[]
    def fail(*pair):
        calls.append(pair)
        raise OSError("original unavailable")
    for window,expected in ((0,2),(1,4),(2,6)):
        result=reviewer.run(groups,rows,config,checkpoint=CHECKPOINT,mode="deliver",budget=2,window=window,
                            read_original=fail,submit_reviewed=lambda _:pytest.fail("not verified"))
        assert len(calls)==expected
        assert result["outcomes"]=={"independent_review_hold":2,"deferred_cycle_capacity":4}
        assert result["attempted"]==0


def test_structured_catalogue_exact_original():
    g,row,p,c=example("aviation")
    row["metrics"][0].update(metric="aircraft_fleet",unit="aircraft")
    original=json.loads(c);original["unit"]="aircraft";original["aircraft_fleet"]=original.pop("revenue")
    content=json.dumps(original).encode()
    pair=(p.sources[0].pair[0],sha256(content).hexdigest())
    g=replace(g,digest=inv.canonical_digest(row),pairs=(pair,))
    old=p.semantics.rules[0]
    rule=replace(old,field="aircraft_fleet",unit="aircraft",source=pair,selector=("aircraft_fleet",),
                 context=tuple((sel,"aircraft" if sel==("unit",) else val) for sel,val in old.context))
    p=replace(p,semantics=replace(p.semantics,group_digest=g.digest,rules=(rule,)),
              sources=(replace(p.sources[0],pair=pair,label="Fleet"),),
              allowed_axes=((rule.scope,rule.field,rule.basis,"actual",rule.unit),))
    policy,bindings=catalogued(g,p,lane="structured")
    config=dict(schema=reviewer.SCHEMA,policies=[policy],bindings=bindings)
    dry=reviewer.run([g],{g.digest:(row,BLOB)},config,checkpoint=CHECKPOINT,read_original=lambda *_:content)
    assert dry["outcomes"]=={"verified_unsigned":1}
