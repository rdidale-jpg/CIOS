"""One-time commissioning of an independently approved standing Source policy.

Candidate existing-owner evolution. Reuses the exact service/commit and
mounted lifecycle checks and private one-attempt journal of Source delivery.
No new Source record, revision, public eligibility, tenant or canonical data
is created here. The policy is installed only into an existing valid owner
lifecycle, from a separately approved exact release configuration, never from
research, a web request or a caller-chosen path.
"""
from datetime import datetime, timezone
import json
import os
import re
import stat
import time

from . import source_delivery as delivery, source_registration as registration
from .. import integration_attestation as att

ARM = "FLORA_GROE_STANDING_SOURCE_COMMISSION"
ATTEMPT = "groe-standing-source-commission-v1"
MAX_PLAN = 256 * 1024


def require(ok):
    if not ok:
        raise PermissionError("Exact standing Source commissioning approval required")


def approval(raw, commit, *, now, trust):
    require(isinstance(raw, str) and 0 < len(raw.encode()) <= MAX_PLAN)
    plan = att._json(raw.encode())
    require(isinstance(plan, dict) and set(plan) == {
        "commit", "approval", "expires", "policy", "policy_sha256"})
    require(att.hex_value(commit, 40) and plan["commit"] == commit
            and isinstance(plan["approval"], str)
            and re.fullmatch(r"[A-Za-z0-9._-]{1,100}", plan["approval"]) is not None
            and type(plan["expires"]) is int and now < plan["expires"] <= now + 7200
            and type(trust) is att.Trust
            and plan["policy_sha256"] == att.digest(plan["policy"]) == trust.source_pin)
    # The existing Source owner already validates the whole exact category,
    # expiry, acquisition/retention references, purpose, lanes and limits.
    require(registration._policy({registration.POLICY: plan["policy"]},
                now=datetime.fromtimestamp(now, timezone.utc), trust=trust) is not None)
    return plan


def apply(path, plan, *, trust, now=None):
    """Commission once, preserving every lifecycle row and existing decision.

    Only called before the approved service listens; source_delivery already
    requires single mounted owner storage and exclusive commissioning.
    The plan is rechecked at the write boundary. Never seed missing state,
    supersede a policy, repair ambiguous history, or replay an incomplete write.
    """
    now = time.time() if now is None else now
    plan = approval(json.dumps(plan), plan["commit"], now=now, trust=trust)
    require(path.is_absolute() and path.parent.resolve() == path.parent)
    if not os.path.lexists(path):
        return {"state": "uninitialised_no_write"}
    prior, original, info = registration._read(path)
    old = prior.get(registration.POLICY)
    attempt = path.parent / ATTEMPT
    if os.path.lexists(attempt):
        # Never claim success after an incomplete intent, even if the write
        # appears to have taken effect. Confirmed receipts are read-only.
        if attempt.is_symlink() or not (attempt / "receipt.json").is_file():
            return {"state": "already_attempted_no_write"}
        raw, _ = delivery._read_regular(attempt / "receipt.json")
        receipt = att._json(raw)
        require(receipt.get("state") == "installed" and old == plan["policy"]
                and receipt.get("policy_sha256") == plan["policy_sha256"])
        return {"state": "already_installed_no_write", "policy_sha256": plan["policy_sha256"]}
    if old is not None:
        # An exact pre-existing policy is a read-only outcome. No replacement.
        require(old == plan["policy"])
        return {"state": "already_installed_no_write", "policy_sha256": plan["policy_sha256"]}
    require(all(registration.REGISTRATION not in row for row in prior["revisions"]))
    prepared = dict(prior, **{registration.POLICY: plan["policy"]})
    require({k: v for k, v in prepared.items() if k != registration.POLICY} == prior)
    after = delivery._encode(prepared)
    result = {"state": "installed", "commit": plan["commit"], "approval": plan["approval"],
              "policy_sha256": plan["policy_sha256"], "before_sha256": delivery._digest(original),
              "after_sha256": delivery._digest(after), "source_revision_writes": 0}
    require(time.time() < plan["expires"])
    attempt.mkdir(mode=0o700)
    delivery._fsync_dir(path.parent)
    delivery._write_new(attempt / "before.json", original)
    delivery._write_new(attempt / "intent.json", delivery._encode(result))
    delivery._fsync_dir(attempt)
    candidate = attempt / "candidate.json"
    delivery._write_new(candidate, after, mode=stat.S_IMODE(info.st_mode), owner=(info.st_uid, info.st_gid))
    require(delivery._read_regular(attempt / "before.json")[0] == original)
    actual, current_info = delivery._read_regular(path)
    require(actual == original and delivery._signature(current_info) == delivery._signature(info))
    approval(json.dumps(plan), plan["commit"], now=time.time(), trust=trust)
    os.replace(candidate, path)
    delivery._fsync_dir(path.parent)
    delivery._fsync_dir(attempt)
    require(delivery._read_regular(path)[0] == after)
    delivery._write_new(attempt / "receipt.json", delivery._encode(result))
    delivery._fsync_dir(attempt)
    return result


def run_if_armed(storage, *, pilot_requested):
    raw = os.getenv(ARM)
    if raw in (None, "", "disabled"):
        return False
    try:
        from ..blueprint_import.runtime_proof import _repository_commit
        commit = _repository_commit()
        require(delivery._environment_ok(storage, pilot_requested, commit)
                and os.getenv(delivery.ARM) in (None, "", "disabled"))
        trust = att.configured()
        plan = approval(raw, commit, now=time.time(), trust=trust)
        result = apply(delivery.lifecycle_path(), plan, trust=trust)
    except (OSError, ValueError, PermissionError, KeyError, TypeError, AttributeError):
        result = {"state": "held_or_incomplete"}
    # Private catalogue, policy content, source rows and owner IDs never logged.
    print(json.dumps({"event": "groe_standing_source_commission", **result}, sort_keys=True), flush=True)
    return True
