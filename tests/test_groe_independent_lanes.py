"""Independent successor lane dispatch; entirely isolated, no production authority."""
from copy import deepcopy
from dataclasses import replace
from hashlib import sha256
import json
from types import SimpleNamespace
import pytest

from cios.applications.flora import integration_attestation as att
from cios.applications.flora import integration_operator_commission as op
from cios.applications.flora import integration_subject_binding as binding
from cios.applications.flora import integration_portfolio_successor as successor
from tools.research import groe_factory_reviewer as reviewer,groe_factory_inventory as inv
from tests.test_groe_li6_factory_delivery import example,CHECKPOINT,BLOB
from tests.test_groe_li8_factory_reviewer import catalogued
from tests.test_groe_li9_operator_commission import setup,isolated,bundle,keyless,authority,provider
from tests.test_groe_li6_keyless import raw

pytestmark=pytest.mark.real_security_boundary

def seven():
    es=[example(s,url='https://www.gov.uk/fixture-'+s) for s in inv.SECTORS]
    g,r,p,c=example('aviation',url='https://www.gov.uk/fixture-easyjet')
    r=deepcopy(r);r.update(id='fixture-easyjet',enterprise='Fixture easyJet')
    original=json.loads(c);original['issuer']=r['enterprise'];c=json.dumps(original).encode()
    pair=(p.sources[0].pair[0],sha256(c).hexdigest())
    g=replace(g,id=r['id'],digest=inv.canonical_digest(r),subject=r['enterprise'],pairs=(pair,))
    rule=replace(p.semantics.rules[0],subject=g.subject,source=pair,
        context=tuple((sel,g.subject if sel==('issuer',) else v) for sel,v in p.semantics.rules[0].context))
    p=replace(p,semantics=replace(p.semantics,group_digest=g.digest,group_id=g.id,rules=(rule,)),
              sources=(replace(p.sources[0],pair=pair),))
    es.append((g,r,p,c))
    config=dict(schema=reviewer.PUBLIC_SCHEMA,policies=[],bindings=[],legacy_reviews=[])
    for g,r,p,c in es:
        policy,rules=catalogued(g,p)
        for k in ('scope','policy_id'):policy.pop(k)
        config['policies'].append(policy);config['bindings']+=rules
    _,markers=reviewer.public_catalogue(config)
    modes={pid:('proposal' if m['subject']=='Fixture easyJet' else 'deliver') for pid,m in markers.items()}
    return es,config,modes

@pytest.mark.parametrize('hold_easyjet',[False,True])
def test_mixed_cycle_prior_six_continue_even_if_new_original_held(hold_easyjet):
    es,config,modes=seven();groups=[g for g,_,_,_ in es]
    rows={g.digest:(r,BLOB) for g,r,_,_ in es}
    data={p.sources[0].pair:c for _,_,p,c in es}
    calls=[]
    def acquire(u,h):
        if hold_easyjet and u.endswith('fixture-easyjet'):raise OSError('isolated original unavailable')
        return data[u,h]
    def send(packet):
        marker=packet['review'][binding.MARKER];pid=binding.public_scope(marker)[1]
        actual='proposal' if packet['offer'] is not None else 'deliver'
        assert actual==modes[pid]
        calls.append(actual)
        return (dict(status='awaiting_owner_activation',promoted_groups=0,canonical_mutations=0) if actual=='proposal'
                else dict(status='promoted',promoted_groups=1,canonical_mutations=2))
    result=reviewer.run(groups,rows,config,mode=modes,checkpoint=CHECKPOINT,read_original=acquire,submit_reviewed=send)
    assert calls==['deliver']*6+([] if hold_easyjet else ['proposal'])
    assert result['outcomes']=={'promoted':6,('independent_review_hold' if hold_easyjet else 'awaiting_owner_activation'):1}
    assert result['attempted']==7

@pytest.mark.parametrize('fault',['unknown','missing','bad_mode','all_proposal'])
def test_mixed_snapshot_exact_public_policy_set(fault):
    es,config,modes=seven()
    if fault=='unknown':modes['arbitrary']='deliver'
    elif fault=='missing':modes.pop(next(iter(modes)))
    elif fault=='bad_mode':modes[next(iter(modes))]='arbitrary'
    else:modes=dict.fromkeys(modes,'proposal')
    with pytest.raises((ValueError,TypeError)):
        reviewer.run([],{},config,mode=modes,checkpoint=CHECKPOINT,submit_reviewed=lambda _:pytest.fail('must not submit'))

def test_signed_authority_is_bound_to_original_public_marker(setup,keyless,monkeypatch):
    store,g,rows,config,args,entry,*_=setup
    old=binding.marker(entry['policy'])
    first=deepcopy(old);first.update(subject='Fixture easyJet',policy_sha256='a'*64)
    fake_state={'phase':'successor','mode':'proposal','lane_modes':{'active':'deliver','new':'proposal'},
                'receipt':{'specs':{'active':{'marker':old},'new':{'marker':first}},'continued':['active']}}
    monkeypatch.setattr(op,'_current',lambda:fake_state)
    assert att.scheduled_mode(old)=='deliver'
    assert att.scheduled_mode(first)=='proposal'
    assert att.scheduled_mode(old|{'policy_sha256':'f'*64})=='disabled'
    assert op.dispatch_modes()=={binding.public_scope(old)[1]:'deliver',binding.public_scope(first)[1]:'proposal'}
    _,sign,_=keyless
    packet={'review':{'public_subject':old,'fact_lane':'structured',att.CATALOGUE_BINDING:att.catalogue_binding(att.catalogue_pin())},
            'queue':{},'offer':None}
    signed=sign(packet,event_name='schedule')
    verified=att.verify(signed,packet['review'],packet['queue'],None)
    verified.check('review',packet['review'])
    with pytest.raises(att.AttestationHold):
        att.verify(sign(packet|{'offer':{}},event_name='schedule'),packet['review'],packet['queue'],{})
    invalid=deepcopy(packet);invalid['review']['public_subject']=first
    with pytest.raises(att.AttestationHold):
        att.verify(sign(invalid,event_name='schedule'),invalid['review'],invalid['queue'],None)
    fake_state['lane_modes']['active']='proposal'
    with pytest.raises(att.AttestationHold):verified.check('review',packet['review'])

@pytest.mark.parametrize('fault',[None,'missing_history','wrong_replacement','prior_grant','wrong_identity','changed_scope','prior_receipt'])
def test_replacement_only_after_exact_unopened_history(monkeypatch,fault):
    import sqlite3
    from cios.applications.flora.research_intelligence import source_registration
    pid='new-lane';stable={'key':'key','identity_sha256':'1'*64}
    first={'manifest_sha256':'a'*64,'specs':{'continued':{}}}
    h1={'predecessor':first,'records':{'continued':{}},'successor_sha256':'b'*64}
    middle={'manifest_sha256':'c'*64,'specs':{'continued':{},pid:stable},'continued':['continued'],
            'successor_sha256':'b'*64,'history_sha256':att.digest(h1)}
    h2={'predecessor':middle,'records':{'continued':{}},'successor_sha256':'d'*64,'unopened':[pid]}
    old={'manifest_sha256':'e'*64,'specs':{'continued':{},pid:stable.copy()},'continued':['continued'],
         'successor_sha256':'d'*64,'history_sha256':att.digest(h2)}
    if fault=='missing_history':h2.pop('unopened');old['history_sha256']=att.digest(h2)
    if fault=='wrong_identity':old['specs'][pid]['identity_sha256']='2'*64
    old_policy={'proposal_group':'f'*64,'allowed_axes':[['axis']],'max_atoms':1,'max_groups_per_cycle':10,'scope':'same'}
    new_policy=old_policy|{'proposal_group':'0'*64,'allowed_axes':[['axis'],['new_axis']]}
    if fault=='changed_scope':new_policy['scope']='changed'
    current={'binding':{'policy':old_policy,'policy_id':pid}}
    row={'key':'key','binding':{'policy':new_policy,'policy_id':'temporary'}}
    cats={'staging':[['cat','a'*64]],'canonical':[['cat','b'*64]]}
    replacement={'previous_group':old_policy['proposal_group'],'replacement_group':new_policy['proposal_group']}
    if fault=='wrong_replacement':replacement['previous_group']='3'*64
    s={'previous_catalogue':{'commit':'a'*40,'sha256':'b'*64},'lanes':{'key':{'unopened_proof_replacement':replacement}}}
    monkeypatch.setattr(att,'catalogue_pin',lambda:('c'*40,'d'*64))
    monkeypatch.setattr(source_registration,'approved_categories',lambda _:cats)
    stored={successor.HISTORY+'b'*64:h1,successor.HISTORY+'d'*64:h2,'receipt:'+first['manifest_sha256']:first,
            'receipt:'+middle['manifest_sha256']:middle}
    if fault=='prior_receipt':stored.pop('receipt:'+first['manifest_sha256'])
    ops=SimpleNamespace(PREFIX='receipt:',_stored=lambda db,key:stored.get(key),_validate_scope=lambda *args:None)
    control=SimpleNamespace(_get=lambda *_:None,operator=SimpleNamespace(_tables=lambda _:'current'))
    db=sqlite3.connect(':memory:')
    db.executescript('CREATE TABLE integration_promotion_policies(policy_id TEXT); CREATE TABLE integration_promotion_receipts(policy_id TEXT); CREATE TABLE audit(payload TEXT);')
    if fault=='prior_grant':db.execute('INSERT INTO integration_promotion_policies VALUES (?)',(pid,))
    before=db.total_changes
    args=(db,ops,control,old,s,pid,current,row,{'policy':{'lane':'structured'}},cats)
    if fault:
        with pytest.raises(PermissionError):successor._unopened_prior_lane(*args)
    else:
        successor._unopened_prior_lane(*args)
        assert row['binding']['policy_id']==pid
    assert db.total_changes==before
