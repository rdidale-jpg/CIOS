"""Local synthetic proofs: same reviewer, independent catalogue/mode, no grants."""
from copy import deepcopy
from dataclasses import asdict
from hashlib import sha256
import json
from urllib.error import HTTPError
import pytest
from cios.applications.flora import integration_attestation as att
from cios.applications.flora import integration_workload_handshake as hs
from cios.applications.flora import integration_workload_identity as identity_api
from cios.applications.flora import integration_control as control
from cios.applications.flora import integration_subject_commission as commission
from tools.research import groe_factory_reviewer as reviewer
from tools.research.groe_factory_identity import HANDSHAKE_URL
from tests.test_groe_li8_identity_proof import identity
from tests.test_groe_li8_factory_reviewer import scenario
from tests.test_groe_li6_factory_delivery import CHECKPOINT,BLOB
from tests.test_groe_li6_keyless import keyless,bundle,isolated,authority,provider,raw
from tests.test_groe_li8_portfolio_subject_commission import prepare
from tests.test_groe_li5_automatic_promotion import snapshot

pytestmark=pytest.mark.real_security_boundary
COMMIT="e"*40
SUBJECT="repo:rdidale-jpg/CIOS:ref:refs/heads/main"

def set_pin(monkeypatch,digest,mode="proposal"):
    monkeypatch.setenv(att.CATALOGUE_COMMIT_ENV,COMMIT)
    monkeypatch.setenv(att.CATALOGUE_SHA_ENV,digest)
    monkeypatch.setenv(att.SCHEDULE_ENV,mode)
    return {"commit":COMMIT,"sha256":digest}

def public_scenario():
    entries,config=scenario()
    config.update(schema=reviewer.PUBLIC_SCHEMA,legacy_reviews=[])
    for p in config["policies"]:
        p.pop("scope");p.pop("policy_id")
    return entries,config

def provisioned(identity,monkeypatch,digest):
    old,token,keys,now=identity
    ctx=identity_api.ScheduledConfigurationContext(old.reviewer_sha,old.main_sha,old.run_id,old.run_attempt)
    for k,v in {att.MODE_ENV:att.MODE,att.WORKFLOW_ENV:ctx.reviewer_sha,att.SUBJECT_ENV:SUBJECT,att.SOURCE_ENV:"d"*64,
                "GITHUB_EVENT_NAME":"schedule","GITHUB_REPOSITORY":att.REPO,"GITHUB_REPOSITORY_ID":att.REPO_ID,
                "GITHUB_REF":"refs/heads/main","GITHUB_SHA":ctx.main_sha,"GITHUB_RUN_ID":ctx.run_id,
                "GITHUB_RUN_ATTEMPT":ctx.run_attempt}.items():
        monkeypatch.setenv(k,v)
    pin=set_pin(monkeypatch,digest)
    def sign(**changes):return token(**({"aud":ctx.audience(),"event_name":"schedule"}|changes))
    def request(**changes):
        return att.canonical({"token":sign(**changes),"context":asdict(ctx),"purpose":"portfolio_configuration"})
    return ctx,sign,request,keys,now,pin

def test_same_reviewer_read_only_mode_and_pin_changes(identity,monkeypatch):
    ctx,sign,request,keys,now,pin=provisioned(identity,monkeypatch,"f"*64)
    def go(**changes):return hs.handshake(request(**changes),deployed_sha=ctx.main_sha,keys=keys,now=now)
    one=go()
    assert one=={"status":"workload_identity_verified","purpose":"portfolio_configuration",
                 "reviewer_sha":ctx.reviewer_sha,"deployment_sha":ctx.main_sha,
                 "run_id":ctx.run_id,"run_attempt":ctx.run_attempt,"mode":"proposal",
                 "catalogue":pin,"production_authority":False,"canonical_mutations":0}
    second_pin=set_pin(monkeypatch,"a"*64,"deliver")
    assert go()==one|{"mode":"deliver","catalogue":second_pin}
    for changes in ({"aud":identity[0].audience()},{"event_name":"push"},{"job_workflow_sha":"1"*40},
                    {"sub":"repo:other/CIOS:ref:refs/heads/main"},{"exp":1},
                    {"repository_owner_id":"1"}):
        assert go(**changes)==hs.DENIED
    assert hs.handshake(request(),deployed_sha="1"*40,keys=keys,now=now)==hs.DENIED
    monkeypatch.setenv(att.SCHEDULE_ENV,"disabled")
    assert go()==hs.DENIED
    monkeypatch.setenv(att.SCHEDULE_ENV,"proposal")
    monkeypatch.delenv(att.CATALOGUE_SHA_ENV)
    assert go()==hs.DENIED
    # Old proof path never becomes a schedule/configuration path.
    token=sign()
    assert hs.handshake(att.canonical({"token":token,"context":asdict(ctx)}),deployed_sha=ctx.main_sha,keys=keys,now=now)==hs.DENIED

class Response:
    def __init__(self,url,body):self.url,self.body,self.status=url,body,200
    def __enter__(self):return self
    def __exit__(self,*a):pass
    def geturl(self):return self.url
    def getheader(self,key,default):return default
    def read(self,n):return self.body[:n]

class Client:
    def __init__(self,ctx,keys,now,raw_data,*,fault=None):
        self.ctx,self.keys,self.now,self.raw_data,self.fault=ctx,keys,now,raw_data,fault
        self.calls=[]
    def open(self,req,timeout):
        self.calls.append(req.full_url)
        if req.full_url==HANDSHAKE_URL:
            receipt=hs.handshake(req.data,deployed_sha=self.ctx.main_sha,keys=self.keys,now=self.now)
            if receipt==hs.DENIED:raise HTTPError(req.full_url,403,"denied",None,None)
            return Response(req.full_url,att.canonical(receipt))
        assert req.full_url=="https://raw.githubusercontent.com/"+att.REPO+"/"+COMMIT+"/tools/research/groe_public_review_catalogue.json"
        return Response(req.full_url,self.raw_data if self.fault is None else self.raw_data+b" ")

def test_all_six_industries_use_same_review_identity_in_both_phases(identity,monkeypatch):
    entries,config=public_scenario(); data=att.canonical(config)
    ctx,sign,request,keys,now,pin=provisioned(identity,monkeypatch,sha256(data).hexdigest())
    groups=[g for g,r,p,c in entries]; rows={g.digest:(r,BLOB) for g,r,p,c in entries}
    originals={p.sources[0].pair:c for g,r,p,c in entries}
    client=Client(ctx,keys,now,data)
    def load():
        return reviewer.managed_schedule_configuration(request_token=lambda audience:sign(aud=audience),
                    opener=client,reviewer_sha=ctx.reviewer_sha)
    for phase in ("proposal","deliver"):
        monkeypatch.setenv(att.SCHEDULE_ENV,phase)
        mode,approved,commitment=load()
        assert (mode,approved,commitment)==(phase,config,pin)
        captured=[]
        def submit(packet):
            captured.append(packet["review"]["public_subject"]["sector"])
            if mode=="proposal":
                assert packet["offer"] is not None
                return {"status":"awaiting_owner_activation","promoted_groups":0,"canonical_mutations":0}
            assert packet["offer"] is None
            return {"status":"promoted","promoted_groups":1,"canonical_mutations":2}
        result=reviewer.run(groups,rows,approved,checkpoint=CHECKPOINT,mode=mode,
                    read_original=lambda u,h:originals[u,h],submit_reviewed=submit,rotation=0)
        assert len(set(captured))==6
        assert result["outcomes"]==({"awaiting_owner_activation":6} if mode=="proposal" else {"promoted":6})
    with pytest.raises(ValueError):
        reviewer.managed_schedule_configuration(request_token=lambda audience:sign(aud=audience),
                    opener=Client(ctx,keys,now,data,fault="changed_digest"),reviewer_sha=ctx.reviewer_sha)
    monkeypatch.setenv(att.SCHEDULE_ENV,"disabled")
    client.calls.clear()
    assert load()==("dry",None,None)
    assert client.calls==[HANDSHAKE_URL]  # no catalogue fetch on denial.

def test_active_signed_catalogue_check_and_real_isolated_append_replay(isolated,bundle,keyless,monkeypatch):
    g,rows,config,args,entry,headers,csrf=prepare(isolated,keyless,monkeypatch,"monetary")
    _,token,_=keyless
    pin=set_pin(monkeypatch,sha256(att.canonical(config)).hexdigest())
    initial=snapshot()
    plan=commission.preview(headers)
    assert commission.approve(headers,csrf,plan["digest"])["bindings"]==1
    sent=[]
    def send(packet):
        packet["review"][att.CATALOGUE_BINDING]=pin
        packet["attestation"]=token(packet,event_name="schedule")
        sent.append(deepcopy(packet))
        return control.submit(raw(packet))
    args=args|{"submit_reviewed":send}
    assert reviewer.run([g],rows,config,mode="proposal",**args)["outcomes"]=={"awaiting_owner_activation":1}
    assert snapshot()==initial
    # A current exact proposal can be accepted only by the authenticated owner.
    from cios.applications.flora import integration_subject_binding as subjects
    binding,_=subjects._configured(subjects.marker(entry["policy"]))
    with isolated[0].transaction() as db: rec=control._get(db,binding["policy_id"])
    old_digest=rec["proposal"]["plan_digest"]
    # An independently approved replacement catalogue must invalidate the
    # pending owner decision. The exact same eligible proposal can refresh
    # automatically, before the single authenticated approval.
    monkeypatch.setenv(att.CATALOGUE_SHA_ENV,"9"*64)
    with pytest.raises(PermissionError):
        control.owner_action(headers,csrf,"activate",binding["policy_id"],old_digest)
    pin={"commit":COMMIT,"sha256":"9"*64}
    assert reviewer.run([g],rows,config,mode="proposal",**args)["outcomes"]=={"awaiting_owner_activation":1}
    with isolated[0].transaction() as db: rec=control._get(db,binding["policy_id"])
    assert rec["proposal"]["plan_digest"]!=old_digest and rec["proposal"]["catalogue"]==pin
    control.owner_action(headers,csrf,"activate",binding["policy_id"],rec["proposal"]["plan_digest"])
    # The phase changes, not the reviewer or Source authority.
    monkeypatch.setenv(att.SCHEDULE_ENV,"deliver")
    assert reviewer.run([g],rows,config,mode="deliver",**args)["outcomes"]=={"promoted":1}
    after=snapshot(); assert after!=initial
    assert reviewer.run([g],rows,config,mode="deliver",**args)["outcomes"]=={"replayed":1}
    assert snapshot()==after
    # Old catalogue and missing pin are denied even with a newly signed JWT.
    packet=deepcopy(sent[-1])
    monkeypatch.setenv(att.CATALOGUE_SHA_ENV,"a"*64)
    packet["attestation"]=token(packet,event_name="schedule")
    assert control.submit(raw(packet))["status"]=="hold_or_denied"
    monkeypatch.setenv(att.CATALOGUE_SHA_ENV,pin["sha256"])
    packet["review"].pop(att.CATALOGUE_BINDING)
    packet["attestation"]=token(packet,event_name="schedule")
    assert control.submit(raw(packet))["status"]=="hold_or_denied"
    assert snapshot()==after

def test_documented_issuer_backdate_is_not_extra_usable_lifetime(isolated,bundle,keyless,monkeypatch):
    import time
    packet,token,_=keyless
    packet=deepcopy(packet)
    packet["review"]["fact_lane"]="monetary"
    packet["review"]["public_subject"]={"fixture":"identity handled by the separate binding owner"}
    pin=set_pin(monkeypatch,"f"*64)
    packet["review"][att.CATALOGUE_BINDING]=pin
    now=int(time.time())
    def verify(**changes):
        return att.verify(token(packet,event_name="schedule",iat=now,nbf=now-600,exp=now+300,**changes),
                          packet["review"],packet["queue"],packet["offer"],now=now)
    proof=verify()
    assert proof.catalogue==att.catalogue_pin() and proof.expires==now+300
    for claims in ({"nbf":now-601},{"iat":now-601,"nbf":now-601,"exp":now+1},
                   {"exp":now},{"exp":now+601},{"nbf":now+31}):
        context={"iat":now,"nbf":now-600,"exp":now+300}|claims
        with pytest.raises(att.AttestationHold):
            att.verify(token(packet,event_name="schedule",**context),packet["review"],packet["queue"],packet["offer"],now=now)
    monkeypatch.setenv(att.CATALOGUE_SHA_ENV,"1"*64)
    with pytest.raises(att.AttestationHold):
        proof.check("review",packet["review"])


def test_native_handshake_configuration_is_signed_only_and_no_delivery(identity,monkeypatch):
    from contextlib import closing
    from http.client import HTTPConnection
    from http.server import ThreadingHTTPServer
    from threading import Thread
    from cios.applications.flora.web import app
    ctx,sign,request,keys,now,pin=provisioned(identity,monkeypatch,"f"*64)
    monkeypatch.setattr(app,"_public_code_revision",lambda:ctx.main_sha)
    monkeypatch.setattr(att,"fetch_jwks",lambda:keys)
    monkeypatch.setattr(control,"submit",lambda *_:pytest.fail("read-only configuration request must never call delivery"))
    with ThreadingHTTPServer(("127.0.0.1",0),app.FloraWebHandler) as server:
        thread=Thread(target=server.serve_forever,daemon=True);thread.start()
        def send(body,extra=None):
            with closing(HTTPConnection("127.0.0.1",server.server_port,timeout=5)) as connection:
                connection.request("POST",hs.PATH,body=body,headers={"Content-Type":"application/json"}|(extra or {}))
                response=connection.getresponse()
                return response.status,json.loads(response.read())
        try:
            status,receipt=send(request())
            assert status==200 and receipt["catalogue"]==pin and receipt["canonical_mutations"]==0
            for extra in ({"Cookie":"session=fake"},{"Origin":"https://groe.test"},{"Authorization":"Bearer fake"}):
                assert send(request(),extra)[0]==403
            assert send(b"{}")[0]==403
            assert send(request(aud="urn:groe:li7:review:wrong"))[0]==403
            monkeypatch.setenv(att.SCHEDULE_ENV,"deliver")
            assert send(request())[1]["mode"]=="deliver"
        finally:
            server.shutdown();thread.join()


@pytest.mark.parametrize("phase",["proposal","deliver"])
def test_scheduled_main_uses_verified_managed_binding_even_with_historical_catalogue(monkeypatch,capsys,phase):
    from tools.research import groe_factory_research_feed as feed, groe_factory_delivery as factory
    entries,config=public_scenario()
    groups=[g for g,r,p,c in entries];rows={g.digest:(r,BLOB) for g,r,p,c in entries}
    originals={p.sources[0].pair:c for g,r,p,c in entries}
    pin={"commit":COMMIT,"sha256":sha256(att.canonical(config)).hexdigest()}
    for k,v in {"LI8_MODE":"scheduled","LI8_OPERATOR_CATALOGUE":"historical, not the current approved data",
                "LI8_LIVING_FEED":"true","GITHUB_EVENT_NAME":"schedule","GITHUB_REF":"refs/heads/main",
                "GITHUB_REPOSITORY_ID":att.REPO_ID,"GITHUB_RUN_NUMBER":"1"}.items():
        monkeypatch.setenv(k,v)
    monkeypatch.setattr(reviewer,"managed_schedule_configuration",lambda:(phase,config,pin))
    monkeypatch.setattr(feed,"fetch_head",lambda:CHECKPOINT)
    monkeypatch.setattr(feed,"inspect",lambda _:None)
    monkeypatch.setattr(feed,"route",lambda *_:({g.digest:CHECKPOINT for g in groups},None))
    monkeypatch.setattr(factory,"load_cycle_checkpoint",lambda _:(groups,rows))
    actual=reviewer.run
    monkeypatch.setattr(reviewer,"run",lambda *a,**kw:actual(*a,**kw,read_original=lambda u,h:originals[u,h]))
    seen=[]
    def submit(packet):
        assert packet["review"][att.CATALOGUE_BINDING]==pin
        assert (packet["offer"] is not None)==(phase=="proposal")
        seen.append(packet["review"]["public_subject"]["sector"])
        return ({"status":"awaiting_owner_activation","promoted_groups":0,"canonical_mutations":0}
                if phase=="proposal" else {"status":"promoted","promoted_groups":1,"canonical_mutations":2})
    monkeypatch.setattr(reviewer,"submit",submit)
    reviewer.main()
    assert len(set(seen))==6
    result=json.loads(capsys.readouterr().out)
    assert result["outcomes"]==({"awaiting_owner_activation":6} if phase=="proposal" else {"promoted":6})


def test_public_catalogue_scheduled_reviewer_without_server_auth_dependencies():
    """Exercise the real public catalogue and packet paths in a fresh worker.

    The LI-7 worker deliberately installs no server password/database stack.
    Full application test imports must not mask that deployment boundary.
    """
    import subprocess
    import sys
    from pathlib import Path
    from textwrap import dedent

    script = dedent("""
        import importlib.abc
        import sys

        blocked = ('argon2', 'cios.applications.flora.security_store',
                   'cios.applications.flora.mundara_users',
                   'cios.applications.flora.blueprint_import.automatic_promotion')

        class NoServerOwner(importlib.abc.MetaPathFinder):
            def find_spec(self, fullname, path=None, target=None):
                if any(fullname == prefix or fullname.startswith(prefix + '.')
                       for prefix in blocked):
                    raise AssertionError('Scheduled reviewer imported server-only ' + fullname)
        sys.meta_path.insert(0, NoServerOwner())

        from datetime import datetime, timedelta, timezone
        from hashlib import sha256
        import json
        from tools.research import groe_factory_reviewer as reviewer
        from tools.research import groe_factory_inventory as inv
        from cios.applications.flora.memory import structured_facts as vocabulary

        config = dict(schema=reviewer.PUBLIC_SCHEMA, policies=[], bindings=[], legacy_reviews=[])
        groups, rows, originals = [], {}, {}
        for sector in inv.SECTORS:
            subject, perimeter = 'Synthetic Public plc', 'Synthetic Group'
            period, basis, unit = '2025-01-01/2025-12-31', 'statutory', 'GBP million'
            source = dict(issuer=subject, scope=perimeter, period=period,
                          basis=basis, unit=unit, revenue=12)
            raw = json.dumps(source).encode()
            url, digest = 'https://www.gov.uk/synthetic-report', sha256(raw).hexdigest()
            gid = 'factory-' + sector
            row = dict(id=gid, enterprise=subject, classification='reported fact',
                       novelty='new_candidate', metrics=[dict(metric='revenue',
                       scope=perimeter, basis=basis, period=period, unit=unit, value=12)],
                       source_refs=[dict(source_id='S', location='Revenue')])
            path = inv.ROOT + '2026-12-30-run-60-' + sector + '-observations.json'
            result, errors = inv.inventory({path: dict(records=[row],
                                            sources=[dict(id='S', url=url, sha256=digest)])})
            assert not errors and len(result) == 1
            group = result[0]
            groups.append(group)
            rows[group.digest] = (row, '2' * 40)
            originals[url, digest] = raw
            config['policies'].append(dict(sector=sector, subject=subject,
                allowed_axes=[[perimeter, 'revenue', basis, 'actual', 'GBP']],
                max_atoms=20, confidence=90, valid_until=(datetime.now(timezone.utc)
                + timedelta(days=1)).isoformat().replace('+00:00', 'Z'),
                version=vocabulary.POLICY, lane='monetary', max_groups_per_cycle=2,
                proposal_group=group.digest))
            context = [[['issuer'], subject], [['scope'], perimeter], [['period'], period],
                       [['basis'], basis], [['unit'], unit]]
            config['bindings'].append(dict(sector=sector, subject=subject, field='revenue',
                scope=perimeter, period=period, basis=basis, unit=unit, kind='decimal',
                url=url, sha256=digest, format='json', selector=['revenue'], context=context,
                publisher=subject, published='2026-02-02', retrieved='2026-02-03',
                locator='Revenue row', label='Revenue', review_ref='synthetic-independent-review'))

        converted, markers = reviewer.public_catalogue(config)
        assert len(markers) == 6
        for phase in ('proposal', 'deliver'):
            captured = []
            def submit(packet):
                review = packet['review']
                captured.append(review['public_subject']['sector'])
                assert review['scope']['owner_id'] == 'public-review'
                assert review['scope']['workspace_id'] == 'public-review'
                assert 'attestation' not in packet
                assert (packet['offer'] is not None) == (phase == 'proposal')
                # No network or canonical writes: the synthetic receiver holds.
                return {'status': 'held', 'promoted_groups': 0, 'canonical_mutations': 0}
            result = reviewer.run(groups, rows, config, checkpoint='1' * 40, mode=phase,
                                  read_original=lambda u,h: originals[u,h],
                                  submit_reviewed=submit, rotation=0)
            assert set(captured) == set(inv.SECTORS)
            assert result['outcomes'] == {'held': 6}, result
        assert not any(name in sys.modules for name in blocked)
    """)
    subprocess.run([sys.executable, '-c', script], check=True,
                   cwd=Path(__file__).resolve().parents[1], timeout=60)
