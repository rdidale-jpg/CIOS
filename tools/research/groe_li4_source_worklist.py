"""Offline Source-owner review requests and typed-pointer structural audit.

Exact revision is a worklist key, not an authorisation token. The caller must
not use this file as an admission ledger, Source state, or canonical mapping.
No network, private repositories, runtime write path or credential handling.
"""
from collections import Counter, defaultdict
from hashlib import sha256
import json
import re

from tools.research.groe_li2_review import canonical
from tools.research.groe_li4_intake import (
    BASE, CHECKPOINT, REFERENCE, REFERENCE_BLOB, build as build_intake,
    read_pin, registry_index,
)

DIGEST = re.compile(r'[0-9a-f]{64}')


def revision_id(url, digest):
    if not isinstance(url, str) or not url or not isinstance(digest, str) or not DIGEST.fullmatch(digest):
        raise ValueError('Missing exact revision')
    return sha256(canonical([url, digest])).hexdigest()


def resolve_ref(group, ref, pairs, *, metric=False):
    """Resolve the exact source occurrence without interpreting its content."""
    key = ref.get('revision_key' if metric else 'exact_revision_key')
    pair = pairs.get(key)
    if not pair:
        return None, 'unresolved_revision_key'
    if (not isinstance(ref.get('locator'), str) or not ref['locator'].strip()
            or {'strand':group['strand'], 'source_alias':ref.get('source_alias')} not in pair['aliases']
            or group['group_id'] not in pair['used_by_group_ids']):
        return None, 'unresolved_source_occurrence'
    if metric and not any(
            (s.get('source_alias'),s.get('exact_revision_key')) == (ref.get('source_alias'),key)
            for s in group.get('source_refs',[])):
        return None, 'outside_group_dependencies'
    return revision_id(pair['exact_original_url'],pair['sha256']), None


def source_request_status(registry, url, digest):
    """Mirror strict singleton-current semantics, not a live state claim."""
    active = {value for (locator,value),state in registry.items() if locator==url and state=='current'}
    if active == {digest}:
        return 'current_reference_only'
    if len(active)>1:
        return 'ambiguous_current_reference'
    if active:
        return 'different_current_reference'
    if (url,digest) in registry:
        return 'not_current_reference'
    return 'absent_from_reference'


def compile_requests(intake, inputs, registry):
    # Inputs must already be read from the exact pinned research blobs.
    # Verify every row against the retained queue, including its immutable digest.
    queue = intake['review_queue']
    rank = {row['group_id']:i for i,row in enumerate(queue)}
    if len(rank)!=len(queue):
        raise ValueError('Ambiguous intake queue')
    by_id = {row['group_id']:row for row in queue}
    groups, requests = {}, {}
    pointer_ids = {}
    all_pointer_status = Counter()
    for wave, delta, manifest in inputs:
        pairs = {}
        for pair in manifest['exact_revision_pairs']:
            key = pair['revision_key']
            if key in pairs:
                raise ValueError('Ambiguous manifest key')
            pairs[key] = pair
            rid = revision_id(pair['exact_original_url'],pair['sha256'])
            previous = requests.setdefault(rid,{
                'source_request_id':rid,'original_url':pair['exact_original_url'],'revision_sha256':pair['sha256'],
                'reference_status':source_request_status(registry,pair['exact_original_url'],pair['sha256']),
                'manifest_occurrences':[],'dependent_group_ids':set(),
                'structurally_linked_metric_pointers':0})
            previous['manifest_occurrences'].append({'run':wave,'revision_key':key})
        local = {}
        for n, group in enumerate(delta['groups']):
            gid = group['group_id']
            if gid in groups or gid not in by_id or (
                sha256(canonical(group)).hexdigest()!=by_id[gid]['row_sha256']):
                raise ValueError('Duplicate, changed or unknown intake group')
            local[gid] = group
            dependencies, blockers = set(), Counter()
            for ref in group.get('source_refs',[]):
                rid, hold = resolve_ref(group,ref,pairs)
                if hold:
                    blockers[hold]+=1
                else:
                    dependencies.add(rid)
                    requests[rid]['dependent_group_ids'].add(gid)
            if not group.get('source_refs'):
                blockers['missing_group_dependencies']+=1
            groups[gid] = {'group_id':gid,'run':wave,'pointer':f'$.groups[{n}]',
                           'revision_requests':sorted(dependencies),'dependency_holds':dict(blockers),
                           'typed_pointer_status':Counter(),'unresolved_pointer_ids':[]}
        for metric in delta['typed_metric_pointers']:
            gid,pid = metric.get('group_id'),metric.get('pointer')
            if (gid not in local or not isinstance(pid,str) or not DIGEST.fullmatch(pid) or pid in pointer_ids):
                raise ValueError('Unbound or repeated typed pointer')
            pointer_ids[pid] = gid
            group = local[gid]
            rid, hold = (resolve_ref(group,metric,pairs,metric=True)
                         if metric.get('strand')==group['strand'] else (None,'unresolved_strand'))
            status = hold or 'structurally_linked_not_validated'
            groups[gid]['typed_pointer_status'][status]+=1
            all_pointer_status[status]+=1
            if hold:
                groups[gid]['unresolved_pointer_ids'].append(pid)
            else:
                requests[rid]['structurally_linked_metric_pointers']+=1
    # A missing wave must never be reported as assessed.
    expected = {r['group_id'] for r in queue if r['source_status']!='not_assessed_this_snapshot'}
    if set(groups)!=expected:
        raise ValueError('Missing or unexpected audited groups')
    for gid, row in groups.items():
        references = [requests[rid]['reference_status'] for rid in row['revision_requests']]
        row['review_blockers'] = sorted(
            (['unresolved_exact_source_dependencies'] if row['dependency_holds'] else []) +
            (['unresolved_typed_pointer'] if row['unresolved_pointer_ids'] else []) +
            (['not_all_revisions_current_in_reference'] if not references or
               any(s!='current_reference_only' for s in references) else []) +
            ['live_owned_source_state_not_inspected','source_operation_not_established',
             'canonical_owner_binding_not_established','independent_acceptance_not_established'])
        row['typed_pointer_status'] = dict(row['typed_pointer_status'])
    ordered = list(requests.values())
    for row in ordered:
        row['dependent_group_ids']=sorted(row['dependent_group_ids'],key=rank.__getitem__)
    # Shared revision gets earliest affected group's existing priority; no
    # group is released just because its earliest dependency was reviewed.
    ordered.sort(key=lambda r:(min((rank[g] for g in r['dependent_group_ids']),default=len(queue)),
                               r['source_request_id']))
    return {
        'schema':'groe-li4-source-review-requests-v1','checkpoint':intake['checkpoint'],
        'authority':'offline_requests_not_approval_not_live_source_state',
        'reference_registry_scope':'pinned_repository_reference_only',
        'review_contract':{
            'owner':'existing Source owner','requested_purpose':'candidate factual integrity and future scoped reconciliation review',
            'operations_to_resolve':['access','processing','numerical_reuse','measurement_retention','source_linking'],
            'separate_future_operations':['seller_display','export','expression_redistribution'],
            'audience':'owner_review_only_proposed','legal_use_category':'existing compatible category to be verified; exceptions held',
            'not_authorised':['protected_expression_copy','source_lifecycle_write','canonical_admission','public_display',
                              'automated_promotion','private_access','certification']},
        'counts':{'groups_assessed':len(groups),'groups_not_assessed':len(queue)-len(groups),
                  'source_requests':len(ordered),'revision_occurrences':sum(len(r['manifest_occurrences']) for r in ordered),
                  'reference_status':dict(Counter(r['reference_status'] for r in ordered)),
                  'groups_with_unresolved_dependencies':sum(bool(r['dependency_holds']) for r in groups.values()),
                  'groups_with_unresolved_typed_pointers':sum(bool(r['unresolved_pointer_ids']) for r in groups.values()),
                  'typed_pointers':len(pointer_ids),'typed_pointer_status':dict(all_pointer_status)},
        'source_requests':ordered,'group_review':[
            groups.get(r['group_id'],{'group_id':r['group_id'],'review_blockers':[
                'earlier_wave_not_assessed_by_this_source_review','live_owned_source_state_not_inspected',
                'source_operation_not_established','canonical_owner_binding_not_established',
                'independent_acceptance_not_established']}) for r in queue]}


def build(*, checkpoint=CHECKPOINT):
    intake = build_intake(checkpoint=checkpoint)
    registry = registry_index(read_pin(REFERENCE,REFERENCE_BLOB,BASE)['revisions'])
    inputs = [(w['run'],read_pin(w['delta_path'],w['delta_blob'],checkpoint),
               read_pin(w['manifest_path'],w['manifest_blob'],checkpoint)) for w in intake['inputs']]
    return compile_requests(intake,inputs,registry)


if __name__ == '__main__':
    print(json.dumps(build(),ensure_ascii=False,sort_keys=True,separators=(',',':')))
