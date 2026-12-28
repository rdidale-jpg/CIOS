"""Review-only daily handoff from P7.5 checkpoint artifacts.

No source acquisition, canonical or public writes, scheduler, network, authority
evaluation or promotion. The receipt pin must come from an independently
inspected immutable review PR; matching hashes prove bytes, not claim truth.
The existing checkpoint producer owns delta semantics, not this report.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re

SHA = re.compile(r"[0-9a-f]{40}\Z")
HEX = re.compile(r"[0-9a-f]{64}\Z")
DELTA = {"added", "changed_or_recheck", "absent_review", "unchanged"}


def blob(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()


def pairs_no_duplicates(pairs):
    obj = {}
    for k, value in pairs:
        if k in obj:
            raise ValueError("duplicate JSON key")
        obj[k] = value
    return obj


def read_json(data):
    return json.loads(data, object_pairs_hook=pairs_no_duplicates)


def count(value):
    return type(value) is int and value >= 0


def full_sha(value):
    return isinstance(value, str) and SHA.fullmatch(value)


def handoff(checkpoint, receipt_blob, current_main, current_dot):
    """Verify a review artifact and produce aggregate readiness, never admission."""
    if not all(full_sha(x) for x in (receipt_blob, current_main, current_dot)):
        raise ValueError("exact Git SHAs required")
    receipt_bytes = (checkpoint / "receipt.json").read_bytes()
    if blob(receipt_bytes) != receipt_blob:
        raise ValueError("receipt does not match independently pinned blob")
    receipt = read_json(receipt_bytes)
    if (receipt.get("complete") is not True
            or not all(full_sha(receipt.get(k)) for k in ("main_sha", "dot_sha", "index_blob", "source_index_blob"))
            or not HEX.fullmatch(str(receipt.get("authority_fingerprint", "")))
            or any(type(receipt.get(k)) is not int or receipt[k] != 0 for k in
                   ("new_source_admissions", "new_claim_publications"))
            or receipt.get("runtime_live_verified") is not False):
        raise ValueError("not a complete shadow review receipt")
    rows_bytes = (checkpoint / "candidate-index.jsonl").read_bytes()
    sources_bytes = (checkpoint / "source-index.json").read_bytes()
    if blob(rows_bytes) != receipt["index_blob"] or blob(sources_bytes) != receipt["source_index_blob"]:
        raise ValueError("checkpoint index digest mismatch")
    rows = [read_json(line) for line in rows_bytes.splitlines()]
    sources = read_json(sources_bytes)
    if not isinstance(sources, dict):
        raise ValueError("invalid source index")
    seen = set()
    for row in rows:
        key = row.get("id")
        if (not isinstance(key, str) or not key or key in seen
                or not HEX.fullmatch(str(row.get("record_sha256", "")))
                or not isinstance(row.get("decision"), str)
                or row.get("publication") != "not a new admission or publication"
                or not isinstance(row.get("refs"), list)
                or any(ref.get("source_key") not in sources for ref in row["refs"])):
            raise ValueError("invalid or duplicate candidate reference")
        seen.add(key)
    decisions = dict(Counter(r["decision"] for r in rows))
    if (not count(receipt.get("group_records")) or receipt["group_records"] != len(rows)
            or not count(receipt.get("source_identities")) or receipt["source_identities"] != len(sources)
            or receipt.get("decisions") != decisions):
        raise ValueError("receipt index totals disagree")
    delta = receipt.get("delta_counts", {})
    if (set(delta) != DELTA | {"status"} or any(not count(delta[k]) for k in DELTA)
            or sum(delta[k] for k in ("added", "changed_or_recheck", "unchanged")) != len(rows)):
        raise ValueError("inconsistent delta counts")
    expected = "review_required" if any(delta[k] for k in DELTA - {"unchanged"}) else "no_op"
    if delta["status"] != expected:
        raise ValueError("inconsistent delta status")
    blockers = []
    if receipt["main_sha"] != current_main:
        blockers.append("review_base_stale")
    if receipt["dot_sha"] != current_dot:
        blockers.append("research_checkpoint_stale")
    stale = bool(blockers)
    # Static comparison never determines current Source use, scoped canonical
    # identity or authorised publication; TPC-004 remains a distinct gate.
    blockers.extend(("owner_scoped_tpc_receipts_and_live_lifecycle_not_verified",
                     "independent_claim_review_and_native_publication_not_verified",
                     "second_actual_integration_cycle_not_verified"))
    return {
        "mode": "shadow_review_only",
        "status": "stale_checkpoint" if stale else (
            "no_new_review_delta" if expected == "no_op" else "pending_review"),
        "review_base_sha": receipt["main_sha"], "review_dot_sha": receipt["dot_sha"],
        "requested_main_sha": current_main, "requested_dot_sha": current_dot,
        "receipt_blob": receipt_blob,
        "group_records": len(rows), "source_pair_identities": len(sources),
        "review_delta": delta, "review_dispositions": decisions,
        "new_source_admissions": 0, "new_claim_publications": 0,
        "runtime_live_verified": False, "activation_ready": False,
        "blockers": blockers,
        "next_action": "Refresh stale review inputs, where applicable; reconcile in existing Source, Blueprint and TPC owner procedures.",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkpoint", type=Path, required=True)
    parser.add_argument("--receipt-blob", required=True)
    parser.add_argument("--current-main", required=True)
    parser.add_argument("--current-dot", required=True)
    args = parser.parse_args()
    try:
        report = handoff(args.checkpoint, args.receipt_blob, args.current_main, args.current_dot)
    except (ValueError, OSError, TypeError, AttributeError, KeyError) as error:
        parser.error(f"review artifact rejected: {error}")
    print(json.dumps(report, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
