"""Explicit, journalled Source-owner transition; never a research grant.

A current or expired standing policy can be renewed or narrowed, or acquire
independently approved categories, under one exact predecessor/successor
decision. No lifecycle row is created, removed or changes lifecycle state.
Existing automatic registrations carry forward only where the *entire*
category decision is unchanged; removed/changed categories hold. The new
policy cannot override a negative lifecycle or explicit Source decision.
The existing owner-scope and operation pins must separately match.
"""
from copy import deepcopy
from datetime import datetime, timezone
import fcntl
import json
import os
import stat
import time

from . import source_delivery as delivery, source_registration as registration
from . import standing_source_commission as commission
from .. import integration_attestation as att

ARM = "FLORA_GROE_STANDING_SOURCE_TRANSITION"
PREFIX = "groe-standing-source-transition-"

def require(ok):
    if not ok:
        raise PermissionError("Exact standing Source transition required")


def approval(raw, commit, *, now, trust):
    require(isinstance(raw, str) and 0 < len(raw.encode()) <= commission.MAX_PLAN)
    plan = att._json(raw.encode())
    require(isinstance(plan, dict) and set(plan) == {
        "commit", "approval", "expires", "policy", "policy_sha256", "previous_policy_sha256"})
    require(att.hex_value(plan["previous_policy_sha256"], 64)
            and plan["previous_policy_sha256"] != plan["policy_sha256"])
    commission.approval(json.dumps({k:v for k,v in plan.items() if k!="previous_policy_sha256"}),
                        commit, now=now, trust=trust)
    return plan


def prepare(prior, plan, *, now, trust):
    """Pure transition; retain usage budgets and every existing row identity."""
    old = prior.get(registration.POLICY)
    require(isinstance(old, dict) and att.digest(old) == plan["previous_policy_sha256"])
    # Validate the historical decision at its own effective start. Expiry
    # must not make future owner-approved renewal structurally impossible.
    registration._policy(prior, now=registration._time(old["valid_from"]))
    new = plan["policy"]
    registration._policy({registration.POLICY:new}, now=now, trust=trust)
    # Same Source authority; a different authority must be reconciled outside
    # this transition, never inferred from the new reviewer or a record.
    require(old["authority_reference"] == new["authority_reference"])
    before, after = ({c["category_id"]:c for c in p["categories"]} for p in (old,new))
    unchanged = {key for key in before.keys() & after.keys() if before[key] == after[key]}
    result = deepcopy(prior)
    carried = 0
    for row in result["revisions"]:
        meta = row.get(registration.REGISTRATION)
        if (row["lifecycle"] != "current" or not isinstance(meta, dict)
                or meta.get("authority_revision") != plan["previous_policy_sha256"]
                or meta.get("category_id") not in unchanged):
            continue
        # Every old lane must still map uniquely to the *same* category.
        # New overlapping categories can only hold, not broaden authority.
        if not registration.current_registration(prior, row, now=registration._time(old["valid_from"])):
            continue
        try:
            category = after[meta["category_id"]]
            require(all(registration._category(new,row["url"],lane)==category for lane in meta["lanes"]))
            require(meta.get("publisher")==category["publisher"]
                    and meta.get("document_category")==category["document_category"])
            groups=meta["groups"]
            require(isinstance(groups,dict) and all(att.hex_value(k,64)
                    and isinstance(v,dict) and set(v)=={"lane","atoms"}
                    and v["lane"] in meta["lanes"] and type(v["atoms"]) is int and v["atoms"]>0
                    for k,v in groups.items()))
            require(sum(v["atoms"] for v in groups.values()) <= category["max_atoms_per_revision"])
        except (ValueError,TypeError,KeyError,PermissionError):
            continue
        # The original records and usage are preserved verbatim in the
        # private before-image. Only the approved authority pointer moves.
        meta["authority_revision"]=plan["policy_sha256"]
        carried+=1
    result[registration.POLICY]=new
    require(registration.source_lifecycle.parse_revisions(prior)==registration.source_lifecycle.parse_revisions(result))
    return result, carried


def _receipt(path):
    require(path.is_dir() and not path.is_symlink())
    for name,limit in (("intent.json",16384),("receipt.json",16384),("before.json",registration.MAX_FILE)):
        file=path/name
        info=file.lstat()
        require(stat.S_ISREG(info.st_mode) and info.st_nlink==1 and 0<info.st_size<=limit)
    intent=att._json(delivery._read_regular(path/"intent.json")[0])
    receipt=att._json(delivery._read_regular(path/"receipt.json")[0])
    require(intent==receipt and receipt.get("state") in ("installed","transitioned")
            and receipt.get("before_sha256")==delivery._digest(delivery._read_regular(path/"before.json")[0]))
    return receipt


def apply(path, plan, *, trust, now=None):
    now=time.time() if now is None else now
    plan=approval(json.dumps(plan),plan["commit"],now=now,trust=trust)
    require(path.is_absolute() and path.parent.resolve()==path.parent)
    if not os.path.lexists(path):
        return {"state":"uninitialised_no_write"}
    # Same exclusive lock as normal registration; don't race existing owner.
    lock_path=path.with_name(path.name+".lock")
    fd=os.open(lock_path,os.O_CREAT|os.O_RDWR|os.O_NOFOLLOW,0o600)
    try:
        require(stat.S_ISREG(os.fstat(fd).st_mode) and os.fstat(fd).st_nlink==1)
        fcntl.flock(fd,fcntl.LOCK_EX)
        prior,original,info=registration._read(path)
        attempt=path.parent/(PREFIX+plan["previous_policy_sha256"])
        journals=list(path.parent.glob(PREFIX+"*"))
        require(len(journals)<=500)
        initial=path.parent/commission.ATTEMPT
        # Any incomplete earlier intent blocks subsequent transitions, even
        # if the replacement reached disk. No automatic recovery/replay.
        if os.path.lexists(initial):
            _receipt(initial)
        for journal in journals:
            require(att.hex_value(journal.name.removeprefix(PREFIX),64))
            rec=_receipt(journal)
            require(rec.get("state")=="transitioned"
                    and rec.get("previous_policy_sha256")==journal.name.removeprefix(PREFIX))
        if os.path.lexists(attempt):
            receipt=_receipt(attempt)
            require(receipt.get("policy_sha256")==plan["policy_sha256"]
                    and prior.get(registration.POLICY)==plan["policy"])
            return {"state":"already_transitioned_no_write","policy_sha256":plan["policy_sha256"]}
        # Do not allow a policy digest to be resurrected once superseded.
        require(not (path.parent/(PREFIX+plan["policy_sha256"])).exists())
        prepared, carried=prepare(prior,plan,now=datetime.fromtimestamp(now,timezone.utc),trust=trust)
        after=delivery._encode(prepared)
        require(len(after)<=registration.MAX_FILE and time.time()<plan["expires"])
        result={"state":"transitioned","commit":plan["commit"],"approval":plan["approval"],
                "previous_policy_sha256":plan["previous_policy_sha256"],"policy_sha256":plan["policy_sha256"],
                "before_sha256":delivery._digest(original),"after_sha256":delivery._digest(after),
                "source_revision_writes":0,"registration_authority_pointers_carried":carried}
        attempt.mkdir(mode=0o700)
        delivery._fsync_dir(path.parent)
        delivery._write_new(attempt/"before.json",original)
        delivery._write_new(attempt/"intent.json",delivery._encode(result))
        delivery._fsync_dir(attempt)
        candidate=attempt/"candidate.json"
        delivery._write_new(candidate,after,mode=stat.S_IMODE(info.st_mode),owner=(info.st_uid,info.st_gid))
        require(delivery._read_regular(attempt/"before.json")[0]==original)
        actual,current_info=delivery._read_regular(path)
        require(actual==original and delivery._signature(current_info)==delivery._signature(info))
        approval(json.dumps(plan),plan["commit"],now=time.time(),trust=trust)
        os.replace(candidate,path)
        delivery._fsync_dir(path.parent)
        delivery._fsync_dir(attempt)
        require(delivery._read_regular(path)[0]==after)
        delivery._write_new(attempt/"receipt.json",delivery._encode(result))
        delivery._fsync_dir(attempt)
        return result
    finally:
        os.close(fd)


def run_if_armed(storage, *, pilot_requested):
    raw=os.getenv(ARM)
    if raw in (None,"","disabled"):
        return False
    try:
        from ..blueprint_import.runtime_proof import _repository_commit
        commit=_repository_commit()
        require(delivery._environment_ok(storage,pilot_requested,commit)
                and os.getenv(delivery.ARM) in (None,"","disabled")
                and os.getenv(commission.ARM) in (None,"","disabled"))
        trust=att.configured()
        plan=approval(raw,commit,now=time.time(),trust=trust)
        result=apply(delivery.lifecycle_path(),plan,trust=trust)
    except (OSError,ValueError,PermissionError,KeyError,TypeError,AttributeError):
        result={"state":"held_or_incomplete"}
    # No policy, rows, URLs, scope or private identifiers in logs.
    print(json.dumps({"event":"groe_standing_source_transition",**result},sort_keys=True),flush=True)
    return True
