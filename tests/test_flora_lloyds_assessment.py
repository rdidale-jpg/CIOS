"""Retention and lifecycle proof for the read-only Lloyds assessment."""
from copy import deepcopy
from dataclasses import replace

import pytest

from cios.applications.flora import lloyds_assessment as assessment, lloyds_gold as gold


@pytest.mark.parametrize('stream,focus', [('landscape', 'group'), ('inside', 'operations'), ('forces', 'markets')])
def test_working_assessment_is_contextual_and_all_findings_have_current_lineage(stream, focus):
    query = {'stream': [stream], 'focus': [focus]}
    opening = gold.render(query, canonical=True)
    assert 'Inspect the executive assessment' in opening and 'detail=assessment' in opening
    rendered = gold.render(dict(query, detail=['assessment']), canonical=True)
    profile = assessment.load()
    assert 'Executive Intelligence Assessment' in rendered
    assert 'independent review pending' in rendered
    assert 'Assessment scope and limitations' in rendered
    assert 'Reassessment needed' not in rendered
    assert rendered.count('Inspect reasoning and evidence') == len(profile['findings'])
    for finding in profile['findings']:
        assert len(finding['domains']) >= 3
        assert all(finding[key] for key in ('alternative', 'counter', 'unknown', 'response', 'decision', 'reassess'))
        for _, target_stream, target_focus, detail in finding['routes']:
            gold.resolve({'stream': [target_stream], 'focus': [target_focus], 'detail': [detail]})


def test_withdrawal_and_revised_evidence_suppress_only_affected_reasoning(monkeypatch):
    original = gold.ceo_facts
    view = {'stream': ['inside'], 'focus': ['operations'], 'detail': ['assessment']}
    for revision, label in ((False, 'Evidence unavailable'), (True, 'Evidence revised')):
        def changed(data, facts):
            current = deepcopy(original(data, facts))
            key = 'LBG-CE-MORTGAGESPEED'
            if revision:
                current[key] = replace(current[key], text='Lloyds described a revised mortgage verification time.')
            else:
                del current[key]
            return current

        monkeypatch.setattr(gold, 'ceo_facts', changed)
        opening = gold.render(dict(view, detail=['']), canonical=True)
        assert 'One mortgage check sped up' not in opening
        assert 'New accounts show activity' in opening
        if not revision:
            assert 'Vertex AI supports the disclosed check' not in opening
        rendered = gold.render(view, canonical=True)
        assert 'Reassessment needed' in rendered
        assert label + ' · LBG-CE-MORTGAGESPEED' in rendered
        assert 'The measures cover a mortgage step' not in rendered
        assert 'BCB loans moved from £28.3bn' in rendered
        assert assessment.load()['version'] == 'v1.0'


def test_forces_swot_points_to_the_source_bound_findings():
    rendered = gold.render({'stream': ['forces'], 'focus': ['analysis']}, canonical=True)
    assert 'Assessed SWOT' in rendered
    for item in ('commercial', 'earnings', 'wealth', 'renewal'):
        assert 'detail=assessment#finding-' + item in rendered
