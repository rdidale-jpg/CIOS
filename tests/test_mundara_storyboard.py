"""Proposal editing inherits the existing opportunity record's protection."""
import pytest

from cios.applications.flora import mundara_storyboard as storyboard, sales_pipeline
from tests.test_flora_offers_v1 import pilot
from tests.test_flora_sales_pipeline import actor, capture, web
from tests.test_flora_security_repair_01b import authority


def form(version):
    out = {key + '_' + field: [''] for key, *_ in storyboard.SECTIONS for field in storyboard.FIELDS}
    out.update(version=[str(version)], csrf=['used-by-http-boundary'], outcomes_owner=['A. Owner'],
               outcomes_content=['Check the <service> outcome.'], outcomes_reference=['Workspace review 17'])
    return out


def test_storyboard_save_inherits_record_version_history_and_stage(actor):
    record = capture(actor)
    headers = actor[3]
    initial = storyboard.page(record['id'], headers)
    assert 'Supporting reference' in initial and 'Review saved qualification inputs' in initial
    storyboard.submit(record['id'], form(record['version']), headers)
    saved = sales_pipeline.get_opportunity(record['id'], headers)
    assert saved['version'] == record['version'] + 1
    assert all(saved[key] == record[key] for key in ('stage', 'qualification', 'provenance', 'workspace_id', 'enterprise_id'))
    assert {'owner': 'A. Owner', 'content': 'Check the <service> outcome.', 'reference': 'Workspace review 17'} == saved['storyboard']['outcomes']
    assert 'storyboard' in saved['history'][-1]['changes']
    assert 'Check the &lt;service&gt; outcome.' in storyboard.page(record['id'], headers)
    assert 'Supporting reference: Workspace review 17' in storyboard.export(record['id'], headers)
    with pytest.raises(sales_pipeline.SalesValidationError, match='record changed'):
        storyboard.submit(record['id'], form(record['version']), headers)


def test_storyboard_permission_and_input_boundaries(pilot):
    record = sales_pipeline.create_opportunity('lloyds', values={'title': 'Example', 'problem': 'Check scope'},
                                               headers=pilot['seller'])
    for headers in (None, pilot['foreign']):
        for read in (storyboard.page, storyboard.export):
            with pytest.raises(PermissionError):
                read(record['id'], headers)
        with pytest.raises(PermissionError):
            storyboard.submit(record['id'], form(record['version']), headers)
    invalid = form(record['version'])
    invalid['stage'] = ['Won']
    with pytest.raises(sales_pipeline.SalesValidationError, match='one complete storyboard form'):
        storyboard.submit(record['id'], invalid, pilot['seller'])
    assert sales_pipeline.get_opportunity(record['id'], pilot['seller']) == record


def test_storyboard_http_protects_edit_export_and_cache(web, actor):
    record = capture(actor)
    route = storyboard.url(record['id'])
    fields = {key: value[0] for key, value in form(record['version']).items() if key != 'csrf'}
    for suffix in ('', '/export'):
        assert web(route + suffix, authenticated=False)[0] == 403
    assert web(route + '/save', fields, authenticated=False)[0] == 403
    status, html, _ = web(route)
    assert status == 200 and 'Save storyboard' in html
    assert web.last_headers['Cache-Control'] == 'no-store'
    assert web(route + '/save', dict(fields, csrf='invalid'))[0] == 403
    assert web(route + '/save', fields)[0] == 303
    status, content, _ = web(route + '/export')
    assert status == 200 and 'Workspace review 17' in content
    assert web.last_headers['Content-Type'].startswith('text/plain')
    assert web.last_headers['Cache-Control'] == 'no-store'


def test_storyboard_edits_exact_requirements_and_private_strategy(actor):
    record = capture(actor)
    data = form(record['version'])
    data.update(outcomes_requirement=['Use the published availability measure.'],
                outcomes_criteria=['Check the supplier evidence against the stated target.'],
                outcomes_word_limit=['250'], outcomes_review=['Ready for review'],
                blue_sheet_content=['Confirm the decision maker directly.'])
    storyboard.submit(record['id'], data, actor[3])
    saved = sales_pipeline.get_opportunity(record['id'], actor[3])
    assert saved['stage'] == record['stage'] and saved['qualification'] == record['qualification']
    assert saved['storyboard']['blue_sheet']['content'] == 'Confirm the decision maker directly.'
    exported = storyboard.export(record['id'], actor[3])
    assert 'Word limit: 250' in exported and 'Internal review status: Ready for review' in exported


def test_g1_shaping_deliverables_resave_without_price_or_stage_promotion(actor):
    headers = actor[3]
    row = sales_pipeline.create_opportunity('lloyds', values={'title': 'Independent workspace study', 'problem': 'Unverified service hypothesis'}, headers=headers)
    payload = form(row['version'])
    payload['shaping_content'] = ['Scope the service question with the buyer.']
    payload['conversation_content'] = ['Ask how success would be measured.']
    payload['event_content'] = ['Invite the process owner after consent.']
    payload['pricing_review_content'] = ['Costs depend on the verified scope.']
    storyboard.submit(row['id'], payload, headers)
    saved = sales_pipeline.get_opportunity(row['id'], headers=headers)
    assert saved['stage'] == row['stage'] and saved['amount'] == row['amount']
    legacy = {key: value for key, value in form(saved['version']).items()
              if not key.startswith(('shaping_', 'conversation_', 'event_', 'pricing_review_'))}
    legacy['outcomes_content'] = ['Legacy editor can still update its sections.']
    storyboard.submit(row['id'], legacy, headers)
    summary = storyboard.export(row['id'], headers)
    assert 'Ask how success would be measured.' in summary
    assert 'Costs depend on the verified scope.' in summary


def test_isolated_synthetic_defra_pursuit_journey(actor, pilot, monkeypatch):
    from cios.applications.flora.research_intelligence import registry
    from cios.applications.flora.security_store import canonical

    # Only this isolated fixture has a Defra pursuit binding.
    ref = registry.EnterpriseReference(
        'SYNTHETIC-DEFRA', 'defra', 'Synthetic Defra', 'Central Government', '/mundara/uk/central-government/defra',
    )
    real_reference, real_url = registry.enterprise_reference, registry.landscape_url
    monkeypatch.setattr(registry, 'enterprise_reference', lambda slug: ref if slug == 'defra' else real_reference(slug))
    monkeypatch.setattr(registry, 'landscape_url', lambda slug: ref.origin_url if slug == 'defra' else real_url(slug))
    with actor[0].transaction() as db:
        db.execute('UPDATE memberships SET enterprises=? WHERE user_id=?',
                   (canonical([ref.id]), 'synthetic-human'))
    headers = actor[3]
    record = sales_pipeline.create_opportunity(
        'defra', values={'title': 'Synthetic CSDP journey', 'problem': 'Isolated test hypothesis'}, headers=headers,
    )
    assert 'Develop win strategy and themes' in storyboard.tools(record['id'], headers)
    for section, draft in [('win_strategy', 'Synthetic test of alternative delivery approaches'),
                           ('case_studies', 'Synthetic proof awaiting permission'),
                           ('pricing_review', 'Synthetic assumptions awaiting review')]:
        current = sales_pipeline.get_opportunity(record['id'], headers)
        payload = {'version': [str(current['version'])], 'csrf': ['fixture'], 'section': [section]}
        payload.update({section + '_' + field: [draft if field == 'content' else ''] for field in storyboard.FIELDS})
        storyboard.submit(record['id'], payload, headers)
    output = storyboard.export(record['id'], headers)
    assert all(value in output for value in ('Synthetic test of alternative', 'Synthetic proof awaiting', 'Synthetic assumptions awaiting'))
    assert sales_pipeline.get_opportunity(record['id'], headers)['amount'] == ''
    with pytest.raises(PermissionError):
        storyboard.export(record['id'], pilot['foreign'])
