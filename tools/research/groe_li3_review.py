"""Incremental, pinned research intake; no product data or admissions."""
from collections import Counter, defaultdict
from hashlib import sha1, sha256
import json
import re
import subprocess

from tools.research.groe_li2_review import (
    ROOT, COHORTS, LANES, PINS, ROTATION, build as build_prior, canonical, lane_for,
)

CHECKPOINT = '548cc15d765513756f3878a30119e9b49a5edf95'
PRIOR = ROOT / 'docs/flora-runtime/groe-li2/review-snapshot.json'
PRIOR_SHA = '498297d04f3c012c1f2f4a54529de1e526551be036217f04033c7d2f5ce19d23'
EXTRA = (
    (28, 'government', ('DEFRA', 'HMRC'), 'UKG', '179b707942b90bc6788e7f34aa5570f75a6cf054', '9b469c7a3b6e090e42fbecdbb6249ccd2e6b7e1e'),
    (29, 'energy', ('NG', 'SSE'), 'UKE', 'b49c57862c3add9cbd2389c6b0d88f02da9f18c3', '0d04a054fd79c795b10ff0ab1da4c22761200454'),
)


def read_pin(path, blob):
    raw = subprocess.check_output(['git', 'show', f'{CHECKPOINT}:{path}'], cwd=ROOT)
    if sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest() != blob:
        raise ValueError(f'Pinned research changed: {path}')
    return json.loads(raw)


def ingest(previous, incoming):
    """Keep earlier entries; replay only identical rows; reject changed IDs."""
    indexed = {}
    for row in previous:
        if row['group_id'] in indexed:
            raise ValueError('Duplicate prior ID')
        indexed[row['group_id']] = row
    added, replayed = [], []
    for row in incoming:
        key = row['group_id']
        if key in indexed:
            if indexed[key] != row:
                raise ValueError(f'Conflicting retained group: {key}')
            replayed.append(key)
        else:
            indexed[key] = row
            added.append(row)
    return added, replayed


def crosswalk(matrix, groups, strands):
    """Only explicit research group/requirement pairs; never accepted atoms."""
    linked = defaultdict(set)
    for strand in strands:
        worklist = matrix['requirements_crosswalk'][strand]['native_source_worklist']
        requirements = {r['requirement_id']:r['schedule_tier'] for r in worklist}
        if len(requirements) != len(worklist):
            raise ValueError('Ambiguous research requirement')
        fields = matrix['enterprise_before_after_fields'][strand]
        if len(fields) != 7:
            raise ValueError('Changed or incomplete field worklist')
        for field in fields:
            for gid in field['claim_refs']:
                if groups.get(gid) != strand:
                    raise ValueError('Unresolved research group/strand')
                for rid in field['requirement_refs']:
                    if rid not in requirements:
                        raise ValueError('Unknown research requirement')
                    linked[gid].add((rid, requirements[rid]))
    return {gid:[{'id':rid,'tier':tier} for rid,tier in sorted(links)]
            for gid,links in sorted(linked.items())}


def review_order(queue, links):
    """Exception first; then reference twins, enterprise, industry, maintenance.

    Within ordinary enterprise lanes, proposed material worklist links first
    within each cohort; rotate between industries each round. Unknown links
    are retained and never interpreted as immaterial or not applicable.
    """
    result = []
    for lane in LANES:
        buckets = defaultdict(list)
        for row in queue:
            if row['lane'] == lane:
                buckets[row['industry']].append(row)
        for rows in buckets.values():
            rows.sort(key=lambda r: (
                not (lane in {'reference_twin_review','enterprise_review'} and
                     any(x['tier'] == 'M' for x in links.get(r['group_id'], []))),
                r['group_id']))
        for i in range(max(map(len, buckets.values()), default=0)):
            for industry in ROTATION:
                if i < len(buckets[industry]):
                    result.append(buckets[industry][i]['group_id'])
    return result


def build(read=read_pin):
    raw = PRIOR.read_bytes()
    if sha256(raw).hexdigest() != PRIOR_SHA:
        raise ValueError('Unreviewed predecessor snapshot')
    prior = json.loads(raw)
    # Exact overlap verified against the newer commit, not assumed from names.
    reconstructed = build_prior(read)
    if reconstructed != prior:
        raise ValueError('Earlier research changed — hold and review')
    incoming, inputs, links = [], [], {}
    for (run, domain, strands, industry, _), pins in zip(COHORTS, PINS, strict=True):
        if run < 25:
            continue  # older matrix has no explicit requirement crosswalk
        prefix = f'docs/research/mundara-dot-pilot-20261227/2026-12-29-run-{run}-{domain}-certification-'
        matrix = read(prefix+'requirements-and-field-gap-matrix.json', pins[1])
        links.update(crosswalk(matrix, {r['group_id']:r['strand'] for r in prior['queue']}, strands))
    for run, domain, strands, industry, delta_blob, matrix_blob in EXTRA:
        prefix = f'docs/research/mundara-dot-pilot-20261227/2026-12-29-run-{run}-{domain}-certification-'
        dp, mp = prefix+'deduplicated-delta.json', prefix+'requirements-and-field-gap-matrix.json'
        delta, matrix = read(dp,delta_blob), read(mp,matrix_blob)
        inputs.append({'run':run,'industry':domain,'delta':dp,'delta_blob':delta_blob,'matrix':mp,'matrix_blob':matrix_blob})
        group_strands = {}
        for i,row in enumerate(delta['groups']):
            gid,strand=row['group_id'],row['strand']
            prefix_strand='DEF' if run==28 and strand=='DEFRA' else strand
            if (strand not in (*strands,industry) or gid in group_strands or
                    not re.fullmatch(f'R{run}-{prefix_strand}-[0-9]+',gid)):
                raise ValueError('Duplicate or unresolved research group')
            group_strands[gid]=strand
            incoming.append({'group_id':gid,'industry':domain,'strand':strand,
                'lane':lane_for(row,strand in strands),
                'research_disposition':row['research_disposition'],
                'pointer':f'$.groups[{i}]','row_sha256':sha256(canonical(row)).hexdigest()})
        if set(group_strands.values()) != set((*strands,industry)):
            raise ValueError('Missing research strand')
        links.update(crosswalk(matrix,group_strands,strands))
    added,replayed=ingest(prior['queue'],incoming)
    queue=prior['queue']+added
    return {'schema':'groe-li3-intake-v1','checkpoint':CHECKPOINT,
            'snapshot_date':'2026-12-29','prior_sha256':PRIOR_SHA,
            'authority':'review_only_no_admission_or_certification','inputs':inputs,
            'retained_groups':len(prior['queue']),'verified_overlap':len(reconstructed['queue']),
            'added_groups':added,'replayed_incoming_ids':replayed,
            'group_requirement_links':{gid:[r['id'] for r in rows] for gid,rows in links.items()},
            'material_linked_ids':sorted(gid for gid,rows in links.items() if any(r['tier']=='M' for r in rows)),
            'review_order':review_order(queue,links),
            'counts':{'groups':len(queue),'added':len(added),'linked_groups':len(links),
                      'material_linked_groups':sum(any(x['tier']=='M' for x in rows) for rows in links.values()),
                      'lanes':dict(Counter(r['lane'] for r in queue)),
                      'industries':dict(Counter(r['industry'] for r in queue))}}


if __name__ == '__main__':
    print(json.dumps(build(),ensure_ascii=False,sort_keys=True,separators=(',',':')))
