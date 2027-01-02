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
    # Explicit actual/reported predicates; no generic KPI or arbitrary
    # attribute. Each still requires its exact scope, basis, owner axis,
    # source revision and independent review.
    "workforce_fte": ("operations", "decimal", "FTE"),
    "staff_turnover_rate": ("operations", "decimal", "percent"),
    "working_days_lost": ("operations", "decimal", "working days"),
    "incoming_calls": ("operations", "decimal", "million calls"),
    "answered_calls": ("operations", "decimal", "million calls"),
    "blocked_calls": ("operations", "decimal", "million calls"),
    "call_answer_rate": ("operations", "decimal", "percent"),
    "average_call_answer_wait": ("operations", "decimal", "seconds"),
    "service_timeliness_rate": ("operations", "decimal", "percent"),
    "reported_incidents": ("operations", "decimal", "incidents"),
    "public_bodies_overseen": ("governance", "decimal", "bodies"),
    "legal_bodies_consolidated": ("governance", "decimal", "legal bodies"),
    "major_programmes_overseen": ("operations", "decimal", "programmes"),
    "programme_assurance_reviews": ("operations", "decimal", "reviews"),
    "regulatory_reporting_interval": ("governance", "decimal", "months"),
    "regulatory_breach_reporting_deadline": ("governance", "decimal", "calendar days"),
    "regulatory_signoff_role_count": ("governance", "decimal", "role categories"),
    "regulatory_action_plan_update_interval": ("governance", "decimal", "quarters"),
    "assessment_question_count": ("governance", "decimal", "questions"),
    "assessment_required_correct_answers": ("governance", "decimal", "questions"),
    "assessment_completion_deadline": ("governance", "decimal", "working days"),
    "assessment_pass_mark": ("governance", "decimal", "percent"),
    "customer_count": ("commercial", "decimal", "customers"),
    "network_connections": ("technology", "decimal", "connections"),
    "market_share": ("commercial", "decimal", "percent"),
    # Distinct aviation populations, independently pinned by exact scope,
    # basis and denominator. Never reinterpret pre-existing generic shares.
    "direct_passenger_market_share": ("commercial", "decimal", "percent"),
    "low_cost_carrier_market_share": ("commercial", "decimal", "percent"),
    "ownership_stake": ("commercial", "decimal", "percent"),
    "operational_availability_rate": ("operations", "decimal", "percent"),
    "energy_availability": ("operations", "decimal", "GWh"),
    "system_incentive_adjustment": ("operations", "decimal", "MWh"),
    "funded_projects": ("operations", "decimal", "projects"),
    "completed_projects": ("operations", "decimal", "projects"),
    "active_projects": ("operations", "decimal", "projects"),
    "stopped_projects": ("operations", "decimal", "projects"),
    "project_applications": ("operations", "decimal", "projects"),
    "rejected_projects": ("operations", "decimal", "projects"),
    "reimbursable_cost_share": ("commercial", "decimal", "percent"),
    "workers_assured": ("operations", "decimal", "workers"),
    "workers_underpaid": ("operations", "decimal", "workers"),
    "procurement_bids_received": ("commercial", "decimal", "bids"),
    "complaints_received": ("operations", "decimal", "count"),
    "cases_opened": ("operations", "decimal", "cases"),
    "cases_closed": ("operations", "decimal", "cases"),
    "interventions_completed": ("operations", "decimal", "interventions"),
    "employers_contacted": ("operations", "decimal", "employers"),
    "sites_completed": ("operations", "decimal", "sites"),
}
LABELS = {"status": frozenset({"active", "dissolved", "in liquidation", "administration", "registered"})}
OBSERVATION_TYPE = 'reported_factual_attribute'
ATTRIBUTE_PREFIX = 'reported_facts.'
POLICY = 'li8-factual-append-only-v2'
JOINT_POLICY = 'li9-mixed-factual-append-only-v3'
CURRENCIES = frozenset({'GBP','USD','EUR'})
STRUCTURED_POLICIES = frozenset({POLICY,JOINT_POLICY})


def policy_for_lane(lane):
    return JOINT_POLICY if lane=='mixed' else POLICY if lane in ('monetary','structured') else None


def axis_lane(axis):
    return 'monetary' if axis[4] in CURRENCIES else 'structured'


def allowed_lanes(axes, version, lane):
    if not axes or not all(allowed_axis(a,version) for a in axes):
        return False
    if lane is None:
        return version!=JOINT_POLICY
    expected={'monetary','structured'} if lane=='mixed' else {lane}
    return version==policy_for_lane(lane) and {axis_lane(a) for a in axes}==expected


def lane_for_evidence(records):
    lanes={'structured' if 'fact_identity' in e else 'monetary' for e in records}
    require(bool(lanes))
    return 'mixed' if len(lanes)==2 else next(iter(lanes))


def lanes_overlap(left,right):
    # Mixed policies accept only genuinely mixed groups, never single-lane
    # groups. Distinct batch classes may coexist; global novelty still applies.
    return left==right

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
    if not (version in STRUCTURED_POLICIES and axis[1] in PREDICATES and PREDICATES[axis[1]][2] == axis[4]):
        return False
    if axis[4] == "percent" and ("; denominator: " not in axis[2] or not axis[2].split("; denominator: ",1)[1].strip()):
        return False
    if axis[1] in REGULATORY_REQUIREMENTS and not axis[2].startswith("stated regulatory requirement; "):
        return False
    return True

REGULATORY_REQUIREMENTS = frozenset({
    "regulatory_reporting_interval", "regulatory_breach_reporting_deadline",
    "regulatory_signoff_role_count", "regulatory_action_plan_update_interval",
    "assessment_question_count", "assessment_required_correct_answers",
    "assessment_completion_deadline", "assessment_pass_mark",
})
DECIMAL_UNITS = frozenset({"MW", "MWh", "GWh", "FTE", "percent", "million calls", "seconds", "working days"})


def validate_value(predicate, value, basis):
    _, kind, unit = PREDICATES[predicate]
    require(isinstance(value, str) and 0 < len(value) <= 32)
    if unit == "company_number":
        require(re.fullmatch("[A-Z0-9]{8}", value))
    elif unit == "status":
        require(value in LABELS[unit])
    else:
        signed = predicate == "system_incentive_adjustment"
        pattern = (r"-?" if signed else "") + r"(?:0|[1-9][0-9]{0,12})(?:\.[0-9]{1,8})?"
        require(re.fullmatch(pattern, value))
        number = Decimal(value)
        require(number.is_finite() and (signed or number >= 0)
                and (unit in DECIMAL_UNITS or number == number.to_integral_value()))
        if unit == "percent":
            # Explicit denominator and rate, never percentage points or
            # unspecified ratios. Preserve denominator in the owner axis.
            require(0 <= number <= 100 and "; denominator: " in basis
                    and bool(basis.split("; denominator: ", 1)[1].strip()))
    if predicate in REGULATORY_REQUIREMENTS:
        require(basis.startswith("stated regulatory requirement; "))
    return value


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
    validate_value(predicate, value, basis)
    attr = f'{ATTRIBUTE_PREFIX}{domain}.{predicate}.{start}_to_{end}.actual'
    require(row['affected_attribute'] == attr)
    return (row['enterprise_id'], scope, predicate, basis, period, 'actual', unit), value

def statement_for(subject,predicate,value,unit,kind,end):
    if predicate in REGULATORY_REQUIREMENTS:
        # The published existence of a requirement is factual; it is not
        # proof that the regulated enterprise complied or performed it.
        return f"The stated regulatory requirement for {subject} was {predicate.replace('_',' ')} {value} {unit} at {end}."
    return f"{subject} reported {predicate.replace('_',' ')} {value}" + (
        f" {unit}" if kind == "decimal" else "") + f" at {end}."


def validate(row):
    k, value = key(row)
    end = k[4].split('/')[-1]
    l = row['dot_lineage']
    subject = l['reported_subject']
    require(isinstance(subject, str) and 0 < len(subject) <= 120 and not re.search(r'[\r\n]', subject))
    require(l['scope'] == k[1] and l['basis'] == k[3] and l['period_start'] == k[4].split('/')[0]
            and l['period_end'] == end and l['measurement_state'] == 'actual')
    statement = statement_for(subject,k[2],value,k[6],row["fact_kind"],end)
    require(row['supported_claim'] == statement and date.fromisoformat(end) <= date.today()
            and date.fromisoformat(end) <= date.fromisoformat(row['publication_date']) <= date.fromisoformat(row['retrieval_date']) <= date.today())
    return k


def overlaps(left, right):
    """Immutable identifiers never get a conflicting alternate dated value."""
    if left[2]!=right[2]:
        # Legacy generic market share is ambiguous with either specialised
        # aviation measure; do not use a new predicate to evade that hold.
        specialised={'direct_passenger_market_share','low_cost_carrier_market_share'}
        if not ('market_share' in {left[2],right[2]} and bool({left[2],right[2]} & specialised)):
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
        'workforce_fte': ('fte','full-time equivalent','staff','workforce','headcount'),
        'staff_turnover_rate': ('staff turnover','employee turnover','attrition'),
        'call_answer_rate': ('answer rate','calls answered','call handling'),
        'average_call_answer_wait': ('answer wait','waiting time','call wait'),
        'incoming_calls': ('incoming calls','calls received','call volumes'),
        'answered_calls': ('answered calls','calls answered','call volumes'),
        'blocked_calls': ('blocked calls','calls blocked','call volumes'),
        'market_share': ('market share','share of market'),
        'direct_passenger_market_share': ('market share','share of market','direct passenger market share'),
        'low_cost_carrier_market_share': ('market share','share of market','low cost carrier market share'),
        'ownership_stake': ('ownership stake','shareholding','share acquisition'),
        'operational_availability_rate': ('availability','uptime'),
        'system_incentive_adjustment': ('incentive adjustment','performance adjustment'),
        'public_bodies_overseen': ('public bodies','oversight bodies'),
        'regulatory_reporting_interval': ('report frequency','reporting interval','oversight report'),
        'regulatory_breach_reporting_deadline': ('breach reporting','breach notification'),

    }
    return any(attribute.startswith(PREDICATES[p][0]+'.') or
               any(a in text or a.replace(' ','_') in attribute for a in (*alias.get(p, ()),p,p.replace('_',' ')))
               for p in predicates)
