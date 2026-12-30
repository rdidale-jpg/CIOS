"""Finite factual vocabulary shared by independent review and protected append.

Only explicit typed, dated, owner-scoped statements qualify. Nothing here
resolves Source rights, grants authority, writes memory or interprets prose.
"""
from datetime import date
from decimal import Decimal
import re

PREDICATES = {
    "registered_company_number": ("identity", "label", "company_number"),
    "legal_entity_status": ("identity", "label", "status"),
    "employees": ("operations", "decimal", "people"),
    "operational_sites": ("operations", "decimal", "sites"),
    "aircraft_fleet": ("operations", "decimal", "aircraft"),
    "electricity_generation_capacity": ("operations", "decimal", "MW"),
    "fixed_network_premises_passed": ("technology", "decimal", "premises"),
    "data_centres": ("technology", "decimal", "sites"),
    "contract_awards": ("commercial", "decimal", "contracts"),
}
LABELS = {"status": frozenset({"active", "dissolved", "in liquidation", "administration", "registered"})}
OBSERVATION_TYPE = 'reported_factual_attribute'
ATTRIBUTE_PREFIX = 'reported_facts.'
POLICY = 'li8-factual-append-only-v2'
MAX_GROUPS = 10
WINDOW_SECONDS = 600

def require(ok):
    if not ok:
        raise ValueError('Unsupported or ambiguous structured factual meaning')

def allowed_axis(axis, version):
    if axis[3] != 'actual':
        return False
    if axis[4] in ('GBP', 'USD', 'EUR'):
        return True
    return version == POLICY and axis[1] in PREDICATES and PREDICATES[axis[1]][2] == axis[4]

def key(row):
    predicate = row['fact_identity']
    domain, kind, unit = PREDICATES[predicate]
    require(row['fact_kind'] == kind and row['unit'] == unit and row['state'] == 'actual')
    scope, basis, period = row['enterprise_scope'], row['basis'], row['period']
    require(row['scope'] == scope and all(isinstance(s, str) and 0 < len(s) <= 300 and '*' not in s
                                        for s in (scope, basis)))
    parts = period.split('/')
    require(len(parts) == 1 or len(parts) == 2)
    start, end = parts[0], parts[-1]
    require(date.fromisoformat(start).isoformat() == start and date.fromisoformat(end).isoformat() == end
            and (start < end if len(parts) == 2 else start == end))
    value = row['fact_value']
    require(isinstance(value, str) and 0 < len(value) <= 32)
    if unit == 'company_number':
        require(re.fullmatch('[A-Z0-9]{8}', value))
    elif unit == 'status':
        require(value in LABELS[unit])
    else:
        require(re.fullmatch(r'(?:0|[1-9][0-9]{0,12})(?:\.[0-9]{1,8})?', value))
        number = Decimal(value)
        require(number.is_finite() and number >= 0 and (unit == 'MW' or number == number.to_integral_value()))
    attr = f'{ATTRIBUTE_PREFIX}{domain}.{predicate}.{start}_to_{end}.actual'
    require(row['affected_attribute'] == attr)
    return (row['enterprise_id'], scope, predicate, basis, period, 'actual', unit), value

def validate(row):
    k, value = key(row)
    end = k[4].split('/')[-1]
    l = row['dot_lineage']
    subject = l['reported_subject']
    require(isinstance(subject, str) and 0 < len(subject) <= 120 and not re.search(r'[\r\n]', subject))
    require(l['scope'] == k[1] and l['basis'] == k[3] and l['period_start'] == k[4].split('/')[0]
            and l['period_end'] == end and l['measurement_state'] == 'actual')
    statement = f"{subject} reported {k[2].replace('_', ' ')} {value}" + (
        f" {k[6]}" if row['fact_kind'] == 'decimal' else '') + f" at {end}."
    require(row['supported_claim'] == statement and date.fromisoformat(end) <= date.today()
            and date.fromisoformat(end) <= date.fromisoformat(row['publication_date']) <= date.fromisoformat(row['retrieval_date']) <= date.today())
    return k


def overlaps(left, right):
    """Immutable identifiers never get a conflicting alternate dated value."""
    if left[2]!=right[2]:
        return False
    if left[2]=='registered_company_number':
        return True
    a,b=left[4].split('/')[0],left[4].split('/')[-1]
    c,d=right[4].split('/')[0],right[4].split('/')[-1]
    return max(a,c)<=min(b,d)

def ambiguous_legacy(attribute, statement, predicates):
    attribute=str(attribute or '').casefold()
    text=str(statement or '').casefold()
    # Exact predicate aliases and legacy paths in the same relevant domain.
    # No semantic classifier is permitted to establish novelty.
    alias={
        'registered_company_number': ('company number','registration number','registered number','company id'),
        'legal_entity_status': ('legal status','company status','incorporation status'),
        'employees': ('employee','staff','headcount','workforce'),
        'operational_sites': ('site','location','facility'),
        'aircraft_fleet': ('aircraft','fleet'),
        'electricity_generation_capacity': ('generation capacity','megawatt','installed capacity'),
        'fixed_network_premises_passed': ('premises passed','network coverage'),
        'data_centres': ('data centre','data center','datacentre'),
        'contract_awards': ('contract award','awarded contract'),
    }
    return any(attribute.startswith(PREDICATES[p][0]+'.') or
               any(a in text or a.replace(' ','_') in attribute for a in (*alias[p],p,p.replace('_',' ')))
               for p in predicates)
