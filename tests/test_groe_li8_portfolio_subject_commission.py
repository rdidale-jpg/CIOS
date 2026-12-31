"""Real isolated owner store, exact governed baseline identities and signed delivery."""
from copy import deepcopy
from dataclasses import replace
from hashlib import sha256
import json

import pytest
from cios.applications.flora import integration_attestation as att, integration_control as control
from cios.applications.flora import integration_subject_binding as subjects, integration_subject_commission as commission
from cios.applications.flora.blueprint_import.lifecycle import ImportLifecycleService
from cios.applications.flora.blueprint_import.registry import BlueprintPackageRegistry
from cios.applications.flora.enterprise_canvas.access import EnterpriseCanvasAccessRepository
from cios.applications.flora.security_store import COOKIE
from tools.research import groe_factory_reviewer as reviewer
from tests.test_groe_li5_automatic_promotion import login,snapshot
from tests.test_groe_li6_keyless import keyless,bundle,isolated,authority,provider,raw
from tests.test_groe_public_subject_binding import setup

pytestmark=pytest.mark.real_security_boundary


def publish(monkeypatch,entries):
    trust=att.configured()
    payload=dict(schema=commission.SCHEMA,reviewer_sha=trust.workflow_sha,
                 source_authority_sha256=trust.source_pin,entries=entries)
    raw=json.dumps(payload)
    monkeypatch.setenv(commission.PLAN_ENV,raw)
    monkeypatch.setenv(commission.PIN_ENV,sha256(raw.encode()).hexdigest())
    return payload


def baseline(isolated,policy):
    store,pkg,*_=isolated
    repo=EnterpriseCanvasAccessRepository();record=repo.get(pkg.identity.enterprise_id)
    # Synthetic accepted baseline metadata, not a live identity or canonical write.
    identity={'public_subject_id':'verified-public-123','name':policy['subject'],'type':'enterprise',
              'scope':'Explicit legal reporting entity','evidence_url':'https://www.gov.uk/issuer',
              'evidence_sha256':'1'*64}
    BlueprintPackageRegistry().update_inspection(pkg.package_ref,dict(twin_id='fixture-twin',
        twin_type=identity['type'],primary_subject_id=identity['public_subject_id'],
        primary_subject_name=identity['name'],primary_subject_class=identity['type'],
        governed_scope=identity['scope'],canonical_owner=pkg.identity.enterprise_id))
    ImportLifecycleService().mark_promoted(pkg.import_run_id,record.owner_account,1)
    repo.save(replace(record,import_run_ids=(pkg.import_run_id,)))
    return identity


def prepare(isolated,keyless,monkeypatch,lane):
    g,rows,config,private,args,sent,token=setup(keyless,monkeypatch,lane)
    monkeypatch.delenv(subjects.BINDINGS_ENV);monkeypatch.delenv(subjects.PIN_ENV)
    identity=baseline(isolated,private['policy'])
    entry={'policy':private['policy'],'identity':identity}
    publish(monkeypatch,[entry])
    human,csrf=login(isolated[0]); headers={'Cookie':COOKIE+'='+human}
    return g,rows,config,args,entry,headers,csrf


@pytest.mark.parametrize('lane',['monetary','structured'])
def test_bind_once_then_existing_signed_policy_promotion_and_replay(isolated,bundle,keyless,monkeypatch,lane):
    g,rows,config,args,entry,headers,csrf=prepare(isolated,keyless,monkeypatch,lane)
    before=snapshot()
    assert reviewer.run([g],rows,config,mode='proposal',**args)['outcomes']=={'hold_or_denied':1}
    plan=commission.preview(headers)
    assert plan['matched']==plan['total']==1
    assert 'Connect 1 existing twin lanes' in control.render(headers)
    with pytest.raises(PermissionError):commission.approve(headers,csrf,'0'*64)
    with pytest.raises(PermissionError):commission.approve(headers,'forged',plan['digest'])
    with pytest.raises(PermissionError):commission.approve({},csrf,plan['digest'])
    assert commission.approve(headers,csrf,plan['digest'])=={'bindings':1,'canonical_mutations':0,'promotion_authority':False}
    assert snapshot()==before
    assert commission.preview(headers)['matched']==0
    marker=subjects.marker(entry['policy']);binding,_=subjects._configured(marker)
    assert reviewer.run([g],rows,config,mode='proposal',**args)['outcomes']=={'awaiting_owner_activation':1}
    with isolated[0].transaction() as db:
        rec=control._get(db,binding['policy_id'])
    assert rec['state']=='pending' and snapshot()==before
    control.owner_action(headers,csrf,'activate',binding['policy_id'],rec['proposal']['plan_digest'])
    assert reviewer.run([g],rows,config,mode='deliver',**args)['outcomes']=={'promoted':1}
    after=snapshot()
    assert reviewer.run([g],rows,config,mode='deliver',**args)['outcomes']=={'replayed':1}
    assert snapshot()==after
    revocation=commission.revocation_preview(headers)
    assert revocation['count']==1
    assert commission.revoke(headers,csrf,revocation['digest'])['bindings_revoked']==1
    assert reviewer.run([g],rows,config,mode='deliver',**args)['outcomes']=={'hold_or_denied':1}
    assert snapshot()==after and commission.preview(headers)['matched']==0


@pytest.mark.parametrize('fault',['wrong_public_id','wrong_scope','wrong_type','wrong_name','not_current','wrong_pin','duplicate','stale_plan'])
def test_binding_holds_for_ambiguous_or_changed_identity(isolated,bundle,keyless,monkeypatch,fault):
    g,rows,config,args,entry,headers,csrf=prepare(isolated,keyless,monkeypatch,'monetary')
    before=snapshot(); original=commission.preview(headers)
    altered=deepcopy(entry)
    if fault=='wrong_public_id':altered['identity']['public_subject_id']='different'
    elif fault=='wrong_scope':altered['identity']['scope']='different'
    elif fault=='wrong_type':altered['identity']['type']='industry'
    elif fault=='wrong_name':altered['identity']['name']='different'
    elif fault=='not_current':ImportLifecycleService().mark_superseded(isolated[1].import_run_id,'synthetic-human','different')
    elif fault=='wrong_pin':monkeypatch.setenv(commission.PIN_ENV,'0'*64)
    elif fault=='duplicate':publish(monkeypatch,[entry,entry])
    elif fault=='stale_plan':altered['identity']['evidence_sha256']='2'*64
    if fault not in ('not_current','wrong_pin','duplicate'):publish(monkeypatch,[altered])
    with pytest.raises((PermissionError,ValueError)):commission.approve(headers,csrf,original['digest'])
    assert reviewer.run([g],rows,config,mode='proposal',**args)['outcomes']=={'hold_or_denied':1}
    assert snapshot()==before


def test_recheck_governed_current_identity_after_approval(isolated,bundle,keyless,monkeypatch):
    g,rows,config,args,entry,headers,csrf=prepare(isolated,keyless,monkeypatch,'monetary')
    plan=commission.preview(headers);commission.approve(headers,csrf,plan['digest'])
    BlueprintPackageRegistry().update_inspection(isolated[1].package_ref,{'primary_subject_id':'changed-public-id'})
    with pytest.raises((PermissionError,ValueError)):subjects._configured(subjects.marker(entry['policy']))
    assert reviewer.run([g],rows,config,mode='proposal',**args)['outcomes']=={'hold_or_denied':1}

def test_identity_link_reusable_for_new_reviewed_policy_without_grant(isolated,bundle,keyless,monkeypatch):
    g,rows,config,args,entry,headers,csrf=prepare(isolated,keyless,monkeypatch,'monetary')
    commission.approve(headers,csrf,commission.preview(headers)['digest'])
    old,_=subjects._configured(subjects.marker(entry['policy']))
    # New finite public policy may route to the same already-approved identity,
    # but never reuses the old grant or creates a new standing policy row.
    revised=deepcopy(entry);revised['policy']['proposal_group']='e'*64
    publish(monkeypatch,[revised]); current,_=subjects._configured(subjects.marker(revised['policy']))
    assert old['scope']==current['scope'] and old['policy_id']!=current['policy_id']
    with isolated[0].transaction() as db:
        assert control._get(db,current['policy_id']) is None
    with pytest.raises((PermissionError,ValueError)): subjects._configured(subjects.marker(entry['policy']))

def test_one_owner_decision_connects_all_six_industries(isolated,bundle,keyless,monkeypatch):
    from cios.applications.flora.blueprint_import.models import ImportRunRecord
    from cios.applications.flora.blueprint_import.runs import ImportRunRepository
    from cios.applications.flora.enterprise_canvas.access import EnterpriseCanvasAccessRecord
    from cios.applications.flora.storage import atomic_write_json
    from tests.test_groe_li6_factory_delivery import example
    from tests.test_groe_li8_factory_reviewer import catalogued
    from tools.research.groe_factory_inventory import SECTORS
    store,pkg,*_=isolated
    entries=[];ids=[]
    for n,sector in enumerate(SECTORS):
        g,_,p,_=example(sector)
        policy,_=catalogued(g,p)
        for k in ('scope','policy_id'):policy.pop(k)
        name='Synthetic '+sector;enterprise='owned-'+sector;ids.append(enterprise)
        policy['subject']=name
        identity=dict(public_subject_id='verified-public-'+sector,name=name,type='enterprise',
                      scope='Exact reporting entity '+sector,evidence_url='https://www.gov.uk/issuer-'+sector,
                      evidence_sha256=str(n+1)*64)
        entries.append(dict(policy=policy,identity=identity))
        run='approved-run-'+sector;ref='package-'+sector;ch=str(n+1)*64
        package=replace(pkg,package_ref=ref,package_sha256=ch,import_run_id=run,
                        identity=replace(pkg.identity,enterprise_id=enterprise),
                        package_inspection=dict(twin_id='twin-'+sector,twin_type='enterprise',
                            primary_subject_id=identity['public_subject_id'],primary_subject_name=name,
                            primary_subject_class='enterprise',governed_scope=identity['scope'],canonical_owner=enterprise))
        atomic_write_json(BlueprintPackageRegistry()._path_for_ref(ref),package.to_dict())
        ImportRunRepository().save(ImportRunRecord('1.0',run,ref,ch,'received','synthetic-human','2026-01-01','2026-01-01'))
        ImportLifecycleService().mark_promoted(run,'synthetic-human',1)
        EnterpriseCanvasAccessRepository().save(EnterpriseCanvasAccessRecord('1.0','canvas-'+sector,enterprise,
            'synthetic-workspace','synthetic-human',import_run_ids=(run,),
            acl=({'principal_id':'synthetic-human','role':'owner','grant_source':'explicit-test-binding'},)))
    # Explicit test-only scope; production never creates or changes membership.
    with store.transaction() as db:
        db.execute('UPDATE memberships SET enterprises=? WHERE user_id=? AND workspace_id=?',
                   (json.dumps(ids),'synthetic-human','synthetic-workspace'))
    publish(monkeypatch,entries)
    token,csrf=login(store);headers={'Cookie':COOKIE+'='+token}
    before=snapshot();plan=commission.preview(headers)
    assert plan['matched']==plan['total']==6
    assert commission.approve(headers,csrf,plan['digest'])=={'bindings':6,'canonical_mutations':0,'promotion_authority':False}
    assert sorted([subjects._configured(subjects.marker(e['policy']))[0]['scope']['enterprise_id'] for e in entries])==sorted(ids)
    assert snapshot()==before and commission.preview(headers)['matched']==0
    # Actual existing owner membership revoked for one target: no route to it.
    with store.transaction() as db:
        db.execute('UPDATE memberships SET enterprises=? WHERE user_id=? AND workspace_id=?',
                   (json.dumps(ids[1:]),'synthetic-human','synthetic-workspace'))
    with pytest.raises(PermissionError):subjects._configured(subjects.marker(entries[0]['policy']))
    assert subjects._configured(subjects.marker(entries[1]['policy']))[0]['scope']['enterprise_id']==ids[1]

def test_native_binding_route_scope_csrf_origin_and_revoke(isolated,bundle,keyless,monkeypatch):
    from contextlib import closing
    from http.client import HTTPConnection
    from http.server import ThreadingHTTPServer
    from threading import Thread
    from urllib.parse import urlencode
    from cios.applications.flora.web.app import FloraWebHandler
    from cios.applications.flora.security_web import CSRF_COOKIE
    g,rows,config,args,entry,headers,csrf=prepare(isolated,keyless,monkeypatch,'monetary')
    monkeypatch.setenv('FLORA_PUBLIC_ORIGIN','https://groe.test')
    human=headers|{'Cookie':headers['Cookie']+'; '+CSRF_COOKIE+'='+csrf}
    formheaders=human|{'Content-Type':'application/x-www-form-urlencoded','Origin':'https://groe.test'}
    plan=commission.preview(human); fields={'csrf':csrf,'plan':plan['digest']}
    native=control.PATH+'/bind-portfolio'; revocation=control.PATH+'/revoke-bindings';before=snapshot()
    with ThreadingHTTPServer(('127.0.0.1',0),FloraWebHandler) as server:
        thread=Thread(target=server.serve_forever,daemon=True);thread.start()
        def req(method,path,body=None,headers=None):
            with closing(HTTPConnection('127.0.0.1',server.server_port,timeout=20)) as conn:
                conn.request(method,path,body=body,headers=headers or {})
                response=conn.getresponse();return response.status,response.read()
        try:
            assert req('GET',control.PATH)[0]==403
            assert req('POST',native,urlencode(fields),{'Content-Type':'application/x-www-form-urlencoded'})[0]==403
            assert req('POST',native,urlencode(fields|{'csrf':'invalid'}),formheaders)[0]==403
            assert req('POST',native,urlencode(fields|{'plan':'0'*64}),formheaders)[0]==403
            assert req('POST',native,urlencode(fields|{'scope':'forged'}),formheaders)[0]==403
            assert req('POST',native,urlencode(fields),formheaders|{'Origin':'https://other.test'})[0]==403
            code,page=req('GET',control.PATH,headers=human)
            assert code==200 and native.encode() in page and b'Connect 1 existing twin lanes' in page
            assert b'synthetic-enterprise' not in page
            assert req('POST',native,urlencode(fields),formheaders)[0] in (302,303)
            assert snapshot()==before
            rev={'csrf':csrf,'plan':commission.revocation_preview(human)['digest']}
            assert req('POST',revocation,urlencode(rev|{'scope':'forged'}),formheaders)[0]==403
            assert req('POST',revocation,urlencode(rev),formheaders)[0] in (302,303)
            assert snapshot()==before
            assert reviewer.run([g],rows,config,mode='proposal',**args)['outcomes']=={'hold_or_denied':1}
        finally:
            server.shutdown();thread.join()
