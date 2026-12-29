"""Exact offline operator lifecycle on isolated SecurityStore only."""
from copy import deepcopy
from pathlib import Path
import json
import time
import pytest
from hashlib import sha256

from cios.applications.flora import integration_policy_operator as op
from cios.applications.flora.blueprint_import import automatic_promotion as auto
from cios.applications.flora.enterprise_canvas.access import EnterpriseCanvasAccessRepository
from cios.applications.flora.security_store import COOKIE, digest
from cios.applications.flora.storage import data_root
from tests.test_groe_li5_automatic_promotion import (isolated,synthetic_source,OWNER,WORKSPACE,ENTERPRISE,
    authority,provider,snapshot)
pytestmark=pytest.mark.real_security_boundary


def manifest(isolated):
    _,_,e,*_=isolated;now=time.time()
    return dict(policy_id='isolated-policy',actor_id='isolated-worker',owner_id=OWNER,workspace_id=WORKSPACE,
        enterprise_id=ENTERPRISE,operation=auto.OPERATION,policy_version=auto.POLICY,
        not_before=now-1,expires=now+120,max_atoms=2,
        allowed_axes=[[e['enterprise_scope'],e['metric_identity'],e['accounting_basis'],'actual','GBP']],
        approval_reference='ISOLATED-OWNER-APPROVAL',operator='isolated-operator',approved=True)


def activation(isolated,tmp_path):
    store=isolated[0];m=manifest(isolated);root=data_root()
    proposed=op.plan(store,m,expected_root=root,quiesced=True)
    output=tmp_path/'credential-delivery.json'
    receipt=op.apply(store,proposed,proposed['digest'],output,expected_root=root,quiesced=True)
    return proposed,receipt,output,json.loads(output.read_text())['credential']


def test_prepare_does_not_create_schema_or_credential(isolated):
    store=isolated[0];before=snapshot()
    p=op.plan(store,manifest(isolated),expected_root=data_root(),quiesced=True)
    assert p['schema_state']=='absent' and 'credential' not in str(p)
    with store.transaction() as db:
        assert op._tables(db)=='absent'
    assert before==snapshot()


def test_reviewed_policy_private_delivery_promotion_revoke(isolated,synthetic_source,tmp_path):
    store,pkg,*_=isolated
    p,r,path,token=activation(isolated,tmp_path)
    assert path.stat().st_mode&0o777==0o600
    assert token.encode() not in store.path.read_bytes()
    assert 'credential' not in str(r) and r['source_permission_established'] is False
    with store.transaction() as db:
        assert op._tables(db)=='current'
        assert db.execute('SELECT credential_hash FROM integration_promotion_policies').fetchone()[0]==digest(token)
        assert db.execute('SELECT count(*) FROM principals').fetchone()[0]==1
    assert auto.run_standing_admission(token,pkg.import_run_id)['canonical_mutations']==2
    before=snapshot()
    revoke=op.plan_revocation(store,p['manifest']['policy_id'],'isolated-op','ISOLATED-REVOCATION',
                              expected_root=data_root(),quiesced=True)
    assert op.revoke(store,revoke,revoke['digest'],expected_root=data_root(),quiesced=True)['revoked']
    with pytest.raises(PermissionError):auto.run_standing_admission(token,pkg.import_run_id)
    assert before==snapshot()
    with store.transaction() as db:
        assert db.execute('SELECT count(*) FROM integration_promotion_receipts').fetchone()[0]==1


def test_provision_is_not_source_authority(isolated,tmp_path):
    _,pkg,*_=isolated;before=snapshot()
    _,_,_,token=activation(isolated,tmp_path)
    assert auto.run_standing_admission(token,pkg.import_run_id)['status']=='hold_source_canonical_operation_or_complete_group'
    assert before==snapshot()


@pytest.mark.parametrize('field,bad',[('approved',False),('owner_id','wrong'),('workspace_id','different'),
    ('enterprise_id','other'),('actor_id',OWNER),('operation','candidate.promote'),('max_atoms',999),
    ('allowed_axes',[['*','any','any','actual','GBP']])])
def test_unapproved_scope_denied_before_provision(isolated,field,bad):
    store=isolated[0];m=manifest(isolated)|{field:bad}
    with pytest.raises(PermissionError):op.plan(store,m,expected_root=data_root(),quiesced=True)
    with store.transaction() as db:assert op._tables(db)=='absent'


def test_stale_or_tampered_plan_and_output_collisions(isolated,tmp_path):
    from dataclasses import replace
    store=isolated[0];root=data_root()
    m=manifest(isolated);p=op.plan(store,m,expected_root=root,quiesced=True)
    output=tmp_path/'credential.json'
    proposed=deepcopy(p);proposed['manifest']['enterprise_id']='other'
    with pytest.raises(PermissionError):op.apply(store,proposed,p['digest'],output,expected_root=root,quiesced=True)
    with pytest.raises(PermissionError):op.apply(store,p,'a'*64,output,expected_root=root,quiesced=True)
    with pytest.raises(PermissionError):op.apply(store,p,p['digest'],output,expected_root=root)
    with pytest.raises(PermissionError):op.apply(store,p,p['digest'],root/'forbidden-secret.json',expected_root=root,quiesced=True)
    output.write_text('existing')
    with pytest.raises(PermissionError):op.apply(store,p,p['digest'],output,expected_root=root,quiesced=True)
    assert output.read_text()=='existing'
    output.unlink()
    repo=EnterpriseCanvasAccessRepository();r=repo.get(ENTERPRISE)
    repo.save(replace(r,acl=tuple(dict(a,grant_source='new-binding') for a in r.acl)))
    with pytest.raises(PermissionError):op.apply(store,p,p['digest'],output,expected_root=root,quiesced=True)
    assert not output.exists()
    with store.transaction() as db:assert op._tables(db)=='absent'


def test_audit_error_rolls_back_schema_and_delivery(isolated,tmp_path,monkeypatch):
    store=isolated[0];root=data_root();p=op.plan(store,manifest(isolated),expected_root=root,quiesced=True)
    output=tmp_path/'not-issued.json'
    original=type(store).audit
    def fault(self,db,event,**payload):
        if event=='integration_policy_provisioned':raise OSError('synthetic isolated audit fault')
        return original(self,db,event,**payload)
    monkeypatch.setattr(type(store),'audit',fault)
    with pytest.raises(OSError):op.apply(store,p,p['digest'],output,expected_root=root,quiesced=True)
    assert not output.exists()
    with store.transaction() as db:assert op._tables(db)=='absent'


def test_source_and_acl_not_changed_by_operator(isolated,tmp_path):
    before=snapshot()
    acl=EnterpriseCanvasAccessRepository().path.read_bytes()
    activation(isolated,tmp_path)
    assert before==snapshot() and acl==EnterpriseCanvasAccessRepository().path.read_bytes()
