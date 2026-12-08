"""Mundara's public composition over Flora's existing intelligence owners."""
from dataclasses import dataclass
from html import escape as e

from . import intelligence_presentation as presentation, visual_v2
from .mundara_views import ROOT, VIEWS, _company, _evidence, _policy
from .mundara_investment import investment


@dataclass(frozen=True)
class Place:
    title: str
    art: str
    parent: str
    detail: str
    domain: str = ''
    enterprise: bool = False


ENERGY = ROOT + '/energy'
GRID = ENERGY + '/national-grid'
BANKING = ROOT + '/banking'
AVIATION = ROOT + '/aviation'
TELECOM = ROOT + '/telecommunications'
PLACES = {
    ROOT: Place('United Kingdom', 'uk', '', '/flora'),
    ENERGY: Place('Energy & Utilities', 'energy', ROOT, '/macro?market=GB'),
    GRID: Place('National Grid', 'energy', ENERGY, ''),
    BANKING: Place('UK Banking', 'banking', ROOT, '/industries/banking', 'banking'),
    BANKING + '/lloyds': Place('Lloyds Banking Group', 'lloyds', BANKING, '/enterprises/lloyds', 'banking', True),
    TELECOM: Place('Telecommunications', 'uk', ROOT, '/visual-v2/pestle?market=GB&factor=technological'),
    AVIATION: Place('Commercial Aviation', 'aviation', ROOT, '/industries/aviation', 'aviation'),
    AVIATION + '/easyjet': Place('easyJet', 'easyjet', AVIATION, '/enterprises/easyjet', 'aviation', True),
}
INDUSTRIES = (
    ('Banking', BANKING, 'How funding and credit support customers'),
    ('Commercial Aviation', AVIATION, 'How airlines turn capacity into earnings'),
    ('Energy & Utilities', ENERGY, 'How networks connect investment to capacity'),
    ('Technology', '/industries/technology/experience', 'Eight districts, providers and comparisons'),
    ('Telecommunications', TELECOM, 'Connectivity dependencies in the UK economy'),
)

STYLE = """
:root{--ink:#244c3c;--muted:#5b6c5f;--bg:#f4f1e7;--panel:#fffdf6;--desk:#ececdf;--line:#d1dbcc;--gold:#aa8756}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:14px/1.55 system-ui,sans-serif}
a{color:inherit;text-decoration-color:#8da78d;text-underline-offset:.22em}a:focus-visible,summary:focus-visible{outline:3px solid var(--gold);outline-offset:3px}
h1,h2,h3{font:normal 1.5rem/1.15 Georgia,serif;margin:0 0 .55em}h1{font-size:clamp(2rem,3.8vw,3.35rem)}
p{margin:0 0 .85em}small{color:var(--muted)}code{overflow-wrap:anywhere}img{display:block;width:100%;object-fit:cover}
.mast,.frame{max-width:1600px;margin:auto;padding:12px 24px}.mast,.mast nav,.perspective,.hero,.breadcrumbs{display:flex;align-items:center;gap:12px;flex-wrap:wrap}
.mast{justify-content:flex-start;border-bottom:1px solid #d4d8c9;background:#fbf9f1}.flora-link{margin-left:auto}.brand-strap{font-size:.72rem;color:var(--muted);max-width:125px}.brand{font:27px Georgia,serif;letter-spacing:4px;text-decoration:none}.mast nav a,.perspective a{padding:8px 10px;text-decoration:none;border-radius:4px}
a[aria-current]{background:#dce7d4;font-weight:700}.mast nav{gap:4px}.hero{isolation:isolate;position:relative;min-height:112px;align-items:end;padding:14px 18px;background:#244c3c;color:white;border-radius:6px;overflow:hidden}
.home-hero{padding:clamp(24px,4vw,56px);min-height:295px;border:1px solid #d4d8c9;border-radius:13px;background:var(--panel)}.home-hero p{max-width:540px}.home-hero .cta{display:inline-block;padding:10px 16px;border-radius:5px;background:#244c3c;color:white;text-decoration:none;font-weight:700}.home-cards .entry{padding:0;overflow:hidden}.home-cards img{height:135px}.home-card-copy{padding:16px}.home-card-copy a{display:block;margin-top:10px}.home-section{margin-top:24px}.left nav{background:#244c3c;padding-inline:10px;border-radius:4px}.left nav a{color:white;border-color:#567363}.left nav a:hover{color:#f2e9d8}.hero img{position:absolute;inset:0;height:100%;z-index:-2}.hero:before{content:"";position:absolute;inset:0;background:linear-gradient(0deg,#142c20dc,transparent 90%);z-index:-1}
.perspective{padding:8px 0;border-bottom:1px solid var(--line);margin-bottom:10px;gap:4px}.perspective .place-label{font:1.2rem Georgia,serif;margin-right:auto}.perspective a{min-height:36px}.perspective a{background:#efeee4;border:1px solid var(--line)}.perspective a[aria-current]{background:#dce7d4}
.shell{display:grid;grid-template-columns:minmax(150px, .75fr) minmax(0,2.65fr) minmax(215px,1fr);gap:16px;align-items:start}
.shell>*{min-width:0}.left,.desk,.centre article,.entry{padding:14px;background:var(--panel);border:1px solid var(--line);border-radius:6px}.centre article{padding:20px}
.left img{height:clamp(120px,15vw,225px);border-radius:4px;margin:0 0 12px}.left nav{display:grid}.left nav a{padding:8px 0;border-bottom:1px solid var(--line)}
.desk{background:var(--desk)}.desk h2{font-size:1.35rem}.desk dl{margin:0}.desk dt,.kicker{font-size:.72rem;font-weight:750;letter-spacing:.09em;text-transform:uppercase;color:#536b56}.desk dd{margin:2px 0 12px}
.centre article{margin:0 0 12px}.centre details{margin-top:12px}summary{cursor:pointer}.centre ul{padding-left:24px}
.deck{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:9px;margin:12px 0}.entry{display:block;text-decoration:none}.entry strong,.entry span{display:block}.entry span{color:var(--muted)}
.metrics{display:flex;gap:18px;flex-wrap:wrap;border-bottom:1px solid var(--line);margin-bottom:12px;padding-bottom:10px}.metrics strong,.amount{font:1.85rem Georgia,serif}
.bars{list-style:none;padding:0!important}.bars li{display:grid;grid-template-columns:minmax(110px,1.25fr) 2fr 3rem;align-items:center;gap:7px;margin:.45em 0}.bars meter{width:100%;height:14px;accent-color:#6b8970}.bars meter::-webkit-meter-optimum-value{background:#718e74}.measure-strip{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin:12px 0}.measure-strip div{padding:12px;background:#dfe8d9;border-radius:4px}.measure-strip strong{display:block;font:1.65rem Georgia,serif}
.flow{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));list-style:none;padding:0!important;gap:7px}.flow li{padding:10px;background:#e5ecdd;border-top:3px solid #769579}
.split{display:flex;height:15px;background:#ae8765;border-radius:6px;overflow:hidden}.split span:first-child{background:#466b59}.split span:nth-child(2){background:#7e9f7d}
.skip{position:absolute;left:12px;top:-100px;background:white;padding:10px}.skip:focus{top:8px;z-index:4}
@media(max-width:950px){.shell{grid-template-columns:minmax(0,2.3fr) minmax(185px,1fr)}.left{grid-column:1/-1;display:flex;align-items:center;flex-wrap:wrap;gap:8px 12px;padding:8px 12px}.left img,.left .kicker{display:none}.left h2{margin:0}.left nav{display:flex;gap:12px;flex-wrap:wrap}.left nav a{border:0;padding:4px 0}.mast,.frame{padding-inline:16px}.hero{min-height:94px}}
@media(max-width:580px){.shell{display:flex;flex-direction:column}.shell>*{width:100%}.left img{display:none}.left nav{gap:0 10px}.deck,.flow{grid-template-columns:1fr}.mast,.frame{padding-inline:10px}.hero{min-height:75px}}
"""


def _link(url, label, current=False):
    selected = ' aria-current="page"' if current else ''
    return f'<a href="{e(url, quote=True)}"{selected}>{e(label)}</a>'


def _art(name):
    return f'<img src="/mundara/art/{e(name)}" alt="" width="768" height="400">'


def _document(title, body, current):
    links = (('/', 'Home'), (ROOT, 'Explore'), ('/mundara/scenarios', 'Scenario Lab'), ('/mundara/growth', 'Growth'))
    nav = ''.join(_link(url, label, url == current) for url, label in links)
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
    <meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)} · Mundara</title>
    <style>{STYLE}</style></head><body><a class="skip" href="#content">Skip to intelligence</a>
    <header class="mast"><a class="brand" href="/">MUNDARA</a><span class="brand-strap">Understand today. Explore tomorrow.</span><nav aria-label="Primary">{nav}</nav>
    <span class="flora-link">{_link('/flora', 'Flora tools')}</span></header><div class="frame">{body}</div></body></html>"""


def _deck(rows):
    return '<div class="deck">' + ''.join(
        f'<a class="entry" href="{e(url, quote=True)}"><strong>{e(label)} →</strong><span>{e(copy)}</span></a>'
        for label, url, copy in rows
    ) + '</div>'


def _desk(take, why, challenge, watch, question, evidence):
    rows = (('What matters', take), ('Why it matters', why), ('Challenge the conclusion', challenge),
            ('What to watch', watch), ('Next question', question))
    return '<aside class="desk" aria-labelledby="desk-title"><h2 id="desk-title">Intelligence Desk</h2><dl>' + ''.join(
        f'<dt>{label}</dt><dd>{e(value)}</dd>' for label, value in rows
    ) + '</dl><details><summary>Supporting evidence</summary>' + evidence + '</details></aside>'


def _sources(rows):
    return '<ul>' + ''.join(
        '<li>' + _link(row['url'], row['title']) + ' · ' + e(row.get('locator', '')) + '</li>'
        for row in rows
    ) + '</ul>'


def _article(title, text):
    return f'<article><h2>{e(title)}</h2><p>{e(text)}</p></article>'


def _flow(*steps):
    return '<ol class="flow">' + ''.join(f'<li>{e(step)}</li>' for step in steps) + '</ol>'


def _country(view):
    data = visual_v2.basis()
    growth = data['growth']
    total = data['display_total']
    districts = sorted(data['districts'], key=lambda row: row['weight_per_thousand'], reverse=True)
    evidence = _sources(data['sources']) + '<p>' + _link('/visual-v2?market=GB', 'Full national accounts view') + '</p>'
    if view == 'landscape':
        from . import leadership_agenda as agenda
        if agenda.fingerprint(data) != agenda._pins().get('existing_economy'):
            title = 'National accounts temporarily unavailable'
            return title, _deck(INDUSTRIES), _desk(title, 'The underlying data revision needs review.', 'No figures are shown for an unrecognised dataset.', 'A reviewed ONS revision.', 'Which industry do you want to explore?', evidence)
        bars = [f'<li><span>{e(row["label"])}</span><meter min="0" max="20" value="{row["weight_per_thousand"] / 10}" aria-label="{e(row["label"],quote=True)} share of UK GVA"></meter><strong>{row["weight_per_thousand"] / 10:.1f}%</strong></li>' for row in districts]
        top, remaining = ''.join(bars[:7]), ''.join(bars[7:])
        main = f"""<div class="metrics"><div><strong>{e(total)}</strong><br>2024 UK GVA · current basic prices</div>
        <div><strong>{growth['value_pct']:.1f}%</strong><br>Real GDP change · {e(growth['period'])}<br><small>vs {e(growth['comparison'])}</small></div></div>
        <article id="structure"><h2>Where the UK creates value</h2><p>Industry shares of 2024 UK GVA. Bars use the same scale.</p>
        <ul class="bars">{top}</ul><details><summary>All industry contributions</summary><ul class="bars">{remaining}</ul></details></article><h2 id="industries">Explore the industries</h2>{_deck(INDUSTRIES)}"""
        desk = ('The output base is broad and recent growth was services-led.', 'Sector mix gives a better starting point for commercial questions than the national average.',
                'The GDP growth period and GVA structure year differ. Broad sectors are wider than the industry twins.',
                'Whether output growth spreads to production and construction.', 'Which part of a customer’s market is actually growing?')
        return 'The shape of the UK economy', main, _desk(*desk, evidence)
    if view == 'forces':
        factors = [(key, visual_v2.insight(key)) for key in ('economic', 'technological', 'legal', 'environmental')]
        main = ''.join(f'<article id="{key}"><h2>{e(item["title"])}</h2><p>{e(item["text"])}</p><p>{e(item["effect"])}</p><details><summary>Evidence and limits</summary><p>{e(item["details"])}</p>{_sources(item["sources"])}</details></article>' for key, item in factors)
        main += _flow('Order and demand outlook', 'Capacity or resilience constraint', 'Enterprise decision to investigate')
        desk = ('Growth and resilience pressures reach different enterprises through different channels.', 'A capacity bottleneck and a demand shortfall imply different commercial responses.',
                'An aggregate movement establishes no enterprise impact.', 'Policy timing and actual capacity evidence.', 'Which dependency would first constrain delivery?')
        return 'What is changing the UK?', main, _desk(*desk, evidence)
    if view == 'inside':
        main = _article('Production creates income', 'Businesses create value added from labour, capital and intermediate inputs. Industry GVA shows where that activity takes place.') + _flow('Production and services', 'Household and business income', 'Demand and investment')
        main += _article('Infrastructure changes what can be delivered', 'Energy and connectivity underpin business activity. Test dependencies at site and project level before assuming that a national constraint applies.') + _deck(INDUSTRIES)
        desk = ('The economy connects through demand, financing and shared infrastructure.', 'A limit at an upstream supplier can affect industries that do not buy directly from it.',
                'The flows describe mechanisms. They are not quantified input–output or company relationships.',
                'Named investment projects, financing decisions and delivery dates.', 'Which upstream milestone controls a customer’s timetable?')
        return 'How the UK economy works', main, _desk(*desk, evidence)
    main = _article('Power and digital capacity', 'Grid investment and demand for reliable connectivity form a research lead. Validate geography, commissioning dates, demand and the buyer before drawing a commercial conclusion.')
    main += _article('Resilience and reporting', 'Policy and sector evidence point to changes worth investigating. Establish the effective obligations, affected workflow and incumbent capability.')
    main += _flow('Research lead: plausible issue', 'Buying signal: evidenced action', 'Qualified opportunity: governed in Flora') + _deck(INDUSTRIES)
    desk = ('Power availability and operational resilience warrant targeted investigation.', 'The value comes from validating a specific decision and its constraints.',
            'An announced programme or policy is insufficient to establish buying intent.',
            'A named buyer, procurement notice or funded delivery milestone.', 'Who owns the decision and what evidence would show it is open?')
    return 'Where change could become work', main, _desk(*desk, evidence)


ECONOMIC_MODELS = {
    'banking': {
        'industry': ('Funding, credit and customer outcomes', 'Banks turn funding into lending and services. The spread must absorb operating costs, impairment and capital costs.',
                     ('Collect deposits and wholesale funding', 'Deploy credit and deliver payments', 'Absorb loss and earn returns')),
        'enterprise': ('How Lloyds makes money', 'Retail and Commercial Banking link deposits, lending and payments. Insurance, pensions and investments earn on a different basis.',
                       ('Attract and retain customers', 'Deploy funding and price risk', 'Earn income after operating costs and impairment')),
        'inside': ('Customer operations, payments and credit', 'A decision at origination affects servicing, fraud checks and collections downstream.',
                   ('Originate and approve', 'Service and control', 'Resolve exceptions and recover')),
        'forces': ('Rates, competition and resilience', 'Repricing affects funding and lending at different speeds. Operational resilience requirements also affect how changes are delivered.',
                   ('Repricing or regulation', 'Product and operating response', 'Check outcomes and control performance')),
        'question': 'Which customer or operating outcome would establish that the intended change is working?',
        'signals': ('LBG-A2030-PLATFORMS', 'LBG-ENVOY-CONTROLS', 'LBG-BRAND26-TIMING'),
    },
    'aviation': {
        'industry': ('How flying converts activity into returns', 'Airlines sell capacity that expires at departure while aircraft, people and infrastructure must be financed ahead of demand.',
                     ('Commit fleet and slots', 'Sell seats and ancillary services', 'Fly, recover and turn aircraft')),
        'enterprise': ('How easyJet turns aircraft time into value', 'Network choices and customer demand govern how quickly planned seat capacity becomes revenue. Recovery cost and asset utilisation change the outcome.',
                       ('Deploy aircraft to a route', 'Convert demand into bookings', 'Deliver the schedule and recover disruption')),
        'inside': ('From schedule to reliable operation', 'Fleet availability, crew and ground turnaround affect both completion and recovery. A disrupted rotation can affect later departures.',
                   ('Plan the rotation', 'Coordinate aircraft, crew and ground', 'Recover and protect the next flight')),
        'forces': ('Cost, capacity and customer demand', 'Fuel, airport constraints and disruption can affect unit economics. Network mix and the ability to reprice determine who absorbs the effect.',
                   ('Cost or demand change', 'Adjust schedule and price', 'Track utilisation and recovery')),
        'question': 'Which measured operating outcome would justify changing fleet, airport or recovery practice?',
        'signals': ('AV-MRO', 'AV-CHAT', 'AV-FLEET', 'AV-NETWORK'),
    },
}


def _industry_facts(place, model, view):
    from .supabase_identity import public_read

    with public_read():
        return _eligible_industry_facts(place, model, view)


def _eligible_industry_facts(place, model, view):
    from .research_intelligence import source_import
    from .visual_streams import Context, current_data

    if place.enterprise and place.domain == 'aviation':
        from . import easyjet_capabilities
        ids = ('AV-FLEET', 'AV-NETWORK') if view == 'landscape' else model['signals']
        data = easyjet_capabilities._data()
        return tuple(item for key in ids if (item := easyjet_capabilities.fact(data, key)))
    if place.enterprise:
        from .lloyds_gold import facts_for
        data = current_data(Context('lloyds', 'landscape'))
        facts = facts_for(data)
        ids = ('LBG-Q326-PROFIT', 'LBG-Q326-DEPOSITS') if view == 'landscape' else model['signals']
        return tuple(facts[key] for key in ids if key in facts)
    from .research_intelligence.model import load_assessment
    data = load_assessment(place.domain)
    if source_import.working_restricted(data):
        return ()
    return tuple(
        item for claim in data['claims']
        if claim['asset_id'] == data['industry_twin_id']
        and claim.get('verification') == 'source_supported'
        and (item := presentation.claim_view(data, claim)) is not None
        and presentation.eligible(item)
    )[:4]


def _sector(path, place, view):
    model = ECONOMIC_MODELS[place.domain]
    if view == 'opportunities':
        title = 'Which change is still open?'
        text = 'Use current disclosures to form a research question. Confirm the buyer, open decision and purchasing path independently.'
        steps = ('Research lead', 'Evidence of a buying signal', 'Qualify in the authorised workspace')
    else:
        key = ('enterprise' if place.enterprise else 'industry') if view == 'landscape' else view
        title, text, steps = model[key]
    try:
        facts = _industry_facts(place, model, view)
    except (ValueError, OSError, KeyError, PermissionError):
        facts = ()
    facts_html = ''.join(presentation.render(item, compact=True) for item in facts)
    main = f'<article id="mechanism"><h2>{e(title)}</h2><p>{e(text)}</p>{_flow(*steps)}</article>'
    if place.enterprise and place.domain == 'banking' and view == 'landscape':
        main += _lloyds_comparisons()
    outlook = None
    if not place.enterprise and place.domain == 'aviation' and view == 'landscape':
        outlook = next((item for item in facts if all(value in item.text for value in ('USD1.165trn', 'USD23bn', '2.0%'))), None)
        if outlook is not None:
            main = _aviation_economics(outlook) + main
    main += '<article id="evidence"><h2>Reported evidence</h2>' + (facts_html or '<p>No matching eligible disclosure is available for this view.</p>') + '</article>'
    children = [(p.title, route + '?view=' + view, 'Explore the enterprise in context')
                for route, p in PLACES.items() if p.parent == path]
    main += _deck(children + [('Full Flora analysis', _detail(place, view), 'Open the existing models, comparisons and source context')])
    desk = _desk(steps[0], text, 'The operating sequence is an analytical model. Disclosures apply only to their named entity and period.',
                 'Evidence of an actual change in cost, capacity, demand or customer outcomes.', model['question'],
                 facts_html or '<p>Use the detailed Flora view to inspect the available sources.</p>')
    if outlook is not None:
        desk = _desk('A thin global forecast margin leaves little room for an unoffset cost shock.',
                     'Fuel, labour and turnaround costs translate into earnings quickly when yields and volumes cannot adjust.',
                     'This is global forecast arithmetic. A carrier’s route mix, hedging and pricing can produce very different results.',
                     'Unit cost excluding fuel, realised yield, load factor and operating cash flow.',
                     'Which carrier can absorb higher unit costs without eroding the economics of its network?',
                     presentation.render(outlook, compact=True))
    return title, main, desk


def _aviation_economics(outlook):
    measures = '<div class="measure-strip"><div><strong>$1.165tn</strong>Global revenue</div><div><strong>$23bn</strong>Net profit</div><div><strong>2.0%</strong>Net margin</div></div>'
    basis = '<details><summary>Forecast basis and source</summary>' + presentation.render(outlook, compact=True) + '</details>'
    return (
        '<article><p class="kicker">Global airline outlook · June 2026 forecast</p>'
        + measures + '<h2>From passenger spend to profit and cash</h2>'
        + _flow('Passenger and ancillary revenue', 'Fuel, labour, airport and asset costs', 'Earnings and reinvestment')
        + '<p><strong>Test a cost shock.</strong> At a 2% net margin, a cost increase equal to 1% of revenue would halve earnings if revenue, tax and all other costs were unchanged.</p>'
        + '<p>That is a sensitivity example. A carrier’s network mix, hedging and ability to reprice can change the result.</p>'
        + basis + '</article>')


def _lloyds_comparisons():
    from . import lloyds_gold as gold
    from .supabase_identity import public_read

    with public_read():
        lines = gold.economic_lines(gold.economic_research('lloyds-h1'))
        labels = (('retail', 'Retail'), ('commercial', 'Commercial Banking'),
                  ('retirement', 'Insurance, Pensions & Investments'), ('central', 'Equity & Central'))
        rows = [(label, lines[key]) for prefix, label in labels
                if (key := f'{prefix}-underlying_profit_before_tax-2026') in lines]
        if not rows:
            return ''
        maximum = max(abs(line.value.amount) for _, line in rows) or 1
        chart = ''.join(
            f'<li><span>{e(label)}</span><meter min="0" max="{maximum}" value="{abs(line.value.amount)}" aria-label="{e(label, quote=True)} absolute profit or loss"></meter><strong>{e(gold.economic_money(line))}</strong></li>'
            for label, line in rows
        )
        note = gold.economic_source_note([line for _, line in rows])
    return f'<article><h2>Different businesses, different returns</h2><p>Underlying profit before tax · six months to 30 June 2026. Bar lengths show absolute amounts. Signed values distinguish profit and loss.</p><ul class="bars">{chart}</ul>{note}</article>'


def _telecommunications(view):
    item = visual_v2.insight('technological')
    evidence = _sources(item['sources'])
    titles = {
        'landscape': 'Connectivity underpins other industries',
        'inside': 'From connectivity to service continuity',
        'forces': item['title'],
        'opportunities': 'Where is network resilience commercially material?',
    }
    steps = {
        'landscape': ('Shared networks', 'Business connectivity', 'Digital service delivery'),
        'inside': ('Connect the site', 'Operate and monitor the service', 'Recover from disruption'),
        'forces': ('Assess exposure', 'Test service dependencies', 'Verify the customer impact'),
        'opportunities': ('Identify the affected workflow', 'Find the service owner', 'Confirm a decision or funded work'),
    }
    main = _article(titles[view], item['text']) + _flow(*steps[view])
    main += '<details><summary>Evidence and limits</summary><p>' + e(item['details']) + '</p>' + evidence + '</details>'
    desk = _desk('Connectivity is a shared operating dependency.', 'Customer-facing and operational systems depend on the service in different ways.',
                 'This view uses UK macro evidence. It does not establish operator-specific commitments, contracts or market shares.',
                 'Published network changes and service commitments.', 'Which service and site are actually affected?', evidence)
    return titles[view], main, desk


def _detail(place, view):
    if place.enterprise:
        stream = view if view in {'inside', 'forces'} else 'landscape'
        return f'{place.detail}?stream={stream}'
    if place.domain == 'aviation':
        lens = {'inside': 'value-chain', 'forces': 'pestle', 'opportunities': 'commercial'}.get(view)
        if lens:
            return f'{place.detail}?lens={lens}'
    return place.detail


def _energy(path, view):
    company, policy = investment(public=True)
    evidence = _evidence(company, policy, public=True)
    enterprise = path == GRID
    title = 'Where National Grid is investing' if enterprise else 'How network investment becomes capacity'
    if view == 'forces':
        title = 'Funding and delivery are different milestones'
        main = _policy(policy) + _flow('Regulatory allowance', 'Network delivery', 'Available connections')
    elif view == 'inside':
        title = 'Transmission and distribution'
        main = _article(title, 'Transmission moves electricity across the high-voltage network. Local distribution connects it to homes and businesses. The two regulated activities have different delivery constraints.')
        main += _flow('Power enters the network', 'Transmission carries it across regions', 'Distribution connects customers')
        if enterprise:
            main += _company(company)
    elif view == 'opportunities':
        title = 'Which connection or project is changing?'
        main = _article(title, 'Match a customer’s location and timetable to a named network project. Verify the operator, connection date and any public procurement before treating the dependency as a buying signal.')
        main += _flow('Identify the site', 'Check the network milestone', 'Confirm buying intent separately')
    else:
        main = _company(company)
    if not enterprise:
        main += _deck([('Explore National Grid', GRID + '?view=' + view, 'See the operator’s reported investment and its scope')])
    main += evidence
    return title, main, _desk(
        'Network capacity affects when customers can connect.',
        'Investment and regulatory allowances illuminate different parts of the delivery chain.',
        'The allowance and the company figures differ in entity, time and activity. Neither is total UK investment.',
        'Energisation, connection milestones and published project changes.',
        'Which named site is affected and what would confirm the timing?', evidence.replace('id="evidence"', 'id="desk-evidence"'))


def _section_links(path, place, view):
    if path == ROOT:
        if view == 'landscape':
            return (('#structure', 'Economic structure'), ('#industries', 'Industry landscape'),
                    ('/visual-v2?market=GB', 'National accounts'), ('/macro?market=GB', 'Economic context'))
        if view == 'forces':
            return (('#economic', 'Growth and demand'), ('#technological', 'Technology'),
                    ('#legal', 'Regulation'), ('#environmental', 'Climate and energy'))
        return tuple((url, label) for label, url, _ in INDUSTRIES)
    links = [(place.parent, PLACES[place.parent].title)]
    links.extend((route + '?view=' + view, child.title) for route, child in PLACES.items() if child.parent == path)
    if place.detail:
        links.append((_detail(place, view), 'Detailed Flora analysis'))
    return links


def render(path, view='landscape'):
    place = PLACES[path]
    if path == ROOT:
        title, main, desk = _country(view)
    elif path == TELECOM:
        title, main, desk = _telecommunications(view)
    elif place.domain:
        title, main, desk = _sector(path, place, view)
    else:
        title, main, desk = _energy(path, view)
    crumbs = [('Home', '/')]
    if path != ROOT:
        crumbs.append(('United Kingdom', ROOT))
    if place.parent and place.parent != ROOT:
        crumbs.append((PLACES[place.parent].title, place.parent))
    trail = ' <span aria-hidden="true">/</span> '.join(_link(url, label) for label, url in crumbs) + ' / ' + e(place.title)
    tabs = ''.join(_link(path + '?view=' + key, label, key == view) for key, label in VIEWS.items())
    side = ''.join(_link(url, label) for url, label in _section_links(path, place, view))
    side_art = f'aviation-{view}' if path == AVIATION and view != 'forces' else place.art
    body = f"""<div class="hero">{_art(place.art)}<nav class="breadcrumbs" aria-label="Economic world">{trail}</nav></div>
    <nav class="perspective" aria-label="Perspectives"><span class="place-label">{e(place.title)}</span>{tabs}</nav><div class="shell">
    <aside class="left" aria-label="Context">{_art(side_art)}<p class="kicker">{e(VIEWS[view])}</p>
    <h2>{e(place.title)}</h2><nav aria-label="Related intelligence">{side}</nav><details><summary>Tools Library</summary>
    <p>{_link('/mundara/scenarios', 'Scenario Lab')}</p><p>{_link('/macro?market=GB', 'UK macro context')}</p></details></aside>
    <main class="centre" id="content" tabindex="-1"><p class="kicker">{e(place.title)} / {e(VIEWS[view])}</p><h1>{e(title)}</h1>{main}</main>
    {desk}</div>"""
    return _document(place.title, body, ROOT)


def home():
    cards = (
        ('banking', 'Banking', 'The flow of money', 'How banks create value, serve customers and respond to economic change.', BANKING, 'Lloyds', BANKING+'/lloyds'),
        ('aviation', 'Aviation', 'A world in motion', 'Airline economics, travel, operations and the forces that connect them.', AVIATION, 'easyJet', AVIATION+'/easyjet'),
    )
    illustrated = ''.join(
        f'<article class="entry">{_art(art)}<div class="home-card-copy"><p class="kicker">United Kingdom · {sector}</p>'
        f'<h3>{title}</h3><p>{description}</p>{_link(industry, "Explore " + sector)}'
        f'{_link(enterprise, "Explore " + company)}</div></article>'
        for art, sector, title, description, industry, company, enterprise in cards
    )
    body = f"""<main id="content" tabindex="-1"><section class="home-hero">
    <p class="kicker">Your window into the economic world</p><h1>Understand today.<br>Explore tomorrow.</h1>
    <p>A living model of the economic world.</p><a class="cta" href="{ROOT}">Explore the economic world →</a></section>
    <section class="home-section"><p class="kicker">Explore</p><h2>Discover how the world works</h2>
    <div class="deck home-cards">{illustrated}</div>{_deck(INDUSTRIES[2:])}</section></main>"""
    return _document('Home', body, '/')


def workbench(path):
    growth = path.endswith('/growth')
    title = 'Growth' if growth else 'Scenario Lab'
    if growth:
        centre = _article('From lead to qualified opportunity', 'The public view supports investigation. Qualified opportunities belong in the authorised commercial workspace.')
        centre += _flow('Find an evidence-backed change', 'Confirm buying action', 'Qualify in the private workspace')
        centre += _deck([(name, url + '?view=opportunities', note) for name, url, note in INDUSTRIES[:3]])
        centre += '<p>' + _link('/flora/sales/pipeline', 'Open private Pipeline') + '</p>'
    else:
        centre = _article('Explore how pressure could travel', 'Use the existing macro analysis to compare exposures and inspect the evidence. These are conditional transmission paths.')
        centre += _deck([
            ('UK macro scenario explorer', '/macro?market=GB', 'Select a force, industry and offering to trace effects'),
            ('National forces', ROOT + '?view=forces', 'Inspect the source basis and limits of each pressure'),
            ('Network capacity', ENERGY + '?view=forces', 'Explore regulatory funding and delivery milestones'),
        ])
    desk = _desk('Test a change before treating it as an outcome.', 'The transmission path determines which comparisons and signals are relevant.',
                 'Illustrative scenarios and candidate leads do not establish forecasts or demand.', 'Counter-evidence and project-specific milestones.',
                 'Which observation would change the decision?', _link('/macro/evidence?market=GB', 'Inspect macro evidence'))
    body = f'<div class="hero">{_art("uk")}<span>United Kingdom / {title}</span></div><div class="shell" style="margin-top:16px"><aside class="left"><h2>Context</h2><nav>{_link(ROOT, "United Kingdom")}{_link(ROOT+"?view=forces", "Forces & Future")}</nav></aside><main class="centre" id="content" tabindex="-1"><h1>{title}</h1>{centre}</main>{desk}</div>'
    return _document(title, body, path)
