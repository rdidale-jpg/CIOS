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


@verified_service_write('commercial_context.edit')
def submit(form, headers):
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
