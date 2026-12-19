"""Private strategic-sales planning over the current governed enterprise views."""
import json
from pathlib import Path
from html import escape
from urllib.parse import urlencode

from . import mundara_decisions as decisions, sales_pipeline
from .mundara_twin_evidence import published_evidence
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


def _portfolio(selected, brief):
    title, workflow, baseline, _ = _TRIALS[selected]
    facts = published_evidence(selected, include_r2=True)
    facts = [fact for fact in facts if fact['topic'] in {'operations', 'technology', 'strategy', 'partners'}][:3]
    context = ''.join(
        f'<li>{escape(fact["title"])} · {escape(fact["publisher"])} · {escape(fact["period"])}'
        f'<details><summary>Provenance</summary><p>{escape(fact["locator"])}</p>'
        f'<p>{escape(fact["perimeter"])}</p><code>{escape(fact["revision"])}</code></details></li>'
        for fact in facts
    )
    return (
        '<section class="growth-record"><h2>AI-native challenger blueprint</h2>'
        f'<h3>{escape(title)}</h3><p><strong>Working hypothesis</strong> {escape(brief.hypothesis)}</p>'
        f'<dl><dt>Candidate use case</dt><dd>{escape(workflow)}</dd>'
        f'<dt>Control and outcome test</dt><dd>{escape(baseline)}</dd>'
        f'<dt>Accountability to verify</dt><dd>{escape(brief.accountability)}</dd>'
        '<dt>Stop condition</dt><dd>Pause if the owner, lawful input access or measurable improvement cannot be established.</dd></dl>'
        + '<h3>Enterprise capability map</h3><dl class="twin-measures">'
        + ''.join(f'<div><dt>{escape(name)}</dt><dd>{escape(change)}</dd></div>'
                  for name, change in _DESIGN[selected]['capabilities'])
        + '</dl><p><strong>What must remain</strong> ' + escape(_DESIGN[selected]['guard']) + '</p>'
        '<h3>Current evidence to inspect</h3>'
        + (f'<ul>{context}</ul>' if context else '<p>No eligible operating disclosures are available in this evidence view.</p>')
        + '</section>'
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
    _, evidence, _ = decisions.render(path)
    if lens == 'quantum':
        topics = []
        for title in _DESIGN[selected]['topics']:
            defensive = 'cryptography readiness' in title.lower()
            detail = ('Identify inventory ownership, approved standards, migration dependencies and supplier readiness.'
                      if defensive else 'Define the constraint, current classical baseline, available trial data and measurable benefit.')
            label = 'Defensive migration planning' if defensive else 'Research hypothesis'
            topics.append(f'<article class="offer-card"><small>{label}</small><h3>{escape(title)}</h3><p>{detail}</p>'
                          '<p>Enterprise readiness remains unverified.</p></article>')
        return (tabs + f'<h2>{escape(experience.PLACES[path].title)} · Quantum portfolio</h2>'
                + f'<p>{escape(_TRIALS[selected][3])}</p><div class="offer-grid">' + ''.join(topics) + '</div>'
                + '<details><summary>Current evidence and its limits</summary>' + evidence + '</details>'
                + '<p>' + experience._link(research, 'Record a private research question') + '</p>')
    bank_scenarios = (
        '<p>' + experience._link('/flora/banking/ai-native', 'Compare UK banking scenarios') + '</p>'
        '<p>' + experience._link('/flora/banking/ai-native/capability-model', 'Inspect the AI capability model') + '</p>'
        if selected == 'lloyds' else ''
    )
    return (
        tabs + '<p>' + experience._link(path, 'Open Enterprise Twin') + '</p>'
        + f'<form method="get" action="{PATH}"><input type="hidden" name="view" value="foresight">{inputs}'
        f'<label>Enterprise<select name="enterprise">{options}</select></label><button>Open enterprise</button></form>'
        '<section class="growth-record"><h2>Executive conversation</h2>'
        f'<p>{escape(brief.challenge)}</p><p>{escape(brief.next_step)}</p>'
        + _conversation_links(headers, selected)
        + f'<p>{experience._link(research, "Record a private research question")}</p></section>'
        '<div class="offer-grid">'
        f'<section class="offer-card"><h2>Future enterprise blueprint</h2><p>{escape(brief.hypothesis)}</p>'
        f'<p>{escape(brief.accountability)}</p><p>{escape(brief.boundary)}</p></section>'
        '<section class="offer-card"><h2>AI and competitor questions</h2>'
        '<p>Compare a disclosed workflow, its adoption and the reported outcome. Check that the peer '
        'and the selected enterprise measure the same activity before proposing a benchmark.</p>'
        f'<p>{experience._link(experience._topic_url("forces", "decision", path), "Open evidence and alternatives")}</p>'
        + bank_scenarios + '</section>'
        '</div>'
        + _portfolio(selected, brief)
        + f'<p>{experience._link(url("discover", **filters), "Review signals and offer fit")}</p>'
        + "<details><summary>Enterprise decision brief and dated evidence</summary>" + evidence + "</details>"
    )
