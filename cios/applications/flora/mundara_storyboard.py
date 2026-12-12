"""Private proposal drafting on the existing versioned opportunity record."""

from copy import deepcopy
from html import escape

from . import sales_pipeline as pipeline
from .access import require_resource_scope
from .security import require_active_service_write, verified_service_write

BASE = '/mundara/pursuits/'
FIELDS = {'owner': 120, 'content': 1800, 'reference': 600}
SECTIONS = (
    ('outcomes', 'Customer outcomes', 'State the problem and the result the customer would judge.', ('problem', 'priority')),
    ('approach', 'Proposed approach', 'Describe the work, boundaries and test of success.', ('decision', 'differentiation')),
    ('proof', 'Evidence and differentiation', 'Record the supporting proof and how alternatives will be assessed.', ('competition', 'differentiation')),
    ('delivery', 'Delivery and commercial assumptions', 'Describe milestones, dependencies and what the commercial model assumes.', ('funding', 'timing')),
    ('decision', 'Decision and next steps', 'Record the buyer decision, people involved and agreed next conversation.', ('buyer', 'relationship', 'next_action')),
)


def url(identifier):
    return BASE + identifier + '/storyboard'


def validate_sections(values):
    """Create a bounded, plain-text view of the private proposal draft."""
    if not isinstance(values, dict) or set(values) - {key for key, *_ in SECTIONS}:
        raise pipeline.SalesValidationError('Choose a supported proposal section.')
    checked = {}
    for key, section in values.items():
        if not isinstance(section, dict) or set(section) != set(FIELDS):
            raise pipeline.SalesValidationError('Each section needs an owner, draft text and evidence reference field.')
        clean = {field: pipeline._text(section[field], size) for field, size in FIELDS.items()}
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
    checked = validate_sections(sections)
    previous = record.get('storyboard')
    if checked == (previous or {}):
        raise pipeline.SalesValidationError('No storyboard changes to save.')
    record['storyboard'] = checked
    pipeline._persist(envelope, record, actor, 'storyboard_updated',
                      {'storyboard': {'before': previous, 'after': checked}})


def submit(identifier, form, headers):
    names = {key + '_' + field for key, *_ in SECTIONS for field in FIELDS}
    if set(form) != names | {'version', 'csrf'} or any(len(items) != 1 for items in form.values()):
        raise pipeline.SalesValidationError('Submit one complete storyboard form.')
    try:
        version = int(form['version'][0])
    except ValueError as exc:
        raise pipeline.SalesValidationError('Reload before saving your update.') from exc
    sections = {key: {field: form[key + '_' + field][0] for field in FIELDS} for key, *_ in SECTIONS}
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


def page(identifier, headers, error=''):
    from . import mundara_experience as x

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
    navigation = ''.join(x._link('#'+key, label) for key, label in links)
    sections = ''.join(_section(*section, record, editable) for section in SECTIONS)
    if editable:
        sections = (f'<form class="storyboard-form" action="{route}/save" method="post">'
                    f'<input type="hidden" name="version" value="{record["version"]}">'
                    + sections + '<p><button type="submit">Save storyboard</button></p></form>')
    else:
        sections = '<p>Read-only workspace access.</p>' + sections
    error_message = '<p role="alert">' + escape(error) + '</p>' if error else ''
    desk = x._desk(
        'Review the proposal against saved qualification.', 'A named owner and source make the reasoning reviewable.',
        'Draft text, references and ownership labels do not grant access or confirm a customer decision.',
        'Missing sources, customer review and unsupported assumptions.', 'What needs a direct customer check?',
        x._link(sales + '#qualification', 'Open MEDDICC-informed qualification'),
    )
    body = f"""{x._warm_banner('My Opportunities · Proposal')}
    <div class="shell"><aside class="left"><h2>Storyboard</h2>
    <nav aria-label="Proposal sections">{navigation}</nav></aside>
    <main class="centre" id="content"><p>{x._link(sales, '← Return to opportunity')}</p>
    <p class="kicker">Private workspace · Working draft</p><h1>Proposal storyboard</h1><p>{title}</p>
    <p>{x._link(sales+'#qualification', 'Open MEDDICC-informed qualification')} ·
    <a href="{route}/export" download="mundara-proposal-draft.txt">Export saved draft</a></p>
    <p>Section owners are working labels. References are entered by the workspace and require review before sharing.</p>
    {_blue_sheet(record)}{error_message}{sections}</main>{desk}</div>"""
    return x._document('Proposal storyboard', body, '/mundara/opportunities', warm=True)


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
    return '\n'.join(contents) + '\n'
