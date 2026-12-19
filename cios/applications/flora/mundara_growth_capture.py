"""Explicit, evidence-qualified capture through the existing Pipeline owner."""

from html import escape
import re

from . import easyjet_capabilities, intelligence_presentation as evidence, sales_pipeline
from .access import require_resource_scope
from .mundara_growth_evidence import RELEASE_REVISIONS, research_support
from .research_intelligence import model
from .research_intelligence.registry import DOMAINS, enterprise_domain, enterprise_reference
from .research_intelligence.source_import import working_restricted
from .research_intelligence.source_lifecycle import current_revisions
from .security import verified_service_read, verified_service_write

PATH = '/mundara/workspace/growth/accept'
LEGACY_RECORD = 'easyjet-channel'
LEGACY_ORIGIN = 'RCO-EJ-002'


def _scope(headers, slug, write=False):
    from .offers import _actor

    actor = _actor(headers, edit=write)
    return require_resource_scope(headers, 'commercial_context.edit' if write else 'commercial_context.view',
                                  enterprise_reference(slug).id, actor.workspace, require_acl=False)


def _current_support(data, row, current):
    """Check retained fact lineage and current revision alongside excerpt integrity."""
    sources = {source['id']: source for source in data['sources']}
    claims = {claim['id']: claim for claim in data['claims']}
    supporting = []
    if not current or working_restricted(data):
        return ()
    for key in row['claim_ids']:
        claim = claims[key]
        refs = [sources[ref] for ref in claim['source_ids']]
        if working_restricted(claim) or any(working_restricted(source) for source in refs):
            return ()
        if not model.primary_claim_supported(data, claim):
            continue
        for source in refs:
            if source.get('content_kind') == 'reviewed_web_excerpt':
                if research_support(claim, source, current) is None:
                    return ()
                continue
            digest = source.get('primary_content_sha256')
            if (source.get('content_kind', 'verified_download') != 'verified_download'
                    or not isinstance(digest, str) or not re.fullmatch(r'[a-f0-9]{64}', digest)
                    or (source.get('retrieval_url'), digest) not in current):
                return ()
        supporting.append(claim)
    if not any(claim['asset_id'] == data['enterprise_twin_id'] for claim in supporting):
        return ()
    return tuple(supporting)


def _eligible_rows(domain):
    current = current_revisions(published=RELEASE_REVISIONS)
    if not current:
        return
    try:
        data = model.load_assessment(domain)
        rows = model.ranked_candidates(data)
    except (KeyError, ValueError, OSError):
        return
    for row in rows:
        if not _current_support(data, row, current):
            continue
        fact = None
        if row['id'] == LEGACY_ORIGIN:
            fact = easyjet_capabilities.fact(easyjet_capabilities._data(), 'AV-CHAT')
            if not fact:
                continue
        yield row, fact


def needs_reassessment(record):
    """Check a saved research reference without mutating or removing the pursuit."""
    origin = record.get('origin_id', '')
    if not origin.startswith('RCO-'):
        return False
    try:
        domain = enterprise_domain(record['enterprise_slug'])
        original = record.get('provenance', {}).get('assessment_digest')
        if original != model.stable_hash(model.load_assessment(domain)):
            return True
        return not any(row['id'] == origin and row['enterprise_slug'] == record['enterprise_slug']
                       for row, _ in _eligible_rows(domain))
    except (KeyError, ValueError, OSError):
        return True


@verified_service_read('commercial_context.view')
def inspect(identifier, headers):
    from .mundara_experience import _link

    current = current_revisions(published=RELEASE_REVISIONS)
    for slug, row, _ in _available(headers):
        if row['id'] != identifier:
            continue
        data = model.load_assessment(enterprise_domain(slug))
        support = _current_support(data, row, current)
        if not support:
            break
        sources = {source['id']: source for source in data['sources']}
        items = []
        for claim in support:
            for key in claim['source_ids']:
                source = sources[key]
                if retained := research_support(claim, source, current):
                    citation = (_link(retained.evidence_url, retained.source_title) + ' · '
                                + escape(retained.reporting_period) + ' · ' + escape(retained.locator))
                    items.append('<li>' + escape(retained.summary) + '<p>' + citation + '</p></li>')
                else:
                    items.append('<li>' + escape(claim['statement']) + ' · ' +
                                 _link(source['url'], source['title']) + '</li>')
        return '<h2>' + escape(row['title']) + '</h2><p>Current supporting research</p><ul>' + ''.join(items) + '</ul>'
    return '<p>This research evidence is unavailable. Reassess its Source revisions before using it.</p>'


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
def panel(headers, industry='', *, rows=None):
    from .mundara_experience import _link

    from .mundara_profile import relevance, resolve_commercial_mission
    mission = resolve_commercial_mission(headers)
    rows = list(_available(headers, industry)) if rows is None else list(rows)
    if mission:
        rows.sort(key=lambda item: -relevance(mission, enterprise_reference(item[0]).name,
                                              item[1]['title'], item[1]['problem'], industry))
    cards = []
    for slug, row, fact in rows:
        identifier = row['id']
        action = ''
        try:
            _scope(headers, slug, write=True)
            action = (f'<form method="post" action="{PATH}">'
                      f'<input type="hidden" name="record" value="{identifier}">'
                      '<label><input type="checkbox" name="confirm" value="yes" required> '
                      'Save this unverified hypothesis to my Pipeline</label>'
                      '<button type="submit">Accept as a discovery</button></form>')
        except PermissionError:
            pass
        title = 'Travel discovery channel' if identifier == LEGACY_ORIGIN else row['title']
        from .mundara_growth import url
        cards.append('<section class="growth-record"><p class="kicker">Research candidate · discovery only</p>'
                     '<h2>' + escape(title) + '</h2><p>' + escape(row['problem']) + '</p>'
                     '<p>Buyer need, timing and budget remain unconfirmed.</p>'
                     + (evidence.render(fact) if fact else '')
                     + '<p>' + _link(url('evidence', record=identifier), 'Inspect current evidence') + '</p>' + action + '</section>')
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
