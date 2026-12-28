"""Read-only scoped financial claim comparison for Blueprint reviewers.

Advisory results are NOT canonical mappings, Source decisions, or approvals.
Only compare explicit structured observations backed by the supplied trusted
inventory. Never infer an entity from its public route or a metric from prose.
"""
from datetime import date
from decimal import Decimal, InvalidOperation


def claim_key(row):
    names = ('enterprise_id','enterprise_scope','metric_identity','accounting_basis',
             'period','state','currency')
    if any(not isinstance(row.get(k), str) or not row[k].strip() for k in names):
        raise ValueError('Explicit owner, scope, metric, accounting basis, period, state and currency required')
    start, end = row['period'].split('/')
    if date.fromisoformat(start) > date.fromisoformat(end):
        raise ValueError('Invalid period')
    if row['state'] not in {'actual','pro_forma','target','forecast'}:
        raise ValueError('Unknown measurement state')
    if row['currency'] not in {'GBP','USD','EUR'}:
        raise ValueError('Unmapped currency')
    amount = Decimal(str(row['normalised_amount']))
    if not amount.is_finite():
        raise ValueError('Non-finite amount')
    return tuple(row[k] for k in names), amount


def source_key(row):
    provenance = row.get('dot_lineage') or {}
    keys = (row.get('source_url'), provenance.get('source_revision'), row.get('page_range'))
    if (not all(isinstance(k, str) and k.strip() for k in keys)
            or len(keys[1]) != 64 or any(c not in '0123456789abcdef' for c in keys[1])
            or provenance.get('source_url') != keys[0]):
        return None
    return keys


def compare(candidate, *, enterprise_id, effective_model, observations, evidence):
    """Compare within explicit, authorised owner slice, without mutation.

    'No scoped match' is not proof of novelty. Incomplete, stale or ambiguous
    canonical lineage always goes to review rather than auto-create.
    """
    from .support import observation_active
    from ..research_intelligence.source_lifecycle import current_support as evidence_is_current
    result = {'disposition':'unresolved','matched_observations':[], 'matched_evidence':[],
              'canonical_mutation_allowed':False,'source_approval':False}
    try:
        key, value = claim_key(candidate)
    except (KeyError, ValueError, InvalidOperation, TypeError):
        return result | {'reason':'Incomplete or untyped candidate claim'}
    if not enterprise_id or key[0] != enterprise_id or effective_model.enterprise_id != enterprise_id:
        return result | {'reason':'Explicit canonical owner binding required'}
    rows = {row.get('evidence_id'):row for row in evidence if row.get('enterprise_id')==enterprise_id}
    matches, uncertain, near = [], [], set()
    for obs in observations:
        if obs.enterprise_id!=enterprise_id or obs.observation_type!='financial_metric_reported':
            continue
        attr = effective_model.attributes.get(obs.affected_attribute)
        if not attr or obs.observation_id not in attr.observation_ids:
            continue
        for ref in obs.supporting_evidence_ids:
            row=rows.get(ref)
            if not row:
                if obs.affected_attribute==candidate.get('affected_attribute'):
                    uncertain.append(obs.observation_id)
                continue
            try:
                other, amount=claim_key(row)
            except (KeyError, ValueError, InvalidOperation, TypeError):
                if (obs.affected_attribute==candidate.get('affected_attribute')
                        or row.get('metric_identity')==key[2]):
                    uncertain.append(obs.observation_id)
                continue
            if other != key:
                if other[2]==key[2]:
                    for index,label in ((1,'different_reporting_scope'),(3,'different_accounting_basis'),
                                        (4,'different_period'),(5,'different_measurement_state'),(6,'different_currency')):
                        if other[index]!=key[index]:
                            near.add(label)
                continue
            try:
                model_value_matches = amount == Decimal(str(attr.current_value))
            except InvalidOperation:
                model_value_matches = False
            valid = (model_value_matches and attr.trust_state=='trusted' and attr.contradiction_state=='none'
                     and observation_active(obs, date.today()) and evidence_is_current(row)
                     and obs.human_provenance.get('scope')==key[1]
                     and obs.human_provenance.get('effective_period')==key[4]
                     and attr.last_observed_date in {obs.observation_date,obs.last_confirmed_date})
            if not valid:
                uncertain.append(obs.observation_id)
                continue
            matches.append((obs.observation_id, ref, amount, source_key(row)))
    if uncertain:
        return result | {'reason':'Potential matching canonical lineage is incomplete, disputed or non-current',
                         'review_observations':sorted(set(uncertain))}
    if not matches:
        return result | {'disposition':'no_scoped_match_in_supplied_inventory',
                         'reason':'Not proof of novelty; validate inventory completeness and Source use',
                         'near_matches':sorted(near)}
    result.update(matched_observations=sorted({m[0] for m in matches}),
                  matched_evidence=sorted({m[1] for m in matches}))
    if any(m[2]!=value for m in matches):
        return result | {'disposition':'conflicting_value_review','reason':'Same typed scope and period, divergent value'}
    exact=source_key(candidate)
    if exact is not None and any(m[3]==exact for m in matches):
        return result | {'disposition':'exact_claim_and_source_candidate','reason':'Explicit typed equality; owner mapping still required'}
    return result | {'disposition':'corroborating_claim_candidate','reason':'Same typed value; new or unresolved source occurrence'}
