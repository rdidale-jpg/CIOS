"""Public exact-original numeric regression; not a catalogue or live operator.

Run only against an independently retrieved exact public PDF and the already
available immutable research data checkpoint. This script neither fetches
network resources nor creates packets, signatures, policy offers or writes.
"""
import argparse
from pathlib import Path
from hashlib import sha256
import json

from . import groe_factory_delivery as factory, groe_factory_normalise as docket, groe_factory_verify as ver

EVIDENCE = Path(__file__).resolve().parents[2] / "docs/flora-runtime/groe-autonomous-factory/commissioning-evidence-20261231/dwp-numeric-review.json"
CHECKPOINT = "6501c3c816c7903c9454b0c6f9461ca965f1b1b5"
GROUP = "ede3bc0258778e42b0f060e7d5eea4f4dd7f2639eca5d9d8bc05884ad3f0dd46"
BLOB = "f6494cff04ef6da69de3c43e25e72850aabb68ad"
PDF_SHA = "129acf333db1a90022d1b6528e89dc61b4d8402a0f5c8c4dbec35593b48fd817"

# Exact independently inspected word rectangles, tenth-points, in the
# published page 330 table; no heuristic row/column search. Basis p342.
ROW = (
    ("gross_operating_expenditure", 3540, 3720, 3540, 3850, "Total operating expenditure"),
    ("net_operating_costs", 5010, 5190, 5010, 5320, "Net operating costs for the year"),
    ("core_gross_operating_expenditure", 3540, 3720, 3540, 3850, "Total operating expenditure"),
    ("benefit_social_fund_expenditure", 2780, 2940, 2780, 3070, "Benefit and Social Fund expenditure"),
    ("staff_expenditure", 2300, 2470, 2300, 2470, "Staff expenditure"),
    ("purchase_goods_services", 2480, 2640, 2480, 2770, "Purchase of goods and services"),
    ("operating_income", 3860, 4020, 3860, 4020, "Operating income"),
)
COLUMNS = ((2350, 3060), (3070, 3840), (3870, 4560), (4570, 5320))


def box(page, x0,y0,x1,y1):
    return ("box",page,x0,y0,x1,y1)


def reconcile(original):
    ver.require(type(original) is bytes and len(original)<=ver.MAX_ORIGINAL
                and sha256(original).hexdigest()==PDF_SHA)
    receipt=json.loads(EVIDENCE.read_text())
    ver.require(receipt["checkpoint"]==CHECKPOINT and receipt["group_digest"]==GROUP
                and receipt["research_blob"]==BLOB and receipt["source"]["sha256"]==PDF_SHA)
    groups,rows=factory.load_cycle_checkpoint(CHECKPOINT)
    found=[g for g in groups if g.digest==GROUP and g.id=="D16-DWP-05"]
    ver.require(len(found)==1)
    group=found[0];row,blob=rows[GROUP]
    ver.require(blob==BLOB and group.pairs==((receipt["source"]["url"],PDF_SHA),))
    dk=docket.docket(group,row,blob)
    ver.require(len(dk.measures)==len(receipt["records"])==14)
    rules=[]
    for i, item in enumerate(receipt["records"]):
        field,y0,y1,label0,label1,label=ROW[i//2]
        core=i//2==2
        prior=i%2==1
        col=(2 if prior else 0)+(0 if core else 1)
        x0,x1=COLUMNS[col]
        scope="Core Department" if core else "Departmental group"
        period="2024-04-01/2025-03-31" if prior else "2025-04-01/2026-03-31"
        period_label="31 March 2025 (Restated)" if prior else "31 March 2026"
        basis="accruals; restated comparator" if prior else "accruals"
        credit=field=="operating_income"
        if credit:basis+="; income magnitude"
        candidate=row["metrics"][i]
        measure=next(m for m in dk.measures if m.pointer==("metrics",i,"value"))
        axes=tuple(ver.pointer(row,x) for x in measure.axes)
        ver.require(candidate["name"]==item["candidate_name"] and period==item["period"]
                    and label==item["source_label"])
        ctx=((box(330,2260,7950,3850,8130),"Department for Work and Pensions"),
             (box(330,640,label0,1950,label1),label),
             (box(330,x0,1800,x1,2110),scope),
             (box(330,3970,1610,5320,1800) if prior else box(330,3020,1610,3810,1800),period_label),
             (box(342,3270,2920,4040,3100),"accruals basis"),
             (box(330,x0,2110,x1,2290),"£000"))
        money=ver.MoneyNormalization(axes,tuple(v for _,v in ctx),"credit_to_income_magnitude" if credit else "signed")
        rule=ver.Rule(field,group.subject,scope,period,basis,"GBP million","decimal",group.pairs[0],
            "pdf",box(330,x0,y0,x1,y1),ctx,measure.pointer,money)
        ver.candidate_axes_match(row,measure.axes,rule,label,axes)
        rules.append(rule)
    plan=ver.Plan(GROUP,group.id,"numeric-review-not-admission",tuple(rules),tuple(r.candidate_pointer for r in rules))
    result=ver.verify(group,row,plan,lambda *_:original)
    return {"status":"exact_public_numeric_regression_only", "research_checkpoint":CHECKPOINT,
            "group_digest":GROUP,"research_blob":BLOB,"original_sha256":PDF_SHA,
            "matched_fields":result["matched_fields"],"whole_group_semantic_admission":False,
            "production_authority":False,"canonical_mutations":0}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("original_pdf",type=Path)
    args=p.parse_args()
    with args.original_pdf.open("rb") as f: original=f.read(ver.MAX_ORIGINAL+1)
    print(json.dumps(reconcile(original),indent=2))
