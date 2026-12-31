"""Independent, read-only compiler for the existing legacy review catalogue.

A NEW closed-schema candidate row has no prose to interpret or discard.
The trusted independent reviewer can create its exact whole-row coverage
record mechanically, provided every metric has an independently reviewed
binding, every declared dependency is covered, and exact original values
and contexts are verified. This does not split or rewrite legacy groups.

This authoring utility is NOT installed in the immutable scheduled reviewer.
It creates review evidence proposals only; no Source rights, policy offers,
signed packets, identity grants, network calls or canonical writes. Its
inputs must be independently provisioned catalogue rules and originals, not
researcher-selected bindings. A caller must route catalogue activation
through the existing controls.
"""
from collections import Counter
from datetime import date
from hashlib import sha256
from . import (
    groe_atomic_research_handoff as handoff,
    groe_factory_inventory as inv, groe_factory_normalise as normalise,
    groe_factory_reviewer as reviewer, groe_factory_verify as ver,
)
from cios.applications.flora.memory import structured_facts as vocabulary


def compile_proof(group, row, blob, policies, bindings, read_original):
    """One complete exact factual row; no raw aliases, no legacy prose.

    Return a proof in the *existing* independent legacy-review schema only
    after the immutable review engine verifies all exact source semantics.
    No policy, scope, binding, archive, or submission is emitted.
    """
    reviewer.keys(row, reviewer.ROWS)
    ver.require(type(group) is inv.Group and group.lane == "independent_review"
                and group.id == row["id"] and group.subject == row["enterprise"]
                and group.digest == inv.canonical_digest(row)
                and type(row["metrics"]) is list and 0 < len(row["metrics"]) <= 20
                and type(row["source_refs"]) is list and len(row["source_refs"]) == len(group.pairs) == 1
                and isinstance(row["classification"], str) and isinstance(row["novelty"], str))
    ver.require(row["classification"]=="reported fact" and inv.NEW.fullmatch(row["novelty"]) is not None)
    for ref in row["source_refs"]:
        reviewer.keys(ref, ("source_id", "location"))
        reviewer.text(ref["source_id"]); reviewer.text(ref["location"])
    docket = normalise.docket(group, row, blob)
    ver.require(len(docket.measures) == len(row["metrics"])
                and all(f.role in {"routing", "source_dependency", "measurement"} for f in docket.fields)
                and set(docket.blockers) <= {"metric_source_link_requires_review"})
    chosen = []; review_refs = set(); lanes = set(); attributes=set(); scopes=set(); periods=set()
    for i, (metric, measure) in enumerate(zip(row["metrics"], docket.measures)):
        reviewer.keys(metric, reviewer.METRIC_KEYS)
        scope,period,_=handoff.validate_metric(metric,date.today())
        axis = tuple(reviewer.text(metric[k]) for k in reviewer.AXES)
        attr=(axis[0],period)
        ver.require(attr not in attributes)
        attributes.add(attr);scopes.add(scope);periods.add(period)
        pointer=("metrics",i,"value")
        ver.require(measure.pointer == pointer and measure.routing == "exact_candidate_scalar"
                    and tuple(ver.pointer(row,p) for p in measure.axes)==axis)
        sig=(group.sector,group.subject,*axis)
        eligible=[bindings[sig,pair] for pair in group.pairs if (sig,pair) in bindings]
        ver.require(len(eligible)==1)
        b=eligible[0]
        # Clean rows already carry canonical candidate axes; no legacy raw
        # aliases can be manufactured by an automatic coverage assertion.
        money=reviewer._money(b); structured=reviewer._structured(b)
        if money is not None or structured is not None:
            ver.require((money or structured).candidate_axes == axis)
        lanes.add("monetary" if b["unit"] in reviewer.factory.prep.CURRENCIES else "structured")
        chosen.append((pointer, axis, b))
        review_refs.add(b["review_ref"])
    ver.require(len(review_refs)==len(scopes)==len(periods)==1
                and { (b["url"],b["sha256"]) for _,_,b in chosen }==set(group.pairs))
    lane="mixed" if len(lanes)==2 else next(iter(lanes))
    p=policies.get((group.sector,group.subject,lane))
    ver.require(p is not None and p["version"]==vocabulary.policy_for_lane(lane)
                and len(chosen)<=p["max_atoms"])
    expected_axes=set(map(tuple,p["allowed_axes"]))
    for _,_,b in chosen:
        unit=reviewer.factory.prep.CURRENCIES.get(b["unit"],b["unit"])
        ver.require((b["scope"],b["field"],b["basis"],"actual",unit) in expected_axes)
    # All fields accounted for; there is no substantive/qualifier field in
    # this closed schema. Existing coverage validator rechecks this exactly.
    fields=[]
    for f in docket.fields:
        if f.role=="measurement":
            ver.require(f.name=="metrics")
            fields.append(dict(field=f.name,sha256=f.digest,disposition="all_measures",
                               atoms=list(range(len(chosen)))))
        else:
            fields.append(dict(field=f.name,sha256=f.digest,disposition="no_additional_claim",atoms=[]))
    proof=dict(group_sha256=group.digest,group_id=group.id,review_ref=next(iter(review_refs)),
        coverage=dict(docket_sha256=docket.digest,fields=fields),
        measures=[dict(value_pointer=list(pointer),raw_axes=list(axis),
                       binding={k:b[k] for k in ("field","scope","period","basis","unit","url","sha256")})
                  for pointer,axis,b in chosen])
    # The existing immutable implementation rechecks coverage, source
    # contexts, value equality, normalized signs/units and every dependency.
    plan=reviewer.legacy_plan_for(group,row,blob,proof,policies,bindings)
    receipt=ver.verify(group,row,plan.semantics,read_original)
    ver.require(receipt["matched_fields"]==len(chosen))
    return proof


def compile_batch(groups, rows, config, read_original, *, budget=10):
    """Propose at most ten eligible new group reviews in fair sector order.

    Configuration must come from the independent reviewer. Existing legacy
    proofs are not overwritten, re-issued or inferred. The read callback is
    caller-provided and may only access independently authorized originals.
    Results never constitute a new effective catalogue, policy or permission.
    """
    ver.require(type(budget) is int and 1<=budget<=10)
    # Public-only catalogue uses the existing public subject marker path;
    # no private identity lookup or credential is needed by this compiler.
    if config.get("schema")==reviewer.PUBLIC_SCHEMA:
        config,_=reviewer.public_catalogue(config)
    policies,bindings,existing=reviewer.legacy_catalogue(config)
    groups=tuple(groups)
    proofs=[];sectors={sector:Counter() for sector in inv.SECTORS};outcomes=Counter()
    attempts=0
    digest_counts=Counter(g.digest for g in groups)
    id_counts=Counter(g.id for g in groups)
    def count(group,key):
        outcomes[key]+=1;sectors[group.sector][key]+=1
    cache={}
    def cached(url,digest):
        pair=(url,digest)
        if pair not in cache:
            try:
                original=read_original(url,digest)
                ver.require(type(original) is bytes and 0<len(original)<=ver.MAX_ORIGINAL
                            and sha256(original).hexdigest()==digest)
                cache[pair]=original
            except (KeyError,ValueError,TypeError,OSError):
                cache[pair]=None
        ver.require(cache[pair] is not None)
        return cache[pair]
    for group in inv.fair_queue(groups):
        if digest_counts[group.digest]!=1 or id_counts[group.id]!=1:
            count(group,"duplicate_group_hold");continue
        if group.lane!="independent_review" or group.digest not in rows:
            count(group,"held_or_revalidation");continue
        if group.digest in existing:
            count(group,"existing_independent_proof_unchanged");continue
        row,blob=rows[group.digest]
        if type(row) is not dict or set(row)!=reviewer.ROWS:
            count(group,"legacy_or_nonclosed_group_hold");continue
        if attempts>=budget:
            count(group,"deferred_cycle_capacity");continue
        attempts+=1
        try:
            proof=compile_proof(group,row,blob,policies,bindings,cached)
        except (ver.ReviewHold,KeyError,ValueError,TypeError,AttributeError):
            count(group,"independent_review_hold");continue
        proofs.append(proof);count(group,"independently_verified_proposal")
    return dict(status="review_evidence_proposals_not_effective_catalogue",legacy_review_proposals=proofs,
                outcomes=dict(outcomes),sectors={s:dict(c) for s,c in sectors.items()},
                original_revisions_read=len(cache),attempted=attempts,
                production_authority=False,canonical_mutations=0)
