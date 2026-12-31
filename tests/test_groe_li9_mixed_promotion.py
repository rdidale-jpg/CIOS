"""Joint whole-group proofs through the real existing isolated Blueprint owner.

Every test uses synthetic Sources, principals and temp storage. No production
operation, reviewer pin, rights or canonical mutation is authorised.
"""
from copy import deepcopy
from dataclasses import replace
from datetime import datetime,timedelta,timezone
from hashlib import sha256
import json
import time

import pytest
from cios.applications.flora import integration_control as control, integration_delivery as d
from cios.applications.flora import integration_attestation as att
from cios.applications.flora.blueprint_import import automatic_promotion as auto
from cios.applications.flora.memory import structured_facts as v
from cios.applications.flora.memory.repository import EnterpriseModelRepository
from cios.applications.flora.research_intelligence import source_lifecycle,source_import,source_registration
from cios.applications.flora.storage import atomic_write_json
from tools.research import groe_factory_delivery as factory, groe_factory_inventory as inv
from tools.research import groe_factory_reviewer as reviewer, groe_factory_verify as verify
from tests.test_groe_li6_factory_delivery import example, CHECKPOINT,BLOB
from tests.test_groe_li6_keyless import keyless,bundle,isolated,authority,provider
from tests.test_groe_li6_control import action,raw,snapshot,get
from tests.test_groe_li8_factory_owner import structured_authority

pytestmark=pytest.mark.real_security_boundary

PREDICATES={'banking':'customer_count','aviation':'aircraft_fleet','government':'employees',
            'energy':'electricity_generation_capacity','technology':'workforce_fte',
            'telecommunications':'network_connections'}


def mixed_example(sector,scope=None,policy=None,url='https://example.com/public/annual.json',
                  year=2025,group_id=None,structured_year=None):
    g,row,p,_=example(sector,scope=scope,policy=policy,url=url)
    field=PREDICATES[sector];unit=v.PREDICATES[field][2]
    period=f'{year}-01-01/{year}-12-31'
    money=row['metrics'][0];money.update(period=period)
    second=money|dict(metric=field,unit=unit,value=123,period=f'{structured_year or year}-01-01/{structured_year or year}-12-31')
    row['metrics'].append(second)
    row['id']=group_id or 'mixed-'+sector+str(year)
    orig={}
    # One exact original includes all test periods; repeatable updates do not
    # withdraw earlier Source evidence.
    for yr in (2024,2025):
        period0=f'{yr}-01-01/{yr}-12-31'
        orig[str(yr)]={m['metric']:dict(issuer=g.subject,scope=m['scope'],period=period0,
             basis=m['basis'],unit=m['unit'],value=m['value']) for m in row['metrics']}
    content=json.dumps(orig,sort_keys=True).encode();pair=(url,sha256(content).hexdigest())
    g=replace(g,id=row['id'],digest=inv.canonical_digest(row),pairs=(pair,))
    rules=[];sources=[];axes=[];selectors=[]
    for i,m in enumerate(row['metrics']):
        key=(m['period'][:4],m['metric'])
        rules.append(replace(p.semantics.rules[0],field=m['metric'],period=m['period'],unit=m['unit'],
            source=pair,selector=(*key,'value'),context=tuple(((*key,k),orig[key[0]][m['metric']][k])
                     for k in ('issuer','scope','period','basis','unit')),candidate_pointer=('metrics',i,'value')))
        sources.append(replace(p.sources[0],pair=pair,label=m['metric']))
        axes.append((m['scope'],m['metric'],m['basis'],'actual','GBP' if i==0 else m['unit']))
        selectors.append(tuple(('metrics',i,k) for k in ('metric','scope','period','basis','unit')))
    semantic=replace(p.semantics,group_id=g.id,group_digest=g.digest,rules=tuple(rules),
                     complete_claim_set=tuple(r.candidate_pointer for r in rules))
    p=replace(p,semantics=semantic,sources=tuple(sources),candidate_axes=tuple(selectors),
              allowed_axes=tuple(axes),policy_version=v.JOINT_POLICY,fact_lane='mixed',max_groups_per_cycle=2)
    return g,row,p,content


def packet_for(keyless,sector='government',year=2025,group_id=None,structured_year=None):
    original,token,record=keyless;current=original['review']
    g,row,p,content=mixed_example(sector,current['scope'],current['policy_id'],record['url'],year,group_id,structured_year)
    packet=factory.prepare(g,row,p,lambda *_:content,checkpoint=CHECKPOINT,blob=BLOB)
    dep=packet['review']['dependencies'][0]
    lifecycle=source_lifecycle.lifecycle_path()
    state=json.loads(lifecycle.read_text())
    state['revisions']=[r for r in state['revisions'] if r['url']!=dep['url']]+[dep|{'lifecycle':'current'}]
    atomic_write_json(lifecycle,state)
    for key in ('integration_factual_operations','integration_structured_factual_operations','integration_mixed_factual_operations'):
        if key in record:record[key]['original_sha256']=dep['sha256']
    packet=reviewer.proposal(packet,p);packet['attestation']=token(packet)
    return packet,p


def mixed_authority(record):
    operation=deepcopy(record['integration_factual_operations'])
    for purpose in (d.STAGE_PURPOSE,d.CANONICAL_PURPOSE):
        category=operation['operations'][purpose]
        category.update(category_id='synthetic-combined-facts',
            retained_form=d.MIXED_RETAINED_FORM,permitted_uses=sorted(d.source_uses({'fact_lane':'mixed'},purpose)))
    record['integration_mixed_factual_operations']=operation


@pytest.mark.parametrize('sector',inv.SECTORS)
def test_whole_mixed_real_signed_owner_projection_and_exact_replay(isolated,bundle,keyless,sector):
    packet,p=packet_for(keyless,sector)
    _,token,record=keyless;structured_authority(record)
    before=snapshot()
    # Two positive older Source lanes are not joint permission.
    assert control.submit(raw(packet))['status']=='hold_or_denied'
    assert snapshot()==before and get(isolated,bundle) is None
    mixed_authority(record)
    assert control.submit(raw(packet))['status']=='awaiting_owner_activation'
    assert snapshot()==before
    action(isolated,bundle,'activate')
    packet['offer']=None;packet['attestation']=token(packet)
    assert control.submit(raw(packet))=={'status':'promoted','promoted_groups':1,'canonical_mutations':4}
    model=EnterpriseModelRepository().get(p.scope['enterprise_id'])
    field=PREDICATES[sector];domain=v.PREDICATES[field][0]
    assert str(model.attributes['financial_performance.metrics.revenue.2025-01-01_to_2025-12-31.actual'].current_value)=='12000000'
    assert model.attributes[f'reported_facts.{domain}.{field}.2025-01-01_to_2025-12-31.actual'].trust_state=='trusted'
    after=snapshot()
    assert control.submit(raw(packet))['status']=='replayed' and snapshot()==after
    action(isolated,bundle,'recurring',cadence=1)
    with isolated[0].transaction() as db:
        rec=control._get(db,bundle[-1]);rec['last_cycle']=time.time()-3700;control._save(db,rec)
    more,_=packet_for(keyless,sector,year=2024)
    more['offer']=None;more['attestation']=token(more)
    assert control.submit(raw(more))=={'status':'promoted','promoted_groups':1,'canonical_mutations':4}
    after=snapshot()
    action(isolated,bundle,'revoke')
    assert control.submit(raw(more))['status']=='hold_or_denied' and snapshot()==after


@pytest.mark.parametrize('fault',['v2','missing_axis','missing_use','old_denial','wrong_form','stale_source','scope'])
def test_joint_proposal_requires_exact_new_authority(isolated,bundle,keyless,fault):
    packet,p=packet_for(keyless)
    _,token,record=keyless;structured_authority(record);mixed_authority(record)
    operation=record['integration_mixed_factual_operations']
    if fault=='v2':packet['offer']['policy_version']=v.POLICY
    elif fault=='missing_axis':packet['offer']['allowed_axes'].pop()
    elif fault=='missing_use':operation['operations'][d.CANONICAL_PURPOSE]['permitted_uses']=sorted(d.CANONICAL_USES)
    elif fault=='old_denial':record['integration_factual_operations']['operations'][d.CANONICAL_PURPOSE]['decision_state']='denied'
    elif fault=='wrong_form':operation['operations'][d.STAGE_PURPOSE]['retained_form']=d.RETAINED_FORM
    elif fault=='stale_source':operation['original_sha256']='0'*64
    elif fault=='scope':
        for row in (packet['review'],packet['offer'],packet['queue']['groups'][0]):row['scope']['enterprise_id']='not-owned'
    packet['attestation']=token(packet);before=snapshot()
    assert control.submit(raw(packet))['status']=='hold_or_denied'
    assert snapshot()==before and get(isolated,bundle) is None


def test_joint_transaction_rolls_back_both_lanes_on_late_failure(isolated,bundle,keyless,monkeypatch):
    packet,_=packet_for(keyless)
    _,token,record=keyless;mixed_authority(record)
    before=snapshot()
    assert control.submit(raw(packet))['status']=='awaiting_owner_activation'
    action(isolated,bundle,'activate')
    packet['offer']=None;packet['attestation']=token(packet)
    original=auto.require_active_policy_execution
    after_write=[]
    def fail(*args,**kwargs):
        original(*args,**kwargs)
        if kwargs.get('after_write'):
            after_write.append(True)
            raise auto.AdmissionHold('hold_fixture_late_joint_failure')
    monkeypatch.setattr(auto,'require_active_policy_execution',fail)
    assert control.submit(raw(packet))['status'] in ('held','hold_or_denied')
    assert after_write and snapshot()==before
    with isolated[0].transaction() as db:
        assert not db.execute('SELECT * FROM integration_promotion_receipts').fetchall()


def test_no_partial_packet_on_failed_original_or_missing_rule():
    g,row,p,content=mixed_example('government')
    for plan,reader in ((p,lambda *_:content+b' '),
            (replace(p,semantics=replace(p.semantics,rules=p.semantics.rules[:1],
                complete_claim_set=p.semantics.complete_claim_set[:1]),sources=p.sources[:1],
                candidate_axes=p.candidate_axes[:1]),lambda *_:content),
            (replace(p,policy_version=v.POLICY),lambda *_:content)):
        with pytest.raises(verify.ReviewHold):
            factory.prepare(g,row,plan,reader,checkpoint=CHECKPOINT,blob=BLOB)


def test_explicit_mixed_standing_source_registration_not_two_old_lanes(isolated,bundle,keyless,monkeypatch):
    packet,p=packet_for(keyless);_,token,record=keyless
    monkeypatch.setattr(source_import,'current_source_records',lambda domain:())
    stamp=lambda n:(datetime.now(timezone.utc)+timedelta(days=n)).isoformat().replace('+00:00','Z')
    prefix=record['url'].rsplit('/',1)[0]+'/'
    policy=dict(schema='groe-standing-source-registration-v1',decision_state='approved',
        authority_reference='fixture-source-owner',reviewer_sha=att.configured().workflow_sha,
        valid_from=stamp(-1),valid_until=stamp(30),
        categories=[dict(category_id='combined-test',publisher='Synthetic publisher',
            document_category='issuer_results',prefixes=[prefix],lanes=['monetary','structured'],
            lawful_acquisition_reference='fixture-lawful',cumulative_review_reference='fixture-cumulative',
            terms_review_reference='fixture-terms',purpose_approval='minimal_public_facts_owner_private_staging_and_retention',
            exceptions=[],max_revisions=10,max_atoms_per_revision=10)])
    path=source_lifecycle.lifecycle_path();doc=dict(schema_version='1.0',revisions=[],**{source_registration.POLICY:policy})
    atomic_write_json(path,doc);monkeypatch.setenv(att.SOURCE_ENV,att.digest(policy))
    packet['attestation']=token(packet);before=path.read_bytes()
    assert control.submit(raw(packet))['status']=='hold_or_denied' and path.read_bytes()==before
    policy['categories'][0]['lanes']=['mixed']
    atomic_write_json(path,doc);monkeypatch.setenv(att.SOURCE_ENV,att.digest(policy))
    packet['attestation']=token(packet)
    assert control.submit(raw(packet))['status']=='awaiting_owner_activation'
    reg=json.loads(path.read_text())['revisions'][0][source_registration.REGISTRATION]
    assert reg['lanes']==['mixed'] and list(reg['groups'].values())==[{'lane':'mixed','atoms':2}]
    action(isolated,bundle,'activate')
    packet['offer']=None;packet['attestation']=token(packet)
    assert control.submit(raw(packet))=={'status':'promoted','promoted_groups':1,'canonical_mutations':4}


def test_public_catalogue_exact_private_binding_and_portfolio_approval(isolated,bundle,keyless,monkeypatch):
    from tests.test_groe_li8_factory_reviewer import catalogued
    from tests.test_groe_public_subject_binding import provision
    from tests.test_groe_li5_automatic_promotion import login
    from cios.applications.flora.security_store import COOKIE
    original,token,record=keyless;scope=original['review']['scope']
    g,row,p,content=mixed_example('banking',scope,original['review']['policy_id'],record['url'])
    packet_for(keyless,'banking');mixed_authority(record)
    policy,bindings=catalogued(g,p,lane='mixed');policy['version']=v.JOINT_POLICY
    private={k:policy.pop(k) for k in ('scope','policy_id')};private['policy']=policy
    provision(monkeypatch,[private])
    config=dict(schema=reviewer.PUBLIC_SCHEMA,policies=[policy],bindings=bindings,legacy_reviews=[])
    sent=[]
    def submit(packet):
        assert scope['enterprise_id'] not in json.dumps(packet)
        packet['attestation']=token(packet);sent.append(deepcopy(packet))
        return control.submit(raw(packet))
    args=dict(checkpoint=CHECKPOINT,read_original=lambda *_:content,submit_reviewed=submit)
    before=snapshot()
    assert reviewer.run([g],{g.digest:(row,BLOB)},config,mode='proposal',**args)['outcomes']=={'awaiting_owner_activation':1}
    assert snapshot()==before
    human,csrf=login(isolated[0]); headers={'Cookie':COOKIE+'='+human}
    from cios.applications.flora.mundara_users import owner
    actor=owner(headers)
    with isolated[0].transaction() as db:
        eligible=control._portfolio_candidates(db,actor,headers)
        assert len(eligible)==1
        plan=control._portfolio_digest(actor,eligible)
    # Use the existing consolidated owner action, not a new route.
    assert control.owner_activate_portfolio(headers,csrf,plan)=={'activated_policies':1,'canonical_mutations':0}
    assert reviewer.run([g],{g.digest:(row,BLOB)},config,mode='deliver',**args)['outcomes']=={'promoted':1}
    after=snapshot()
    assert reviewer.run([g],{g.digest:(row,BLOB)},config,mode='deliver',**args)['outcomes']=={'replayed':1}
    assert snapshot()==after


def test_mixed_conflict_in_one_lane_holds_entire_group(isolated,bundle,keyless):
    packet,p=packet_for(keyless,'government')
    _,token,record=keyless;mixed_authority(record)
    assert control.submit(raw(packet))['status']=='awaiting_owner_activation'
    action(isolated,bundle,'activate')
    packet['offer']=None;packet['attestation']=token(packet)
    assert control.submit(raw(packet))['canonical_mutations']==4
    assert control.submit(raw(packet))['status']=='replayed'
    action(isolated,bundle,'recurring',cadence=1)
    with isolated[0].transaction() as db:
        rec=control._get(db,bundle[-1]);rec['last_cycle']=time.time()-3700;control._save(db,rec)
    # The money axis is repeated, but the operational fact is alongside it.
    # Whole group must not append any superseding/new record.
    other,_=packet_for(keyless,'government',group_id='duplicate-mixed-group',structured_year=2024)
    other['offer']=None;other['attestation']=token(other)
    before=snapshot()
    assert control.submit(raw(other))['status']=='held'
    assert snapshot()==before


def test_redundant_exact_metric_pointer_index_is_not_an_extra_fact():
    from tools.research import groe_factory_normalise as norm
    from tests.test_groe_li8_structured_normalization import proof_for
    from tests.test_groe_li8_factory_reviewer import catalogued
    g,row,p,c=mixed_example('government')
    for i,m in enumerate(row['metrics']):m['metric_pointer_id']='explicit-'+str(i)
    row['typed_metric_pointers']=['explicit-0','explicit-1']
    g=replace(g,digest=inv.canonical_digest(row))
    p=replace(p,semantics=replace(p.semantics,group_digest=g.digest))
    d0=norm.docket(g,row,BLOB)
    assert len(d0.measures)==2 and 'alternate_measure_schema_requires_review' not in d0.blockers
    assert next(f for f in d0.fields if f.name=='typed_metric_pointers').role=='routing'
    policy,bindings=catalogued(g,p,lane='mixed');policy['version']=v.JOINT_POLICY
    cfg=dict(schema=reviewer.LEGACY_SCHEMA,policies=[policy],bindings=bindings,
             legacy_reviews=[proof_for(g,row,bindings)])
    assert reviewer.run([g],{g.digest:(row,BLOB)},cfg,checkpoint=CHECKPOINT,read_original=lambda *_:c)['outcomes']=={'verified_unsigned':1}
    for bad in (['explicit-0'],['explicit-0','explicit-0'],['explicit-1','unknown'],[{'id':'explicit-0'},'explicit-1']):
        altered=deepcopy(row);altered['typed_metric_pointers']=bad
        gb=replace(g,digest=inv.canonical_digest(altered))
        dk=norm.docket(gb,altered,BLOB)
        assert 'alternate_measure_schema_requires_review' in dk.blockers
        assert next(f for f in dk.fields if f.name=='typed_metric_pointers').role=='measurement'
        assert reviewer.run([gb],{gb.digest:(altered,BLOB)},cfg,checkpoint=CHECKPOINT,read_original=lambda *_:c)['outcomes']=={'no_independent_semantic_plan':1}


def test_every_dependency_must_permit_joint_operations(isolated,bundle,keyless,monkeypatch):
    original,token,record=keyless
    g,row,p,content=mixed_example('technology',original['review']['scope'],original['review']['policy_id'],record['url'])
    source2=deepcopy(record);source2['url']=record['url'].rsplit('/',1)[0]+'/second-report.json'
    source2['retrieval_url']=source2['url'];source2['document_identity']['url']=source2['url']
    original1=content;original2=content+b' '  # independently exact distinct original byte sequences
    pair1=(record['url'],sha256(original1).hexdigest());pair2=(source2['url'],sha256(original2).hexdigest())
    row['source_refs'].append(dict(source_id='S2',location='Workforce'))
    g=replace(g,digest=inv.canonical_digest(row),pairs=(pair1,pair2))
    p=replace(p,semantics=replace(p.semantics,group_digest=g.digest,
              rules=(replace(p.semantics.rules[0],source=pair1),replace(p.semantics.rules[1],source=pair2))),
              sources=(replace(p.sources[0],pair=pair1),replace(p.sources[1],pair=pair2)))
    packet=reviewer.proposal(factory.prepare(g,row,p,lambda u,h:{pair1:original1,pair2:original2}[u,h],
                                            checkpoint=CHECKPOINT,blob=BLOB),p)
    life=source_lifecycle.lifecycle_path();doc=json.loads(life.read_text())
    doc['revisions']=[r for r in doc['revisions'] if r['url'] not in {pair1[0],pair2[0]}]+[
        dict(url=u,sha256=h,lifecycle='current') for u,h in (pair1,pair2)]
    atomic_write_json(life,doc)
    for item,pair in ((record,pair1),(source2,pair2)):
        item['integration_factual_operations']['original_sha256']=pair[1]
        mixed_authority(item)
    monkeypatch.setattr(source_import,'current_source_records',lambda domain:(record,source2) if domain=='banking' else ())
    # No partial Source decision: removing only one of the second dependency's
    # operations holds the full group.
    category=source2['integration_mixed_factual_operations']['operations'][d.CANONICAL_PURPOSE]
    category['permitted_uses']=sorted(d.FACT_CANONICAL_USES)
    packet['attestation']=token(packet);before=snapshot()
    assert control.submit(raw(packet))['status']=='hold_or_denied' and snapshot()==before
    category['permitted_uses']=sorted(d.MIXED_CANONICAL_USES)
    assert control.submit(raw(packet))['status']=='awaiting_owner_activation'
    action(isolated,bundle,'activate')
    packet['offer']=None;packet['attestation']=token(packet)
    assert control.submit(raw(packet))=={'status':'promoted','promoted_groups':1,'canonical_mutations':4}
    after=snapshot();assert control.submit(raw(packet))['status']=='replayed' and snapshot()==after
