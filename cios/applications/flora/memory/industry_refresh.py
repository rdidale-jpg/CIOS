"""Owner-scoped industry cohort insight derived from existing effective memory.

No public projection, new access, persistent industry record, scheduler, or
private-to-public transfer. Cohort plans are independently owner-bound and
explicitly comparable; no enterprise membership inferred from a public slug.
"""
from dataclasses import dataclass
from datetime import date
from decimal import Decimal, localcontext
from hashlib import sha256
import json
import re

from ..security import verified_service_read
from . import twin_inventory as inv
from .claim_reconciliation import claim_key
from .financial_projection import typed_dot_projection, _format
from .support import observation_active
from ..research_intelligence.source_lifecycle import revision_dependencies, current_support, integration_current_revisions as current_revisions


SECTORS=frozenset({"banking","aviation","government","energy","technology","telecommunications"})


@dataclass(frozen=True)
class Member:
    enterprise_id: str
    exact_reporting_scope: str


@dataclass(frozen=True)
class Cohort:
    industry: str
    metric: str
    period: str
    basis: str
    currency: str
    members: tuple[Member, ...]
    owner_review_reference: str


def hold():
    return {"status":"HOLD","reason":"incomplete_or_incompatible_current_cohort","value":None}


def calculate(plan, scoped, *, cutoff=None):
    """Pure computation over already owner-authorised and effective slices.

    Sum only a finite reviewed comparable cohort; never claim an industry-wide
    total or infer missing members. Any missing, conflicting, non-current or
    ambiguous input suppresses the whole aggregate. Return only owner-private
    derived view plus exact evidence dependencies.
    """
    cutoff=cutoff or date.today()
    try:
        if (type(plan) is not Cohort or plan.industry not in SECTORS or
            not re.fullmatch(r"[a-z][a-z0-9_]{0,95}",plan.metric) or plan.currency not in {"GBP","USD","EUR"}
            or not isinstance(plan.basis,str) or not plan.basis or not isinstance(plan.owner_review_reference,str)
            or not re.fullmatch(inv.ID_PATTERN,plan.owner_review_reference)
            or not 2<=len(plan.members)<=50 or any(type(m) is not Member for m in plan.members)):
            return hold()
        start,end=plan.period.split("/")
        if not date.fromisoformat(start)<date.fromisoformat(end)<=cutoff:
            return hold()
        ids={m.enterprise_id for m in plan.members}
        if len(ids)!=len(plan.members) or set(scoped)!=ids:
            return hold()
        amounts=[];dependency_rows=[];workspaces=set();owners=set()
        for member in plan.members:
            record,model,obs,evidence=scoped[member.enterprise_id]
            if model is None or model.enterprise_id!=member.enterprise_id or record.enterprise_id!=member.enterprise_id:
                return hold()
            workspaces.add(record.workspace_id);owners.add(record.owner_account)
            key=(member.enterprise_id,member.exact_reporting_scope,plan.metric,plan.basis,plan.period,"actual",plan.currency)
            attr_path=f"financial_performance.metrics.{plan.metric}.{start}_to_{end}.actual"
            attr=model.attributes.get(attr_path)
            if not attr or attr.trust_state!="trusted" or attr.contradiction_state!="none":
                return hold()
            active=[o for o in obs if o.observation_id in attr.observation_ids and
                o.affected_attribute==attr_path and o.observation_date==end and
                o.contradiction_state=="none" and observation_active(o,cutoff)]
            superseded={o.supersedes_observation_id for o in obs if o.supersedes_observation_id and observation_active(o,cutoff)}
            active=[o for o in active if o.observation_id not in superseded]
            if len(active)!=1:
                return hold()
            o=active[0]
            rows=[r for r in evidence if r.get("evidence_id") in o.supporting_evidence_ids]
            if not rows or len(rows)!=len(o.supporting_evidence_ids) or set(attr.evidence_ids)!={r["evidence_id"] for r in rows}:
                return hold()
            typed=typed_dot_projection(o,rows)
            if typed is None or typed.key!=key or Decimal(typed.amount)!=Decimal(str(attr.current_value)):
                return hold()
            for r in rows:
                if claim_key(r)[0]!=key or not revision_dependencies(r) or not current_support(r):
                    return hold()
                dependency_rows.append((member.enterprise_id,r["evidence_id"],o.observation_id,
                    tuple(sorted((x["url"],x["sha256"]) for x in revision_dependencies(r)))))
            amounts.append(Decimal(typed.amount))
        if len(workspaces)!=1 or len(owners)!=1:
            return hold()
        # Check current Source state again for all exact dependencies, no release fallback.
        revisions=current_revisions()
        if any({r for u,r in revisions if u==url}!={rev} for _,_,_,deps in dependency_rows for url,rev in deps):
            return hold()
        with localcontext() as ctx:
            ctx.prec=220
            value=_format(sum(amounts,Decimal(0)))
        digest=sha256(json.dumps([plan.industry,plan.metric,plan.period,plan.basis,plan.currency,
            sorted(dependency_rows),value],sort_keys=True,separators=(",",":")).encode()).hexdigest()
        return {"status":"derived_comparable_cohort","industry":plan.industry,"metric":plan.metric,
                "period":plan.period,"basis":plan.basis,"currency":plan.currency,
                "value":value,"member_count":len(amounts),"dependency_digest":digest,
                "scope":"exact reviewed owner-private cohort; not an industry total",
                "publication_authority":False}
    except (KeyError,TypeError,ValueError,ArithmeticError,AttributeError):
        return hold()


@verified_service_read("package.inspect")
def owner_preview(plan, headers):
    """Existing service and resource checks for every enterprise before reads.

    This is an internal owner view, not a new HTTP route or a machine
    identity. A trusted owner-approved cohort plan is required. No new
    permission is obtained from a Cohort object.
    """
    if type(plan) is not Cohort or not 2<=len(plan.members)<=50:
        return hold()
    records={}
    for member in plan.members:
        if type(member) is not Member or member.enterprise_id in records:
            return hold()
        records[member.enterprise_id]=inv._record(member.enterprise_id,headers)
    # Read no private slice before all requested resources are authorised.
    scoped={eid:inv._slice_for_authorized_record(r) for eid,r in records.items()}
    return calculate(plan,scoped)
