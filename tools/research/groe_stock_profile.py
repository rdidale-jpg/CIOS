"""Prospective explicit stock-measure profile for the existing Financial owner.

This is a candidate-only semantic adapter, not a new factual store, Blueprint
archive maker, signer, Source decision, live integration route or policy change.
Reuse the existing Financial instant-period and numeric fact contracts. Point
in time must never enter the approved LI-6 monetary-duration lane by disguising
it as a zero-length flow. All outputs remain held pending independent evidence,
authoritative semantic/subject scope, Source operation and protected-owner review.
"""
from dataclasses import dataclass
from datetime import date
from decimal import Decimal, localcontext
from hashlib import sha256
import json
import re

from cios.applications.flora.financial_intelligence.candidate_analytics import FinancialPeriod
from cios.applications.flora.financial_intelligence.schema import NumericFactValue
from tools.research import groe_li6_candidate_preparation as prep
from tools.research import groe_self_review as review

CHECKPOINT=review.LATEST
PREFIX=prep.DIR+"2026-12-30-run-50-banking-certification"
PATH=PREFIX+"-lloyds-observations.json"
MANIFEST_PATH=PREFIX+"-source-manifest.json"
BLOB="67d88fee037f2abbab1667f82b852bf33521df4a"
MANIFEST_BLOB="9e1068aabddc8c881b3bba6b453ee73bb4cf8199"
MANIFEST_CANONICAL_DIGEST="5a25287ffdd06d00baddab5d6879747045cc69ebcd95d5f2acc015cda7f3ce88"
DATES=("2023-12-31","2024-12-31","2025-12-31","2026-06-30")
PROFILE_VERSION="reported-regulatory-stock-v1-proposed"
PERIMETER="Lloyds Banking Group plc consolidated prudential disclosure; regulatory banking/investment perimeter, not IFRS global group or UK GVA; "
AUTHORITY="candidate semantic example only; no canonical or Source authority"


@dataclass(frozen=True)
class Axis:
    reported_label: str
    proposed_metric_id: str
    basis: str
    sign: str
    proposed_state: str = "actual"


@dataclass(frozen=True)
class Example:
    group_hash: str
    scope: str
    axes: tuple[Axis,...]


# Explicit review mapping of two complete historical research examples to a
# stock *candidate contract*, not mappings to live canonical metric IDs. No
# date/unit/measurement state derived from a financial-sounding name alone.
EXAMPLES={
 "R50-LBG-04":Example("b93ad6b60f53d34349e364325ec4daff2e97fe63f8c517ef6516826bf7121e1a",
    PERIMETER+"CQ5 Manufacturing non-financial corporation loan industry category",
    (Axis("Gross loan carrying amount","cq5_manufacturing_gross_loan_carrying_amount","Reported gross loans to nonfinancial corporations in disclosed industry","nonnegative"),
     Axis("Of which non-performing gross carrying amount","cq5_manufacturing_nonperforming_gross","Of which NPL subset","nonnegative"),
     Axis("Signed accumulated impairment","cq5_manufacturing_signed_accumulated_impairment","Reported accumulated impairment, signed","signed"))),
 "R50-LBG-09":Example("c2b6b0953f202739eee29ed198e15cf2b16152727f5a92000de29e9f46374a91",
    PERIMETER+"CCR2 CVA standardised method",
    (Axis("Exposure value subject to CVA risk","ccr2_cva_exposure","Exposure subject to own funds requirements for CVA risk","nonnegative"),
     Axis("CVA RWA","ccr2_cva_rwa","Reported CVA RWA","nonnegative"))),
}


def stock_atom(metric,axis,scope,*,as_of):
    """Pure proposed semantic check; a valid result is not a verified fact."""
    if (metric.get("name")!=axis.reported_label or metric.get("basis")!=axis.basis
            or metric.get("scope")!=scope or metric.get("unit")!="GBP million"
            or metric.get("metric_disposition")!="new_candidate"
            or axis.proposed_state!="actual"
            or any(metric[k]!=axis.proposed_state for k in ("measurement_state","state") if k in metric)):
        raise ValueError("Unsupported stock axis, basis, scope, unit, state or novelty")
    raw=metric.get("period")
    if not isinstance(raw,str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}",raw):
        raise ValueError("Exact stock as-at date required, never a flow/forecast period")
    at=date.fromisoformat(raw)
    if at>as_of:
        raise ValueError("Actual stock candidate cannot be future dated")
    value=metric.get("value")
    # The pinned profile proposes actual for this exact original candidate;
    # missing inline state does not become independently established fact.
    # Calibration examples have exact integer values in millions. No rounding,
    # implicit currency conversion, ratio conversion or loss of signed amounts.
    if type(value) is not int or len(str(abs(value)))>24 or (axis.sign=="nonnegative" and value<0):
        raise ValueError("Unexpected exact reported value/scale or sign")
    period=FinancialPeriod(kind="instant",label=raw,as_at=at)
    number=NumericFactValue(amount=Decimal(value),unit="currency",scale="millions",currency="GBP")
    with localcontext() as ctx:
        ctx.prec=50
        normalized=str(number.amount*Decimal(1000000))
    return dict(proposed_metric_id=axis.proposed_metric_id,reported_label=axis.reported_label,
        scope=scope,basis=axis.basis,proposed_state=axis.proposed_state,period=period.model_dump(mode="json",exclude_none=True),
        reported_value=number.model_dump(mode="json"),normalised_amount=normalized,
        original_measurement_kind="reported_candidate",metric_source_alias=metric.get("source_id"),
        metric_locator=metric.get("locator"),metric_source_revision=metric.get("source_revision_sha256"))


def _hold(group_id,reason):
    return dict(group_id=group_id,disposition="HOLD",reason=reason,authority=AUTHORITY)


def project_group(row,manifest,*,checkpoint,path,blob,manifest_blob):
    """Only exact pinned full examples; no uploadable records/IDs or signing."""
    group_id=row.get("id","unknown")
    example=EXAMPLES.get(group_id)
    if example is None:
        return _hold(group_id,"No explicitly mapped stock example; keep original group for proper owner capability")
    if (checkpoint,path,blob,manifest_blob)!=(CHECKPOINT,PATH,BLOB,MANIFEST_BLOB) or prep.h(row)!=example.group_hash or prep.h(manifest)!=MANIFEST_CANONICAL_DIGEST:
        return _hold(group_id,"Exact example, group or manifest binding changed")
    if row.get("subject")!="LBG" or row.get("scope")!=example.scope:
        return _hold(group_id,"Research-only subject or perimeter differs")
    try:
        base=review.review_later(dict(records=[row]),manifest,checkpoint=checkpoint,path=path,
            blob=blob,manifest_blob=manifest_blob,planning_subject="lloyds")[0]
        if base["self_review_route"] in (review.REPAIR,review.NOVELTY):
            return _hold(group_id,"Source/metric defect or mixed novelty requires correction")
        if not 1<=len(row["metrics"])<=20 or len(row["metrics"])!=len(example.axes)*len(DATES):
            return _hold(group_id,"Complete mapped group required")
        mapping={a.reported_label:a for a in example.axes}
        aliases=review._resolved_aliases(row,manifest)
        seen=set(); used=set(); atoms=[]
        for metric in row["metrics"]:
            axis=mapping[metric["name"]]
            atom=stock_atom(metric,axis,example.scope,as_of=date(2026,12,30))
            at=atom["period"]["as_at"]
            key=(axis.proposed_metric_id,at)
            if key in seen or at not in DATES:
                return _hold(group_id,"Duplicate or unexpected stock semantic key")
            seen.add(key)
            sid=atom["metric_source_alias"]
            url,revision=aliases[sid]
            if atom["metric_source_revision"]!=revision or not atom["metric_locator"]:
                return _hold(group_id,"Exact per-measure original Source reference required")
            used.add(sid)
            atom["original_source_url"]=url
            atoms.append(atom)
        if seen!={(a.proposed_metric_id,d) for a in example.axes for d in DATES} or used!=set(aliases):
            return _hold(group_id,"Incomplete date/axis/dependency coverage")
        # The full candidate group includes narrative; this mapping does not
        # prove every narrative claim has been independently reviewed.
        return dict(group_id=group_id,group_sha256=example.group_hash,
            checkpoint=checkpoint,research_blob=blob,manifest_blob=manifest_blob,
            profile=PROFILE_VERSION,disposition="HOLD",mapped_metrics=len(atoms),
            semantic_mapping="proposed_stock_candidate",atoms=atoms,
            dependencies=base["dependencies"],authority=AUTHORITY,
            reason="Independent original fact/group review and exact new owner profile, source operations and standing policy not established")
    except (KeyError,TypeError,ValueError,ArithmeticError,AttributeError):
        return _hold(group_id,"Invalid typed stock example or unresolved dependency")


EVENT_GROUP="R50-LBG-16"
EVENT_HASH="0926205c7a2db0315b7eb54099075fe6461d96e4d6962202e8f2854ce83cd01b"
EVENT_SCOPE="Lloyds Banking Group plc Project Agorá RVT"
EVENT_BASIS="Count across three stated test cases; no amount or repeat production activity"
EVENT_PROFILE="issuer-reported-completed-test-count-v1-proposed"


def operational_count(metric):
    """Preserve the disclosure date; never treat it as an actual event date."""
    expect=dict(name="Issuer-reported completed live tokenised deposit test transactions",
        unit="transactions",period="reported 2026-07-30",scope=EVENT_SCOPE,basis=EVENT_BASIS,
        metric_disposition="new_candidate")
    if any(metric.get(k)!=v for k,v in expect.items()) or any(
        metric[k]!="actual" for k in ("measurement_state","state") if k in metric):
        raise ValueError("Operational count semantic axis differs")
    if type(metric.get("value")) is not int or metric["value"]<0 or len(str(metric["value"]))>24:
        raise ValueError("Explicit integer count required")
    value=NumericFactValue(amount=Decimal(metric["value"]),unit="transactions",scale="units",currency=None)
    return dict(proposed_metric_id="issuer_reported_completed_test_transaction_count",
        measurement_kind="reported_event_count_candidate",reported_disclosure_date="2026-07-30",
        actual_event_date=None,scope=EVENT_SCOPE,basis=EVENT_BASIS,reported_value=value.model_dump(mode="json"),
        limitation="Count of stated tests only; not production deployment, volumes, actual transaction dates, benefit or commercial intent",
        metric_source_alias=metric.get("source_id"),metric_locator=metric.get("locator"),
        metric_source_revision=metric.get("source_revision_sha256"))


def project_operational_group(row,manifest,*,checkpoint,path,blob,manifest_blob):
    """One exact candidate, with every group context dependency retained."""
    group_id=row.get("id","unknown")
    if (group_id!=EVENT_GROUP or (checkpoint,path,blob,manifest_blob)!=(CHECKPOINT,PATH,BLOB,MANIFEST_BLOB)
            or prep.h(row)!=EVENT_HASH or prep.h(manifest)!=MANIFEST_CANONICAL_DIGEST):
        return _hold(group_id,"Exact operational example, group or manifest binding changed")
    try:
        if row["subject"]!="LBG" or len(row["metrics"])!=1:
            return _hold(group_id,"Complete operational group required")
        base=review.review_later(dict(records=[row]),manifest,checkpoint=checkpoint,path=path,
            blob=blob,manifest_blob=manifest_blob,planning_subject="lloyds")[0]
        if base["self_review_route"] in (review.REPAIR,review.NOVELTY):
            return _hold(group_id,"Source/metric defect or mixed novelty requires correction")
        atom=operational_count(row["metrics"][0])
        aliases=review._resolved_aliases(row,manifest)
        url,revision=aliases[atom["metric_source_alias"]]
        if atom["metric_source_revision"]!=revision or not atom["metric_locator"] or len(aliases)!=3:
            return _hold(group_id,"Exact metric and complete context dependencies required")
        atom["original_source_url"]=url
        return dict(group_id=group_id,group_sha256=EVENT_HASH,checkpoint=checkpoint,research_blob=blob,
            manifest_blob=manifest_blob,profile=EVENT_PROFILE,disposition="HOLD",mapped_metrics=1,
            semantic_mapping="proposed_operational_event_count_candidate",atoms=[atom],
            dependencies=base["dependencies"],authority=AUTHORITY,
            reason="No reviewed operational count projection or complete narrative/relationship admission, independent evidence and Source operation unestablished")
    except (KeyError,TypeError,ValueError,ArithmeticError,AttributeError):
        return _hold(group_id,"Invalid operational count example or unresolved dependency")


def run():
    raw,blob=prep.git_blob(CHECKPOINT,PATH)
    raw_manifest,mb=prep.git_blob(CHECKPOINT,MANIFEST_PATH)
    data=json.loads(raw);manifest=json.loads(raw_manifest)
    rows=[r for r in data["records"] if r["id"] in EXAMPLES]
    if len(rows)!=len(EXAMPLES) or len({r["id"] for r in rows})!=len(EXAMPLES):
        raise ValueError("Missing or ambiguous pinned stock example")
    result=[project_group(row,manifest,checkpoint=CHECKPOINT,path=PATH,blob=blob,manifest_blob=mb) for row in rows]
    events=[row for row in data["records"] if row["id"]==EVENT_GROUP]
    if len(events)!=1:
        raise ValueError("Missing or ambiguous pinned operational example")
    result.append(project_operational_group(events[0],manifest,checkpoint=CHECKPOINT,path=PATH,blob=blob,manifest_blob=mb))
    raw=json.dumps(result,sort_keys=True,separators=(",",":"),allow_nan=False)
    return dict(authority=AUTHORITY,profiles=[PROFILE_VERSION,EVENT_PROFILE],groups=result,digest=sha256(raw.encode()).hexdigest())


if __name__=="__main__":
    print(json.dumps(run(),indent=2,allow_nan=False))
