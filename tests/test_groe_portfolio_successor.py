"""Exact prior portfolio continuation; no fabricated live receipt."""
import json
import time
from hashlib import sha256
from copy import deepcopy
import pytest
from cios.applications.flora import integration_attestation as att, integration_control as control
from cios.applications.flora import integration_operator_commission as op, integration_subject_commission as subjects
from cios.applications.flora import integration_portfolio_successor as successor
from cios.applications.flora.memory.repository import EvidenceRepository, ObservationRepository
from tests.test_groe_li9_twin_commissioner import (
    setup, keyless, identity, isolated, bundle, authority, provider,
    test_exact_six_official_originals_native_commission_and_portfolio as exact_six)
from tests.test_groe_li8_portfolio_subject_commission import publish
from tests.test_groe_li8_managed_activation import set_pin

pytestmark=pytest.mark.real_security_boundary

@pytest.mark.parametrize('fault',[None,'wrong_previous','dropped_axis','category','revoked'])
def test_continuation_preserves_actual_prior_proof(setup,keyless,identity,monkeypatch,fault):
    exact_six(setup,keyless,identity,monkeypatch)
    store,*_,arm,_,_=setup
    state=deepcopy(op._runtime);old=state['plan'];receipt=state['receipt']
    entries,_=subjects.settings()
    anchor=next(k for k,v in entries.items() if v['policy']['sector']=='aviation')
    with store.transaction() as db:
        records={pid:control._get(db,pid) for pid in receipt['specs']}
        grants={pid:dict(control._policy(db,pid)) for pid in records}
    new_entries=deepcopy(list(entries.values()))
    if fault=='dropped_axis':
        next(v for v in new_entries if v['policy']['sector']=='aviation')['policy']['allowed_axes'].pop()
    publish(monkeypatch,new_entries)
    catalogue=set_pin(monkeypatch,'e'*64)
    p=old|{'subject_plan_sha256':subjects.settings()[1],'approval':'isolated-successor-review','catalogue':catalogue}
    arm(p)
    lanes={spec['key']:{'previous_policy_sha256':spec['marker']['policy_sha256'],
                      'source_category_ids':sorted({x[0] for x in control._approved_categories(records[pid])['canonical']})}
           for pid,spec in receipt['specs'].items()}
    s={'schema':successor.SCHEMA,'previous_manifest_sha256':state['pin'],
       'previous_subject_plan_sha256':old['subject_plan_sha256'],'previous_source_authority_sha256':old['source_authority_sha256'],
       'previous_reviewer_sha':old['reviewer_sha'],'previous_catalogue':old['catalogue'],
       'successor_manifest_sha256':op.os.environ[op.PIN],'approval':p['approval'],'expires':int(time.time())+3600,
       'proof_anchor':anchor,'lanes':lanes}
    if fault=='wrong_previous':s['previous_manifest_sha256']='f'*64
    if fault=='category':s['lanes'][anchor]['source_category_ids']=['unapproved-category']
    if fault=='revoked':
        with store.transaction() as db:
            pid=next(iter(records));db.execute('UPDATE integration_promotion_policies SET active=0 WHERE policy_id=?',(pid,))
    raw=json.dumps(s);monkeypatch.setenv(successor.ARM,raw);monkeypatch.setenv(successor.PIN,sha256(raw.encode()).hexdigest())
    before=(EvidenceRepository()._stored_records(),ObservationRepository().list())
    monkeypatch.setattr(op,'_runtime',None)
    op.run_if_armed({'ready':True,'durable':True},pilot_requested=False)
    assert before==(EvidenceRepository()._stored_records(),ObservationRepository().list())
    with store.transaction() as db:
        if fault:
            assert op._runtime is None
            assert all(control._get(db,pid)==rec for pid,rec in records.items())
            return
        assert op._runtime is not None and set(op._runtime['receipt']['specs'])==set(records)
        assert op._runtime['receipt']['continued']==sorted(records)
        for pid,rec in records.items():
            current=control._get(db,pid)
            assert current['proposal']['catalogue']==catalogue
            assert all(current[k]==v for k,v in rec.items() if k not in
                       {'proposal','operator_commission','portfolio_approval','portfolio_categories'})
            grant=dict(control._policy(db,pid))
            assert all(grant[k]==v for k,v in grants[pid].items() if k!='credential_hash')
    assert att.scheduled_mode()=='deliver'
    current=deepcopy(op._runtime)
    monkeypatch.setattr(op,'_runtime',None)
    op.run_if_armed({'ready':True,'durable':True},pilot_requested=False)
    assert op._runtime['receipt']==current['receipt']
    assert before==(EvidenceRepository()._stored_records(),ObservationRepository().list())

def test_actual_new_eazyjet_and_aviation_groups_with_source_successor(setup,keyless,identity,monkeypatch):
    """Optional real-original isolated proof of continuation, not production permission."""
    import os
    from pathlib import Path
    from cios.applications.flora import integration_twin_commissioner as tc, integration_subject_binding as binding
    from cios.applications.flora.research_intelligence import source_registration as source, source_lifecycle, standing_source_transition
    from tools.research import groe_factory_inventory as inv, groe_factory_reviewer as reviewer
    from tests.test_groe_li6_keyless import raw
    folder=os.getenv('GROE_CERTIFICATION_ORIGINALS')
    if not folder:pytest.skip('exact independently checked original batch not supplied')
    exact_six(setup,keyless,identity,monkeypatch)
    store,*_,arm,_,_=setup;state=deepcopy(op._runtime);old=state['plan']
    config=json.loads(Path('tools/research/groe_public_review_catalogue.json').read_text())
    catalogue=set_pin(monkeypatch,sha256(Path('tools/research/groe_public_review_catalogue.json').read_bytes()).hexdigest())
    plan=json.loads(Path('docs/flora-runtime/groe-certification-factory/intake-calibration.json').read_text())
    previous=source._read(source_lifecycle.lifecycle_path())[0][source.POLICY];new=deepcopy(previous)
    new['schema']='groe-standing-source-registration-v2';new['categories']+=plan['new_category_proposals']
    pin=att.digest(new);monkeypatch.setenv(att.SOURCE_ENV,pin)
    assert standing_source_transition.apply(source_lifecycle.lifecycle_path(),{
        'commit':old['commit'],'approval':'isolated-new-source-decision','expires':int(time.time())+3600,
        'previous_policy_sha256':old['source_authority_sha256'],'policy':new,'policy_sha256':pin
    },trust=att.configured())['state']=='transitioned'
    idents=plan['existing_identities']+[plan['new_identity_proposal']]
    byname={i['identity']['name']:i['identity'] for i in idents}
    entries=[{'policy':p,'identity':byname[p['subject']]} for p in config['policies']]
    publish(monkeypatch,entries)
    p=old|{'source_authority_sha256':pin,'catalogue':catalogue,'subject_plan_sha256':subjects.settings()[1],'approval':'isolated-new-intake-approval'}
    arm(p)
    with store.transaction() as db:
        receipt=state['receipt']
        records={pid:control._get(db,pid) for pid in receipt['specs']}
        lanes={spec['key']:{'previous_policy_sha256':spec['marker']['policy_sha256'],
                          'source_category_ids':sorted({x[0] for x in control._approved_categories(records[pid])['canonical']})}
               for pid,spec in receipt['specs'].items()}
    es,_=subjects.settings()
    anchor=next(k for k,v in es.items() if v['identity']['type']=='industry' and v['policy']['sector']=='aviation')
    ezy=next(k for k,v in es.items() if v['policy']['subject']=='easyJet plc')
    lanes[anchor]['source_category_ids'].append('groe-transport-scotland-section70')
    lanes[ezy]={'previous_policy_sha256':None,'source_category_ids':['groe-dgac-market-share-statistics']}
    transition={'schema':successor.SCHEMA,'previous_manifest_sha256':state['pin'],
       'previous_subject_plan_sha256':old['subject_plan_sha256'],'previous_source_authority_sha256':old['source_authority_sha256'],
       'previous_reviewer_sha':old['reviewer_sha'],'previous_catalogue':old['catalogue'],
       'successor_manifest_sha256':os.environ[op.PIN],'approval':p['approval'],'expires':int(time.time())+3600,
       'proof_anchor':anchor,'lanes':lanes}
    def set_raw(module,v):
        value=json.dumps(v);monkeypatch.setenv(module.ARM,value);monkeypatch.setenv(module.PIN,sha256(value.encode()).hexdigest())
    set_raw(successor,transition)
    set_raw(tc,dict(schema=tc.SCHEMA,commit=p['commit'],service=p['service'],approval='isolated-new-identity',
        expires=int(time.time())+1800,subject_plan_sha256=subjects.settings()[1],operator_manifest_sha256=os.environ[op.PIN],twins=idents))
    before=(len(EvidenceRepository()._stored_records()),len(ObservationRepository().list()))
    monkeypatch.setattr(op,'_runtime',None)
    tc.execute(p['commit'])
    assert att.scheduled_mode()=='proposal'
    assert before==(len(EvidenceRepository()._stored_records()),len(ObservationRepository().list()))
    root=Path(folder);docs={};rows={};sources={};originals={}
    for lane in ('easyjet','industry'):
        path=inv.ROOT+f'2027-01-02-run-123-aviation-certification-{lane}-observations.json'
        rawobs=(root/f'r123-{lane}-observations.json').read_bytes()
        blob=sha256(rawobs).hexdigest() # replaced with actual Git object hash below
        from hashlib import sha1
        blob=sha1(b'blob '+str(len(rawobs)).encode()+b'\0'+rawobs).hexdigest()
        assert blob=={'easyjet':'226f42f43f99c8a82d9074b650fd192aa2141101','industry':'72d5ca0ef2cc7a21d3e7c7a2f3ce1324688af642'}[lane]
        docs[path]=json.loads(rawobs)
        mp=path.replace('-observations.json','-atomic-index-source-manifest.json')
        docs[mp]=json.loads((root/Path(mp).name).read_bytes())
        for row in docs[path]['records']:rows[inv.canonical_digest(row)]=(row,blob)
        for src in json.loads((root/f'r123-{lane}-source-manifest.json').read_bytes())['sources']:sources[src['source_id']]=src
    groups,unresolved=inv.inventory(docs)
    chosen=[g for g in groups if g.id in {'R123-EZY-G-FR-METRO-DIRECT-2022','R123-EZY-G-FR-METRO-DIRECT-2023',
        'R123-EZY-G-FR-METRO-DIRECT-2024','R123-EZY-G-FR-LOWCOST-2024','R123-UKA-G-PSO-202425',
        'R123-UKA-G-ADS-202526','R123-UKA-G-PSO-202526'}]
    assert len(chosen)==7 and not unresolved
    for g in chosen:
        row,_=rows[g.digest];src=sources[row['source_refs'][0]['source_id']]
        original=(root/(src['source_id']+'.pdf')).read_bytes()
        assert sha256(original).hexdigest()==src['sha256']
        originals[src['url'],src['sha256']]=original
    _,token,_=keyless
    def send(packet):
        packet['review'][att.CATALOGUE_BINDING]=catalogue
        packet['attestation']=token(packet,event_name=att.ON_DEMAND_EVENT,actor_id=att.OWNER_ID,
            job_workflow_sha=old['reviewer_sha'],job_workflow_ref=att.WORKFLOW+'@'+old['reviewer_sha'])
        result=control.submit(raw(packet))
        print('ISOLATED',packet['review']['group_id'],result['status'],result['canonical_mutations'])
        return result
    def run(batch):
        return reviewer.run(batch,rows,config,mode=att.scheduled_mode(),checkpoint=plan['research_checkpoint'],
            read_original=lambda u,h:originals[u,h],submit_reviewed=send)['outcomes']
    first=next(g for g in chosen if g.digest==es[ezy]['policy']['proposal_group'])
    assert run([first])=={'awaiting_owner_activation':1}
    assert att.scheduled_mode()=='deliver'
    assert run([first])=={'promoted':1}
    assert run([first])=={'replayed':1}
    av=next(p for p in config['policies'] if p['subject']=='UK Commercial Aviation')
    e=next(p for p in config['policies'] if p['subject']=='easyJet plc')
    with store.transaction() as db:
        for policy in (av,e):
            pid=next(pid for pid,spec in op._runtime['receipt']['specs'].items() if spec['marker']==binding.marker(policy))
            rr=control._get(db,pid);rr['last_cycle']=time.time()-3700
            if rr.get('cycle'):rr['cycle']['opened_at']=time.time()-3700
            control._save(db,rr)
    assert run([g for g in chosen if g!=first])=={'promoted':6}
    after=(len(EvidenceRepository()._stored_records()),len(ObservationRepository().list()))
    assert after==(before[0]+7,before[1]+7)
    # Same recurring cycle is consumed; replays must not write or reset capacity.
    repeat=run([g for g in chosen if g!=first])
    assert 'promoted' not in repeat
    assert after==(len(EvidenceRepository()._stored_records()),len(ObservationRepository().list()))


@pytest.mark.parametrize('fault',[None,'old_spec','history_digest','old_receipt','continued',
    'grant','control','receipt','audit','category','policy','catalogue','scope','schema'])
def test_reviewer_repair_carries_only_exact_never_proposed_lane(monkeypatch,fault):
    import sqlite3
    from types import SimpleNamespace
    from cios.applications.flora.research_intelligence import source_registration
    pid='new-lane'; cap={'staging':[['cat','a'*64]],'canonical':[['cat','b'*64]]}
    predecessor={'manifest_sha256':'e'*64,'specs':{'prior':{}}}
    prior='a'*64
    history={'predecessor':predecessor,'records':{'prior':{}},'successor_sha256':prior}
    old={'successor_sha256':prior,'history_sha256':att.digest(history),'continued':['prior']}
    current={'binding':{'policy':{'exact':1},'policy_id':pid}}
    row=deepcopy(current); row['binding']['policy_id']='temporary'
    cat={'commit':'b'*40,'sha256':'c'*64}
    s={'previous_catalogue':cat}
    entry={'policy':{'lane':'aviation'}}
    if fault=='old_spec':predecessor['specs'][pid]={}
    if fault=='continued':old['continued'].append(pid)
    if fault=='history_digest':old['history_sha256']='f'*64
    if fault=='policy':row['binding']['policy']['exact']=2
    if fault=='catalogue':s['previous_catalogue']={'commit':'d'*40,'sha256':'c'*64}
    if fault=='old_spec':old['history_sha256']=att.digest(history)
    db=sqlite3.connect(':memory:')
    db.executescript('CREATE TABLE meta(key TEXT,value TEXT); CREATE TABLE integration_promotion_policies(policy_id TEXT); CREATE TABLE integration_promotion_receipts(policy_id TEXT); CREATE TABLE audit(payload TEXT);')
    for table,field,record,trigger in [('integration_promotion_policies','policy_id',pid,'grant'),
        ('integration_promotion_receipts','policy_id',pid,'receipt'),('audit','payload',json.dumps({'policy_id':pid}),'audit')]:
        if fault==trigger:db.execute(f'INSERT INTO {table}({field}) VALUES (?)',(record,))
    calls=[]
    def validate(db,row,entry):
        if fault=='scope':raise PermissionError('scope drift')
        calls.append(row['binding']['policy_id'])
    mockop=SimpleNamespace(PREFIX='receipt:',_stored=lambda db,key: history if key==successor.HISTORY+prior else
        (None if fault=='old_receipt' else predecessor),_validate_scope=validate)
    mockcontrol=SimpleNamespace(_get=lambda db,pid: {} if fault=='control' else None,
        operator=SimpleNamespace(_tables=lambda db:'legacy' if fault=='schema' else 'current'))
    monkeypatch.setattr(att,'catalogue_pin',lambda:cat)
    monkeypatch.setattr(att,'catalogue_binding',lambda p:p)
    monkeypatch.setattr(source_registration,'approved_categories',lambda lane: {} if fault=='category' else cap)
    changes=db.total_changes
    args=(db,mockop,mockcontrol,old,s,pid,current,row,entry,cap)
    if fault:
        with pytest.raises(PermissionError):successor._unopened_prior_lane(*args)
    else:
        successor._unopened_prior_lane(*args)
        assert calls==[pid] and row==current
    assert db.total_changes==changes
