"""Independent scale and semantic aliases, never researcher-selected conversions."""
from copy import deepcopy
from dataclasses import replace
from hashlib import sha256
from decimal import Decimal
import base64
import io
import json
import zipfile

import pytest
from tools.research import (groe_factory_delivery as delivery, groe_factory_inventory as inv,
    groe_factory_normalise as docket, groe_factory_reviewer as reviewer, groe_factory_verify as ver)
from tests.test_groe_li8_factory_normalise import rich_example
from tests.test_groe_li6_factory_delivery import CHECKPOINT, BLOB
from tests.test_groe_li6_keyless import keyless, bundle, isolated, authority, provider
from tests.test_groe_li6_control import action, raw, snapshot
from cios.applications.flora import integration_control as control
from cios.applications.flora.research_intelligence import source_lifecycle
from cios.applications.flora.storage import atomic_write_json


def scaled_example(sector, **kwargs):
    g,row,p,original,cfg=rich_example(sector,**kwargs)
    # Source declares thousands; original researcher used a base-unit figure.
    source=json.loads(original)
    source.update(unit="£000", revenue="12,125", measure="Revenue",
                  period="Year ended 31 Dec 2025", scope="Consolidated Group")
    content=json.dumps(source).encode()
    digest=sha256(content).hexdigest()
    m=row["metrics"][0]
    m.update(value=12125000,unit="GBP",period="FY25",source_revision_sha256=digest)
    row["scope"]="group";row["observation"]="Example plc reported revenue of GBP 12,125,000."
    row["presentation"]["explanatory_wording"]=row["observation"]
    g=replace(g,digest=inv.canonical_digest(row),pairs=((g.pairs[0][0],digest),))
    b=cfg["bindings"][0]
    b.update(sha256=digest,context=[[["issuer"],source["issuer"]],[["measure"],"Revenue"],
               [["scope"],"Consolidated Group"],[["period"],source["period"]],
               [["basis"],source["basis"]],[["unit"],source["unit"]]])
    dk=docket.docket(g,row,BLOB)
    raw_axes=[ver.pointer(row,x) for x in dk.measures[0].axes]
    b["money_normalization"]=dict(candidate_axes=raw_axes,
        source_axes=[source[k] for k in ("issuer","measure","scope","period","basis","unit")],source_sign="signed")
    proof=cfg["legacy_reviews"][0]
    proof.update(group_sha256=g.digest)
    proof["coverage"]["docket_sha256"]=dk.digest
    proof["measures"][0].update(raw_axes=raw_axes,binding={k:b[k] for k in
                                ("field","scope","period","basis","unit","url","sha256")})
    for f in proof["coverage"]["fields"]:
        f["sha256"]=inv.canonical_digest(row[f["field"]])
    cfg["policies"][0]["proposal_group"]=g.digest
    return g,row,content,cfg


def test_all_six_industries_normalized_without_submission_or_identity_changes():
    groups=[];rows={};cfg=dict(schema=reviewer.LEGACY_SCHEMA,policies=[],bindings=[],legacy_reviews=[]);originals={}
    for sector in inv.SECTORS:
        g,row,content,config=scaled_example(sector)
        groups.append(g);rows[g.digest]=(row,BLOB);originals[g.pairs[0]]=content
        for k in ("policies","bindings","legacy_reviews"):cfg[k].extend(config[k])
    def never(_):pytest.fail("dry review cannot submit")
    result=reviewer.run(groups,rows,cfg,checkpoint=CHECKPOINT,read_original=lambda u,h:originals[u,h],submit_reviewed=never)
    assert result["outcomes"]=={"verified_unsigned":6}
    assert all(x=={"verified_unsigned":1} for x in result["sectors"].values())
    assert all(inv.canonical_digest(rows[g.digest][0])==g.digest for g in groups)


def test_exact_transformed_archive_and_lineage():
    g,row,content,cfg=scaled_example("aviation")
    policies,bindings,legacy=reviewer.legacy_catalogue(cfg)
    plan=reviewer.legacy_plan_for(g,row,BLOB,legacy[g.digest],policies,bindings)
    packet=delivery.prepare(g,row,plan,lambda *_:content,checkpoint=CHECKPOINT,blob=BLOB)
    assert packet["review"]["group_sha256"]==g.digest and packet["review"]["research_blob"]==BLOB
    assert packet["offer"] is None and "attestation" not in packet
    with zipfile.ZipFile(io.BytesIO(base64.b64decode(packet["archive"]))) as z:
        e=json.loads(z.read("records/evidence.ndjson"))["payload"]
    assert e["reported_amount"]=="12.125"
    assert Decimal(e["normalised_amount"])==Decimal(12125000)
    assert e["currency"]=="GBP" and e["scope"]=="Example Group"
    assert e["period"]=="2025-01-01/2025-12-31"
    assert "source unit £000" in e["page_range"] and "candidate unit GBP" in e["page_range"]
    assert e["dot_lineage"]["source_revision"]==g.pairs[0][1]


@pytest.mark.parametrize("tamper",["currency","source_unit","source_value","raw_alias","source_context",
                                      "missing_prose","changed_original","no_legacy","bad_sign","extra_formula"])
def test_unsafe_or_incomplete_mapping_holds(tamper):
    g,row,content,cfg=scaled_example("banking")
    b=cfg["bindings"][0];m=b["money_normalization"];proof=cfg["legacy_reviews"][0]
    if tamper=="currency":m["candidate_axes"]=m["candidate_axes"][:4]+["USD"]
    elif tamper=="source_unit":m["source_axes"][-1]="GBP billion"
    elif tamper=="source_value":content=content.replace(b"12,125",b"12,126")
    elif tamper=="raw_alias":m["candidate_axes"][2]="FY24"
    elif tamper=="source_context":b["context"][3][1]="different period"
    elif tamper=="missing_prose":proof["coverage"]["fields"]=[f for f in proof["coverage"]["fields"] if f["field"]!="presentation"]
    elif tamper=="changed_original":content+=b" "
    elif tamper=="no_legacy":cfg["schema"]=reviewer.SCHEMA;del cfg["legacy_reviews"]
    elif tamper=="bad_sign":m["source_sign"]="credit_to_income_magnitude"
    else:m["formula"]="x * 1000"
    try:
        result=reviewer.run([g],{g.digest:(row,BLOB)},cfg,checkpoint=CHECKPOINT,
            read_original=lambda *_:content,submit_reviewed=lambda _:pytest.fail("not deliverable"))
    except ver.ReviewHold:
        return
    assert sum(result["outcomes"].values())==1
    assert "verified_unsigned" not in result["outcomes"]


def test_exact_sign_and_currency_are_not_general_absolute_value():
    g,row,content,cfg=scaled_example("energy")
    p,b,l=reviewer.legacy_catalogue(cfg)
    rule=reviewer.legacy_plan_for(g,row,BLOB,l[g.digest],p,b).semantics.rules[0]
    assert ver.original_amount("(12,125)",rule)==Decimal("-12.125")
    credit=replace(rule,field="operating_income",basis="statutory; income magnitude",
                   money=replace(rule.money,source_sign="credit_to_income_magnitude"))
    assert ver.original_amount("(12,125)",credit)==Decimal("12.125")
    for bad in ("12,125","(-12,125)","NaN","1e5"):
        with pytest.raises(ver.ReviewHold):ver.original_amount(bad,credit)
    with pytest.raises(ver.ReviewHold):ver.original_amount("(12,125)",replace(credit,field="operating_expense"))


def test_pdf_box_exact_full_word_not_nearest_cell():
    import fitz
    with fitz.open() as d:
        p=d.new_page(width=300,height=200)
        p.insert_text((30,60),"Revenue")
        p.insert_text((150,60),"12,125")
        p.insert_text((220,60),"13,125")
        content=d.tobytes()
    assert ver.source_select(content,"pdf",("box",1,1400,400,1900,700))=="12,125"
    for selector in (("box",1,1510,400,1900,700),("box",2,1400,400,1900,700),
                     ("box",1,1400,400,3010,700),("box",1,1400,700,1900,400)):
        with pytest.raises(ver.ReviewHold):ver.source_select(content,"pdf",selector)


@pytest.mark.real_security_boundary
def test_normalization_uses_existing_signed_policy_and_replay(isolated,bundle,keyless):
    original,token,record=keyless
    current=original["review"]
    g,row,content,cfg=scaled_example("technology",scope=current["scope"],policy=current["policy_id"],url=record["url"])
    lifecycle=source_lifecycle.lifecycle_path()
    state=json.loads(lifecycle.read_text());url,digest=g.pairs[0]
    state["revisions"]=[x for x in state["revisions"] if x["url"]!=url]+[dict(url=url,sha256=digest,lifecycle="current")]
    atomic_write_json(lifecycle,state)
    record["integration_factual_operations"]["original_sha256"]=digest
    def signed(packet):
        assert packet["review"]["group_sha256"]==g.digest
        packet["attestation"]=token(packet)
        return control.submit(raw(packet))
    args=dict(checkpoint=CHECKPOINT,read_original=lambda *_:content,submit_reviewed=signed)
    before=snapshot()
    assert reviewer.run([g],{g.digest:(row,BLOB)},cfg,mode="proposal",**args)["outcomes"]=={"awaiting_owner_activation":1}
    assert before==snapshot()
    action(isolated,bundle,"activate")
    assert reviewer.run([g],{g.digest:(row,BLOB)},cfg,mode="deliver",**args)["outcomes"]=={"promoted":1}
    after=snapshot()
    assert reviewer.run([g],{g.digest:(row,BLOB)},cfg,mode="deliver",**args)["outcomes"]=={"replayed":1}
    assert after==snapshot()


@pytest.mark.parametrize("currency,source_unit,candidate_unit,source_value,candidate_value,expected",[
    ("GBP","£000","GBPm","12,125","12.125","12.125"),
    ("GBP","£bn","GBP billion","0.012125","0.012125","12.125"),
    ("USD","US$000","USD bn","12,125","0.012125","12.125"),
    ("EUR","€m","EUR","12.125","12125000","12.125"),
    ("EUR","€bn","EUR thousand","0.012125","12125","12.125"),
])
def test_finite_monetary_scales(currency,source_unit,candidate_unit,source_value,candidate_value,expected):
    g,row,content,cfg=scaled_example("energy")
    p,b,l=reviewer.legacy_catalogue(cfg)
    rule=reviewer.legacy_plan_for(g,row,BLOB,l[g.digest],p,b).semantics.rules[0]
    row["metrics"][0]["value"]=candidate_value
    m=replace(rule.money,source_axes=rule.money.source_axes[:5]+(source_unit,),
              candidate_axes=rule.money.candidate_axes[:4]+(candidate_unit,))
    context=tuple((sel,source_unit if val=="£000" else val) for sel,val in rule.context)
    rule=replace(rule,unit=currency+" million",money=m,context=context)
    assert ver.original_amount(source_value,rule)==ver.candidate_amount(row,rule)==Decimal(expected)


@pytest.mark.parametrize("changed_field,changed_value",[("revenue","12,126"),("scope","Different Group"),("period","Year ended 31 Dec 2024")])
def test_matching_original_hash_does_not_excuse_value_or_context_disagreement(changed_field,changed_value):
    g,row,content,cfg=scaled_example("technology")
    p,b,l=reviewer.legacy_catalogue(cfg)
    rule=reviewer.legacy_plan_for(g,row,BLOB,l[g.digest],p,b).semantics.rules[0]
    changed=json.loads(content);changed[changed_field]=changed_value
    content=json.dumps(changed).encode()
    pair=(rule.source[0],sha256(content).hexdigest())
    g=replace(g,pairs=(pair,));rule=replace(rule,source=pair)
    plan=ver.Plan(g.digest,g.id,"review",(rule,),(rule.candidate_pointer,))
    with pytest.raises(ver.ReviewHold):ver.verify(g,row,plan,lambda *_:content)


def test_portfolio_worklist_routes_whole_groups_and_rejects_duplicate_or_wrong_sector():
    from tools.research import groe_portfolio_shape_audit as audit
    g,row,_,_=scaled_example("technology")
    item=dict(digest=g.digest,group_id=g.id,sector=g.sector,research_path=g.path,
              dependencies=len(g.pairs),all_dependencies_independently_exact_in_this_screen=True)
    worklist=dict(research_checkpoint=CHECKPOINT,queue=[item])
    result=audit.audit(worklist,[g],{g.digest:(row,BLOB)})
    assert result["total"]["whole_monetary_shape"]==1
    assert result["total"]["new_candidate_scale_supported"]==1
    assert result["promoted_groups"]==0 and result["production_authority"] is False
    for items in ([item,item],[item|{"sector":"banking"}]):
        with pytest.raises(ver.ReviewHold):audit.audit(worklist|{"queue":items},[g],{g.digest:(row,BLOB)})
