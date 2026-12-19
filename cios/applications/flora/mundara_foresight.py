"""Private strategic-sales planning over the current governed enterprise views."""
from html import escape
from urllib.parse import urlencode

from . import mundara_decisions as decisions
from .access import require_resource_scope
from .research_intelligence.registry import enterprise_reference


def render(headers, workspace, enterprise, filters):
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
    selected = enterprise or next(iter(choices), '')
    if not selected:
        return '<p>No enterprises are available in your workspace.</p>'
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
    bank_scenarios = (
        '<p>' + experience._link('/flora/banking/ai-native', 'Compare UK banking scenarios') + '</p>'
        '<p>' + experience._link('/flora/banking/ai-native/capability-model', 'Inspect the AI capability model') + '</p>'
        if selected == 'lloyds' else ''
    )
    return (
        f'<form method="get" action="{PATH}"><input type="hidden" name="view" value="foresight">{inputs}'
        f'<label>Enterprise<select name="enterprise">{options}</select></label><button>Open enterprise</button></form>'
        '<section class="growth-record"><h2>Executive conversation</h2>'
        f'<p>{escape(brief.challenge)}</p><p>{escape(brief.next_step)}</p>'
        f'<p>{experience._link(research, "Record a private research question")}</p></section>'
        '<div class="offer-grid">'
        f'<section class="offer-card"><h2>Future enterprise blueprint</h2><p>{escape(brief.hypothesis)}</p>'
        f'<p>{escape(brief.accountability)}</p><p>{escape(brief.boundary)}</p></section>'
        '<section class="offer-card"><h2>AI and competitor questions</h2>'
        '<p>Compare a disclosed workflow, its adoption and the reported outcome. Check that the peer '
        'and the selected enterprise measure the same activity before proposing a benchmark.</p>'
        f'<p>{experience._link(experience._topic_url("forces", "decision", path), "Open evidence and alternatives")}</p>'
        + bank_scenarios + '</section>'
        '<section class="offer-card"><h2>Quantum readiness questions</h2>'
        '<p>Identify a business problem, its current methods, usable data and a measurable improvement. '
        'Ask which teams would own a trial and how they would compare its cost and results. '
        'A feasible use case remains unconfirmed.</p></section></div>'
        f'<p>{experience._link(url("discover", **filters), "Review signals and offer fit")}</p>'
        + "<details><summary>Enterprise decision brief and dated evidence</summary>" + evidence + "</details>"
    )
