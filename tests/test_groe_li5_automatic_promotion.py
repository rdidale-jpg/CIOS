"""Isolated standing-policy proof; no live identity or Source grants."""
from datetime import datetime, timedelta, timezone
import json
import secrets
import time
import pytest

from cios.applications.flora.blueprint_import import (BlueprintPackageRegistry, BlueprintPackageValidator, CanonicalPromotionService)
from cios.applications.flora.blueprint_import import automatic_promotion as auto
from cios.applications.flora.blueprint_import.lifecycle import ImportLifecycleService
from cios.applications.flora.enterprise_canvas.access import EnterpriseCanvasAccessRepository
from cios.applications.flora.memory.models import Observation
from cios.applications.flora.memory.repository import EvidenceRepository, EnterpriseModelRepository, ObservationRepository
from cios.applications.flora.memory.service import ObservationMemoryService
from cios.applications.flora.research_intelligence.source_lifecycle import lifecycle_path
from cios.applications.flora.security_store import COOKIE, canonical, digest
from cios.applications.flora.storage import atomic_write_json
from tests.flora_security_fixtures import existing_resource_acl
from tests.test_flora_security_repair_01b import authority
from tests.test_flora_auth2_655 import provider, bind, login
from tools.research.groe_li1_calibration import load_calibration, records_for
from tools.research.tpc002_fixture import archive

pytestmark=pytest.mark.real_security_boundary
OWNER='synthetic-human'
WORKSPACE='synthetic-workspace'
ENTERPRISE='synthetic-enterprise'

DDL="""CREATE TABLE integration_promotion_policies (
policy_id TEXT PRIMARY KEY, actor_id TEXT NOT NULL, credential_hash TEXT UNIQUE NOT NULL,
owner_id TEXT NOT NULL, owner_version INTEGER NOT NULL, membership_id TEXT NOT NULL,
membership_version INTEGER NOT NULL, workspace_id TEXT NOT NULL, enterprise_id TEXT NOT NULL,
operation TEXT NOT NULL, policy_version TEXT NOT NULL, not_before REAL NOT NULL,
expires REAL NOT NULL, active INTEGER NOT NULL, max_atoms INTEGER NOT NULL,
resource_sha256 TEXT NOT NULL, allowed_axes TEXT NOT NULL)"""
RECEIPTS="""CREATE TABLE integration_promotion_receipts (
policy_id TEXT NOT NULL, import_run_id TEXT NOT NULL, batch_sha256 TEXT NOT NULL, result TEXT NOT NULL,
PRIMARY KEY(policy_id,import_run_id))"""


@pytest.fixture(params=[(0,1),(2,3)],ids=['Lloyds','easyJet'])
def isolated(authority,provider,request):
    store=authority[0]
    pack=load_calibration()
    old,new=[pack['atoms'][i] for i in request.param]
    old_e,old_o=[r['payload'] for r in records_for(pack,old,ENTERPRISE)]
    records=records_for(pack,new,ENTERPRISE)
    new_e,new_o=[r['payload'] for r in records]
    atomic_write_json(lifecycle_path(),{'schema_version':'1.0','revisions':[
        {'url':a['source']['url'],'sha256':a['source']['sha256'],'lifecycle':'current'} for a in (old,new)]})
    existing_resource_acl(enterprise_id=ENTERPRISE,workspace_id=WORKSPACE,principal_id=OWNER)
    EvidenceRepository().save(old_e|{'status':'accepted','governed_source_scope':{'enterprise_id':ENTERPRISE,'workspace_id':WORKSPACE}})
    ObservationMemoryService().apply_observation(ObservationRepository().save(
        Observation(**{k:v for k,v in old_o.items() if k not in ('scope','effective_period')})))
    bind(store);human,csrf=login(store)
    headers={'Cookie':COOKIE+'='+human}
    package=BlueprintPackageRegistry().receive(archive(ENTERPRISE,records,'1.0.1'),'fixture.zip',OWNER,WORKSPACE)
    BlueprintPackageValidator().validate_and_stage(package.package_ref,OWNER,headers)
    return store,package,new_e,new_o,old_e,headers


def grant(isolated,**changes):
    store,_,e,*_=isolated
    token=secrets.token_urlsafe(32)
    now=time.time()
    with store.transaction() as db:
        db.execute(DDL);db.execute(RECEIPTS)
        owner=db.execute('SELECT * FROM principals WHERE user_id=?',(OWNER,)).fetchone()
        member=db.execute('SELECT * FROM memberships WHERE user_id=? AND workspace_id=?',(OWNER,WORKSPACE)).fetchone()
        spec=dict(policy_id='test-policy',actor_id='test-worker',credential_hash=digest(token),owner_id=OWNER,
            owner_version=owner['version'],membership_id=member['membership_id'],membership_version=member['version'],
            workspace_id=WORKSPACE,enterprise_id=ENTERPRISE,operation=auto.OPERATION,policy_version=auto.POLICY,
            not_before=now-1,expires=now+120,active=1,max_atoms=2,
            resource_sha256=digest(canonical(EnterpriseCanvasAccessRepository().get(ENTERPRISE).to_dict())),
            allowed_axes=json.dumps([[e['enterprise_scope'],e['metric_identity'],e['accounting_basis'],'actual','GBP']]))
        spec.update(changes)
        db.execute('INSERT INTO integration_promotion_policies VALUES ('+','.join('?' for _ in spec)+')',tuple(spec.values()))
    return token


@pytest.fixture
def synthetic_source(monkeypatch):
    expiry=datetime.now(timezone.utc)+timedelta(minutes=5)
    def resolve(batch,deps,claims,record):
        return auto.SourceAdmission(batch,deps,claims,record.owner_account,record.workspace_id,
            record.enterprise_id,'d'*64,auto.REQUIRED_USES,'owner_scoped_canonical_factual_admission',True,expiry)
    monkeypatch.setattr(auto,'_resolve_existing_source_admission',resolve)
    return resolve


def snapshot():
    paths=[EvidenceRepository().path,ObservationRepository().path,EnterpriseModelRepository().path_for(ENTERPRISE),lifecycle_path()]
    return [p.read_bytes() for p in paths]


def test_missing_grant_and_source_hold_before_inventory(isolated,monkeypatch):
    _,pkg,*_=isolated
    before=snapshot()
    monkeypatch.setattr(auto,'_novelty',lambda *a:pytest.fail('unauthorised private comparison'))
    with pytest.raises(PermissionError,match=auto.DENIED):
        auto.run_standing_admission(secrets.token_urlsafe(32),pkg.import_run_id)
    token=grant(isolated)
    assert auto.run_standing_admission(token,pkg.import_run_id)=={'status':'hold_source_canonical_operation_or_complete_group','canonical_mutations':0}
    assert before==snapshot()


def test_automatic_append_exact_projection_and_repeat(isolated,synthetic_source):
    store,pkg,e,o,old,_=isolated
    token=grant(isolated)
    result=auto.run_standing_admission(token,pkg.import_run_id)
    assert result=={'status':'promoted_factual_increment','canonical_mutations':2}
    model=EnterpriseModelRepository().get(ENTERPRISE)
    assert model.attributes[e['affected_attribute']].current_value==e['normalised_amount']
    assert old['affected_attribute'] in model.attributes
    assert ObservationRepository().get(o['observation_id']) is not None
    assert not ImportLifecycleService().get(pkg.import_run_id).current
    assert ImportLifecycleService().get(pkg.import_run_id).state=='promoted'
    before=snapshot()
    assert auto.run_standing_admission(token,pkg.import_run_id)=={'status':'repeat_no_change','canonical_mutations':0}
    assert before==snapshot()
    with store.transaction() as db:
        assert db.execute('SELECT count(*) FROM integration_promotion_receipts').fetchone()[0]==1
        assert db.execute("SELECT count(*) FROM audit WHERE event='standing_factual_admission'").fetchone()[0]==1


@pytest.mark.parametrize('field,value',[('active',0),('actor_id',OWNER),('owner_version',999),('membership_version',999),
    ('workspace_id','another'),('enterprise_id','other'),('operation','candidate.promote'),('resource_sha256','f'*64),('expires',1)])
def test_invalid_grant_before_owner_comparison(isolated,field,value,monkeypatch):
    _,pkg,*_=isolated
    token=grant(isolated,**{field:value})
    monkeypatch.setattr(auto,'_novelty',lambda *a:pytest.fail('unauthorised inventory'))
    with pytest.raises(PermissionError,match=auto.DENIED):
        auto.run_standing_admission(token,pkg.import_run_id)


def test_source_withdrawal_after_write_rolls_back(isolated,synthetic_source,monkeypatch):
    store,pkg,*_=isolated
    token=grant(isolated);before=snapshot()
    original=auto.require_active_policy_execution
    def checked(*args,**kwargs):
        if kwargs.get('after_write'):
            monkeypatch.setattr(auto,'_resolve_existing_source_admission',lambda *a:None)
        return original(*args,**kwargs)
    monkeypatch.setattr(auto,'require_active_policy_execution',checked)
    with pytest.raises(PermissionError):
        auto.run_standing_admission(token,pkg.import_run_id)
    assert before==snapshot()
    assert ImportLifecycleService().get(pkg.import_run_id).state!='promoted'
    with store.transaction() as db:
        assert not db.execute('SELECT * FROM integration_promotion_receipts').fetchall()


def test_scope_and_semantic_conflicts_hold_without_mutation(isolated,synthetic_source):
    from copy import deepcopy
    _,pkg,e,o,_,_=isolated
    token=grant(isolated)
    # Synthetic prior claim at exactly the same semantic coordinates, but with
    # distinct IDs; no overwrite or contradiction creation is allowed.
    conflict=deepcopy(e)
    conflict['evidence_id']='other-existing-evidence'
    conflict['normalised_amount']='100'
    EvidenceRepository().save(conflict|{'status':'accepted','governed_source_scope':{'enterprise_id':ENTERPRISE,'workspace_id':WORKSPACE}})
    before=snapshot()
    result=auto.run_standing_admission(token,pkg.import_run_id)
    assert result['status']=='hold_duplicate_conflict_or_ambiguous_accounting_scope'
    assert result['canonical_mutations']==0 and before==snapshot()


def test_withdrawn_exact_source_never_reads_owner(isolated,synthetic_source,monkeypatch):
    _,pkg,e,*_=isolated
    token=grant(isolated)
    rows=json.loads(lifecycle_path().read_text())
    for row in rows['revisions']:
        if row['url']==e['source_url']: row['lifecycle']='withdrawn'
    atomic_write_json(lifecycle_path(),rows)
    before=snapshot()
    monkeypatch.setattr(auto,'_novelty',lambda *a:pytest.fail('source must precede comparison'))
    assert auto.run_standing_admission(token,pkg.import_run_id)['status']=='hold_exact_owned_source_revision'
    assert before==snapshot()


def test_policy_approval_cannot_be_used_as_human_approval(isolated,synthetic_source):
    _,pkg,_,_,_,headers=isolated
    token=grant(isolated)
    assert auto.run_standing_admission(token,pkg.import_run_id)['canonical_mutations']==2
    service=CanonicalPromotionService()
    approval=next(service.repo._approval_dir(pkg.import_run_id).glob('*.json')).stem
    with pytest.raises(PermissionError,match='Policy approval requires'):
        service._execute_approved_plan(pkg.import_run_id,approval,OWNER,headers)
    # Machine credential is not a human session.
    with pytest.raises(PermissionError):
        service._execute_approved_plan(pkg.import_run_id,approval,OWNER,{'Cookie':COOKIE+'='+token})


def test_audit_fault_after_promotion_restores_prior_release(isolated,synthetic_source,monkeypatch):
    store,pkg,_,_,old,headers=isolated
    token=grant(isolated);before=snapshot()
    original=store.audit
    def audit(self,db,event,**payload):
        if event=='standing_factual_admission': raise OSError('isolated fault after promotion')
        return original(db,event,**payload)
    monkeypatch.setattr(type(store),'audit',audit)
    with pytest.raises(PermissionError,match=auto.DENIED):
        auto.run_standing_admission(token,pkg.import_run_id)
    assert before==snapshot()
    assert ImportLifecycleService().get(pkg.import_run_id).state!='promoted'
    assert not CanonicalPromotionService().reviews.latest_by_candidate(pkg.import_run_id)
    with store.transaction() as db:
        assert not db.execute('SELECT * FROM integration_promotion_receipts').fetchall()


def test_current_whole_twin_release_and_existing_records_are_preserved(isolated,synthetic_source):
    _,pkg,e,o,old,_=isolated
    token=grant(isolated)
    prior=BlueprintPackageRegistry().receive(archive(ENTERPRISE,[
        {'external_id':old['evidence_id'],'record_class':'evidence','truth_class':'evidence_backed','payload':old}
    ],'1.0.0'),'previous-fixture.zip',OWNER,WORKSPACE)
    lifecycle=ImportLifecycleService()
    lifecycle.mark_promoted(prior.import_run_id,OWNER,2)
    prior_bytes=lifecycle.path(prior.import_run_id).read_bytes()
    before_e=EvidenceRepository().get(old['evidence_id'])
    prior_obs=ObservationRepository().list()
    assert auto.run_standing_admission(token,pkg.import_run_id)['canonical_mutations']==2
    assert lifecycle.path(prior.import_run_id).read_bytes()==prior_bytes
    assert lifecycle.get(prior.import_run_id).current
    assert EvidenceRepository().get(old['evidence_id'])==before_e
    assert all(ObservationRepository().get(old_o.observation_id)==old_o for old_o in prior_obs)


def test_standing_policy_accepts_second_independently_verified_batch_without_human_review(isolated,synthetic_source):
    from copy import deepcopy
    from cios.applications.flora.memory.models import stable_observation_fingerprint, stable_observation_id
    store,pkg,original_e,original_o,_,headers=isolated
    token=grant(isolated)
    assert auto.run_standing_admission(token,pkg.import_run_id)['canonical_mutations']==2
    # Explicit invented test-only claim with a different period and Source.
    # The source resolver above is a synthetic independent approver.
    e,o=deepcopy(original_e),deepcopy(original_o)
    start,end='2020-01-01','2020-12-31'
    period=start+'/'+end
    attr=f"financial_performance.metrics.{e['metric_identity']}.{start}_to_{end}.actual"
    claim='Synthetic test fixture reported £1m for the period ended 2020-12-31.'
    url='https://source.example.invalid/second-isolated-fixture.pdf'
    lineage=e['dot_lineage']|{'dot_group_id':'synthetic-second-group','dot_group_sha256':'c'*64,
        'source_url':url,'source_revision':'a'*64,'source_locator':'synthetic page 1',
        'period_start':start,'period_end':end,'publisher':'Synthetic fixture'}
    e.update(evidence_id='EVID-synthetic-second-batch',affected_attribute=attr,period=period,
             supported_claim=claim,source_url=url,page_range='synthetic page 1',
             dot_lineage=lineage,reported_amount='1',normalised_amount='1000000',display_value='£1m')
    fp=stable_observation_fingerprint(ENTERPRISE,'financial_metric_reported',claim,attr,end)
    o.update(observation_id=stable_observation_id(fp),observation_fingerprint=fp,observation_date=end,
             affected_attribute=attr,atomic_statement=claim,effective_period=period,
             supporting_evidence_ids=[e['evidence_id']],
             human_provenance={'scope':e['scope'],'effective_period':period,'dot_lineage':lineage})
    doc=json.loads(lifecycle_path().read_text())
    doc['revisions'].append({'url':url,'sha256':'a'*64,'lifecycle':'current'})
    atomic_write_json(lifecycle_path(),doc)
    records=[{'external_id':e['evidence_id'],'record_class':'evidence','truth_class':'evidence_backed','payload':e},
             {'external_id':o['observation_id'],'record_class':'observation','truth_class':'observed','payload':o}]
    second=BlueprintPackageRegistry().receive(archive(ENTERPRISE,records,'1.0.2'),'second-synthetic.zip',OWNER,WORKSPACE)
    BlueprintPackageValidator().validate_and_stage(second.package_ref,OWNER,headers)
    assert not CanonicalPromotionService().reviews.latest_by_candidate(second.import_run_id)
    assert auto.run_standing_admission(token,second.import_run_id)['canonical_mutations']==2
    assert EnterpriseModelRepository().get(ENTERPRISE).attributes[attr].current_value=='1000000'
    with store.transaction() as db:
        assert db.execute('SELECT count(*) FROM integration_promotion_receipts').fetchone()[0]==2
