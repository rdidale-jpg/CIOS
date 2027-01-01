"""Signed, finite identity commissioning and native promotion in isolated storage."""
from copy import deepcopy
from hashlib import sha256
import json
import time

import pytest

from cios.applications.flora import integration_attestation as att
from cios.applications.flora import integration_operator_commission as op
from cios.applications.flora import integration_subject_commission as subjects
from cios.applications.flora import integration_subject_binding as binding
from cios.applications.flora import integration_twin_commissioner as tc
from cios.applications.flora import integration_workload_identity as wi
from cios.applications.flora import integration_workload_handshake as hs
from cios.applications.flora.blueprint_import.registry import BlueprintPackageRegistry
from cios.applications.flora.enterprise_canvas.access import EnterpriseCanvasAccessRepository
from cios.applications.flora.memory.repository import EnterpriseModelRepository, ObservationRepository, EvidenceRepository
from tools.research import groe_factory_reviewer as reviewer
from tests.test_groe_li9_operator_commission import setup, isolated, bundle, keyless, authority, provider
from tests.test_groe_li9_inventory_receipt import identity, snapshot_files
from tests.test_groe_li9_on_demand import _request
from tests.test_groe_li8_portfolio_subject_commission import publish
from tests.test_groe_li8_managed_activation import set_pin
from tests.test_groe_li6_factory_delivery import example
from tests.test_groe_li8_factory_reviewer import catalogued

pytestmark=pytest.mark.real_security_boundary


@pytest.fixture
def commissioned(setup,keyless,monkeypatch):
    store,g,rows,config,args,entry,arm,plan,send=setup
    # The existing fixture has a real unrelated accepted native subject.
    pkg=BlueprintPackageRegistry().list()[0]
    BlueprintPackageRegistry().update_inspection(pkg.package_ref,{'primary_subject_id':'fixture-unrelated',
        'primary_subject_name':'Unrelated Existing Fixture','governed_scope':'Unrelated existing perimeter'})
    entries=[entry]
    for n,sector in enumerate(s for s in binding.SECTORS if s!='aviation'):
        sg,sr,sp,sc=example(sector,url='https://www.gov.uk/isolated-'+sector)
        terms,rules=catalogued(sg,sp)
        for k in ('scope','policy_id'):terms.pop(k)
        config['policies'].append(terms);config['bindings'].extend(rules)
        entries.append(dict(policy=terms,identity=dict(public_subject_id='fixture-public-'+sector,
            name=terms['subject'],type='industry',scope='Isolated perimeter '+sector,
            evidence_url='https://www.gov.uk/fixture-'+sector,evidence_sha256=str(n+1)*64)))
    publish(monkeypatch,entries)
    catalogue=set_pin(monkeypatch,sha256(att.canonical(config)).hexdigest())
    arm(plan|{'catalogue':catalogue,'subject_plan_sha256':subjects.settings()[1],'rollout':'aviation_then_six'})
    twins=[dict(identity=e['identity'],parent_public_subject_id=None,aliases=[]) for e in entries]
    parent=entry['identity']['public_subject_id']
    for kind in ('enterprise','market_participant'):
        twins.append(dict(identity=dict(public_subject_id='fixture-child-'+kind,name='Fixture '+kind,type=kind,
            scope='Isolated child perimeter',evidence_url='https://www.gov.uk/fixture-child',
            evidence_sha256='3'*64),parent_public_subject_id=parent,aliases=[]))
    commission=dict(schema=tc.SCHEMA,commit=plan['commit'],service=plan['service'],approval='isolated-owner',
        expires=int(time.time())+3600,subject_plan_sha256=subjects.settings()[1],
        operator_manifest_sha256=op._approval(plan['commit'])[1],twins=twins)
    def commission_arm(p=commission):
        raw=json.dumps(p);monkeypatch.setenv(tc.ARM,raw);monkeypatch.setenv(tc.PIN,sha256(raw.encode()).hexdigest())
    commission_arm()
    monkeypatch.setenv(att.ON_DEMAND_ENV,'enabled')
    monkeypatch.setattr(att,'ON_DEMAND_REVIEWER',att.configured().workflow_sha)
    from cios.applications.flora import storage,pilot_auth
    monkeypatch.setattr(storage,'startup_storage_status',lambda:{'ready':True,'durable':True})
    monkeypatch.setattr(pilot_auth,'pilot_auto_sign_in_status',lambda:type('Pilot',(),{'requested':False})())
    from cios.applications.flora import integration_control as control
    from tests.test_groe_li6_keyless import raw
    _,token,_=keyless
    def signed(packet):
        packet['review'][att.CATALOGUE_BINDING]=catalogue
        packet['attestation']=token(packet,event_name=att.ON_DEMAND_EVENT,actor_id=att.OWNER_ID)
        return control.submit(raw(packet))
    return store,g,rows,config,args,entry,commission,commission_arm,signed,catalogue


def test_six_industries_and_children_created_once_signed_then_promotion(commissioned,identity,monkeypatch):
    store,g,rows,config,args,entry,plan,_,send,catalogue=commissioned
    ctx=wi.ScheduledConfigurationContext(att.configured().workflow_sha,plan['commit'],'12345','1',att.ON_DEMAND_EVENT)
    # Exact signed comment opens the already separately approved operation.
    before=len(BlueprintPackageRegistry().list())
    before_facts=(EvidenceRepository()._stored_records(),ObservationRepository().list())
    result=_request(identity,ctx=ctx)
    assert result['status']=='workload_identity_verified'
    assert result['mode']=='proposal'
    repo=EnterpriseCanvasAccessRepository()
    assert len(repo.list())==9 and len(BlueprintPackageRegistry().list())==before
    assert (EvidenceRepository()._stored_records(),ObservationRepository().list())==before_facts
    for spec in plan['twins']:
        r=repo.get(tc.native_id(spec['identity']))
        actual,_=subjects._current_identity(r)
        assert actual==tc._identity(spec['identity'])
        assert EnterpriseModelRepository().path_for(r.enterprise_id).is_file()
    after=snapshot_files(store)
    assert _request(identity,ctx=ctx)['status']=='workload_identity_verified'
    assert snapshot_files(store)==after
    params=args|{'submit_reviewed':send}
    assert reviewer.run([g],rows,config,mode='proposal',**params)['outcomes']=={'awaiting_owner_activation':1}
    assert reviewer.run([g],rows,config,mode='deliver',**params)['outcomes']=={'promoted':1}
    after=EvidenceRepository()._stored_records(),ObservationRepository().list()
    assert len(after[0])==len(before_facts[0])+1 and len(after[1])==len(before_facts[1])+1
    assert reviewer.run([g],rows,config,mode='deliver',**params)['outcomes']=={'replayed':1}
    assert (EvidenceRepository()._stored_records(),ObservationRepository().list())==after



@pytest.mark.parametrize('fault',['bad_signature','pin','expiry','missing_owner','alias_conflict','duplicate','model_collision','wrong_parent'])
def test_denies_before_any_identity_mutation(commissioned,identity,monkeypatch,fault):
    store,*_,plan,arm,send,catalogue=commissioned
    ctx=wi.ScheduledConfigurationContext(att.configured().workflow_sha,plan['commit'],'12345','1',att.ON_DEMAND_EVENT)
    plan=deepcopy(plan);overrides={}
    if fault=='bad_signature':overrides['actor_id']='1'
    elif fault=='pin':monkeypatch.setenv(tc.PIN,'0'*64)
    elif fault=='expiry':arm(plan|{'expires':int(time.time())-1})
    elif fault=='missing_owner':
        with store.transaction() as db:db.execute('DELETE FROM meta WHERE key=?',(tc.owner.RECEIPT,))
    elif fault=='alias_conflict':
        plan['twins'][0]['aliases']=['Unrelated Existing Fixture'];arm(plan)
    elif fault=='duplicate':plan['twins'].append(plan['twins'][0]);arm(plan)
    elif fault=='model_collision':
        r=EnterpriseModelRepository();r.save(r.get(tc.native_id(plan['twins'][0]['identity'])))
    else:plan['twins'][-1]['parent_public_subject_id']='unknown';arm(plan)
    before=snapshot_files(store)
    assert _request(identity,ctx=ctx,**overrides)==hs.DENIED
    assert snapshot_files(store)==before


def test_exact_existing_identity_adopted_without_duplicate_or_acl_change(setup,monkeypatch):
    store,g,rows,config,args,entry,arm,op_plan,send=setup
    repo=EnterpriseCanvasAccessRepository();before=repo.list()
    plan={'expires':int(time.time())+600,'approval':'isolated-native-adoption'}
    specs={entry['identity']['public_subject_id']:{'identity':entry['identity'],'aliases':[], 'parent_public_subject_id':None}}
    result=tc.apply(store,plan,'1'*64,specs)
    assert result=={'created':0,'adopted':1,'canonical_fact_writes':0}
    assert repo.list()==before


def test_journal_reverses_partial_identity_creation(commissioned,identity,monkeypatch):
    store,*_,plan,arm,send,catalogue=commissioned
    ctx=wi.ScheduledConfigurationContext(att.configured().workflow_sha,plan['commit'],'12345','1',att.ON_DEMAND_EVENT)
    repo=EnterpriseModelRepository;save=repo.save;writes=[]
    def fail(self,model):
        writes.append(model.enterprise_id)
        if len(writes)==2:raise OSError('isolated failure')
        return save(self,model)
    monkeypatch.setattr(repo,'save',fail)
    before=snapshot_files(store)
    assert _request(identity,ctx=ctx)==hs.DENIED
    assert len(writes)==2
    assert snapshot_files(store)==before


def test_exact_six_official_originals_native_commission_and_portfolio(setup,keyless,identity,monkeypatch):
    """Optional local exact-original proof; no publisher downloads or production credentials."""
    import os
    from pathlib import Path
    from dataclasses import replace
    from cios.applications.flora import integration_control as control, storage, pilot_auth
    from cios.applications.flora.research_intelligence import source_registration, source_lifecycle, source_import, standing_source_commission
    from tools.research import groe_factory_inventory as inv
    from tests.test_groe_li6_keyless import raw
    folder=os.getenv('GROE_SIX_NATIVE_PROOF_INPUTS')
    if not folder:pytest.skip('exact independently reviewed official originals not supplied')
    root=Path(folder);store,*_,arm,op_plan,_=setup
    config_bytes=(root/'catalogue.json').read_bytes()
    assert sha256(config_bytes).hexdigest()=='a015590314929cdccadfc3fca1e2752703dc02003a4f6aeb951e2ccd9bc44c26'
    config=json.loads(config_bytes)
    inputs=json.loads((root/'commission-inputs.json').read_bytes())
    source=json.loads((root/'source-preparation.json').read_bytes())['six_sector_policy_preview']
    source_pin=att.digest(source)
    assert source_pin=='7bf66615fb50e5a19df776e434878fe8aef7941c36003052eea00764756db307'
    monkeypatch.setenv(att.WORKFLOW_ENV,source['reviewer_sha']);monkeypatch.setenv(att.SOURCE_ENV,source_pin)
    monkeypatch.setenv(att.ON_DEMAND_ENV,'enabled')
    monkeypatch.setattr(source_import,'current_source_records',lambda domain:())
    lifecycle=source_lifecycle.lifecycle_path()
    # Use the independent, existing source-owned installer, not a manufactured
    # per-fact grant. The lifecycle in this test is isolated storage.
    assert standing_source_commission.apply(lifecycle,dict(commit=op_plan['commit'],
        approval='isolated-exact-original-source-policy',expires=int(time.time())+3600,
        policy=source,policy_sha256=source_pin),trust=att.configured())['state']=='installed'
    pkg=BlueprintPackageRegistry().list()[0]
    BlueprintPackageRegistry().update_inspection(pkg.package_ref,{'primary_subject_id':'fixture-unrelated',
        'primary_subject_name':'Unrelated existing fixture','governed_scope':'Unrelated existing perimeter'})
    publish(monkeypatch,inputs['subject_entries'])
    catalogue=set_pin(monkeypatch,sha256(config_bytes).hexdigest())
    op_plan=op_plan|{'catalogue':catalogue,'subject_plan_sha256':subjects.settings()[1],
        'rollout':'aviation_then_six','reviewer_sha':source['reviewer_sha'],'source_authority_sha256':source_pin,
        'expires':int(control.delivery._time(config['policies'][0]['valid_until']).timestamp())+1}
    arm(op_plan)
    plan=dict(schema=tc.SCHEMA,commit=op_plan['commit'],service=op_plan['service'],approval='isolated-six-official',
        expires=int(time.time())+3600,subject_plan_sha256=subjects.settings()[1],
        operator_manifest_sha256=op._approval(op_plan['commit'])[1],twins=inputs['identities'])
    content=json.dumps(plan);monkeypatch.setenv(tc.ARM,content);monkeypatch.setenv(tc.PIN,sha256(content.encode()).hexdigest())
    monkeypatch.setattr(storage,'startup_storage_status',lambda:{'ready':True,'durable':True})
    monkeypatch.setattr(pilot_auth,'pilot_auto_sign_in_status',lambda:type('Pilot',(),{'requested':False})())
    ctx=wi.ScheduledConfigurationContext(att.configured().workflow_sha,plan['commit'],'12345','1',att.ON_DEMAND_EVENT)
    assert _request(identity,ctx=ctx)['mode']=='proposal'
    groups=[];rows={};origins={};originals={}
    for x in json.loads((root/'groups.json').read_bytes()):
        g=inv.Group(**(x['group']|{'pairs':tuple(map(tuple,x['group']['pairs']))}))
        assert g.digest==inv.canonical_digest(x['row'])
        groups.append(g);rows[g.digest]=(x['row'],x['blob']);origins[g.digest]=x['origin']
        for u,h in g.pairs:
            b=(root/h).read_bytes();assert sha256(b).hexdigest()==h
            originals[u,h]=b
    assert len(groups)==26 and len(originals)==6
    _,token,_=keyless
    def send(packet):
        packet['review'][att.CATALOGUE_BINDING]=catalogue
        packet['attestation']=token(packet,event_name=att.ON_DEMAND_EVENT,actor_id=att.OWNER_ID,
            job_workflow_sha=source['reviewer_sha'],job_workflow_ref=att.WORKFLOW+'@'+source['reviewer_sha'])
        return control.submit(raw(packet))
    def run(batch):
        return reviewer.run(batch,rows,config,mode=att.scheduled_mode(),checkpoint='b'*40,
            stable_origins=origins,read_original=lambda u,h:originals[u,h],submit_reviewed=send)['outcomes']
    policy={p['sector']:p for p in config['policies']}
    av=[g for g in groups if g.sector=='aviation'];first=next(g for g in av if g.digest==policy['aviation']['proposal_group'])
    second=next(g for g in av if g!=first)
    base=(len(EvidenceRepository()._stored_records()),len(ObservationRepository().list()))
    assert run([first])=={'awaiting_owner_activation':1}
    assert run([first])=={'promoted':1}
    assert run([first])=={'replayed':1}
    private,_=binding._configured(binding.marker(policy['aviation']))
    with store.transaction() as db:
        rec=control._get(db,private['policy_id']);rec['last_cycle']=time.time()-3700;control._save(db,rec)
    assert run([second])=={'promoted':1}
    assert att.scheduled_mode()=='proposal'
    other_first=[g for g in groups if g.sector!='aviation' and g.digest==policy[g.sector]['proposal_group']]
    assert len(other_first)==5 and run(other_first)=={'awaiting_owner_activation':5}
    assert att.scheduled_mode()=='deliver'
    assert run(other_first)=={'promoted':5}
    assert run(other_first)=={'replayed':5}
    # Nine remaining Aviation distinct groups fill the same recurring cycle.
    assert run([g for g in av if g not in (first,second)])=={'promoted':9}
    rest=[g for g in groups if g.sector!='aviation' and g not in other_first]
    with store.transaction() as db:
        for p in policy.values():
            if p['sector']=='aviation':continue
            b,_=binding._configured(binding.marker(p))
            r=control._get(db,b['policy_id']);r['last_cycle']=time.time()-3700;control._save(db,r)
    for i in range(0,len(rest),10):assert run(rest[i:i+10])=={'promoted':len(rest[i:i+10])}
    after=(len(EvidenceRepository()._stored_records()),len(ObservationRepository().list()))
    assert after==(base[0]+34,base[1]+34)
    with store.transaction() as db:
        assert all(control._get(db,pid)['state']=='recurring' for pid in op._runtime['receipt']['specs'])
