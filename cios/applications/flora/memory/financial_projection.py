"""Validate typed DOT financial values from accepted canonical Evidence.

No new record owner, schema, source grant or prose extractor. Older model
paths retain their established interpretation; revision-bound structured
DOT claims may not silently fall back to prose or a caller-supplied amount.
"""
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation, localcontext
import re

from .claim_reconciliation import claim_key, source_key
from ..research_intelligence.source_lifecycle import current_support

_PATH = re.compile(r'financial_performance\.metrics\.([a-z0-9_]+)\.(\d{4}-\d{2}-\d{2})_to_(\d{4}-\d{2}-\d{2})\.(actual|pro_forma|target|forecast)')
_SCALES = {'units': 0, 'thousand': 3, 'thousands': 3, 'million': 6,
           'millions': 6, 'billion': 9, 'billions': 9}


@dataclass(frozen=True)
class TypedProjection:
    key: tuple[str, ...]
    amount: str
    display: str


def _decimal(value):
    if not isinstance(value, (str, int)) or isinstance(value, bool):
        raise ValueError('A finite exact decimal string or integer is required')
    number = Decimal(value)
    if not number.is_finite() or len(number.as_tuple().digits) > 100 or abs(number.adjusted()) > 100:
        raise ValueError('Unbounded financial amount')
    return number


def _format(value):
    raw = format(value, 'f')
    return (raw.rstrip('0').rstrip('.') if '.' in raw else raw) if value else '0'


def uses_typed_dot(observation, rows):
    if observation.observation_type != 'financial_metric_reported':
        return False
    lineage = [observation.human_provenance.get('dot_lineage')]
    lineage.extend(row.get('dot_lineage') for row in rows if isinstance(row, dict))
    # Historical short-path owner projections are not reinterpreted. A real
    # checkpoint, including a malformed one, or an explicit dated DOT axis
    # enters the strict contract; never fall back on a failed validation.
    return any(isinstance(item, dict) and 'dot_checkpoint' in item for item in lineage) or (
        bool(_PATH.fullmatch(observation.affected_attribute)) and any(item is not None for item in lineage))


def typed_dot_projection(observation, rows, *, require_current=True):
    """Return a single agreeing typed value, None for non-DOT legacy claims.

    Every referenced Evidence ID must resolve exactly once. All typed axes
    and amounts must agree. Source lifecycle is conjunctive; an inactive
    historic value can be examined for retirement but cannot become current.
    """
    rows = [row for row in rows if isinstance(row, dict) and row.get('evidence_id') in observation.supporting_evidence_ids]
    if not uses_typed_dot(observation, rows):
        return None
    match = _PATH.fullmatch(observation.affected_attribute)
    if (not match or not observation.supporting_evidence_ids
            or len(set(observation.supporting_evidence_ids)) != len(observation.supporting_evidence_ids)) or observation.provenance_type not in {
            'evidence-backed', 'evidence_curated'}:
        raise ValueError('DOT financial projection requires an exact supported metric axis')
    metric, start, end, state = match.groups()
    if observation.observation_date != end:
        raise ValueError('DOT observation date must equal the reporting period end')
    hp = observation.human_provenance
    period = start + '/' + end
    if not hp.get('scope') or hp.get('effective_period') != period:
        raise ValueError('DOT observation scope and period are required')
    values = []
    source_keys = set()
    for ref in observation.supporting_evidence_ids:
        hits = [row for row in rows if isinstance(row, dict) and row.get('evidence_id') == ref]
        if len(hits) != 1:
            raise ValueError('Missing or ambiguous typed supporting Evidence')
        row = hits[0]
        try:
            key, normalized = claim_key(row)
            normalized = _decimal(row['normalised_amount'])
            lineage = row.get('dot_lineage')
            if not isinstance(lineage, dict):
                raise ValueError('Typed Evidence requires structured DOT lineage')
            source = source_key(row)
            expected = (observation.enterprise_id, hp['scope'], metric, period, state)
            if (key[0], key[1], key[2], key[4], key[5]) != expected:
                raise ValueError('Typed Evidence axis differs from the Observation')
            if any(row[k] != observation.enterprise_id for k in ('canonical_enterprise_id', 'organisation') if k in row):
                raise ValueError('Typed Evidence owner differs')
            if 'affected_attribute' in row and row['affected_attribute'] != observation.affected_attribute:
                raise ValueError('Typed Evidence attribute differs')
            if row.get('supported_claim') != observation.atomic_statement:
                raise ValueError('Typed Evidence does not support this exact atomic statement')
            if not source or (require_current and not current_support(row)):
                raise ValueError('Missing or non-current exact Source support')
            for field, expected_value in (('scope', key[1]), ('basis', key[3]),
                    ('period_start', start), ('period_end', end), ('measurement_state', state),
                    ('source_locator', source[2])):
                if field in lineage and lineage[field] != expected_value:
                    raise ValueError('Inconsistent DOT Evidence lineage')
            scale = row.get('reported_scale')
            reported = _decimal(row.get('reported_amount'))
            if scale not in _SCALES:
                raise ValueError('Unknown reported currency scale')
            with localcontext() as ctx:
                ctx.prec = 220
                if reported.scaleb(_SCALES[scale]) != normalized:
                    raise ValueError('Reported and normalized amounts differ')
            # Derive display from the exact typed value, never arbitrary prose.
            symbol = {'GBP':'£','USD':'US$','EUR':'€'}[key[6]]
            suffix = {0:'',3:'k',6:'m',9:'bn'}[_SCALES[scale]]
            display = symbol + _format(reported) + suffix
            if 'display_value' in row:
                shown = row['display_value']
                if not isinstance(shown, str) or shown.replace(',', '').replace(' ', '') != display:
                    raise ValueError('Typed financial display differs from reported amount or currency')
            values.append(TypedProjection(key, _format(normalized), display))
            source_keys.add(source)
        except (KeyError, TypeError, InvalidOperation, ArithmeticError) as exc:
            raise ValueError('Invalid typed DOT Evidence') from exc
    if not values or len({(v.key, v.amount) for v in values}) != 1:
        raise ValueError('Conflicting typed Evidence in one Observation')
    binding = hp.get('dot_lineage')
    if isinstance(binding, dict) and 'source_url' in binding and 'source_revision' in binding:
        if not any(s[:2] == (binding['source_url'], binding['source_revision']) for s in source_keys):
            raise ValueError('Observation Source lineage is not supported')
    return values[0]
