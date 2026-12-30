"""Proposed finite non-monetary factual vocabulary for the existing owner.

Independently verified facts can be rendered as Evidence/Observation pairs
for review of the protected append-only owner evolution. They cannot be
submitted by the current signed monetary lane. No writer, grant or alternate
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
PREDICATES={
    "registered_company_number":("identity","label","company_number"),
    "legal_entity_status":("identity","label","status"),
    "employees":("operations","decimal","people"),
    "operational_sites":("operations","decimal","sites"),
    "aircraft_fleet":("operations","decimal","aircraft"),
    "electricity_generation_capacity":("operations","decimal","MW"),
    "fixed_network_premises_passed":("technology","decimal","premises"),
    "data_centres":("technology","decimal","sites"),
    "contract_awards":("commercial","decimal","contracts"),
}
LABELS={"status":frozenset({"active","dissolved","in liquidation","administration","registered"})}


@dataclass(frozen=True)
class FactPlan:
    semantic: verify.Plan
    sources: tuple[SourceBinding,...]
    # Explicit exact candidate schema selectors for metric/scope/period/basis/unit
    candidate_axes: tuple
    # Scope/identity already verified by an existing owner, not a public slug.
    enterprise_id: str
    owner_axes: tuple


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
                      and len(plan.sources)==len(plan.candidate_axes)==len(plan.semantic.rules)<=20)
        verify.verify(group,row,plan.semantic,read_original)
        verify.require(inv.first(row,"enterprise","subject","profile","entity","profile_key")==group.subject)
        proposed=[];attributes=set();allowed={tuple(x) for x in plan.owner_axes}
        for rule,source,selectors in zip(plan.semantic.rules,plan.sources,plan.candidate_axes):
            domain,kind,unit=normalized(rule)
            verify.require(rule.subject==group.subject and type(source) is SourceBinding and source.pair==rule.source
                           and tuple(verify.pointer(row,p) for p in selectors)==(rule.field,rule.scope,rule.period,rule.basis,rule.unit))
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
            attr=f"{domain}.reported_facts.{rule.field}.{start}_to_{end}.actual"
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
                period_start=start,period_end=end,measurement_state="actual")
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
