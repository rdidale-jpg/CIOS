"""Lossless research review docket. No candidate document is rewritten.

The original row, group digest, source dependencies and Git blob remain the
unit of review/admission. A docket routes every field (including narrative,
qualifiers and presentation) to a subsequent trusted independent reviewer.
It is not a semantic assertion, approval, source decision or candidate split.
"""
from collections import Counter, defaultdict
from dataclasses import dataclass
import json
from . import groe_factory_inventory as inv, groe_factory_verify as ver

# Metadata may never grant rights or resolve identity, even if named as such.
# Unknown fields require substantive independent review, not silent omission.
ROUTING = frozenset({
    "id", "group_id", "observation_id", "enterprise", "subject", "profile",
    "entity", "profile_key", "existing_route", "field", "fields",
    "classification", "evidence_kind", "novelty", "newness", "disposition",
    "group_disposition", "source_status", "publication_state",
    "authority", "status", "canonical_binding_candidate",
    "canonical_measure_key", "review_action", "review_stages", "remaining_action",
    "next_action", "requirements", "requirement_refs", "source_operation",
    "source_admission", "model_acceptance", "admission", "independent_review",
    "independent_stages", "target_screen", "target_view", "integrated_disposition",
    "original_group_disposition",
})
SOURCE_FIELDS = frozenset({"source_refs","source_identity_refs","source_id","source_locators","locator"})
QUALIFIERS = frozenset({"scope","reporting_period","period_or_event_date","limitation","limitations",
                        "uncertainty_conflict","prior_overlap","deduplication_note",
                        "remaining_gap","prior_claim_refs","retained_context_ids",
                        "retained_predecessor_refs"})
MEASURES = frozenset({"metrics","measurements","number_unit_basis","typed_metric_pointers"})
VALUE_NAMES = frozenset({"value","prior_period_value","earlier_period_value","current","prior",
                         "current_value","prior_value","amount","measurement_value","values"})
AXIS_NAMES = (("metric","name","measure","metric_name"),("scope",),("period","reporting_period"),
              ("basis",),("unit",))
# Extra metric keys that do NOT describe a different quantitative observation.
METRIC_METADATA = frozenset({"candidate_metric_key","canonical_measure_key","metric_id","id",
    "metric_pointer_id","atom_candidate","prior_pointer","source_id","source_revision_sha256",
    "source_revision_identity","exact_sha256","location","locator","metric_disposition",
    "disposition","source_status"})


@dataclass(frozen=True)
class Field:
    name: str
    digest: str
    role: str


@dataclass(frozen=True)
class Measure:
    pointer: tuple
    axes: tuple             # exact axis locations, None when absent/ambiguous
    source_alias: str
    candidate_revision: str
    routing: str


@dataclass(frozen=True)
class Docket:
    group_digest: str
    blob: str
    fields: tuple
    measures: tuple
    blockers: tuple
    digest: str


def _field_role(name):
    if name in SOURCE_FIELDS:return "source_dependency"
    if name in QUALIFIERS:return "qualifier"
    if name in MEASURES:return "measurement"
    if name in ROUTING:return "routing"
    # Includes arbitrary prose, inferred relationships, title, graphical
    # narrative, analytical model, unknown fields: cannot be called metadata.
    return "substantive"


def _unique_axis(item, path, names, *, fallback=None):
    present=[n for n in names if n in item]
    if present:
        values=[item[n] for n in present]
        return path+(present[0],) if all(isinstance(v,str) and v and v==values[0] for v in values) else None
    if fallback:
        whole,whole_names=fallback
        found=[n for n in whole_names if isinstance(whole.get(n),str) and whole[n]]
        # Explicit group-level value is recorded, not asserted to be the
        # correct measure's scope. The independent review must establish it.
        if len(found)==1:return (found[0],)
    return None


def _value_paths(obj, path=()):
    """Every explicit measure position, including comparative and range values.

    A list is one unresolved compound value, not silently flattened into an
    arbitrary scalar. JSON pointer paths address the original untouched row.
    """
    if isinstance(obj,dict):
        for name,value in sorted(obj.items()):
            if name in VALUE_NAMES:
                yield path+(name,)
            elif isinstance(value,(list,dict)):
                yield from _value_paths(value,path+(name,))
    elif isinstance(obj,list):
        for i,value in enumerate(obj):
            if isinstance(value,(list,dict)):
                yield from _value_paths(value,path+(i,))


def _verified_pointer_index(row):
    """Recognise an exact redundant index, never an additional measurement.

    The complete existing typed metric objects must have explicit unique
    IDs, and the index must be a bijection. Missing, duplicate, foreign,
    nested or malformed IDs retain the original whole-group hold. This is
    structural equivalence only; every underlying position still needs its
    independent source and semantic review.
    """
    refs=row.get('typed_metric_pointers')
    metrics=row.get('metrics')
    if not isinstance(refs,list) or not refs or not isinstance(metrics,list) or not metrics:
        return False
    ids=[m.get('metric_pointer_id') if isinstance(m,dict) else None for m in metrics]
    valid=lambda v:isinstance(v,str) and 0<len(v)<=128 and not any(ord(c)<33 for c in v)
    return (len(refs)==len(ids) and all(valid(v) for v in refs+ids)
            and len(set(ids))==len(ids) and len(set(refs))==len(refs) and set(refs)==set(ids))


def docket(group,row,blob):
    ver.require(type(group) is inv.Group and isinstance(row,dict) and inv.canonical_digest(row)==group.digest
                and isinstance(blob,str) and len(blob)==40 and all(c in "0123456789abcdef" for c in blob))
    redundant_pointer_index=_verified_pointer_index(row)
    fields=tuple(Field(k,inv.canonical_digest(v),
        'routing' if k=='typed_metric_pointers' and redundant_pointer_index else _field_role(k))
        for k,v in sorted(row.items()))
    blockers=set(); measures=[]
    if group.lane!="independent_review":blockers.add("inventory_not_reviewable")
    if not group.pairs:blockers.add("unresolved_source_dependencies")
    if inv.first(row,"enterprise","subject","profile","entity","profile_key")!=group.subject:
        blockers.add("explicit_subject_unresolved")
    if inv.first(row,"id","observation_id","group_id")!=group.id:
        blockers.add("explicit_group_id_unresolved")
    if any(f.role=="substantive" for f in fields):blockers.add("complete_narrative_review_required")
    for container in sorted(MEASURES & row.keys()):
        if container=='typed_metric_pointers' and redundant_pointer_index:
            continue
        data=row[container]
        if data in (None,[],{},""):continue
        if container!="metrics" or not isinstance(data,list):
            blockers.add("alternate_measure_schema_requires_review")
            for pointer in _value_paths(data,(container,)):
                measures.append(Measure(pointer,(None,)*5,"","","alternate_measure_schema"))
            continue
        for i,item in enumerate(data):
            if not isinstance(item,dict):
                blockers.add("non_object_metric");continue
            path=(container,i)
            axes=tuple(_unique_axis(item,path,names,fallback=(row,("scope",)) if j==1 else
                       (row,("reporting_period","period_or_event_date")) if j==2 else None)
                       for j,names in enumerate(AXIS_NAMES))
            alias=inv.first(item,"source_id")
            revision=inv.first(item,"source_revision_sha256","exact_sha256")
            if not alias:blockers.add("metric_source_link_requires_review")
            if revision and revision not in {h for _,h in group.pairs}:
                blockers.add("metric_source_revision_conflict")
            known={k for names in AXIS_NAMES for k in names}|VALUE_NAMES|METRIC_METADATA
            if set(item)-known:blockers.add("additional_metric_semantics")
            pointers=list(_value_paths(item,path))
            if not pointers:blockers.add("metric_value_missing")
            for pointer in pointers:
                val=ver.pointer(row,pointer)
                scalar=type(val) in (str,int,float)
                route="exact_candidate_scalar" if scalar and all(axes) and pointer==path+("value",) else "semantic_normalisation_required"
                if not scalar:blockers.add("non_scalar_or_missing_measure")
                if not all(axes):blockers.add("missing_or_ambiguous_measure_axis")
                if pointer!=path+("value",):blockers.add("comparative_or_nested_measure_requires_review")
                measures.append(Measure(pointer,axes,alias,revision,route))
    if not measures:blockers.add("no_explicit_typed_measure")
    if len(measures)>20:blockers.add("group_exceeds_existing_atom_cap")
    # The pointer map and raw-subtree digests are the covered review contract.
    # Original values are available only from the immutable row.
    import dataclasses
    projection={"group":group.digest,"blob":blob,"pairs":group.pairs,
                "fields":[dataclasses.asdict(f) for f in fields],
                "measures":[dataclasses.asdict(m) for m in measures],"blockers":sorted(blockers)}
    return Docket(group.digest,blob,fields,tuple(measures),tuple(sorted(blockers)),inv.canonical_digest(projection))


@dataclass(frozen=True)
class WorkItem:
    group: inv.Group
    docket: Docket


def review_worklist(groups,rows):
    """Fair, read-only whole-group work items and exact-source reverse index.

    The independent reviewer can acquire a document revision once, review
    each complete group with that exact dependency, and account for all
    dependencies of each work item. This is not a permission or a partial
    import queue. The same group is represented once, even if it depends on
    many source documents.
    """
    work=[];by_source=defaultdict(list);seen=set()
    for g in inv.fair_queue(groups):
        if g.lane!="independent_review" or g.digest not in rows:continue
        ver.require(g.digest not in seen);seen.add(g.digest)
        row,blob=rows[g.digest];item=WorkItem(g,docket(g,row,blob));work.append(item)
        for pair in g.pairs:by_source[pair].append(g.digest)
    return tuple(work),{k:tuple(v) for k,v in sorted(by_source.items())}


def inventory(groups,rows):
    """Aggregate only; no narrative, owner scope, or source payload in logs."""
    counts=Counter(); sectors={s:Counter() for s in inv.SECTORS}; blockers=Counter()
    work,by_source=review_worklist(groups,rows)
    for item in work:
        g,d=item.group,item.docket
        counts["review_dockets"]+=1;sectors[g.sector]["review_dockets"]+=1
        counts["measurement_positions"]+=len(d.measures);sectors[g.sector]["measurement_positions"]+=len(d.measures)
        for m in d.measures:
            counts[m.routing]+=1;sectors[g.sector][m.routing]+=1
        blockers.update(d.blockers)
    counts["distinct_source_revision_pairs"]=len(by_source)
    counts["group_source_dependencies"]=sum(map(len,by_source.values()))
    for s in inv.SECTORS:
        sectors[s]["distinct_source_revision_pairs"]=len({p for w in work if w.group.sector==s for p in w.group.pairs})
    return {"status":"docketed_not_admitted","counts":dict(counts),
            "sectors":{s:dict(v) for s,v in sectors.items()},"blockers":dict(blockers),"promoted_groups":0}


def require_coverage(docket_,group,row,proof,claim_pointers):
    """Independent semantic review assertion over EVERY field of the exact row.

    The trusted review operator (not research and not the product owner)
    must establish that substantive claims and caveats are fully represented
    by the complete proposed atom set. This is explicit reviewed meaning,
    not automated proof of textual entailment. Extra unsupported material
    means no such review may be issued. Exact typed measurements cannot be
    omitted as 'metadata', even where narrative duplicates them.
    """
    ver.require(type(proof) is dict and set(proof)=={"docket_sha256","fields"}
                and proof["docket_sha256"]==docket_.digest and group.digest==docket_.group_digest
                and inv.canonical_digest(row)==group.digest and type(proof["fields"]) is list)
    expected={f.name:f for f in docket_.fields}; seen=set()
    pointers=set(claim_pointers)
    ver.require(len(pointers)==len(claim_pointers) and 0<len(pointers)<=20
                and pointers=={m.pointer for m in docket_.measures}
                and all(m.routing=="exact_candidate_scalar" for m in docket_.measures))
    # Alternate and compound measure families cannot be swallowed by a
    # coverage assertion; only a complete supported scalar set is eligible.
    ver.require(not set(docket_.blockers)&{"alternate_measure_schema_requires_review","non_object_metric",
        "metric_value_missing","metric_source_revision_conflict","non_scalar_or_missing_measure",
        "comparative_or_nested_measure_requires_review","additional_metric_semantics",
        "explicit_subject_unresolved","explicit_group_id_unresolved","group_exceeds_existing_atom_cap",
        "inventory_not_reviewable","unresolved_source_dependencies","missing_or_ambiguous_measure_axis"})
    for item in proof["fields"]:
        ver.require(type(item) is dict and set(item)=={"field","sha256","disposition","atoms"} and item["field"] in expected
                    and item["field"] not in seen and type(item["atoms"]) is list)
        f=expected[item["field"]];seen.add(f.name)
        ver.require(item["sha256"]==f.digest and all(type(i) is int and 0<=i<len(claim_pointers) for i in item["atoms"])
                    and len(set(item["atoms"]))==len(item["atoms"]))
        disp=item["disposition"]
        if f.role in ("routing","source_dependency"):
            # Only the fixed declarative fields may be excluded from the
            # atomic set. They never lead to inferred authorisation.
            ver.require(disp=="no_additional_claim" and not item["atoms"])
        elif f.role=="measurement":
            if row[f.name] in (None,[],{},""):
                ver.require(disp=="empty" and not item["atoms"])
            else:
                ver.require(disp=="all_measures" and set(item["atoms"])=={i for i,p in enumerate(claim_pointers) if p[0]==f.name})
        else:
            # Independent reviewer must establish equivalence of the entire
            # exact subtree (including any textual limitation). No prose
            # or unknown top-level field can be labelled administrative.
            ver.require(disp=="fully_represented" and bool(item["atoms"]))
    ver.require(seen==set(expected))
