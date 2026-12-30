"""Broad read-only integration planning against the existing Source owner.

Missing rights/identity are exceptions, not a proposal to grant them. The only
actual canonical writer remains the existing signed LI-7 delivery channel.
"""
from collections import Counter, defaultdict
from .groe_factory_inventory import SECTORS, fair_queue


def source_index(records):
    result = defaultdict(list)
    for domain, rows in records.items():
        for row in rows:
            if isinstance(row.get("url"), str):
                result[row["url"]].append((domain, row))
    return result


def disposition(group, index, revisions):
    if group.lane == "hold":
        return group.reason
    if not group.pairs:
        return "unresolved_complete_source_linkage"
    # Exact conjunctive source gates. This can establish a negative, never a
    # positive operation; integration_source_authority.resolve still decides.
    reasons = set()
    for url, sha in group.pairs:
        owned = index.get(url, [])
        if not owned:
            reasons.add("no_existing_source_owner_record")
        elif len(owned) != 1:
            reasons.add("ambiguous_source_owner")
        else:
            domain, row = owned[0]
            if domain not in ("banking", "aviation"):
                reasons.add("existing_source_resolver_domain_unsupported")
            if not row.get("integration_factual_operations"):
                reasons.add("missing_effective_operation_decision")
        if revisions.get(url, set()) != {sha}:
            reasons.add("strict_owned_revision_not_current")
    if reasons:
        return "+".join(sorted(reasons))
    return "independent_review_and_exact_scope_still_required"


def preflight(groups, records, exact_owned_current):
    idx = source_index(records)
    revisions = defaultdict(set)
    for url, sha in exact_owned_current:
        revisions[url].add(sha)
    counts = {s: Counter() for s in SECTORS}
    exceptions = defaultdict(set)
    for g in fair_queue(groups):
        result = disposition(g, idx, revisions)
        counts[g.sector][result] += 1
        if g.lane != "hold":
            for url, sha in g.pairs:
                if not idx.get(url) or not any(r.get("integration_factual_operations") for _, r in idx[url]):
                    exceptions[g.sector].add((url, sha))
    return {"sectors": {s: dict(c) for s, c in counts.items()},
            "distinct_source_exception_pairs": {s: len(exceptions[s]) for s in SECTORS},
            "source_records": {d: len(rows) for d, rows in records.items()},
            "operation_fields": sum(bool(row.get("integration_factual_operations")) for rows in records.values() for row in rows),
            "canonical_admissions": 0,
            "authority": "negative preflight only, no grant or private scope lookup"}


def existing_source_preflight(groups):
    from cios.applications.flora.research_intelligence import source_import, source_lifecycle
    records = {}
    for sector in SECTORS:
        try:
            records[sector] = source_import.current_source_records(sector)
        except (ValueError, KeyError, OSError):
            records[sector] = ()
    return preflight(groups, records, source_lifecycle.current_revisions())
