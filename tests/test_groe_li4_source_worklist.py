"""Structural Source-review requests; no approval or live-state assertions."""
from copy import deepcopy
from hashlib import sha256
import json
import subprocess

import pytest

from tools.research.groe_li2_review import canonical
from tools.research.groe_li4_intake import CHECKPOINT, PRIOR_CHECKPOINT, WAVE33_CHECKPOINT, ROOT
from tools.research.groe_li4_source_worklist import (
    build, compile_requests, resolve_ref, revision_id, source_request_status,
)

SNAPSHOT = ROOT/'docs/flora-runtime/groe-li4/source-review-requests.json'
URL='https://example.invalid/annual-report'
DIGEST='a'*64


def test_frozen_source_requests():
    data=json.loads(SNAPSHOT.read_bytes())
    assert data['authority']=='offline_requests_not_approval_not_live_source_state'
    assert data['counts']=={
        'groups_assessed':564,'groups_not_assessed':189,
        'groups_with_unresolved_dependencies':3,'groups_with_unresolved_typed_pointers':1,
        'source_requests':565,'revision_occurrences':565,'typed_pointers':6963,
        'reference_status':{'absent_from_reference':557,'current_reference_only':1,'different_current_reference':7},
        'typed_pointer_status':{'structurally_linked_not_validated':6958,'unresolved_revision_key':5}}
    requests=data['source_requests']
    ids={r['source_request_id'] for r in requests}
    assert len(requests)==len(ids)==565
    groups={r['group_id']:r for r in data['group_review']}
    assert len(groups)==753
    assert all('source_operation_not_established' in g['review_blockers'] for g in groups.values())
    assert all('live_owned_source_state_not_inspected' in g['review_blockers'] for g in groups.values())
    assert all('canonical_owner_binding_not_established' in g['review_blockers'] for g in groups.values())
    assert {g['group_id'] for g in groups.values() if g.get('dependency_holds')} == {
        'R25-UKTEL-15','R31-CITY-17','R32-BUK-16'}
    assert len(groups['R32-BUK-16']['unresolved_pointer_ids'])==5
    for request in requests:
        assert request['source_request_id']==revision_id(request['original_url'],request['revision_sha256'])
        for gid in request['dependent_group_ids']:
            assert request['source_request_id'] in groups[gid]['revision_requests']
    assert sum(r['structurally_linked_metric_pointers'] for r in requests)==6958


def test_exact_checkpoint_reproduction_if_available():
    if subprocess.run(['git','cat-file','-e',CHECKPOINT+'^{commit}'],cwd=ROOT).returncode:
        pytest.skip('Exact unmerged research object unavailable')
    current=build()
    assert current==json.loads(SNAPSHOT.read_bytes())
    prior=build(checkpoint=PRIOR_CHECKPOINT)
    raw=(json.dumps(prior,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode()
    assert sha256(raw).hexdigest()=='dfc1f2a07114bd9370ee549898533c710b5b01e8f0eb93ac3403eede3ba739ee'
    groups={r['group_id']:r for r in current['group_review']}
    assert all(groups[r['group_id']]==r for r in prior['group_review'])
    wave33=build(checkpoint=WAVE33_CHECKPOINT)
    raw=(json.dumps(wave33,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode()
    assert sha256(raw).hexdigest()=='036e741e22bc4e85581973a8fde4cf36f5ce2be19dac9ace1c87413c4d52a246'
    assert len(wave33['group_review'])==654 and all(groups[r['group_id']]==r for r in wave33['group_review'])


def test_exact_current_is_singleton_and_url_sensitive():
    assert source_request_status({},URL,DIGEST)=='absent_from_reference'
    assert source_request_status({(URL,DIGEST):'current'},URL,DIGEST)=='current_reference_only'
    assert source_request_status({(URL,'b'*64):'current'},URL,DIGEST)=='different_current_reference'
    assert source_request_status({(URL,DIGEST):'superseded'},URL,DIGEST)=='not_current_reference'
    assert source_request_status({(URL,DIGEST):'current',(URL,'b'*64):'current'},URL,DIGEST)=='ambiguous_current_reference'
    assert source_request_status({(URL+'/other',DIGEST):'current'},URL,DIGEST)=='absent_from_reference'


@pytest.fixture
def packet():
    group={'group_id':'G','strand':'S','source_refs':[{'source_alias':'A','exact_revision_key':'R','locator':'p1'}]}
    pair={'revision_key':'R','exact_original_url':URL,'sha256':DIGEST,
          'aliases':[{'strand':'S','source_alias':'A'}],'used_by_group_ids':['G']}
    metric={'group_id':'G','strand':'S','source_alias':'A','revision_key':'R','locator':'p1, cell 5','pointer':'c'*64}
    queue={'checkpoint':CHECKPOINT,'review_queue':[{
        'group_id':'G','row_sha256':sha256(canonical(group)).hexdigest(),'source_status':'all_current_reference_only'}]}
    inputs=[(25,{'groups':[group],'typed_metric_pointers':[metric]},{'exact_revision_pairs':[pair]})]
    return queue,inputs


def test_reference_current_can_never_confer_source_or_canonical_approval(packet):
    queue,inputs=packet
    data=compile_requests(queue,inputs,{(URL,DIGEST):'current'})
    group=data['group_review'][0]
    assert group['typed_pointer_status']=={'structurally_linked_not_validated':1}
    assert 'not_all_revisions_current_in_reference' not in group['review_blockers']
    assert 'source_operation_not_established' in group['review_blockers']
    assert 'canonical_owner_binding_not_established' in group['review_blockers']
    assert 'independent_acceptance_not_established' in group['review_blockers']


def test_exact_occurrence_cannot_be_mapped_from_label_or_route(packet):
    _,inputs=packet
    _,delta,manifest=inputs[0]
    group,metric=delta['groups'][0],delta['typed_metric_pointers'][0]
    pair=manifest['exact_revision_pairs'][0]
    assert resolve_ref(group,metric,{'R':pair},metric=True)==(revision_id(URL,DIGEST),None)
    assert resolve_ref(group,dict(metric,source_alias='wrong'),{'R':pair},metric=True)[1]=='unresolved_source_occurrence'
    assert resolve_ref(group,dict(metric,locator=''),{'R':pair},metric=True)[1]=='unresolved_source_occurrence'
    assert resolve_ref(group,dict(metric,revision_key='missing'),{'R':pair},metric=True)[1]=='unresolved_revision_key'
    assert resolve_ref(dict(group,source_refs=[]),metric,{'R':pair},metric=True)[1]=='outside_group_dependencies'


def test_missing_or_mutated_group_and_duplicate_pointer_denied(packet):
    queue,inputs=packet
    with pytest.raises(ValueError,match='Missing or unexpected'):
        compile_requests(queue,[],{})
    changed=deepcopy(inputs);changed[0][1]['groups'][0]['strand']='other'
    with pytest.raises(ValueError,match='changed'):
        compile_requests(queue,changed,{})
    changed=deepcopy(inputs);changed[0][1]['typed_metric_pointers']*=2
    with pytest.raises(ValueError,match='repeated typed pointer'):
        compile_requests(queue,changed,{})
    changed=deepcopy(inputs);changed[0][2]['exact_revision_pairs']*=2
    with pytest.raises(ValueError,match='Ambiguous manifest key'):
        compile_requests(queue,changed,{})
