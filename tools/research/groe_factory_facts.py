"""Finite non-monetary factual preparation for the proposed v2 owner lane.

Independently verified facts can be rendered as Evidence/Observation pairs
and an unsigned complete delivery envelope; no signer, grant or alternate
executor. Free prose, relationships without resolved identity, PII,
hypotheses, recommendations, overwrites and certification remain outside it.
"""
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
import re
from cios.applications.flora.memory.models import stable_observation_fingerprint, stable_observation_id
from cios.applications.flora.blueprint_import.atomicity import validate_atomic_statement
from . import groe_factory_verify as verify, groe_factory_inventory as inv
from .groe_factory_delivery import SourceBinding


# Fixed factual predicate families; no arbitrary candidate attribute paths.
# The explicit owner approval of a predicate and scope is still separate.
from cios.applications.flora.memory.structured_facts import PREDICATES, LABELS, ATTRIBUTE_PREFIX


@dataclass(frozen=True)
class FactPlan:
    semantic: verify.Plan
    sources: tuple[SourceBinding,...]
    # Explicit exact candidate schema selectors for metric/scope/period/basis/unit
    candidate_axes: tuple
    # Scope/identity already verified by an existing owner, not a public slug.
    enterprise_id: str
    owner_axes: tuple
    candidate_axis_values: tuple = ()


def normalized(rule):
    if rule.field not in PREDICATES:
        raise verify.ReviewHold("Unknown independently governed factual predicate")
    domain,kind,unit=PREDICATES[rule.field]
    verify.require(rule.kind==kind and rule.unit==unit)
    return domain,kind,unit


def prepare(group,row,plan,read_original,*,checkpoint):
    """Return only proposed paired records and exact axes for an owner review.

    No general text parser; all values and semantic fields must be independently
    matched in the original source. Complete groups only. Existing approval,
    signed receipt and source operation schemas remain deliberately unchanged.
    """
    try:
        verify.require(type(plan) is FactPlan and re.fullmatch(r"[0-9a-f]{40}",checkpoint)
                      and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,127}",plan.enterprise_id)
                      and plan.enterprise_id!="workspace-all"
                      and len(plan.sources)==len(plan.candidate_axes)==len(plan.semantic.rules)<=20
                      and (not plan.candidate_axis_values or len(plan.candidate_axis_values)==len(plan.semantic.rules)))
        verify.verify(group,row,plan.semantic,read_original)
        verify.require(inv.first(row,"enterprise","subject","profile","entity","profile_key")==group.subject)
        proposed=[];attributes=set();allowed={tuple(x) for x in plan.owner_axes}
        for i,(rule,source,selectors) in enumerate(zip(plan.semantic.rules,plan.sources,plan.candidate_axes)):
            domain,kind,unit=normalized(rule)
            verify.require(rule.subject==group.subject and type(source) is SourceBinding and source.pair==rule.source)
            verify.candidate_axes_match(row,selectors,rule,source.label,
                                        plan.candidate_axis_values[i] if plan.candidate_axis_values else None)
            if "/" in rule.period:
                start,end=rule.period.split("/")
                verify.require(date.fromisoformat(start)<date.fromisoformat(end)<=date.today())
            else:
                start=end=rule.period
                verify.require(date.fromisoformat(end)<=date.today())
            verify.require(date.fromisoformat(source.published)<=date.fromisoformat(source.retrieved)<=date.today())
            v=verify.normal(verify.pointer(row,rule.candidate_pointer),kind)
            if unit=="company_number":
                verify.require(bool(re.fullmatch(r"[A-Z0-9]{8}",v)))
            elif unit=="status":
                verify.require(v in LABELS[unit])
            else:
                verify.require(isinstance(v,Decimal) and v>=0 and abs(v.adjusted())<=12
                               and (unit=="MW" or v==v.to_integral_value()))
            value=format(v,"f") if isinstance(v,Decimal) else v
            axis=(rule.scope,rule.field,rule.basis,"actual",unit)
            verify.require(axis in allowed)
            attr=f"{ATTRIBUTE_PREFIX}{domain}.{rule.field}.{start}_to_{end}.actual"
            verify.require(attr not in attributes);attributes.add(attr)
            # Fixed, minimal independently expressed atomic statement. In this
            # proposed schema current model value is the exact atomic statement;
            # the structured fact value is retained in Evidence for comparison.
            statement=f"{rule.subject} reported {rule.field.replace('_',' ')} {value}"+(f" {unit}" if kind=="decimal" else "")+f" at {end}."
            verify.require(len(statement)<=400 and validate_atomic_statement(statement).atomic)
            eid="EVID-FACT-"+inv.canonical_digest([plan.enterprise_id,axis,rule.period,source.pair,source.locator,value])[:24].upper()
            fp=stable_observation_fingerprint(plan.enterprise_id,"reported_factual_attribute",statement,attr,end)
            lineage=dict(dot_checkpoint=checkpoint,dot_file=group.path,dot_group_id=group.id,
                dot_group_sha256=group.digest,source_url=source.pair[0],source_revision=source.pair[1],
                source_locator=source.locator,source_reported_label=source.label,publisher=source.publisher,
                published=source.published,retrieved_at=source.retrieved,scope=rule.scope,basis=rule.basis,
                period_start=start,period_end=end,measurement_state="actual",reported_subject=rule.subject)
            e=dict(evidence_id=eid,enterprise_id=plan.enterprise_id,source_url=source.pair[0],page_range=source.locator,
                publication_date=source.published,retrieval_date=source.retrieved,supported_claim=statement,
                scope=rule.scope,enterprise_scope=rule.scope,affected_attribute=attr,fact_identity=rule.field,
                fact_kind=kind,fact_value=value,unit=unit,basis=rule.basis,period=rule.period,state="actual",dot_lineage=lineage)
            o=dict(observation_id=stable_observation_id(fp),observation_fingerprint=fp,enterprise_id=plan.enterprise_id,
                observation_type="reported_factual_attribute",atomic_statement=statement,observation_date=end,
                collection_date=source.retrieved,affected_attribute=attr,supporting_evidence_ids=[eid],
                scope=rule.scope,effective_period=rule.period,human_provenance=dict(dot_lineage=lineage,scope=rule.scope,
                    effective_period=rule.period))
            proposed.append((e,o))
        return {"status":"protected_owner_evolution_required","pairs":proposed,"authority":False}
    except (KeyError,TypeError,ValueError,AttributeError,ArithmeticError):
        return {"status":"HOLD","pairs":[],"authority":False}


def prepare_envelope(group,row,plan,read_original,*,checkpoint,blob,scope,policy_id,confidence,valid_until):
    """Construct exact unsigned v2 archive; reviewer trust must be independent."""
    from datetime import datetime, timezone, timedelta
    import base64, io, zipfile
    from hashlib import sha256
    from cios.applications.flora import integration_delivery as d
    from cios.applications.flora.memory import structured_facts as vocabulary
    verify.require(d._commit(blob) and d._id(policy_id) and d._id(plan.semantic.semantic_review_ref)
                   and set(scope)=={"owner_id","workspace_id","enterprise_id"}
                   and all(d._id(x) for x in scope.values()) and scope["enterprise_id"]==plan.enterprise_id
                   and inv.first(row,"id","observation_id","group_id")==group.id
                   and group.path.startswith(inv.ROOT) and group.path.endswith("-observations.json")
                   and type(confidence) is int and 0<=confidence<=100)
    proposed=prepare(group,row,plan,read_original,checkpoint=checkpoint)
    verify.require(proposed["status"]=="protected_owner_evolution_required" and 0<len(proposed["pairs"])<=20)
    records={"evidence":[],"observation":[]}
    hashes=[]; deps=set()
    for e,o in proposed["pairs"]:
        vocabulary.validate(e)
        o=dict(o,confidence=confidence)
        hashes.append(d._digest(e))
        deps.add((e["source_url"],e["dot_lineage"]["source_revision"]))
        records["evidence"].append(dict(external_id=e["evidence_id"],record_class="evidence",truth_class="evidence_backed",payload=e))
        records["observation"].append(dict(external_id=o["observation_id"],record_class="observation",truth_class="observed",payload=o))
    verify.require(deps==set(group.pairs))
    files={f"records/{kind}.ndjson":b"".join(d.canonical_bytes(r)+b"\n" for r in rows) for kind,rows in records.items()}
    manifest=dict(package_id="li8-"+inv.canonical_digest([checkpoint,group.id,plan.enterprise_id])[:24],
        package_version="1.0.0",enterprise_id=plan.enterprise_id,profile_version="1.0",
        files=[dict(path=p,sha256=sha256(b).hexdigest(),required=True) for p,b in files.items()],
        record_sets=[dict(record_class=kind,path=f"records/{kind}.ndjson",count=len(hashes),required=True) for kind in records])
    stream=io.BytesIO()
    with zipfile.ZipFile(stream,"w") as z:
        for filename,data in [("blueprint_manifest.json",d.canonical_bytes(manifest)),*files.items()]:
            z.writestr(zipfile.ZipInfo(filename,date_time=(2026,1,1,0,0,0)),data)
    content=stream.getvalue()
    verify.require(len(content)<=d.MAX_ARCHIVE_BYTES)
    now=datetime.now(timezone.utc);end=d._time(valid_until)
    verify.require(now<end<=now+timedelta(days=30))
    base=dict(schema=d.SCHEMA,issuer_role="review",issued_at=now.isoformat().replace("+00:00","Z"),
              expires_at=min(end,now+timedelta(minutes=10)).isoformat().replace("+00:00","Z"))
    review=base|dict(kind="reviewed_group",checkpoint=checkpoint,group_id=group.id,group_sha256=group.digest,
        archive_sha256=sha256(content).hexdigest(),scope=scope,dependencies=[dict(url=u,sha256=h) for u,h in sorted(deps)],
        claim_fingerprints=sorted(hashes),repository=d.REPO,repository_id=d.REPO_ID,research_pr=d.RESEARCH_PR,
        research_blob=blob,research_path=group.path,complete_group=True,review_reference=plan.semantic.semantic_review_ref,
        policy_id=policy_id,fact_lane="structured")
    queue=base|dict(kind="bounded_cycle",groups=[dict(checkpoint=checkpoint,group_id=group.id,scope=scope,
        policy_id=policy_id,priority=min(3,group.priority+1))])
    return dict(review=review,queue=queue,offer=None,archive=base64.b64encode(content).decode())
