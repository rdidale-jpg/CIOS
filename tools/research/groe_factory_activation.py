"""Portfolio activation worklist, never an admission decision or a writer.

Candidate identity and source pairs are routing keys only. The exact existing
Source owner and authenticated tenant policy owner must make their separate
decisions. No private scope ID, grant, credential or effective lifecycle is
created, and the CLI emits aggregate counts/digests only.
"""
from collections import Counter, defaultdict
import json
from urllib.parse import urlsplit
from . import groe_factory_inventory as inv

LANES = ("independent_review", "refresh_review")
OPERATION_FIELDS = ("integration_factual_operations", "integration_structured_factual_operations")


def plan(groups, owned_records):
    """Stable, dependency-complete tickets across all sectors and subjects.

    An exact pair is reviewed once, including when shared across sectors. A
    hostname is a queue grouping hint, not a publisher identity or permission.
    A candidate subject is likewise never an enterprise or workspace ID.
    """
    owners = defaultdict(list)
    for sector, records in owned_records.items():
        for record in records:
            if isinstance(record.get("url"), str):
                owners[record["url"]].append((sector, record))
    sources, subjects = {}, {}
    counts = Counter()
    for g in inv.fair_queue(groups):
        counts[g.lane] += 1
        if g.lane not in LANES:
            continue
        if not g.pairs or g.sector not in inv.SECTORS:
            # Never silently prepare a partly populated review group.
            raise ValueError("Routed group lacks complete Source linkage")
        subject = subjects.setdefault((g.sector, g.subject), {
            "sector":g.sector, "research_subject":g.subject,
            "owner_scope":"requires_authenticated_existing_scope",
            "groups":[], "source_pairs":set()})
        subject["groups"].append(g.digest)
        subject["source_pairs"].update(g.pairs)
        for pair in g.pairs:
            if pair not in sources:
                candidates = owners[pair[0]]
                route = ("source_owner_acquisition_and_admission_required" if not candidates else
                         "ambiguous_source_owner_hold" if len(candidates)!=1 else
                         "existing_operations_require_effective_recheck" if
                         any(candidates[0][1].get(f) for f in OPERATION_FIELDS) else
                         "existing_source_category_and_revision_decision_required")
                sources[pair] = {"url":pair[0],"sha256":pair[1],
                    "host_hint":urlsplit(pair[0]).hostname,
                    "route":route,"sectors":set(),"groups":set(),
                    "strict_current_revision":"requires_existing_source_owner_readback",
                    "staging_and_retention":"requires_independent_effective_decisions",
                    "priority":g.priority}
            ticket = sources[pair]
            ticket["sectors"].add(g.sector)
            ticket["groups"].add(g.digest)
            ticket["priority"] = min(ticket["priority"], g.priority)
    source_rows = [dict(t,sectors=sorted(t["sectors"]),groups=sorted(t["groups"]))
                   for t in sources.values()]
    source_rows.sort(key=lambda t:(t["priority"],-len(t["groups"]),t["url"],t["sha256"]))
    subject_rows = [dict(t,source_pairs=sorted(t["source_pairs"])) for t in subjects.values()]
    subject_rows.sort(key=lambda t:(inv.SECTORS.index(t["sector"]),t["research_subject"]))
    return {"source_tickets":source_rows,"subject_tickets":subject_rows,"research_counts":dict(counts)}


def aggregate(worklist):
    """Non-sensitive portfolio view; no claimed effective rights or private data."""
    src, sub = worklist["source_tickets"], worklist["subject_tickets"]
    return {"research_counts":worklist["research_counts"],"distinct_source_revisions":len(src),
            "source_routes":dict(Counter(t["route"] for t in src)),
            "sector_subject_queues":{s:sum(t["sector"]==s for t in sub) for s in inv.SECTORS},
            "source_dependency_edges":sum(len(t["groups"]) for t in src),
            "source_ticket_digest":inv.canonical_digest(src),
            "subject_ticket_digest":inv.canonical_digest(sub),
            "effective_source_operations_verified":0,"private_owner_scopes_verified":0,
            "production_activation":"HOLD","canonical_mutations":0}


def main():
    import argparse
    from cios.applications.flora.research_intelligence import source_import
    parser=argparse.ArgumentParser()
    parser.add_argument("checkpoint")
    args=parser.parse_args()
    groups,unresolved=inv.inventory(inv.read_checkpoint(args.checkpoint))
    # Unknown input must not produce a misleading complete activation package.
    if unresolved:
        raise SystemExit("Activation inventory HOLD: unresolved input files")
    records={}
    for sector in inv.SECTORS:
        try:
            records[sector]=source_import.current_source_records("utilities" if sector=="energy" else sector)
        except (ValueError,KeyError,OSError):
            records[sector]=[]
    print(json.dumps(aggregate(plan(groups,records)),indent=2,sort_keys=True))


if __name__=="__main__":
    main()
