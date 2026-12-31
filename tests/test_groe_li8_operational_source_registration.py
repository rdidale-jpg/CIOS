"""Actual isolated signed owner path; no production Source policy or data."""
from copy import deepcopy
from datetime import datetime, timedelta, timezone
from hashlib import sha256
import json
from urllib.parse import urlsplit

import pytest

from cios.applications.flora import integration_attestation as att, integration_control as control
from cios.applications.flora.research_intelligence import source_registration as registration, source_import, source_lifecycle
from cios.applications.flora.storage import atomic_write_json
from tests.test_groe_li6_keyless import keyless, bundle, isolated, authority, provider
from tests.test_groe_li6_control import action, raw, snapshot, get
from tests.test_groe_li8_factory_owner import structured_packet

pytestmark=pytest.mark.real_security_boundary

SECTORS=('banking','aviation','government','energy','technology','telecommunications')


def setup_policy(monkeypatch, keyless, sector, *, cap=10, denied=False):
    original,token,record=keyless
    # No real network or data: new exact public-shaped locators, independently
    # verified by the synthetic reviewer in the existing packet builder.
    record['url']=f'https://example.com/{sector}/reports/annual.json'
    packet=structured_packet(original,record,token,'employees',f'{sector}-standing-first',offer=True)
    url=packet['review']['dependencies'][0]['url']
    prefix=url.rsplit('/',1)[0]+'/'
    stamp=lambda d:(datetime.now(timezone.utc)+timedelta(days=d)).isoformat().replace('+00:00','Z')
    category=dict(category_id=sector+'-fixture-series',publisher='Synthetic publisher',document_category='issuer_results',
                  prefixes=[prefix],lanes=['structured'],lawful_acquisition_reference='fixture-lawful',
                  cumulative_review_reference='fixture-cumulative',terms_review_reference='fixture-terms',
                  purpose_approval='minimal_public_facts_owner_private_staging_and_retention',exceptions=[],
                  max_revisions=10,max_atoms_per_revision=cap)
    policy=dict(schema='groe-standing-source-registration-v1',decision_state='approved',authority_reference='fixture-source-owner',
                reviewer_sha=att.configured().workflow_sha,valid_from=stamp(-1),valid_until=stamp(30),categories=[category])
    old={'schema_version':'1.0','revisions':[{"url":"https://example.com/legacy/report.json","sha256":"f"*64,"lifecycle":"current"}]}
    if denied:
        record['restrictions']=['denied']
        monkeypatch.setattr(source_import,'current_source_records',lambda domain:(record,) if domain=='banking' else ())
    else:
        monkeypatch.setattr(source_import,'current_source_records',lambda domain:())
    doc=deepcopy(old);doc[registration.POLICY]=policy
    atomic_write_json(source_lifecycle.lifecycle_path(),doc)
    monkeypatch.setenv(att.SOURCE_ENV,att.digest(policy))
    packet['attestation']=token(packet)
    return packet,token,policy,old


@pytest.mark.parametrize('sector',SECTORS)
def test_six_source_categories_real_signed_owner_path(monkeypatch,isolated,bundle,keyless,sector):
    packet,token,policy,old=setup_policy(monkeypatch,keyless,sector)
    prior=snapshot();public=source_lifecycle.current_revisions()
    pair=packet['review']['dependencies'][0];pair=(pair['url'],pair['sha256'])
    assert control.submit(raw(packet))['status']=='awaiting_owner_activation'
    assert snapshot()[:-1]==prior[:-1] and pair not in source_lifecycle.current_revisions()
    assert source_lifecycle.current_revisions()==public
    assert pair in source_lifecycle.integration_current_revisions()
    doc=json.loads(source_lifecycle.lifecycle_path().read_text())
    assert doc['revisions'][:1]==old['revisions']
    assert doc['revisions'][1][registration.REGISTRATION]['previously_current'] is False
    assert len(doc['revisions'][1][registration.REGISTRATION]['groups'])==1
    # First proof and exact replay use the actual existing protected owner.
    action(isolated,bundle,'activate')
    packet['offer']=None;packet['attestation']=token(packet)
    assert control.submit(raw(packet))=={'status':'promoted','promoted_groups':1,'canonical_mutations':2}
    after=snapshot();before_source=source_lifecycle.lifecycle_path().read_bytes()
    assert control.submit(raw(packet))['status']=='replayed'
    assert snapshot()==after and source_lifecycle.lifecycle_path().read_bytes()==before_source
    assert source_lifecycle.current_revisions()==public
    # Independent Source-owner withdrawal suppresses automatic-only revision,
    # never reactivates or rewrites the existing private canonical record.
    doc[registration.POLICY]['decision_state']='revoked'
    atomic_write_json(source_lifecycle.lifecycle_path(),doc)
    assert pair not in source_lifecycle.integration_current_revisions()
    assert source_lifecycle.current_revisions()==public
    assert control.submit(raw(packet))['status']=='hold_or_denied'


@pytest.mark.parametrize('fault',['not_approved','wrong_pin','wrong_prefix','revoked','withdrawn','negative_owner','invalid_offer','wrong_scope','tampered_signature','second_dependency'])
def test_fail_closed_no_source_or_canonical_write(monkeypatch,isolated,bundle,keyless,fault):
    packet,token,policy,_=setup_policy(monkeypatch,keyless,'banking',denied=fault=='negative_owner')
    path=source_lifecycle.lifecycle_path();doc=json.loads(path.read_text())
    if fault=='not_approved':doc.pop(registration.POLICY)
    elif fault=='wrong_pin':monkeypatch.setenv(att.SOURCE_ENV,'e'*64)
    elif fault=='wrong_prefix':doc[registration.POLICY]['categories'][0]['prefixes']=['https://example.com/other/']
    elif fault=='revoked':doc[registration.POLICY]['decision_state']='revoked'
    elif fault=='withdrawn':doc['revisions'].append(packet['review']['dependencies'][0]|{'lifecycle':'withdrawn'})
    elif fault=='invalid_offer':packet['offer']['max_atoms']=1000
    elif fault=='wrong_scope':
        for row in (packet['offer'],packet['queue']['groups'][0],packet['review']):row['scope']['owner_id']='unknown-owner'
    elif fault=='second_dependency':packet['review']['dependencies'].append({'url':'https://example.com/unapproved/report.json','sha256':'a'*64})
    atomic_write_json(path,doc)
    if fault not in ('wrong_pin','not_approved'):monkeypatch.setenv(att.SOURCE_ENV,att.digest(doc[registration.POLICY]))
    packet['attestation']='not-a-token' if fault=='tampered_signature' else token(packet)
    before=path.read_bytes();state=snapshot()
    assert control.submit(raw(packet))['status']=='hold_or_denied'
    assert path.read_bytes()==before and snapshot()==state and get(isolated,bundle) is None


def test_portfolio_owner_approval_first_proof_and_replay_enable_recurring(monkeypatch,isolated,bundle,keyless):
    from cios.applications.flora.mundara_users import owner
    from cios.applications.flora.security_store import COOKIE
    from tests.test_groe_li5_automatic_promotion import login
    packet,token,_,_=setup_policy(monkeypatch,keyless,'banking')
    assert control.submit(raw(packet))['status']=='awaiting_owner_activation'
    session,csrf=login(isolated[0]);headers={'Cookie':COOKIE+'='+session}
    actor=owner(headers)
    with isolated[0].transaction() as db:
        eligible=control._portfolio_candidates(db,actor,headers)
        assert len(eligible)==1
        plan=control._portfolio_digest(actor,eligible)
    before=snapshot()
    with pytest.raises(PermissionError):control.owner_activate_portfolio(headers,csrf,'0'*64)
    assert get(isolated,bundle)['state']=='pending' and snapshot()==before
    assert control.owner_activate_portfolio(headers,csrf,plan)=={'activated_policies':1,'canonical_mutations':0}
    assert get(isolated,bundle)['state']=='proof' and snapshot()==before
    with pytest.raises(PermissionError):control.owner_activate_portfolio(headers,csrf,plan)
    packet['offer']=None;packet['attestation']=token(packet)
    assert control.submit(raw(packet))['status']=='promoted'
    assert get(isolated,bundle)['state']=='proof'
    assert control.submit(raw(packet))['status']=='replayed'
    rec=get(isolated,bundle)
    assert rec['state']=='recurring' and rec['cadence_hours']==1
    action(isolated,bundle,'revoke')
    assert get(isolated,bundle)['state']=='revoked'
    assert control.submit(raw(packet))['status']=='hold_or_denied'


def test_atomic_portfolio_two_disjoint_lanes_preserve_exact_axes(monkeypatch,isolated,bundle,keyless):
    from cios.applications.flora.mundara_users import owner
    from cios.applications.flora.security_store import COOKIE
    from cios.applications.flora.memory import structured_facts as vocab
    from tests.test_groe_li5_automatic_promotion import login
    from tests.test_groe_li8_factory_owner import structured_authority
    original,token,monetary=keyless
    original['review']['fact_lane']='monetary'
    original['offer'].update(policy_version=vocab.POLICY,fact_lane='monetary',max_groups_per_cycle=5)
    original['attestation']=token(original)
    assert control.submit(raw(original))['status']=='awaiting_owner_activation'
    second=deepcopy(original);record=deepcopy(monetary)
    record['url']=record['url'].rsplit('/',1)[0]+'/second-factual-report.pdf'
    record['retrieval_url']=record['url'];record['document_identity']['url']=record['url']
    second['review']['policy_id']='portfolio-structured';second['offer']['policy_id']='portfolio-structured'
    structured_authority(record)
    packet=structured_packet(second,record,token,'employees','portfolio-structured-group',offer=True)
    monkeypatch.setattr(source_import,'current_source_records',lambda domain:(monetary,record) if domain=='banking' else ())
    assert control.submit(raw(packet))['status']=='awaiting_owner_activation'
    session,csrf=login(isolated[0]);headers={'Cookie':COOKIE+'='+session};actor=owner(headers)
    with isolated[0].transaction() as db:
        eligible=control._portfolio_candidates(db,actor,headers);assert len(eligible)==2
        plan=control._portfolio_digest(actor,eligible)
    assert control.owner_activate_portfolio(headers,csrf,plan)=={'activated_policies':2,'canonical_mutations':0}
    for p in (original,packet):
        p['offer']=None;p['attestation']=token(p)
        assert control.submit(raw(p))['status']=='promoted'
        assert control.submit(raw(p))['status']=='replayed'
    with isolated[0].transaction() as db:
        for policy,unit in ((bundle[-1],'GBP'),('portfolio-structured','people')):
            rec=control._get(db,policy)
            assert rec['state']=='recurring' and rec['portfolio_approval']==plan
            assert all(axis[-1]==unit for axis in json.loads(control._policy(db,policy)['allowed_axes']))


def test_portfolio_native_owner_route_requires_exact_authenticated_form(monkeypatch,isolated,bundle,keyless):
    from contextlib import closing
    from http.client import HTTPConnection
    from http.server import ThreadingHTTPServer
    from threading import Thread
    from urllib.parse import urlencode
    from cios.applications.flora.web.app import FloraWebHandler
    from cios.applications.flora.security_web import CSRF_COOKIE
    from cios.applications.flora.security_store import COOKIE
    from cios.applications.flora.mundara_users import owner
    from tests.test_groe_li5_automatic_promotion import login
    monkeypatch.setenv('FLORA_PUBLIC_ORIGIN','https://groe.test')
    packet,token,_,_=setup_policy(monkeypatch,keyless,'banking')
    assert control.submit(raw(packet))['status']=='awaiting_owner_activation'
    session,csrf=login(isolated[0])
    human={'Cookie':f'{COOKIE}={session}; {CSRF_COOKIE}={csrf}'}
    with isolated[0].transaction() as db:
        actor=owner(human)
        plan=control._portfolio_digest(actor,control._portfolio_candidates(db,actor,human))
    before=snapshot()
    native=control.PATH+'/activate-portfolio'
    formheaders=human|{'Content-Type':'application/x-www-form-urlencoded','Origin':'https://groe.test'}
    fields={'csrf':csrf,'plan':plan}
    with ThreadingHTTPServer(('127.0.0.1',0),FloraWebHandler) as server:
        thread=Thread(target=server.serve_forever,daemon=True); thread.start()
        def req(method,path,body=None,headers=None):
            with closing(HTTPConnection('127.0.0.1',server.server_port,timeout=20)) as conn:
                conn.request(method,path,body=body,headers=headers or {})
                response=conn.getresponse()
                return response.status,response.read()
        try:
            assert req('POST',native,urlencode(fields),{'Content-Type':'application/x-www-form-urlencoded'})[0]==403
            assert req('POST',native,urlencode(fields|{'csrf':'invalid'}),formheaders)[0]==403
            assert req('POST',native,urlencode(fields|{'plan':'0'*64}),formheaders)[0]==403
            assert req('POST',native,urlencode(fields|{'scope':'forged'}),formheaders)[0]==403
            assert req('POST',native,urlencode(fields),formheaders|{'Origin':'https://other.test'})[0]==403
            assert get(isolated,bundle)['state']=='pending' and snapshot()==before
            status,body=req('GET',control.PATH,headers=human)
            assert status==200 and native.encode() in body and plan.encode() in body
            assert req('POST',native,urlencode(fields),formheaders)[0] in (302,303)
            assert get(isolated,bundle)['state']=='proof' and snapshot()==before
        finally:
            server.shutdown();thread.join()
