"""Synthetic existing owner, issuer-signed public facts, exact private routing."""
from copy import deepcopy
from dataclasses import replace
from hashlib import sha256
import json

import pytest
from cios.applications.flora import integration_subject_binding as subject, integration_control as control
from cios.applications.flora import integration_attestation as att
from cios.applications.flora.research_intelligence import source_lifecycle
from cios.applications.flora.storage import atomic_write_json
from tools.research import groe_factory_reviewer as reviewer, groe_factory_inventory as inv
from tests.test_groe_li6_factory_delivery import example, CHECKPOINT, BLOB
from tests.test_groe_li8_factory_reviewer import catalogued
from tests.test_groe_li6_keyless import keyless,bundle,isolated,authority,provider
from tests.test_groe_li6_control import action,raw,snapshot
from tests.test_groe_li8_factory_owner import structured_authority

pytestmark=pytest.mark.real_security_boundary


def config_for(g,p,monkeypatch,lane):
    policy,bindings=catalogued(g,p,lane=lane)
    private={k:policy.pop(k) for k in ("scope","policy_id")}
    private['policy']=policy
    provision(monkeypatch,[private])
    return dict(schema=reviewer.PUBLIC_SCHEMA,policies=[policy],bindings=bindings,legacy_reviews=[]),private


def provision(monkeypatch,entries):
    value=json.dumps(dict(schema=subject.SCHEMA,bindings=entries))
    monkeypatch.setenv(subject.BINDINGS_ENV,value)
    monkeypatch.setenv(subject.PIN_ENV,sha256(value.encode()).hexdigest())


def setup(keyless,monkeypatch,lane):
    original,token,record=keyless
    current=original['review']
    g,row,p,c=example('aviation' if lane=='structured' else 'banking',scope=current['scope'],
                      policy=current['policy_id'],url=record['url'])
    if lane=='structured':
        row['metrics'][0].update(metric='aircraft_fleet',unit='aircraft')
        issuer=json.loads(c);issuer['unit']='aircraft';issuer['aircraft_fleet']=issuer.pop('revenue')
        c=json.dumps(issuer).encode()
        pair=(p.sources[0].pair[0],sha256(c).hexdigest())
        g=replace(g,digest=inv.canonical_digest(row),pairs=(pair,))
        old=p.semantics.rules[0]
        rule=replace(old,field='aircraft_fleet',unit='aircraft',source=pair,selector=('aircraft_fleet',),
                     context=tuple((sel,'aircraft' if sel==('unit',) else val) for sel,val in old.context))
        p=replace(p,semantics=replace(p.semantics,group_digest=g.digest,rules=(rule,)),
                  sources=(replace(p.sources[0],pair=pair,label='Fleet'),),
                  allowed_axes=((rule.scope,rule.field,rule.basis,'actual',rule.unit),))
        structured_authority(record)
    url,revision=p.sources[0].pair
    lifecycle=source_lifecycle.lifecycle_path()
    state=json.loads(lifecycle.read_text())
    state['revisions']=[x for x in state['revisions'] if x['url']!=url]+[dict(url=url,sha256=revision,lifecycle='current')]
    atomic_write_json(lifecycle,state)
    record['integration_factual_operations']['original_sha256']=revision
    if lane=='structured':record['integration_structured_factual_operations']['original_sha256']=revision
    config,private=config_for(g,p,monkeypatch,lane)
    rows={g.digest:(row,BLOB)}
    sent=[]
    def sign(packet):
        assert all(v not in json.dumps(packet) for v in (current['scope']['enterprise_id'],current['policy_id']))
        packet['attestation']=token(packet);sent.append(deepcopy(packet))
        return control.submit(raw(packet))
    args=dict(checkpoint=CHECKPOINT,read_original=lambda *_:c,submit_reviewed=sign)
    return g,rows,config,private,args,sent,token


@pytest.mark.parametrize('lane',['monetary','structured'])
def test_public_route_real_signed_existing_owner_and_replay(isolated,bundle,keyless,monkeypatch,lane):
    g,rows,config,private,args,sent,token=setup(keyless,monkeypatch,lane)
    before=snapshot()
    report=reviewer.run([g],rows,config,mode='proposal',**args)
    assert report['outcomes']=={'awaiting_owner_activation':1}
    assert snapshot()==before
    action(isolated,bundle,'activate')
    report=reviewer.run([g],rows,config,mode='deliver',**args)
    assert report['outcomes']=={'promoted':1}
    after=snapshot()
    assert reviewer.run([g],rows,config,mode='deliver',**args)['outcomes']=={'replayed':1}
    assert after==snapshot()
    monkeypatch.delenv(subject.PIN_ENV)
    assert control.submit(raw(sent[-1]))['status']=='hold_or_denied'
    assert after==snapshot()


@pytest.mark.parametrize('fault',['missing','wrong_digest','duplicate','wrong_scope','tamper_marker','tamper_archive','offer_axis'])
def test_public_subject_holds_without_exact_binding(isolated,bundle,keyless,monkeypatch,fault):
    g,rows,config,private,args,sent,token=setup(keyless,monkeypatch,'monetary')
    before=snapshot()
    def reject(packet):
        if fault=='missing':monkeypatch.delenv(subject.BINDINGS_ENV)
        if fault=='wrong_digest':monkeypatch.setenv(subject.PIN_ENV,'0'*64)
        if fault=='duplicate':provision(monkeypatch,[private,deepcopy(private)])
        if fault=='wrong_scope':provision(monkeypatch,[private|{'scope':private['scope']|{'enterprise_id':'absent-twin'}}])
        if fault=='tamper_marker':packet['review'][subject.MARKER]['subject']='Another plc'
        if fault=='tamper_archive':packet['archive']='AAAA'
        if fault=='offer_axis':packet['offer']['allowed_axes']=[]
        packet['attestation']=token(packet)
        return control.submit(raw(packet))
    result=reviewer.run([g],rows,config,mode='proposal',**(args|{'submit_reviewed':reject}))
    assert result['outcomes']=={'hold_or_denied':1}
    assert snapshot()==before


def test_public_catalogue_rejects_private_target():
    g,row,p,c=example('banking')
    policy,bindings=catalogued(g,p)
    config=dict(schema=reviewer.PUBLIC_SCHEMA,policies=[policy],bindings=bindings,legacy_reviews=[])
    with pytest.raises((PermissionError,control.delivery.DeliveryHold)):reviewer.public_catalogue(config)


def test_durable_approval_rechecks_source_after_transport_expiry(isolated,bundle,keyless,monkeypatch):
    from datetime import datetime,timedelta,timezone
    import time
    from cios.applications.flora.research_intelligence import integration_source_authority
    from tests.test_groe_li6_control import get
    g,rows,config,private,args,sent,token=setup(keyless,monkeypatch,'monetary')
    before=snapshot()
    assert reviewer.run([g],rows,config,mode='proposal',**args)['outcomes']=={'awaiting_owner_activation':1}
    original=get(isolated,bundle)
    assert reviewer.run([g],rows,config,mode='proposal',**args)['outcomes']=={'awaiting_owner_activation':1}
    assert get(isolated,bundle)==original
    # Move only synthetic clocks forward beyond the original reviewer expiry.
    later=datetime.now(timezone.utc)+timedelta(minutes=20)
    class Later(datetime):
        @classmethod
        def now(cls,tz=None): return later.astimezone(tz) if tz else later.replace(tzinfo=None)
    monkeypatch.setattr(control,'datetime',Later)
    monkeypatch.setattr(integration_source_authority,'datetime',Later)
    monkeypatch.setattr(time,'time',lambda:later.timestamp())
    p=original['proposal']
    assert p['offer_expires']>time.time() and att.digest(sent[0]['review'])!=p['review_digest']
    # Actual Source decision drift cannot be approved even after the JWT expires.
    record=keyless[2]
    category=record['integration_factual_operations']['operations'][control.delivery.STAGE_PURPOSE]
    category['exceptions']=['revoked']
    with isolated[0].transaction() as db:
        with pytest.raises(PermissionError):control._assert_plan(original,db)
    category['exceptions']=[]
    with isolated[0].transaction() as db:
        control._assert_plan(original,db)
    # No new private facts or rights were granted by this time-independent approval check.
    assert snapshot()==before
