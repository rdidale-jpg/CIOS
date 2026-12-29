"""Build a bounded research-review queue, offline, from exact Git objects.

No product imports, credentials, network requests, live storage or authority.
A queue position is not a disposition, admission, or certification decision.
"""
from collections import Counter, defaultdict
from hashlib import sha1, sha256
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'docs/flora-runtime/groe-li2'
CHECKPOINT = 'a88af119947797f337d4c4461993329fdf8e1d63'
# Explicit research strands, not inferred canonical IDs or route ownership.
COHORTS = (
    (22, 'government', ('DEFRA', 'HMRC'), 'UKG', ('Department for Environment, Food and Rural Affairs', 'HMRC')),
    (23, 'energy', ('NG', 'SSE'), 'UKE', ('National Grid', 'SSE')),
    (24, 'technology', ('ARM', 'MS'), 'UKT', ('Arm Holdings', 'Microsoft')),
    (25, 'telecommunications', ('BT', 'V3'), 'UKTEL', ('BT Group', 'VodafoneThree')),
    (26, 'banking', ('LBG', 'NWG'), 'UKB', ('Lloyds Banking Group', 'NatWest')),
    (27, 'aviation', ('EZJ', 'BA'), 'UKA', ('easyJet', 'British Airways')),
)
PINS = (
    ('625ec16b2e6d0957a53e332aa93c8b1dbdc94b5f', 'be03f7c9b92a71257a38aecb73324b770a1306e0'),
    ('607dd245b9ece15b2d8c45522afd1a1a629f50a7', '804f139b41112d19f6b86e44073924a5459a9e28'),
    ('73fccd706d0cb5011d7f707abcf435b34bec410a', 'c5a8a8e0e956bccbd7c87416a5cbdc2e5bbf9e48'),
    ('499a39e85d5bfb5c4b066d7d0cbf99b9c7977279', 'b1f9cda586fc9d27d6874d5f062f4b2b2e68e009'),
    ('97b19aabefe3d1f2a90117f9d1f848d50a634d50', '8a5b0d40d5207702b5cdbd0c090265af59cd186f'),
    ('d95d3c7856733a7a06ab0b90659a3cafd0f081bc', 'b936338108c6b1e6dbe131edbb6f05c8bde73171'),
)
LANES = ('exception_review', 'reference_twin_review', 'enterprise_review', 'industry_review', 'maintenance_review')
# Rotate between industries within each ordinary lane, not by volume.
ROTATION = ('banking', 'aviation', 'government', 'energy', 'technology', 'telecommunications')
CANDIDATE_CLASSES = {'materially_new_revised_or_mixed_candidate', 'new_revised_or_mixed_candidate'}


def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode()


def read_pin(path, blob):
    raw = subprocess.check_output(['git', 'show', f'{CHECKPOINT}:{path}'], cwd=ROOT)
    if sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest() != blob:
        raise ValueError(f'Checkpoint blob mismatch: {path}')
    return json.loads(raw)


def lane_for(row, enterprise, *, legacy=False):
    disposition = row.get('research_disposition', row.get('disposition'))
    count = row.get('count_class')
    if not isinstance(disposition, str) or not disposition:
        raise ValueError('Missing explicit research disposition')
    if count not in CANDIDATE_CLASSES | {'revalidation_only', 'held_only'}:
        if not (legacy and count is None and disposition.startswith(('new_', 'mixed_', 'revised_'))):
            raise ValueError('Unknown research classification')
    # A mixed/held group is reviewed as a whole. No extraction of the purportedly
    # safe subset. Additional source/identity conflicts can emerge in review.
    if count == 'held_only' or re.search(r'held|hold|contradict|supersed|withdraw|restated|revis(ed|ion)|reconcil', disposition.lower()):
        return 'exception_review'
    if count == 'revalidation_only':
        return 'maintenance_review'
    if row['strand'] in ('LBG', 'EZJ'):
        return 'reference_twin_review'
    return 'enterprise_review' if enterprise else 'industry_review'


def round_robin(items):
    buckets = defaultdict(list)
    for row in sorted(items, key=lambda r: r['group_id']):
        buckets[row['industry']].append(row)
    ordered = []
    for n in range(max(map(len, buckets.values()), default=0)):
        for domain in ROTATION:
            if n < len(buckets[domain]):
                ordered.append(buckets[domain][n])
    return ordered


def build(read=read_pin):
    items, cohorts, inputs = [], [], []
    seen = set()
    for (run, domain, strands, industry, names), (delta_blob, matrix_blob) in zip(COHORTS, PINS, strict=True):
        prefix = f'docs/research/mundara-dot-pilot-20261227/2026-12-29-run-{run}-{domain}-certification-'
        delta_path = prefix + 'deduplicated-delta.json'
        matrix_path = prefix + ('field-gap-matrix.json' if run < 25 else 'requirements-and-field-gap-matrix.json')
        delta, matrix = read(delta_path, delta_blob), read(matrix_path, matrix_blob)
        inputs.append({'run':run,'delta':delta_path,'delta_blob':delta_blob,'matrix':matrix_path,'matrix_blob':matrix_blob})
        field_counts = Counter()
        if run < 25:
            for row in matrix['rows']:
                name = row.get('enterprise', row.get('profile', row.get('subject')))
                if name not in names:
                    raise ValueError('Unknown field-gap subject')
                field_counts[strands[names.index(name)]] += 1
        else:
            for strand, rows in matrix['enterprise_before_after_fields'].items():
                field_counts[strand] = len(rows)
        if field_counts != Counter({s:7 for s in strands}):
            raise ValueError('Incomplete or unknown field-gap slice')
        groups = delta['records' if run < 25 else 'groups']
        local = []
        for i,row in enumerate(groups):
            strand, group = row['strand'], row['group_id']
            if strand not in (*strands, industry) or not re.fullmatch(f'{"D" if run == 22 and strand == "HMRC" else "R"}{run}-{strand}-[0-9]+', group) or group in seen:
                raise ValueError(f'Unknown or duplicate candidate group: {group}')
            seen.add(group)
            local.append({'group_id':group,'industry':domain,'strand':strand,
                          'lane':lane_for(row, strand in strands, legacy=run==22),
                          'research_disposition':row.get('research_disposition',row.get('disposition')),
                          'pointer':f'$.{"records" if run < 25 else "groups"}[{i}]',
                          'row_sha256':sha256(canonical(row)).hexdigest()})
        if {r['strand'] for r in local} != set((*strands, industry)):
            raise ValueError('Missing research strand')
        items.extend(local)
        cohorts.append({'industry':domain,'run':run,'profiles':list(names),
                        'field_tracks':sum(field_counts.values()),'groups':len(local),
                        'lanes':dict(Counter(r['lane'] for r in local))})
    queue = [r for lane in LANES for r in round_robin(r for r in items if r['lane']==lane)]
    return {'schema':'groe-li2-review-v1','checkpoint':CHECKPOINT,'snapshot_date':'2026-12-29',
            'scope':'Six recent research waves only (22–27); not the full retained inventory',
            'authority':'review_only_no_admission_or_certification','inputs':inputs,
            'cohorts':cohorts,'counts':{'groups':len(queue),'profiles':sum(len(c['profiles']) for c in cohorts),
            'field_tracks':sum(c['field_tracks'] for c in cohorts),'industries':len(cohorts),
            'lanes':dict(Counter(r['lane'] for r in queue))}, 'queue':queue}


if __name__ == '__main__':
    # stdout only; caller may capture a reviewed snapshot. Replaying is identical.
    print(json.dumps(build(), ensure_ascii=False, sort_keys=True, indent=2))
