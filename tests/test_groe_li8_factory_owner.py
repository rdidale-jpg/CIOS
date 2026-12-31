"""Proposed exact owner evolution; no live operations or real private data."""
from copy import deepcopy
from dataclasses import replace
from hashlib import sha256
import json
import time

import pytest

from cios.applications.flora import integration_control as control, integration_delivery as d
from cios.applications.flora.memory import structured_facts as vocabulary
from cios.applications.flora.memory.repository import EnterpriseModelRepository
from cios.applications.flora.research_intelligence import source_lifecycle
from cios.applications.flora.storage import atomic_write_json
from tools.research import groe_factory_facts as facts, groe_factory_inventory as inv
from tests.test_groe_li6_factory_delivery import example, CHECKPOINT, BLOB
from tests.test_groe_li6_keyless import keyless, bundle, isolated, authority, provider
from tests.test_groe_li6_control import action, raw, snapshot, get

pytestmark=pytest.mark.real_security_boundary


def structured_packet(original, record, token, predicate, group_id, period='2025-01-01/2025-12-31', *, offer=False):
    current=original['review']
    g,row,p,content=example('aviation',scope=current['scope'],policy=current['policy_id'],url=record['url'])
    unit=vocabulary.PREDICATES[predicate][2]
    row['id']=group_id
    kind=vocabulary.PREDICATES[predicate][1]
    value={'registered_company_number':'01234567','legal_entity_status':'active'}.get(predicate,12)
    basis=row['metrics'][0]['basis']
    if predicate in vocabulary.REGULATORY_REQUIREMENTS:
        basis='stated regulatory requirement; '+basis
    if unit=='percent':
        basis+='; denominator: synthetic independently reviewed population'
    row['metrics'][0].update(metric=predicate,unit=unit,period=period,value=value,basis=basis)
    # One immutable original contains all dated observations, so prior
    # Evidence remains current across the cycle; no fixture source withdrawal.
    orig={}
    base=json.loads(content)
    for year in (2022,2023,2024,2025):
        p0=f'{year}-01-01/{year}-12-31'
        orig[p0]=dict(base,unit=unit,period=p0,basis=basis)
        orig[p0].pop('revenue');orig[p0][predicate]=value
    content=json.dumps(orig).encode()
    pair=(record['url'],sha256(content).hexdigest())
    g=replace(g,id=group_id,digest=inv.canonical_digest(row),pairs=(pair,))
    old=p.semantics.rules[0]
    rule=replace(old,field=predicate,unit=unit,kind=kind,period=period,basis=basis,source=pair,selector=(period,predicate),
                 context=tuple(((period,*sel),unit if sel==('unit',) else period if sel==('period',) else basis if sel==('basis',) else val) for sel,val in old.context))
    semantic=replace(p.semantics,group_digest=g.digest,group_id=group_id,rules=(rule,))
    source=replace(p.sources[0],pair=pair,label=predicate)
    axis=(rule.scope,rule.field,rule.basis,'actual',unit)
    axes=(axis,)
    plan=facts.FactPlan(semantic,(source,),(tuple(('metrics',0,k) for k in ('metric','scope','period','basis','unit')),),p.scope['enterprise_id'],axes)
    packet=facts.prepare_envelope(g,row,plan,lambda *_:content,checkpoint=CHECKPOINT,blob=BLOB,scope=p.scope,
        policy_id=p.policy_id,confidence=90,valid_until=p.valid_until)
    # Synthetic exact owned revision, not a new Source permission.
    lifecycle=source_lifecycle.lifecycle_path()
    state=json.loads(lifecycle.read_text())
    state['revisions']=[x for x in state['revisions'] if x['url']!=pair[0]]+[
        dict(url=pair[0],sha256=pair[1],lifecycle='current')]
    atomic_write_json(lifecycle,state)
    record['integration_factual_operations']['original_sha256']=pair[1]
    if 'integration_structured_factual_operations' in record:
        record['integration_structured_factual_operations']['original_sha256']=pair[1]
    if offer:
        o=original['offer'].copy()
        o.update(complete_group_sha256=packet['review']['group_sha256'],archive_sha256=packet['review']['archive_sha256'],
                 review_reference=packet['review']['review_reference'],allowed_axes=[list(axis)],
                 policy_version=vocabulary.POLICY,max_groups_per_cycle=2,fact_lane='structured')
        packet['offer']=o
    packet['attestation']=token(packet)
    return packet


def structured_authority(record):
    operation=deepcopy(record['integration_factual_operations'])
    for purpose,uses in ((d.STAGE_PURPOSE,d.FACT_STAGE_USES),(d.CANONICAL_PURPOSE,d.FACT_CANONICAL_USES)):
        category=operation['operations'][purpose]
        category['category_id']='synthetic-structured-facts'
        category['retained_form']=d.FACT_RETAINED_FORM
        category['permitted_uses']=sorted(uses)
    record['integration_structured_factual_operations']=operation


def test_structured_real_signed_owner_cycle_and_budget(isolated,bundle,keyless):
    original,token,record=keyless
    packet=structured_packet(original,record,token,'aircraft_fleet','structured-proof',offer=True)
    before=snapshot()
    # Existing numerical Source use alone is not consent for structured facts.
    assert control.submit(raw(packet))['status']=='hold_or_denied'
    assert snapshot()==before and get(isolated,bundle) is None
    structured_authority(record)
    assert control.submit(raw(packet))['status']=='awaiting_owner_activation'
    assert snapshot()==before
    action(isolated,bundle,'activate')
    packet['offer']=None;packet['attestation']=token(packet)
    assert control.submit(raw(packet))=={'status':'promoted','promoted_groups':1,'canonical_mutations':2}
    after=snapshot()
    assert control.submit(raw(packet))['status']=='replayed'
    assert snapshot()==after and get(isolated,bundle)['state']=='proved'
    model=EnterpriseModelRepository().get(original['review']['scope']['enterprise_id'])
    attr='reported_facts.operations.aircraft_fleet.2025-01-01_to_2025-12-31.actual'
    assert model.attributes[attr].current_value=='Example plc reported aircraft fleet 12 aircraft at 2025-12-31.'
    action(isolated,bundle,'recurring',cadence=1)
    # Advance only the synthetic stored cycle timing to open the next cycle.
    with isolated[0].transaction() as db:
        rec=control._get(db,bundle[-1]);rec['last_cycle']=time.time()-3700;control._save(db,rec)
    p2=structured_packet(original,record,token,'aircraft_fleet','structured-second','2024-01-01/2024-12-31')
    assert control.submit(raw(p2))['status']=='promoted'
    one=snapshot()
    assert control.submit(raw(p2))['status']=='hold_or_denied' and snapshot()==one
    p3=structured_packet(original,record,token,'aircraft_fleet','structured-third','2023-01-01/2023-12-31')
    assert control.submit(raw(p3))['status']=='promoted'
    two=snapshot()
    assert len(get(isolated,bundle)['cycle']['groups'])==2
    p4=structured_packet(original,record,token,'aircraft_fleet','structured-fourth','2022-01-01/2022-12-31')
    assert control.submit(raw(p4))['status']=='hold_or_denied' and snapshot()==two
    action(isolated,bundle,'pause')
    assert control.submit(raw(p4))['status']=='hold_or_denied'
    action(isolated,bundle,'resume')
    assert control.submit(raw(p4))['status']=='hold_or_denied'
    action(isolated,bundle,'revoke')
    assert control.submit(raw(p4))['status']=='hold_or_denied' and snapshot()==two


def test_v2_offer_cannot_silently_extend_old_grant(isolated,bundle,keyless):
    original,token,record=keyless
    structured_authority(record)
    packet=structured_packet(original,record,token,'aircraft_fleet','structured-proof',offer=True)
    del packet['offer']['policy_version']
    packet['attestation']=token(packet)
    assert control.submit(raw(packet))['status']=='hold_or_denied'
    assert get(isolated,bundle) is None


@pytest.mark.parametrize('limit',[0,11,True,1.5])
def test_invalid_cycle_cap_holds(isolated,bundle,keyless,limit):
    original,token,record=keyless
    structured_authority(record)
    packet=structured_packet(original,record,token,'aircraft_fleet','structured-proof',offer=True)
    packet['offer']['max_groups_per_cycle']=limit;packet['attestation']=token(packet)
    assert control.submit(raw(packet))['status']=='hold_or_denied'
    assert get(isolated,bundle) is None


@pytest.mark.parametrize('predicate',list(vocabulary.PREDICATES))
def test_each_finite_predicate_real_owner_projection(isolated,bundle,keyless,predicate):
    original,token,record=keyless
    structured_authority(record)
    p=structured_packet(original,record,token,predicate,'predicate-proof',offer=True)
    assert control.submit(raw(p))['status']=='awaiting_owner_activation'
    action(isolated,bundle,'activate')
    p['offer']=None;p['attestation']=token(p)
    assert control.submit(raw(p))['status']=='promoted'
    model=EnterpriseModelRepository().get(original['review']['scope']['enterprise_id'])
    domain,kind,unit=vocabulary.PREDICATES[predicate]
    attr=f'reported_facts.{domain}.{predicate}.2025-01-01_to_2025-12-31.actual'
    assert attr in model.attributes and model.attributes[attr].trust_state=='trusted'
    after=snapshot()
    assert control.submit(raw(p))['status']=='replayed' and snapshot()==after


def test_duplicate_group_and_source_failure_do_not_reopen_cycle(isolated,bundle,keyless):
    original,token,record=keyless
    structured_authority(record)
    p=structured_packet(original,record,token,'employees','proof',offer=True)
    assert control.submit(raw(p))['status']=='awaiting_owner_activation'
    action(isolated,bundle,'activate')
    p['offer']=None;p['attestation']=token(p)
    assert control.submit(raw(p))['status']=='promoted'
    assert control.submit(raw(p))['status']=='replayed'
    action(isolated,bundle,'recurring',cadence=1)
    with isolated[0].transaction() as db:
        rec=control._get(db,bundle[-1]);rec['last_cycle']=time.time()-3700;control._save(db,rec)
    # Same dated meaning with a different group id must not create again.
    duplicate=structured_packet(original,record,token,'employees','duplicate')
    before=snapshot()
    assert control.submit(raw(duplicate))['status']=='held'
    assert snapshot()==before
    valid=structured_packet(original,record,token,'employees','new','2024-01-01/2024-12-31')
    operation=record.pop('integration_structured_factual_operations')
    assert control.submit(raw(valid))['status']=='hold_or_denied'
    assert len(get(isolated,bundle)['cycle']['groups'])==1
    record['integration_structured_factual_operations']=operation
    assert control.submit(raw(valid))['status']=='promoted'
    third=structured_packet(original,record,token,'employees','third','2023-01-01/2023-12-31')
    before=snapshot()
    assert control.submit(raw(third))['status']=='hold_or_denied' and snapshot()==before


def test_existing_monetary_and_new_structured_grants_coexist_without_widening(isolated,bundle,keyless):
    original,token,record=keyless
    assert control.submit(raw(original))['status']=='awaiting_owner_activation'
    action(isolated,bundle,'activate')
    v1=deepcopy(original)
    v1['offer']=None;v1['attestation']=token(v1)
    assert control.submit(raw(v1))['status']=='promoted'
    assert control.submit(raw(v1))['status']=='replayed'
    # Distinct independently approved structured policy for the same owned twin.
    second=deepcopy(original)
    policy='separate-structured-policy'
    second['review']['policy_id']=policy
    second['offer']['policy_id']=policy
    structured_authority(record)
    packet=structured_packet(second,record,token,'employees','structured-separate',offer=True)
    new_bundle=(bundle[0],bundle[1],policy)
    assert control.submit(raw(packet))['status']=='awaiting_owner_activation'
    action(isolated,new_bundle,'activate')
    packet['offer']=None;packet['attestation']=token(packet)
    assert control.submit(raw(packet))['status']=='promoted'
    assert control.submit(raw(packet))['status']=='replayed'
    # Neither policy's stored axes were broadened.
    with isolated[0].transaction() as db:
        old=control._policy(db,bundle[-1]);new=control._policy(db,policy)
        assert old['active']==new['active']==1
        assert old['policy_version']=='li5-factual-append-only-v1'
        assert new['policy_version']==vocabulary.POLICY
        assert all(a[-1]=='people' for a in json.loads(new['allowed_axes']))
        assert all(a[-1] in ('GBP','USD','EUR') for a in json.loads(old['allowed_axes']))


def test_v2_monetary_first_proof_real_scope(isolated,bundle,keyless):
    p,token,_=keyless
    p['review']['fact_lane']='monetary'
    p['offer'].update(policy_version=vocabulary.POLICY,fact_lane='monetary',max_groups_per_cycle=5)
    p['attestation']=token(p)
    assert control.submit(raw(p))['status']=='awaiting_owner_activation'
    action(isolated,bundle,'activate')
    p['offer']=None;p['attestation']=token(p)
    assert control.submit(raw(p))['status']=='promoted'
    assert control.submit(raw(p))['status']=='replayed'
    assert get(isolated,bundle)['proposal']['max_groups_per_cycle']==5


@pytest.mark.parametrize('sector',['banking','aviation','government','utilities','technology','telecommunications'])
def test_source_owner_read_boundaries_and_denial(isolated,bundle,keyless,monkeypatch,tmp_path,sector):
    from cios.applications.flora.research_intelligence import model,source_import,integration_source_authority as sa
    from cios.applications.flora import integration_attestation as att
    original,token,record=keyless
    structured_authority(record)
    packet=structured_packet(original,record,token,'employees','source-sector')
    review=packet['review']; deps=d._pairs(review['dependencies'])
    # Synthetic on-disk Source-owner snapshot solely within the test root.
    monkeypatch.setattr(model,'REPO',tmp_path)
    monkeypatch.setattr(source_import,'current_source_records',lambda domain:(record,) if domain==sector else ())
    if sector not in ('banking','aviation'):
        path=tmp_path/'enterprise-knowledge'/sector/'research-model'/'Assessment-Overlay.json'
        path.parent.mkdir(parents=True)
        path.write_text(json.dumps({'sources':[record]}))
    uses=d.FACT_CANONICAL_USES
    result=sa.resolve(review,d.CANONICAL_PURPOSE,uses,deps,att.configured().source_pin)
    assert result['fact_lane']=='structured' and result['retained_form']==d.FACT_RETAINED_FORM
    record['restrictions']=['explicit-fixture-denial']
    if sector not in ('banking','aviation'):
        path.write_text(json.dumps({'sources':[record]}))
    with pytest.raises(PermissionError):
        sa.resolve(review,d.CANONICAL_PURPOSE,uses,deps,att.configured().source_pin)
