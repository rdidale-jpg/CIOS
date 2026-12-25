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
    """One identity block: illustrated subject, optional enterprise parent and visible tabs."""
    from .mundara_experience import _art
    parent = f'<nav class="p41-crumbs" aria-label="Parent industry">{trail}</nav>' if trail else ''
    return (f'<header class="p41-context"><div class="p41-subject">{_art(place.art)}'
            f'<div class="p41-identity">{parent}'
            f'<h1>{e(place.title)}</h1></div>{coverage}</div>{tabs}</header>')


def directory(path):
    from . import mundara_experience as x, mundara_connections as connected
    from .mundara_twin_evidence import published_evidence, published_evidence_many
    from .mundara_p54 import directory_card
    from .mundara_p55_intelligence import TELECOM_MEMBERS, telecom_members

    slug = path.rsplit('/', 1)[-1]
    anchor, label, role = ANCHORS[slug]
    anchor_path = path + '/' + anchor
    # Existing public identity path, not an assertion of exhaustive or current research.
    ref_art = {'defra':'p55-ref-defra', 'arm':'p55-ref-arm', 'bt':'p55-ref-bt', 'national-grid':'p55-ref-grid',
               'lloyds':'lloyds', 'easyjet':'easyjet'}
    cards = [directory_card(label, anchor_path, ref_art[anchor], role, 'Connected reference enterprise')]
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
            f'<ul>{"".join(rows)}</ul>'
            + (f'<p>{e(connected.DESCRIPTIONS[group])} {x._link(x._topic_url("landscape", group, path), "District evidence and scope")}</p>'
               if group in connected.LABELS and group in connected.DESCRIPTIONS else '')
            + '</details>' for group, rows in sorted(groups.items())) + '<details><summary>Provider comparisons</summary><p>' + x._link('/industries/technology/experience/participants', 'Provider comparison by disclosed scope') + '</p></details></section>'
    if slug == 'telecommunications':
        projected = published_evidence_many(TELECOM_MEMBERS, include_r2=True)
        groups = {}
        for route, rows in telecom_members(projected, x.PLACES):
            group = 'Wholesale and fixed networks' if route.endswith('/cityfibre') else 'Mobile and fixed networks'
            name = x.PLACES[route].title
            groups.setdefault(group, []).append(directory_card(name, route, None,
                rows[0]['title'], 'Reviewed disclosure · connected technology profile'))
        directory_body = ''.join(f'<section class="p54-role-group"><h2>{e(group)}</h2>'
                                 f'<div class="p54-gallery">{"".join(items)}</div></section>'
                                 for group, items in sorted(groups.items()))
    if slug == 'central-government':
        rows = {row['id']:row for row in published_evidence('defra')}
        if row := rows.get('defra-water'):
            for name, remit in (('Environment Agency', 'Water monitoring and regulation'),
                                 ('Ofwat', 'Economic regulation of water')):
                cards.append(f'<article><h3>{e(name)}</h3><p>{e(remit)}</p>'
                             '<small>Named delivery or regulatory body · no connected Twin</small>'
                             f'<details><summary>Reported role and scope</summary><p>{e(row["summary"])}</p>'
                             f'<p>{x._link(row["url"], row["source_title"])} · {e(row["period"])} · {e(row["locator"])}</p></details></article>')
    if slug == 'aviation':
        from .mundara_growth_evidence import published_records
        from .mundara_p5 import EASYJET, link
        record = published_records().get('ej-dhl')
        if record:
            cards.append(f'<article><h3>{link(EASYJET,"inside","dhl",text=record.organisation)}</h3>'
                         f'<p>{e(record.summary)}</p><small>{e(record.published)} · {e(record.stage)}</small>'
                         f'<p>{x._link(record.source_url,record.source_title)}</p></article>')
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
    return ('<section class="p54-directory" aria-label="Enterprise directory"><h2>Enterprises and participants</h2>'
            '<p>Connected reference enterprises and reviewed market participants. This is not an exhaustive market list or ranking.</p>'
            f'<div class="p41-directory p54-gallery">{"".join(cards)}</div>{directory_body}'
            f'<section><h2>Industry roles</h2><ul class="flow">{roles}</ul></section></section>')


def contextual_evidence(slug, *, factors=None):
    """Group eligible evidence by factor, never infer a sector-wide result from a Twin."""
    from . import mundara_experience as x
    from . import mundara_twin_analysis as analysis
    from .supabase_identity import public_read
    from .mundara_twin_evidence import published_evidence

    evidence, headline = {}, ""
    with public_read():
        if slug in {'banking', 'aviation'}:
            source_topics = (('Economic', 'finance'), ('Social', 'market'),
                             ('Technological', 'technology'), ('Legal', 'operations'),
                             ('Environmental', 'strategy'))
            source_topics = tuple((factor, topic) for factor, topic in source_topics
                                  if factors is None or factor in factors)
            seen = set()
            try:
                grouped = analysis.statements_by_topic('', slug, (topic for _, topic in source_topics)) if source_topics else {}
            except (OSError, ValueError, KeyError, PermissionError):
                grouped = {}
            for factor, topic in source_topics:
                statements = []
                for item in grouped.get(topic, ()):
                    # Same evidence can inform several mechanisms; present once.
                    if item.text not in seen and x.presentation.eligible(item):
                        seen.add(item.text)
                        statements.append(x.presentation.render(item, compact=True))
                        if factor == 'Economic' and not headline and item.semantic_type == 'reported':
                            headline = f'{item.text} ({item.period})'
                if statements:
                    evidence[factor] = ''.join(statements)
        elif slug == 'energy':
            _, policy = x.investment(public=True)
            if policy:
                evidence['Political'] = x._policy(policy, evidence_jump=False) + x._evidence(None, policy, public=True)
                headline = (f'£{policy[3]/1000:.1f}bn upfront RIIO-3 funding for Great Britain electricity transmission, '
                            'gas transmission and gas distribution, 2026–31; not commissioned capacity.')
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
            lead_id = {'technology': 'arm-demand', 'central-government': 'defra-flood',
                       'telecommunications': 'bt-cash'}[slug]
            lead = next((row for row in published_evidence(entity) if row['id'] == lead_id), None)
            if lead:
                # Existing source-bound facet title and explicit named reporting scope.
                label = {'arm': 'Arm', 'defra': 'Environment Agency', 'bt': 'BT Group'}[entity]
                headline = f'{label}: {lead["title"]}. {lead["perimeter"]} · {lead["period"]}.'
            if slug == 'technology':
                from .mundara_r2_economics import SUBJECT, render as economics
                if any(row['topic'] in {'strategy', 'technology', 'market'}
                       for row in published_evidence(SUBJECT, include_r2=True)):
                    evidence['Technological'] = economics('forces') + evidence.get('Technological', '')
    return evidence, headline


# Original editorial synthesis of the mechanisms above; not assertions of a
# trend, relative importance, a purchase decision or verified future outcome.
SHIFTS = {
    'banking': (
        ('Funding and credit quality', 'The balance between deposit costs, asset repricing and losses determines whether income becomes profit.'),
        ('Digital service and resilience', 'Automation only creates durable value when it improves service without weakening controls.'),
        ('Capital and climate exposure', 'Capital requirements and borrower exposure shape which lending can be sustained.'),
    ),
    'aviation': (
        ('Margin and fleet productivity', 'Fuel, labour and financing pressure make yield and aircraft utilisation inseparable.'),
        ('Operational intelligence', 'Better planning and disruption recovery may release capacity without more aircraft; safety assurance remains essential.'),
        ('Decarbonisation economics', 'Alternative fuel obligations, availability and cost can change the economics of routes and fleets.'),
    ),
    'energy': (
        ('Funded capacity versus delivered capacity', 'A regulatory allowance is not a commissioned connection; delivery timing governs usable power.'),
        ('Demand and flexibility', 'Electrification and local demand may change which combinations of networks and flexibility make economic sense.'),
        ('Delivery and resilience', 'Capital cost, consent and equipment supply can determine whether resilience investment is realised.'),
    ),
    'technology': (
        ('AI workload economics', 'New capability creates value only where demand, deployment costs and measurable outcomes align.'),
        ('Compute, power and integration', 'A bottleneck in chips, hosting, connectivity or implementation can shift where value is captured.'),
        ('Trust and monetisation', 'Security, skills and adoption affect whether investment becomes repeatable commercial returns.'),
    ),
    'central-government': (
        ('Spending and public outcomes', 'A policy priority or settlement becomes meaningful only when an accountable body delivers measurable outcomes.'),
        ('Service redesign and automation', 'Productivity depends on deployment, handling exceptions and keeping services accessible.'),
        ('Delivery and statutory responsibility', 'Procurement, legal remit and climate obligations shape which body must act and how.'),
    ),
    'telecommunications': (
        ('Coverage versus active services', 'Investment in footprint earns returns only as customers use services at sustainable prices.'),
        ('Convergence and automation', 'Access technology and service operations can change unit costs if adoption and reliability follow.'),
        ('Network resilience and obligations', 'Security, wholesale rules, power and asset lifecycle shape what operators must maintain.'),
    ),
}


def strategic_brief(shifts, headline=""):
    cards = ''.join(f'<article><h3>{e(title)}</h3><p>{e(copy)}</p></article>'
                    for title, copy in shifts)
    return ('<section class="p43-brief" aria-label="Strategic shifts">'
            '<h2>The strategic shifts</h2><p>Analytical judgement, not a forecast or a ranking of forces.</p>'
            f'<div class="p43-shifts">{cards}</div>'
            + (f'<p class="p43-reported"><strong>Reported context:</strong> {e(headline)}</p>' if headline else '')
            + '</section>')


def forces(slug, *, editorial=True):
    evidence, headline = contextual_evidence(slug)
    if not editorial:
        # The authorised composition retains the existing P4.1 presentation.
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
    cards, supporting = [], []
    for factor, (title, mechanism, watch) in zip(FACTORS, LENSES[slug]):
        proof = evidence.get(factor)
        gap = '<small class="p43-gap">Evidence gap</small>' if not proof else ''
        if slug in {'aviation','banking'}:
            from .mundara_p5 import link, ROOT
            heading = link(ROOT + '/' + slug, 'forces', factor.lower(), text=title)
        else:
            heading = e(title)
        cards.append(f'<article class="p41-force"><p class="p41-factor">{factor}</p>'
                     f'<h3>{heading}</h3><p>{e(mechanism)}</p>{gap}</article>')
        supporting.append(f'<section><h3>{factor} · {e(title)}</h3>'
                          f'<p><strong>Watch:</strong> {e(watch)}</p>'
                          + (proof or '<p>Industry-specific evidence not established.</p>') + '</section>')
    swot = ''.join(f'<article><h3>{label}</h3><p>{e(value)}</p></article>'
                   for label, value in zip(('Strengths', 'Weaknesses', 'Opportunities', 'Threats'), SWOT[slug]))
    questions = ''.join(f'<li>{e(q)}</li>' for q in QUESTIONS[slug])
    return (strategic_brief(SHIFTS[slug], headline)
            + '<div class="p43-analysis"><section class="p43-pestle" aria-label="PESTLE analysis"><h2>PESTLE · External forces</h2>'
            '<p>Factors to test. Evidence gaps are marked; examples are not proof of a sector-wide outcome.</p>'
            f'<div class="p41-force-grid">{"".join(cards)}</div></section>'
            '<div class="p43-strategy"><section class="p43-implications" aria-label="SWOT analysis"><h2>SWOT · Strategic implications</h2>'
            '<p>Structural hypotheses, not company ratings or buying signals.</p>'
            f'<div class="p41-swot">{swot}</div></section>'
            f'<section class="p43-outlook"><h2>Future outlook</h2><ul>{questions}</ul></section></div></div>'
            '<details class="p43-evidence"><summary>Evidence and limitations</summary>'
            + ''.join(supporting) + '</details>')
