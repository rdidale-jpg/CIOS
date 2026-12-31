"""Read-only GitHub workload identity receipt, intentionally not a delivery token.

Runs exclusively in the exact immutable reviewer invoked by a main-branch
push or explicitly requested manual proof of the controlled caller. It has no Source catalogue, owner scope,
private API, archive or promotion endpoint. Its proof-only audience cannot
satisfy the existing production verifier. No protected runtime changes.
"""
import json
import os
from urllib.parse import urlencode, urlsplit
from urllib.request import Request, build_opener
from cios.applications.flora import integration_attestation as att
from cios.applications.flora.integration_workload_identity import (
    Context, PROOF_PREFIX, MAX_ISSUER_NBF_BACKDATE, ProofHold, stage, verify_identity,
)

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


# Exact existing verified Flora service. No caller-controlled destination.
HANDSHAKE_URL = "https://flora-current.onrender.com/operations/integration/handshake"

def request_handshake(token, context):
    from dataclasses import asdict
    packet=att.canonical({"token":token,"context":asdict(context)})
    with build_opener(att._NoRedirect()).open(Request(HANDSHAKE_URL,data=packet,
         headers={"Content-Type":"application/json","Accept":"application/json"},method="POST"),timeout=15) as r:
        att.require(r.status==200 and r.geturl()==HANDSHAKE_URL)
        raw=r.read(4097)
    att.require(0<len(raw)<=4096)
    result=att._json(raw)
    att.require(result=={"status":"workload_identity_verified","reviewer_sha":context.reviewer_sha,
        "deployment_sha":context.main_sha,"run_id":context.run_id,"run_attempt":context.run_attempt,
        "production_authority":False,"canonical_mutations":0})
    return result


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
        # The new release-triggered proof verifies the server independently.
        # If Render is still on the prior SHA, hold; this read-only job may be
        # rerun against the exact verified deployment without a personal login.
        if os.environ.get("GROE_PROOF_SERVER_HANDSHAKE")=="true":
            with stage("server_handshake"):
                att.require(context.event=="push")
                result=request_handshake(token,context)
            print(json.dumps(result,sort_keys=True))
    except ProofHold as hold:
        raise SystemExit("Read-only workload identity proof held at "+str(hold)+"; no token or live delivery") from None
    except Exception:
        raise SystemExit("Read-only workload identity proof held at unexpected_error; no token or live delivery") from None


if __name__=="__main__":
    main()
