"""Real RSA signed proof, isolated HTTP handler, zero authority or writes."""
from dataclasses import asdict
import json
from contextlib import closing
from http.client import HTTPConnection
from http.server import ThreadingHTTPServer
from threading import Thread
import pytest
from cios.applications.flora import integration_workload_handshake as hs, integration_attestation as att
from tests.test_groe_li8_identity_proof import identity

def packet(ctx, token):
    return att.canonical({"context":asdict(ctx),"token":token})

@pytest.fixture
def bound(identity,monkeypatch):
    ctx,token,keys,now=identity
    monkeypatch.setattr(hs,"REVIEWER_SHA",ctx.reviewer_sha)
    monkeypatch.setattr(att,"configured",lambda:pytest.fail("production authority consulted"))
    return ctx,token,keys,now

def test_signed_receipt_independent_of_production_and_source(bound):
    ctx,token,keys,now=bound
    expected={"status":"workload_identity_verified","reviewer_sha":ctx.reviewer_sha,
              "deployment_sha":ctx.main_sha,"run_id":ctx.run_id,"run_attempt":ctx.run_attempt,
              "production_authority":False,"canonical_mutations":0}
    assert hs.handshake(packet(ctx,token()),deployed_sha=ctx.main_sha,keys=keys,now=now)==expected
    # Replay cannot create new permissions, persistent state or writes.
    assert hs.handshake(packet(ctx,token()),deployed_sha=ctx.main_sha,keys=keys,now=now)==expected

@pytest.mark.parametrize("change",[
    {"sub":"repo:other/CIOS:ref:refs/heads/main"},
    {"repository_id":"13"},{"job_workflow_sha":"c"*40},{"event_name":"workflow_dispatch"},
    {"aud":"urn:groe:li7:review:invalid"},{"exp":1},{"runner_environment":"self-hosted"},
    {"repository_owner_id":"123"},{"nbf":1},
])
def test_mismatched_identity_denied(bound,change):
    ctx,token,keys,now=bound
    assert hs.handshake(packet(ctx,token(**change)),deployed_sha=ctx.main_sha,keys=keys,now=now)==hs.DENIED

def test_wrong_deployment_or_pin_or_packet_denied(bound,monkeypatch):
    ctx,token,keys,now=bound
    raw=packet(ctx,token())
    assert hs.handshake(raw,deployed_sha="c"*40,keys=keys,now=now)==hs.DENIED
    for invalid in (b"{}",b'{"token":"x","token":"y"}',b"x"*20001,
                    att.canonical({"token":token(),"context":asdict(ctx),"scope":"fixture"})):
        assert hs.handshake(invalid,deployed_sha=ctx.main_sha,keys=keys,now=now)==hs.DENIED
    monkeypatch.setattr(hs,"REVIEWER_SHA","c"*40)
    assert hs.handshake(raw,deployed_sha=ctx.main_sha,keys=keys,now=now)==hs.DENIED

def test_actual_http_proof_route_denies_browser_and_cannot_call_delivery(bound,monkeypatch):
    from cios.applications.flora.web import app
    from cios.applications.flora import integration_control as control
    ctx,token,keys,now=bound
    monkeypatch.setattr(app,"_public_code_revision",lambda:ctx.main_sha)
    monkeypatch.setattr(att,"fetch_jwks",lambda:keys)
    monkeypatch.setattr(control,"submit",lambda *_:pytest.fail("proof must never call delivery"))
    raw=packet(ctx,token())
    with ThreadingHTTPServer(("127.0.0.1",0),app.FloraWebHandler) as server:
        worker=Thread(target=server.serve_forever,daemon=True);worker.start()
        def req(path,body=raw,headers=None):
            with closing(HTTPConnection("127.0.0.1",server.server_port,timeout=10)) as c:
                c.request("POST",path,body=body,headers=headers or {"Content-Type":"application/json"})
                r=c.getresponse()
                return r.status,r.read()
        try:
            status,body=req(hs.PATH)
            assert status==200 and json.loads(body)["status"]=="workload_identity_verified"
            assert json.loads(body)["canonical_mutations"]==0
            for extra in ({"Cookie":"session=fixture"},{"Origin":"https://groe.test"},{"Authorization":"Bearer fixture"},
                          {"Content-Type":"text/plain"}):
                assert req(hs.PATH,headers={"Content-Type":"application/json"}|extra)[0]==403
            assert req(hs.PATH+"?x=1")[0]==403
            assert req(hs.PATH,b"{}")[0]==403
        finally:
            server.shutdown()
            worker.join(timeout=5)

def test_exact_additive_successor_and_reviewed_shared_reviewer_pin():
    from pathlib import Path
    from hashlib import sha256
    from subprocess import check_output
    from tools.research import groe_workload_handshake_evolution as evolution
    current=Path(evolution.APP_PATH).read_bytes()
    old=check_output(["git","show",evolution.BASE+":"+evolution.APP_PATH])
    assert evolution.predecessor(evolution.APP_PATH,current)==old
    tampered=current+b"\n# unreviewed modification\n"
    assert evolution.predecessor(evolution.APP_PATH,tampered)==tampered
    from tools.research import groe_commissioning_owner_evolution as commissioning
    from tools.research import groe_portfolio_owner_evolution as portfolio
    from tools.research import groe_joint_owner_evolution as joint
    from tools.research import groe_industry_owner_evolution as industry
    from tools.research import groe_managed_activation_owner_evolution as managed
    from tools.research import groe_reviewer_isolation_owner_evolution as isolation
    from tools.research import groe_renewable_portfolio_owner_evolution as renewable
    from tools.research import groe_operator_commission_owner_evolution as operator
    from tools.research import groe_inventory_receipt_evolution as inventory
    from tools.research import groe_on_demand_owner_evolution as on_demand
    for p,h in evolution.COMPANIONS.items():
        assert sha256(check_output(["git","show",commissioning.PREDECESSOR+":"+p])).hexdigest()==h
        assert sha256(check_output(["git","show",commissioning.APPROVED_HEAD+":"+p])).hexdigest()==commissioning.PINS[p]
        historical=check_output(["git","show",portfolio.APPROVED_HEAD+":"+p])
        if p==portfolio.DISPATCH:
            historical=historical.replace(commissioning.REVIEWER.encode(),portfolio.REVIEWER.encode())
        assert sha256(historical).hexdigest()==portfolio.PINS[p]
        assert sha256(check_output(["git","show",industry.BASE+":"+p])).hexdigest()==joint.PINS[p]
        assert sha256(check_output(["git","show",managed.BASE+":"+p])).hexdigest()==industry.PINS[p]
        assert sha256(check_output(["git","show",isolation.BASE+":"+p])).hexdigest()==managed.PINS[p]
        assert sha256(check_output(["git","show",renewable.BASE+":"+p])).hexdigest()==isolation.PINS[p]
        assert sha256(check_output(['git','show',operator.BASE+':'+p])).hexdigest()==renewable.PINS[p]
        assert sha256(inventory.predecessor(p,on_demand.predecessor(p,check_output(['git','show','d2020ec7555f55a96ffe81861b2c459faafb3988:'+p])))).hexdigest()==operator.PINS[p]
    caller=check_output(["git","show",commissioning.PREDECESSOR+":.github/workflows/groe-li7-dispatch.yml"]).decode()
    assert caller.count("groe-li7-review.yml@"+hs.REVIEWER_SHA)==2
    current=Path(".github/workflows/groe-li7-dispatch.yml").read_text()
    assert current.split("\n  identity-proof:\n")[1]==caller.split("\n  identity-proof:\n")[1]
    assert current.count("groe-li7-review.yml@"+hs.REVIEWER_SHA)==1
    assert hs.REVIEWER_SHA!="UNCONFIGURED"
