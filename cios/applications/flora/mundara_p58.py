"""P5.8 industry ecosystems: presentation crosswalks over existing public evidence.

Membership is a scoped exploration route, not a new canonical Twin, a source
admission decision, a market-share estimate or an assertion of current contracts.
"""
from html import escape as e
from .mundara_views import ROOT

B, A, G, E, T, C = (ROOT+'/'+slug for slug in (
    'banking','aviation','central-government','energy','technology','telecommunications'))

# Only exact retained disclosure IDs, never broad supplier or customer matching.
# (display name, industry, operating role, (provider, claim ID) pairs)
NEW_PROFILES = {
    B+'/bank-of-england': ('Bank of England', B, 'Payments and settlement infrastructure',
        (('accenture','r2-service-accenture-rtgs'),)),
    B+'/dojo': ('Dojo', B, 'Payments and settlement infrastructure',
        (('equinix','r2-customer-dojo'),)),
    A+'/rolls-royce-civil-aerospace': ('Rolls-Royce Civil Aerospace', A, 'Aircraft and engine services',
        (('databricks','r2-platform-databricks-rr-rolls-royce'),)),
    G+'/dwp-digital': ('DWP Digital', G, 'Digital delivery and shared services',
        (('hpe','r2-customer-dwp-hpe'),)),
    G+'/hmrc': ('HMRC', G, 'Departments and policy owners',
        (('equal-experts','r2-service-equal-hmrc-hmrc'),)),
    G+'/dsit': ('Department for Science, Innovation and Technology', G, 'Departments and policy owners',
        (('google-deepmind','r2-customer-dsit-deepmind'),)),
    G+'/department-for-transport': ('Department for Transport', G, 'Departments and policy owners',
        (('kainos','r2-service-kainos-dft-street-manager'),)),
    G+'/national-highways': ('National Highways', G, 'Delivery and assurance bodies',
        (('version-1','r2-service-version1-national-highways'),('kainos','r2-service-kainos-national-highways-lab'))),
    G+'/cafcass': ('Cafcass', G, 'Delivery and assurance bodies',
        (('version-1','r2-service-version1-cafcass-case'),)),
    G+'/acas': ('Acas', G, 'Delivery and assurance bodies',
        (('node4','r2-service-node4-acas-case'),)),
    G+'/nhs-england': ('NHS England (disclosed programme)', G, 'Delivery and assurance bodies',
        (('kainos','r2-service-kainos-nhs-uec'),)),
    G+'/nhs-sbs': ('NHS Shared Business Services', G, 'Digital delivery and shared services',
        (('oracle','r2-customer-nhs-sbs-oracle'),)),
    E+'/centrica': ('Centrica', E, 'Supply and customer energy services',
        (('sap','r2-platform-sap-centrica-centrica'),)),
    E+'/electricity-north-west': ('Electricity North West', E, 'Transmission and distribution networks',
        (('wipro','r2-service-wipro-electricity-northwest'),)),
    E+'/aggreko': ('Aggreko', E, 'Flexible power and energy services',
        (('wipro','r2-service-wipro-uki-aggreko'),)),
    E+'/bp': ('bp', E, 'Energy production and supply',
        (('infosys','r2-service-infosys-bp-bp'),)),
    E+'/orsted': ('Ørsted', E, 'Energy production and supply',
        (('atos-eviden','r2-service-eviden-orsted-case'),)),
    E+'/serica-energy': ('Serica Energy', E, 'Energy production and supply',
        (('sap','r2-platform-sap-serica-case'),)),
}
PENDING = {
    B: ('Pay.UK','Visa and Mastercard UK operating scope','Standard Chartered UK scope'),
    A: ('NATS','Gatwick','Manchester Airports Group','Independent maintenance providers'),
    G: ('Ministry of Defence','Ministry of Justice','Department for Education','HM Treasury'),
    E: ('NESO','Octopus Energy','SSE','EDF Energy','Other distribution networks'),
    C: ('Cellnex UK','Independent wholesale connectivity','Other fixed and mobile network operators'),
}
# These canonical technology routes are supporting digital infrastructure,
# not new UK telecommunications operators or duplicate enterprise identities.
TELECOM_SUPPORT = {
    'telehouse': frozenset(('r2-breadth-telehouse',)),
    'pulsant': frozenset(('r2-breadth-pulsant','r2-breadth-pulsant-edge')),
    'equinix': frozenset(('r2-breadth-equinix',)),
}

# Editorial mechanism lenses. A linked contributor supplies evidence for its
# disclosed scope, not proof of every aspect of the conceptual mechanism.
# Each group has a question/logic, a curated set of paths, and topic preference.
LENSES = {
    A: (
        ('Capacity is committed before passengers fly. Slots, aircraft and airport access constrain how much can be sold.',
         (A+'/easyjet',A+'/heathrow'),('market','operations')),
        ('Revenue depends on selling the available seats and services; traffic, yield and ancillary spending tell different stories.',
         (A+'/easyjet',A+'/british-airways',A+'/heathrow'),('market','finance')),
        ('Reliable delivery coordinates aircraft health, airport services and turnaround; a supplier case is not a whole-airline outcome.',
         (A+'/rolls-royce-civil-aerospace',A+'/easyjet',A+'/heathrow'),('partners','operations','technology')),
        ('Disruption and operating costs affect cash generation; distinguish recovery capability from measured margin or savings.',
         (A+'/british-airways',A+'/easyjet'),('operations','finance','partners')),
    ),
    B: (
        ('Deposits and other funding finance assets. Funding stability and cost matter alongside lending demand.',
         (B+'/lloyds',B+'/nationwide',B+'/skipton'),('finance','market')),
        ('Credit decisions turn customer demand into assets and risk exposure; price, losses and service costs shape returns.',
         (B+'/lloyds',B+'/allica',B+'/oaknorth',B+'/natwest'),('finance','operations')),
        ('Payments require customer-facing services, settlement and resilient infrastructure; a central bank is not a retail bank.',
         (B+'/bank-of-england',B+'/dojo',B+'/natwest',B+'/lloyds'),('partners','operations','technology')),
        ('Capital, liquidity and controls protect continuity while returns depend on income, losses and costs.',
         (B+'/barclays',B+'/lloyds',B+'/hsbc-uk',B+'/santander-uk'),('finance','technology','strategy')),
    ),
    G: (
        ('Budgets and statutory responsibilities set the outcomes to pursue; allocated spending is not supplier revenue.',
         (G+'/defra',G+'/dsit',G+'/department-for-transport'),('strategy','finance','partners')),
        ('Delivery bodies translate mandates into services for people and businesses; demand, eligibility and service outcomes matter.',
         (G+'/national-highways',G+'/cafcass',G+'/acas',G+'/nhs-england'),('operations','partners')),
        ('Technology and shared services support workflow delivery; adoption, cost and service quality require separate evidence.',
         (G+'/dwp-digital',G+'/hmrc',G+'/nhs-sbs'),('partners','technology','operations')),
        ('Assurance depends on demonstrating outcomes within the responsible body’s remit, not simply reporting activity.',
         (G+'/defra',G+'/national-highways',G+'/nhs-england'),('operations','strategy','partners')),
    ),
    E: (
        ('Production and procurement provide energy; asset output, commodity exposure and contracted supply have different economics.',
         (E+'/serica-energy',E+'/orsted',E+'/bp'),('operations','partners','finance')),
        ('Networks invest in capacity and connections within regulatory and delivery constraints; allowances are not realised spending.',
         (E+'/national-grid',E+'/electricity-north-west'),('finance','operations','partners')),
        ('Reliably delivering energy requires monitoring, network operation and resilient assets; separate operating evidence from future plans.',
         (E+'/national-grid',E+'/orsted',E+'/electricity-north-west'),('operations','technology','partners')),
        ('Customer demand and flexibility shape service needs; distinguish energy supply, temporary power and back-office transformation.',
         (E+'/centrica',E+'/aggreko'),('partners','operations','finance')),
    ),
    T: (
        ('Compute, chips and cloud capacity underpin services; intellectual-property licensing and infrastructure consumption earn revenue differently.',
         (T+'/arm',T+'/nvidia',T+'/aws',T+'/google-cloud'),('finance','technology','operations')),
        ('Platforms combine software, data and AI capabilities. Product availability is not evidence of customer adoption.',
         (T+'/microsoft',T+'/sap',T+'/databricks',T+'/servicenow'),('technology','partners','finance')),
        ('Implementation converts product capability into workflows and services; test delivery scope and measured outcomes.',
         (T+'/accenture',T+'/sopra-steria',T+'/kainos',T+'/equal-experts'),('partners','operations','technology')),
        ('Customer value depends on adoption, operating change and outcomes. Individual case studies cannot establish economy-wide productivity.',
         (T+'/hpe',T+'/oracle',T+'/equinix',T+'/kainos'),('partners','operations','technology')),
    ),
    C: (
        ('Build-out commits capital to network reach. Premises passed, capacity and active connections are different measures.',
         (C+'/bt',T+'/cityfibre'),('operations','market','finance')),
        ('Wholesale access and supporting interconnection connect infrastructure to service providers; colocation is not a mobile network.',
         (C+'/bt',T+'/cityfibre',T+'/telehouse',T+'/equinix'),('operations','technology','market')),
        ('Retail and business services convert connectivity into subscriptions and usage; compare like-for-like reporting perimeters.',
         (T+'/vodafonethree',T+'/virgin-media-o2',C+'/bt'),('market','operations','technology')),
        ('Reliability, adoption and costs affect future reinvestment; a supporting data-centre offer does not establish network returns.',
         (C+'/bt',T+'/pulsant',T+'/virgin-media-o2'),('finance','operations','technology')),
    ),
}

# P5.9 contributors are selected only if their scoped evidence is eligible.
# New disclosures are read first; existing reference contributors remain linked.
_EXPANSION = {
    A: (("mag", "london-stansted", "london-luton", "gatwick", "nats"), ("ryanair", "virgin-atlantic", "gatwick", "mag"), ("nats", "london-stansted", "gatwick"), ("ryanair", "virgin-atlantic")),
    B: (("coventry", "atom", "metro-bank", "monzo"), ("starling", "aldermore", "atom", "coventry"), ("monzo", "starling"), ("monzo", "starling", "metro-bank", "aldermore")),
    G: (("ministry-of-defence", "hm-treasury", "department-for-education", "cabinet-office"), ("dwp", "dhsc", "dvla", "companies-house", "rural-payments-agency"), ("dvla", "dwp", "ministry-of-justice", "hmrc"), ("environment-agency", "home-office", "desnz", "mhclg", "cabinet-office")),
    E: (("edf-energy", "sse"), ("scottish-power-transmission", "sse", "neso"), ("neso", "scottish-power-transmission", "edf-energy"), ("octopus-energy", "eon-next", "edf-energy")),
    T: (("amd", "intel", "equinix"), ("snowflake", "oracle", "salesforce"), ("cognizant", "version-1", "ntt-data"), ("dell", "node4", "wipro")),
    C: (("cellnex-uk", "pxc"), ("pxc", "cellnex-uk"), ("talktalk", "pxc"), ("cellnex-uk", "talktalk")),
}
for _parent, _roles in _EXPANSION.items():
    LENSES[_parent] = tuple((logic, tuple(dict.fromkeys(tuple(_parent+'/'+slug for slug in extra) + paths)), topics)
                           for (logic, paths, topics), extra in zip(LENSES[_parent], _roles))

# Additional strictly admitted operating-role contributors. Wider adjacent roles
# are explored in the directory, not treated as core mechanisms.
_P510_CORE = {
    B: ((), (), ('pay-uk',), ()),
    A: ((), (), ('menzies',), ()),
    G: ((), ('met-office',), (), ()),
    E: ((), ('national-gas', 'cadent'), (), ()),
    C: ((), ('nexfibre',), ('giffgaff',), ()),
}
for _parent, _roles in _P510_CORE.items():
    LENSES[_parent] = tuple((logic, tuple(dict.fromkeys(paths + tuple(_parent+'/'+slug for slug in extra))), topics)
                           for (logic, paths, topics), extra in zip(LENSES[_parent], _roles))


def _link(path, label):
    return f'<a href="{e(path, quote=True)}">{e(label)}</a>'


def ecosystem(path):
    """Show the existing operating-role vocabulary with current contributor links."""
    from . import mundara_p54 as p54, mundara_p55_intelligence as brief, mundara_p5 as p5
    from .mundara_p510 import SCOPES
    scope_note = SCOPES[path.rsplit('/', 1)[-1]][1]
    observations = brief.collect(path)
    by_path = {}
    for item in observations:
        for route, name in item.contributors:
            by_path.setdefault(route, []).append((name, item))
    cards = []
    used = set()
    for (label, _, topic), (logic, routes, preferred) in zip(p54.ROLE_MOSAICS[path], LENSES[path]):
        participants = [(_link(route, by_path[route][0][0]), by_path[route]) for route in routes if route in by_path]
        # Prefer one distinct observation for this role; selection does not
        # imply a representative sample or validate the complete mechanism.
        selected = None
        for _, items in participants:
            for kind in (*preferred, None):
                selected = next(((name, item) for name, item in items
                                 if (kind is None or item.topic == kind)
                                 and (item.identifier,item.revision,item.binding) not in used), None)
                if selected:
                    break
            if selected:
                break
        reading = '<p class="p58-gap">No distinct eligible disclosure selected for this role. Explore the industry evidence or return when coverage expands.</p>'
        if selected:
            name, item = selected
            used.add((item.identifier,item.revision,item.binding))
            reading = (f'<div class="p58-reading"><p class="kicker">Scoped disclosure · {e(name)}</p>'
                       f'<h4>{e(item.title)}</h4><p>{e(item.summary)}</p>'
                       f'<small>{e(item.scope)} · {e(item.period)}</small>'
                       '<details><summary>Source and reporting basis</summary>'
                       f'<p>{_link(item.url,item.source_title)} · {e(item.publisher)}'
                       f' · {e(item.published or "Publication date not established")}<br>Retrieved {e(item.retrieved)}'
                       f'<br>{e(item.locator)}<br>Reviewed revision <code>{e(item.revision)}</code>'
                       + (f'<br>Binding <code>{e(item.binding)}</code>' if item.binding else '')
                       + '</p></details></div>')
        links = '<p class="p58-contributors">'+ ' · '.join(link for link, _ in participants)+'</p>' if participants else ''
        mechanism = '<p>'+p5.link(path,'inside',topic,text='Explore the detailed mechanism →')+'</p>' if topic else ''
        cards.append(f'<article class="p58-role"><h3>{e(label)}</h3><p>{e(logic)}</p>'+links+reading+mechanism+'</article>')
    from .mundara_p6_experience import activities
    return (activities(path) + '<section class="p54-p58-ecosystem" aria-label="Industry ecosystem"><h2>Inside the industry ecosystem</h2>'
            '<p>Follow the operating roles, then explore the enterprises and their evidence. The mechanisms are analytical; disclosures apply only to their stated scope.</p>'
            f'<p>{e(scope_note)}</p>'
            '<div class="p58-role-grid">'+''.join(cards)+'</div><p>'
            +p5.link(path,'landscape','enterprises',text='Explore the full enterprise directory and wider operating roles →')+'</p></section>')


def industry_inside(path, place):
    from . import mundara_p51 as p51
    headlines = {
        G: ('From mandate to measurable outcomes','Follow spending authority, delivery bodies, digital services and assurance.'),
        E: ('From energy production to reliable supply','Follow production, investment, network delivery and customer demand.'),
        T: ('From computing capacity to customer value','Follow infrastructure, platforms, implementation and adoption.'),
        C: ('From network investment to active connections','Follow build-out, wholesale access, retail services and reinvestment.'),
    }
    headline, copy = headlines[path]
    return p51.lead('Inside '+place.title,headline,copy,place.art,kind='industry')+ecosystem(path)


def scoped_profile(path, view, profile, records):
    """A bounded disclosure journey; do not simulate a researched operating model."""
    from . import mundara_p51 as p51, mundara_p5 as p5, mundara_p53 as p53, mundara_experience as x
    view_label = {'landscape':'Overview','inside':'Inside','forces':"What’s changing"}[view]
    nav = '<p>'+p5.link(profile.parent,'landscape','enterprises',text='All industry enterprises')+'</p>'
    body = (f'<header class="p51-title"><p class="kicker">{e(profile.group)} · {view_label}</p><h1>{e(profile.name)}</h1>'
            '<p>Scoped research profile · not a completed enterprise twin.</p>'+nav+'</header>')
    if not records:
        return body+'<p>No eligible scoped evidence is currently available. Return to the industry ecosystem.</p>', ''
    body += ('<figure class="p53-sector-figure">'+p51.image(profile.art,'Conceptual sector illustration')
             +'<figcaption>Industry illustration, not an enterprise facility.</figcaption></figure>')
    if view == 'inside':
        body += '<h2>Disclosed operating context</h2><p>These records describe named activities or relationships, not the entire organisation, technology estate or current supplier contracts.</p>'
    elif view == 'forces':
        body += ('<h2>Questions to investigate</h2><p>Analytical questions, not confirmed enterprise impacts or buying signals.</p>'
                 '<ul><li>Which disclosed activity remains in scope, and what has changed since the reporting date?</li>'
                 '<li>What operational outcomes, cost basis and service measures are independently evidenced?</li>'
                 '<li>Which responsibilities and suppliers are confirmed, and which remain unverified?</li></ul>')
    else:
        body += '<h2>What is known</h2><p>Retained reviewed disclosures give a starting point. No enterprise-wide financial, market-share or operating claims are inferred.</p>'
    from .mundara_p75_depth import render as dot_depth
    body += dot_depth(path,view,records)
    for row in records:
        body += p5.row_summary(row)
        provider = next((key for key, identifier in profile.relationships if identifier == row['id']), None)
        route = T+'/'+provider if provider else ''
        if route in x.PLACES:
            body += '<p>'+_link(route,'Explore '+x.PLACES[route].title+' →')+'</p>'
        body += '<details class="p53-source-line"><summary>Source and reporting basis</summary>'+p53.source_row(row)+'</details>'
    body += '<p>'+p5.link(profile.parent,'inside',text='Explore the industry ecosystem →')+'</p>'
    return body,''.join(p53.source_row(row) for row in records)
