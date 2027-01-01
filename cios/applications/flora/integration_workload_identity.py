"""Proof-only workload identity verifier. No Source, tenant or admission authority."""
from contextlib import contextmanager
from dataclasses import dataclass
import time

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from . import integration_attestation as att

PROOF_PREFIX = "urn:groe:li8:identity-proof:"
CONFIG_PREFIX = "urn:groe:portfolio-configuration:"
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


@dataclass(frozen=True)
class ScheduledConfigurationContext(Context):
    """A distinct read-only configuration audience for managed workloads."""
    event: str = "schedule"

    def validate(self):
        att.require(self.event in att.MANAGED_EVENTS and att.hex_value(self.reviewer_sha,40)
                    and att.hex_value(self.main_sha,40)
                    and all(isinstance(x,str) and x.isascii() and x.isdigit()
                            and 0<len(x)<=24 for x in (self.run_id,self.run_attempt)))

    def audience(self):
        self.validate()
        return CONFIG_PREFIX+att.digest([att.REPO_ID,att.OWNER_ID,att.CALLER,self.reviewer_sha,
                                        self.main_sha,self.run_id,self.run_attempt,self.event])


def verify_identity(token, context, *, keys=None, now=None):
    """Verify real signed workload claims with no Source or production policy.

    In particular, this establishes only the exact event in this context,
    not a schedule or production delivery. The exact observed subject is returned
    only after checking the signature and every fixed/current context field.
    """
    with stage("context"):
        att.require(type(context) in (Context,ScheduledConfigurationContext))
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
    if context.event==att.ON_DEMAND_EVENT:
        check(claims.get("actor_id")==att.OWNER_ID, "operator_actor")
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
