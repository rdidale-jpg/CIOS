"""Private research questions, kept with the existing commercial workspace."""

from html import escape
from urllib.parse import urlencode
from uuid import uuid4

from . import offers, sales_pipeline, mundara_connections as twins
from .access import require_resource_scope
from .research_intelligence.registry import enterprise_reference
from .security import verified_service_read, verified_service_write

PATH = '/mundara/workspace/research'
PERSPECTIVES = ('landscape', 'inside', 'forces', 'opportunities')
TWIN_PATHS = {**{key: twins.TECH+'/'+key for key in twins.SUPPLIERS},
              'lloyds': '/mundara/uk/banking/lloyds', 'easyjet': '/mundara/uk/aviation/easyjet',
              'arm': twins.ARM, 'bt': twins.BT, 'defra': twins.DEFRA,
              'national-grid': '/mundara/uk/energy/national-grid'}
PUBLIC_LABELS = {**twins.SUPPLIERS, 'arm': 'Arm', 'bt': 'BT', 'defra': 'Defra', 'national-grid': 'National Grid'}
NEXT_STATUS = {'Awaiting review': 'Under review', 'Under review': 'Researching', 'Researching': 'Disposed'}


def _selection(query):
    if set(query) - {'enterprise', 'perspective', 'pursuit'} or any(len(values) != 1 for values in query.values()):
        raise ValueError('Unsupported research selector')
    enterprise = query.get('enterprise', [''])[0]
    perspective = query.get('perspective', ['landscape'])[0]
    if enterprise not in TWIN_PATHS or perspective not in PERSPECTIVES:
        raise ValueError('Research intake requires a supported enterprise and perspective')
    pursuit = query.get('pursuit', [''])[0]
    if pursuit and perspective != 'opportunities':
        raise ValueError('Select the opportunities perspective for a pursuit.')
    return enterprise, perspective, pursuit


def _scope(headers, enterprise, capability, pursuit):
    actor = offers._actor(headers, edit=capability.endswith('.edit'))
    subject = enterprise_reference(enterprise)
    if pursuit:
        record = sales_pipeline.get_opportunity(pursuit, headers=headers)
        if record['enterprise_slug'] != enterprise:
            raise PermissionError('Pursuit scope unavailable')
        require_resource_scope(headers, capability, record['enterprise_id'], record['workspace_id'], require_acl=False)
    if subject is not None:
        require_resource_scope(headers, capability, subject.id, actor.workspace, require_acl=False)
        return actor, subject.id, subject.name
    # Private questions can cite a public page without binding a canonical ID.
    return actor, '', PUBLIC_LABELS[enterprise]


@verified_service_read('commercial_context.view')
def page(query, headers):
    from . import mundara_experience as x

    enterprise, perspective, pursuit = _selection(query)
    actor, identifier, label = _scope(headers, enterprise, 'commercial_context.view', pursuit)
    envelope = offers._load()
    employer = offers._selected(envelope, actor)
    private = envelope['users'].get(offers._key(actor), {})
    rows = [record for record in private.get('research_requirements', {}).values()
            if record['enterprise_id'] == identifier and record['employer_id'] == employer['id']
            and record.get('enterprise_slug', enterprise if identifier else '') == enterprise
            and record.get('pursuit_id', '') == pursuit and record['perspective'] == perspective]
    scope_fields = (f'<input type="hidden" name="enterprise" value="{enterprise}">'
                    f'<input type="hidden" name="perspective" value="{perspective}">'
                    f'<input type="hidden" name="pursuit" value="{escape(pursuit, quote=True)}">')
    def progress(row):
        status = NEXT_STATUS.get(row['status'])
        if not status:
            return ''
        return (f'<form action="{PATH}/submit" method="post">{scope_fields}'
                f'<input type="hidden" name="request" value="{row["id"]}">'
                f'<input type="hidden" name="previous" value="{row["status"]}">'
                '<label>Private progress note<textarea name="note" required maxlength="1000"></textarea></label>'
                f'<button type="submit">Mark {status.lower()}</button></form>')
    saved = ''.join('<li><strong>' + escape(row['status']) + '</strong> · ' + escape(row['question'])
                    + '<br>' + escape(row['uncertainty']) + '<br><small>' + escape(row['created_at']) + ' · attributed to you · user-supplied question</small>'
                    + (('<p>' + escape(row['history'][-1]['note']) + '</p>') if row.get('history') else '')
                    + progress(row) + '</li>'
                    for row in rows)
    body = (f'<h1>Research requirement</h1><p>{escape(label)} · {escape(perspective.title())}</p>'
            '<p>Record what you need to learn and what evidence could answer it. Requests stay private and await review.</p>'
            f'<form action="{PATH}/submit" method="post">'
            + scope_fields +

            '<label>Research question<textarea required name="question" maxlength="1000"></textarea></label>'
            '<label>Evidence needed and what is uncertain<textarea required name="uncertainty" maxlength="1000"></textarea></label>'
            '<button type="submit">Submit for review</button></form>'
            '<h2>Your requests</h2>' + (f'<ul>{saved}</ul>' if saved else '<p>No requests for this perspective.</p>')
            + '<p>' + x._link(TWIN_PATHS[enterprise]+'?view='+perspective, 'Return to the twin') + '</p>')
    return x._document('Research requirement', x._warm_banner('Protected workspace') +
                       f'<main class="warm-panel" id="content" tabindex="-1">{body}</main>', '', warm=True, growth_url='/mundara/workspace/growth')


@verified_service_write('commercial_context.edit')
def submit(form, headers):
    from .sales_pipeline import now

    scope = {'enterprise', 'perspective', 'pursuit'}
    required = {'enterprise', 'perspective', 'csrf'}
    action = {'request', 'previous', 'note'} if 'request' in form else {'question', 'uncertainty'}
    if not required | action <= set(form) <= scope | action | {'csrf'} or any(len(v) != 1 for v in form.values()):
        raise ValueError('Unsupported research request')
    enterprise, perspective, pursuit = _selection({key: form[key] for key in scope if key in form})
    actor, identifier, _ = _scope(headers, enterprise, 'commercial_context.edit', pursuit)
    envelope = offers._load()
    employer = offers._selected(envelope, actor)
    rows = envelope['users'][offers._key(actor)].setdefault('research_requirements', {})
    now_at = now()
    if 'request' in form:
        record_id = form['request'][0]
        row = rows.get(record_id)
        previous = form['previous'][0]
        note = offers._text(form['note'][0], 1000)
        if (not row or row['enterprise_id'] != identifier or row['employer_id'] != employer['id']
                or row.get('enterprise_slug', enterprise if identifier else '') != enterprise
                or row.get('pursuit_id', '') != pursuit or row['perspective'] != perspective
                or row['status'] != previous or previous not in NEXT_STATUS or not note):
            raise ValueError('Research request changed or is unavailable')
        row['status'] = NEXT_STATUS[previous]
        row.setdefault('history', []).append({'status': row['status'], 'at': now_at, 'actor': actor.user_id, 'note': note})
        event = 'research_requirement_progress'
    else:
        question = offers._text(form['question'][0], 1000)
        uncertainty = offers._text(form['uncertainty'][0], 1000)
        if not question or not uncertainty:
            raise ValueError('A question and evidence gap are required')
        if len(rows) >= 100:
            raise ValueError('Research requirement limit reached')
        record_id = 'request-'+uuid4().hex
        rows[record_id] = {'id': record_id, 'owner_id': actor.user_id, 'workspace_id': actor.workspace,
                           'employer_id': employer['id'], 'enterprise_id': identifier, 'enterprise_slug': enterprise,
                           'pursuit_id': pursuit, 'perspective': perspective, 'question': question,
                           'uncertainty': uncertainty, 'created_at': now_at, 'status': 'Awaiting review',
                           'authority': 'user_supplied_question'}
        event = 'research_requirement_submitted'
    offers._persist(envelope, headers, event, record_id)
    selectors = {'enterprise': enterprise, 'perspective': perspective}
    if pursuit:
        selectors['pursuit'] = pursuit
    return PATH+'?'+urlencode(selectors)


@verified_service_read('commercial_context.view')
def progress_counts(headers):
    """Count only this actor's non-pursuit questions in the selected employer."""
    from collections import Counter
    actor = offers._actor(headers)
    envelope = offers._load()
    employer = offers._selected(envelope, actor)
    records = envelope['users'][offers._key(actor)].get('research_requirements', {})
    result = Counter()
    for row in records.values():
        slug = row.get('enterprise_slug')
        if (slug in TWIN_PATHS and not row.get('pursuit_id') and row['owner_id'] == actor.user_id
                and row['employer_id'] == employer['id'] and row['workspace_id'] == actor.workspace):
            try:
                _, identifier, _ = _scope(headers, slug, 'commercial_context.view', '')
            except PermissionError:
                continue
            if identifier == row['enterprise_id'] and row['perspective'] in PERSPECTIVES:
                result[slug, row['perspective'], row['status']] += 1
    return result
