"""Research-side lint for NEW gap-led factual handoffs; no authority or writes.

Emit the exact existing closed review-row schema at initial research capture.
Keep separate, linked contextual/analytical research outside observations
records. Never derive these rows by splitting existing legacy observation
groups. The independently provisioned catalogue, original verification,
Source decisions and server-side owner policy still decide admission.

This optional authoring check is not called by a live workflow or schedule.
It does not assess whether a claim is true, new, accepted or a gap is closed.
"""
import argparse
from collections import Counter
from datetime import date
from decimal import Decimal, InvalidOperation
import json
from pathlib import Path
import re

from cios.applications.flora.memory import structured_facts as vocabulary
from . import groe_factory_inventory as inventory


SCHEMA = "groe-atomic-research-handoff-v1"
CONTEXT_KINDS = frozenset({
    "context", "fact_requiring_other_route", "analysis", "hypothesis",
    "recommendation", "presentation", "industry_aggregation", "exception",
})
MODES = frozenset({"gap_closure", "maintenance"})
ROW_KEYS = frozenset({"id", "enterprise", "classification", "novelty", "metrics", "source_refs"})
METRIC_KEYS = frozenset({"metric", "scope", "period", "basis", "unit", "value"})
NOVELTY = frozenset({"new_candidate", "revalidation_candidate"})
MONEY = frozenset({"GBP million", "USD million", "EUR million"})
ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}")
FIELD = re.compile(r"[a-z][a-z0-9_]{0,95}")
NUMERIC = re.compile(r"-?(?:0|[1-9][0-9]{0,15})(?:\.[0-9]{1,8})?")
NON_ACTUAL = re.compile(r"\b(?:forecast|projected|estimate(?:d)?|proposed|target|approximate(?:ly)?|counterfactual|lower bound|upper bound)\b", re.I)


class HandoffError(ValueError):
    """A draft requires repair or exception routing, never silent conversion."""


def require(ok, reason):
    if not ok:
        raise HandoffError(reason)


def exact(obj, keys, label):
    require(type(obj) is dict and set(obj) == set(keys), "unexpected_or_missing_" + label)


def text(value, limit=300):
    require(isinstance(value, str) and 0 < len(value) <= limit and value == value.strip()
            and not any(ord(c) < 32 for c in value), "invalid_text")
    return value


def ident(value):
    require(isinstance(value, str) and ID.fullmatch(value) is not None, "invalid_identifier")
    return value


def id_list(items, *, allow_empty=False):
    require(type(items) is list and (allow_empty or bool(items)) and len(items) <= 500,
            "invalid_link_list")
    result = [ident(x) for x in items]
    require(len(set(result)) == len(result), "duplicate_link")
    return set(result)


def period(value, today, *, monetary):
    require(isinstance(value, str), "invalid_period")
    parts = value.split("/")
    require(len(parts) in ((2,) if monetary else (1, 2)), "invalid_period")
    try:
        days = [date.fromisoformat(s) for s in parts]
    except ValueError:
        raise HandoffError("invalid_period") from None
    require([d.isoformat() for d in days] == parts and days[-1] <= today
            and (len(days) == 1 or days[0] < days[1]), "invalid_period")
    return value


def refs(items, sources, *, allow_empty=False):
    require(type(items) is list and (bool(items) or allow_empty) and len(items) <= 20,
            "missing_or_unbounded_source_refs")
    used = set()
    for item in items:
        exact(item, ("source_id", "location"), "source_ref")
        sid = ident(item["source_id"]); text(item["location"])
        require(sid in sources and sid not in used, "unknown_or_duplicate_source_ref")
        used.add(sid)
    return used


def validate_metric(metric, today):
    exact(metric, METRIC_KEYS, "metric")
    field = text(metric["metric"]); scope = text(metric["scope"])
    basis = text(metric["basis"]); unit = text(metric["unit"])
    require(FIELD.fullmatch(field) is not None, "noncanonical_metric")
    require("*" not in scope and "*" not in basis, "wildcard_semantics")
    # The linter is deliberately conservative: qualified forecasts, targets
    # and counterfactuals belong in contextual research, not actual facts.
    require(not NON_ACTUAL.search(" ".join((field.replace("_", " "), scope, basis))),
            "nonactual_or_qualified_measure")
    monetary = unit in MONEY
    period(metric["period"], today, monetary=monetary)
    value = metric["value"]
    require(isinstance(value, str), "use_exact_decimal_or_label_string")
    if monetary:
        require(NUMERIC.fullmatch(value) is not None, "noncanonical_decimal")
        try:
            require(Decimal(value).is_finite(), "nonfinite_decimal")
        except InvalidOperation:
            raise HandoffError("noncanonical_decimal") from None
    else:
        require(field in vocabulary.PREDICATES and vocabulary.PREDICATES[field][2] == unit,
                "unsupported_predicate_or_unit")
        require(vocabulary.allowed_axis((scope, field, basis, "actual", unit), vocabulary.POLICY),
                "unsupported_semantic_axis")
        try:
            vocabulary.validate_value(field, value, basis)
        except (ValueError, KeyError, TypeError, ArithmeticError):
            raise HandoffError("invalid_structured_fact_value") from None
    return scope, metric["period"], "monetary" if monetary else "structured"


def validate(observations, sources_doc, context, mission, *, today):
    """Validate exact group shape and links; never rewrite research input.

    The caller provides a planning mission, not a trusted certification
    assessment. Its requirement IDs only constrain the *candidate* handoff.
    The result is aggregate read-only authoring feedback, not a review offer.
    """
    require(type(today) is date, "invalid_today")
    exact(mission, ("schema", "mission_id", "sector", "enterprise", "mode", "requirement_ids"), "mission")
    require(mission["schema"] == SCHEMA and mission["sector"] in inventory.SECTORS
            and mission["mode"] in MODES, "invalid_mission")
    mid = ident(mission["mission_id"]); subject = text(mission["enterprise"])
    requirement_ids = id_list(mission["requirement_ids"])

    exact(observations, ("records",), "observations_document")
    exact(sources_doc, ("sources",), "source_manifest")
    exact(context, ("schema", "mission_id", "group_links", "context_items"), "context_document")
    require(context["schema"] == SCHEMA and context["mission_id"] == mid, "mission_link_mismatch")
    require(type(sources_doc["sources"]) is list and len(sources_doc["sources"]) <= 500, "invalid_source_manifest")
    sources = {}; pairs = set()
    for source in sources_doc["sources"]:
        exact(source, ("source_id", "url", "sha256"), "source_manifest_entry")
        sid = ident(source["source_id"]); pair = inventory.exact_pair(source)
        require(pair is not None and sid not in sources and pair not in pairs, "ambiguous_source_revision")
        sources[sid] = pair; pairs.add(pair)

    records = observations["records"]
    require(type(records) is list and len(records) <= 500, "invalid_records")
    accepted = {}; used_sources = set(); metrics = 0; lanes = Counter()
    seen_axes = set()
    for row in records:
        exact(row, ROW_KEYS, "research_group")
        gid = ident(row["id"])
        require(gid not in accepted and row["enterprise"] == subject
                and row["classification"] == "reported fact" and row["novelty"] in NOVELTY,
                "disallowed_or_duplicate_research_group")
        # Explicitly mark same-period refresh/revalidation candidates,
        # including contradictions found during gap research. The existing
        # inventory sends these to refresh_review, never append.
        require(type(row["metrics"]) is list and 0 < len(row["metrics"]) <= 20, "unbounded_group")
        group_sources = refs(row["source_refs"], sources)
        require(len(group_sources) == 1, "one_coherent_original_per_new_group")
        used_sources |= group_sources
        scopes = set(); periods = set(); kinds = set(); group_attributes = set()
        for metric in row["metrics"]:
            scope, when, lane = validate_metric(metric, today)
            key = (subject, scope, when, metric["metric"], metric["basis"], metric["unit"])
            # Keep distinct scopes and accounting bases in distinct groups.
            # Exact duplicate axes across the batch or duplicate protected
            # attribute slots inside a group are not silently reconciled.
            attr = (when, metric["metric"])
            require(key not in seen_axes and attr not in group_attributes,
                    "duplicate_or_conflicting_attribute")
            seen_axes.add(key); group_attributes.add(attr)
            scopes.add(scope); periods.add(when); kinds.add(lane); metrics += 1
        require(len(scopes) == len(periods) == 1, "one_scope_and_period_per_new_group")
        lane = "mixed" if len(kinds) == 2 else next(iter(kinds))
        lanes[lane] += 1
        accepted[gid] = row

    def requirements(items):
        links = id_list(items)
        require(links <= requirement_ids, "unknown_planned_requirement")
        return links

    linked = set(); addressed = set()
    require(type(context["group_links"]) is list and len(context["group_links"]) <= 500,
            "invalid_group_links")
    for link in context["group_links"]:
        exact(link, ("group_id", "requirement_ids"), "group_link")
        gid = ident(link["group_id"])
        require(gid in accepted and gid not in linked, "unknown_or_duplicate_group_link")
        linked.add(gid); addressed |= requirements(link["requirement_ids"])
    require(linked == set(accepted), "unlinked_research_group")

    context_ids = set(); context_counts = Counter()
    require(type(context["context_items"]) is list and len(context["context_items"]) <= 500,
            "invalid_context_items")
    for item in context["context_items"]:
        exact(item, ("id", "kind", "group_ids", "requirement_ids", "source_refs", "text"), "context_item")
        cid = ident(item["id"]); kind = item["kind"]
        require(cid not in context_ids and cid not in accepted and kind in CONTEXT_KINDS,
                "invalid_context_kind_or_duplicate_id")
        context_ids.add(cid); context_counts[kind] += 1
        require(id_list(item["group_ids"], allow_empty=True) <= set(accepted), "unknown_context_group")
        addressed |= requirements(item["requirement_ids"])
        used_sources |= refs(item["source_refs"], sources,
                             allow_empty=bool(item["group_ids"]) or kind != "fact_requiring_other_route")
        prose = item["text"]
        require(isinstance(prose, str) and 0 < len(prose) <= 4000 and prose.strip()
                and not any(ord(ch) < 32 and ch not in "\n\t" for ch in prose),
                "invalid_context_text")
    require(bool(accepted or context_ids), "empty_handoff")
    require(used_sources == set(sources), "unreferenced_source_manifest_entry")
    # Not a certificate denominator: these are research mission links only.
    return {
        "status": "candidate_handoff_shape_valid_not_reviewed",
        "mission_id": mid, "sector": mission["sector"], "mode": mission["mode"],
        "candidate_factual_groups": len(accepted), "candidate_measure_positions": metrics,
        "candidate_lanes": dict(lanes), "linked_context_items": len(context_ids),
        "context_kinds": dict(context_counts), "exact_candidate_source_pairs": len(pairs),
        "planned_requirements_addressed_by_candidates": sorted(addressed),
        "planned_requirements_without_candidate": sorted(requirement_ids - addressed),
        "verified_gap_closure": False, "production_authority": False, "canonical_mutations": 0,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--observations", type=Path, required=True)
    parser.add_argument("--source-manifest", type=Path, required=True)
    parser.add_argument("--context", type=Path, required=True)
    parser.add_argument("--mission", type=Path, required=True)
    parser.add_argument("--today", type=date.fromisoformat, required=True)
    args = parser.parse_args()
    def read(path):
        require(path.stat().st_size <= 8_000_000, "oversize_input")
        return json.loads(path.read_text())
    try:
        result = validate(read(args.observations), read(args.source_manifest), read(args.context),
                          read(args.mission), today=args.today)
    except (HandoffError, OSError, ValueError, TypeError, KeyError):
        parser.exit(2, "HOLD: invalid research handoff; preserve rejected inputs for repair\n")
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
