"""New finite operational vocabulary and complete mixed-group review, isolated."""
from copy import deepcopy
from dataclasses import replace
from decimal import Decimal
from hashlib import sha256
import json
import pytest
from cios.applications.flora.memory import structured_facts as v
from tools.research import (groe_factory_inventory as inv, groe_factory_normalise as normalise,
    groe_factory_reviewer as reviewer, groe_factory_verify as ver)
from tests.test_groe_li6_factory_delivery import CHECKPOINT,BLOB
from tests.test_groe_li8_factory_normalise import rich_example

EXAMPLES={
    "banking":("regulatory_reporting_interval","months","month","1","stated regulatory requirement; current direction"),
    "aviation":("operational_availability_rate","percent","%","98.8","reported actual; denominator: scheduled operating hours"),
    "government":("call_answer_rate","percent","%","88.9","reported actual; denominator: answered eligible calls population"),
    "energy":("system_incentive_adjustment","MWh","MWh","-12.1","reported actual"),
    "technology":("workforce_fte","FTE","full-time equivalents","12.5","reported period average"),
    "telecommunications":("network_connections","connections","connections","245","reported active lines"),
}


def proof_for(g,row,bindings):
    dk=normalise.docket(g,row,BLOB)
    assert len(dk.measures)==len(bindings)
    atoms=list(range(len(bindings)))
    coverage=[]
    for f in dk.fields:
        if f.role in ("routing","source_dependency"):disp="no_additional_claim";indices=[]
        elif f.role=="measurement":disp="all_measures";indices=atoms
        else:disp="fully_represented";indices=atoms
        coverage.append(dict(field=f.name,sha256=f.digest,disposition=disp,atoms=indices))
    return dict(group_sha256=g.digest,group_id=g.id,review_ref=bindings[0]["review_ref"],
        coverage=dict(docket_sha256=dk.digest,fields=coverage),
        measures=[dict(value_pointer=list(m.pointer),raw_axes=[ver.pointer(row,a) for a in m.axes],
            binding={k:b[k] for k in ("field","scope","period","basis","unit","url","sha256")})
            for m,b in zip(dk.measures,bindings)])


def example(sector):
    g,row,p,original,cfg=rich_example(sector)
    field,unit,alias,value,basis=EXAMPLES[sector]
    source=json.loads(original)
    source.update(unit=alias,measure="Published "+field.replace("_"," "),value=value,
                  period="Year ended 31 Dec 2025",scope="Consolidated group",basis="Published report basis")
    content=json.dumps(source).encode();digest=sha256(content).hexdigest()
    m=row["metrics"][0]
    m.update(name=source["measure"],value=value,unit=alias,period="FY25",basis="raw reported basis",source_revision_sha256=digest)
    row["scope"]="group";row["observation"]=f"Example plc reported {field} {value} {unit}."
    row["limitations"]=f"Independent test of {basis}.";row["presentation"]["explanatory_wording"]=row["observation"]
    g=replace(g,digest=inv.canonical_digest(row),pairs=((g.pairs[0][0],digest),))
    b=cfg["bindings"][0]
    b.update(field=field,unit=unit,basis=basis,label=source["measure"],selector=["value"],sha256=digest,
        context=[[[k],source[k]] for k in ("issuer","measure","scope","period","basis","unit")])
    dk=normalise.docket(g,row,BLOB);raw_axes=[ver.pointer(row,x) for x in dk.measures[0].axes]
    b["structured_normalization"]=dict(candidate_axes=raw_axes,source_axes=[source[k] for k in ("issuer","measure","scope","period","basis","unit")])
    cfg["policies"][0].update(lane="structured",allowed_axes=[[b["scope"],field,basis,"actual",unit]],proposal_group=g.digest)
    cfg["legacy_reviews"]=[proof_for(g,row,[b])]
    return g,row,content,cfg


@pytest.mark.parametrize("sector",inv.SECTORS)
def test_six_sector_structured_original_review(sector):
    g,row,c,cfg=example(sector)
    result=reviewer.run([g],{g.digest:(row,BLOB)},cfg,checkpoint=CHECKPOINT,read_original=lambda *_:c)
    assert result["outcomes"]=={"verified_unsigned":1}
    assert result["sectors"][sector]=={"verified_unsigned":1}


@pytest.mark.parametrize("predicate,value,basis",[
    ("call_answer_rate","100.01","reported actual; denominator: calls"),
    ("call_answer_rate","0.889","reported actual"),
    ("workforce_fte","-1","reported actual"),
    ("public_bodies_overseen","1.2","reported actual"),
    ("regulatory_reporting_interval","1","actual report delivery"),
    ("assessment_pass_mark","80","stated regulatory requirement; mark"),
])
def test_invalid_value_or_context_fails(predicate,value,basis):
    with pytest.raises(ValueError):v.validate_value(predicate,value,basis)


def test_fte_does_not_become_people_and_rate_does_not_become_percentage_points():
    for sector,unit in (("technology","people"),("government","percentage points")):
        g,row,c,cfg=example(sector)
        cfg["bindings"][0]["structured_normalization"]["source_axes"][-1]=unit
        cfg["bindings"][0]["context"][-1][1]=unit
        with pytest.raises(ver.ReviewHold):reviewer.legacy_catalogue(cfg)


def test_regulatory_and_duration_encodings_are_exact():
    g,row,c,cfg=example("banking")
    p,b,l=reviewer.legacy_catalogue(cfg);rule=reviewer.legacy_plan_for(g,row,BLOB,l[g.digest],p,b).semantics.rules[0]
    mod=replace(rule.structured,source_axes=rule.structured.source_axes[:5]+("monthly",),source_encoding="monthly_interval")
    ctx=rule.context[:-1]+((("unit",),"monthly"),)
    rule=replace(rule,structured=mod,context=ctx)
    assert ver.original_amount("monthly",rule)==Decimal(1)
    with pytest.raises(ver.ReviewHold):ver.original_amount("quarterly",rule)
    g,row,c,cfg=example("government")
    p,b,l=reviewer.legacy_catalogue(cfg);r=reviewer.legacy_plan_for(g,row,BLOB,l[g.digest],p,b).semantics.rules[0]
    mod=replace(r.structured,candidate_axes=r.structured.candidate_axes[:4]+("seconds",),
        source_axes=r.structured.source_axes[:5]+("minutes",),source_encoding="duration_minutes_seconds")
    r=replace(r,field="average_call_answer_wait",unit="seconds",basis="reported actual",
              structured=mod,context=r.context[:-1]+((("unit",),"minutes"),(("seconds",),"seconds")))
    assert ver.original_amount("5 minutes 36 seconds",r)==Decimal(336)
    with pytest.raises(ver.ReviewHold):ver.original_amount("5 minutes 72 seconds",r)


def test_mixed_group_all_originals_verified_but_no_joint_owner_authority():
    g,row,c,cfg=example("government");b=cfg["bindings"][0]
    orig=json.loads(c)
    orig.update(money={"value":"12","unit":"GBP million","measure":"Revenue","scope":"Example Group",
                       "period":"2025-01-01/2025-12-31","basis":"statutory","issuer":"Example plc"})
    raw=json.dumps(orig).encode();digest=sha256(raw).hexdigest()
    row["metrics"][0]["source_revision_sha256"]=digest
    row["metrics"].append(dict(name="Revenue",scope="Example Group",period="2025-01-01/2025-12-31",
                               unit="GBP million",basis="statutory",value=12,source_id="S",source_revision_sha256=digest))
    row["observation"]+=" Example plc reported revenue GBP 12 million."
    row["presentation"]["explanatory_wording"]=row["observation"]
    g=replace(g,digest=inv.canonical_digest(row),pairs=((g.pairs[0][0],digest),))
    b["sha256"]=digest
    money={k:v for k,v in b.items() if k!="structured_normalization"}
    money.update(field="revenue",scope="Example Group",period="2025-01-01/2025-12-31",basis="statutory",
        unit="GBP million",label="Revenue",selector=["money","value"],
        context=[[["money",k],orig["money"][k]] for k in ("issuer","scope","period","basis","unit")])
    cfg["bindings"].append(money)
    cfg["policies"][0]["proposal_group"]=g.digest
    cfg["policies"].append(cfg["policies"][0]|{"lane":"monetary","policy_id":"separate-policy",
        "allowed_axes":[["Example Group","revenue","statutory","actual","GBP"]]})
    cfg["legacy_reviews"]=[proof_for(g,row,cfg["bindings"])]
    p,b,l=reviewer.legacy_catalogue(cfg)
    result=reviewer.mixed_review_preflight(g,row,BLOB,l[g.digest],p,b,lambda *_:raw)
    assert result["matched_fields"]==2 and result["canonical_mutations"]==0
    assert set(result["required_canonical_uses"])=={"processing","numerical_reuse","structured_factual_reuse","canonical_factual_retention"}
    assert reviewer.run([g],{g.digest:(row,BLOB)},cfg,checkpoint=CHECKPOINT,read_original=lambda *_:raw)["outcomes"]=={"no_independent_semantic_plan":1}
    with pytest.raises(ver.ReviewHold):reviewer.mixed_review_preflight(g,row,BLOB,l[g.digest],p,b,lambda *_:raw+b" ")
    p.pop(("government",g.subject,"monetary"))
    with pytest.raises(ver.ReviewHold):reviewer.mixed_review_preflight(g,row,BLOB,l[g.digest],p,b,lambda *_:raw)
