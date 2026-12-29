"""Isolated machine-grant proof. No live grant, migration or Source writes."""
from copy import deepcopy
from datetime import datetime, timedelta, timezone
from cios.applications.flora.memory import integration_source_gate as source_gate
import secrets
import time

import pytest

from cios.applications.flora.memory import integration_worker as worker
from cios.applications.flora.memory.integration_worker import reconcile_group, _sha
from cios.applications.flora.memory.twin_inventory import inventory
from cios.applications.flora.memory.models import Observation
from cios.applications.flora.memory.repository import EvidenceRepository, EnterpriseModelRepository, ObservationRepository
from cios.applications.flora.memory.service import ObservationMemoryService
from cios.applications.flora.research_intelligence.source_lifecycle import lifecycle_path
from cios.applications.flora.security_store import COOKIE, canonical, digest
from cios.applications.flora.enterprise_canvas.access import EnterpriseCanvasAccessRepository
from cios.applications.flora.storage import atomic_write_json
from tests.flora_security_fixtures import existing_resource_acl
from tests.test_flora_security_repair_01b import authority
from tests.test_flora_auth2_655 import provider, bind, login
from tools.research.groe_li1_calibration import load_calibration, records_for

pytestmark=pytest.mark.real_security_boundary
OWNER='synthetic-human'
WORKSPACE='synthetic-workspace'
ENTERPRISE='synthetic-enterprise'
# Prototype DDL is deliberately fixture-only. There is no application migration,
# or runtime grant creation. Test store is isolated with actual existing authority.
DDL="""CREATE TABLE integration_worker_grants (
grant_id TEXT PRIMARY KEY, actor_id TEXT NOT NULL, credential_hash TEXT UNIQUE NOT NULL,
owner_id TEXT NOT NULL, owner_version INTEGER NOT NULL, membership_id TEXT NOT NULL,
membership_version INTEGER NOT NULL, workspace_id TEXT NOT NULL, enterprise_id TEXT NOT NULL,
operation TEXT NOT NULL, checkpoint TEXT NOT NULL, batch_sha256 TEXT NOT NULL, resource_sha256 TEXT NOT NULL,
not_before REAL NOT NULL, expires REAL NOT NULL, active INTEGER NOT NULL, consumed INTEGER NOT NULL
)"""


def grant(store,batch,**changes):
    token=secrets.token_urlsafe(32)
    now=time.time()
    with store.transaction() as db:
        owner=db.execute('SELECT * FROM principals WHERE user_id=?',(OWNER,)).fetchone()
        member=db.execute('SELECT * FROM memberships WHERE user_id=? AND workspace_id=?',(OWNER,WORKSPACE)).fetchone()
        spec=dict(grant_id='test-grant-'+secrets.token_hex(4),actor_id='test-worker',
            credential_hash=digest(token),owner_id=OWNER,owner_version=owner['version'],
            membership_id=member['membership_id'],membership_version=member['version'],
            workspace_id=WORKSPACE,enterprise_id=ENTERPRISE,operation=worker.OPERATION,
            checkpoint=batch['checkpoint'],batch_sha256=_sha(batch),
            resource_sha256=digest(canonical(EnterpriseCanvasAccessRepository().get(ENTERPRISE).to_dict())),
            not_before=now-1,expires=now+120,active=1,consumed=0)
        spec.update(changes)
        db.execute('INSERT INTO integration_worker_grants VALUES ('+','.join('?' for _ in spec)+')',tuple(spec.values()))
    return token


@pytest.fixture(params=[0,2],ids=['Lloyds','easyJet'])
def isolated(authority,request):
    store=authority[0]
    pack=load_calibration();atom=pack['atoms'][request.param]
    ev,obs=[r['payload'] for r in records_for(pack,atom,ENTERPRISE)]
    src=atom['source']
    additional={'url':'https://source.example.invalid/dependency.pdf','sha256':'b'*64}
    dep={'url':src['url'],'sha256':src['sha256']}
    def lifecycle(*,states=('current','current')):
        atomic_write_json(lifecycle_path(),{'schema_version':'1.0','revisions':[
          dep|{'lifecycle':states[0]},additional|{'lifecycle':states[1]}]})
    lifecycle()
    existing_resource_acl(enterprise_id=ENTERPRISE,workspace_id=WORKSPACE,principal_id=OWNER)
    EvidenceRepository().save(ev|{'status':'accepted','governed_source_scope':{
                                'enterprise_id':ENTERPRISE,'workspace_id':WORKSPACE}})
    ObservationMemoryService().apply_observation(ObservationRepository().save(
        Observation(**{k:v for k,v in obs.items() if k not in ('scope','effective_period')})))
    batch={'checkpoint':pack['dot'],'enterprise_id':ENTERPRISE,'workspace_id':WORKSPACE,
           'group_id':atom['dot_group'],'group_sha256':atom['dot_group_sha256'],
           'dependencies':[dep,additional],'candidates':[{'candidate_id':'c1','claim':ev}]}
    paths=[EnterpriseModelRepository().path_for(ENTERPRISE),ObservationRepository().path,
           EvidenceRepository().path,lifecycle_path()]
    return store,batch,paths,lifecycle


@pytest.fixture
def synthetic_source_reviews(monkeypatch):
    # Fixture-only effective review resolution from independent synthetic
    # Source owner. This is not a live resolver or a rights grant.
    expiry=datetime.now(timezone.utc)+timedelta(minutes=5)
    def resolve(batch_sha, deps):
        return tuple(source_gate.EffectiveSourceReview(
            url,rev,batch_sha,'d'*64,'synthetic-established-category',
            source_gate.REVIEW_USES,source_gate.PURPOSE,source_gate.AUDIENCE,
            source_gate.RETAINED_FORM,True,True,expiry,()) for url,rev in sorted(deps))
    monkeypatch.setattr(source_gate,'_resolve_existing_source_owner_reviews',resolve)
    return resolve


def create_schema(store):
    with store.transaction() as db:
        db.execute(DDL)


def test_no_migration_or_authority_on_existing_store(isolated,monkeypatch):
    store,batch,paths,_=isolated
    before=[p.read_bytes() for p in paths]
    monkeypatch.setattr(worker,'_slice_for_authorized_record',lambda *a:pytest.fail('Unauthorised inventory read'))
    with pytest.raises(PermissionError,match=worker.DENIED):
        reconcile_group(secrets.token_urlsafe(32),batch)
    with store.transaction() as db:
        assert db.execute("SELECT name FROM sqlite_master WHERE name='integration_worker_grants'").fetchone() is None
    assert before==[p.read_bytes() for p in paths]


def test_real_isolated_scoped_comparison_remains_hold_and_no_mutation(isolated,synthetic_source_reviews):
    store,batch,paths,_=isolated
    create_schema(store)
    token=grant(store,batch)
    before=[p.read_bytes() for p in paths]
    receipt=reconcile_group(token,batch)
    assert receipt=={'scope':'private_internal_advisory_only',
        'group_disposition':'advisory_comparison_only_pending_independent_acceptance',
        'comparison_counts':{'exact_claim_and_source_candidate':1},
        'source_approval':False,'canonical_admission_allowed':False,'certification_allowed':False}
    assert before==[p.read_bytes() for p in paths]
    with pytest.raises(PermissionError):
        reconcile_group(token,batch)  # single-use batch ticket
    with pytest.raises(PermissionError):
        inventory(ENTERPRISE,{'Cookie':COOKIE+'='+token})  # not a human session
    assert token.encode() not in store.path.read_bytes()
    with store.transaction() as db:
        assert db.execute('SELECT consumed FROM integration_worker_grants').fetchone()[0]==1
        assert db.execute("SELECT count(*) FROM audit WHERE event='integration_reconciliation_review'").fetchone()[0]==1


@pytest.mark.parametrize('field,bad',[
    ('active',0),('consumed',1),('actor_id',OWNER),('owner_version',999),
    ('membership_version',999),('workspace_id','different'),('enterprise_id','different'),
    ('operation','candidate.promote'),('checkpoint','a'*40),('batch_sha256','a'*64),('resource_sha256','a'*64),
    ('expires',1),('not_before',1),
])
def test_invalid_grant_denied_before_inventory(isolated,monkeypatch,field,bad):
    store,batch,_,_=isolated
    create_schema(store)
    token=grant(store,batch,**{field:bad})
    monkeypatch.setattr(worker,'_slice_for_authorized_record',lambda *a:pytest.fail('Unauthorised inventory read'))
    with pytest.raises(PermissionError,match=worker.DENIED):
        reconcile_group(token,batch)


def test_changed_group_and_cross_tenant_denied(isolated,monkeypatch):
    store,batch,_,_=isolated
    create_schema(store)
    token=grant(store,batch)
    monkeypatch.setattr(worker,'_slice_for_authorized_record',lambda *a:pytest.fail('Unauthorised inventory read'))
    for altered in (batch|{'workspace_id':'other'},batch|{'enterprise_id':'other'},batch|{'checkpoint':'a'*40}):
        with pytest.raises(PermissionError):
            reconcile_group(token,altered)
    changed=deepcopy(batch);changed['candidates'][0]['claim']['normalised_amount']='1'
    with pytest.raises(PermissionError):
        reconcile_group(token,changed)


def test_whole_group_source_hold_never_reads_inventory(isolated,monkeypatch):
    store,batch,_,lifecycle=isolated
    create_schema(store);token=grant(store,batch)
    lifecycle(states=('current','withdrawn'))
    monkeypatch.setattr(worker,'_slice_for_authorized_record',lambda *a:pytest.fail('Partial group read'))
    assert reconcile_group(token,batch)['group_disposition']=='hold_group_source_revision'


def test_whole_group_untyped_hold_never_reads_inventory(isolated,monkeypatch):
    store,batch,_,_=isolated
    batch=deepcopy(batch);batch['candidates'].append({'candidate_id':'untyped','claim':{}})
    create_schema(store);token=grant(store,batch)
    monkeypatch.setattr(worker,'_slice_for_authorized_record',lambda *a:pytest.fail('Partial group read'))
    assert reconcile_group(token,batch)['group_disposition']=='hold_group_untyped_or_unbound'


def test_expiry_during_review_does_not_return_private_comparison(isolated,monkeypatch,synthetic_source_reviews):
    store,batch,_,_=isolated
    create_schema(store);token=grant(store,batch)
    original=worker._group_review
    def expire(*args):
        result=original(*args)
        monkeypatch.setattr(worker.time,'time',lambda:10**10)
        return result
    monkeypatch.setattr(worker,'_group_review',expire)
    with pytest.raises(PermissionError):
        reconcile_group(token,batch)
    with store.transaction() as db:
        assert db.execute('SELECT consumed FROM integration_worker_grants').fetchone()[0]==0


def test_real_human_session_does_not_become_machine_grant(isolated,provider):
    store,batch,_,_=isolated
    bind(store);token,_=login(store)
    create_schema(store);grant(store,batch,credential_hash=digest(token))
    with pytest.raises(PermissionError):
        reconcile_group(token,batch)
    assert inventory(ENTERPRISE,{'Cookie':COOKIE+'='+token})['state']=='scoped_model_present'


@pytest.mark.parametrize('mutation', ['membership_revoked','principal_disabled','acl_workspace_changed','acl_removed','acl_reissued'])
def test_existing_owner_authority_change_denies_worker(isolated,monkeypatch,mutation):
    from dataclasses import replace
    from cios.applications.flora.enterprise_canvas.access import EnterpriseCanvasAccessRepository
    store,batch,_,_=isolated
    create_schema(store);token=grant(store,batch)
    if mutation=='membership_revoked':
        store.revoke_offline(OWNER,workspace=WORKSPACE)
    elif mutation=='principal_disabled':
        store.revoke_offline(OWNER,disable=True)
    else:
        repo=EnterpriseCanvasAccessRepository();record=repo.get(ENTERPRISE)
        repo.save(replace(record,workspace_id='different') if mutation=='acl_workspace_changed' else
                  replace(record,acl=tuple(dict(a,grant_source='different-issuance') for a in record.acl))
                  if mutation=='acl_reissued' else replace(record,acl=()))
    monkeypatch.setattr(worker,'_slice_for_authorized_record',lambda *a:pytest.fail('Unauthorised inventory read'))
    with pytest.raises(PermissionError,match=worker.DENIED):
        reconcile_group(token,batch)


def test_source_change_during_comparison_suppresses_receipt_counts(isolated,monkeypatch,synthetic_source_reviews):
    store,batch,_,lifecycle=isolated
    create_schema(store);token=grant(store,batch)
    original=worker._compare_scoped
    def changed(*args):
        result=original(*args)
        lifecycle(states=('current','withdrawn'))
        return result
    monkeypatch.setattr(worker,'_compare_scoped',changed)
    result=reconcile_group(token,batch)
    assert result['group_disposition']=='hold_source_state_changed'
    assert result['comparison_counts']=={}


def test_reported_conflict_is_advisory_not_novelty_or_promotion(isolated,synthetic_source_reviews):
    store,batch,_,_=isolated
    batch=deepcopy(batch);batch['candidates'][0]['claim']['normalised_amount']='1'
    create_schema(store);token=grant(store,batch)
    result=reconcile_group(token,batch)
    assert result['group_disposition']=='advisory_comparison_only_pending_independent_acceptance'
    assert result['comparison_counts']=={'conflicting_value_review':1}
    assert result['canonical_admission_allowed'] is False

def test_no_source_operation_authority_means_no_private_read(isolated,monkeypatch):
    store,batch,_,_=isolated
    create_schema(store);token=grant(store,batch)
    monkeypatch.setattr(worker,'_slice_for_authorized_record',lambda *a:pytest.fail('Source-use hold must precede private read'))
    result=reconcile_group(token,batch)
    assert result['group_disposition']=='hold_source_operation_not_established'
    assert result['comparison_counts']=={}


def test_source_operation_withdrawn_during_review_suppresses_receipt(isolated,monkeypatch,synthetic_source_reviews):
    store,batch,_,_=isolated
    create_schema(store);token=grant(store,batch)
    original=worker._compare_scoped
    def changed(*args):
        result=original(*args)
        monkeypatch.setattr(source_gate,'_resolve_existing_source_owner_reviews',lambda *a:())
        return result
    monkeypatch.setattr(worker,'_compare_scoped',changed)
    result=reconcile_group(token,batch)
    assert result['group_disposition']=='hold_source_operation_changed'
    assert result['comparison_counts']=={}
