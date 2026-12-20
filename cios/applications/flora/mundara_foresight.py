"""Private strategic-sales planning over the current governed enterprise views."""
import json
from pathlib import Path
from html import escape
from urllib.parse import urlencode

from . import mundara_decisions as decisions, mundara_executive as executive, mundara_reinvention as reinvention, sales_pipeline
from .mundara_twin_evidence import published_evidence
from .mundara_ie1 import CASES
from .access import require_resource_scope
from .research_intelligence.registry import enterprise_reference


_DESIGN = json.loads(Path(__file__).with_name("mundara_foresight_design.json").read_text(encoding="utf-8"))

# These are trial designs, not findings or commissioned work.
_TRIALS = {
    'lloyds': ('Service migration assurance', 'Review incidents and rollback decisions for one service.',
               'Compare recovery time and missed interventions with the existing process.',
               'Consider a constrained resource allocation pilot with synthetic service capacity.'),
    'easyjet': ('Disruption handoff assurance', 'Trace a rebooking handoff from customer request to fulfilment.',
                'Compare resolution time and repeat contacts with a staffed control.',
                'Consider a small gate allocation exercise with public or synthetic schedules.'),
    'defra': ('Outcome reporting', 'Trace one scheme report to the delivery body and its source records.',
              'Compare reconciliation time and unresolved exceptions with manual reporting.',
              'Consider a synthetic allocation exercise for inspection visits under capacity constraints.'),
    'arm': ('Deployment milestone assurance', 'Track a named product announcement through deployment evidence.',
            'Compare missed milestones and false deployment alerts with analyst review.',
            'Consider a bounded resource scheduling exercise with synthetic test workloads.'),
    'bt': ('Network uptake assurance', 'Track footprint and completed connections for one comparable service area.',
           'Compare exception resolution and connection lead times with current operations.',
           'Consider a synthetic field scheduling exercise with regional capacity constraints.'),
    'national-grid': ('Connection milestone assurance', 'Trace one network asset from reported investment to usable capacity.',
                      'Compare missed commissioning dependencies with the current portfolio review.',
                      'Consider a synthetic scheduling exercise for non-sensitive maintenance windows.'),
}


def portfolio_size():
    return sum(len(entry["topics"]) for entry in _DESIGN.values())


def _fact_card(fact):
    metrics = executive.measures((metric['label'], f"{metric['value']} {metric['unit']}".strip())
                                 for metric in fact['metrics']) if fact['metrics'] else ''
    return (f'<section><h4>{escape(fact["title"])}</h4><p>{escape(fact["summary"])}</p>{metrics}'
            f'<p><small>{escape(fact["publisher"])} · {escape(fact["period"])} · {escape(fact["perimeter"])}</small></p>'
            f'<details><summary>Source and scope</summary><p>{escape(fact["locator"])}</p>'
            f'<p><a href="{escape(fact["url"], quote=True)}">{escape(fact["source_title"])}</a></p>'
            f'<p style="overflow-wrap:anywhere"><code>{escape(fact["revision"])}</code></p></details></section>')


def _financial_context(selected):
    if selected != 'lloyds':
        return ''
    from . import lloyds_gold as gold

    lines = gold.economic_lines(gold.economic_research('lloyds-h1'))
    reported = [(label, lines[key]) for label, key in (
        ('Net operating income', 'group-net_operating_income-2026'),
        ('Underlying profit before tax', 'group-underlying_profit_before_tax-2026'),
    ) if key in lines]
    if not reported:
        return ''
    return ('<h4>Lloyds Banking Group · H1 2026</h4>'
            + executive.measures((label, gold.economic_money(line)) for label, line in reported)
            + gold.economic_source_note([line for _, line in reported]))


def _operating_context(facts, financial=''):
    topics = (('finance', 'economics', 'market', 'landscape'),
              ('operations', 'capabilities', 'technology', 'partners', 'organisation'),
              ('strategy', 'timeline', 'programmes', 'change'))
    visible = []
    for choices in topics:
        match = next((fact for topic in choices for fact in facts
                      if fact['topic'] == topic and fact not in visible), None)
        if match:
            visible.append(match)
    if not visible:
        visible = list(facts[:2])
    support = [fact for fact in facts if fact not in visible]
    return ('<section><h3>Reported enterprise context</h3>'
            + financial + ''.join(_fact_card(fact) for fact in visible)
            + ('' if visible or financial else '<p>No eligible operating disclosures are visible for this enterprise.</p>')
            + ('<details><summary>Additional dated disclosures</summary>'
               + ''.join(_fact_card(fact) for fact in support) + '</details>' if support else '') + '</section>')


def _decision_tests(selected, facts):
    panels = []
    for fact in facts:
        case = CASES.get(fact['id'])
        if case is None or case[0] != selected:
            continue
        _, decision, *analysis = case
        panels.append(
            f'<section><h3>{escape(decision)}</h3>'
            + _fact_card(fact)
            + '<p><strong>Decision hypothesis and proposed measures</strong></p>'
            + executive.measures(analysis)
            + '</section>'
        )
    return ''.join(panels)


def _portfolio(selected, brief):
    title, workflow, baseline, _ = _TRIALS[selected]
    return (
        '<section class="growth-record"><h3>AI-native challenger blueprint</h3>'
        f'<h4>{escape(title)}</h4>'
        + executive.measures((('Proposed workflow', workflow), ('Control and outcome test', baseline),
                              ('Accountability to verify', brief.accountability),
                              ('Stop condition', 'Pause if the owner, lawful input access or measurable improvement cannot be established.')))
        + '<h3>Enterprise capability map</h3>' + executive.measures(_DESIGN[selected]['capabilities'])
        + '<p><strong>What must remain</strong> ' + escape(_DESIGN[selected]['guard']) + '</p></section>'
    )


def _conversation_links(headers, selected):
    from .mundara_experience import _link
    from .mundara_storyboard import url

    records = sales_pipeline.list_opportunities(headers=headers)
    links = [_link(url(row['id']) + '#draft-conversation', 'Edit conversation · ' + row['title'])
             for row in records if row['enterprise_slug'] == selected]
    if not links:
        return '<p>Conversation edits are available on a saved pursuit in your workspace.</p>'
    return '<ul>' + ''.join(f'<li>{link}</li>' for link in links) + '</ul>'


def render(headers, workspace, enterprise, filters, lens="blueprint"):
    from . import mundara_experience as experience
    from .mundara_growth import PATH, url

    def permitted(path, brief):
        subject = enterprise_reference(brief.entity)
        if subject is not None:
            try:
                require_resource_scope(
                    headers, 'commercial_context.view', subject.id, workspace, require_acl=False,
                )
            except PermissionError:
                return False
        return True

    choices = {brief.entity: path for path, brief in decisions.BRIEFS.items() if permitted(path, brief)}
    if enterprise and enterprise not in choices:
        raise PermissionError('Enterprise unavailable')
    if lens not in {'blueprint', 'quantum'}:
        raise ValueError('Choose a Foresight lens')
    if not choices:
        return '<p>No enterprises are available in your workspace.</p>'
    tabs = '<nav class="warm-tabs" aria-label="Foresight lens">' + ''.join(
        experience._link(url('foresight', lens=key, **({'enterprise': enterprise} if enterprise else {}), **filters),
                         label, key == lens)
        for key, label in (('blueprint', 'Future blueprints'), ('quantum', 'Quantum readiness and use cases'))
    ) + '</nav>'
    if not enterprise:
        title = 'Imagine the future enterprise' if lens == 'blueprint' else 'Explore quantum readiness'
        cards = [
            (experience.PLACES[path].title, url('foresight', enterprise=key, lens=lens, **filters),
             decisions.BRIEFS[path].challenge)
            for key, path in choices.items()
        ]
        return (f'<header class="growth-hero">{experience._art("growth-foresight")}<div><h2>{title}</h2>'
                '<p>Choose an enterprise to explore a challenger scenario or a readiness question.</p></div></header>'
                + tabs + '<h2>Choose an Enterprise Twin</h2>' + experience._deck(cards))
    selected = enterprise
    path = choices[selected]
    brief = decisions.BRIEFS[path]
    options = ''.join(
        f'<option value="{key}"{" selected" if key == selected else ""}>'
        f'{escape(experience.PLACES[route].title)}</option>' for key, route in choices.items()
    )
    inputs = ''.join(
        f'<input type="hidden" name="{key}" value="{escape(value, quote=True)}">'
        for key, value in filters.items()
    )
    research = '/mundara/workspace/research?' + urlencode({'enterprise': selected, 'perspective': 'forces'})
    facts = published_evidence(selected, include_r2=True)
    context_facts = facts if lens == 'quantum' else tuple(fact for fact in facts if fact['id'] not in CASES)
    context = _operating_context(context_facts, _financial_context(selected) if lens == 'blueprint' else '')
    decision_link = experience._link(experience._topic_url('forces', 'decision', path),
                                     'Open the full Enterprise Twin decision brief and evidence')
    if lens == 'quantum':
        topics = []
        for title in _DESIGN[selected]['topics']:
            defensive = 'cryptography readiness' in title.lower()
            detail = ('Identify inventory ownership, approved standards, migration dependencies and supplier readiness.'
                      if defensive else 'Define the constraint, current classical baseline, available trial data and measurable benefit.')
            label = 'Defensive migration planning' if defensive else 'Research hypothesis'
            topics.append(f'<article class="offer-card"><small>{label}</small><h3>{escape(title)}</h3><p>{detail}</p>'
                          '<p>Enterprise readiness remains unverified.</p></article>')
        return tabs + executive.brief(
            'Foresight · Trial hypotheses', f'{experience.PLACES[path].title} · Quantum portfolio',
            _TRIALS[selected][3],
            '<p>Start with a classical baseline. Proceed only when a bounded comparison can measure an outcome.</p>'
            + '<div class="offer-grid">' + ''.join(topics) + '</div>'
            + '<details><summary>Current evidence and its limits</summary>' + context + decision_link + '</details>',
            action=(research, 'Record a private research question'),
        )
    bank_scenarios = (
        '<p>' + experience._link('/flora/banking/ai-native', 'Compare UK banking scenarios') + '</p>'
        '<p>' + experience._link('/flora/banking/ai-native/capability-model', 'Inspect the AI capability model') + '</p>'
        if selected == 'lloyds' else ''
    )
    navigation = (tabs
                  + f'<form method="get" action="{PATH}"><input type="hidden" name="view" value="foresight">{inputs}'
                  f'<label>Enterprise<select name="enterprise">{options}</select></label><button>Open enterprise</button></form>')
    forecast = ('<h3>Future enterprise blueprint</h3><p><strong>Working hypothesis</strong> '
                + escape(brief.hypothesis) + '</p>'
                + executive.measures((('Economic and operating implication', brief.implications),
                                     ('Technology and supplier context', brief.technology)))
                + _portfolio(selected, brief))
    conversation = ('<section><h3>Executive conversation</h3>'
                    f'<p>{escape(brief.next_step)}</p>'
                    f'<p><strong>Assumption to test</strong> {escape(brief.boundary)}</p>'
                    '<details><summary>Open an existing conversation in a pursuit</summary>'
                    + _conversation_links(headers, selected) + '</details></section>')
    support = ('<details><summary>Enterprise drill-throughs and comparisons</summary>'
               + '<p>' + experience._link(path, 'Open Enterprise Twin') + '</p>'
               + decision_link + bank_scenarios + '</details>')
    scenario = reinvention.foresight(selected, facts, _fact_card)
    operating_detail = _decision_tests(selected, facts) + context + forecast + conversation + support
    if scenario:
        operating_detail = (scenario + '<details><summary>Supporting service tests and enterprise context</summary>'
                            + operating_detail + '</details>')
    return (navigation + executive.brief('Foresight · Executive decision brief', brief.challenge,
                                        brief.implications, operating_detail,
                                        action=(research, 'Record a private research question'))
            + f'<p>{experience._link(url("discover", **filters), "Review signals and offer fit")}</p>')
