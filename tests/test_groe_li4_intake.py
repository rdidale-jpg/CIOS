"""Offline preparation checks; no production records, credentials or network."""
import json
from hashlib import sha256
from collections import Counter
from copy import deepcopy
import subprocess

import pytest

from tools.research.groe_li4_intake import (
    ROOT, CHECKPOINT, PRIOR_CHECKPOINT, WAVE33_CHECKPOINT, build, read_pin, registry_index, source_group,
)

SNAPSHOT = ROOT/'docs/flora-runtime/groe-li4/intake.json'


def test_frozen_factory_queue():
    data = json.loads(SNAPSHOT.read_bytes())
    rows = data['review_queue']
    counts = data['counts']
    assert data['authority'] == 'candidate_review_only_no_admission'
    assert len(rows) == len({r['group_id'] for r in rows}) == counts['groups'] == 753
    assert counts['retained'] == 456 and counts['added'] == 297
    assert Counter(r['industry'] for r in rows) == counts['industries']
    assert len(counts['industries']) == 6
    assert counts['profiles'] == len(data['latest_research_field_tracks']) == 18
    assert counts['latest_field_tracks'] == 126
    assert all(len(r['fields']) == 7 for r in data['latest_research_field_tracks'].values())
    assert counts['source_group_status'] == Counter(r['source_status'] for r in rows)
    assert counts['source_group_status'] == {'mixed_reference_status':2,'no_current_reference':559,
                                              'not_assessed_this_snapshot':189,'unresolved_reference':3}
    assert counts['distinct_revision_status'] == {'absent':564,'current':1}
    prior = json.loads((ROOT/'docs/flora-runtime/groe-li2/review-snapshot.json').read_bytes())['queue']
    prior += json.loads((ROOT/'docs/flora-runtime/groe-li3/intake.json').read_bytes())['added_groups']
    by_id = {r['group_id']:r for r in rows}
    for old in prior:
        assert old['row_sha256'] == by_id[old['group_id']]['row_sha256']
    assert sum(r['proposed_material_worklist_link'] for r in rows) == counts['proposed_material_linked_groups']


def test_reproduce_exact_checkpoint_if_present():
    # Research branch remains unmerged; ordinary source-only checkout may lack object.
    if subprocess.run(['git','cat-file','-e',CHECKPOINT+'^{commit}'], cwd=ROOT).returncode:
        pytest.skip('Exact unmerged research object unavailable; offline reproduction requires pinned research object')
    current=build()
    assert current == json.loads(SNAPSHOT.read_bytes())
    prior=build(checkpoint=PRIOR_CHECKPOINT)
    raw=(json.dumps(prior,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode()
    assert sha256(raw).hexdigest()=='c095901bb044575deb062bad1f565fa8b0d01104027dc06d66159ade01e31bd5'
    by_id={r['group_id']:r for r in current['review_queue']}
    assert len(prior['review_queue'])==602 and all(by_id[r['group_id']]==r for r in prior['review_queue'])
    wave33=build(checkpoint=WAVE33_CHECKPOINT)
    raw=(json.dumps(wave33,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode()
    assert sha256(raw).hexdigest()=='555fc2043f6c68b10f44bd83e8affd23e5df67a7ae5ff36d3ad0709ef558681b'
    assert len(wave33['review_queue'])==654 and all(by_id[r['group_id']]==r for r in wave33['review_queue'])


@pytest.fixture
def source_fixture():
    group = {'strand':'S','group_id':'G','source_refs':[
        {'source_alias':'A','exact_revision_key':'R','locator':'page 2'}]}
    pairs = {'R':{'exact_original_url':'https://example.invalid/report','sha256':'a'*64,
                  'aliases':[{'strand':'S','source_alias':'A'}], 'used_by_group_ids':['G']}}
    registry = {('https://example.invalid/report','a'*64):'current'}
    return group, pairs, registry


def test_revision_gate_exact_source_and_complete_group(source_fixture):
    group,pairs,registry = source_fixture
    assert source_group(group,pairs,registry) == 'all_current_reference_only'
    assert source_group(group,pairs,{}) == 'no_current_reference'
    assert source_group(group,pairs,{('https://example.invalid/report','b'*64):'current'}) == 'no_current_reference'
    assert source_group(group,pairs,{('https://example.invalid/report','a'*64):'superseded'}) == 'no_current_reference'
    for key,bad in [('source_alias','wrong'),('locator',''),('exact_revision_key','missing')]:
        altered=deepcopy(group);altered['source_refs'][0][key]=bad
        assert source_group(altered,pairs,registry) == 'unresolved_reference'
    assert source_group(dict(group,strand='other'),pairs,registry) == 'unresolved_reference'
    assert source_group(dict(group,group_id='another'),pairs,registry) == 'unresolved_reference'
    assert source_group(dict(group,source_refs=[]),pairs,registry) == 'unresolved_reference'
    group['source_refs'].append({'source_alias':'B','exact_revision_key':'R2','locator':'page 3'})
    pairs['R2'] = {'exact_original_url':'https://example.invalid/other','sha256':'b'*64,
                    'aliases':[{'strand':'S','source_alias':'B'}],'used_by_group_ids':['G']}
    assert source_group(group,pairs,registry) == 'mixed_reference_status'


def test_ambiguous_reference_and_pinned_blob_fail_closed(monkeypatch):
    row={'url':'https://example.invalid/report','sha256':'a'*64,'lifecycle':'current'}
    with pytest.raises(ValueError,match='Ambiguous'):
        registry_index([row,dict(row,lifecycle='superseded')])
    monkeypatch.setattr('tools.research.groe_li4_intake.subprocess.check_output',lambda *a,**kw:b'{}')
    with pytest.raises(ValueError,match='Pinned blob mismatch'):
        read_pin('irrelevant','a'*40)
