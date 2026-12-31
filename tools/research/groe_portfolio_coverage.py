"""Read-only whole-portfolio scale census on an exact research-only checkpoint.

Counts candidate groups, never certified or canonical twins. No source
acquisition, semantic catalogue, owner access, rights or promotions.
"""
from collections import Counter,defaultdict
import argparse,json,subprocess
from pathlib import Path
from cios.applications.flora.memory import structured_facts as vocabulary
from . import groe_factory_inventory as inv, groe_factory_delivery as factory
from . import groe_factory_normalise as norm, groe_factory_verify as ver

def summary(checkpoint,groups,rows,previous_screen=(),*,include_queue=False):
    data={s:Counter() for s in inv.SECTORS}
    subjects=defaultdict(set);pairs=defaultdict(set);blockers=Counter();ready_labels=defaultdict(set)
    recognized={u for _,_,u in vocabulary.PREDICATES.values()}
    for aliases in ver.STRUCTURED_ALIASES.values():recognized.update(aliases)
    compatible=[];source_usage=Counter()
    verified={x['digest'] for x in previous_screen if x['original_screen_all_dependencies_exact']}
    for g in groups:
        c=data[g.sector];c['all_candidate_groups']+=1;c[g.lane]+=1
        subjects[g.sector].add(g.subject)
        if g.lane!='independent_review':
            c['inventory_hold_or_refresh']+=1
            continue
        if g.digest not in rows:
            c['row_identity_hold']+=1;continue
        pairs[g.sector].update(g.pairs)
        row,blob=rows[g.digest];dk=norm.docket(g,row,blob)
        c['docketed_groups']+=1;c['explicit_measure_positions']+=len(dk.measures)
        blockers.update(dk.blockers)
        structural=set(dk.blockers)-{'complete_narrative_review_required','metric_source_link_requires_review'}
        if structural or not dk.measures:
            shape='structure_or_qualifier_review'
        else:
            units=[ver.pointer(row,m.axes[4]) for m in dk.measures]
            if all(u in ver.MONEY_UNITS for u in units):
                shape='monetary_shape'
            elif all(u in recognized for u in units):
                shape='structured_shape'
            elif all(u in recognized or u in ver.MONEY_UNITS for u in units):
                shape='mixed_shape'
            else:shape='unsupported_or_qualified_unit'
        c[shape]+=1
        if g.digest in verified:c[shape+'_previous_exact_originals']+=1
        if shape in ('monetary_shape','structured_shape','mixed_shape'):
            ready_labels[g.sector].add(g.subject)
            compatible.append((g,shape,len(dk.measures)))
            source_usage.update(g.pairs)
    sector={}
    for s,c in data.items():
        sector[s]=dict(c)|{'distinct_raw_subject_labels':len(subjects[s]),'distinct_source_revision_pairs':len(pairs[s]),
            'raw_subject_labels_with_compatible_unit_shape':len(ready_labels[s])}
    total=dict(sum(data.values(),Counter()))|{'distinct_source_revision_pairs':len(set.union(set(),*pairs.values())),
        'distinct_sector_subject_labels':sum(map(len,subjects.values())),
        'sector_subject_labels_with_compatible_shape':sum(map(len,ready_labels.values()))}
    total['compatible_unit_shape_groups']=len(compatible)
    total['distinct_source_revision_pairs_in_compatible_shapes']=len(source_usage)
    total['source_dependencies_in_compatible_shapes']=sum(source_usage.values())
    total['source_revisions_shared_by_multiple_compatible_groups']=sum(n>1 for n in source_usage.values())
    report=dict(status='research_inventory_and_unit_shape_only',checkpoint=checkpoint,sectors=sector,total=total,
                structural_blockers=dict(blockers),promotion_authority=False,canonical_mutations=0)
    if include_queue:
        # The existing fair queue maintains sector coverage. Source overlap
        # supports acquisition reuse, not legal/semantic eligibility; no raw
        # issuer content or private identity is copied into this worklist.
        idx={g.digest:(shape,positions) for g,shape,positions in compatible}
        report['compatible_shape_worklist']=[
            dict(sector=g.sector,group_id=g.id,group_sha256=g.digest,research_path=g.path,
                 shape=idx[g.digest][0],measure_positions=idx[g.digest][1],
                 source_revision_pairs=[dict(locator_sha256=inv.canonical_digest(u),original_sha256=h,
                    candidate_groups_sharing_revision=source_usage[u,h]) for u,h in g.pairs],
                 previous_original_screen_all_exact=g.digest in verified)
            for g in inv.fair_queue([g for g,_,_ in compatible])]
    return report

def certification_planning(checkpoint):
    """Latest research-only planning matrices; never a certification denominator."""
    tree=subprocess.check_output(['git','ls-tree','-r','-z',checkpoint,'--',inv.ROOT])
    latest={}
    for entry in tree.split(b'\0'):
        if not entry:continue
        meta,path=entry.split(b'\t',1);mode,kind,blob=meta.decode().split();path=path.decode()
        if not path.endswith('-certification-requirements-and-field-gap-matrix.json'):continue
        m=inv.RUN.match(path.rsplit('/',1)[-1])
        if not m or m[2] not in inv.SECTORS:continue
        ver.require(mode=='100644' and kind=='blob')
        run=int(m[1]);sector=m[2]
        if sector not in latest or latest[sector][0]<run:latest[sector]=(run,path,blob)
        elif latest[sector][0]==run:raise ver.ReviewHold('Ambiguous planning matrix')
    result={}
    keys={'factual_families_each','analytical_models_each','role_overlays_each',
          'industry_schedule_rows','assurance_rows','field_domains','planning_rows_not_denominator'}
    for sector,(run,path,blob) in latest.items():
        ver.require(int(subprocess.check_output(['git','cat-file','-s',blob]))<=8_000_000)
        matrix=json.loads(subprocess.check_output(['git','cat-file','blob',blob]))
        counts=matrix.get('counts')
        ver.require(matrix.get('run_index')==run and isinstance(counts,dict) and set(counts)==keys
                    and all(type(n) is int and 0<=n<=10000 for n in counts.values()))
        subjects=matrix.get('enterprise_before_after_fields')
        ver.require(isinstance(subjects,dict) and len(subjects)==2)
        expected=len(subjects)*sum(counts[k] for k in ('factual_families_each','analytical_models_each','role_overlays_each'))+counts['industry_schedule_rows']+counts['assurance_rows']
        ver.require(expected==counts['planning_rows_not_denominator'])
        result[sector]=dict(run=run,path=path,blob=blob,enterprise_research_scopes=len(subjects),
                            counts=counts,stages=matrix['stages'])
    return dict(status='research_only_planning_rows_not_certification_denominator',checkpoint=checkpoint,
                sectors=result,planning_rows=sum(x['counts']['planning_rows_not_denominator'] for x in result.values()),
                enterprise_research_scopes=sum(x['enterprise_research_scopes'] for x in result.values()),
                existing_owner_certification_status='not inspected',promotion_authority=False)
    
def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('checkpoint');parser.add_argument('--prior-screen',type=Path);parser.add_argument('--planning-only',action='store_true');parser.add_argument('--queue',action='store_true')
    args=parser.parse_args()
    if args.planning_only:
        print(json.dumps(certification_planning(args.checkpoint),indent=2));return
    groups,rows=factory.load_cycle_checkpoint(args.checkpoint)
    previous=json.loads(args.prior_screen.read_text())['worklist'] if args.prior_screen else []
    print(json.dumps(summary(args.checkpoint,groups,rows,previous,include_queue=args.queue),indent=2))
if __name__=='__main__':main()
