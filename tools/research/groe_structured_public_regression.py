"""Read-only operational/normative numeric QA on two exact public originals.

Do not promote these rich groups: direct reported, converted, derived and
normative claims are deliberately distinguished. No whole-group semantic
approval, Source authority, policy, submission or canonical write is issued.
"""
import argparse
from decimal import Decimal
from hashlib import sha256
import json
from pathlib import Path
import subprocess
from . import groe_factory_inventory as inv, groe_factory_verify as ver

ROOT=Path(__file__).resolve().parents[2]
CHECKPOINT="6501c3c816c7903c9454b0c6f9461ca965f1b1b5"
DWP_SHA="129acf333db1a90022d1b6528e89dc61b4d8402a0f5c8c4dbec35593b48fd817"
BANK_SHA="19320d02b7b7d07f08cae07985a090206dda3a220ef2f33a09057564e60d0f8c"
DIR=inv.ROOT
ENERGY_SHA="7007675219d5c42a94db8bfb94459670fa5645809867ea10b43308b058afb71d"
ENERGY=DIR+"2026-12-30-run-47-energy-certification-national-grid-observations.json"
DWP=DIR+"2026-12-28-run-16-government-depth-dwp-observations.json"
BANK=DIR+"2026-12-30-run-44-banking-certification-natwest-observations.json"


def row(path,group_id):
    blob=subprocess.check_output(["git","rev-parse",CHECKPOINT+":"+path],cwd=ROOT).decode().strip()
    document=json.loads(subprocess.check_output(["git","show",CHECKPOINT+":"+path],cwd=ROOT))
    matches=[r for k in inv.LISTS for r in document.get(k,[]) if inv.first(r,"id","group_id","observation_id")==group_id]
    ver.require(len(matches)==1)
    return matches[0],blob


def original(path,digest):
    with path.open("rb") as f:raw=f.read(ver.MAX_ORIGINAL+1)
    ver.require(0<len(raw)<=ver.MAX_ORIGINAL and sha256(raw).hexdigest()==digest)
    return raw


def box(page,x0,y0,x1,y1):return ("box",page,x0,y0,x1,y1)


def public_regression(dwp,bank,energy):
    d,db=row(DWP,"D16-DWP-16");b,bb=row(BANK,"R44-NWG-02")
    # Original group/measurement identities from the earlier exact backlog.
    w=json.loads((ROOT/"docs/flora-runtime/groe-autonomous-factory/commissioning-evidence-20261231/normalization-worklist.json").read_text())
    lookup={x["group_id"]:x["digest"] for x in w["worklist"]}
    ver.require(inv.canonical_digest(d)==lookup[d["id"]] and inv.canonical_digest(b)==lookup[b["id"]])
    p=76
    common=((box(p,2260,7950,3850,8130),"Department for Work and Pensions"),
            (box(p,620,1390,2210,1570),"including outsourced centres,"),
            (box(p,610,680,1320,910),"Telephony"))
    current=(box(p,2570,940,3050,1120),"2025-26")
    prior=(box(p,4260,2590,4740,2770),"2024-25")
    # Six literal figures and two exact duration conversions. Both prior
    # volumes in the candidate are arithmetic derivations, not printed cells.
    definitions={
        0:("incoming_calls","million calls",box(p,1780,1090,2030,1270),
           (box(p,1300,1090,1765,1270),"received"),current,(box(p,2040,1090,2720,1270),"million calls,"),"scalar"),
        2:("answered_calls","million calls",box(p,1340,1240,1590,1420),
           (box(p,2550,1240,3095,1420),"answered"),current,(box(p,1600,1240,2250,1420),"million calls"),"scalar"),
        4:("call_answer_rate","percent",box(p,1040,1610,1400,1800),
           (box(p,1550,1610,2685,1800),"calls were answered,"),current,(box(p,3040,2140,3670,2320),"percentage"),"scalar"),
        5:("call_answer_rate","percent",box(p,3150,1610,3510,1800),
           (box(p,1550,1610,2685,1800),"calls were answered,"),prior,(box(p,3040,2140,3670,2320),"percentage"),"scalar"),
        6:("average_call_answer_wait","seconds",box(p,2300,1910,3490,2100),
           (box(p,2430,1760,3790,1950),"average speed of answer"),current,(box(p,2400,1910,2855,2100),"minutes"),"duration_minutes_seconds"),
        7:("average_call_answer_wait","seconds",("two_boxes",p,4580,1760,5310,1950,610,1910,1070,2100),
           (box(p,2430,1760,3790,1950),"average speed of answer"),prior,(box(p,4680,1760,5140,1950),"minutes"),"duration_minutes_seconds"),
        8:("blocked_calls","million calls",box(p,760,2740,940,2920),
           (box(p,2450,2590,3180,2770),"blocked calls,"),current,(box(p,950,2740,1330,2920),"million"),"scalar"),
        9:("blocked_calls","million calls",box(p,3480,2590,3730,2770),
           (box(p,2450,2590,3180,2770),"blocked calls,"),prior,(box(p,3740,2590,4120,2770),"million"),"scalar"),
    }
    out=[]
    for i,(field,unit,sel,label,period,unit_context,encoding) in definitions.items():
        m=d["metrics"][i]
        # Source text "million calls," is exact with punctuation. Use the
        # separate printed unit and literal calls context, no inferred unit.
        if i==0:unit_context=(box(p,2040,1090,2420,1270),"million")
        ctx=(common[0],label,common[1],period,common[2],unit_context)
        if i in (0,8,9):ctx+=((box(p,1990,1240,2250,1420),"calls"),)
        if encoding=="duration_minutes_seconds":ctx+=((box(p,3030,1910,3490,2100),"seconds"),)
        for selector,expected in ctx:
            ver.require(ver.source_select(dwp,"pdf",selector)==expected)
        raw_axes=(m["name"],d["scope"],d["reporting_period"],m["basis"],m["unit"])
        basis="reported actual; denominator: calls in reported telephony population" if unit=="percent" else m["basis"]
        r=ver.Rule(field,d["enterprise"],d["scope"],period[1],basis,unit,"decimal",("public-exact",DWP_SHA),
            "pdf",sel,ctx,("metrics",i,"value"),structured=ver.StructuredNormalization(raw_axes,tuple(x[1] for x in ctx[:6]),encoding))
        value=ver.original_amount(ver.source_select(dwp,"pdf",sel),r)
        ver.require(value==ver.candidate_amount(d,r))
        out.append(dict(position=i,field=field,match=True,comparison=encoding))
    for i,base,delta,selector in (
        (1,"51.4","1.3",box(p,3510,1090,3695,1270)),
        (3,"45.7","2.7",box(p,4350,1390,4540,1570))):
        ver.require(ver.source_select(dwp,"pdf",selector)==delta)
        ver.require(Decimal(base)-Decimal(delta)==Decimal(str(d["metrics"][i]["value"])))
        out.append(dict(position=i,match=True,comparison="derived_from_rounded_reported_difference_not_direct_fact"))
    # Regulatory monthly cadence is a conditional stated obligation, not
    # actual completed monthly reporting or current oversight status.
    m=b["metrics"][0];p=7
    ctx=((box(p,1280,4770,1755,4960),"NatWest"),
         (box(p,2090,5270,2530,5460),"monthly"),
         (box(p,2030,4940,3040,5130),"CMA and NatWest"),
         (box(p,2940,3210,4120,3400),"Recommended Steps"),
         (box(p,1280,4770,2470,4960),"NatWest is directed to"),
         (box(p,2090,5270,2530,5460),"monthly"))
    for selector,expected in ctx:ver.require(ver.source_select(bank,"pdf",selector)==expected)
    axes=(m["name"],m["scope"],m["period"],m["basis"],m["unit"])
    r=ver.Rule("regulatory_reporting_interval",b["enterprise"],m["scope"],m["period"],
       "stated regulatory requirement; conditional implementation oversight", "months","decimal",("public-exact",BANK_SHA),
       "pdf",ctx[1][0],ctx,("metrics",0,"value"),structured=ver.StructuredNormalization(axes,tuple(x[1] for x in ctx),"monthly_interval"))
    ver.require(ver.original_amount(ver.source_select(bank,"pdf",r.selector),r)==ver.candidate_amount(b,r)==Decimal(1))
    # Real mixed fiscal/operating group. Exact publisher text and explicit
    # printed scale/qualifier reconciliation, not a joint admission proof.
    e,eb=row(ENERGY,"R47-NG-12")
    ver.require(inv.canonical_digest(e)==lookup[e["id"]])
    tokens=[
        (box(13,1140,4040,1500,4180),"£49.3m","49.3"),
        (box(13,4210,3620,4415,3760),"90%","90"),
        (box(13,1530,5630,1750,5770),"14.2","14.2"),
        (box(13,2520,5630,2740,5770),"31.8","31.8"),
        (box(13,3510,5630,3650,5770),"21","21"),
        (box(13,4510,5630,4970,5770),"76[note1]","76"),
        (box(13,750,6150,840,6250),"22","22"),
        (box(14,1860,930,2025,1060),"ten","10"),
        (box(14,3970,930,4190,1060),"Four","4"),
        (box(14,3170,1070,3300,1210),"six","6"),
        (box(14,5150,1070,5455,1210),"£9.6m","9.6"),
        (box(14,1580,5480,1940,5620),"£18.7m","18.7"),
    ]
    ver.require(len(e["metrics"])==len(tokens)==12)
    for i,(selector,word,numeric) in enumerate(tokens):
        ver.require(ver.source_select(energy,"pdf",selector)==word)
        ver.require(Decimal(numeric)==Decimal(str(e["metrics"][i]["value"])))
    # The printed note attaches to 76; 22 is not evidence of 76 genuinely
    # active projects. Do not turn the reimbursable cost rule into actual
    # achieved reimbursement, or add up distinct funding streams.
    energy_result=dict(group=e["id"],group_sha256=lookup[e["id"]],blob=eb,source_sha256=ENERGY_SHA,
        reported_numeric_or_explicit_word_matches=12,whole_group_hold="table note contradicts unqualified active-project count; 90% normative cost mechanism; distinct funding streams; mixed joint owner/source transaction unavailable")
    return dict(status="public_numeric_review_only",checkpoint=CHECKPOINT,groups=[
        dict(group=d["id"],group_sha256=lookup[d["id"]],blob=db,source_sha256=DWP_SHA,
             direct_or_exact_unit_conversion=8,derived_not_direct=2,measure_checks=sorted(out,key=lambda x:x["position"]),
             whole_group_hold="unrepresented blocked rates; derived comparisons; future rollout; qualifiers"),
        dict(group=b["id"],group_sha256=lookup[b["id"]],blob=bb,source_sha256=BANK_SHA,
             direct_or_exact_unit_conversion=1,whole_group_hold="conditional normative obligation and additional narrative; not current compliance"),energy_result],
        canonical_mutations=0,production_authority=False)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("dwp_pdf",type=Path);p.add_argument("natwest_pdf",type=Path)
    p.add_argument("energy_pdf",type=Path)
    a=p.parse_args()
    print(json.dumps(public_regression(original(a.dwp_pdf,DWP_SHA),original(a.natwest_pdf,BANK_SHA),original(a.energy_pdf,ENERGY_SHA)),indent=2))
