"""Private proposal drafting on the existing versioned opportunity record."""

from copy import deepcopy
from html import escape

from . import sales_pipeline as pipeline
from .access import require_resource_scope
from .security import require_active_service_write, verified_service_write

BASE = '/mundara/pursuits/'
FIELDS = {'owner': 120, 'content': 1800, 'reference': 600}
DETAILS = {
    'requirement': ('Exact customer requirement', 1200),
    'criteria': ('Evaluation criteria', 1000),
    'customer_goal': ('Customer goal', 800),
    'customer_pain': ('Customer pain point', 800),
    'theme': ('Win theme', 600),
    'visual': ('Visual brief or reference', 600),
    'word_limit': ('Word limit', 5),
    'review': ('Internal review status', 24),
}
REVIEW_STATES = ('Draft', 'Ready for review', 'Reviewed')
CORE_SECTIONS = (
    ('outcomes', 'Customer outcomes', 'State the problem and the result the customer would judge.', ('problem', 'priority')),
    ('approach', 'Proposed approach', 'Describe the work, boundaries and test of success.', ('decision', 'differentiation')),
    ('proof', 'Evidence and differentiation', 'Record the supporting proof and how alternatives will be assessed.', ('competition', 'differentiation')),
    ('delivery', 'Delivery and commercial assumptions', 'Describe milestones, dependencies and what the commercial model assumes.', ('funding', 'timing')),
    ('blue_sheet', 'Blue Sheet strategy', 'Record private goals, alternatives, influence and actions. Distinguish working assumptions from customer evidence.', ('buyer', 'relationship', 'competition')),
    ('decision', 'Decision and next steps', 'Record the buyer decision, people involved and agreed next conversation.', ('buyer', 'relationship', 'next_action')),
)


SECTIONS = CORE_SECTIONS + (
    ('shaping', 'Shaping plan and value proposition',
     'Write the buyer problem you want to test, whose support you need and what would change your mind.', ('problem', 'priority', 'next_action')),
    ('conversation', 'Executive provocation and letter',
     'Draft a question and a short letter grounded in the observed issue. Keep claims the customer has yet to confirm visible.', ('buyer', 'relationship')),
    ('event', 'Stakeholder event design',
     'Record the purpose, invited roles, evidence to bring and follow-up. Keep invitation and attendance status separate.', ('relationship', 'decision')),
    ('win_strategy', 'Win strategy and themes',
     'Write the decision you seek, alternatives the buyer can choose and how you will prove each theme.',
     ('decision', 'competition', 'differentiation')),
    ('case_studies', 'Case studies and proof',
     'Record the comparable customer outcome, the evidence reference and what needs permission before sharing.',
     ('problem', 'differentiation')),
    ('pricing_review', 'Pricing assumptions and proposal review',
     'Record the pricing basis, known inputs and unresolved approvals. Check claims against requirements before the internal review.', ('funding', 'differentiation')),
)


def url(identifier):
    return BASE + identifier + '/storyboard'


def validate_sections(values):
    """Create a bounded, plain-text view of the private proposal draft."""
    if not isinstance(values, dict) or set(values) - {key for key, *_ in SECTIONS}:
        raise pipeline.SalesValidationError('Choose a supported proposal section.')
    checked = {}
    for key, section in values.items():
        if not isinstance(section, dict) or not set(FIELDS) <= set(section) <= set(FIELDS) | set(DETAILS):
            raise pipeline.SalesValidationError('Each section needs an owner, draft text and evidence reference field.')
        clean = {field: pipeline._text(section[field], size) for field, size in FIELDS.items()}
        for field, (_, size) in DETAILS.items():
            value = pipeline._text(section.get(field, ''), size)
            if field == 'word_limit' and value and (not value.isascii() or not value.isdecimal() or not 1 <= int(value) <= 10000):
                raise pipeline.SalesValidationError('Enter a word limit between 1 and 10,000.')
            if field == 'review' and value and value not in REVIEW_STATES:
                raise pipeline.SalesValidationError('Choose a supported internal review status.')
            if value:
                clean[field] = value
        if any(clean.values()):
            checked[key] = clean
    return checked


@verified_service_write('commercial_context.edit')
def _save_sections(identifier, version, sections, headers=None):
    actor = require_active_service_write(headers, 'commercial_context.edit')
    envelope = pipeline._load()
    record = deepcopy(envelope['records'].get(identifier))
    if record is None:
        raise pipeline.SalesValidationError('Opportunity not found.')
    pipeline._scope(headers, record, 'commercial_context.edit')
    if record['version'] != version:
        raise pipeline.SalesValidationError('This record changed. Reload before saving your update.')
    previous = record.get('storyboard')
    retained = {key: value for key, value in (previous or {}).items() if key not in sections}
    checked = validate_sections({**retained, **sections})
    if checked == (previous or {}):
        raise pipeline.SalesValidationError('No storyboard changes to save.')
    record['storyboard'] = checked
    pipeline._persist(envelope, record, actor, 'storyboard_updated',
                      {'storyboard': {'before': previous, 'after': checked}})


def submit(identifier, form, headers):
    required_sections = CORE_SECTIONS
    allowed_sections = SECTIONS
    metadata = {'version', 'csrf'}
    if 'section' in form:
        selected = form['section']
        if len(selected) != 1 or selected[0] not in {key for key, *_ in SECTIONS[len(CORE_SECTIONS):]}:
            raise pipeline.SalesValidationError('Choose an available working draft.')
        required_sections = allowed_sections = tuple(section for section in SECTIONS if section[0] == selected[0])
        metadata.add('section')
    required = {key + '_' + field for key, *_ in required_sections for field in FIELDS}
    allowed = {key + '_' + field for key, *_ in allowed_sections for field in (*FIELDS, *DETAILS)}
    if (not required | metadata <= set(form) <= allowed | metadata
            or any(len(items) != 1 for items in form.values())):
        raise pipeline.SalesValidationError('Submit one complete storyboard form.')
    try:
        version = int(form['version'][0])
    except ValueError as exc:
        raise pipeline.SalesValidationError('Reload before saving your update.') from exc
    sections = {}
    for key, *_ in SECTIONS:
        provided = {field: form[key + '_' + field][0] for field in (*FIELDS, *DETAILS)
                    if key + '_' + field in form}
        if provided:
            sections[key] = provided
    _save_sections(identifier, version, sections, headers=headers)


def _qualification_rows(record, criteria):
    saved = record.get('qualification', {})
    rows = []
    for key in criteria:
        item = saved.get(key, {})
        note = item.get('note') or 'No saved note'
        reference = item.get('source') or 'No saved reference'
        rows.append('<dt>' + escape(pipeline.CRITERIA[key][0]) + '</dt><dd>' + escape(note)
                    + '<br><small>' + escape(reference) + '</small></dd>')
    return '<details><summary>Review saved qualification inputs</summary><dl>' + ''.join(rows) + '</dl></details>'


def _section(key, title, prompt, criteria, record, editable):
    saved = record.get('storyboard', {}).get(key, {})
    if editable:
        owner = escape(saved.get('owner', ''), quote=True)
        reference = escape(saved.get('reference', ''), quote=True)
        content = escape(saved.get('content', ''))
        fields = f'''<label for="{key}_owner">Section owner</label>
        <input id="{key}_owner" name="{key}_owner" maxlength="{FIELDS['owner']}" value="{owner}">
        <label for="{key}_content">Draft text</label>
        <textarea id="{key}_content" name="{key}_content" maxlength="{FIELDS['content']}">{content}</textarea>
        <label for="{key}_reference">Supporting reference</label>
        <input id="{key}_reference" name="{key}_reference" maxlength="{FIELDS['reference']}" value="{reference}">'''
    else:
        fields = '<dl>' + ''.join('<dt>' + label + '</dt><dd>' + escape(saved.get(field) or 'Unrecorded')
                                   + '</dd>' for field, label in [('owner', 'Section owner'),
                                   ('content', 'Draft text'), ('reference', 'Supporting reference')]) + '</dl>'
    extended = []
    for field, (label, size) in DETAILS.items():
        name = key + '_' + field
        value = saved.get(field, '')
        if editable:
            control = f'<input id="{name}" name="{name}" maxlength="{size}" value="{escape(value, quote=True)}">'
            if field == 'review':
                options = ''.join(f'<option{" selected" if state == value else ""}>{state}</option>' for state in REVIEW_STATES)
                control = f'<select id="{name}" name="{name}"><option value="">Unrecorded</option>{options}</select>'
            extended.append(f'<label for="{name}">{label}</label>' + control)
        elif value:
            extended.append(f'<p>{label} · {escape(value)}</p>')
    if saved.get('word_limit'):
        count = len(saved.get('content', '').split())
        extended.append(f'<p>Saved draft · {count} of {int(saved["word_limit"])} words</p>')
    if extended:
        fields += '<details><summary>Requirements and internal review</summary>' + ''.join(extended) + '</details>'
    return (f'<section class="storyboard-section" id="{key}"><h2>{title}</h2><p>{prompt}</p>'
            + fields + _qualification_rows(record, criteria) + '</section>')


def _blue_sheet(record):
    """Show existing saved buyer and competition inputs in a pursuit lens."""
    saved = record.get('qualification', {})
    criteria = (
        ('buyer', 'Economic buyer'),
        ('relationship', 'Champion and relationship'),
        ('decision', 'Decision process'),
        ('competition', 'Alternatives and competition'),
        ('next_action', 'Next customer step'),
    )
    rows = []
    for key, title in criteria:
        note = saved.get(key, {})
        rows.append('<dt>' + escape(title) + '</dt><dd>' + escape(note.get('note') or 'Unknown')
                    + '<br><small>' + escape(note.get('source') or 'No supporting reference saved')
                    + '</small></dd>')
    return ('<details id="blue-sheet"><summary>Blue Sheet · buyer and competition</summary>'
            '<p>Workspace-entered pursuit inputs. Review each reference before treating the note as customer evidence.</p>'
            '<dl>' + ''.join(rows) + '</dl></details>')


def _reassessment_notice(record):
    from .mundara_growth_capture import needs_reassessment

    if needs_reassessment(record):
        return '<p role="status">Research evidence needs reassessment. Confirm current Source revisions before reusing saved deliverables.</p>'
    return ''


def tools(identifier, headers):
    from urllib.parse import urlencode
    from . import mundara_experience as x
    from .mundara_research_request import PATH as RESEARCH, TWIN_PATHS

    record = pipeline.get_opportunity(identifier, headers=headers)
    route = url(identifier)
    sales = '/flora/sales/' + identifier
    missing = pipeline.qualification(record)['missing']
    research = ''
    if record['enterprise_slug'] in TWIN_PATHS:
        query = urlencode({'enterprise': record['enterprise_slug'], 'perspective': 'opportunities',
                           'pursuit': identifier})
        research = '<li>' + x._link(RESEARCH + '?' + query, 'Request more intelligence') + '</li>'
    recommendation = ('Review the missing qualification inputs and identify supporting evidence.'
                      if missing else 'Check proposal requirements and review the strongest supporting evidence.')
    saved = sum(bool(section.get('content')) for section in record.get('storyboard', {}).values())
    body = (x._warm_banner('My Opportunities · Help me') + '<main class="warm-panel" id="content">'
            + '<p class="kicker">Private pursuit</p><h1>Help me</h1><h2>' + escape(record['title']) + '</h2>'
            + '<p>' + escape(record['stage']) + ' · ' + escape(record['enterprise']) + '</p>'
            + _reassessment_notice(record) + '<section><h2>Suggested next activity</h2><p>' + recommendation + '</p></section>'
            + '<ul><li>' + x._link(sales + '#qualification', 'Edit qualification') + '</li><li>'
            + x._link(route + '#blue_sheet', 'Work on Blue Sheet strategy') + '</li><li>'
            + x._link(route + '#draft-shaping', 'Develop the shaping plan and value proposition') + '</li><li>'
            + x._link(route + '#draft-conversation', 'Draft an executive letter') + '</li><li>'
            + x._link(route + '#draft-event', 'Plan a stakeholder event') + '</li><li>'
            + x._link(route + '#draft-win_strategy', 'Develop win strategy and themes') + '</li><li>'
            + x._link(route + '#draft-case_studies', 'Record case-study evidence') + '</li><li>'
            + x._link(route + '#draft-pricing_review', 'Review pricing assumptions') + '</li><li>'
            + x._link(route, 'Open proposal storyboard') + f' · {saved} sections with draft text</li><li>'
            + x._link(route + '/export', 'Export saved draft') + '</li>' + research
            + '<li>' + x._link(sales, 'Explore opportunity and evidence') + '</li></ul></main>')
    return x._document('Help me', body, '/mundara/workspace/growth', warm=True,
                       growth_url='/mundara/workspace/growth')


def page(identifier, headers, error=''):
    from urllib.parse import urlencode
    from . import mundara_experience as x
    from .mundara_research_request import PATH as RESEARCH, TWIN_PATHS

    record = pipeline.get_opportunity(identifier, headers=headers)
    try:
        require_resource_scope(headers, 'commercial_context.edit', record['enterprise_id'], record['workspace_id'],
                               require_acl=False)
        editable = True
    except PermissionError:
        editable = False
    title = escape(record['title'])
    route = url(identifier)
    sales = '/flora/sales/' + identifier
    links = [(key, label) for key, label, *_ in SECTIONS]
    core_keys = {key for key, *_ in CORE_SECTIONS}
    navigation = ''.join(x._link('#' + (key if key in core_keys else 'draft-' + key), label) for key, label in links)
    sections = ''.join(_section(*section, record, editable) for section in CORE_SECTIONS)
    if editable:
        sections = (f'<form class="storyboard-form" action="{route}/save" method="post">'
                    f'<input type="hidden" name="version" value="{record["version"]}">'
                    + sections + '<p><button type="submit">Save storyboard</button></p></form>')
    else:
        sections = '<p>Read-only workspace access.</p>' + sections
    for section in SECTIONS[len(CORE_SECTIONS):]:
        key, label, *_ = section
        content = _section(*section, record, editable)
        if editable:
            content = (f'<form class="storyboard-form" action="{route}/save" method="post">'
                       f'<input type="hidden" name="version" value="{record["version"]}">'
                       f'<input type="hidden" name="section" value="{key}">'
                       + content + '<p><button type="submit">Save working draft</button></p></form>')
        sections += f'<details id="draft-{key}"><summary>{label}</summary>{content}</details>'
    error_message = '<p role="alert">' + escape(error) + '</p>' if error else ''
    desk = x._desk(
        'Review the proposal against saved qualification.', 'A named owner and source make the reasoning reviewable.',
        'Draft text, references and ownership labels do not grant access or confirm a customer decision.',
        'Missing sources, customer review and unsupported assumptions.', 'What needs a direct customer check?',
        x._link(sales + '#qualification', 'Open MEDDICC-informed qualification'),
    )
    missing = pipeline.qualification(record)['missing']
    recommendation = (
        'Confirm the customer outcome, accountable buyer and supporting evidence.' if 'problem' in missing or 'buyer' in missing
        else 'Review remaining qualification gaps before progressing the pursuit.' if missing
        else 'Check the exact requirements and evaluation criteria before proposal review.'
    )
    research_link = ''
    if record['enterprise_slug'] in TWIN_PATHS:
        selector = urlencode({'enterprise': record['enterprise_slug'], 'perspective': 'opportunities', 'pursuit': identifier})
        research_link = x._link(RESEARCH + '?' + selector, 'Record a research requirement')
    body = f"""{x._warm_banner('My Opportunities · Proposal')}
    <div class="shell"><aside class="left"><h2>Storyboard</h2>
    <nav aria-label="Proposal sections">{navigation}</nav></aside>
    <main class="centre" id="content"><p>{x._link(sales, '← Return to opportunity')}</p>
    <p class="kicker">Private workspace · Working draft</p><h1>Proposal storyboard</h1><p>{title}</p>
    <p>{x._link(sales+'#qualification', 'Open MEDDICC-informed qualification')} ·
    <a href="{route}/export" download="mundara-proposal-draft.txt">Export saved draft</a></p>
    <p>Section owners are working labels. References are entered by the workspace and require review before sharing.</p>
    <p><strong>Suggested next activity</strong> {recommendation} {research_link}</p>
    {_reassessment_notice(record)}{_blue_sheet(record)}{error_message}{sections}</main>{desk}</div>"""
    return x._document('Proposal storyboard', body, '/mundara/opportunities', warm=True, growth_url='/mundara/workspace/growth')


def export(identifier, headers):
    """Generate a text-only draft for the same authorised record reader."""
    record = pipeline.get_opportunity(identifier, headers=headers)
    contents = [
        'MUNDARA | PRIVATE PROPOSAL DRAFT',
        record['title'], record['enterprise'], f'Opportunity version {record["version"]}',
        'Workspace draft. Review before sharing. References are workspace-entered.',
    ]
    for key, title, *_ in SECTIONS:
        saved = record.get('storyboard', {}).get(key, {})
        contents.extend(('', title, 'Owner: ' + (saved.get('owner') or 'Unrecorded'),
                         saved.get('content') or 'Draft not supplied.',
                         'Supporting reference: ' + (saved.get('reference') or 'Unrecorded')))
        contents.extend(label + ': ' + saved[field] for field, (label, _) in DETAILS.items() if saved.get(field))
    return '\n'.join(contents) + '\n'
