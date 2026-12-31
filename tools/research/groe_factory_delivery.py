"""Portable complete-group preparation for the existing LI-7 transport.

No signer, HTTP client, Source decision, activation or alternative canonical
writer here. Independent reviewer plans, original bytes and exact private
policy scope must come from the trusted operator, never from Dot research.
The current immutable LI-7 workflow is not upgraded by this module.
"""
from collections import Counter
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
import base64
import re

from cios.applications.flora import integration_delivery as d
from cios.applications.flora.memory import structured_facts as vocabulary
from . import groe_factory_inventory as inv, groe_factory_verify as review
from . import groe_li6_candidate_preparation as prep


@dataclass(frozen=True)
class SourceBinding:
    # Independently reviewed metadata, not obtained by trusting research URLs.
    pair: tuple[str, str]
    publisher: str
    published: str
    retrieved: str
    locator: str
    label: str


@dataclass(frozen=True)
class GroupPlan:
    semantics: review.Plan
    sources: tuple[SourceBinding, ...]  # exactly one per rule, matching order
    scope: dict
    policy_id: str
    allowed_axes: tuple
    max_atoms: int
    confidence: int
    valid_until: str
    # Optional independently reviewed candidate-side scalar locations across
    # Dot schemas, one per rule in order. Each holds the original exact
    # candidate field/scope/period/basis/unit values, not inferred semantics.
    candidate_axes: tuple = ()
    # Independently established active server policy. Never derived from Dot.
    policy_version: str = 'li5-factual-append-only-v1'
    fact_lane: str = 'monetary'
    max_groups_per_cycle: int = 1
    # Only independently verified legacy semantic alias bindings.
    candidate_axis_values: tuple = ()


def _policy_contract(plan):
    review.require(plan.policy_version in {'li5-factual-append-only-v1',*vocabulary.STRUCTURED_POLICIES}
                   and plan.fact_lane in ('monetary','structured','mixed') and type(plan.max_groups_per_cycle) is int
                   and 1<=plan.max_groups_per_cycle<=vocabulary.MAX_GROUPS
                   and (plan.policy_version==vocabulary.policy_for_lane(plan.fact_lane) or
                        (plan.policy_version=='li5-factual-append-only-v1' and plan.fact_lane=='monetary' and plan.max_groups_per_cycle==1)))
    return (tuple(sorted(plan.scope.items())),plan.policy_version,plan.fact_lane,plan.max_groups_per_cycle,
            tuple(sorted(tuple(x) for x in plan.allowed_axes)))



def format_verified_money(row,group,plan,*,indices,metrics=None):
    """Pure per-position normalization after complete independent review."""
    allowed = {tuple(a) for a in plan.allowed_axes}
    axes, attributes, labels, atoms = set(),set(),{},[]
    for i in indices:
        rule,source=plan.semantics.rules[i],plan.sources[i]
        review.require(type(source) is SourceBinding and source.pair == rule.source
                       and rule.kind == "decimal" and rule.unit in prep.CURRENCIES
                       and rule.subject == group.subject
                       and re.fullmatch(r"[a-z][a-z0-9_]{0,95}",rule.field))
        currency=prep.CURRENCIES[rule.unit]
        start,end = rule.period.split("/")
        review.require(date.fromisoformat(start)<date.fromisoformat(end)<=date.today()
                       and date.fromisoformat(source.published)<=date.fromisoformat(source.retrieved)<=date.today()
                       and all(isinstance(x,str) and 0<len(x)<=300 and not any(ord(c)<32 for c in x)
                               for x in (source.publisher,source.locator,source.label,rule.scope,rule.basis)))
        # Ensure semantics also match the candidate's own explicitly
        # reported axes, never just the coincidentally equal value.
        # The trusted plan may bind a different original schema but
        # the candidate must explicitly carry all five semantic axes.
        expected=(rule.field,rule.scope,rule.period,rule.basis,rule.unit)
        if plan.candidate_axes:
            selectors=plan.candidate_axes[i]
            review.candidate_axes_match(row,selectors,rule,source.label,
                                        plan.candidate_axis_values[i] if plan.candidate_axis_values else None)
        else:
            review.require(rule.money is None)
            metric=metrics[rule.candidate_pointer[1]]
            review.require(tuple(metric.get(k) for k in ("metric","scope","period","basis","unit"))==expected)
        axis=(rule.scope,rule.field,rule.basis,"actual",currency)
        attr=(rule.field,rule.period)
        review.require(axis in allowed and attr not in attributes
                       and labels.get(rule.field,source.label)==source.label)
        labels[rule.field]=source.label
        axes.add(axis);attributes.add(attr)
        amount=review.candidate_amount(row,rule)
        locator=review.money_locator(source.locator,rule)
        review.require(len(locator)<=300)
        atoms.append(dict(metric=rule.field,scope=rule.scope,basis=rule.basis,period=rule.period,
            currency=currency,amount=format(amount,"f") if rule.money else str(amount),locator=locator,
            url=source.pair[0],revision=source.pair[1],published=source.published,
            retrieved=source.retrieved,publisher=source.publisher))
    review.require(axes <= allowed and len(allowed)==len(plan.allowed_axes))
    return atoms,labels


def prepare(group, row, plan, read_original, *, checkpoint, blob):
    """Match exact original fields then construct the current LI-7 envelope.

    The predecessor lane remains monetary; the proposed v2 lane requires
    a separately established exact policy and a finite typed vocabulary. No split of a larger complete group into eligible rows.
    """
    try:
        review.require(type(plan) is GroupPlan and d._commit(checkpoint) and d._commit(blob)
                       and group.path.startswith(prep.DIR) and group.path.endswith("-observations.json")
                       and d._id(group.id) and d._id(plan.policy_id)
                       and 1 <= len(plan.semantics.rules) <= plan.max_atoms <= 20
                       and len(plan.sources) == len(plan.semantics.rules))
        review.require(set(plan.scope) == {"owner_id","workspace_id","enterprise_id"}
                       and all(d._id(v) for v in plan.scope.values())
                       and type(plan.confidence) is int and 0 <= plan.confidence <= 100
                       and d._id(plan.semantics.semantic_review_ref))
        _policy_contract(plan)
        if plan.fact_lane=='mixed':
            from . import groe_factory_mixed
            return groe_factory_mixed.prepare(group,row,plan,read_original,checkpoint=checkpoint,blob=blob)
        if plan.fact_lane=='structured':
            from . import groe_factory_facts as facts
            review.require(all(r.money is None for r in plan.semantics.rules))
            fact_plan=facts.FactPlan(plan.semantics,plan.sources,plan.candidate_axes,
                                     plan.scope["enterprise_id"],plan.allowed_axes,plan.candidate_axis_values)
            return facts.prepare_envelope(group,row,fact_plan,read_original,checkpoint=checkpoint,blob=blob,
                                          scope=plan.scope,policy_id=plan.policy_id,confidence=plan.confidence,
                                          valid_until=plan.valid_until)
        semantic = review.verify(group, row, plan.semantics, read_original)
        review.require(semantic["matched_fields"] == len(plan.semantics.rules))
        # Require all metrics in the original group. Whole-group completeness
        # (including supporting prose) still comes from independent review.
        metrics=None
        if plan.candidate_axes:
            review.require(len(plan.candidate_axes)==len(plan.semantics.rules))
            review.require(not plan.candidate_axis_values or len(plan.candidate_axis_values)==len(plan.semantics.rules))
        else:
            review.require(not plan.candidate_axis_values)
            metrics = row.get("metrics")
            review.require(isinstance(metrics,list) and len(metrics) == len(plan.semantics.rules)
                           and {r.candidate_pointer for r in plan.semantics.rules} ==
                               {("metrics", i, "value") for i in range(len(metrics))})
        atoms,labels=format_verified_money(row,group,plan,indices=range(len(plan.semantics.rules)),metrics=metrics)
        data=dict(status="structurally_prepared_unsigned",metric_count=len(atoms),atoms=atoms,
                  dependencies=[{"url":u,"sha256":h} for u,h in sorted(group.pairs)])
        # Shared serializer binds the original entire row digest, never a
        # fabricated transformed row. Explicit subject/id must resolve in
        # the underlying candidate (not merely from a filename or strand).
        review.require(inv.first(row,"enterprise","subject","profile","entity","profile_key")==group.subject
                       and inv.first(row,"id","observation_id","group_id")==group.id)
        result, archive = prep.serialize_unsigned_atoms(row,data,scope=plan.scope,checkpoint=checkpoint,
            path=group.path,blob=blob,policy_id=plan.policy_id,allowed_axes=plan.allowed_axes,
            review_confidence=plan.confidence,source_labels=labels,subject=group.subject,group_id=group.id)
        review.require(archive is not None and result["metric_count"]==len(atoms)
                       and result["group_sha256"]==group.digest)
        now=datetime.now(timezone.utc);end=d._time(plan.valid_until)
        review.require(now<end<=now+timedelta(days=30))
        base=dict(schema=d.SCHEMA,issuer_role="review",
            issued_at=now.isoformat().replace("+00:00","Z"),
            expires_at=min(end,now+timedelta(minutes=10)).isoformat().replace("+00:00","Z"))
        binding={k:result[k] for k in d._BIND_FIELDS}
        packet=dict(review=base|binding|dict(kind="reviewed_group",repository=d.REPO,repository_id=d.REPO_ID,
            research_pr=d.RESEARCH_PR,research_blob=blob,research_path=group.path,complete_group=True,
            review_reference=plan.semantics.semantic_review_ref,policy_id=plan.policy_id),
            queue=base|dict(kind="bounded_cycle",groups=[dict(checkpoint=checkpoint,group_id=group.id,
                scope=plan.scope,policy_id=plan.policy_id,priority=min(3,group.priority+1))]),
            offer=None,archive=base64.b64encode(archive).decode())
        if plan.policy_version==vocabulary.POLICY:
            packet["review"]["fact_lane"]="monetary"
        # No offer, signature, JWT, source receipt or authorisation is created.
        return packet
    except (ValueError,KeyError,TypeError,IndexError,ArithmeticError,AttributeError,OSError):
        raise review.ReviewHold("Complete group cannot enter existing monetary delivery") from None


def cycle(groups, rows, plans, read_original, submit_reviewed, *, checkpoint, budget=10, stable_origins=None):
    """Bounded operator-side multi-twin cycle; whole groups and isolated holds.

    The submitter is the existing independently trusted, content-bound delivery
    operation. This function never mints a token or calls a new route. It
    honours the independently established policy cycle cap (v1 remains one),
    and advances only on a verified response. No retries after uncertain response.
    """
    if type(budget) is not int or not 1<=budget<=10:
        raise ValueError("Unbounded cycle")
    outcomes=Counter();per_sector={s:Counter() for s in inv.SECTORS};used=Counter();uncertain=set();contracts={};attempted=0
    for group in inv.fair_queue(groups):
        def count(reason):
            outcomes[reason]+=1;per_sector[group.sector][reason]+=1
        if group.lane!="independent_review":
            count("held_or_revalidation");continue
        plan=plans.get(group.digest)
        if stable_origins is not None and group.digest not in stable_origins:
            count("research_run_hold");continue
        if not plan:
            count("no_independent_semantic_plan");continue
        try:
            contract=_policy_contract(plan)
        except (ValueError,TypeError,KeyError,AttributeError):
            count("independent_review_hold");continue
        if plan.policy_id in contracts and contracts[plan.policy_id]!=contract:
            uncertain.add(plan.policy_id);count("independent_review_hold");continue
        if plan.policy_id in uncertain or used[plan.policy_id]>=plan.max_groups_per_cycle or attempted>=budget:
            count("deferred_cycle_capacity");continue
        contracts[plan.policy_id]=contract
        try:
            row,blob=rows[group.digest]
            origin=checkpoint if stable_origins is None else stable_origins[group.digest]
            packet=prepare(group,row,plan,read_original,checkpoint=origin,blob=blob)
        except (review.ReviewHold,KeyError):
            count("independent_review_hold");continue
        # Never retry a policy after ambiguous delivery, even if other groups
        # targeting that policy happen to be ready.
        used[plan.policy_id]+=1;attempted+=1
        try:
            result=submit_reviewed(packet)
            d._keys(result,("status","promoted_groups","canonical_mutations"))
            status=result["status"]
            n,m=result["promoted_groups"],result["canonical_mutations"]
            if status=="promoted" and type(n) is int and n==1 and type(m) is int and m==2*len(plan.semantics.rules):
                count("promoted")
            elif status in {"replayed","hold_or_denied","held"} and type(n) is int and type(m) is int and n==m==0:
                count(status)
            else:
                uncertain.add(plan.policy_id);count("uncertain_delivery")
        except (OSError,ValueError,PermissionError,RuntimeError,KeyError,TypeError):
            uncertain.add(plan.policy_id);count("uncertain_delivery")
    return {"outcomes":dict(outcomes),"sectors":{s:dict(v) for s,v in per_sector.items()},
            "attempted":attempted,"authority":"existing server decides; no source or scope grants"}


def load_cycle_checkpoint(checkpoint):
    """Resolve exact original data-blob and whole-group identity from Git.

    The trusted caller selects an immutable research SHA. Never execute the
    research branch or accept its code, candidate authorisation, or source
    grants. Fetching and verifying PR provenance remains the trusted workflow's
    job; this helper is intentionally not a network checkout.
    """
    import subprocess
    if not d._commit(checkpoint):
        raise ValueError("Exact checkpoint required")
    docs=inv.read_checkpoint(checkpoint)
    groups,unresolved=inv.inventory(docs)
    if unresolved:
        raise ValueError("Unresolved research input files")
    tree=subprocess.check_output(["git","ls-tree","-r","-z",checkpoint,"--",prep.DIR],cwd=prep.ROOT)
    blobs={}
    for entry in tree.split(b"\0"):
        if entry:
            meta,path=entry.split(b"\t",1)
            mode,kind,sha=meta.decode().split()
            if mode=="100644" and kind=="blob" and d._commit(sha):
                blobs[path.decode()]=sha
    rows={}
    for path,doc in docs.items():
        if path not in blobs:continue
        for key in inv.LISTS:
            members=doc.get(key)
            if isinstance(members,list):
                for row in members:
                    if isinstance(row,dict):
                        h=inv.canonical_digest(row)
                        if h not in rows:
                            rows[h]=(row,blobs[path])
                        else:
                            # Ambiguous exact row occurrence stays unavailable,
                            # even if two copies are byte-identical.
                            rows[h]=None
    eligible={g.digest for g in groups if g.lane=="independent_review"}
    return groups,{h:v for h,v in rows.items() if h in eligible and v is not None}


def run_checkpoint(checkpoint, plans, read_original, submit_reviewed, *, budget=10):
    """Trusted operator integration entrypoint; source/owner still server-owned."""
    groups,rows=load_cycle_checkpoint(checkpoint)
    return cycle(groups,rows,plans,read_original,submit_reviewed,checkpoint=checkpoint,budget=budget)
