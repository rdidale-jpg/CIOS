"""Shared native analytical views over the existing, public evidence owners."""

from dataclasses import dataclass
from decimal import Decimal
from html import escape as e

from . import intelligence_presentation as presentation
from .mundara_views import ROOT

TOPICS = {
    'landscape': (
        ('finance', 'Financial performance'),
        ('market', 'Market & competition'),
    ),
    'inside': (
        ('operations', 'Operating model'),
        ('people', 'People & leadership'),
        ('technology', 'Technology & estate'),
        ('partners', 'Suppliers & partners'),
    ),
    'forces': (
        ('strategy', 'Strategy & priorities'),
        ('timeline', 'Strategic timeline'),
    ),
}

# Interpretive mechanisms. They neither assert relationships between named
# organisations nor supply measurement values, milestones or buyers.
SECTORS = {
    'banking': (
        ('Fund the balance sheet', 'Price lending and services', 'Absorb costs, risk and losses'),
        ('Originate and assess', 'Service and monitor', 'Resolve exceptions and recover'),
        'Funding cost, credit risk and capital intensity drive different outcomes across business models.',
        'Track how a policy or investment decision affects product delivery and measured customer outcomes.',
    ),
    'aviation': (
        ('Commit aircraft and slots', 'Sell capacity and services', 'Fly, recover and redeploy'),
        ('Plan a rotation', 'Coordinate aircraft, crew and airport', 'Manage disruption and recover'),
        'Route mix, fleet utilisation and the cost of disruption can change performance even when demand grows.',
        'Separate announced capacity and fleet plans from scheduled and delivered flying.',
    ),
    'energy': (
        ('Set or fund investment', 'Build and maintain capacity', 'Connect demand to the network'),
        ('Plan and permit', 'Build and commission', 'Operate and maintain'),
        'A regulated allowance, company investment and delivered network capacity answer different questions.',
        'Follow a project from allowance and permission through construction, energisation and connection.',
    ),
    'technology': (
        ('Develop IP and platforms', 'Deploy infrastructure', 'Integrate and operate'),
        ('Design a capability', 'Build and validate', 'Deploy and support'),
        'Avoid comparing licensing economics, hardware sales and labour-intensive services as if they were the same business.',
        'Distinguish research, partnership, product availability and delivered adoption.',
    ),
    'telecommunications': (
        ('Plan network investment', 'Operate wholesale access', 'Serve users and businesses'),
        ('Build or procure connectivity', 'Run the service', 'Restore service and learn'),
        'Take-up, build costs, network sharing and service mix affect returns in different ways.',
        'Track separately when network work is announced, when service is available and when customers take it up.',
    ),
    'central-government': (
        ('Authorise public spending', 'Deliver through accountable bodies', 'Measure public outcomes'),
        ('Set policy and responsibility', 'Deliver or commission services', 'Report outcomes'),
        'Compare scope, settlement, actual spending and outcomes before drawing conclusions about performance.',
        'Check which body owns a commitment and whether funding, procurement or implementation followed.',
    ),
}

ENTERPRISE_MODELS = {
    'lloyds': (
        ('Attract funding', 'Lend and provide services', 'Earn income after costs and risk'),
        ('Onboard and originate', 'Run payments and servicing', 'Manage risk and exceptions'),
    ),
    'easyjet': (
        ('Commit fleet and routes', 'Sell seats and ancillary services', 'Earn from delivered flying'),
        ('Plan the rotation', 'Coordinate the turnaround', 'Recover the schedule'),
    ),
    'national-grid': (
        ('Secure financing', 'Invest in network assets', 'Connect customers and support capacity'),
        ('Plan and permit', 'Build and energise', 'Operate transmission or distribution'),
    ),
    'arm': (
        ('Develop technology', 'License or deliver designs', 'Follow design adoption and product shipments'),
        ('Develop processor IP', 'Integrate and validate designs', 'Track manufacturing and deployment'),
    ),
    'bt': (
        ('Fund network capacity', 'Provide wholesale access', 'Deliver consumer and business services'),
        ('Build or obtain network access', 'Operate connections and services', 'Restore disrupted services'),
    ),
    'defra': (
        ('Set policy and allocate funding', 'Deliver through responsible bodies', 'Review public outcomes'),
        ('Define the policy remit', 'Assign and deliver services', 'Measure delivery and outcomes'),
    ),
}

# Links define a reading sequence. Evidence for each step is owned by its view.
OPERATING_LINKS = {
    'lloyds': (
        ('Fund and allocate', 'landscape', 'finance', 'Compare income, impairment and divisional profit.'),
        ('Deliver banking services', 'inside', 'operations', 'Follow origination, payments and servicing.'),
        ('Manage change', 'inside', 'technology', 'Check disclosed technology and outcomes.'),
    ),
    'defra': (
        ('Set policy and spend limits', 'landscape', 'finance', 'Compare funding and actual outturn.'),
        ('Deliver through accountable bodies', 'inside', 'operations', 'Distinguish Defra, the Environment Agency and Ofwat.'),
        ('Measure outcomes', 'forces', 'strategy', 'Compare flood protection results and targets.'),
    ),
    'arm': (
        ('Develop and license IP', 'landscape', 'finance', 'Separate licensing from royalty economics.'),
        ('Integrate designs', 'inside', 'partners', 'Inspect partner roles in documented programmes.'),
        ('Follow product milestones', 'inside', 'technology', 'Separate scheduled delivery from realised shipments.'),
    ),
    'easyjet': (
        ('Plan capacity', 'inside', 'fleet-operations', 'Check fleet and maintenance evidence.'),
        ('Operate the network', 'inside', 'operations', 'Explore aircraft, crew and airport dependencies.'),
        ('Convert flying to returns', 'landscape', 'finance', 'Inspect reported income and cost evidence.'),
    ),
    'bt': (
        ('Build access networks', 'inside', 'operations', 'Distinguish premises passed from active connections.'),
        ('Deliver services', 'inside', 'partners', 'Inspect customer and partner programme roles.'),
        ('Track transformation', 'forces', 'strategy', 'Separate reported savings from targets.'),
    ),
    'national-grid': (
        ('Plan and fund capacity', 'landscape', 'finance', 'Reconcile company investment by geography and business.'),
        ('Build and energise', 'inside', 'operations', 'Explore delivery and sequencing.'),
        ('Track investment decisions', 'forces', 'strategy', 'Distinguish regulatory allowances from company investment.'),
    ),
}


def operating_map(path, entity, view, topic=None):
    from .mundara_experience import _link, _topic_url

    steps = OPERATING_LINKS.get(entity, ())
    if not steps:
        return ''
    cells = ''.join(
        f'<li><strong>{_link(_topic_url(perspective, key, path), label, (view, topic) == (perspective, key))}</strong>'
        f'<small>{e(question)}</small></li>'
        for label, perspective, key, question in steps
    )
    return ('<article class="operating-map"><h2>How the business works</h2>'
            '<p>Follow each step to its evidence and open questions.</p>'
            f'<ol class="flow">{cells}</ol></article>')


def banking_context(view, topic=None):
    topics = {'landscape': ('finance', 'strategy'), 'inside': ('partners', 'operations'), 'forces': ('strategy',)}
    names = {'skipton': 'Skipton', 'allica': 'Allica', 'oaknorth': 'OakNorth',
             'hsbc-uk': 'HSBC UK', 'santander-uk': 'Santander UK'}
    selected = (topic,) if topic else topics.get(view, ())
    if not selected:
        return ''
    sections = ''.join(
        f'<section aria-label="{e(name)}"><h3>{e(name)}</h3>{proof}</section>'
        for entity, name in names.items() if (proof := organisation_evidence(entity, selected))
    )
    if not sections:
        return ''
    return ('<section aria-label="Banking peer disclosures"><h2>Banking peer disclosures</h2>'
            '<p>Check each reporting perimeter and period before comparing results.</p>'
            f'{sections}</section>')


QUESTIONS = {
    'finance': ('Which measures explain performance?', 'Compare compatible periods, units and reporting scope.'),
    'market': ('Where is the real point of comparison?', 'Check the same market, role and reporting boundary.'),
    'operations': ('How does the organisation deliver?', 'Identify where work, information and accountability pass between teams.'),
    'people': ('Who owns the decision and the outcome?', 'Separate leadership remit, delivery responsibility and workforce measures.'),
    'technology': ('What enables delivery?', 'Distinguish capability, product, deployment and measured impact.'),
    'partners': ('Which relationships are evidenced?', 'Distinguish collaboration from a supplier appointment, award or purchase.'),
    'strategy': ('Which priorities are supported by evidence?', 'Separate stated intentions, commitments and measured outcomes.'),
    'timeline': ('What happened, and when?', 'Dates describe the stated reporting scope or publication, rather than inferred delivery.'),
}


@dataclass(frozen=True)
class Measure:
    label: str
    amount: Decimal
    display: str


def comparison(title, rows, basis, evidence):
    """Readable values remain the primary representation of each chart."""
    if not rows:
        return ''
    limit = max(abs(row.amount) for row in rows) or 1
    chart = ''.join(
        f'<li><span>{e(row.label)}</span><meter min="0" max="{limit}" value="{abs(row.amount)}" '
        f'aria-label="{e(row.label, quote=True)} magnitude"></meter><strong>{e(row.display)}</strong></li>'
        for row in rows
    )
    return (f'<section class="twin-comparison"><h2>{e(title)}</h2><p>{e(basis)}</p>'
            f'<ul class="bars">{chart}</ul>{evidence}</section>')


def _lloyds_finance():
    from . import lloyds_gold as gold

    projection = gold.economic_research('lloyds-h1')
    lines = gold.economic_lines(projection)
    charts = []
    for key, label in (('retail', 'Retail'), ('commercial', 'Commercial Banking'),
                       ('retirement', 'Insurance, Pensions & Investments'), ('central', 'Equity & Central')):
        selected = [lines[f'{key}-underlying_profit_before_tax-{year}']
                    for year in (2025, 2026) if f'{key}-underlying_profit_before_tax-{year}' in lines]
        if len(selected) == 2:
            charts.append(comparison(
                label, [Measure(f'H1 {line.fiscal_year}', line.value.amount, gold.economic_money(line)) for line in selected],
                'Underlying profit before tax · matched six-month periods. Bar lengths show magnitude.',
                gold.economic_source_note(selected),
            ))
    return ''.join(charts)


def _national_grid_finance():
    from .mundara_investment import investment
    from .mundara_views import _company, _evidence

    company, _ = investment(public=True)
    return _company(company) + _evidence(company, None, public=True)


LLOYDS_FOCUS = {
    'market': 'competition', 'operations': 'operations', 'people': 'people',
    'technology': 'applications', 'partners': 'partners', 'strategy': 'strategy', 'timeline': 'programmes',
}
AIRLINE_FACTS = {
    'finance': (), 'market': ('AV-NETWORK',), 'operations': ('AV-FLEET','AV-NETWORK'),
    'technology': ('AV-MRO','AV-CHAT'), 'partners': ('AV-MRO',),
    'strategy': ('AV-NETWORK','AV-CHAT'), 'timeline': ('AV-MRO','AV-CHAT'),
}
INDUSTRY_FACTS = {
    'banking': {
        'finance': ('UK-RATE-NOV26',), 'market': ('UK-RATE-NOV26',),
        'operations': ('UK-PRA-REPORT27','UK-FCA-REPORT27'),
        'technology': ('UK-PRA-REPORT27',), 'strategy': ('UK-PRA-REPORT27','UK-FCA-REPORT27'),
        'timeline': ('UK-RATE-NOV26','UK-PRA-REPORT27','UK-FCA-REPORT27'),
    },
    'aviation': {
        'finance': ('AV-ECON',), 'market': ('AV-MARKET',), 'operations': ('AV-RIGHTS',),
        'technology': ('AV-SAFETY',), 'strategy': ('AV-SAF','AV-RIGHTS'),
        'timeline': ('AV-SAF','AV-SAFETY'),
    },
}


def statements(entity, sector, topic):
    return statements_by_topic(entity, sector, (topic,))[topic]


def statements_by_topic(entity, sector, topics):
    """Resolve a set of perspectives from one fresh, validated owner projection.

    Batching is only within this read. No cross-request memoisation, change to
    publication eligibility, or sharing between authentication contexts.
    """
    topics = tuple(dict.fromkeys(topics))
    if entity == 'lloyds':
        from . import lloyds_gold as gold
        from .visual_streams import Context, current_data
        data = current_data(Context('lloyds', 'landscape'))
        all_facts = gold.facts_for(data)
        return {topic: tuple(all_facts[key] for key in gold.FOCUS_FACTS.get(LLOYDS_FOCUS.get(topic, ''), ())
                             if key in all_facts) for topic in topics}
    if entity == 'easyjet':
        from . import easyjet_capabilities as air
        data = air._data()
        return {topic: tuple(fact for key in AIRLINE_FACTS.get(topic, ()) if (fact := air.fact(data, key)))
                for topic in topics}
    if not entity and sector in INDUSTRY_FACTS:
        from .research_intelligence import model, source_import
        data = model.load_assessment(sector)
        if source_import.working_restricted(data):
            return {topic: () for topic in topics}
        selected = {topic: INDUSTRY_FACTS[sector].get(topic, ()) for topic in topics}
        ids = {key for values in selected.values() for key in values}
        facts = {claim['id']: item for claim in data['claims'] if claim['id'] in ids
                 and claim['asset_id'] == data['industry_twin_id']
                 and (item := presentation.claim_view(data, claim)) is not None
                 and presentation.eligible(item)}
        return {topic: tuple(item for key, item in facts.items() if key in selected[topic])
                for topic in topics}
    return {topic: () for topic in topics}


def organisation_evidence(entity, topic, *, include_r2=False, identifiers=None):
    from .mundara_twin_evidence import published_evidence

    topic_by_perspective = {'landscape': {'finance', 'market'}, 'inside': {'operations', 'people', 'technology', 'partners'},
                            'forces': {'strategy', 'technology'}, 'timeline': {'timeline', 'strategy', 'technology', 'operations'}, 'timeline-only': {'timeline'}}
    match = set(topic) if isinstance(topic, tuple) else topic_by_perspective.get(topic, {topic})
    rows = [record for record in published_evidence(entity, include_r2=include_r2) if record['topic'] in match and (identifiers is None or record['id'] in identifiers)]
    if not rows:
        return ''
    items = []
    charts = {
        'bt-ee': ('5G+ population coverage', None),
        'defra-workforce': ('Payrolled workforce', None),
        'r31-skipton-statutory': ('Group profit before tax', None),
        'r31-oak-cet1': ('Common Equity Tier 1 ratio', None),
        'r31-oak-commitments': ('Undrawn loan commitments', None),
        'arm-revenue': ('Reported revenue components', {'Licensing and other revenue', 'Royalty revenue'}),
    }
    for row in rows:
        evidence = (f'<details><summary>Source, basis and limits</summary><p>{e(row["perimeter"])} · {e(row["period"])}</p>'
                    f'<p><a href="{e(row["url"], quote=True)}">{e(row["source_title"])}</a> · {e(row["publisher"])} · '
                    f'{e(row["date"])}<br>{e(row["locator"])}</p><p>Reviewed revision <code>{e(row["revision"])}</code></p></details>')
        metrics = ''.join(
            f'<div><dt>{e(metric["label"])}</dt><dd>{e(str(metric["value"]))} {e(metric["unit"])}</dd></div>'
            for metric in row['metrics']
        )
        heading = f'<time datetime="{e(row["date"], quote=True)}">{e(row["date"])}</time>' if topic == 'timeline' else ''
        if row['id'] in charts:
            title, labels = charts[row['id']]
            chart = comparison(
                title,
                [Measure(metric['label'], Decimal(str(metric['value']).replace(',', '')),
                         f'{metric["value"]} {metric["unit"]}') for metric in row['metrics']
                 if labels is None or metric['label'] in labels],
                row['perimeter'], '',
            )
            if labels is not None:
                chart = f'<dl class="twin-measures">{metrics}</dl>' + chart
        else:
            chart = f'<dl class="twin-measures">{metrics}</dl>' if metrics else ''
        items.append(f'<article>{heading}<h3>{e(row["title"])}</h3><p>{e(row["summary"])}</p>'
                     + chart + evidence + '</article>')
    return ''.join(items)


def _timeline(facts):
    # Date points are already in the existing approved statements. Period-only
    # facts stay in the accompanying source inspection instead of invented days.
    entries = sorted(((source.published, item) for item in facts
                      for source in item.sources[:1] if source.published), key=lambda row: row[0])
    if not entries:
        return ''
    return '<ol class="twin-timeline">' + ''.join(
        f'<li><time datetime="{e(date, quote=True)}">{e(date)}</time>{presentation.render(item)}</li>'
        for date, item in entries
    ) + '</ol>'


def render(path, place, view, topic):
    from . import mundara_experience as x
    from .supabase_identity import public_read

    if topic not in dict(TOPICS.get(view, ())):
        return None
    sector = (place.parent if place.enterprise else path).removeprefix(ROOT + '/')
    entity = path.rsplit('/', 1)[-1] if place.enterprise else ''
    title = dict(TOPICS[view])[topic]
    question, scope = QUESTIONS[topic]
    economic, operation, market, strategy = SECTORS[sector]
    economic, operation = ENTERPRISE_MODELS.get(entity, (economic, operation))
    visual = ''
    if topic in ('finance', 'market'):
        visual = x._flow(*economic)
    elif topic in ('operations', 'people', 'technology', 'partners'):
        visual = x._flow(*operation)
    if topic == 'market':
        scope = market + ' ' + scope
    elif topic in ('strategy', 'timeline'):
        scope = strategy + ' ' + scope
    proof = ''
    with public_read():
        if topic == 'finance' and entity == 'lloyds':
            proof = _lloyds_finance()
        elif topic == 'finance' and entity == 'national-grid':
            proof = _national_grid_finance()
        elif topic == 'strategy' and sector == 'energy':
            from .mundara_investment import investment
            from .mundara_views import _policy, _evidence
            _, policy = investment(public=True)
            proof = _policy(policy) + _evidence(None, policy, public=True)
        if entity:
            proof += organisation_evidence(entity, topic, include_r2=True)
        facts = statements(entity, sector, topic)
        if sector == 'aviation' and not entity and topic == 'finance' and facts:
            proof = x._aviation_economics(facts[0])
        if facts and (entity or not proof):
            dated = _timeline(facts) if topic == 'timeline' else ''
            proof += dated or ''.join(presentation.render(item) for item in facts)
    coverage = ('<p class="twin-coverage">No eligible measurement or disclosure is available for this selection. '
                'The operating sequence is an analytical lens.</p>')
    main = f'<article class="twin-analysis"><h2>{e(question)}</h2><p>{e(scope)}</p>{visual}</article>'
    if topic == "operations" and entity in OPERATING_LINKS:
        main = operating_map(path, entity, view, topic)
    main += f'<section id="twin-evidence"><h2>Reported evidence</h2>{proof or coverage}</section>'
    related = [(label, x._topic_url(other_view, key, path), QUESTIONS[key][0])
               for other_view, choices in TOPICS.items() for key, label in choices if key != topic and
               (other_view == view or (view, other_view) in {('landscape','inside'),('inside','forces'),('forces','landscape')})]
    main += '<h2>Continue exploring</h2>' + x._deck(related)
    return title, main, x._desk(question, scope, 'Test the reporting boundary and current source before acting.',
                               'Look for dated evidence of change and actual outcomes.',
                               'Which measure or source would change the conclusion?',
                               x._link('#twin-evidence', 'Inspect the disclosed evidence') if proof else coverage)
