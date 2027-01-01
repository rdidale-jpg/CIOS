"""Real isolated authority/store and signed scheduled reviewer, no live writes."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import time
import pytest

from cios.applications.flora import integration_attestation as att, integration_control as control
from cios.applications.flora import integration_operator_commission as op
from cios.applications.flora import integration_subject_commission as subjects
from cios.applications.flora import integration_subject_binding as binding
from cios.applications.flora import mundara_owner_commissioning as owner
from cios.applications.flora.blueprint_import.registry import BlueprintPackageRegistry
from cios.applications.flora.blueprint_import import runtime_proof
from cios.applications.flora.research_intelligence import source_delivery
from cios.applications.flora.security_store import canonical, digest
from tools.research import groe_factory_reviewer as reviewer
from tests.test_groe_li8_managed_activation import set_pin
from tests.test_groe_li8_portfolio_subject_commission import prepare, publish
from tests.test_groe_li6_keyless import isolated,bundle,keyless,authority,provider,raw
from tests.test_groe_li5_automatic_promotion import snapshot,OWNER,WORKSPACE
from tests.test_flora_auth2_655 import URL,SUBJECT

pytestmark=pytest.mark.real_security_boundary
COMMIT='b'*40


@pytest.fixture
def setup(isolated,bundle,keyless,monkeypatch):
    g,rows,config,args,entry,_,_=prepare(isolated,keyless,monkeypatch,'structured')
    store,pkg,*_=isolated
    entry['identity']['type']='industry'
    BlueprintPackageRegistry().update_inspection(pkg.package_ref,{'twin_type':'industry','primary_subject_class':'industry'})
    publish(monkeypatch,[entry])
    # Establish previous real offline owner commissioning in isolated store.
    monkeypatch.setattr(owner,'USER',OWNER);monkeypatch.setattr(owner,'WORKSPACE',WORKSPACE)
    monkeypatch.setattr(owner,'BINDING',dict(user_id=OWNER,workspace_id=WORKSPACE,
        roles=['cios_owner'],enterprise_ids=['workspace:all'],recovery_grant=False))
    monkeypatch.setattr(owner,'SUBJECT_DIGEST',digest(SUBJECT))
    with store.transaction() as db:
        db.execute('UPDATE memberships SET enterprises=? WHERE user_id=? AND workspace_id=?',
                   (canonical(['workspace:all']),OWNER,WORKSPACE))
    owner._apply(store,dict(issuer=URL+'/auth/v1',subject=SUBJECT,action='activate',
                            approval='isolated-prior-owner',expires=int(time.time())+600))
    root=store.path.parent.parent
    monkeypatch.setattr(owner,'DATA_ROOT',root)
    monkeypatch.setattr(source_delivery,'DATA_ROOT',root)
    monkeypatch.setattr(runtime_proof,'_repository_commit',lambda:COMMIT)
    original=Path.read_text
    def mounted(path,*a,**kw):
        return f'100 25 1:2 / {root} rw - ext4 /dev/test rw\n' if str(path)=='/proc/self/mountinfo' else original(path,*a,**kw)
    monkeypatch.setattr(Path,'read_text',mounted)
    monkeypatch.setenv('RENDER_GIT_COMMIT',COMMIT);monkeypatch.setenv('RENDER_SERVICE_ID',owner.SERVICE)
    monkeypatch.setenv('FLORA_PUBLIC_ORIGIN',owner.ORIGIN)
    pin=set_pin(monkeypatch,sha256(att.canonical(config)).hexdigest())
    plan=dict(schema='groe-release-operator-commission-v1',commit=COMMIT,service=owner.SERVICE,
              approval='isolated-independent-release-approval',expires=int(time.time())+86400+60,
              subject_plan_sha256=subjects.settings()[1],reviewer_sha=att.configured().workflow_sha,
              source_authority_sha256=att.configured().source_pin,catalogue=pin,rollout='aviation')
    def arm(plan=plan):
        content=json.dumps(plan);monkeypatch.setenv(op.ARM,content)
        monkeypatch.setenv(op.PIN,sha256(content.encode()).hexdigest())
    arm()
    monkeypatch.setattr(op,'_runtime',None)
    _,token,_=keyless
    def send(packet,**overrides):
        packet['review'][att.CATALOGUE_BINDING]=pin
        packet['attestation']=token(packet,**({'event_name':'schedule'}|overrides))
        return control.submit(raw(packet))
    return store,g,rows,config,args|{'submit_reviewed':send},entry,arm,plan,send


def start():
    op.run_if_armed({'ready':True,'durable':True},pilot_requested=False)


def test_aviation_scheduled_activation_append_replay_and_disarm(setup,monkeypatch):
    store,g,rows,config,args,entry,*_=setup
    initial=snapshot()
    start();assert att.scheduled_mode()=='proposal'
    assert snapshot()==initial
    with store.transaction() as db:
        assert control.operator._tables(db)=='absent'
    assert reviewer.run([g],rows,config,mode='proposal',**args)['outcomes']=={'awaiting_owner_activation':1}
    assert att.scheduled_mode()=='deliver'
    assert snapshot()==initial
    private,_=binding._configured(binding.marker(entry['policy']))
    with store.transaction() as db:
        rec=control._get(db,private['policy_id'])
        assert rec['state']=='proof' and rec['operator_commission']==op._runtime['pin']
    assert reviewer.run([g],rows,config,mode='deliver',**args)['outcomes']=={'promoted':1}
    after=snapshot();assert after!=initial
    assert reviewer.run([g],rows,config,mode='deliver',**args)['outcomes']=={'replayed':1}
    assert snapshot()==after
    with store.transaction() as db:
        rec=control._get(db,private['policy_id'])
        assert rec['state']=='recurring' and rec['promoted']==rec['replayed']==1
    # Restart is idempotent and preserves proof/recurrence.
    start();assert att.scheduled_mode()=='deliver' and snapshot()==after
    monkeypatch.delenv(op.ARM);monkeypatch.delenv(op.PIN)
    monkeypatch.setenv(att.SCHEDULE_ENV,'deliver')
    assert reviewer.run([g],rows,config,mode='deliver',**args)['outcomes']=={'hold_or_denied':1}
    assert snapshot()==after


@pytest.mark.parametrize('fault',['missing_receipt','revoked_link','wrong_manifest_pin','wrong_release','wrong_subject','wrong_source','wrong_service'])
def test_startup_holds_without_exact_authority(setup,monkeypatch,fault):
    store,g,rows,config,args,entry,arm,plan,_=setup
    before=snapshot()
    if fault=='missing_receipt':
        with store.transaction() as db:db.execute('DELETE FROM meta WHERE key=?',(owner.RECEIPT,))
    elif fault=='revoked_link':
        from cios.applications.flora import supabase_identity as si
        with store.transaction() as db:
            key=si.binding_key(URL+'/auth/v1',SUBJECT)
            row=json.loads(db.execute('SELECT value FROM meta WHERE key=?',(key,)).fetchone()[0])
            db.execute('UPDATE meta SET value=? WHERE key=?',(canonical(row|{'active':False}),key))
    elif fault=='wrong_manifest_pin':monkeypatch.setenv(op.PIN,'0'*64)
    elif fault=='wrong_release':arm(plan|{'commit':'1'*40})
    elif fault=='wrong_subject':arm(plan|{'subject_plan_sha256':'1'*64})
    elif fault=='wrong_source':arm(plan|{'source_authority_sha256':'1'*64})
    else:monkeypatch.setenv('RENDER_SERVICE_ID','wrong')
    start();assert att.scheduled_mode()=='disabled'
    assert reviewer.run([g],rows,config,mode='proposal',**args)['outcomes']=={'hold_or_denied':1}
    assert snapshot()==before
    with store.transaction() as db:
        assert control.operator._tables(db)=='absent'
        assert not db.execute('SELECT 1 FROM meta WHERE key LIKE ?',(op.PREFIX+'%',)).fetchone()


def test_dispatch_cannot_activate_and_changed_scope_holds(setup):
    store,g,rows,config,args,entry,arm,plan,send=setup
    start()
    before=snapshot()
    assert reviewer.run([g],rows,config,mode='proposal',**(args|{'submit_reviewed':lambda p:send(p,event_name='workflow_dispatch')}))['outcomes']=={'hold_or_denied':1}
    assert snapshot()==before
    assert reviewer.run([g],rows,config,mode='proposal',**(args|{'submit_reviewed':lambda p:send(p,sha='1'*40,workflow_sha='1'*40)}))['outcomes']=={'hold_or_denied':1}
    assert snapshot()==before
    with store.transaction() as db:
        db.execute('UPDATE memberships SET active=0 WHERE user_id=?',(OWNER,))
    assert reviewer.run([g],rows,config,mode='proposal',**args)['outcomes']=={'hold_or_denied':1}
    assert snapshot()==before


@pytest.mark.parametrize(('portfolio','batch'),[(False,False),(True,False),(True,True)],ids=['aviation-only','aviation-then-six','aviation-batch-then-six'])
def test_real_aviation_original_through_reviewer_operator_append_and_next_cycle(setup,keyless,isolated,monkeypatch,portfolio,batch):
    """Optional immutable public input proof, isolated owner/Source decisions.

    Supply the four external inputs assembled from the reviewed data branch,
    exact research checkpoint and original official publisher. Never fetch or
    retain publisher documents from a test or put production credentials here.
    """
    from os import environ
    from cios.applications.flora.research_intelligence import source_lifecycle,source_import
    from cios.applications.flora.storage import atomic_write_json
    from cios.applications.flora.memory.repository import ObservationRepository,EvidenceRepository
    from tools.research import groe_factory_inventory as inv
    from tests.test_groe_li8_portfolio_subject_commission import baseline
    folder=environ.get('GROE_AVIATION_PROOF_INPUTS')
    if not folder:pytest.skip('optional exact original proof inputs not supplied')
    root=Path(folder)
    files={name:(root/name).read_bytes() for name in ('catalogue.json','observations.json','manifest.json','original.ods')}
    assert sha256(files['catalogue.json']).hexdigest()=='1046e5c10ed98dcb0eba02cd29c2c2fe28e6463a4c73d5eac4563fe8cb5bc110'
    source_sha='81750558575ce800ec9ce96c8be10b30cde64d03d8ebc54d6399235933aad1b8'
    assert len(files['original.ods'])==81174 and sha256(files['original.ods']).hexdigest()==source_sha
    def blob(content):
        from hashlib import sha1
        return sha1(f'blob {len(content)}\0'.encode()+content).hexdigest()
    assert blob(files['observations.json'])=='d9abbaa7d3f304a1dcf0cb0cc665b06a0e05dd5d'
    assert blob(files['manifest.json'])=='5356f67c7c33262686d8833d0af068f76ed4d352'
    config=json.loads(files['catalogue.json'])
    policy,=config['policies']
    if batch: policy['max_groups_per_cycle']=10
    # Isolated fixture target ID, not an assertion about production identity.
    entry={'policy':policy,'identity':baseline(isolated,policy)}
    entry['identity']['type']='industry'
    BlueprintPackageRegistry().update_inspection(isolated[1].package_ref,
        {'twin_type':'industry','primary_subject_class':'industry'})
    entries=[entry];synthetic=[]
    if portfolio:
        from dataclasses import replace
        from cios.applications.flora.blueprint_import.models import ImportRunRecord
        from cios.applications.flora.blueprint_import.runs import ImportRunRepository
        from cios.applications.flora.blueprint_import.lifecycle import ImportLifecycleService
        from cios.applications.flora.enterprise_canvas.access import EnterpriseCanvasAccessRecord,EnterpriseCanvasAccessRepository
        from tests.test_groe_li6_factory_delivery import example
        from tests.test_groe_li8_factory_reviewer import catalogued
        for n,sector in enumerate(s for s in binding.SECTORS if s!='aviation'):
            g,r,p,c=example(sector,url='https://www.gov.uk/isolated-'+sector)
            terms,rules=catalogued(g,p)
            for k in ('scope','policy_id'):terms.pop(k)
            config['policies'].append(terms);config['bindings'].extend(rules)
            ident=dict(public_subject_id='fixture-public-'+sector,name=terms['subject'],type='industry',
                       scope='Independent fixture perimeter '+sector,evidence_url='https://www.gov.uk/fixture-'+sector,
                       evidence_sha256=str(n+1)*64)
            entries.append(dict(policy=terms,identity=ident))
            enterprise='fixture-owned-'+sector;run_id='fixture-run-'+sector;ref='fixture-package-'+sector;checksum=str(n+1)*64
            package=replace(isolated[1],package_ref=ref,package_sha256=checksum,import_run_id=run_id,
                identity=replace(isolated[1].identity,enterprise_id=enterprise),
                package_inspection=dict(twin_id='fixture-twin-'+sector,twin_type='industry',
                    primary_subject_id=ident['public_subject_id'],primary_subject_name=ident['name'],
                    primary_subject_class='industry',governed_scope=ident['scope'],canonical_owner=enterprise))
            atomic_write_json(BlueprintPackageRegistry()._path_for_ref(ref),package.to_dict())
            ImportRunRepository().save(ImportRunRecord('1.0',run_id,ref,checksum,'received',OWNER,'2026-01-01','2026-01-01'))
            ImportLifecycleService().mark_promoted(run_id,OWNER,1)
            EnterpriseCanvasAccessRepository().save(EnterpriseCanvasAccessRecord('1.0','canvas-'+sector,enterprise,
                WORKSPACE,OWNER,import_run_ids=(run_id,),acl=({'principal_id':OWNER,'role':'owner','grant_source':'fixture'},)))
            # Existing canonical baseline for every synthetic twin; empty or
            # unrecognised inventory must otherwise correctly HOLD admission.
            from cios.applications.flora.memory.models import Observation
            from cios.applications.flora.memory.service import ObservationMemoryService
            from tools.research.groe_li1_calibration import load_calibration,records_for
            pack=load_calibration()
            atom=next(a for a in pack['atoms'] if a['dot_group']==isolated[4]['dot_lineage']['dot_group_id'])
            old_e,old_o=[r['payload'] for r in records_for(pack,atom,enterprise)]
            EvidenceRepository().save(old_e|{'status':'accepted','governed_source_scope':
                {'enterprise_id':enterprise,'workspace_id':WORKSPACE}})
            ObservationMemoryService().apply_observation(ObservationRepository().save(
                Observation(**{k:v for k,v in old_o.items() if k not in ('scope','effective_period')})))
            synthetic.append((g,r,p,c))
    publish(monkeypatch,entries)
    pin=set_pin(monkeypatch,sha256(att.canonical(config) if portfolio else files['catalogue.json']).hexdigest())
    store,_,_,_,_,_,arm,plan,_=setup
    arm(plan|{'subject_plan_sha256':subjects.settings()[1],'catalogue':pin,
              'rollout':'aviation_then_six' if portfolio else 'aviation',
              'expires':int(control.delivery._time(policy['valid_until']).timestamp())+1})
    original,token,record=keyless
    record.pop('integration_structured_factual_operations',None)
    url='https://assets.publishing.service.gov.uk/media/6a8ead8e5a0c25165ae46501/2026_Jul_APD_Tables.ods'
    record.update(url=url,retrieval_url=url,document_identity={'url':url},publisher='HM Revenue & Customs',
                  title='Air Passenger Duty bulletin tables',source_category='official_statistics')
    record['rights']['attribution_url']='https://assets.publishing.service.gov.uk/'
    record['integration_factual_operations']['original_sha256']=source_sha
    source_records=[record]
    originals={(url,source_sha):files['original.ods']}
    for g,r,p,c in synthetic:
        u,h=p.sources[0].pair
        extra=deepcopy(record);extra.update(url=u,retrieval_url=u,document_identity={'url':u},
            title='Synthetic isolated proof',publisher='Fixture issuer')
        extra['rights']['attribution_url']='https://www.gov.uk/'
        extra['integration_factual_operations']['original_sha256']=h
        source_records.append(extra);originals[u,h]=c
    monkeypatch.setattr(source_import,'current_source_records',lambda domain:tuple(source_records) if domain=='aviation' else ())
    lifecycle=source_lifecycle.lifecycle_path()
    current=json.loads(lifecycle.read_text())
    for u,h in originals:
        current['revisions'].append(dict(url=u,sha256=h,lifecycle='current'))
    atomic_write_json(lifecycle,current)
    name=inv.ROOT+'2026-12-31-run-87-aviation-certification-industry'
    observations=json.loads(files['observations.json'])
    manifest=json.loads(files['manifest.json'])
    groups,unresolved=inv.inventory({name+'-observations.json':observations,
                                    name+'-atomic-index-source-manifest.json':manifest})
    assert not unresolved
    byid={g.id:g for g in groups}
    assert len(groups)==13 and sum(g.lane=='independent_review' for g in groups)==11
    byrow={r['id']:r for r in observations['records']}
    rows={g.digest:(byrow[g.id],blob(files['observations.json'])) for g in groups}
    first=byid['R87-UKA-F03'];second=byid['R87-UKA-F04']
    assert first.digest==policy['proposal_group']
    def send(packet):
        packet['review'][att.CATALOGUE_BINDING]=pin
        packet['attestation']=token(packet,event_name='schedule')
        return control.submit(raw(packet))
    for g,r,p,c in synthetic:rows[g.digest]=(r,'b'*40)
    def read(u,h):
        return originals[u,h]
    def run(g):
        return reviewer.run([g],rows,config,mode=att.scheduled_mode(),
            checkpoint='2ce0a803875bc8b45abbe7b05c2cc45625e30981',read_original=read,submit_reviewed=send)['outcomes']
    start()
    assert att.scheduled_mode()=='proposal'
    before=snapshot()
    if portfolio:
        assert run(synthetic[0][0])=={'hold_or_denied':1}
        assert snapshot()==before
    assert run(first)=={'awaiting_owner_activation':1}
    assert snapshot()==before and att.scheduled_mode()=='deliver'
    assert run(first)=={'promoted':1}
    after=snapshot()
    assert run(first)=={'replayed':1} and snapshot()==after
    # Advance only the isolated policy's elapsed cadence, like the existing
    # recurrence boundary regression; never change production timestamps.
    private,_=binding._configured(binding.marker(policy))
    with store.transaction() as db:
        rec=control._get(db,private['policy_id']);assert rec['state']=='recurring'
        rec['last_cycle']=time.time()-3700;control._save(db,rec)
    assert run(second)=={'promoted':1}
    final=snapshot();assert final!=after
    with store.transaction() as db:
        rec=control._get(db,private['policy_id'])
        assert (rec['promoted'],rec['replayed'],rec['mutations'])==(2,1,4)
    obs=ObservationRepository().list()
    assert any('4125' in o.atomic_statement.replace(',','') or '4125000000' in o.atomic_statement.replace(',','') for o in obs)
    assert any('4193' in o.atomic_statement.replace(',','') or '4193000000' in o.atomic_statement.replace(',','') for o in obs)

    if portfolio:
        # Existing signed scheduled mode changes only after two real Aviation
        # appends and exact replay. The other five are synthetic fixtures.
        assert att.scheduled_mode()=='proposal'
        for g,r,p,c in synthetic:
            assert run(g)=={'awaiting_owner_activation':1}
        assert att.scheduled_mode()=='deliver'
        for g,r,p,c in synthetic:
            assert run(g)=={'promoted':1}
            assert run(g)=={'replayed':1}
        with store.transaction() as db:
            for pid in op._runtime['receipt']['specs']:
                assert control._get(db,pid)['state']=='recurring'
        if batch:
            assert att.scheduled_mode()=='deliver'
            rest=[g for g in groups if g.lane=='independent_review' and g not in (first,second)]
            assert len(rest)==9
            result=reviewer.run(rest,rows,config,mode=att.scheduled_mode(),
                checkpoint='2ce0a803875bc8b45abbe7b05c2cc45625e30981',read_original=read,submit_reviewed=send)
            assert result['outcomes']=={'promoted':9}
            with store.transaction() as db:
                rec=control._get(db,private['policy_id'])
                assert rec['promoted']==11 and rec['mutations']==22
                assert len(rec['cycle']['groups'])==10
