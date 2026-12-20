"""Evidence-gated editorial scenarios. Arithmetic is illustrative and read-only."""
from dataclasses import dataclass
from decimal import Decimal
from html import escape

from .mundara_executive import measures


@dataclass(frozen=True)
class Scenario:
    title: str
    evidence: tuple[str, ...]
    lanes: tuple[tuple[str, str, str, str], ...]
    conversation: str
    addressability: str
    sensitivity: tuple[str, int, int, str]


SCENARIOS = {
    'lloyds': Scenario(
        'Decide where to scale assisted banking',
        ('ie1-bank-cost', 'ie1-bank-investment'),
        (
            ('Customer journeys', 'Measure servicing and acquisition separately from group income.',
             'Give colleagues an auditable assistant for well-defined service journeys.',
             'Prove identification, handoffs and human override before increasing coverage.'),
            ('Risk and operations', 'Reconcile operating costs, remediation and investment on comparable bases.',
             'Run service and risk decisions from shared controls with a staffed fallback.',
             'Agree impact tolerances and prove recovery on one regulated service before scaling.'),
            ('Investment capacity', 'Quarterly investment trends do not establish a service-level budget.',
             'Fund reusable controls and data products through measured programme increments.',
             'Use cost per resolved case and control losses to test the business case.'),
        ),
        'Ask Group operations, the business owner and second-line risk who owns the trade-off between cost to serve, '
        'customer outcomes and recovery. Ask Finance to confirm which capacity savings could be realised.',
        'Test one service boundary and compare internal delivery, incumbent capability and specialist assurance. '
        'Verify the executive sponsor, budget, procurement route and unallocated work before progressing.',
        ('Assume 100,000 eligible cases at £12 variable cost per case. Illustrate 2%, 5% and 8% less variable effort.',
         100_000, 12, 'GBP gross effort equivalent'),
    ),
    'easyjet': Scenario(
        'Link airline recovery to the economics of the journey',
        ('ie1-air-holidays', 'ie1-air-channel', 'ie1-air-recovery', 'ie1-air-network'),
        (
            ('Demand and distribution', 'Airline app share and Holidays app share describe different booking populations.',
             'Use AI-assisted journey guidance to connect sales, ancillary choices and service with consent.',
             'Measure incremental contribution by cohort. Protect privacy and keep distribution costs visible.'),
            ('Network and aircraft', 'Utilisation and disruption response answer different operating questions.',
             'Join capacity planning and recovery in an operating desk with decision support and a staffed fallback.',
             'Require common flight and booking identifiers, crew and airport constraints, and an override path.'),
            ('Recovery and retention', 'Reported self-service provides context without measuring assisted exceptions.',
             'Resolve routine journeys automatically inside approved entitlements and route exceptions to colleagues.',
             'Compare repeat contacts, time to recovery and customer outcomes across matched disruptions.'),
        ),
        'Ask airline Operations and Customer Service who owns the end-to-end recovery decision. Ask Holidays Finance '
        'to validate contribution separately before combining any benefits.',
        'Screen assisted recovery and exception routing for work outside incumbent scope. Establish whether existing '
        'systems can deliver it and whether a named operating owner has an authorised route to buy.',
        ('Assume 100,000 disrupted bookings with £8 of avoidable handling cost each. Illustrate prevention in 2%, 5% and 8%.',
         100_000, 8, 'GBP gross handling cost equivalent'),
    ),
    'defra': Scenario(
        'Make policy-to-payment performance inspectable',
        ('ie1-rpa-kpi', 'ie1-rpa-closure'),
        (
            ('Scheme change', 'An SFI closure and application messages increased avoidable enquiries.',
             'Version scheme rules, notices and delivery controls together with AI-assisted change review.',
             'Defra policy signs off rules and RPA delivery rehearses changes before opening or closing a window.'),
            ('Eligibility and decisions', 'Governance depends on the exact scheme and reporting clock.',
             'Give caseworkers evidence-linked assistance and keep human authority for eligibility and exceptions.',
             'Prove traceability, accuracy and repeatable appeal handling. Keep expert review for ambiguous cases.'),
            ('Payments and assurance', 'SFI due-month and Countryside Stewardship deadline measures cover different obligations.',
             'Connect casework, payments and service feedback in a governed operational record.',
             'Track due-month payments, avoidable contacts and audit exceptions on the same cohort.'),
        ),
        'Ask the RPA Accounting Officer and the Defra policy sponsor who can approve a change to an SFI rule, '
        'who owns delivery recovery, and which payment accuracy and audit checks cannot deteriorate.',
        'Test the boundary between the policy owner, the delivery agency and existing support. Ask for a published or '
        'authorised buyer instruction before treating a service gap as external work.',
        ('Assume 10,000 payments on the same SFI due-month basis. Illustrate recovery of 2%, 5% and 8% of late payments.',
         10_000, 1, 'additional on-time payments'),
    ),
}

# A related watch or allocated programme is context for a decision, never a new match.
SIGNALS = {'ll-frontier': 'lloyds', 'ie1-bank-fraud': 'lloyds',
           'ie1-air-recovery': 'easyjet', 'ej-dhl': 'easyjet', 'r4-rpa-service': 'defra'}

STYLE = """
<style>
.reinvention {margin:1.25rem 0 1.8rem}
.reinvention>h3,.reinvention>header h3{font:clamp(1.45rem,3vw,2rem)/1.16 Georgia,serif;margin:.3rem 0}
.reinvention-map {list-style:none;padding:0;margin:1rem 0;display:grid;gap:.65rem}
.reinvention-map li {border:1px solid #cad4c7;border-radius:10px;overflow:hidden;min-width:0}
.reinvention-map h4{margin:0;padding:.65rem .85rem;background:#edf0e4}
.reinvention-map li dl{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,170px),1fr));gap:.65rem;margin:0;padding:.75rem}
.reinvention-map li dl div{min-width:0}
.reinvention-map li .future{padding:.45rem .65rem;border-left:3px solid #537b58;background:#f0f3e8}
.reinvention .scenario-steps{background:#f3eee0;padding:.75rem 1rem;border-radius:8px;margin-block:1rem}
.reinvention .scenario-steps dt{font-size:.9rem}
.reinvention .scenario-steps dd{font:1.2rem Georgia,serif}
.reinvention details{margin-block:.8rem}
</style>
"""


def _basis(enterprise, fact):
    labels = {
        'lloyds': ('Operating costs 2026', 'Net income 2026'),
        'easyjet': ('Headline EBIT H1 FY26', 'Revenue H1 FY26'),
        'defra': ('SFI due-month actual', 'SFI due-month target'),
    }
    metrics = {m['label']: m for m in fact['metrics']}
    pair = [metrics.get(label) for label in labels[enterprise]]
    if any(metric is None for metric in pair):
        return (), None
    a, b = pair
    left, right = Decimal(str(a['value'])), Decimal(str(b['value']))
    values = [(row['label'], f"{row['value']} {row['unit']}") for row in pair]
    if enterprise == 'defra' and a['unit'] == b['unit'] == '%' and 0 <= left <= right <= 100:
        gap = right - left
        return values + [('Calculated gap to target', f'{gap:.1f} percentage points')], (100-left)/100
    if enterprise != 'defra' and a['unit'] == b['unit'] == 'GBP million' and 0 <= left and right > 0:
        ratio = left / right * 100
        label = 'Operating costs / net income' if enterprise == 'lloyds' else 'Holidays headline EBIT margin'
        values.append((f'{label} (calculated)', f'{ratio:.1f}%'))
        return values, Decimal(1)
    return (), None


def foresight(enterprise, facts, fact_card):
    scenario = SCENARIOS.get(enterprise)
    if scenario is None:
        return ''
    indexed = {fact['id']: fact for fact in facts}
    if not all(key in indexed for key in scenario.evidence):
        return ''
    basis, eligible = _basis(enterprise, indexed[scenario.evidence[0]])
    if eligible is None:
        return ''
    lanes = ''.join(
        f'<li><h4>{escape(label)}</h4><dl><div><dt>Operating constraint</dt><dd>{escape(current)}</dd></div>'
        f'<div class="future"><dt>Future model to test</dt><dd>{escape(future)}</dd></div>'
        f'<div><dt>Dependency before scaling</dt><dd>{escape(control)}</dd></div></dl></li>'
        for label, current, future, control in scenario.lanes
    )
    formula, volume, unit_cost, unit = scenario.sensitivity
    impact = measures((f'{change}% sensitivity', f'{round(volume * eligible * unit_cost * change/100):,} {unit}')
                      for change in (2, 5, 8))
    return (STYLE + '<section class="reinvention" aria-label="Enterprise reinvention">'
            '<header><p class="kicker">Three-to-five-year working scenario</p>'
            f'<h3>{escape(scenario.title)}</h3></header>'
            + measures(basis)
            + '<ol class="reinvention-map" aria-label="Operating model choices">' + lanes + '</ol>'
            '<section class="scenario-steps"><h4>Value sensitivity · illustrative assumptions</h4>'
            f'<p>{escape(formula)}</p>' + impact
            + '<p>Programme cost is unpriced. Net enterprise value requires implementation, operating and control costs. '
            'Any supplier contract value is a separate procurement question.</p></section>'
            f'<h4>Executive decision</h4><p>{escape(scenario.conversation)}</p>'
            f'<h4>Commercial investigation</h4><p>{escape(scenario.addressability)}</p>'
            '<details><summary>Evidence behind this scenario</summary>'
            + ''.join(fact_card(indexed[key]) for key in scenario.evidence) + '</details></section>')


def discover(signal, evidence):
    """Assurance has already admitted the selected signal. Require the scenario's evidence separately."""
    enterprise = SIGNALS.get(signal)
    if not enterprise:
        return ''
    scenario = SCENARIOS[enterprise]
    if not set(scenario.evidence) <= evidence:
        return ''
    return ('<section class="reinvention" aria-label="Enterprise decision context">'
            f'<h3>{escape(scenario.title)}</h3><p>{escape(scenario.addressability)}</p>'
            '<p><strong>Qualification boundary</strong> The published record supports the investigation above. '
            'It establishes no additional funded scope or supplier contract value.</p></section>')
