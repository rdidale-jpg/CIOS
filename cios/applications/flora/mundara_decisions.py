"""Decision briefs composed from current, identity-scoped public projections."""

from dataclasses import dataclass
from html import escape

from .mundara_views import ROOT


@dataclass(frozen=True)
class Brief:
    entity: str
    challenge: str
    accountability: str
    implications: str
    technology: str
    hypothesis: str
    next_step: str
    boundary: str


BRIEFS = {
    ROOT+'/banking/lloyds': Brief('lloyds', 'Can Lloyds modernise platforms while protecting service and returns?',
        'Identify the Group sponsor and the accountable owner of the affected regulated service before assigning a mandate.',
        'Track the cost of delivery and control alongside the reported returns of the affected business.',
        'The existing applications and partners views distinguish disclosed collaboration, colleague licences and adoption.',
        'An evidence-led assurance conversation could be useful where migration and service resilience affect the same workflow.',
        'Ask for one service, its accountable owner, existing controls and an agreed outcome measure.',
        'A Group technology priority establishes neither a contract nor an open decision.'),
    ROOT+'/aviation/easyjet': Brief('easyjet', 'Does a new discovery channel improve bookings without adding service work?',
        'Confirm who owns conversion and post-booking service across channels, and check which organisation fulfils the booking.',
        'Measure completion and service effort together. Network breadth and fleet size provide operating context, not proof of channel returns.',
        'Separate distribution and conversion from aircraft maintenance and turnaround. Verify each supplier role against its dated evidence.',
        'A cross-channel diagnostic could be useful if a specific abandonment or service handoff is measurable.',
        'Ask for an eligible baseline by channel and a named owner for conversion, support and disruption recovery.',
        'A disclosed discovery-to-booking handoff does not establish volume, margin, contract value or buying intent.'),
    ROOT+'/central-government/defra': Brief('defra', 'Can Defra connect departmental spending to a named delivery outcome?',
        'Check the water evidence below for the division of responsibility between policy, monitoring and economic regulation.',
        'Use departmental funding and outturn as spending context. Compare actual outcomes with the responsible body’s stated target.',
        'Clarify which body owns the data or service and which organisation would procure any change.',
        'A case for better outcome evidence is testable where a named service has a documented reporting gap.',
        'Confirm the body, statutory remit, outcome measure and procurement notice if one exists.',
        'The public annual report does not establish technology workshare, an award or a live pursuit.'),
    ROOT+'/technology/arm': Brief('arm', 'How does Arm turn design adoption into repeatable returns?',
        'The issuer reports global group results. A named product or customer decision owner needs separate corroboration.',
        'Read licensing and other revenue separately from royalties. Track silicon delivery against the dated issuer outlook.',
        'Distinguish CPU design, manufacture and customer deployment. The disclosure does not attribute a named deployment.',
        'A validation or integration question could arise if a specific product transition creates a documented dependency.',
        'Verify the product milestone, deploying organisation and proof of production or customer use.',
        'Orders and planned shipments do not establish delivered revenue or a named customer project.'),
    ROOT+'/telecommunications/bt': Brief('bt', 'Can expanding network reach translate into take-up and cash generation?',
        'Use Openreach for the fibre footprint and connection comparison, EE for population coverage and BT Group for consolidated cash.',
        'Track the movement from availability to active connections alongside cash and capex on the issuer’s reporting basis.',
        'Check reported connectivity wins and partnership scope. Confirm terms independently.',
        'A service assurance case may be worth testing where network transition changes an evidenced customer dependency.',
        'Find a named site or service, confirm the operator and timing, and check customer outcomes before discussing procurement.',
        'Coverage, savings and partnerships do not establish an open buying decision.'),
    ROOT+'/energy/national-grid': Brief('national-grid', 'Where is electricity investment becoming usable capacity?',
        'Identify the regulated activity and accountable operator for the location. Ofgem owns the allowance decision.',
        'Compare matched UK transmission and distribution investment. Follow separate delivery milestones for impact.',
        'Verify the named network asset, energisation date and supplier role at project level.',
        'Connection readiness could matter to a customer where a dated site or load requirement meets a constrained milestone.',
        'Check the operator, project programme, capacity, target date and any applicable tender separately.',
        'Group investment, regional capacity and an Ofgem allowance describe different measures.'),
}


def _proof(brief):
    from . import easyjet_capabilities as air, intelligence_presentation as presentation
    from . import mundara_twin_analysis as twins
    from .mundara_investment import investment
    from .mundara_views import _company, _evidence, _policy

    key = brief.entity
    context = ''.join(twins.organisation_evidence(key, perspective)
                      for perspective in ('landscape', 'inside', 'strategy', 'timeline-only'))
    if key == 'easyjet':
        data = air._data()
        return context + ''.join(presentation.render(fact) for name in ('AV-CHAT', 'AV-FLEET', 'AV-NETWORK', 'AV-MRO')
                       if (fact := air.fact(data, name)))
    if key == 'lloyds':
        return context + twins._lloyds_finance() + ''.join(presentation.render(fact)
                                                  for fact in twins.statements(key, 'banking', 'strategy'))
    if key == 'national-grid':
        company, policy = investment(public=True)
        return context + ((_company(company) if company else '') + (_policy(policy) if policy else '')
                + (_evidence(company, policy, public=True) if company or policy else ''))
    return context


def render(path):
    from . import mundara_experience as x
    from .supabase_identity import public_read

    brief = BRIEFS[path]
    with public_read():
        proof = _proof(brief)
    check = 'Evidence is unavailable for this brief. Use the investigation questions and verify each premise independently.'
    rows = (('Outcome ownership', brief.accountability), ('Economic and operational implications', brief.implications),
            ('Technology and suppliers', brief.technology), ('Commercial hypothesis', brief.hypothesis),
            ('Next investigation', brief.next_step))
    cards = ''.join(f'<div><dt>{title}</dt><dd>{escape(value)}</dd></div>' for title, value in rows)
    body = ('<article><p class="kicker">Decision brief · Analytical questions</p>'
            f'<h2>{escape(brief.challenge)}</h2><p>{escape(brief.boundary if proof else check)}</p>'
            f'<dl class="twin-measures">{cards}</dl></article><section id="decision-evidence">'
            '<h2>Dated evidence</h2>' + (proof or '<p>No eligible disclosures are currently available.</p>') + '</section>')
    body += x._deck([(label, x._topic_url(view, key, path), description) for label, view, key, description in (
        ('Financial performance','landscape','finance','Inspect reported scope, basis and periods'),
        ('Operating model','inside','operations','Trace work and outcome ownership'),
        ('Suppliers & partners','inside','partners','Inspect the relationship boundary'),
        ('Strategic timeline','forces','timeline','Review dated evidence of change'),
    )])
    from .mundara_research_request import PATH, TWIN_PATHS
    from urllib.parse import urlencode

    if brief.entity in TWIN_PATHS:
        request_url = PATH+'?'+urlencode({'enterprise':brief.entity,'perspective':'forces'})
        body += '<p>' + x._link(request_url, 'Submit a private research requirement') + '</p>'
    return 'Decision brief', body, x._desk(
        brief.challenge, brief.implications, brief.boundary if proof else check,
        brief.accountability, brief.next_step, x._link('#decision-evidence', 'Review current evidence'))
