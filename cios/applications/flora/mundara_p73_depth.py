"""Role-specific exploration over already eligible scoped records.

This is a presentation-only read projection. Each stage shows only an exact
existing observation or an eligible typed measure passed by the current route
owner. Unfilled stages are questions, not asserted organisational structure.
No Dot dossiers, source admission, canonical identities or private data.
"""
from dataclasses import dataclass
from decimal import Decimal
from html import escape as e

from .mundara_p6_enterprises import _safe_rows

ROOT = '/mundara/uk'
B, A = ROOT + '/banking', ROOT + '/aviation'


@dataclass(frozen=True)
class Stage:
    name: str
    question: str
    rows: tuple = ()
    metrics: tuple = ()


@dataclass(frozen=True)
class Journey:
    role: str
    title: str
    stages: tuple


JOURNEYS = {
    B+'/natwest': Journey('Diversified banking group', 'From customer funding to reported banking returns', (
        Stage('Customer funding', 'How do deposit volumes, mix and funding costs affect the business?', metrics=('peer_deposits',)),
        Stage('Origination and payments', 'Which customer journeys and payment workflows are in scope, and what outcomes are measured?', ('r2-service-cognizant-natwest-tyl',)),
        Stage('Income and credit risk', 'How do earnings and credit losses contribute to consolidated profit?', metrics=('peer_income','peer_impairment')),
        Stage('Operations and technology', 'Distinguish historical change processes and announced collaboration from current deployment and realised savings.', ('r2-platform-snow-natwest-case','r2-customer-natwest-openai')),
        Stage('Returns and resilience', 'What is left after expenses and impairment, and what capital supports the risks?', metrics=('peer_expenses','pbt','peer_cet1')),
        Stage('Leadership and accountability', 'Which named leaders own each business and transformation outcome?'),
    )),
    B+'/barclays': Journey('Diversified and investment banking context', 'Separate the customer bank from shared and markets activities', (
        Stage('Business and customers', 'Which reporting entity serves the customers: Barclays UK, Barclays Bank PLC or the consolidated Group?'),
        Stage('Knowledge at work', 'Which teams use the reported assistant, and what adoption and quality outcomes are independently supported?', ('r2-customer-barclays-claude',)),
        Stage('Markets workflow', 'For the separately disclosed email-routing task, what is in scope and how are errors controlled?', ('r2-customer-barclays-claude',)),
        Stage('Economics and risk', 'Which comparable entity-specific earnings, costs and capital measures can be reconciled?'),
        Stage('Controls and future rollout', 'What is delivered today versus proposed; what measured benefit and ownership exist?', ('r2-customer-barclays-claude',)),
        Stage('Leadership and suppliers', 'Which entity owns each technology contract and named programme accountability?'),
    )),
    B+'/nationwide': Journey('Member-owned building society', 'From member funding to lending and service', (
        Stage('Member funding', 'How much member funding is reported, and how does it relate to the consolidated group perimeter?', metrics=('member_shares',)),
        Stage('Lending', 'What is the reported lending balance, as distinct from new originations and member outcomes?', metrics=('loans',)),
        Stage('Interest and income', 'How much income comes from interest versus other income on the stated reporting basis?', metrics=('net_interest_income','total_income')),
        Stage('Operating costs', 'Which costs belong to the consolidated results and which integration or service outcomes remain unverified?', metrics=('admin_expenses',)),
        Stage('Financial resilience', 'How do reported profit and capital relate to the mutual member model?', metrics=('pretax','cet1_ratio')),
        Stage('Member service and integration', 'Which member journeys, leadership roles, technology migrations and supplier dependencies are evidenced?'),
    )),
    B+'/starling': Journey('Digital bank and software business', 'Two operating models: banking and Engine', (
        Stage('Funding', 'How is the consolidated funding base related to lending and liquidity?', ('p6-r3-starling-balance',)),
        Stage('Lending and risk', 'Which lending balances and control outcomes are independently supported?', ('p59-r3tw-f019',)),
        Stage('Banking returns', 'Compare statutory and adjusted profit separately before assigning drivers.', ('p59-r3tw-f018',)),
        Stage('Software business', 'Which named Engine agreements are actually live and what commercial or service outcomes are evidenced?', ('p59-r3tw-f020',)),
        Stage('Operations and controls', 'Which operating service metrics, assurance controls and technology dependencies can be verified?'),
        Stage('Leadership and divisions', 'Who owns bank and software outcomes, and how do their respective results reconcile?'),
    )),
    A+'/british-airways': Journey('Network airline', 'From network planning to safe and reliable journeys', (
        Stage('Network and demand', 'What is the comparable operating-company versus legal-entity scope for routes, capacity, fares and passenger demand?'),
        Stage('Fleet and crew', 'Which fleet, maintenance, crew and scheduling measures explain delivered capacity?'),
        Stage('Passenger and airport service', 'Which customer and airport handoffs, delays and service costs can be evidenced?'),
        Stage('Continuity and recovery', 'What has been delivered in the disclosed continuity and recovery work, and what remains proposed?', ('r2-service-ntt-british-airways',)),
        Stage('Airline economics', 'Which comparable revenue, fuel, labour, other costs and operating profit are approved for this airline perimeter?'),
        Stage('Leadership and partners', 'Which entities own the operating decisions and named partner contracts?'),
    )),
    A+'/heathrow': Journey('Airport operator', 'From passenger arrivals to airport economics', (
        Stage('Airline capacity and access', 'What runway, slot, scheduling and passenger capacity measures apply to the operator?'),
        Stage('Passenger journeys', 'Which passenger communications and enquiry workflows were described, and what service outcomes were measured?', ('r2-platform-salesforce-heathrow-heathrow',)),
        Stage('Retail and commercial activity', 'Which airport retail workflows are disclosed, and how would their results be measured?', ('r2-platform-salesforce-heathrow-heathrow',)),
        Stage('Airfield and terminal operations', 'How are airside movement, security, baggage and terminal capacity evidenced?'),
        Stage('Finance and workforce', 'Which finance and HR analytics capability was selected versus delivered?', ('r2-platform-oracle-heathrow-case',)),
        Stage('Regulated economics and leadership', 'Separate operator versus financing-group economics, regulator decision versus proposal, investment and named accountability.'),
    )),
    A+'/nats': Journey('Air navigation services', 'From airspace planning to safe delivery of capacity', (
        Stage('Airspace demand and capacity', 'Which flight volumes and capacity requirements are measured for the relevant service scope?'),
        Stage('Service and safety operations', 'Which controller, system availability and service performance measures can be verified?'),
        Stage('Investment planning', 'Which activities are proposed in the business plan, and what is the decision stage?', ('p59-growth-nats',)),
        Stage('Regulatory determination', 'What has the regulator actually decided, and what remains a proposal?', ('p59-growth-nats',)),
        Stage('Technology and resilience', 'Which systems, suppliers, delivery milestones and measured resilience outcomes are evidenced?'),
        Stage('Economics and accountability', 'Which regulated-service and other operator results, leadership roles and obligations can be reconciled?'),
    )),
}


def _typed(lines, metric):
    """Unique latest original eligible line; conflicting identities are withheld."""
    pairs = [(line, fact) for line, fact in lines if line.metric == metric]
    if not pairs:
        return None
    # Scope is chosen by the existing exact subject crosswalk, never the slug.
    latest = max(line.period.end or line.period.as_at for line, _ in pairs)
    newest = [(line, fact) for line, fact in pairs
              if (line.period.end or line.period.as_at) == latest]
    return newest[0] if len(newest) == 1 else None


def _eligible_stage(stage, rows, lines):
    return ([rows[k] for k in stage.rows if k in rows],
            [pair for k in stage.metrics if (pair := _typed(lines, k)) is not None])


def _source(row):
    from .mundara_p53 import source_row
    return (f'<p><strong>{e(row["title"])}</strong> · {e(row["period"])}<br>{e(row["perimeter"])}</p>'
            f'<p>{e(row["summary"])}</p>'+source_row(row))


def _financial_group(lines, keys, *, source_pairs=None):
    """All measures share period, scope and basis; source identity is checked explicitly."""
    pairs = [_typed(lines, k) for k in keys]
    if any(p is None for p in pairs):
        return None
    def identity(pair):
        l, f = pair
        return (l.subject_id,l.perimeter,l.period.kind,l.period.label,f.scope,f.period,f.basis,f.unit,
                l.source.publisher)
    if len({identity(p) for p in pairs}) != 1:
        return None
    actual_sources = [(l.source.source_id,l.source.source_revision) for l,_ in pairs]
    if source_pairs is None and len(set(actual_sources)) != 1:
        return None
    if source_pairs is not None and actual_sources != list(source_pairs):
        return None
    if any(f.measurement_state != 'actual' or f.unit != 'GBP millions' or
           not isinstance(f.value,Decimal) or not f.value.is_finite() for _,f in pairs):
        return None
    return pairs


def _financial_visual(path, lines):
    """NatWest reconciled reported earnings; Nationwide independent stock measures."""
    from .mundara_p53 import financial_line
    if path == B+'/natwest':
        # Two already reviewed, distinct typed source revisions cover the
        # same H1 reporting perimeter. Admit no arbitrary cross-source join.
        position = ('NWG-EDGAR-2026-H1-POSITION','2060389d3e4a2d97d0ed1553efe8f7bace0cdc971399c6169173d966d8907579')
        profit = ('NWG-EDGAR-2026-H1','b70d4a5b50e1514310b0d820d4042d5a331c118cab5bd36bfd0801f9876e2c45')
        pairs = _financial_group(lines, ('peer_income','peer_expenses','peer_impairment','pbt'),
                                 source_pairs=(position,position,position,profit))
        if not pairs:
            return ''
        values = [f.value for _,f in pairs]
        if not (values[0] > 0 and values[1] <= 0 and values[2] <= 0 and values[0]+values[1]+values[2] == values[3] and values[3] >= 0):
            return ''
        label = 'How reported income becomes profit'
        notes = 'The signed expenses and impairment reconcile exactly to reported profit before tax across the two eligible retained source revisions on the same reporting basis and period. This is not a causal attribution or a segment breakdown.'
        labels = ('Total income','Operating expenses','Impairment losses','Operating profit before tax')
    elif path == B+'/nationwide':
        pairs = _financial_group(lines, ('member_shares','loans'))
        if not pairs or any(f.value < 0 for _,f in pairs):
            return ''
        values = [f.value for _,f in pairs]
        label = 'Member funding and lending balances'
        notes = 'Two reported balance-sheet stocks on the same date and group basis. Shares and loans do not reconcile to one another; other liabilities and assets are not shown. Do not infer a funding shortfall or member-only lending.'
        labels = ('Shares (member funding)','Loans')
    else:
        return ''
    maximum = max(abs(v) for v in values) or Decimal(1)
    rows = ''.join(f'<li><span>{e(lab)}</span><div class="p73-track" aria-hidden="true"><i class="{"p73-negative" if v<0 else ""}" style="width:{abs(v)/maximum*100:.4f}%"></i></div>'
                   f'<strong>{"−" if v<0 else ""}£{abs(v):,}m</strong></li>'
                   for lab,v in zip(labels,values))
    return (f'<section class="p73-financial" aria-label="{e(label,quote=True)}"><h2>{e(label)}</h2>'
            f'<p>{e(pairs[0][1].scope)} · {e(pairs[0][1].period)} · {e(pairs[0][1].basis)}</p>'
            f'<ul class="p73-bars">{rows}</ul><p>{e(notes)}</p>'
            '<details><summary>Reported lines and source</summary>'+''.join(financial_line(*p) for p in pairs)+'</details></section>')


def render(path, view, records, lines):
    """Render a role-specific evidence map, not a completed operating model."""
    journey = JOURNEYS.get(path)
    if journey is None or view not in ('landscape','inside','forces'):
        return ''
    rows = _safe_rows(records)
    stages = [(s,*_eligible_stage(s,rows,lines)) for s in journey.stages]
    if not any(r or f for _,r,f in stages):
        return ''
    from .mundara_p53 import financial_line
    from .mundara_p5 import link
    from .mundara_p75_fields import render as field_readout
    fields = field_readout(path, view, records, lines)
    if view == 'landscape':
        # Overview focuses on economics and points to the deeper journey.
        return (_financial_visual(path,lines)+
                f'<section class="p73-journey"><h2>{e(journey.title)}</h2>'
                f'<p>{e(journey.role)} · explore the business activities and their disclosed evidence.</p>'
                +link(path,'inside',text='Explore operating activities and evidence →')+'</section>'+fields)
    heading = journey.title if view == 'inside' else 'What evidence would establish change?'
    intro = ('Analytical operating map, not a verified organisation chart or integrated technology estate. '
             'Open a stage for its disclosed context; missing evidence stays visible.' if view == 'inside' else
             'Questions to investigate as new evidence arrives, not predictions, buying intent or asserted impacts.')
    cards = []
    for stage, evidence, financial in stages:
        connected = bool(evidence or financial)
        facts = ''.join(_source(row) for row in evidence)+''.join(financial_line(*pair) for pair in financial)
        cards.append(f'<article class="p73-stage" data-p73-status="{"connected" if connected else "gap"}">'
                     f'<h3>{e(stage.name)}</h3><p>{e(stage.question)}</p>'
                     + ('<details><summary>Selected supporting evidence</summary>'+facts+'</details>' if connected
                        else '<p class="p73-gap">No selected eligible evidence for this stage.</p>')+'</article>')
    return (f'<section class="p73-journey" aria-label="{e(heading,quote=True)}"><h2>{e(heading)}</h2>'
            f'<p>{e(intro)}</p><div class="p73-map">{"".join(cards)}</div></section>'+fields)
