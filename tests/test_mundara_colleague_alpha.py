"""Colleague acceptance with real local authority and an isolated email provider."""
import time

import pytest

from cios.applications.flora import security_store as ss, supabase_identity as identity
from cios.applications.flora.security_web import CSRF_COOKIE
from tests.test_flora_auth2_655 import EMAIL, SUBJECT, bind, jwt, login, provider
from tests.test_flora_security_repair_01b import PASSWORD, authority
from tests.test_flora_sales_pipeline import web

pytestmark = pytest.mark.real_security_boundary


@pytest.fixture
def actor(authority, provider):
    store = authority[0]
    with store.transaction() as db:
        db.execute('UPDATE memberships SET enterprises=?', (ss.canonical(['BK-ENT-001']),))
    bind(store)
    token, csrf = login(store)
    return store, token, csrf, {'Cookie': f'{ss.COOKIE}={token}; {CSRF_COOKIE}={csrf}'}


def test_owner_invites_and_two_colleagues_stay_isolated(web, actor, provider, monkeypatch):
    store = actor[0]
    default = identity.Provider.request
    users = {}
    links = {}
    sessions = {}
    subjects = iter(('00000000-0000-4000-8000-000000000033',
                     '00000000-0000-4000-8000-000000000034'))
    origin = '/mundara/manage-users'
    revoked_subject = None

    def remote(self, method, path, *, token='', body=None):
        if path.startswith('/invite?'):
            subject = next(subjects)
            users[body['email']] = {'id': subject, 'password': None}
            links['invite-' + subject] = subject
            return {'id': subject}
        if path == '/verify':
            subject = links.pop(body['token_hash'], None)
            if not subject:
                raise PermissionError('Expired or replayed invitation')
            access = jwt(dict(provider['claims'], sub=subject, exp=int(time.time())+3600))
            sessions[access] = subject
            return {'access_token': access}
        if path == '/user' and token in sessions:
            subject = sessions[token]
            if method == 'PUT':
                assert subject != revoked_subject
                next(row for row in users.values() if row['id'] == subject)['password'] = body['password']
            return {'id': subject, 'is_anonymous': False, 'email_confirmed_at': '2026-12-13'}
        if path.startswith('/token') and body['email'] in users:
            row = users[body['email']]
            if row['password'] != body['password']:
                raise PermissionError('Password unavailable')
            access = jwt(dict(provider['claims'], sub=row['id'], exp=int(time.time())+3600))
            sessions[access] = row['id']
            return {'access_token': access}
        return default(self, method, path, token=token, body=body)

    monkeypatch.setattr(identity.Provider, 'request', remote)
    assert web('/auth/register', authenticated=False)[0] == 200
    assert web(origin, authenticated=False)[0] == 403
    assert web(origin+'/invite', {'email': 'colleague-a@example.invalid', 'enterprise': 'BK-ENT-001'})[0] == 403
    monkeypatch.setenv('FLORA_MUNDARA_COLLEAGUE_INVITES', '1')
    monkeypatch.setenv('FLORA_SUPABASE_INVITE_KEY', 'sb_secret_'+'x'*32)
    assert web(origin+'/invite', {'email': 'colleague-a@example.invalid', 'enterprise': 'AV-ENT-001'})[0] == 403
    colleagues = []
    for email in ('colleague-a@example.invalid', 'colleague-b@example.invalid'):
        assert web(origin+'/invite', {'email': email, 'enterprise': 'BK-ENT-001'})[0] == 303
        subject = users[email]['id']
        with store.transaction() as db:
            user = identity.read_binding(db, identity.Provider.configured(), subject)
        before, csrf = store.preauth()
        with pytest.raises(PermissionError):
            store.set_provider_password('expired-invite-hash', 'invite', PASSWORD, before, csrf)
        before, csrf = store.preauth()
        store.set_provider_password('invite-'+subject, 'invite', PASSWORD, before, csrf)
        before, csrf = store.preauth()
        with pytest.raises(PermissionError):
            store.set_provider_password('invite-'+subject, 'invite', PASSWORD, before, csrf)
        pre, csrf = store.preauth()
        token, csrf = store.login(email, PASSWORD, pre, csrf)
        workspace, = store.choices(token)
        with pytest.raises(PermissionError):
            store.select(token, csrf, 'synthetic-workspace')
        token, csrf = store.select(token, csrf, workspace)
        colleagues.append((user, workspace, token, csrf, subject))
        assert 'cios_owner' not in store.resolve(token).roles

    assert colleagues[0][1] != colleagues[1][1]
    assert web(origin)[1].count('Registered') == 2
    user, workspace, token, csrf, subject = colleagues[0]
    from cios.applications.flora import mundara_storyboard, sales_pipeline
    owner_headers = actor[3].copy()
    actor[3]['Cookie'] = f'{ss.COOKIE}={token}; {CSRF_COOKIE}={csrf}'
    try:
        assert web(origin)[0] == 403
        assert web('/mundara/profile')[0] == 200
        assert 'About me' in web('/mundara/profile')[1]
        assert 'My Opportunities' in web('/mundara/uk')[1]
        values = dict(csrf=csrf, executive_role='Sales Director', organisation='Isolated colleague',
                      offer_portfolio='Cloud', capabilities='Migration', industries='Banking',
                      enterprises='Lloyds', geography='UK', interests='Investment', preferred_landing='explore')
        assert web('/mundara/profile/save', values)[0] == 303
        assert 'value="Investment"' in web('/mundara/profile?section=display')[1]
        from cios.applications.flora.mundara_profile import landing
        assert landing(actor[3]) == '/mundara/profile?section=about'
        values['interests'] = 'Payments'
        assert web('/mundara/profile/save', values)[0] == 303
        assert 'value="Payments"' in web('/mundara/profile?section=display')[1]
        status, _, pursuit = web('/mundara/workspace/growth/accept', dict(csrf=csrf, intake='personal',
            enterprise='lloyds', title='Isolated colleague pursuit', question='What should we investigate?',
            reference='Private test reference'))
        assert status == 303
        record = sales_pipeline.get_opportunity(pursuit.rsplit('/', 1)[1], actor[3])
        storyboard = mundara_storyboard.url(record['id'])
        values = {key+'_'+field: '' for key, *_ in mundara_storyboard.SECTIONS for field in mundara_storyboard.FIELDS}
        values.update(version=str(record['version']), outcomes_content='Private colleague draft', csrf=csrf)
        assert web(storyboard+'/save', values)[0] == 303
        assert 'Private colleague draft' in web(storyboard)[1]
        _, _, other, other_csrf, _ = colleagues[1]
        actor[3]['Cookie'] = f'{ss.COOKIE}={other}; {CSRF_COOKIE}={other_csrf}'
        denied, body, _ = web(storyboard)
        assert denied in {403, 404} and 'Private colleague draft' not in body
    finally:
        actor[3].update(owner_headers)

    revoked_subject = subject
    assert web(origin+'/revoke', {'colleague': user})[0] == 303
    assert 'Revoked' in web(origin)[1]
    with pytest.raises(PermissionError):
        store.resolve(token)
    links['revoked-'+subject] = subject
    pre, pre_csrf = store.preauth()
    with pytest.raises(PermissionError):
        store.set_provider_password('revoked-'+subject, 'invite', PASSWORD, pre, pre_csrf)
    assert store.resolve(colleagues[1][2]).workspace == colleagues[1][1]
    assert web('/mundara/uk', authenticated=False)[0] == 200


def test_guided_profile_saves_sections_and_preserves_landing(web, actor):
    from cios.applications.flora.mundara_profile import LANDINGS, landing
    from cios.applications.flora.commercial_mission import resolve_commercial_mission

    def save(section, intent='save', **values):
        current = resolve_commercial_mission(actor[3])
        version = str(current.version if current else 0)
        return web('/mundara/profile/save', dict(section=section, profile_version=version, intent=intent, **values))

    assert landing(actor[3]) == '/mundara/profile'
    about = dict(display_name_preference='Test sales user', primary_country='United Kingdom',
                 job_title='Director', work_profile='Sales leadership')
    assert save('about', 'later', **about)[2] == LANDINGS['growth']
    assert landing(actor[3]).endswith('section=about')
    assert 'Test sales user' in web('/mundara/profile')[1]
    assert save('about', **about)[2].endswith('section=organisation')
    assert save('organisation', employer='Declared supplier', organisation_reference='')[0] == 303
    assert save('offers', offer_portfolio='A personal proposition')[0] == 303
    assert save('display', industries='Aviation', technology_subindustries='', enterprises='easyJet',
                priority_accounts='easyJet', geography='United Kingdom', interests='Fleet',
                editorial_preferences='Investment')[0] == 303
    values = dict(commercial_objective='Build accounts', target_opportunity_value='GBP 1 million',
                  commercial_horizon='12 months', account_focus='Aviation', preferred_landing='growth')
    assert save('ambitions', **values)[2] == LANDINGS['growth']
    assert landing(actor[3]) == LANDINGS['growth']
    assert save('ambitions', **{**values, 'preferred_landing':'news'})[0] == 303
    assert landing(actor[3]) == LANDINGS['news']
    assert save('organisation', employer='Changed supplier', organisation_reference='')[0] == 403
    assert save('organisation', employer='Changed supplier', organisation_reference='', confirm_employer='yes')[0] == 303
    updated = resolve_commercial_mission(actor[3])
    assert updated.employer == 'Changed supplier'
    assert not updated.offer_portfolio and 'offers' not in updated.profile_sections
    assert updated.industries == ('Aviation',)
    assert 'Test sales user' not in web('/mundara/profile', authenticated=False)[1]
    assert web('/mundara/profile?section=unavailable')[0] in {403, 404}
