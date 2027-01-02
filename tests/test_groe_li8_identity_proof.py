"""Read-only release-triggered proof, separate from production delivery."""
from dataclasses import replace
import base64
import time
import subprocess
from pathlib import Path
import pytest
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import rsa,padding
from cios.applications.flora import integration_attestation as att
from tools.research import groe_factory_identity as proof


def b64(raw):
    return base64.urlsafe_b64encode(raw).decode().rstrip("=")


def number(n):
    return b64(n.to_bytes((n.bit_length()+7)//8,"big"))


@pytest.fixture(scope="module")
def identity():
    ctx=proof.Context("a"*40,"b"*40,"12345","1")
    key=rsa.generate_private_key(public_exponent=65537,key_size=2048)
    numbers=key.public_key().public_numbers()
    jwks={"keys":[dict(kid="fixture-key",kty="RSA",alg="RS256",use="sig",
        n=number(numbers.n),e=number(numbers.e))]}
    now=int(time.time())
    base=dict(iss=att.ISSUER,aud=ctx.audience(),sub="repo:rdidale-jpg/CIOS:ref:refs/heads/main",
        repository=att.REPO,repository_id=att.REPO_ID,repository_owner_id=att.OWNER_ID,
        ref="refs/heads/main",ref_type="branch",event_name="push",runner_environment="github-hosted",
        workflow_ref=att.CALLER,job_workflow_ref=att.WORKFLOW+"@"+ctx.reviewer_sha,
        job_workflow_sha=ctx.reviewer_sha,sha=ctx.main_sha,workflow_sha=ctx.main_sha,
        run_id=ctx.run_id,run_attempt=ctx.run_attempt,jti="fixture-proof",iat=now,nbf=now-1,exp=now+300)
    def token(**overrides):
        h=b64(att.canonical(dict(alg="RS256",typ="JWT",kid="fixture-key")))
        c=b64(att.canonical(base|overrides))
        sig=key.sign((h+"."+c).encode(),padding.PKCS1v15(),hashes.SHA256())
        return h+"."+c+"."+b64(sig)
    return ctx,token,jwks,now


def test_proof_verified_without_source_or_production_configuration(identity,monkeypatch):
    ctx,token,jwks,now=identity
    for key in (att.MODE_ENV,att.SUBJECT_ENV,att.WORKFLOW_ENV,att.SOURCE_ENV):
        monkeypatch.delenv(key,raising=False)
    monkeypatch.setattr(att,"configured",lambda:pytest.fail("production trust must not be consulted"))
    result=proof.verify_identity(token(),ctx,keys=jwks,now=now)
    assert result==dict(status="verified_github_workload_identity",issuer=att.ISSUER,
        subject="repo:rdidale-jpg/CIOS:ref:refs/heads/main",repository=att.REPO,repository_id=att.REPO_ID,
        owner_id=att.OWNER_ID,caller=att.CALLER,event="push",ref="refs/heads/main",
        reviewer_sha=ctx.reviewer_sha,main_sha=ctx.main_sha,run_id=ctx.run_id,run_attempt=ctx.run_attempt,
        production_delivery=False,source_authority="not_evaluated",production_trust="not_activated")
    assert not att.keyless_enabled()


@pytest.mark.parametrize("change",[
    {"iss":"https://untrusted.invalid"},{"aud":"urn:groe:li7:review:fake"},{"repository_id":"123"},
    {"repository_owner_id":"123"},{"repository":"other/repo"},{"ref":"refs/heads/research"},
    {"event_name":"workflow_dispatch"},{"event_name":"schedule"},{"runner_environment":"self-hosted"},
    {"workflow_ref":"untrusted"},{"job_workflow_ref":"untrusted"},{"job_workflow_sha":"c"*40},
    {"sha":"c"*40},{"workflow_sha":"c"*40},{"run_id":"987"},{"run_attempt":"2"},
    {"sub":"bad\nsubject"},{"sub":""},{"exp":1}
])
def test_wrong_identity_or_context_rejected(identity,change):
    ctx,token,jwks,now=identity
    with pytest.raises(att.AttestationHold):
        proof.verify_identity(token(**change),ctx,keys=jwks,now=now)


def test_documented_issuer_backdate_does_not_extend_freshness(identity):
    ctx,token,jwks,now=identity
    receipt=proof.verify_identity(token(nbf=now-600),ctx,keys=jwks,now=now)
    assert receipt["status"]=="verified_github_workload_identity"
    assert receipt["production_trust"]=="not_activated"
    for changes,label in [
        ({"nbf":now-601},"not_before"),
        ({"nbf":now+31},"not_before"),
        ({"iat":now+31},"issued_at"),
        ({"iat":now-601,"nbf":now-601,"exp":now+1},"issued_at"),
        ({"exp":now},"expiry"),
        ({"exp":now+601},"expiry"),
    ]:
        with pytest.raises(proof.ProofHold,match="^"+label+"$"):
            proof.verify_identity(token(**changes),ctx,keys=jwks,now=now)


def test_failure_stage_never_discloses_claim_or_exception_data(identity,monkeypatch,capsys):
    ctx,token,jwks,now=identity
    for k,v in {"GITHUB_EVENT_NAME":"push","GITHUB_REF":"refs/heads/main",
            "GITHUB_REPOSITORY_ID":att.REPO_ID,"GITHUB_REPOSITORY":att.REPO,
            "IDENTITY_REVIEWER_SHA":ctx.reviewer_sha,"GITHUB_SHA":ctx.main_sha,
            "GITHUB_RUN_ID":ctx.run_id,"GITHUB_RUN_ATTEMPT":ctx.run_attempt}.items():
        monkeypatch.setenv(k,v)
    secret="sensitive-token-or-exception"
    monkeypatch.setattr(proof,"request_token",lambda _:token(repository_id=secret))
    with pytest.raises(SystemExit) as failure:
        proof.main()
    assert str(failure.value)=="Read-only workload identity proof held at claim_repository_id; no token or live delivery"
    assert secret not in str(failure.value)
    def failing_request(_):
        raise RuntimeError(secret)
    monkeypatch.setattr(proof,"request_token",failing_request)
    with pytest.raises(SystemExit) as failure:
        proof.main()
    assert str(failure.value)=="Read-only workload identity proof held at issuer_token_request; no token or live delivery"
    assert secret not in str(failure.value)
    assert capsys.readouterr().out==""
    assert capsys.readouterr().err==""


def test_signature_tampering_and_duplicate_jwks_rejected(identity):
    ctx,token,jwks,now=identity
    original=token()
    tampered=original[:-10]+("A" if original[-10]!="A" else "B")+original[-9:]
    with pytest.raises(proof.ProofHold,match="^issuer_signature$"):
        proof.verify_identity(tampered,ctx,keys=jwks,now=now)
    with pytest.raises(proof.ProofHold,match="^issuer_key_selection$"):
        proof.verify_identity(original,ctx,keys={"keys":jwks["keys"]*2},now=now)


def test_real_identity_proof_cannot_be_repurposed_for_production(identity,monkeypatch):
    ctx,token,jwks,now=identity
    monkeypatch.setenv(att.MODE_ENV,att.MODE)
    monkeypatch.setenv(att.WORKFLOW_ENV,ctx.reviewer_sha)
    monkeypatch.setenv(att.SUBJECT_ENV,"repo:rdidale-jpg/CIOS:ref:refs/heads/main")
    monkeypatch.setenv(att.SOURCE_ENV,"c"*64)
    # First distinct proof audience; then even a hypothetical token with
    # the content-bound production audience still fails the push-event gate.
    for t in (token(),token(aud=att.audience({}, {}, None))):
        with pytest.raises(att.AttestationHold):
            att.verify(t,{}, {},None,keys=jwks,now=now)


def test_reusable_identity_job_cannot_use_delivery_or_research():
    from tools.research import groe_commissioning_owner_evolution as commissioning
    # Preserve historical proof-only contract and verify the identity job
    # remains byte-identical in the new exact scheduled counterpart.
    path=".github/workflows/groe-li7-review.yml"
    workflow=subprocess.check_output(["git","show",commissioning.PREDECESSOR+":"+path]).decode()
    current=Path(path).read_text()
    assert current.split("\n  identity-proof:\n")[1]==workflow.split("\n  identity-proof:\n")[1]
    review,identity_job=workflow.split("\n  identity-proof:\n")
    assert "github.event_name == 'workflow_dispatch' && !inputs.identity_proof" in review
    assert "(github.event_name == 'push' || github.event_name == 'workflow_dispatch') && inputs.identity_proof && !inputs.deliver && !inputs.proposal && !inputs.portfolio" in identity_job
    assert "groe_factory_identity" in identity_job
    assert "secrets." not in identity_job and "groe_factory_reviewer" not in identity_job
    assert "groe_li7_reviewer" not in identity_job and "research checkpoint" not in identity_job
    assert "FLORA_LI7" not in identity_job and "GROE_LI" not in identity_job


def test_caller_push_only_identity_path_and_immutable_pin():
    from tools.research import groe_commissioning_owner_evolution as commissioning
    path=".github/workflows/groe-li7-dispatch.yml"
    workflow=subprocess.check_output(["git","show",commissioning.PREDECESSOR+":"+path]).decode()
    import re
    pre,identity_job=workflow.split("\n  identity-proof:\n")
    assert "  push:\n    branches: [main]\n    paths:" in pre and "  schedule:" not in workflow
    assert pre.count("github.event_name == 'workflow_dispatch'")==2
    assert "github.event_name == 'push'" in identity_job
    assert "github.event_name == 'workflow_dispatch' && inputs.identity_proof && !inputs.deliver && !inputs.proposal && !inputs.portfolio" in identity_job
    assert pre.count("!inputs.identity_proof")==2
    assert "identity_proof: true" in identity_job and "secrets:" not in identity_job
    assert not any(x in identity_job for x in ("deliver:","proposal:","portfolio:","window:"))
    pins=re.findall(r"groe-li7-review.yml@([a-f0-9]{40})",workflow)
    assert len(pins)==3 and pins[0]=="c9fcf17c7e7bec34006ed1d2ecd06950921f6b1d"
    assert pins[1]==pins[2]
    current=Path(path).read_text()
    from tools.research import groe_on_demand_owner_evolution as on_demand
    from tools.research import groe_on_demand_syntax_evolution as syntax
    from hashlib import sha256 as sha256_current
    from tools.research import groe_certification_factory_evolution as certification
    current=certification.predecessor(path,current.encode()).decode()
    assert sha256_current(current.encode()).hexdigest() == syntax.PINS[path]
    assert current.split("\n  identity-proof:\n")[1]==identity_job
    current=on_demand.predecessor(path,current.encode()).decode()
    pre_new,identity_new=current.split("\n  identity-proof:\n")
    assert identity_new==identity_job
    assert pre_new.count("github.event_name == 'workflow_dispatch'")==2
    assert "  schedule:\n    - cron: \"20 * * * *\"" in pre_new
    scheduled=pre_new.split("\n  scheduled-portfolio:\n")[1]
    assert "github.event_name == 'schedule'" in scheduled
    assert "portfolio: true" in scheduled
    assert "inputs." not in scheduled
    assert not any(x in scheduled for x in ("deliver:","proposal:","identity_proof:","operator_scope:"))
    from tools.research import groe_portfolio_owner_evolution as portfolio
    from tools.research import groe_joint_owner_evolution as joint
    from tools.research import groe_industry_owner_evolution as industry
    from tools.research import groe_managed_activation_owner_evolution as managed
    from tools.research import groe_reviewer_isolation_owner_evolution as isolation
    from tools.research import groe_renewable_portfolio_owner_evolution as renewable
    from hashlib import sha256
    prior= subprocess.check_output(["git","show",commissioning.APPROVED_HEAD+":"+path]).decode()
    assert re.findall(r"groe-li7-review.yml@([a-f0-9]{40})",prior)==[pins[0],commissioning.REVIEWER,commissioning.REVIEWER,pins[2]]
    assert re.findall(r"groe-li7-review.yml@([a-f0-9]{40})",current)==[pins[0],renewable.REVIEWER,renewable.REVIEWER,pins[2]]
    historical=prior.replace(commissioning.REVIEWER,portfolio.REVIEWER)
    assert sha256(historical.encode()).hexdigest()==portfolio.PINS[path]
    joint_bytes=historical.replace(portfolio.REVIEWER,joint.REVIEWER)
    assert sha256(joint_bytes.encode()).hexdigest()==joint.PINS[path]
    industry_bytes=joint_bytes.replace(joint.REVIEWER,industry.REVIEWER)
    assert sha256(industry_bytes.encode()).hexdigest()==industry.PINS[path]
    assert industry_bytes==subprocess.check_output(["git","show",managed.BASE+":"+path]).decode()
    managed_bytes=industry_bytes.replace(industry.REVIEWER,managed.REVIEWER)
    assert managed_bytes==subprocess.check_output(["git","show",isolation.BASE+":"+path]).decode()
    assert sha256(managed_bytes.encode()).hexdigest()==managed.PINS[path]
    isolation_bytes=managed_bytes.replace(managed.REVIEWER,isolation.REVIEWER)
    assert isolation_bytes==subprocess.check_output(["git","show",renewable.BASE+":"+path]).decode()
    assert sha256(isolation_bytes.encode()).hexdigest()==isolation.PINS[path]
    assert current==isolation_bytes.replace(isolation.REVIEWER,renewable.REVIEWER)
    assert sha256(current.encode()).hexdigest()==renewable.PINS[path]

def test_manual_event_is_bound_and_cannot_deliver(identity,monkeypatch):
    ctx,token,jwks,now=identity
    manual=replace(ctx,event="workflow_dispatch")
    actual=token(event_name=manual.event,aud=manual.audience())
    receipt=proof.verify_identity(actual,manual,keys=jwks,now=now)
    assert receipt["event"]=="workflow_dispatch" and receipt["production_delivery"] is False
    with pytest.raises(proof.ProofHold):
        proof.verify_identity(actual,ctx,keys=jwks,now=now)
    with pytest.raises(proof.ProofHold):
        proof.verify_identity(token(),manual,keys=jwks,now=now)
    with pytest.raises(proof.ProofHold):
        proof.verify_identity(actual,replace(manual,event="schedule"),keys=jwks,now=now)
    monkeypatch.setenv(att.MODE_ENV,att.MODE)
    monkeypatch.setenv(att.WORKFLOW_ENV,ctx.reviewer_sha)
    monkeypatch.setenv(att.SUBJECT_ENV,receipt["subject"])
    monkeypatch.setenv(att.SOURCE_ENV,"c"*64)
    with pytest.raises(att.AttestationHold):
        att.verify(actual,{}, {},None,keys=jwks,now=now)
