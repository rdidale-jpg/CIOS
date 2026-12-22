"""The new Growth entry points keep the existing verified workspace boundary."""


import pytest

from cios.applications.flora import easyjet_capabilities, mundara_growth_capture, mundara_storyboard, sales_pipeline
from cios.applications.flora.security_store import COOKIE
from cios.applications.flora.security_web import CSRF_COOKIE
from tests.test_flora_offers_v1 import actor, pilot
from tests.test_flora_sales_pipeline import web
from tests.test_flora_security_repair_01b import PASSWORD, authority

pytestmark = pytest.mark.real_security_boundary


@pytest.fixture
def eligible_transport(monkeypatch, actor):
    """Supply only an eligibility outcome for the protected workflow tests.

    The real release excerpts are separately tested and remain withheld. This
    fixture does not simulate approval or reinterpret their digests.
    """
    from cios.applications.flora.research_intelligence.source_lifecycle import lifecycle_path
    from cios.applications.flora.storage import atomic_write_json

    atomic_write_json(lifecycle_path(), {'schema_version': '1.0', 'revisions': [
        {'url': 'https://example.org/isolated-fixture', 'sha256': 'a' * 64, 'lifecycle': 'current'},
    ]})
    def supporting(data, row, current):
        return tuple(claim for claim in data['claims'] if claim['id'] in row['claim_ids']
                     and claim['verification'] == 'source_supported') if current else ()
    monkeypatch.setattr(mundara_growth_capture, '_current_support', supporting)


def test_accept_storyboard_signout_and_resume(web, actor, pilot, eligible_transport):
    route = '/mundara/workspace/growth?view=pursue'
    assert web(route, authenticated=False)[0] == 403
    status, html, _ = web(route)
    assert status == 200 and 'Travel discovery channel' in html
    fields = {'record': 'easyjet-channel', 'confirm': 'yes'}
    assert web(mundara_growth_capture.PATH, dict(fields, csrf='invalid'))[0] == 403
    assert not sales_pipeline.list_opportunities(headers=actor[3])
    status, _, saved = web(mundara_growth_capture.PATH, fields)
    assert status == 303 and saved.startswith('/flora/sales/opp-')
    assert web(mundara_growth_capture.PATH, fields)[2] == saved
    record = sales_pipeline.get_opportunity(saved.rsplit('/', 1)[1], actor[3])
    assert record['stage'] == 'Discovered'
    assert not record['evidence_reviewed'] and record['provenance']['kind'] == 'research_candidate'

    path = mundara_storyboard.url(record['id'])
    status, html, _ = web(path)
    assert status == 200 and 'Save storyboard' in html
    sections = {key + '_' + field: '' for key, *_ in mundara_storyboard.SECTIONS for field in mundara_storyboard.FIELDS}
    sections.update(version=str(record['version']), outcomes_owner='Synthetic role',
                    outcomes_content='Private proposal draft 987', outcomes_reference='Internal reference 2')
    assert web(path+'/save', sections)[0] == 303
    assert web(path+'/export')[0] == 200
    with pytest.raises(PermissionError):
        mundara_storyboard.export(record['id'], pilot['foreign'])
    assert web('/auth/sign-out', {})[0] == 303
    assert web(path)[0] == 403

    store, _, _, headers = actor
    pre, csrf = store.preauth()
    token, csrf = store.login('synthetic-human', PASSWORD, pre, csrf)
    token, csrf = store.select(token, csrf, 'synthetic-workspace')
    headers['Cookie'] = f'{COOKIE}={token}; {CSRF_COOKIE}={csrf}'
    assert 'Private proposal draft 987' in web(path)[1]
    assert saved in web('/mundara/workspace/growth?view=close')[1]


def test_capture_rechecks_governed_channel_on_write(web, pilot, monkeypatch, eligible_transport):
    original = easyjet_capabilities._read_assessment
    def change_source():
        data = original()
        next(row for row in data['claims'] if row['id'] == 'AV-CHAT')['statement'] = 'Superseded.'
        return data
    monkeypatch.setattr(easyjet_capabilities, '_read_assessment', change_source)
    assert web(mundara_growth_capture.PATH, {'record':'easyjet-channel','confirm':'yes'})[0] == 422
    assert not sales_pipeline.list_opportunities(headers=pilot['owner'])


def test_research_intake_stays_scoped_to_owner_employer_and_twin(web, pilot):
    path = '/mundara/workspace/research'
    selection = '?enterprise=easyjet&perspective=forces'
    assert web(path+selection, authenticated=False)[0] == 403
    assert web(path+'?enterprise=equivalent-easyjet')[0] == 404
    assert web(path+selection)[0] == 200
    fields = {'enterprise':'easyjet','perspective':'forces','question':'Private exact scope question',
              'uncertainty':'Illustrative evidence still needed'}
    assert web(path+'/submit', dict(fields, csrf='invalid'))[0] == 403
    assert web(path+'/submit', fields)[0] == 303
    page = web(path+selection)[1]
    assert 'Awaiting review' in page and 'Private exact scope question' in page
    assert 'Illustrative evidence still needed' in page
    from cios.applications.flora.mundara_research_request import page as render
    assert 'Private exact scope question' not in render({'enterprise':['easyjet'],'perspective':['forces']}, pilot['seller'])
    with pytest.raises(PermissionError):
        render({'enterprise':['easyjet'],'perspective':['forces']}, pilot['foreign'])


def test_capture_uses_existing_identity_across_two_enterprises(web, actor, eligible_transport):
    for identifier, enterprise in [('RCO-LBG-009', 'BK-ENT-001'), ('RCO-EJ-002', 'AV-ENT-001')]:
        form = {'record': identifier, 'confirm': 'yes'}
        status, _, path = web(mundara_growth_capture.PATH, form)
        assert status == 303
        assert web(mundara_growth_capture.PATH, form)[2] == path
        record = sales_pipeline.get_opportunity(path.rsplit('/', 1)[1], actor[3])
        assert record['enterprise_id'] == enterprise
        assert record['origin_id'] == identifier and record['stage'] == 'Discovered'
        assert record['amount'] == '' and not record['evidence_reviewed']
    assert len(sales_pipeline.list_opportunities(headers=actor[3])) == 2
    dashboard = web('/mundara/workspace/growth?view=close&industry=Banking')[1]
    assert 'Wallet and Curve integration outcome assurance' in dashboard
    assert 'Conversational channel integration and conversion assurance' not in dashboard
    assert '1 open records without a supported value' in dashboard


def test_public_twin_research_intake_records_private_progress(web, pilot):
    import re

    route = '/mundara/workspace/research'
    subject = {'enterprise': 'arm', 'perspective': 'inside'}
    assert web(route+'/submit', dict(subject, question='Named deployment owner?', uncertainty='Issuer-only roadmap'))[0] == 303
    query = '?enterprise=arm&perspective=inside'
    page = web(route+query)[1]
    key = re.search(r'name="request" value="(request-[a-f0-9]+)"', page)[1]
    action = dict(subject, request=key, previous='Awaiting review', note='Check Oracle product documentation')
    assert web(route+'/submit', action)[0] == 303
    assert 'Under review' in web(route+query)[1]
    assert 'Check Oracle product documentation' in web(route+query)[1]
    assert 'Named deployment owner?' not in web(route+'?enterprise=bt&perspective=inside')[1]
    from cios.applications.flora.mundara_research_request import page as render
    with pytest.raises(PermissionError):
        render({'enterprise':['arm'],'perspective':['inside']}, pilot['foreign'])


def test_candidate_withdrawal_blocks_new_capture_without_deleting_pursuit(web, actor, eligible_transport):
    from cios.applications.flora.research_intelligence.source_lifecycle import lifecycle_path
    from cios.applications.flora.storage import atomic_write_json

    first = web(mundara_growth_capture.PATH, {'record': 'RCO-LBG-009', 'confirm': 'yes'})
    assert first[0] == 303
    atomic_write_json(lifecycle_path(), {'schema_version': '1.0', 'revisions': []})
    assert web(mundara_growth_capture.PATH, {'record': 'RCO-LBG-009', 'confirm': 'yes'})[0] == 422
    status, page, _ = web(first[2])
    assert status == 200 and 'Research evidence needs reassessment' in page
    assert len(sales_pipeline.list_opportunities(headers=actor[3])) == 1


def test_dashboard_tools_and_referred_pursuit_use_existing_protected_storage(web, actor, pilot):
    route = '/mundara/workspace/growth'
    status, dashboard, _ = web(route + '?industry=Banking')
    assert status == 200
    assert 'My Opportunities' in dashboard and 'growth-shape' in dashboard
    assert 'Buying signals' in dashboard and 'Closing forecast' in dashboard
    assert 'view=shape&amp;focus=1&amp;industry=Banking' in dashboard
    form = {'intake': 'referred', 'enterprise': 'lloyds', 'title': 'Referred service question',
            'question': 'Which mechanisms support service recovery?', 'reference': 'Private colleague referral'}
    status, _, pursuit = web(mundara_growth_capture.PATH, form)
    assert status == 303
    assert web(mundara_growth_capture.PATH, form)[2] == pursuit
    record = sales_pipeline.get_opportunity(pursuit.rsplit('/', 1)[1], actor[3])
    assert record['stage'] == 'Discovered' and not record['evidence_reviewed']
    assert 'Referred to me' in record['problem'] and not record['amount']
    tools_path = mundara_storyboard.url(record['id']) + '?view=tools'
    assert web(tools_path, authenticated=False)[0] == 403
    status, tools, _ = web(tools_path)
    assert status == 200 and 'Help me' in tools and 'Edit qualification' in tools
    assert 'Open proposal storyboard' in tools and 'Explore opportunity and evidence' in tools
    with pytest.raises(PermissionError):
        mundara_storyboard.tools(record['id'], pilot['foreign'])


def test_g1_foresight_is_scoped_and_rpa_withdrawal_preserves_private_work(web, actor, pilot):
    from cios.applications.flora.mundara_government_evidence import _RPA
    from cios.applications.flora.research_intelligence.source_lifecycle import lifecycle_path
    from cios.applications.flora.storage import atomic_write_json

    growth = '/mundara/workspace/growth'
    status, home, _ = web(growth)
    assert status == 200
    for stage in ('Foresight', 'Discover', 'Shape', 'Pursue', 'Close'):
        assert f'Open {stage}' in home
    assert web(growth + '?view=foresight&enterprise=lloyds', authenticated=False)[0] == 403
    status, foresight, _ = web(growth + '?view=foresight&enterprise=lloyds')
    assert status == 200 and 'Can Lloyds modernise platforms' in foresight
    assert 'Executive conversation' in foresight and 'Future enterprise blueprint' in foresight
    assert 'Reported enterprise context' in foresight and 'Working hypothesis' in foresight
    assert 'Enterprise drill-throughs and comparisons' in foresight
    assert foresight.count('class="executive-action"') == 1
    for enterprise, context in (
        ('easyjet', 'Net cash rose while available liquidity declined'),
        ('defra', 'Defra group spent £7.81bn against an £8.26bn net DEL budget'),
    ):
        status, brief, _ = web(growth + '?view=foresight&enterprise=' + enterprise)
        assert status == 200 and context in brief
        assert 'Source and scope' in brief and 'Accountability to verify' in brief

    assert 'Choose an Enterprise Twin' in web(growth + '?view=foresight')[1]
    assert 'Quantum portfolio' in web(growth + '?view=foresight&enterprise=lloyds&lens=quantum')[1]
    assert web(growth + '?view=foresight&enterprise=unknown')[0] == 403

    revision = {'url': _RPA[0], 'sha256': _RPA[1], 'lifecycle': 'current'}
    atomic_write_json(lifecycle_path(), {'schema_version': '1.0', 'revisions': [revision]})
    signal = growth + '?view=discover&signal=r4-rpa-service'
    status, intelligence, _ = web(signal)
    assert status == 200 and '1,038,656' in intelligence and 'Watch for a decision' in intelligence and '2/4' in intelligence
    assert 'Affected organisation' in intelligence and 'Potential remaining scope' in intelligence
    assert 'No separate external work has been established.' in intelligence
    assert '2025–26 annual accounts' in intelligence and intelligence.count('class="executive-action"') == 1

    status, shape, _ = web(growth + '?view=shape&signal=r4-rpa-service')
    assert status == 200 and 'Record a private Defra research question about RPA' in shape
    work = sales_pipeline.create_opportunity(
        'lloyds', values={'title': 'Private service inquiry', 'problem': 'Workspace hypothesis'}, headers=actor[3],
    )
    revision['lifecycle'] = 'withdrawn'
    atomic_write_json(lifecycle_path(), {'schema_version': '1.0', 'revisions': [revision]})
    status, hidden, _ = web(signal)
    assert status == 200 and 'Signal unavailable' in hidden and '1,038,656' not in hidden
    tools = mundara_storyboard.url(work['id']) + '?view=tools'
    assert web(tools)[0] == 200
    with pytest.raises(PermissionError):
        mundara_storyboard.tools(work['id'], pilot['foreign'])


def test_signal_brief_keeps_supplier_attribution_separate_from_customer():
    from cios.applications.flora import mundara_assurance, mundara_growth

    row = mundara_assurance.Review('r2-customer-easyjet-contact', 'aviation', 'Contact-centre adoption',
                                   mundara_assurance.MONITOR, 'A supplier described deployment.',
                                   'Confirm adoption with the customer.', scope='Microsoft')
    brief = mundara_growth._signal_intelligence(row, {}, None, ())
    assert '<dt>Affected organisation</dt><dd>easyJet' in brief
    assert 'Microsoft' in brief  # Existing source attribution remains inspectable.


def test_login_without_workspace_cannot_open_commercial_navigation(actor):
    from cios.applications.flora import mundara_experience as experience, mundara_warm

    store = actor[0]
    preauth, csrf = store.preauth()
    token, _ = store.login('synthetic-human', PASSWORD, preauth, csrf)
    with experience.navigation({'Cookie': f'{COOKIE}={token}'}):
        assert not experience.signed_in()
        assert not experience.commercial_navigation()
        gallery = mundara_warm.serve(experience.ROOT, {})
        assert 'Sign in' in gallery and 'My Opportunities' not in gallery
        with pytest.raises(PermissionError):
            mundara_warm.serve(experience.ROOT, {'view': 'tools'})
    assert not experience.signed_in()


def test_ie1_decisions_follow_exact_sources_without_creating_pursuits(web, actor, pilot):
    from cios.applications.flora import mundara_ie1 as ie1
    from cios.applications.flora.research_intelligence.source_lifecycle import lifecycle_path
    from cios.applications.flora.storage import atomic_write_json

    growth = '/mundara/workspace/growth'
    rows = [{'url': url, 'sha256': revision, 'lifecycle': 'current'} for url, revision in ie1.pins()]
    atomic_write_json(lifecycle_path(), {'schema_version': '1.0', 'revisions': rows})
    samples = (
        ('lloyds', 'banking/lloyds', 'Compare the assisted pathway', 'Lloyds earned more', 'ie1-bank-fraud'),
        ('easyjet', 'aviation/easyjet', 'Measure completion within', 'Holidays grew', 'ie1-air-recovery'),
        ('defra', 'central-government/defra', '1,000 eligible applications', 'An SFI closure', 'r4-rpa-service'),
    )
    for enterprise, twin, brief, fact, signal in samples:
        status, page, _ = web(f'{growth}?view=foresight&enterprise={enterprise}')
        assert status == 200 and brief in page
        perspective = 'inside' if enterprise == 'defra' else 'landscape'
        status, page, _ = web(f'/mundara/uk/{twin}?view={perspective}', authenticated=False)
        assert status == 200 and fact in page
        status, page, _ = web(f'{growth}?view=discover&signal={signal}')
        assert status == 200 and 'Signal unavailable' not in page and 'Watch for a decision' in page
        status, page, _ = web(f'{growth}?view=shape&signal={signal}')
        assert status == 200 and 'Record a private' in page
    assert not sales_pipeline.list_opportunities(headers=actor[3])

    rpa_investigation = growth + '?view=discover&signal=r4-rpa-service'
    assert 'Version 1 Solutions Limited' in web(rpa_investigation)[1]
    for row in rows:
        if row['sha256'] == ie1.FRAUD_REVISION or row['url'] == ie1.RPA_AWARD_URL:
            row['lifecycle'] = 'withdrawn'
    atomic_write_json(lifecycle_path(), {'schema_version': '1.0', 'revisions': rows})
    assert 'Signal unavailable' in web(growth + '?view=discover&signal=ie1-bank-fraud')[1]
    assert 'This signal is unavailable for shaping' in web(growth + '?view=shape&signal=ie1-bank-fraud')[1]
    assert 'Compare the assisted pathway' in web(growth + '?view=foresight&enterprise=lloyds')[1]
    assert '87' in web(growth + '?view=foresight&enterprise=easyjet')[1]
    rpa_page = web(rpa_investigation)[1]
    assert 'SFI 2024 closure' in rpa_page and 'Version 1 Solutions Limited' not in rpa_page


def test_ie2_enterprise_scenarios_keep_commercial_and_source_boundaries(web, actor, pilot):
    from cios.applications.flora import mundara_ie1 as ie1, mundara_reinvention as reinvention
    from cios.applications.flora.research_intelligence.source_lifecycle import lifecycle_path
    from cios.applications.flora.storage import atomic_write_json

    growth = '/mundara/workspace/growth'
    unavailable = {ie1.FRAUD_URL, ie1.AIR_FY_URL, ie1.RPA_AWARD_URL}
    rows = [{'url': url, 'sha256': revision, 'lifecycle': 'current'}
            for url, revision in sorted(ie1.pins()) if url not in unavailable]
    atomic_write_json(lifecycle_path(), {'schema_version': '1.0', 'revisions': rows})
    lloyds = '/mundara/uk/banking/lloyds'
    easyjet = '/mundara/uk/aviation/easyjet'
    assert 'Income grew faster than operating costs' in web(lloyds, authenticated=False)[1]
    assert 'Holidays earned a higher headline margin' in web(easyjet, authenticated=False)[1]
    news = web('/', authenticated=False)[1]
    assert 'Developments in the retained research' in news
    assert 'easyJet reports wider automated disruption recovery' in news
    samples = (
        ('lloyds', '60,000 GBP gross effort equivalent'),
        ('easyjet', '40,000 GBP gross handling cost equivalent'),
        ('defra', '59 additional on-time payments'),
    )
    for enterprise, sensitivity in samples:
        url = f'{growth}?view=foresight&enterprise={enterprise}'
        assert web(url, authenticated=False)[0] == 403
        status, page, _ = web(url)
        assert status == 200
        assert reinvention.SCENARIOS[enterprise].title in page and sensitivity in page
        assert 'Programme cost is unpriced' in page
        assert page.count('class="executive-action"') == 1

    for signal, enterprise in (('ie1-air-recovery', 'easyjet'), ('r4-rpa-service', 'defra')):
        status, page, _ = web(f'{growth}?view=discover&signal={signal}')
        assert status == 200 and reinvention.SCENARIOS[enterprise].title in page
        assert 'Watch for a decision' in page and 'Open private shaping' in page
        assert 'no additional funded scope' in page
    assert 'Signal unavailable' in web(f'{growth}?view=discover&signal=ie1-bank-fraud')[1]
    assert not sales_pipeline.list_opportunities(headers=actor[3])

    # One withdrawal suppresses the whole dependent scenario, including its
    # calculation and the related Discover interpretation, without touching other Twins.
    for row in rows:
        if row['url'] == ie1.DOCUMENTS['ie1-air'][1]:
            row['lifecycle'] = 'withdrawn'
    atomic_write_json(lifecycle_path(), {'schema_version': '1.0', 'revisions': rows})
    assert reinvention.SCENARIOS['easyjet'].title not in web(growth+'?view=foresight&enterprise=easyjet')[1]
    assert reinvention.SCENARIOS['defra'].title in web(growth+'?view=foresight&enterprise=defra')[1]
    assert 'Signal unavailable' in web(growth+'?view=discover&signal=ie1-air-recovery')[1]
    assert 'Holidays earned a higher headline margin' not in web(easyjet, authenticated=False)[1]
    assert 'easyJet reports wider automated disruption recovery' not in web('/', authenticated=False)[1]
    assert 'Income grew faster than operating costs' in web(lloyds, authenticated=False)[1]
