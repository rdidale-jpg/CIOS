"""Contextual presentation over the existing public intelligence owners."""

from html import escape

from .mundara_views import ROOT
from .research_intelligence.technology_views import DESCRIPTIONS, LABELS

TECH = ROOT + '/technology'
SUPPLIERS = {'ibm': 'IBM', 'sopra-steria': 'Sopra Steria'}
ARM = TECH + '/arm'
GOV = ROOT + '/central-government'
DEFRA = GOV + '/defra'
TELECOM = ROOT + '/telecommunications'
BT = TELECOM + '/bt'

# These are analytical lenses and qualification questions. They make no
# assertions about an enterprise's finances, buying intent or delivery status.
MODELS = {
    TECH: (
        ('How the technology market fits together', 'Separate the product, the infrastructure it runs on and the services needed to deliver it.', ('Infrastructure', 'Products and platforms', 'Implementation and use')),
        ('What constrains technology adoption?', 'Test whether power, investment or implementation capacity is the binding constraint for a specific workload.', ('Demand for workloads', 'Capacity and investment', 'Operational adoption')),
        ('Inside the technology value chain', 'A provider can operate across several districts. Follow the role it plays before inferring who owns a service.', ('Product ownership', 'Integration', 'Service operation')),
        ('Which technology decision is open?', 'Find the workload, the accountable organisation and the dated change before looking for a route to market.', ('Identify a workload', 'Find its owner', 'Verify the decision')),
    ),
    ARM: (
        ('Arm’s place in the technology ecosystem', 'Explore Arm in the semiconductor design ecosystem. Keep intellectual property, chip design and manufacture distinct.', ('Intellectual property', 'Chip design', 'Products and deployment')),
        ('From design adoption to deployment', 'When assessing a semiconductor announcement, distinguish a design decision from production and revenue.', ('Design selection', 'Production', 'Commercial deployment')),
        ('Inside Arm’s operating model', 'Use this analytical lens to investigate who designs, manufactures and deploys a product. A named relationship needs product-specific evidence.', ('Identify design responsibility', 'Identify manufacturing responsibility', 'Check deployment')),
        ('Where could a design change matter?', 'Check which product and organisation are affected, and whether the milestone changes an actual purchasing decision.', ('Find the product', 'Verify the milestone', 'Check buying responsibility')),
    ),
    GOV: (
        ('How government priorities become public services', 'Explore the relationship between policy, spending authority and service delivery. The national fiscal view is separate from departmental spending.', ('Policy and spending decisions', 'Departments and delivery bodies', 'Public outcomes')),
        ('From policy change to delivery', 'Separate an announcement from an authorised settlement and a delivered service outcome.', ('Policy proposal', 'Authorised funding', 'Reported delivery')),
        ('Inside central government delivery', 'Start with the accountable department. A public body delivering a service may have a separate remit or procurement authority.', ('Policy ownership', 'Delivery responsibility', 'Outcome reporting')),
        ('Where is there a confirmed public buying decision?', 'Identify the contracting authority and current notice before attributing a project or an award to a department.', ('Identify the authority', 'Find the notice', 'Verify the stage')),
    ),
    DEFRA: (
        ('Defra in the public delivery system', 'Use this view to explore environmental and rural policy delivery. Keep the department, its delivery bodies and the wider public sector separate.', ('Departmental responsibilities', 'Delivery responsibilities', 'Outcomes')),
        ('Which decisions change delivery?', 'Separate a policy commitment from an allocation and the delivery body’s own milestones.', ('Policy change', 'Funding decision', 'Delivery milestones')),
        ('Inside departmental delivery', 'Check whether the department or a delivery body is responsible for each outcome, contract and reported measure.', ('Set policy', 'Deliver services', 'Report outcomes')),
        ('Which environmental programme has a buying route?', 'Check the responsible body, the notice and the contract stage before treating a programme as a buying decision.', ('Identify the programme', 'Locate the notice', 'Verify the buyer')),
    ),
    BT: (
        ('BT Group in the connectivity value chain', 'Use the sector evidence to explore network investment, wholesale access and retail services. Keep Group and operating-company measures separate.', ('Network assets', 'Wholesale access', 'Customer services')),
        ('What could change network economics?', 'Look for comparable measures of footprint, adoption and investment before drawing conclusions about returns.', ('Build footprint', 'Customer take-up', 'Investment returns')),
        ('Inside a network service', 'Trace the service owner and the network provider separately. Service commitments need customer- or contract-specific evidence.', ('Access and capacity', 'Service operations', 'Recovery and continuity')),
        ('Which network programme changes customer demand?', 'Check location, affected service and a dated milestone before qualifying a commercial investigation.', ('Find the site', 'Check the milestone', 'Confirm the buyer')),
    ),
}

VIEWS = ('landscape', 'forces', 'inside', 'opportunities')


def directory(topic, *, overview_only=False):
    """Read only the same already-public Technology taxonomy and identities."""
    from .research_intelligence.technology import load
    from .mundara_experience import _link, _topic_url
    from .mundara_r2 import provider_path

    foundation, _ = load()
    district = topic if topic in LABELS else ''
    links = ''.join(
        _link(_topic_url('landscape', key, TECH), label, key == district)
        for key, label in LABELS.items()
    )
    if overview_only:
        # The Overview explains the taxonomy; the Enterprises tab owns selection.
        names = ''.join(f'<li>{escape(label)}</li>'
                        for key, label in LABELS.items())
        return '<article><h2>Eight technology districts</h2><ul class="p43-districts">' + names + '</ul></article>'
    overview = '<article><h2>Eight technology districts</h2><nav class="district-map" aria-label="Technology districts">' + links + '</nav></article>' 
    if not topic:
        return overview
    providers = [provider for provider in foundation['providers'] if not district or district in provider['memberships']]
    rows = []
    for provider in providers:
        key = provider['key']
        url = provider_path(key)
        rows.append('<li>' + _link(url, provider['label']) + '</li>')
    title = LABELS[district] if district else 'Provider directory'
    intro = '<p>' + escape(DESCRIPTIONS[district]) + '</p>' if district else ''
    return overview + '<article><h2>' + escape(title) + '</h2>' + intro + '<ul class="provider-list">' + ''.join(rows) + '</ul></article>'


def perspective(path, view, topic):
    from . import mundara_experience as x

    title, copy, steps = MODELS[path][VIEWS.index(view)]
    government = path in {GOV, DEFRA}
    context = 'economic' if government else 'technological'
    item = x.visual_v2.insight(context)
    evidence = x._sources(item['sources'])
    if path == TECH and view == 'landscape':
        title = LABELS.get(topic, 'Provider directory' if topic == 'enterprises' else title)
        public_overview = topic is None and not x.signed_in()
        extra = directory(None if topic == 'economics' else topic, overview_only=public_overview)
        if not public_overview:
            extra += '<p>' + x._link('/industries/technology/experience/participants', 'Compare providers in detail') + '</p>'
    else:
        extra = ''
    if path == ARM:
        extra += '<p>' + x._link('/industries/technology/experience/enterprise?enterprise=arm', 'Detailed Arm company profile') + '</p>'
    if path in {ARM, DEFRA, BT}:
        extra += '<p>Use the topic links to distinguish organisation disclosures from UK context and analytical questions.</p>'
    industry_default = path in {TECH, GOV} and topic is None and view in {'landscape', 'inside'}
    if industry_default and view == 'inside':
        operations = x.mundara_p41.OPERATIONS.get('technology') if path == TECH else x.mundara_free.GOVERNMENT
        main = x.mundara_free.operating_sequence(title, operations)
    else:
        main = x._article(title, copy) + '<article><h2>' + ('Qualification steps' if view == 'opportunities' else 'How the parts connect') + '</h2>' + x._flow(*steps) + '</article>' + extra
    label = 'UK economic context' if government else 'UK technology context'
    if not industry_default:
        main += '<article><h2>' + label + '</h2><p>' + escape(item['text']) + '</p><details><summary>Sources and limits</summary><p>' + escape(item['details']) + '</p>' + evidence + '</details></article>'
    desk = x._desk(copy, item['text'], 'The UK evidence does not establish outcomes for the selected organisation.',
                   'A dated disclosure for the named organisation and activity.',
                   'Which source would confirm the next step?', evidence)
    return title, main, desk

QUALIFICATION = {
    'banking': ('Payments resilience', 'Which payment service and obligation apply?', 'Confirm the regulated entity, service and effective date.', 'inside'),
    'aviation': ('Capacity and turnaround', 'Which airport or operating window limits capacity?', 'Verify the airport, affected schedule and operator before testing a buying need.', 'inside'),
    'energy': ('Connection and energisation', 'Does a dated connection milestone affect a specific site?', 'Check the operator, approved project and location separately.', 'forces'),
    'technology': ('Workload and delivery', 'What capacity or implementation decision has actually changed?', 'Check the workload, deploying organisation and dated milestone.', 'inside'),
    'telecommunications': ('Network and service continuity', 'Which customer service depends on the affected connection?', 'Establish the site, service commitment and named operator.', 'inside'),
    'central-government': ('Public programme delivery', 'Which body is responsible for the programme and any buying decision?', 'Confirm the remit, funded milestone and current procurement notice.', 'forces'),
}


def inquiry(path):
    from .mundara_experience import PLACES, _article, _flow, _link

    place = PLACES[path]
    domain = (place.parent if place.enterprise else path).rsplit('/', 1)[-1]
    title, question, checks, view = QUALIFICATION[domain]
    return ('<section class="investigation" aria-label="Commercial investigation">' +
            _article(title, question) + _flow('Confirm scope', 'Check dated evidence', 'Establish buying intent independently') +
            '<p>' + escape(checks) + '</p><p><strong>Research question</strong> · Buyer, budget and award remain unconfirmed.</p><p>' +
            _link(path + '?view=' + view, 'Check the supporting perspective') + '</p></section>')

