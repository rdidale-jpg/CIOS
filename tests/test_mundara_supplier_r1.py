"""R1 across the same HTTP, membership, preferences and revision owners as Mundara."""
import json

import pytest

from cios.applications.flora import mundara_suppliers as suppliers, mundara_twin_evidence as evidence
from cios.applications.flora.commercial_mission import resolve_commercial_mission
from cios.applications.flora.research_intelligence.source_lifecycle import lifecycle_path
from cios.applications.flora.mundara_connections import TECH
from cios.applications.flora.storage import atomic_write_json
from tests.test_mundara_colleague_alpha import actor, authority, provider, web

pytestmark = pytest.mark.real_security_boundary


def test_dashboard_and_public_routes(web, actor):
    path = '/mundara/twins'
    assert web(path, authenticated=False)[0] == 403
    assert web(path+'?enterprise=ibm')[0] == 403
    code, body, _ = web(path)
    assert code == 200
    for expected in ('80 candidates', '51 findings', '8 enterprise views', '25 source revisions', 'Defra',
                     'BT Group', 'National Grid', 'Lloyds', 'Arm', 'easyJet', 'candidate observations'):
        assert expected in body
    for slug in suppliers.SUPPLIERS:
        route = TECH+'/'+slug
        assert route in web(TECH+'?topic=enterprises', authenticated=False)[1]
        status, body, _ = web(route, authenticated=False)
        assert status == 200 and 'UK business' in body
        assert 'Twin Dashboard' not in body
        assert 'Evidence and scope' in body
    with actor[0].transaction() as db:
        db.execute('UPDATE memberships SET roles=?', (json.dumps(['commercial_context.view']),))
    assert web(path)[0] == 403


@pytest.mark.parametrize('slug,signal', [('ibm','Curve'),('sopra-steria','Defra')])
def test_profile_choices_are_optional_and_personal(web, actor, slug, signal):
    def save(section, **fields):
        mission = resolve_commercial_mission(actor[3])
        version = str(mission.version if mission else 0)
        return web('/mundara/profile/save', dict(section=section, profile_version=version, intent='save', **fields))[0]

    assert save('organisation', employer=suppliers.SUPPLIERS[slug], organisation_reference='') == 303
    key = next(iter(suppliers.available(slug)))
    page = '/mundara/profile?section=offers'
    assert key in web(page)[1]
    assert save('offers', selected_offer_ids=key, offer_portfolio='My own proposal') == 303
    assert signal in web(page)[1]
    assert resolve_commercial_mission(actor[3]).selected_offer_ids == (key,)
    assert save('offers', offer_portfolio='My own proposal') == 303
    assert not resolve_commercial_mission(actor[3]).selected_offer_ids
    assert key in suppliers.available(slug)


def test_source_correction_and_withdrawal(web):
    data = json.loads(evidence._RELEASE_REVISIONS.read_text())
    def change(slug, key, status):
        revision = next(r['revision'] for r in evidence.published_evidence(slug) if r['id'] == key)
        next(r for r in data['revisions'] if r['sha256'] == revision)['lifecycle'] = status
        atomic_write_json(lifecycle_path(), data)
    def r1_available(slug):
        return {key for key, item in suppliers.available(slug).items() if not item.sources[0].startswith('r2-')}

    path = TECH+'/ibm'
    assert 'Curve' in web(path)[1]
    change('lloyds','lloyds-q326-curve','corrected')
    assert 'Curve' not in web(path)[1]
    assert len(r1_available('ibm')) == 3
    change('ibm','r1-aws','withdrawn')
    assert len(r1_available('ibm')) == 1
    assert 'Bedrock' not in web(path)[1]
    assert len(r1_available('sopra-steria')) == 5


def test_reviewed_commission_stays_in_employer_scope(web, actor):
    from cios.applications.flora import offers
    from cios.applications.flora.commercial_mission import save_employer_context
    headers = actor[3]
    save_employer_context(headers, {'organisation': 'Synthetic employer'})
    employer = offers.bind_employer(['synthetic-human'], ['synthetic-human'], 'OWNER-REVIEW', headers=headers)
    offers.select_employer(employer['id'], headers=headers)
    subject = dict(enterprise='ibm', perspective='inside')
    path = '/mundara/workspace/research'
    assert web(path+'/submit', dict(subject, question='Private question', uncertainty='Contract term'))[0] == 303
    body = web('/mundara/twins')[1]
    assert 'Awaiting review (1)' in body and 'Private question' not in body
    assert 'Private question' not in web(path+'?enterprise=sopra-steria&perspective=inside')[1]
