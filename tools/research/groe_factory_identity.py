"""Read-only GitHub workload identity receipt, intentionally not a delivery token.

Runs exclusively in the exact immutable reviewer invoked by a main-branch
push or explicitly requested manual proof of the controlled caller. It has no Source catalogue, owner scope,
private API, archive or promotion endpoint. Its proof-only audience cannot
satisfy the existing production verifier. No protected runtime changes.
"""
from contextlib import contextmanager
from dataclasses import dataclass
import json
import os
import time
from urllib.parse import urlencode, urlsplit
from urllib.request import Request, build_opener

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from cios.applications.flora import integration_attestation as att

PROOF_PREFIX = "urn:groe:li8:identity-proof:"
# GitHub documents a 600-second nbf backdate (distinct from token age).
# Keep proof freshness and expiration independently bounded; never widen
# the existing production verifier. Only safe stage names enter the logs.
MAX_ISSUER_NBF_BACKDATE = 600


class ProofHold(att.AttestationHold):
    pass


@contextmanager
def stage(label):
    try:
        yield
    except ProofHold:
        raise
    except Exception:
        raise ProofHold(label) from None


def check(ok, label):
    with stage(label):
        att.require(ok)


@dataclass(frozen=True)
class Context:
    reviewer_sha: str
    main_sha: str
    run_id: str
    run_attempt: str
    event: str = "push"

    def validate(self):
        att.require(self.event in ("push","workflow_dispatch") and att.hex_value(self.reviewer_sha,40) and att.hex_value(self.main_sha,40)
                    and all(isinstance(x,str) and x.isascii() and x.isdigit()
                            and 0<len(x)<=24 for x in (self.run_id,self.run_attempt)))

    def audience(self):
        self.validate()
        return PROOF_PREFIX+att.digest([att.REPO_ID,att.OWNER_ID,att.CALLER,self.reviewer_sha,
                                        self.main_sha,self.run_id,self.run_attempt,self.event])


def verify_identity(token, context, *, keys=None, now=None):
    """Verify real signed workload claims with no Source or production policy.

    In particular, this establishes only the exact event in this context,
    not a schedule or production delivery. The exact observed subject is returned
    only after checking the signature and every fixed/current context field.
    """
    with stage("context"):
        att.require(type(context) is Context)
        context.validate()
    now=time.time() if now is None else now
    with stage("token_structure"):
        att.require(isinstance(token,str) and 0<len(token)<=att.MAX_TOKEN)
        encoded=token.split(".")
        att.require(len(encoded)==3)
        header,claims=(att._json(att._b64(x)) for x in encoded[:2])
        att.require(isinstance(header,dict) and isinstance(claims,dict))
    check(set(header)<={"alg","kid","typ","x5t","x5t#S256"}
          and header.get("alg")=="RS256" and header.get("typ","JWT")=="JWT"
          and isinstance(header.get("kid"),str) and 0<len(header["kid"])<=256, "token_header")
    expected={"iss":att.ISSUER,"aud":context.audience(),"repository":att.REPO,
              "repository_id":att.REPO_ID,"repository_owner_id":att.OWNER_ID,
              "ref":"refs/heads/main","ref_type":"branch","event_name":context.event,
              "runner_environment":"github-hosted","workflow_ref":att.CALLER,
              "job_workflow_ref":att.WORKFLOW+"@"+context.reviewer_sha,
              "job_workflow_sha":context.reviewer_sha,
              "sha":context.main_sha,"workflow_sha":context.main_sha,
              "run_id":context.run_id,"run_attempt":context.run_attempt}
    for k,v in expected.items():
        # k is from the fixed expected mapping, never a token-provided key.
        check(claims.get(k)==v, "claim_"+k)
    subject=claims.get("sub")
    check(isinstance(subject,str) and 0<len(subject)<=512 and all(32<=ord(x)<127 for x in subject), "subject")
    check(isinstance(claims.get("jti"),str) and 0<len(claims["jti"])<=128
          and all(type(claims.get(k)) is int for k in ("iat","nbf","exp")), "timestamp_structure")
    iat,nbf,exp=(claims[k] for k in ("iat","nbf","exp"))
    check(iat<=now+30 and now-iat<=att.MAX_TOKEN_AGE, "issued_at")
    check(nbf<=now+30 and iat-MAX_ISSUER_NBF_BACKDATE<=nbf<exp, "not_before")
    check(now<exp and 0<exp-iat<=att.MAX_TOKEN_AGE, "expiry")
    with stage("issuer_key_fetch"):
        jwks=att.fetch_jwks() if keys is None else keys
    with stage("issuer_key_selection"):
        att.require(isinstance(jwks,dict) and isinstance(jwks.get("keys"),list) and len(jwks["keys"])<=64)
        matched=[x for x in jwks["keys"] if isinstance(x,dict) and x.get("kid")==header["kid"]]
        att.require(len(matched)==1)
        key=matched[0]
        att.require(key.get("kty")=="RSA" and key.get("alg","RS256")=="RS256" and key.get("use","sig")=="sig")
        modulus=int.from_bytes(att._b64(key["n"]),"big")
        exponent=int.from_bytes(att._b64(key["e"]),"big")
        att.require(2048<=modulus.bit_length()<=4096 and exponent==65537)
        public_key=rsa.RSAPublicNumbers(exponent,modulus).public_key()
    with stage("issuer_signature"):
        public_key.verify(att._b64(encoded[2]),
            ".".join(encoded[:2]).encode("ascii"),padding.PKCS1v15(),hashes.SHA256())
    # No token, jti, private scope, Source value or permission in the receipt.
    return {"status":"verified_github_workload_identity","issuer":att.ISSUER,"subject":subject,
            "repository":att.REPO,"repository_id":att.REPO_ID,"owner_id":att.OWNER_ID,
            "caller":att.CALLER,"event":context.event,"ref":"refs/heads/main",
            "reviewer_sha":context.reviewer_sha,"main_sha":context.main_sha,
            "run_id":context.run_id,"run_attempt":context.run_attempt,
            "production_delivery":False,"source_authority":"not_evaluated",
            "production_trust":"not_activated"}


def request_token(audience):
    att.require(isinstance(audience,str) and audience.startswith(PROOF_PREFIX))
    url=os.environ["ACTIONS_ID_TOKEN_REQUEST_URL"]
    u=urlsplit(url)
    att.require(u.scheme=="https" and bool(u.hostname) and u.hostname.endswith(".actions.githubusercontent.com")
                and not u.username and not u.password and u.port in (None,443) and not u.fragment)
    endpoint=url+("&" if u.query else "?")+urlencode({"audience":audience})
    with build_opener(att._NoRedirect()).open(Request(endpoint,headers={
        "Authorization":"Bearer "+os.environ["ACTIONS_ID_TOKEN_REQUEST_TOKEN"],"Accept":"application/json"}),timeout=10) as r:
        att.require(r.status==200 and r.geturl()==endpoint)
        raw=r.read(att.MAX_TOKEN*2+1)
    att.require(0<len(raw)<=att.MAX_TOKEN*2)
    token=att._json(raw)["value"]
    att.require(isinstance(token,str) and 0<len(token)<=att.MAX_TOKEN)
    return token


def main():
    try:
        with stage("runner_context"):
            att.require(os.environ.get("GITHUB_EVENT_NAME") in ("push","workflow_dispatch") and os.environ.get("GITHUB_REF")=="refs/heads/main"
                        and os.environ.get("GITHUB_REPOSITORY_ID")==att.REPO_ID
                        and os.environ.get("GITHUB_REPOSITORY")==att.REPO)
            context=Context(os.environ["IDENTITY_REVIEWER_SHA"],os.environ["GITHUB_SHA"],
                            os.environ["GITHUB_RUN_ID"],os.environ["GITHUB_RUN_ATTEMPT"],os.environ["GITHUB_EVENT_NAME"])
            audience=context.audience()
        with stage("issuer_token_request"):
            token=request_token(audience)
        receipt=verify_identity(token,context)
        print(json.dumps(receipt,sort_keys=True))
    except ProofHold as hold:
        raise SystemExit("Read-only workload identity proof held at "+str(hold)+"; no token or live delivery") from None
    except Exception:
        raise SystemExit("Read-only workload identity proof held at unexpected_error; no token or live delivery") from None


if __name__=="__main__":
    main()
