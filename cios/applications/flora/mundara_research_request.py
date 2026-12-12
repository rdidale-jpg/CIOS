"""Private research questions, kept with the existing commercial workspace."""

from html import escape
from urllib.parse import urlencode
from uuid import uuid4

from . import offers
from .access import require_resource_scope
from .research_intelligence.registry import enterprise_reference
from .security import verified_service_read, verified_service_write

PATH = '/mundara/workspace/research'
PERSPECTIVES = ('landscape', 'inside', 'forces', 'opportunities')
TWIN_PATHS = {'lloyds': '/mundara/uk/banking/lloyds', 'easyjet': '/mundara/uk/aviation/easyjet'}


def _selection(query):
    if set(query) - {'enterprise', 'perspective'} or any(len(values) != 1 for values in query.values()):
        raise ValueError('Unsupported research selector')
    enterprise = query.get('enterprise', [''])[0]
    perspective = query.get('perspective', ['landscape'])[0]
    if enterprise not in TWIN_PATHS or perspective not in PERSPECTIVES:
        raise ValueError('Research intake requires a supported enterprise and perspective')
    return enterprise, perspective


def _scope(headers, enterprise, capability):
    actor = offers._actor(headers, edit=capability.endswith('.edit'))
    subject = enterprise_reference(enterprise)
    if subject is None:
        raise PermissionError('Enterprise scope unavailable')
    require_resource_scope(headers, capability, subject.id, actor.workspace, require_acl=False)
    return actor, subject


@verified_service_read('commercial_context.view')
def page(query, headers):
    from . import mundara_experience as x

    enterprise, perspective = _selection(query)
    actor, subject = _scope(headers, enterprise, 'commercial_context.view')
    envelope = offers._load()
    employer = offers._selected(envelope, actor)
    private = envelope['users'].get(offers._key(actor), {})
    rows = [record for record in private.get('research_requirements', {}).values()
            if record['enterprise_id'] == subject.id and record['employer_id'] == employer['id']
            and record['perspective'] == perspective]
    saved = ''.join('<li><strong>' + escape(row['status']) + '</strong> · ' + escape(row['question'])
                    + '<br>' + escape(row['uncertainty']) + '<br><small>' + escape(row['created_at']) + ' · attributed to you · user-supplied question</small></li>'
                    for row in rows)
    body = (f'<h1>Research requirement</h1><p>{escape(subject.name)} · {escape(perspective.title())}</p>'
            '<p>Record what you need to learn and what evidence could answer it. Requests stay private and await review.</p>'
            f'<form action="{PATH}/submit" method="post">'
            f'<input type="hidden" name="enterprise" value="{enterprise}">'
            f'<input type="hidden" name="perspective" value="{perspective}">'
            '<label>Research question<textarea required name="question" maxlength="1000"></textarea></label>'
            '<label>Evidence needed and what is uncertain<textarea required name="uncertainty" maxlength="1000"></textarea></label>'
            '<button type="submit">Submit for review</button></form>'
            '<h2>Your requests</h2>' + (f'<ul>{saved}</ul>' if saved else '<p>No requests for this perspective.</p>')
            + '<p>' + x._link(TWIN_PATHS[enterprise]+'?view='+perspective, 'Return to the twin') + '</p>')
    return x._document('Research requirement', x._warm_banner('Protected workspace') +
                       f'<main class="warm-panel" id="content" tabindex="-1">{body}</main>', '', warm=True)


@verified_service_write('commercial_context.edit')
def submit(form, headers):
    from .sales_pipeline import now

    if set(form) != {'enterprise', 'perspective', 'question', 'uncertainty', 'csrf'} or any(len(v) != 1 for v in form.values()):
        raise ValueError('Unsupported research request')
    enterprise, perspective = _selection({key: form[key] for key in ('enterprise', 'perspective')})
    question = offers._text(form['question'][0], 1000)
    uncertainty = offers._text(form['uncertainty'][0], 1000)
    if not question or not uncertainty:
        raise ValueError('A question and evidence gap are required')
    actor, subject = _scope(headers, enterprise, 'commercial_context.edit')
    envelope = offers._load()
    employer = offers._selected(envelope, actor)
    rows = envelope['users'][offers._key(actor)].setdefault('research_requirements', {})
    if len(rows) >= 100:
        raise ValueError('Research requirement limit reached')
    record_id = 'request-'+uuid4().hex
    rows[record_id] = {'id':record_id, 'owner_id':actor.user_id, 'workspace_id':actor.workspace,
                       'employer_id':employer['id'], 'enterprise_id':subject.id, 'perspective':perspective,
                       'question':question, 'uncertainty':uncertainty, 'created_at':now(),
                       'status':'Awaiting review', 'authority':'user_supplied_question'}
    offers._persist(envelope, headers, 'research_requirement_submitted', record_id)
    return PATH+'?'+urlencode({'enterprise':enterprise,'perspective':perspective})
