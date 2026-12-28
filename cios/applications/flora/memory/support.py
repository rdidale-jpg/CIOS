"""Effective trust from the existing Observation/Evidence owners.

The durable model is historical projection. Current support is checked at
read time against owner lifecycle state. No canonical record is rewritten,
no trust is promoted, and no audience permission is conferred by this view.
"""
from __future__ import annotations

from datetime import date
from .models import Observation


def observation_active(obs: Observation, cutoff: date) -> bool:
    if (obs.lifecycle_state not in {'accepted', 'Validated'} or obs.retired_at
            or any(word in obs.freshness.casefold() for word in
                   ('expired', 'retired', 'superseded', 'withdrawn'))):
        return False
    try:
        return date.fromisoformat(obs.observation_date[:10]) <= cutoff
    except (TypeError, ValueError):
        return False


def effective_model(model, observations, evidence, *, cutoff=None):
    """Mark unsupported current values on a detached Model; never reinstate.

    Evidence within one Observation is conjunctive unless the canonical
    owner has created independently supported equivalent Observations.
    Historical/superseded/conflicting values cannot corroborate a current
    value. Source permission and public eligibility remain independent.
    """
    from copy import deepcopy
    from decimal import Decimal, InvalidOperation
    from .service import _financial_model_value
    from ..blueprint_import.mapping import evidence_is_current
    from ..live.source_registry import canonical_enterprise_id

    cutoff = cutoff or date.today()
    result = deepcopy(model)
    rows = [o for o in observations if o.enterprise_id == model.enterprise_id]
    by_id = {o.observation_id: o for o in rows}
    ev_by_id = {str(r.get('evidence_id')): r for r in evidence}
    def owner_ok(row):
        return canonical_enterprise_id(str(row.get('enterprise_id') or row.get('canonical_enterprise_id') or row.get('organisation') or '')) == model.enterprise_id

    # Source eligibility is checked once per referenced Evidence, even if
    # two attributes refer to it. No request-spanning cache.
    active_evidence = {}
    def accepted(ref):
        if ref not in active_evidence:
            row = ev_by_id.get(ref)
            active_evidence[ref] = bool(row and owner_ok(row) and evidence_is_current(row))
        return active_evidence[ref]

    def active(obs):
        return observation_active(obs, cutoff) and bool(obs.supporting_evidence_ids) and all(
            accepted(ref) for ref in obs.supporting_evidence_ids)

    def same_value(obs, attr):
        if obs.observation_type == 'financial_metric_reported':
            raw = _financial_model_value(obs.atomic_statement)
            try:
                return Decimal(str(raw)) == Decimal(str(attr.current_value))
            except InvalidOperation:
                return False
        return str(attr.current_value) == obs.atomic_statement

    for key, attr in result.attributes.items():
        if attr.trust_state != 'trusted':
            continue
        # Explicitly human-supplied facts have a different authority owner.
        # Do not reinterpret their provenance as Source-backed observations.
        if attr.provenance_type not in {'evidence-backed','evidence_curated'}:
            continue
        current = [by_id[oid] for oid in attr.observation_ids if oid in by_id
                   and by_id[oid].affected_attribute == key
                   and attr.last_observed_date in {by_id[oid].observation_date, by_id[oid].last_confirmed_date}
                   and same_value(by_id[oid], attr)]
        # The existence of an explicit later accepted supersession makes the
        # predecessor historical irrespective of current successor support.
        superseded = {o.supersedes_observation_id for o in rows if
                      o.affected_attribute == key and observation_active(o, cutoff)
                      and o.supersedes_observation_id}
        current = [o for o in current if o.observation_id not in superseded]
        # Multiple scopes or effective periods represented by one attribute
        # are ambiguous, not independently interchangeable corroboration.
        scopes = {(str(o.human_provenance.get('scope') or ''),
                   str(o.human_provenance.get('effective_period') or o.observation_date))
                  for o in current}
        if len(scopes) != 1 or not any(active(o) for o in current):
            attr.trust_state = 'support_unavailable'
            attr.freshness = 'support_unavailable'
    return result
