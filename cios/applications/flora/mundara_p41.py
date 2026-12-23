"""P4.1 public industry editorial lenses.

These are interpretive questions and mechanisms, not new observations. Numerical
and dated evidence is rendered only through the existing evidence owners. Keep
the named enterprise directory separate from scope, comparison and strategic
analysis; unresearched participants must never acquire a synthetic Twin.
"""
from html import escape as e

FACTORS = ('Political', 'Economic', 'Social', 'Technological', 'Legal', 'Environmental')

# Six factors, each with an industry-specific mechanism and a watch question.
# These remain hypotheses/analytical lenses, even where a source illustrates one.
LENSES = {
    'banking': (
        ('Public policy and prudential priorities', 'Policy can change capital allocation, market access and the cost of compliance.', 'Which requirements and entities are actually in scope?'),
        ('Rates, funding and credit quality', 'Repricing assets and liabilities at different speeds can change net interest margin; borrower stress can change losses.', 'Deposit costs, net interest margin and impairment on matched periods.'),
        ('Trust and access to financial services', 'Customer expectations and inclusion can change the balance of digital and assisted service.', 'Usage, complaints and vulnerable-customer outcomes by product.'),
        ('Automation and operational resilience', 'Automated decisions and connected payment systems can improve throughput but add dependencies.', 'Measured exceptions, recovery times and controls in deployed services.'),
        ('Reporting and service obligations', 'Changes to reporting or consumer protection can alter workflows and control ownership.', 'Effective dates, regulated entities and accountable services.'),
        ('Climate exposure and reporting', 'Physical and transition risk can change collateral values and borrower exposure.', 'Portfolio exposure and issuer-specific reporting requirements.'),
    ),
    'aviation': (
        ('Airport capacity and international policy', 'Slot, route and border policy can change available capacity and network choices.', 'Approved capacity, route rights and decision dates.'),
        ('Fuel, yield and financing', 'Fuel, labour and financing costs can erode a thin margin unless price or utilisation compensates.', 'Yield, unit cost, load factor and fleet financing on comparable periods.'),
        ('Travel expectations and workforce', 'Demand, service expectations and crew availability can change scheduling and disruption recovery.', 'Booking mix, staffing constraints and recovery outcomes.'),
        ('AI, aircraft and operational systems', 'Automation can change planning and handling; operational adoption requires safety assurance.', 'Distinguish proposed capability, deployment and measured efficiency.'),
        ('Passenger rights and safety', 'Care, refund, re-routing and safety obligations can change operating costs and processes.', 'Flight scope, effective rules and exception handling.'),
        ('Fuel transition and emissions', 'Alternative fuel obligations and supply economics can affect fuel cost and investment choices.', 'Qualifying fuel-supplier scope, availability, contractual allocation and milestones.'),
    ),
    'energy': (
        ('Regulatory funding and infrastructure priorities', 'Allowed revenues and approved programmes can affect what gets financed and when.', 'Distinguish approved allowance, operator actuals and commissioned capacity.'),
        ('Capital intensive network delivery', 'Financing, labour and equipment costs can change the cost and timing of new capacity.', 'Matched capex, allowed returns, delivery and connection dates.'),
        ('Demand and community acceptance', 'Electrification, local consent and affordability can change the location and timing of demand.', 'Site-level requests, customer affordability and consent.'),
        ('Grid technology and flexibility', 'Monitoring, automation, storage and flexibility can change the capacity required for a service.', 'Deployed capability, availability and demonstrated connection benefits.'),
        ('Planning, connection and service rules', 'Different regulated activities and territories impose different obligations and approvals.', 'Applicable regime, planning decision and named connection responsibility.'),
        ('Decarbonisation and resilience', 'Generation mix, electrification and climate exposure can change network requirements.', 'Approved investment and actual energisation, not announced ambition alone.'),
    ),
    'technology': (
        ('Industrial policy and supply-chain exposure', 'Trade, industrial and sovereign-computing policies can influence where technology is developed and deployed.', 'Exact products, jurisdictions and funded decisions.'),
        ('Investment and monetisation', 'Licensing, hardware, cloud and service models absorb demand and capital costs differently.', 'Compare revenue, margins and cash on like-for-like business perimeters.'),
        ('Skills, adoption and trust', 'Skills, buyer confidence and organisational readiness can constrain deployment of available technology.', 'Adoption, measurable outcomes and implementation capacity.'),
        ('AI, chips, cloud and infrastructure', 'Accelerator, model, software and power dependencies can shift bottlenecks between districts.', 'Commercial delivery, workload economics and real deployed capacity.'),
        ('Security, data and assurance', 'Cyber, data and product rules can change the cost and architecture of deployment.', 'Jurisdiction, effective rule, affected product and assurance evidence.'),
        ('Power, cooling and lifecycle', 'Compute growth can increase the importance of power, cooling and equipment lifecycle.', 'Site-level capacity, energy intensity and measured utilisation.'),
    ),
    'central-government': (
        ('Policy and spending authority', 'Ministerial priorities and approved settlements can change which outcomes departments must deliver.', 'Separate policy announcements, funding allocation and accountable authority.'),
        ('Public finances and delivery capacity', 'A change in the spending envelope can alter service choices without specifying a procurement.', 'Settlement, actual outturn, ringfences and cost of delivery.'),
        ('Public demand and inclusion', 'Eligibility, accessibility and changed demand can affect service volumes and exception handling.', 'Service throughput, complaints, access and outcome measures.'),
        ('Digital service and data', 'Automation and shared data can change administrative throughput and assurance requirements.', 'Deployment, service ownership, exceptions and measured outcomes.'),
        ('Statutory duty and procurement rules', 'Legal and commercial obligations can change how delivery bodies commission and assure services.', 'Exact body, applicable rule, notice scope and contract stage.'),
        ('Environmental outcomes and adaptation', 'Environmental obligations and climate risks can change the outcomes public bodies must deliver.', 'Statutory remit, annual measures, funding and delivered protection.'),
    ),
    'telecommunications': (
        ('Connectivity policy and infrastructure', 'Government priorities and coverage obligations can change the geography of network investment.', 'Exact coverage, regulatory scope and funded delivery.'),
        ('Build economics and demand', 'Investment and price compete with take-up and revenue; footprint is not a subscriber measure.', 'Separate passed premises, active connections, investment and cash.'),
        ('Customer use and availability', 'Household and business demand can change service mix and expectations of continuity.', 'Adoption, customer experience and quality by service.'),
        ('Fibre, mobile and AI-enabled operations', 'Different access technologies and operational automation can change capacity and service costs.', 'Deployed coverage, active use, service performance and realised savings.'),
        ('Wholesale, security and service regulation', 'Access rules and resilience obligations can change service design and partner responsibilities.', 'Applicable operator and accountable service, not a generic obligation.'),
        ('Energy and network resilience', 'Power demand, asset lifecycle and climate exposure can affect network operations.', 'Measured energy consumption and site-specific continuity arrangements.'),
    ),
}

# SWOT is explicitly a structural hypothesis, not a rating of the whole sector.
SWOT = {
    'banking': ('Established funding and customer relationships', 'Sensitivity to funding costs, credit losses and legacy complexity', 'Better digital servicing and decision quality', 'Credit deterioration, margin compression and operational disruption'),
    'aviation': ('Established network, scheduling and distribution capabilities', 'Perishable capacity and large fixed commitments', 'Improved utilisation, pricing and recovery', 'Fuel shocks, constrained slots and disruption propagation'),
    'energy': ('Established regulated network assets and delivery mechanisms', 'Long lead times and capital requirements', 'Additional capacity and flexible operation', 'Cost escalation, consent and commissioning delays'),
    'technology': ('Specialist intellectual property and diverse delivery ecosystems', 'Uneven monetisation and dependencies across districts', 'New workloads and more effective implementation', 'Capacity bottlenecks, substitution and assurance costs'),
    'central-government': ('Statutory remits and accountable delivery structures', 'Fragmented responsibilities and constrained funding', 'Improved service outcomes and process productivity', 'Demand shocks, delivery uncertainty and loss of service trust'),
    'telecommunications': ('Established access networks and recurring customer services', 'High investment and mismatch between build and take-up', 'Higher adoption and automation of service operations', 'Competitive pricing, outages and cost escalation'),
}

QUESTIONS = {
    'banking': ('How do different funding models respond to repricing?', 'Where can automation improve customer outcomes without weakening controls?'),
    'aviation': ('Can carriers increase returns without adding aircraft?', 'How will alternative fuel and recovery economics change route decisions?'),
    'energy': ('Which approved network investments become usable capacity?', 'Can flexibility defer or reduce a site-specific connection constraint?'),
    'technology': ('Which workloads justify their deployment costs?', 'Where are the binding constraints across compute, power and integration?'),
    'central-government': ('Which authorised priorities turn into measurable public outcomes?', 'Where can service redesign reduce avoidable exceptions without excluding users?'),
    'telecommunications': ('Which investments convert coverage into active services?', 'Can automation reduce cost while improving service continuity?'),
}

ROLES = {
    'banking': ('Retail and mutual banking', 'Commercial and specialist lending', 'Diversified banking, payments and wealth'),
    'aviation': ('Point-to-point airlines', 'Connecting network carriers', 'Airports, ground services and maintenance'),
    'energy': ('Transmission network operators', 'Distribution network operators', 'Generation, retail and flexibility'),
    'technology': ('Infrastructure and products', 'Platforms and applications', 'Implementation and services'),
    'central-government': ('Departments and policy owners', 'Agencies and delivery bodies', 'Regulators and arms-length bodies'),
    'telecommunications': ('Fixed and wholesale access', 'Mobile networks', 'Business and consumer services'),
}

# The opening operating sequence distinguishes the roles and the economic levers.
OPERATIONS = {
    'energy': (('Plan and fund', 'Regulated allowances and approved projects finance capacity.'), ('Build and commission', 'Consent, equipment, construction and energisation govern when capacity exists.'), ('Operate and connect', 'Transmission, distribution and flexibility deliver usable connections.'), ('Assure and maintain', 'Reliability, safety and asset condition affect availability.')),
    'technology': (('Design', 'Intellectual property, products and architectures set the capability.'), ('Build and host', 'Hardware, cloud, connectivity and power provide a deployment environment.'), ('Integrate', 'Implementation connects products, data, processes and users.'), ('Operate and evolve', 'Support, assurance and measured use determine realised outcomes.')),
    'telecommunications': (('Plan and build', 'Spectrum, fibre and access investment create a footprint.'), ('Connect and sell', 'Wholesale and retail channels convert coverage into active services.'), ('Operate', 'Network and service teams manage availability, capacity and quality.'), ('Recover and renew', 'Restore service, manage faults and reinvest in the estate.')),
}

ANCHORS = {
    'banking': ('lloyds', 'Lloyds Banking Group', 'Diversified banking'),
    'aviation': ('easyjet', 'easyJet', 'Point-to-point aviation'),
    'energy': ('national-grid', 'National Grid', 'Electricity networks'),
    'technology': ('arm', 'Arm', 'Semiconductor intellectual property'),
    'central-government': ('defra', 'Defra', 'Department and delivery ecosystem'),
    'telecommunications': ('bt', 'BT Group', 'Network and services'),
}


def industry_header(path, place, trail, tabs, coverage=''):
    """One identity block: compact art, title, optional enterprise parent and visible tabs."""
    from .mundara_experience import _art
    parent = f'<nav class="p41-crumbs" aria-label="Parent industry">{trail}</nav>' if trail else ''
    return (f'<header class="p41-context"><div class="p41-subject">{_art(place.art)}'
            f'<div class="p41-identity">{parent}'
            f'<h1>{e(place.title)}</h1></div>{coverage}</div>{tabs}</header>')


def directory(path):
    from . import mundara_experience as x, mundara_connections as connected
    from .mundara_twin_evidence import published_evidence

    slug = path.rsplit('/', 1)[-1]
    anchor, label, role = ANCHORS[slug]
    anchor_path = path + '/' + anchor
    # Existing public identity path, not an assertion of exhaustive or current research.
    cards = [f'<article><h3>{x._link(anchor_path, label)}</h3><p>{e(role)}</p>'
             '<small>Connected reference enterprise</small></article>']
    directory_body = ''
    if slug == 'technology':
        # Same public taxonomy and route owner as the existing provider directory.
        # Each identity appears once; district links are analytical drill-downs.
        from .research_intelligence.technology import load
        from .mundara_r2 import provider_path
        foundation, _ = load()
        groups = {}
        for provider in foundation['providers']:
            key = provider['key']
            if key == anchor:
                continue
            route = provider_path(key)
            status = 'Connected public profile' if route in x.PLACES else 'Identified participant'
            group = provider.get('primary_group', 'Other')
            groups.setdefault(group, []).append(
                f'<li>{x._link(route, provider["label"])} · <small>{status}</small></li>')
        directory_body = '<section><h2>Technology providers by primary district</h2>' + ''.join(
            f'<details><summary>{e(connected.LABELS.get(group, group))} · {len(rows)}</summary>'
            f'<ul>{"".join(rows)}</ul></details>' for group, rows in sorted(groups.items())) + '</section>'
    if slug == 'central-government':
        rows = {row['id']:row for row in published_evidence('defra')}
        if row := rows.get('defra-water'):
            for name, remit in (('Environment Agency', 'Water monitoring and regulation'),
                                 ('Ofwat', 'Economic regulation of water')):
                cards.append(f'<article><h3>{e(name)}</h3><p>{e(remit)}</p>'
                             '<small>Named delivery or regulatory body · no connected Twin</small>'
                             f'<details><summary>Reported role and scope</summary><p>{e(row["summary"])}</p>'
                             f'<p>{x._link(row["url"], row["source_title"])} · {e(row["period"])} · {e(row["locator"])}</p></details></article>')
    if slug == 'banking':
        for key, name in (('skipton', 'Skipton'), ('allica', 'Allica'), ('oaknorth', 'OakNorth'),
                          ('hsbc-uk', 'HSBC UK'), ('santander-uk', 'Santander UK')):
            rows = published_evidence(key)
            if rows:
                cards.append(f'<article><h3>{e(name)}</h3><small>Reviewed disclosures · no connected Twin</small>'
                             + '<details><summary>Evidence and reporting scope</summary>'
                             + x.twin_analysis.organisation_evidence(key, ('finance', 'market', 'strategy', 'operations', 'partners'))
                             + '</details></article>')
    roles = ''.join(f'<li>{e(role)}</li>' for role in ROLES[slug])
    return ('<section aria-label="Enterprise directory"><h2>Enterprises and participants</h2>'
            '<p>Connected reference enterprises and reviewed market participants. This is not an exhaustive market list or ranking.</p>'
            f'<div class="p41-directory">{"".join(cards)}</div>{directory_body}'
            f'<section><h2>Industry roles</h2><ul class="flow">{roles}</ul></section></section>')


def contextual_evidence(slug):
    """Group eligible evidence by factor, never infer a sector-wide result from a Twin."""
    from . import mundara_experience as x
    from . import mundara_twin_analysis as analysis
    from .supabase_identity import public_read

    evidence = {}
    with public_read():
        if slug in {'banking', 'aviation'}:
            source_topics = (('Economic', 'finance'), ('Social', 'market'),
                             ('Technological', 'technology'), ('Legal', 'operations'),
                             ('Environmental', 'strategy'))
            seen = set()
            for factor, topic in source_topics:
                statements = []
                try:
                    eligible = analysis.statements('', slug, topic)
                except (OSError, ValueError, KeyError, PermissionError):
                    eligible = ()
                for item in eligible:
                    # Same evidence can inform several mechanisms; present once.
                    if item.text not in seen and x.presentation.eligible(item):
                        seen.add(item.text)
                        statements.append(x.presentation.render(item, compact=True))
                if statements:
                    evidence[factor] = ''.join(statements)
        elif slug == 'energy':
            _, policy = x.investment(public=True)
            evidence['Political'] = x._policy(policy) + x._evidence(None, policy, public=True)
        else:
            names = {
                'technology': ('arm', {'Economic': ('arm-revenue', 'arm-demand'), 'Technological': ('arm-silicon',)}),
                'central-government': ('defra', {'Economic': ('defra-spending',), 'Legal': ('defra-water',), 'Environmental': ('defra-flood',)}),
                'telecommunications': ('bt', {'Economic': ('bt-cash',), 'Social': ('bt-openreach',), 'Technological': ('bt-ee', 'bt-transformation')}),
            }
            entity, groups = names[slug]
            for factor, ids in groups.items():
                proof = analysis.organisation_evidence(entity, ('finance', 'market', 'strategy', 'technology', 'operations'), identifiers=ids)
                if proof:
                    evidence[factor] = '<p>Named enterprise example; not an industry-wide result.</p>' + proof
            if slug == 'technology':
                from .mundara_r2_economics import render as economics
                evidence['Technological'] = (economics('forces') + evidence.get('Technological', ''))
    return evidence


def forces(slug):
    evidence = contextual_evidence(slug)
    cards = []
    for factor, (title, mechanism, watch) in zip(FACTORS, LENSES[slug]):
        proof = evidence.get(factor)
        detail = ('<details><summary>Reported evidence and limits</summary>' + proof + '</details>'
                  if proof else '<small>Industry-specific evidence not established</small>')
        cards.append(f'<article class="p41-force"><p class="p41-factor">{factor}</p><h3>{e(title)}</h3>'
                     f'<p>{e(mechanism)}</p><p><strong>Watch:</strong> {e(watch)}</p>{detail}</article>')
    swot = ''.join(f'<article><h3>{label}</h3><p>{e(value)}</p></article>'
                   for label, value in zip(('Strengths', 'Weaknesses', 'Opportunities', 'Threats'), SWOT[slug]))
    questions = ''.join(f'<li>{e(q)}</li>' for q in QUESTIONS[slug])
    return ('<section aria-label="PESTLE analysis"><h2>PESTLE · External forces</h2>'
            '<p>Structural mechanisms and questions to test. Reported evidence is dated and scoped; an analytical lens is not a prediction.</p>'
            f'<div class="p41-force-grid">{"".join(cards)}</div></section>'
            '<section aria-label="SWOT analysis"><h2>SWOT · Strategic implications</h2>'
            '<p>Industry-level hypotheses, not verified ratings of individual companies or buying signals.</p>'
            f'<div class="p41-swot">{swot}</div></section>'
            f'<section><h2>Future outlook</h2><ul>{questions}</ul></section>')
