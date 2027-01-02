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

def _configuration(packet, *, deployed_sha, keys=None, now=None):
    # Same proof-only route and side-effect-free signature checking; a
    # separate exact audience, actual schedule, production reviewer pin and
    # live release. Return only an approved public catalogue commitment and
    # current mode. This does NOT verify Source state or private owner scope.
    c=packet["context"]
    att.require(type(c) is dict and set(c)=={"reviewer_sha","main_sha","run_id","run_attempt","event"})
    ctx=identity.ScheduledConfigurationContext(**c)
    att.require(att.managed_event(ctx.event)
                and (ctx.event!='issue_comment' or ctx.reviewer_sha==att.ON_DEMAND_REVIEWER))
    # Independently armed inventory-only mode uses this exact signed scheduled
    # caller. It cannot return inventory or enable delivery to GitHub.
    from . import integration_inventory_receipt as inventory
    if inventory.armed():
        inventory.recover(packet,deployed_sha=deployed_sha,keys=keys,now=now)
        return dict(DENIED)
    trust=att.configured()
    att.require(ctx.reviewer_sha==trust.workflow_sha and ctx.main_sha==deployed_sha
                and att.hex_value(deployed_sha,40))
    receipt=identity.verify_identity(packet["token"],ctx,keys=keys,now=now)
    att.require(receipt["subject"]==trust.subject and att.configured()==trust)
    from . import integration_twin_commissioner as commissioner
    if commissioner.armed():
        commissioner.execute(deployed_sha)
    from . import integration_certification as certification
    if certification.armed():
        from .security_store import canonical
        print(canonical({'event':'groe_certification_readback','run_id':ctx.run_id,
                         'run_attempt':ctx.run_attempt,'deployment_sha':deployed_sha,
                         'subjects':certification.aggregate(),'canonical_mutations':0}),flush=True)
    pin=att.catalogue_pin()
    mode=att.scheduled_mode()
    att.require(pin is not None and mode in ("proposal","deliver"))
    from . import integration_operator_commission as commission
    lane_modes=commission.dispatch_modes()
    result={"status":"workload_identity_verified","purpose":"portfolio_configuration",
            "reviewer_sha":ctx.reviewer_sha,"deployment_sha":deployed_sha,
            "run_id":ctx.run_id,"run_attempt":ctx.run_attempt,"mode":mode,
            "catalogue":att.catalogue_binding(pin),
            "production_authority":False,"canonical_mutations":0}
    if lane_modes is not None:
        result.update(mode="mixed",lane_modes=lane_modes)
    return result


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
        att.require(type(packet) is dict)
        if set(packet)=={"token","context","purpose"}:
            att.require(packet["purpose"]=="portfolio_configuration")
            return _configuration(packet,deployed_sha=deployed_sha,keys=keys,now=now)
        att.require(set(packet)=={"token","context"})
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
