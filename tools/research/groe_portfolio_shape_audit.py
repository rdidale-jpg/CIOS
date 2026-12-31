"""Read-only portfolio review routing for the existing exact-original worklist.

Given an independently verified original-screen worklist, classify whole
research groups from the recorded immutable Git checkpoint. This does not
verify original bytes again, generate review assertions, register Sources,
produce policy offers, or write canonical data. Output is a QA worklist.
"""
import argparse
from collections import Counter
import json
from pathlib import Path

from . import groe_factory_delivery as factory, groe_factory_inventory as inv
from . import groe_factory_normalise as norm, groe_factory_verify as ver


def audit(worklist, groups, rows):
    idx={g.digest:g for g in groups}
    counts={s:Counter() for s in inv.SECTORS}
    output=[];seen=set()
    for item in worklist["queue"]:
        g=idx[item["digest"]]
        ver.require(g.digest not in seen and g.lane=="independent_review"
                    and g.id==item["group_id"] and g.sector==item["sector"]
                    and g.path==item["research_path"] and len(g.pairs)==item["dependencies"])
        seen.add(g.digest)
        c=counts[g.sector];c["candidate_groups"]+=1
        original_screen=item["all_dependencies_independently_exact_in_this_screen"]
        ver.require(type(original_screen) is bool)
        if original_screen:c["screen_reported_all_original_dependencies_exact"]+=1
        blockers=[];scale=False;n=0
        if g.digest not in rows:
            route="unresolved_row"
        else:
            row,blob=rows[g.digest];dk=norm.docket(g,row,blob);n=len(dk.measures)
            raw_units=[ver.pointer(row,m.axes[4]) if m.axes[4] is not None else None for m in dk.measures]
            blockers=list(dk.blockers)
            structural=set(dk.blockers)-{"complete_narrative_review_required","metric_source_link_requires_review"}
            if structural or not raw_units:
                route="structural_review_needed"
            elif not all(u in ver.MONEY_UNITS for u in raw_units):
                route="nonmonetary_or_mixed_or_unsupported_unit"
            else:
                route="whole_monetary_shape"
                scale=not all(u in factory.prep.CURRENCIES for u in raw_units)
                if scale:c["new_candidate_scale_supported"]+=1
                if original_screen:c["monetary_shape_and_screen_reported_originals_exact"]+=1
        c[route]+=1
        output.append(dict(sector=g.sector,group_id=g.id,digest=g.digest,measure_positions=n,route=route,
            candidate_needs_new_scale=scale,original_screen_all_dependencies_exact=original_screen,
            review_blockers=blockers))
    return dict(status="portfolio_shape_screen_only",research_checkpoint=worklist["research_checkpoint"],
        counts={s:dict(c) for s,c in counts.items()},total=dict(sum(counts.values(),Counter())),
        worklist=output,production_authority=False,promoted_groups=0)


def expanded_audit(worklist,groups,rows):
    """Second-pass shape screen, not a generated semantic catalogue.

    Recognized unit spelling is not evidence that a metric maps to a finite
    predicate. The full exact source context, definition and current state
    must still be reviewed. Mixed unit shapes cannot cross the existing
    single-lane owner contract.
    """
    from cios.applications.flora.memory import structured_facts as vocabulary
    first=audit(worklist,groups,rows)
    known={unit for _,_,unit in vocabulary.PREDICATES.values()}
    for aliases in ver.STRUCTURED_ALIASES.values():known.update(aliases)
    result={s:Counter() for s in inv.SECTORS}
    detail=[]
    for entry in first["worklist"]:
        item=dict(entry);route=entry["route"]
        if route=="nonmonetary_or_mixed_or_unsupported_unit":
            row,_=rows[entry["digest"]]
            # Whole scalar shape implies all original metric positions are
            # known, never flatten compound values or create atoms from prose.
            units=[m["unit"] for m in row["metrics"]]
            money=all(u in ver.MONEY_UNITS for u in units)
            typed=all(u in known for u in units)
            if typed:route="structured_unit_shape"
            elif not money and all(u in known or u in ver.MONEY_UNITS for u in units):
                route="mixed_unit_shape_joint_owner_hold"
            else:route="unsupported_or_qualified_unit_shape"
        item["expanded_route"]=route
        c=result[item["sector"]];c[route]+=1
        if item["original_screen_all_dependencies_exact"]:
            c[route+"_screened_exact_originals"]+=1
        detail.append(item)
    return dict(status="expanded_portfolio_unit_shape_screen_only",research_checkpoint=worklist["research_checkpoint"],
        counts={s:dict(c) for s,c in result.items()},total=dict(sum(result.values(),Counter())),
        worklist=detail,production_authority=False,promoted_groups=0)



def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("verified_worklist",type=Path)
    p.add_argument("--expanded",action="store_true")
    a=p.parse_args()
    with a.verified_worklist.open() as f: worklist=json.load(f)
    groups,rows=factory.load_cycle_checkpoint(worklist["research_checkpoint"])
    print(json.dumps((expanded_audit if a.expanded else audit)(worklist,groups,rows),indent=2))


if __name__=="__main__":
    main()
