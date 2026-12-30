"""Offline review queue checks, independent of the mutable research branch."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess

import pytest

from tools.research.groe_li2_review import CHECKPOINT, COHORTS, LANES, PINS, ROOT, lane_for, read_pin, round_robin
from tools.research.groe_li2_owner_evolution import AFTER, BEFORE, PATH, verify_proposal

SNAPSHOT = ROOT / 'docs/flora-runtime/groe-li2/review-snapshot.json'


def test_snapshot_is_bounded_and_conservative():
    raw = SNAPSHOT.read_bytes()
    assert sha256(raw).hexdigest() == '498297d04f3c012c1f2f4a54529de1e526551be036217f04033c7d2f5ce19d23'
    data = json.loads(raw)
    assert data['checkpoint'] == CHECKPOINT
    assert data['authority'] == 'review_only_no_admission_or_certification'
    counts, queue = data['counts'], data['queue']
    assert (counts['groups'], counts['profiles'], counts['field_tracks'], counts['industries']) == (356,12,84,6)
    assert len(queue) == len({r['group_id'] for r in queue}) == 356
    assert len({r['row_sha256'] for r in queue}) == len(queue)
    assert Counter(r['lane'] for r in queue) == counts['lanes']
    assert Counter(r['industry'] for r in queue) == {r['industry']:r['groups'] for r in data['cohorts']}
    assert queue == [r for lane in LANES for r in round_robin(x for x in queue if x['lane']==lane)]
    assert [(r['delta_blob'],r['matrix_blob']) for r in data['inputs']] == list(PINS)
    assert all(re.fullmatch(r'\$\.(records|groups)\[\d+\]',r['pointer']) for r in queue)
    assert all(set(r)=={'group_id','industry','strand','lane','research_disposition','pointer','row_sha256'} for r in queue)
    assert {r['strand'] for r in queue if r['lane']=='reference_twin_review'} == {'LBG','EZJ'}
    assert {r['industry'] for r in queue if r['lane']=='enterprise_review'} == {c[1] for c in COHORTS}
    assert all('hold' not in r['research_disposition'] and 'held' not in r['research_disposition']
               for r in queue if r['lane']!='exception_review')


def test_hold_beats_reference_and_industry_priority():
    for strand in ('LBG','EZJ','UKA'):
        for disposition in ('held_only','new_candidate_with_material_contradiction_hold','revised_candidate_with_held_predecessor'):
            assert lane_for({'strand':strand,'research_disposition':disposition,'count_class':'new_revised_or_mixed_candidate'},strand!='UKA')=='exception_review'
        assert lane_for({'strand':strand,'research_disposition':'revalidation_only','count_class':'revalidation_only'},strand!='UKA')=='maintenance_review'
    with pytest.raises(ValueError):
        lane_for({'strand':'LBG','research_disposition':'new_candidate','count_class':'unknown'},True)


def test_wrong_pinned_blob_rejected(monkeypatch):
    monkeypatch.setattr(subprocess,'check_output',lambda *a,**k:b'{}')
    with pytest.raises(ValueError,match='blob mismatch'):
        read_pin('unimportant',PINS[0][0])


def test_exact_proposed_memory_owner_digest():
    after=(ROOT/PATH).read_bytes()
    from tools.research import groe_li8_owner_evolution as li8
    if li8.present(ROOT):
        li8.assert_exact_successor(ROOT)
        after=li8.memory_predecessor(after)
    assert sha256(after).hexdigest()==AFTER
    # The exact historical predecessor is checked in the full history workflow;
    # this test remains executable in a shallow checkout with no extra fetch.
    with pytest.raises(AssertionError,match='historical'):
        verify_proposal(b'not the owner',after)
    assert BEFORE != AFTER
