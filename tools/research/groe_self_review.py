"""Deterministic first-pass self-review and correction handoff.

Read pinned research groups, preserve their whole-group identity and distinguish
research repair from unsupported promotion capability. No original-fact claim,
Source permission, signer, private identity, archive, transport or live write.
A successful structural check is only a nomination to independent review.
"""
from collections import Counter
from datetime import date
from decimal import Decimal, InvalidOperation
from hashlib import sha256
import json
import re

from tools.research import groe_li6_candidate_preparation as prep
from tools.research import groe_li7_review_queue as later

LATEST = "9a95000858da3f71acb6526d2bda28952355ffc9"
RUNS = later.RUNS | {
    "2026-12-30-run-52-government-certification": ("defra", "hmrc", "industry"),
}
# Deliberately finite: the currently approved engineering lane is narrower
# than the research programme. No automatic upgrade or guessed semantic axes.
LANE_SUBJECTS = {"LBG", "EZJ"}
AUTHORITY = "none; structural self-review only, no Source decision, signer or canonical permission"
READY = "INDEPENDENT_EVIDENCE_REVIEW"
REPAIR = "RETURN_TO_RESEARCH"
CAPABILITY = "HOLD_FOR_EXISTING_OWNER_CAPABILITY"
NOVELTY = "HOLD_FOR_NOVELTY_OR_CONFLICT"

REPAIR_CODES = frozenset({
    "missing_source_refs", "unresolved_source_ref", "conflicting_source_ref",
    "metric_missing_source_binding", "metric_conflicting_source_revision",
    "metric_missing_semantics", "metric_invalid_value", "ambiguous_metric_key",
})
LANE_CODES = frozenset({
    "outside_LI6_complete_group_atom_bound", "not_in_first_calibration_subject_pair",
    "nonmonetary_or_incompatible_unit", "not_exact_LI6_duration_format",
    "later_schema_not_reviewed_by_LI6", "measurement_state_not_explicit",
    "metric_axis_not_independently_mapped", "uncovered_group_source_dependency",
    "non_numeric_representation_requires_typed_contract",
})


def _text(value):
    return isinstance(value,str) and bool(value.strip())


def _duration(value):
    if not isinstance(value,str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}/\d{4}-\d{2}-\d{2}",value):
        return False
    try:
        start,end=map(date.fromisoformat,value.split("/"))
        return start<end
    except ValueError:
        return False


def _numeric(value):
    # No boolean, range, textual estimate or invented conversion. These might
    # be useful candidate facts in a different typed owner contract.
    if type(value) not in (int,float):
        return False
    try:
        return Decimal(str(value)).is_finite()
    except InvalidOperation:
        return False


def _resolved_aliases(row,manifest):
    """Resolve group refs against exact manifest pairs, not inline assertions."""
    aliases={}
    for pair in manifest["exact_revision_pairs"]:
        if row["id"] not in pair.get("used_by_group_ids",()):
            continue
        for alias in pair["aliases"]:
            aliases.setdefault(alias["source_alias"],set()).add((pair["exact_original_url"],pair["sha256"]))
    resolved={}
    refs=row.get("source_refs",[])
    for ref in refs if isinstance(refs,list) else []:
        candidates=aliases.get(ref.get("source_id"),set())
        loc=ref.get("locator",ref.get("location"))
        if len(candidates)!=1 or not _text(loc):
            continue
        url,revision=next(iter(candidates))
        if ref.get("original_url",url)!=url or ref.get("exact_sha256",revision)!=revision:
            continue
        resolved[ref["source_id"]]=(url,revision)
    return resolved


def _actions(row,base,manifest,*,planning_subject):
    reasons=set(base["reasons"])
    resolved=_resolved_aliases(row,manifest)
    repairs=[]
    def defect(index,reason,detail):
        reasons.add(reason)
        repairs.append(dict(metric_index=index,code=reason,repair=detail))
    keys=set()
    used=set()
    for index,m in enumerate(row["metrics"]):
        sid=m.get("source_id")
        if sid not in resolved or not _text(m.get("locator")):
            defect(index,"metric_missing_source_binding","Establish the exact group-linked original revision and individual locator.")
        else:
            url,revision=resolved[sid]
            used.add(sid)
            # Some later research schemas use a resolved group/manifest
            # pointer rather than an inline revision. Missing inline data is
            # not treated as conflicting, and confers no original verification.
            if m.get("source_revision_sha256",revision)!=revision:
                defect(index,"metric_conflicting_source_revision","Reconcile the conflicting claimed revision; hold the whole group.")
        if not all(_text(m.get(k)) for k in ("name","unit","period","scope","basis")):
            defect(index,"metric_missing_semantics","Record exact reported name, unit, period, reporting scope and measurement basis.")
        value=m.get("value")
        if value is None or isinstance(value,bool) or (type(value) in (int,float) and not _numeric(value)):
            defect(index,"metric_invalid_value","Record a finite exact numeric measurement, or an explicit held/non-numeric observation under its proper contract.")
        elif not _numeric(value):
            reasons.add("non_numeric_representation_requires_typed_contract")
        key=m.get("candidate_metric_key")
        if key is not None:
            if not _text(key) or key in keys:
                defect(index,"ambiguous_metric_key","Reconcile duplicate or invalid candidate metric keys without removing evidence.")
            if _text(key):
                keys.add(key)
        if m.get("unit") in prep.CURRENCIES and _duration(m.get("period")):
            # Neither prose nor a reported number proves actual state.
            if m.get("measurement_state",m.get("state"))!="actual":
                reasons.add("measurement_state_not_explicit")
            if not _text(m.get("metric")):
                reasons.add("metric_axis_not_independently_mapped")
        elif not _duration(m.get("period")):
            reasons.add("not_exact_LI6_duration_format")
    if row["metrics"] and set(resolved)!=used:
        # Group-only context/dependencies may be valid for the research
        # product. They cannot be dropped to fit today's admission archive.
        reasons.add("uncovered_group_source_dependency")
    for code in sorted(reasons & REPAIR_CODES):
        if not any(task["code"]==code for task in repairs):
            repairs.append(dict(metric_index=None,code=code,repair="Reconcile the whole-group original Source references against the pinned manifest."))
    if reasons&REPAIR_CODES:
        route=REPAIR
    elif "mixed_or_unresolved_novelty" in reasons:
        route=NOVELTY
    else:
        route=CAPABILITY
    # Explicitly retain the candidate despite all routing outcomes. Corrected
    # data must be a new pinned group revision, not an in-place mutation.
    return dict(base,planning_subject=planning_subject,disposition="HOLD",self_review_route=route,
        reasons=sorted(reasons),repair_tasks=repairs,
        capability_requirements=sorted(reasons&LANE_CODES),
        next_action={
            REPAIR:"Return precise defects to research; revalidate a newly pinned whole group.",
            NOVELTY:"Independently reconcile prior/admitted facts and conflicts; never cherry-pick.",
            CAPABILITY:"Route to applicable existing owning contract for typed capability review; no new authority or adapter implied.",
        }[route],priority_class="industry_depth_candidate" if planning_subject=="industry" else "certification_gap_candidate",
        authority=AUTHORITY)


def review_later(data,manifest,*,checkpoint,path,blob,manifest_blob,planning_subject):
    if not all(re.fullmatch(r"[0-9a-f]{40}",value) for value in (checkpoint,blob,manifest_blob)):
        raise ValueError("Input must be pinned to exact Git objects")
    base=later.candidate_queue(data,manifest,checkpoint=checkpoint,path=path,blob=blob,manifest_blob=manifest_blob)
    return [_actions(row,review,manifest,planning_subject=planning_subject) for row,review in zip(data["records"],base,strict=True)]


def review_original(row,manifest,*,checkpoint,path,blob,manifest_blob,planning_subject):
    # Reuse exact historical preparation instead of a parallel admission path.
    result=prep.assess_group(row,manifest)
    reasons=result["reasons"]
    ready=result["status"]=="structurally_prepared_unsigned"
    if ready:
        route=READY
        action="Send complete pinned group to independently established reviewer for original factual accuracy, real novelty, exact subject/axes and Source operations. No signing or staging by self-review."
    elif "mixed_revalidation_or_held_group" in reasons:
        route=NOVELTY
        action="Reconcile prior/admitted facts and preserve the whole group."
    elif set(reasons)&{"unresolved_exact_source_occurrence","unresolved_or_ambiguous_typed_atom"}:
        route=REPAIR
        action="Return exact original binding or typed-atom defects to research; do not repair by inference."
    else:
        route=CAPABILITY
        action="Hold complete group for appropriate existing governing contract."
    return dict(group_id=row["id"],checkpoint=checkpoint,research_path=path,research_blob=blob,
        manifest_blob=manifest_blob,group_sha256=prep.h(row),metric_count=result["metric_count"],
        planning_subject=planning_subject,disposition="HOLD",self_review_route=route,
        reasons=reasons,dependencies=result.get("dependencies",[]),
        repair_tasks=[dict(metric_index=None,code=code,repair=action) for code in reasons] if route==REPAIR else [],
        capability_requirements=reasons if route==CAPABILITY else [],next_action=action,
        priority_class="certification_gap_candidate",authority=AUTHORITY)


def run():
    """Read the pinned historical candidate and latest three certification runs."""
    groups=[]
    files=[]
    originals={
        "2026-12-29-run-20-banking-certification": ("lbg",),
        "2026-12-29-run-21-aviation-certification": ("ezj",),
    }
    for checkpoint,runs,fn in ((prep.CHECKPOINT,originals,review_original),(LATEST,RUNS,review_later)):
        for prefix,names in runs.items():
            manifest_path=prep.DIR+prefix+"-source-manifest.json"
            raw,mb=prep.git_blob(checkpoint,manifest_path)
            manifest=json.loads(raw)
            for subject in names:
                path=prep.DIR+prefix+"-"+subject+"-observations.json"
                raw,blob=prep.git_blob(checkpoint,path)
                data=json.loads(raw)
                kw=dict(checkpoint=checkpoint,path=path,blob=blob,manifest_blob=mb,planning_subject=subject)
                items=([fn(row,manifest,**kw) for row in data["records"]] if fn is review_original else fn(data,manifest,**kw))
                groups.extend(items)
                files.append(dict(checkpoint=checkpoint,research_path=path,research_blob=blob,manifest_blob=mb,
                                  groups=len(items),metrics=sum(r["metric_count"] for r in items)))
    if len({(r["checkpoint"],r["group_id"]) for r in groups})!=len(groups):
        raise ValueError("Duplicate complete group in checkpoint")
    return dict(authority=AUTHORITY,groups=groups,files=files,
                total_groups=len(groups),metrics=sum(r["metric_count"] for r in groups),
                routes=dict(sorted(Counter(r["self_review_route"] for r in groups).items())),
                queue_sha256=sha256(json.dumps(groups,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest())


if __name__=="__main__":
    print(json.dumps(run(),indent=2,allow_nan=False))
