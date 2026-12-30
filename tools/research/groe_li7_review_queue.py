"""Read-only later-Dot review inventory; this is not an admission adapter.

Later R50/R51 source manifests differ from the LI-6 reviewed Wave 20/21
contract. Keep each complete group pinned, verify manifest linkage, and
HOLD it. Never normalise a stock, target or unit into a reported monetary
duration or infer a target canonical identity/Source operation.
"""
from collections import Counter
from hashlib import sha256
import json
import re

from tools.research.groe_li6_candidate_preparation import git_blob, h, DIR

CHECKPOINT = "ccbee18f88e8f1fbe99a1312354d1a0246b01f25"
RUNS = {
    "2026-12-30-run-50-banking-certification": ("lloyds", "natwest", "industry"),
    "2026-12-30-run-51-aviation-certification": ("easyjet", "british-airways", "industry"),
}
HEX = re.compile(r"^[a-f0-9]{64}$")


def candidate_queue(data, manifest, *, checkpoint, path, blob, manifest_blob):
    pairs = manifest.get("exact_revision_pairs")
    if not isinstance(pairs, list) or not pairs:
        raise ValueError("Unsupported later Source manifest")
    aliases = {}
    for pair in pairs:
        url, revision = pair["exact_original_url"], pair["sha256"]
        if not isinstance(url,str) or not url.startswith("https://") or not HEX.fullmatch(revision):
            raise ValueError("Unverified exact source locator")
        for alias in pair["aliases"]:
            aliases.setdefault(alias["source_alias"], []).append(pair)
    records = data["records"]
    if len({r["id"] for r in records}) != len(records):
        raise ValueError("Ambiguous whole-group ID")
    result = []
    for row in records:
        reasons = {"later_schema_not_reviewed_by_LI6", "independent_scope_and_source_review_pending"}
        deps = set()
        refs = row.get("source_refs", [])
        if not isinstance(refs, list) or not refs:
            reasons.add("missing_source_refs")
            refs = []
        for ref in refs:
            matches = [p for p in aliases.get(ref.get("source_id"), ())
                       if row["id"] in p.get("used_by_group_ids", ())]
            exact = {(p["exact_original_url"], p["sha256"]) for p in matches}
            loc = ref.get("locator", ref.get("location"))
            if len(exact) != 1 or not isinstance(loc, str) or not loc.strip():
                reasons.add("unresolved_source_ref")
                continue
            url, revision = next(iter(exact))
            # The later industry files may omit inline hashes; retain only a
            # structural manifest pointer, never imply original revalidation.
            if ref.get("original_url", url) != url or ref.get("exact_sha256", revision) != revision:
                reasons.add("conflicting_source_ref")
                continue
            deps.add((url, revision))
        metrics = row.get("metrics", [])
        if not isinstance(metrics, list):
            raise ValueError("Invalid metrics collection")
        if not 1 <= len(metrics) <= 20:
            reasons.add("outside_LI6_complete_group_atom_bound")
        if row.get("subject") not in {"LBG", "EZJ"}:
            reasons.add("not_in_first_calibration_subject_pair")
        if any(m.get("unit") not in {"GBP m", "USD m", "EUR m", "GBP million",
                                    "USD million", "EUR million"} for m in metrics):
            reasons.add("nonmonetary_or_incompatible_unit")
        if any(not isinstance(m.get("period"),str) or
               not re.fullmatch(r"\d{4}-\d{2}-\d{2}/\d{4}-\d{2}-\d{2}",m["period"])
               for m in metrics):
            reasons.add("not_exact_LI6_duration_format")
        if any(m.get("metric_disposition") != "new_candidate" for m in metrics):
            reasons.add("mixed_or_unresolved_novelty")
        result.append(dict(group_id=row["id"],checkpoint=checkpoint,research_path=path,
                           research_blob=blob,manifest_blob=manifest_blob,group_sha256=h(row),
                           metric_count=len(metrics),dependencies=[dict(url=u,sha256=s) for u,s in sorted(deps)],
                           disposition="HOLD",reasons=sorted(reasons)))
    return result


def assess_checkpoint(checkpoint=CHECKPOINT):
    rows, files = [], []
    for run, names in RUNS.items():
        manifest_path = DIR + run + "-source-manifest.json"
        m, mblob = git_blob(checkpoint, manifest_path)
        manifest = json.loads(m)
        for name in names:
            path = DIR + run + "-" + name + "-observations.json"
            raw, blob = git_blob(checkpoint, path)
            groups = candidate_queue(json.loads(raw), manifest, checkpoint=checkpoint,
                                     path=path, blob=blob,manifest_blob=mblob)
            rows.extend(groups)
            files.append(dict(run=run,subject=name,research_blob=blob,source_manifest_blob=mblob,
                              groups=len(groups),metrics=sum(r["metric_count"] for r in groups),
                              structural_ref_exceptions=sum(any(x in r["reasons"] for x in
                                  ("unresolved_source_ref","conflicting_source_ref","missing_source_refs")) for r in groups)))
    if len({r["group_id"] for r in rows}) != len(rows):
        raise ValueError("Duplicate group across the pinned review queue")
    return dict(checkpoint=checkpoint,files=files,groups=len(rows),metrics=sum(r["metric_count"] for r in rows),
                review_only_reasons=dict(sorted(Counter(reason for row in rows for reason in row["reasons"]).items())),
                queue_sha256=sha256(json.dumps(rows,sort_keys=True,separators=(",",":")).encode()).hexdigest(),
                authority="none; no unsigned archive, signer, owner binding or live submit")


if __name__ == "__main__":
    print(json.dumps(assess_checkpoint(),indent=2))
