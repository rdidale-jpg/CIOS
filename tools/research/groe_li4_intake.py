"""Offline pinned factory preparation. No live calls or authority changes."""
from collections import Counter
from hashlib import sha1, sha256
import json
import subprocess

from tools.research import groe_li2_review as li2, groe_li3_review as li3

ROOT = li2.ROOT
CHECKPOINT = 'f66d6e9d4d3c91e4a965e8983015ee7e0ab0655a'
WAVE33_CHECKPOINT = '60df31fb8b36657e20a1d8a93d355c450b136e46'
PRIOR_CHECKPOINT = '78d819ac24423f5f12a8a9d3938acc21226c634c'
BASE = 'c923c66a189fbdb10fa7086c517afc3c17339210'
REFERENCE = 'cios/applications/flora/research_intelligence/mundara_public_revisions.json'
REFERENCE_BLOB = '9461f04a000c4e00094a9b2179533cc58a01d74c'
EXTRA = (
    (30, 'technology', ('ARM', 'MS'), 'UKT', '576aa69e1c0ed359dc0a2a64b1275e20de74f6b6', '5f1bdac3e42f343de752203586607f0fa7d64e46'),
    (31, 'telecommunications', ('V3', 'CITY'), 'UKTEL', '1680c1c437dd367d491939747f62608bfe560315', 'c7698ea4bcc8e22e97bdd9c2853996cb2b9a80dc'),
    (32, 'banking', ('NBS', 'BUK'), 'UKB', '4aac329e11db45f275cba34fddea34df31d47729', 'fb9e6fbdc40a304fcfbaf1252182e0f3f86583bb'),
    (33, 'aviation', ('LHR', 'NATS'), 'UKA', 'ef98abb942f939cd8c953987861c83df432cada4', '4bb60949dcf07a261dfdcefa4b54180e727f4ab9'),
    (34, 'government', ('DEF', 'HMRC'), 'UKG', '8c346a708c84e5a4d4b6899709e525e335ebe4cd', '68786c6ed60ec438b1f078807f39e7c9bcb411be'),
    (35, 'energy', ('NG', 'SSE'), 'UKE', '5c3d72835890458e45aec1dce8a447bc97863f59', '40ca2389244c5c6fef36670f38c57544d025b93d'),
)
MANIFESTS = dict(enumerate((
    'b7f9c5d5844560adb1e9c4854a824dff5777fd4f',
    '8b9909dc0ecbfde1f6c65cdadc8d6cb25682904a',
    '1feafd498bc3a176a8063e4755f596331c3c5fcf',
    '114551da5461decde63d99754e6763fdb39aa850',
    '21a0e3105b97557d6abf955e4e01a497bb07ea5a',
    'bc87cde4e21b63070fde66181b0381bcee619947',
    '55163f83f02b30db2d786b268077bfa4ca949ead',
    'a1ec12e9a909a10bc804cd5457f3fd9c76e191c2',
    'e860364038f6d825ba24d3efb2ea5ea8f1c3a4ab',
    'ffba2a81776801c79fd18512037dd4d0c636cd7b',
    'dc21871107fff47aa4e48250180702f47324a9f5',
), 25))


def read_pin(path, blob, ref=CHECKPOINT):
    raw = subprocess.check_output(['git', 'show', f'{ref}:{path}'], cwd=ROOT)
    if sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest() != blob:
        raise ValueError(f'Pinned blob mismatch: {path}')
    return json.loads(raw)


def registry_index(revisions):
    index = {}
    for row in revisions:
        key = (row['url'], row['sha256'])
        if key in index:
            raise ValueError('Ambiguous reference registry revision')
        index[key] = row['lifecycle']
    return index


def source_group(row, pairs, registry):
    """Every source pointer must resolve to the exact manifest, scope and locator."""
    statuses = []
    for ref in row.get('source_refs', []):
        entry = pairs.get(ref.get('exact_revision_key'))
        if not entry or not ref.get('locator') or (
            {'strand':row['strand'], 'source_alias':ref.get('source_alias')}
            not in entry['aliases']
        ) or row['group_id'] not in entry['used_by_group_ids']:
            statuses.append('unresolved_reference')
            continue
        statuses.append(registry.get((entry['exact_original_url'],entry['sha256']), 'absent'))
    if not statuses or 'unresolved_reference' in statuses:
        return 'unresolved_reference'
    if all(s == 'current' for s in statuses):
        return 'all_current_reference_only'
    if 'current' in statuses:
        return 'mixed_reference_status'
    return 'no_current_reference'


def build(read=None, *, checkpoint=CHECKPOINT):
    last_wave = {PRIOR_CHECKPOINT:32,WAVE33_CHECKPOINT:33,CHECKPOINT:35}.get(checkpoint)
    if last_wave is None:
        raise ValueError('Unreviewed checkpoint')
    if read is None:
        def read(path,blob,ref=checkpoint):
            return read_pin(path,blob,ref)
    # Reconstruct all preceding snapshots from the new candidate; changed history fails.
    prior = li2.build(read)
    deployed = li3.build(read)
    if deployed != json.loads((ROOT / 'docs/flora-runtime/groe-li3/intake.json').read_text()):
        raise ValueError('LI-3 overlap differs from deployed review snapshot')
    queue = prior['queue'] + deployed['added_groups']
    cohorts = [(*c[:4], *p) for c,p in zip(li2.COHORTS,li2.PINS,strict=True) if c[0]>=25]
    cohorts += list(li3.EXTRA) + [c for c in EXTRA if c[0] <= last_wave]
    registry = registry_index(read(REFERENCE,REFERENCE_BLOB,BASE)['revisions'])
    latest_fields, links, source_status, revisions, inputs = {}, {}, {}, set(), []
    existing = {row['group_id']: row for row in queue}
    for run, domain, strands, industry, delta_blob, matrix_blob in cohorts:
        prefix = f'docs/research/mundara-dot-pilot-20261227/2026-12-29-run-{run}-{domain}-certification-'
        dp, mp, sp = [prefix+s+'.json' for s in ('deduplicated-delta','requirements-and-field-gap-matrix','source-manifest')]
        delta, matrix, manifest = read(dp,delta_blob),read(mp,matrix_blob),read(sp,MANIFESTS[run])
        inputs.append({'run':run,'delta_path':dp,'matrix_path':mp,'manifest_path':sp,
                       'delta_blob':delta_blob,'matrix_blob':matrix_blob,'manifest_blob':MANIFESTS[run]})
        pairs = {}
        for pair in manifest['exact_revision_pairs']:
            key = pair['revision_key']
            if key in pairs:
                raise ValueError('Ambiguous revision key')
            pairs[key] = pair
            revisions.add((pair['exact_original_url'],pair['sha256']))
        group_strands = {}
        for i,row in enumerate(delta['groups']):
            gid,strand = row['group_id'],row['strand']
            if gid in group_strands or strand not in (*strands,industry):
                raise ValueError(f'Ambiguous group or scope: {gid}')
            group_strands[gid] = strand
            status = source_group(row,pairs,registry)
            source_status[gid] = status
            if run > 29:
                if gid in existing:
                    raise ValueError(f'Unexpected replay: {gid}')
                new = {'group_id':gid,'industry':domain,'strand':strand,
                       'lane':li2.lane_for(row,strand in strands),
                       'research_disposition':row['research_disposition'],
                       'pointer':f'$.groups[{i}]','row_sha256':sha256(li2.canonical(row)).hexdigest()}
                queue.append(new)
                existing[gid] = new
            elif gid not in existing or existing[gid]['row_sha256'] != sha256(li2.canonical(row)).hexdigest():
                raise ValueError('Previously reviewed row changed')
        if set(group_strands.values()) != set((*strands,industry)):
            raise ValueError('Incomplete industry wave')
        links.update(li3.crosswalk(matrix,group_strands,strands))
        for strand in strands:
            fields = matrix['enterprise_before_after_fields'][strand]
            latest_fields[strand] = {'industry':domain,'run':run,'enterprise':fields[0]['enterprise'],
                'fields':[{'domain':f['domain'],'candidate_group_ids':f['claim_refs'],
                           'held_refs':f.get('held_claim_refs'),'proposed_requirement_ids':f['requirement_refs'],
                           'missing_or_held':bool(f['missing_or_held'])} for f in fields]}
    # Prior three waves have no equivalent manifest audit; never infer their status.
    for row in queue:
        source_status.setdefault(row['group_id'],'not_assessed_this_snapshot')
    order = li3.review_order(queue,links)
    if len(order)!=len(existing) or set(order)!=set(existing):
        raise ValueError('Queue must cover every group exactly once')
    return {'schema':'groe-li4-offline-preparation-v1','authority':'candidate_review_only_no_admission',
            'checkpoint':checkpoint,'deployed_base':BASE,'reference_registry_blob':REFERENCE_BLOB,
            'reference_registry_scope':'repository_reference_not_live_owned_source_state',
            'inputs':inputs,'earlier_inputs':prior['inputs'][:3],'counts':{'groups':len(queue),'retained':len(deployed['review_order']),
             'added':len(queue)-len(deployed['review_order']),'industries':dict(Counter(r['industry'] for r in queue)),
             'profiles':len(latest_fields),'latest_field_tracks':sum(len(r['fields']) for r in latest_fields.values()),
             'source_group_status':dict(Counter(source_status.values())),
             'distinct_revision_status':dict(Counter(registry.get(k,'absent') for k in revisions)),
             'explicitly_linked_groups':len(links),
             'proposed_material_linked_groups':sum(any(x['tier']=='M' for x in rs) for rs in links.values())},
            'latest_research_field_tracks':latest_fields,'review_queue':[
                {'group_id':gid,'lane':existing[gid]['lane'],'industry':existing[gid]['industry'],
                 'strand':existing[gid]['strand'],'research_disposition':existing[gid]['research_disposition'],
                 'row_sha256':existing[gid]['row_sha256'],
                 'source_status':source_status[gid],'pointer':existing[gid]['pointer'],
                 'proposed_material_worklist_link':any(x['tier']=='M' for x in links.get(gid,[]))}
                for gid in order]}

if __name__ == '__main__':
    print(json.dumps(build(),ensure_ascii=False,sort_keys=True,separators=(',',':')))
