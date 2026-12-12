"""Explicit, evidence-qualified capture through the existing Pipeline owner."""

from html import escape

from . import easyjet_capabilities, intelligence_presentation as evidence, sales_pipeline
from .access import require_resource_scope
from .research_intelligence import model
from .research_intelligence.registry import DOMAINS, enterprise_domain, enterprise_reference
from .research_intelligence.source_import import working_restricted
from .research_intelligence.source_lifecycle import current_revisions, lifecycle_path
from .security import verified_service_read, verified_service_write

PATH = '/mundara/workspace/growth/accept'
LEGACY_RECORD = 'easyjet-channel'
LEGACY_ORIGIN = 'RCO-EJ-002'


def _scope(headers, slug, write=False):
    from .offers import _actor

    actor = _actor(headers, edit=write)
    return require_resource_scope(headers, 'commercial_context.edit' if write else 'commercial_context.view',
                                  enterprise_reference(slug).id, actor.workspace, require_acl=False)


def _eligible_rows(domain):
    data = model.load_assessment(domain)
    if working_restricted(data):
        return
    sources = {row['id']: row for row in data['sources']}
    claims = {row['id']: row for row in data['claims']}
    owned = lifecycle_path()
    lifecycle_exists = owned.exists() or owned.is_symlink() or owned.parent.is_symlink()
    current = current_revisions() if lifecycle_exists else set()
    for row in model.ranked_candidates(data):
        if row['id'] == LEGACY_ORIGIN:
            fact = easyjet_capabilities.fact(easyjet_capabilities._data(), 'AV-CHAT')
            if not fact:
                continue
        else:
            fact = None
        candidate_claims = [claims[key] for key in row['claim_ids']]
        if any(working_restricted(claim) or any(working_restricted(sources[ref])
                                               for ref in claim['source_ids']) for claim in candidate_claims):
            continue
        supporting = [claim for claim in candidate_claims if model.primary_claim_supported(data, claim)]
        if not any(claim['asset_id'] == data['enterprise_twin_id'] for claim in supporting):
            continue
        revisions = {(sources[ref]['retrieval_url'], sources[ref]['primary_content_sha256'])
                     for claim in supporting for ref in claim['source_ids']}
        if not lifecycle_exists or revisions <= current:
            yield row, fact


def _available(headers, industry=''):
    for domain, (_, slug, _) in DOMAINS.items():
        if industry and domain != industry:
            continue
        try:
            _scope(headers, slug)
        except PermissionError:
            continue
        for row, fact in _eligible_rows(domain):
            if row['enterprise_slug'] == slug:
                yield slug, row, fact


@verified_service_read('commercial_context.view')
def panel(headers, industry=''):
    from .mundara_experience import _link

    cards = []
    for slug, row, fact in _available(headers, industry):
        identifier = row['id']
        action = ''
        try:
            _scope(headers, slug, write=True)
            action = (f'<form method="post" action="{PATH}">'
                      f'<input type="hidden" name="record" value="{identifier}">'
                      '<label><input type="checkbox" name="confirm" value="yes" required> '
                      'Save this research candidate to my Pipeline</label>'
                      '<button type="submit">Accept as a discovery</button></form>')
        except PermissionError:
            pass
        title = 'Travel discovery channel' if identifier == LEGACY_ORIGIN else row['title']
        _, _, root = DOMAINS[enterprise_domain(slug)]
        cards.append('<section class="growth-record"><p class="kicker">Research candidate</p>'
                     '<h2>' + escape(title) + '</h2><p>' + escape(row['problem']) + '</p>'
                     '<p>Buyer need, timing and budget remain unconfirmed.</p>'
                     + (evidence.render(fact) if fact else '')
                     + '<p>' + _link(root + '/candidates/' + identifier, 'Explore evidence and gaps') + '</p>' + action + '</section>')
    return ''.join(cards)


def intake_panel(headers):
    choices = []
    for _, slug, _ in DOMAINS.values():
        try:
            _scope(headers, slug, write=True)
        except PermissionError:
            continue
        choices.append(f'<option value="{slug}">{escape(enterprise_reference(slug).name)}</option>')
    if not choices:
        return ''
    return ('<details><summary>Record my own or referred discovery</summary>'
            f'<form method="post" action="{PATH}">'
            '<label>Enterprise<select name="enterprise">' + ''.join(choices) + '</select></label>'
            '<label>How it came to you<select name="intake"><option value="personal">Personally sourced</option>'
            '<option value="referred">Referred to me</option></select></label>'
            '<label>Working title<input name="title" required maxlength="150"></label>'
            '<label>What needs investigation<textarea name="question" required maxlength="1000"></textarea></label>'
            '<label>Supporting reference<textarea name="reference" required maxlength="500"></textarea></label>'
            '<button type="submit">Save private discovery</button></form></details>')


def _personal_intake(form, headers):
    fields = {'intake', 'enterprise', 'title', 'question', 'reference', 'csrf'}
    if set(form) != fields or any(len(values) != 1 for values in form.values()):
        raise sales_pipeline.SalesValidationError('Complete one private discovery form.')
    slug = form['enterprise'][0]
    kind = {'personal': 'Personally sourced', 'referred': 'Referred to me'}.get(form['intake'][0])
    if not kind or slug not in {slug for _, slug, _ in DOMAINS.values()}:
        raise sales_pipeline.SalesValidationError('Select an eligible enterprise and discovery type.')
    actor = _scope(headers, slug, write=True)
    title = sales_pipeline._text(form['title'][0], 150)
    question = sales_pipeline._text(form['question'][0], 1000)
    reference = sales_pipeline._text(form['reference'][0], 500)
    if not all((title, question, reference)):
        raise sales_pipeline.SalesValidationError('Add a title, research question and reference.')
    problem = f'{kind} · workspace-entered\n{question}\nSupporting reference: {reference}'
    existing = sales_pipeline.list_opportunities(headers=headers, filters={'owner': actor.user_id})
    for row in existing:
        if row['enterprise_slug'] == slug and row['title'] == title and row['problem'] == problem:
            return '/flora/sales/' + row['id']
    record = sales_pipeline.create_opportunity(slug, values={
        'title': title, 'problem': problem, 'next_action': 'Verify the reference and discuss the question with the customer.',
    }, headers=headers)
    return '/flora/sales/' + record['id']


@verified_service_write('commercial_context.edit')
def submit(form, headers):
    if 'intake' in form:
        return _personal_intake(form, headers)
    if set(form) != {'record', 'confirm', 'csrf'} or len(form['record']) != 1 or form['confirm'] != ['yes']:
        raise sales_pipeline.SalesValidationError('Confirm an eligible research candidate.')
    identifier = form['record'][0]
    if identifier == LEGACY_RECORD:
        identifier = LEGACY_ORIGIN
    for slug, row, _ in _available(headers):
        if row['id'] == identifier:
            _scope(headers, slug, write=True)
            record = sales_pipeline.create_opportunity(slug, identifier, headers=headers)
            return '/flora/sales/' + record['id']
    raise sales_pipeline.SalesValidationError('This research candidate is unavailable for capture.')
