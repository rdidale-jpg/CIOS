"""Native owner activation plus signed machine submission with real isolated stores."""
import base64
from copy import deepcopy
from datetime import datetime,timedelta,timezone
from hashlib import sha256
import json

import pytest
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.serialization import Encoding,PublicFormat
from cios.applications.flora import integration_control as control, integration_delivery as delivery, integration_policy_operator as op
from cios.applications.flora.blueprint_import import automatic_promotion as auto
from cios.applications.flora.security_store import COOKIE
from cios.applications.flora.memory.repository import EnterpriseModelRepository
from tests.test_groe_li5_automatic_promotion import isolated,authority,provider,OWNER,WORKSPACE,ENTERPRISE,snapshot,login
from tests.test_groe_li5_policy_operator import manifest
from tests.test_groe_li6_delivery import timestamps
from tools.research.tpc002_fixture import archive

pytestmark=pytest.mark.real_security_boundary


def sign(payload,key):
    return dict(payload=payload,signature=base64.b64encode(key.sign(delivery.canonical_bytes(payload))).decode())


def raw(packet):
    return delivery.canonical_bytes(packet)


@pytest.fixture
def bundle(isolated,monkeypatch):
    _,_,e,o,*_=isolated
    keys={r:Ed25519PrivateKey.generate() for r in ('review','source')}
    packet={}
    for role,env in [('review',delivery.REVIEW_PIN_ENV),('source',delivery.SOURCE_PIN_ENV)]:
        k=keys[role].public_key().public_bytes(Encoding.Raw,PublicFormat.Raw)
        monkeypatch.setenv(env,sha256(k).hexdigest())
        packet[role+'_pub']=base64.b64encode(k).decode()
    # Native transport must work without the offline paths or bearer files.
    monkeypatch.delenv(delivery.INBOX_ENV,raising=False)
    monkeypatch.delenv(delivery.CREDENTIAL_ENV,raising=False)
    m=manifest(isolated)
    content=archive(ENTERPRISE,[{'external_id':e['evidence_id'],'record_class':'evidence','truth_class':'evidence_backed','payload':e},
        {'external_id':o['observation_id'],'record_class':'observation','truth_class':'observed','payload':o}],'1.0.10')
    lineage=e['dot_lineage'];scope=dict(owner_id=OWNER,workspace_id=WORKSPACE,enterprise_id=ENTERPRISE)
    binding=dict(checkpoint=lineage['dot_checkpoint'],group_id=lineage['dot_group_id'],
        group_sha256=lineage['dot_group_sha256'],archive_sha256=sha256(content).hexdigest(),scope=scope,
        dependencies=[dict(url=e['source_url'],sha256=lineage['source_revision'])],claim_fingerprints=[auto._hash(e)])
    def base(role,kind):
        return dict(schema=delivery.SCHEMA,issuer_role=role,kind=kind,**timestamps())
    review=base('review','reviewed_group')|binding|dict(repository=delivery.REPO,repository_id=delivery.REPO_ID,
        research_pr=delivery.RESEARCH_PR,research_blob='b'*40,
        research_path='docs/research/mundara-dot-pilot-20261227/'+lineage['dot_file'],complete_group=True,
        review_reference='synthetic-independent-review',policy_id=m['policy_id'])
    def source(purpose,uses):
        return base('source','effective_source_operation')|binding|dict(purpose=purpose,audience=delivery.AUDIENCE,
            retained_form=delivery.RETAINED_FORM,complete_group=True,authority_reference='synthetic-existing-source-owner',
            decisions=[binding['dependencies'][0]|dict(category_id='synthetic-issuer-series',
                category_decision_revision='c'*64,permitted_uses=sorted(uses),
                lawful_acquisition_reference='synthetic-lawful-acquisition',
                cumulative_review_reference='synthetic-cumulative-review',exceptions=[])])
    offer=base('review','standing_policy_offer')|dict(policy_id=m['policy_id'],scope=scope,allowed_axes=m['allowed_axes'],
        max_atoms=m['max_atoms'],valid_until=(datetime.now(timezone.utc)+timedelta(days=3)).isoformat().replace('+00:00','Z'),
        complete_group_sha256=binding['group_sha256'],archive_sha256=binding['archive_sha256'],review_reference=review['review_reference'],
        repository=delivery.REPO,repository_id=delivery.REPO_ID,research_pr=delivery.RESEARCH_PR)
    queue=base('review','bounded_cycle')|{'groups':[dict(checkpoint=binding['checkpoint'],group_id=binding['group_id'],
        scope=scope,policy_id=m['policy_id'],priority=1)]}
    packet.update(archive=base64.b64encode(content).decode(),offer=sign(offer,keys['review']),review=sign(review,keys['review']),
                  staging=sign(source(delivery.STAGE_PURPOSE,delivery.STAGE_USES),keys['source']),
                  canonical=sign(source(delivery.CANONICAL_PURPOSE,delivery.CANONICAL_USES),keys['source']),queue=sign(queue,keys['review']))
    return packet,keys,m['policy_id']


def get(isolated,bundle):
    with isolated[0].transaction() as db:
        return control._get(db,bundle[-1])


def action(isolated,bundle,action,*,cadence=None,headers=None,csrf=None,wrong_plan=False):
    if headers is None:
        token,csrf=login(isolated[0]);headers={'Cookie':COOKIE+'='+token}
    record=get(isolated,bundle)
    control.owner_action(headers,csrf,action,bundle[-1],
                         '0'*64 if wrong_plan else record['proposal']['plan_digest'],cadence)


def test_owner_controls_real_promotion_replay_and_revoke(isolated,bundle):
    packet,keys,policy=bundle; before=snapshot()
    # Proposal transport is not authorisation. No policy or canonical write.
    assert control.submit(raw(packet))['status']=='awaiting_owner_activation'
    assert control.submit(raw(packet))['status']=='awaiting_owner_activation'
    with isolated[0].transaction() as db: assert op._tables(db)=='absent'
    assert snapshot()==before
    with pytest.raises(PermissionError):
        action(isolated,bundle,'activate',wrong_plan=True)
    with pytest.raises(PermissionError):
        action(isolated,bundle,'activate',headers={},csrf='forged')
    with pytest.raises(PermissionError):
        token,csrf=login(isolated[0]); action(isolated,bundle,'activate',headers={'Cookie':COOKIE+'='+token},csrf='forged')
    assert 'Approve this exact policy' in control.render(isolated[-1])
    assert get(isolated,bundle)['state']=='pending'
    action(isolated,bundle,'activate')
    assert get(isolated,bundle)['state']=='proof'
    assert snapshot()==before
    with pytest.raises(PermissionError): action(isolated,bundle,'recurring',cadence=1)
    packet=deepcopy(packet);packet['offer']=None
    assert control.submit(raw(packet))=={'status':'promoted','promoted_groups':1,'canonical_mutations':2}
    model=EnterpriseModelRepository().get(ENTERPRISE)
    assert isolated[2]['affected_attribute'] in model.attributes and isolated[4]['affected_attribute'] in model.attributes
    after=snapshot()
    assert control.submit(raw(packet))['status']=='replayed'
    assert snapshot()==after and get(isolated,bundle)['state']=='proved'
    action(isolated,bundle,'recurring',cadence=1)
    assert get(isolated,bundle)['state']=='recurring'
    assert control.submit(raw(packet))['status']=='hold_or_denied' # cadence
    action(isolated,bundle,'pause')
    assert get(isolated,bundle)['state']=='paused'
    assert control.submit(raw(packet))['status']=='hold_or_denied'
    action(isolated,bundle,'resume')
    assert get(isolated,bundle)['state']=='recurring'
    action(isolated,bundle,'revoke')
    assert control.submit(raw(packet))['status']=='hold_or_denied'
    assert snapshot()==after and get(isolated,bundle)['state']=='revoked'
    with pytest.raises(PermissionError): action(isolated,bundle,'resume')
    with isolated[0].transaction() as db:
        assert db.execute("SELECT count(*) FROM audit WHERE event='standing_factual_admission'").fetchone()[0]==1
        assert db.execute('SELECT active FROM integration_promotion_policies WHERE policy_id=?',(policy,)).fetchone()[0]==0


@pytest.mark.parametrize('fault',['missing_source','wrong_signature','wrong_scope','wrong_category','wrong_queue','oversized','no_pins','missing_offer','conflicting_revision'])
def test_untrusted_offer_fails_closed(isolated,bundle,monkeypatch,fault):
    p,keys,_=bundle; p=deepcopy(p);before=snapshot()
    if fault=='missing_source': p['canonical']=None
    elif fault=='wrong_signature': p['review']['signature']=p['canonical']['signature']
    elif fault=='wrong_scope': p['offer']['payload']['scope']['owner_id']='other-owner';p['offer']=sign(p['offer']['payload'],keys['review'])
    elif fault=='wrong_category': p['canonical']['payload']['decisions'][0]['exceptions']=['source-held'];p['canonical']=sign(p['canonical']['payload'],keys['source'])
    elif fault=='wrong_queue': p['queue']['payload']['groups'][0]['priority']=0;p['queue']=sign(p['queue']['payload'],keys['review'])
    elif fault=='oversized': p['archive']='A'*(control.MAX_BODY+1)
    elif fault=='no_pins': monkeypatch.delenv(delivery.SOURCE_PIN_ENV)
    elif fault=='missing_offer': p['offer']=None
    elif fault=='conflicting_revision':
        from cios.applications.flora.research_intelligence.source_lifecycle import lifecycle_path
        from cios.applications.flora.storage import atomic_write_json
        v=json.loads(lifecycle_path().read_text());v['revisions'].append(v['revisions'][-1]|{'sha256':'f'*64})
        atomic_write_json(lifecycle_path(),v);before=snapshot()
    assert control.submit(raw(p))['status']=='hold_or_denied'
    assert get(isolated,bundle) is None and snapshot()==before


def test_native_scope_cannot_expand_or_change_source_category_after_approval(isolated,bundle):
    packet,keys,_=bundle; before=snapshot()
    assert control.submit(raw(packet))['status']=='awaiting_owner_activation'
    action(isolated,bundle,'activate')
    packet=deepcopy(packet);packet['offer']=None
    packet['canonical']['payload']['decisions'][0]['category_decision_revision']='e'*64
    packet['canonical']=sign(packet['canonical']['payload'],keys['source'])
    assert control.submit(raw(packet))['status']=='hold_or_denied'
    assert snapshot()==before


def test_real_http_machine_channel_and_owner_csrf(isolated,bundle,monkeypatch):
    from contextlib import closing
    from http.client import HTTPConnection
    from http.server import ThreadingHTTPServer
    from threading import Thread
    from urllib.parse import urlencode
    from cios.applications.flora.web.app import FloraWebHandler
    from cios.applications.flora.security_web import CSRF_COOKIE
    monkeypatch.setenv('FLORA_PUBLIC_ORIGIN','https://groe.test')
    packet,_,policy=bundle
    token,csrf=login(isolated[0])
    human={'Cookie':f'{COOKIE}={token}; {CSRF_COOKIE}={csrf}'}
    jsonheaders={'Content-Type':'application/json'}
    before=snapshot()
    with ThreadingHTTPServer(('127.0.0.1',0),FloraWebHandler) as server:
        thread=Thread(target=server.serve_forever,daemon=True); thread.start()
        def req(method,path,body=None,headers=None):
            with closing(HTTPConnection('127.0.0.1',server.server_port,timeout=20)) as conn:
                conn.request(method,path,body=body,headers=headers or {})
                r=conn.getresponse();return r.status,r.read()
        try:
            assert req('GET',control.PATH)[0]==403
            assert req('GET',control.SUBMIT)[0]==403
            assert req('POST',control.SUBMIT+'?ignored=1',raw(packet),jsonheaders)[0]==403
            assert req('POST',control.SUBMIT,raw(packet),jsonheaders|human)[0]==403
            assert req('POST',control.SUBMIT,raw(packet),jsonheaders|{'Origin':'https://groe.test'})[0]==403
            status,data=req('POST',control.SUBMIT,raw(packet),jsonheaders)
            assert status==200 and json.loads(data)['status']=='awaiting_owner_activation'
            assert snapshot()==before
            status,data=req('GET',control.PATH,headers=human)
            assert status==200 and b'Intelligence Integration Control Centre' in data and b'Approve this exact policy' in data
            rec=get(isolated,bundle)
            fields=dict(csrf=csrf,policy=policy,plan=rec['proposal']['plan_digest'])
            formheaders=human|{'Content-Type':'application/x-www-form-urlencoded','Origin':'https://groe.test'}
            assert req('POST',control.PATH+'/activate',urlencode(fields|{'csrf':'invalid'}),formheaders)[0]==403
            assert req('POST',control.PATH+'/activate',urlencode(fields),formheaders)[0] in (302,303)
            packet=deepcopy(packet);packet['offer']=None
            status,data=req('POST',control.SUBMIT,raw(packet),jsonheaders)
            assert status==200 and json.loads(data)=={'status':'promoted','promoted_groups':1,'canonical_mutations':2}
            assert OWNER.encode() not in data and WORKSPACE.encode() not in data and ENTERPRISE.encode() not in data
            status,data=req('POST',control.SUBMIT,raw(packet),jsonheaders)
            assert status==200 and json.loads(data)['status']=='replayed'
        finally:
            server.shutdown();thread.join()
