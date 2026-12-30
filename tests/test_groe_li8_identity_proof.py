"""Read-only release-triggered proof, separate from production delivery."""
import base64
import time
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


def test_signature_tampering_and_duplicate_jwks_rejected(identity):
    ctx,token,jwks,now=identity
    original=token()
    tampered=original[:-10]+("A" if original[-10]!="A" else "B")+original[-9:]
    with pytest.raises(Exception):
        proof.verify_identity(tampered,ctx,keys=jwks,now=now)
    with pytest.raises(att.AttestationHold):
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
    workflow=Path(".github/workflows/groe-li7-review.yml").read_text()
    review,identity_job=workflow.split("\n  identity-proof:\n")
    assert "github.event_name == 'workflow_dispatch' && !inputs.identity_proof" in review
    assert "github.event_name == 'push' && inputs.identity_proof && !inputs.deliver && !inputs.proposal && !inputs.portfolio" in identity_job
    assert "groe_factory_identity" in identity_job
    assert "secrets." not in identity_job and "groe_factory_reviewer" not in identity_job
    assert "groe_li7_reviewer" not in identity_job and "research checkpoint" not in identity_job
    assert "FLORA_LI7" not in identity_job and "GROE_LI" not in identity_job


def test_caller_push_only_identity_path_and_immutable_pin():
    workflow=Path(".github/workflows/groe-li7-dispatch.yml").read_text()
    import re
    pre,identity_job=workflow.split("\n  identity-proof:\n")
    assert "  push:\n    branches: [main]\n    paths:" in pre and "  schedule:" not in workflow
    assert pre.count("github.event_name == 'workflow_dispatch'")==2
    assert "github.event_name == 'push'" in identity_job
    assert "identity_proof: true" in identity_job and "secrets:" not in identity_job
    assert not any(x in identity_job for x in ("deliver:","proposal:","portfolio:","window:"))
    pins=re.findall(r"groe-li7-review.yml@([a-f0-9]{40})",workflow)
    assert len(pins)==3 and pins[0]=="c9fcf17c7e7bec34006ed1d2ecd06950921f6b1d" and pins[1]==pins[2]
