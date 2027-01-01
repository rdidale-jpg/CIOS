"""Exact signed scheduled inventory read on real isolated storage (not live)."""
from dataclasses import asdict,replace
from hashlib import sha256
import json
import time

import pytest
from cryptography.hazmat.primitives import hashes,serialization
from cryptography.hazmat.primitives.asymmetric import x25519
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cios.applications.flora import integration_inventory_receipt as inv
from cios.applications.flora import integration_workload_handshake as hs
from cios.applications.flora import integration_workload_identity as wi
from cios.applications.flora import integration_attestation as att
from cios.applications.flora import integration_operator_commission as op
from cios.applications.flora.blueprint_import.registry import BlueprintPackageRegistry
from cios.applications.flora.blueprint_import.lifecycle import ImportLifecycleService
from cios.applications.flora.enterprise_canvas.access import EnterpriseCanvasAccessRepository
from tests.test_groe_li9_operator_commission import setup, isolated, bundle, keyless, authority, provider
from tests.test_groe_li8_identity_proof import identity

pytestmark=pytest.mark.real_security_boundary

@pytest.fixture
def configured(setup,identity,monkeypatch):
    store,*_=setup
    from cios.applications.flora import mundara_owner_commissioning as owner
    pkg=BlueprintPackageRegistry().list()[0]
    BlueprintPackageRegistry().update_inspection(pkg.package_ref,{'primary_subject_name':'UK Commercial Aviation',
        'primary_subject_id':'isolated-public-aviation','governed_scope':'Isolated scope, not production'})
    monkeypatch.delenv(op.ARM,raising=False);monkeypatch.delenv(op.PIN,raising=False)
    monkeypatch.setenv(att.SCHEDULE_ENV,'disabled')
    _,token,keys,now=identity
    ctx=wi.ScheduledConfigurationContext(inv.REVIEWER,'b'*40,'12345','1')
    recipient=x25519.X25519PrivateKey.generate()
    plan={'schema':inv.SCHEMA,'commit':ctx.main_sha,'service':owner.SERVICE,
        'approval':'isolated-owner-review','expires':int(time.time())+3600,'reviewer_sha':inv.REVIEWER,
        'recipient_key':recipient.public_key().public_bytes(serialization.Encoding.Raw,serialization.PublicFormat.Raw).hex()}
    def arm(plan=plan):
        raw=json.dumps(plan);monkeypatch.setenv(inv.ARM,raw);monkeypatch.setenv(inv.PIN,sha256(raw.encode()).hexdigest())
    arm()
    def packet(**changes):
        fields={'aud':ctx.audience(),'event_name':'schedule','job_workflow_ref':att.WORKFLOW+'@'+ctx.reviewer_sha,
                'job_workflow_sha':ctx.reviewer_sha}
        return att.canonical({'purpose':'portfolio_configuration','context':asdict(ctx),'token':token(**(fields|changes))})
    def submit(**changes):
        return hs.handshake(packet(**changes),deployed_sha=ctx.main_sha,keys=keys,now=now)
    return store,pkg,plan,arm,submit,recipient

def decode(line,recipient):
    receipt=json.loads(line)
    aad=att.canonical({k:receipt[k] for k in ('schema','commit','manifest_sha256','run_id','run_attempt')})
    shared=recipient.exchange(x25519.X25519PublicKey.from_public_bytes(bytes.fromhex(receipt['ephemeral'])))
    key=HKDF(algorithm=hashes.SHA256(),length=32,salt=None,info=aad).derive(shared)
    body=AESGCM(key).decrypt(bytes.fromhex(receipt['nonce']),bytes.fromhex(receipt['ciphertext']),aad)
    return json.loads(body)

def snapshot_files(store):
    root=store.path.parent.parent
    return {p.relative_to(root).as_posix():sha256(p.read_bytes()).hexdigest()
            for p in root.rglob('*') if p.is_file()}

def test_real_signed_schedule_receipt_is_encrypted_and_read_only(configured,capsys,monkeypatch):
    store,pkg,plan,arm,submit,recipient=configured
    before=snapshot_files(store)
    # The private Source and promotion control path must not be consulted.
    monkeypatch.setattr(att,'configured',lambda:pytest.fail('production trust accessed'))
    monkeypatch.setattr(op,'_apply',lambda *a:pytest.fail('routing write'))
    assert submit()==hs.DENIED
    line=capsys.readouterr().out.splitlines()[-1]
    assert 'isolated-public-aviation' not in line and 'Isolated scope' not in line
    body=decode(line,recipient)
    assert body['canonical_mutations']==body['routing_mutations']==0
    assert body['owner_anchor_verified'] and body['matched']==1
    assert body['lanes']['aviation']['identity']=={'public_subject_id':'isolated-public-aviation','name':'UK Commercial Aviation',
        'scope':'Isolated scope, not production','type':'industry'}
    assert all(body['lanes'][s]=={'status':'not_matched'} for s in inv.LABELS if s!='aviation')
    assert snapshot_files(store)==before
    with pytest.raises(Exception):
        decode(line,x25519.X25519PrivateKey.generate())

@pytest.mark.parametrize('change',[{'event_name':'workflow_dispatch'},{'repository_id':'wrong'},
    {'sub':'repo:other/repo:ref:refs/heads/main'},{'job_workflow_sha':'a'*40},
    {'workflow_sha':'a'*40},{'aud':'invalid'},{'run_attempt':'2'},{'exp':1}])
def test_wrong_signed_identity_never_reads(configured,change,monkeypatch,capsys):
    *_,submit,_=configured
    monkeypatch.setattr(inv,'read_inventory',lambda *_:pytest.fail('unauthorised read'))
    assert submit(**change)==hs.DENIED
    assert 'groe_inventory_receipt' not in capsys.readouterr().out

@pytest.mark.parametrize('fault',['pin','expiry','recipient','release','reviewer','service','source_mode'])
def test_arm_is_independent_bounded_and_fail_closed(configured,fault,monkeypatch,capsys):
    store,pkg,plan,arm,submit,recipient=configured
    if fault=='pin':monkeypatch.setenv(inv.PIN,'0'*64)
    elif fault=='expiry':arm(plan|{'expires':int(time.time())-1})
    elif fault=='recipient':arm(plan|{'recipient_key':'0'*64})
    elif fault=='release':arm(plan|{'commit':'c'*40})
    elif fault=='reviewer':arm(plan|{'reviewer_sha':'c'*40})
    elif fault=='service':arm(plan|{'service':'other'})
    else:monkeypatch.setenv(att.SCHEDULE_ENV,'proposal')
    before=snapshot_files(store)
    assert submit()==hs.DENIED
    assert '"state":"encrypted"' not in capsys.readouterr().out
    assert snapshot_files(store)==before

@pytest.mark.parametrize('fault',['missing_owner_receipt','revoked','foreign_owner','noncurrent','ambiguous'])
def test_current_owner_acl_and_governed_identity_are_required(configured,fault,capsys):
    store,pkg,plan,arm,submit,recipient=configured
    from cios.applications.flora import mundara_owner_commissioning as owner,supabase_identity as si
    from tests.test_flora_auth2_655 import URL,SUBJECT
    if fault=='missing_owner_receipt':
        with store.transaction() as db:db.execute('DELETE FROM meta WHERE key=?',(owner.RECEIPT,))
    elif fault=='revoked':
        with store.transaction() as db:
            key=si.binding_key(URL+'/auth/v1',SUBJECT);row=json.loads(db.execute('SELECT value FROM meta WHERE key=?',(key,)).fetchone()[0])
            db.execute('UPDATE meta SET value=? WHERE key=?',(json.dumps(row|{'active':False}),key))
    elif fault=='foreign_owner':
        repo=EnterpriseCanvasAccessRepository();r=repo.get(pkg.identity.enterprise_id)
        repo.save(replace(r,owner_account='foreign'))
    elif fault=='noncurrent':
        ImportLifecycleService().mark_superseded(pkg.import_run_id,'fixture','other')
    else:
        # Missing explicit governed identity must not become a name match.
        BlueprintPackageRegistry().update_inspection(pkg.package_ref,{'primary_subject_id':None})
    before=snapshot_files(store)
    assert submit()==hs.DENIED
    line=capsys.readouterr().out.splitlines()[-1]
    if fault in ('missing_owner_receipt','revoked'):
        assert json.loads(line)['state']=='held'
    else:
        assert decode(line,recipient)['lanes']['aviation']=={'status':'not_matched'}
    assert snapshot_files(store)==before

def test_six_real_current_isolated_identities_and_duplicate_lane_hold(configured,capsys):
    # Actual repo/package lifecycle and read-only DB, with synthetic identities.
    from cios.applications.flora.blueprint_import.models import ImportRunRecord
    from cios.applications.flora.blueprint_import.runs import ImportRunRepository
    from cios.applications.flora.enterprise_canvas.access import EnterpriseCanvasAccessRecord
    from cios.applications.flora.storage import atomic_write_json
    from cios.applications.flora import mundara_owner_commissioning as owner
    store,pkg,plan,arm,submit,recipient=configured
    registry=BlueprintPackageRegistry()
    def add(sector,suffix,principal=owner.USER,workspace=owner.WORKSPACE):
        ent='native-'+suffix;run='run-'+suffix;ref='package-'+suffix;checksum=sha256(suffix.encode()).hexdigest()
        gov=dict(pkg.package_inspection,twin_id='twin-'+suffix,twin_type='industry',
                 primary_subject_id='public-'+suffix,primary_subject_name=inv.LABELS[sector][0],
                 primary_subject_class='industry',governed_scope='Fixture UK industry scope '+suffix,canonical_owner=ent)
        new=replace(pkg,package_ref=ref,import_run_id=run,package_sha256=checksum,
                    identity=replace(pkg.identity,enterprise_id=ent,package_id=ref),workspace_id=workspace,
                    package_inspection=gov)
        atomic_write_json(registry._path_for_ref(ref),new.to_dict())
        ImportRunRepository().save(ImportRunRecord('1.0',run,ref,checksum,'received',principal,'2026-01-01','2026-01-01'))
        ImportLifecycleService().mark_promoted(run,principal,1)
        EnterpriseCanvasAccessRepository().save(EnterpriseCanvasAccessRecord('1.0','canvas-'+suffix,ent,
            workspace,principal,import_run_ids=(run,),acl=({'principal_id':principal,'role':'owner','grant_source':'fixture'},)))
    for sector in inv.LABELS:
        if sector!='aviation':add(sector,sector)
    add('aviation','foreign','foreign-owner','foreign-workspace')
    before=snapshot_files(store)
    assert submit()==hs.DENIED
    body=decode(capsys.readouterr().out.splitlines()[-1],recipient)
    assert body['matched']==6
    assert all(x['status']=='matched' for x in body['lanes'].values())
    assert 'foreign' not in json.dumps(body)
    assert snapshot_files(store)==before
    add('aviation','duplicate')
    before=snapshot_files(store)
    assert submit()==hs.DENIED
    body=decode(capsys.readouterr().out.splitlines()[-1],recipient)
    assert body['matched']==5 and body['lanes']['aviation']=={'status':'ambiguous'}
    assert snapshot_files(store)==before
