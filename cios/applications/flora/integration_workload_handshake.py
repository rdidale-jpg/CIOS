"""One proof-only machine handshake; never a production grant or data operation."""
from threading import Lock
from . import integration_attestation as att
from . import integration_workload_identity as identity

PATH = "/operations/integration/handshake"
MAX_BODY = 20000
SUBJECT = "repo:rdidale-jpg/CIOS:ref:refs/heads/main"
# This is a proof-only pin, separate from production trust and Source decisions.
# The exact reviewed immutable reusable workflow is pinned in its successor commit.
REVIEWER_SHA = "9b385ea591ee714f3185c8e5fa8591f49d283904"
DENIED = {"status": "identity_hold", "production_authority": False, "canonical_mutations": 0}
_LOCK = Lock()

def handshake(raw, *, deployed_sha, keys=None, now=None):
    """Return an aggregate proof receipt, without private storage or side effects.

    keys and now are direct-test dependencies only; the HTTP route cannot supply
    them. The signed context must match this exact deployed code and the reviewed
    immutable workflow. A proof token is not a delivery token.
    """
    if not _LOCK.acquire(blocking=False):
        return dict(DENIED)
    try:
        att.require(type(raw) is bytes and 0 < len(raw) <= MAX_BODY)
        packet = att._json(raw)
        att.require(type(packet) is dict and set(packet)=={"token","context"})
        c = packet["context"]
        att.require(type(c) is dict and set(c)=={"reviewer_sha","main_sha","run_id","run_attempt","event"})
        ctx = identity.Context(**c)
        att.require(att.hex_value(REVIEWER_SHA,40) and ctx.reviewer_sha==REVIEWER_SHA
                    and att.hex_value(deployed_sha,40) and ctx.main_sha==deployed_sha
                    and ctx.event=="push")
        receipt=identity.verify_identity(packet["token"],ctx,keys=keys,now=now)
        att.require(receipt["subject"]==SUBJECT)
        return {"status":"workload_identity_verified","reviewer_sha":ctx.reviewer_sha,
                "deployment_sha":deployed_sha,"run_id":ctx.run_id,"run_attempt":ctx.run_attempt,
                "production_authority":False,"canonical_mutations":0}
    except (ValueError,TypeError,KeyError,AttributeError,OSError,ArithmeticError):
        return dict(DENIED)
    finally:
        _LOCK.release()
