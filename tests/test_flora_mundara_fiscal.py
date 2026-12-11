"""The fiscal drill-down and dated stories share the same public Source boundary."""

import json

from cios.applications.flora import mundara_experience as experience, mundara_fiscal as fiscal, mundara_warm as warm
from cios.applications.flora.public_routes import public_request_target
from cios.applications.flora.research_intelligence.source_lifecycle import lifecycle_path
from cios.applications.flora.storage import atomic_write_json


def test_ons_fiscal_measures_and_tool_return(monkeypatch, tmp_path):
    monkeypatch.setenv('FLORA_DATA_DIR', str(tmp_path))
    observed = fiscal.observations()
    assert set(observed) == set(fiscal.MEASURES)
    assert str(observed['deficit'][0][-1]) == '151.567'
    assert str(observed['debt'][0][-1]) == '2924.5'
    assert str(observed['gdp'][0][-1]) == '3044.594'

    for measure in fiscal.MEASURES:
        topic = 'fiscal-' + measure
        assert public_request_target(experience.ROOT + '?topic=' + topic)
        assert public_request_target(experience.ROOT + '?view=tools&back=landscape.' + topic)
        html = experience.render(experience.ROOT, topic=topic)
        assert 'Fiscal history' in html and 'View the full historical figures' in html
        assert fiscal.MEASURES[measure].series in html
        assert f'view=landscape&amp;topic={topic}' in experience.tools(experience.ROOT, 'landscape.' + topic)
    assert not public_request_target(experience.ROOT + '?topic=fiscal-private')


def test_withdrawal_removes_fiscal_values_and_story_together(monkeypatch, tmp_path):
    monkeypatch.setenv('FLORA_DATA_DIR', str(tmp_path))
    receipt = '?period=16-november&story=fiscal'
    assert public_request_target(warm.EDITION + receipt)
    assert '£151.6bn' in warm.editorial('16-november', 'fiscal')
    assert 'Follow the story' in warm.editorial('16-november', 'fiscal')
    lifecycle = json.loads(fiscal.PUBLIC_REVISIONS.read_text())
    psf_url = fiscal.observations()['deficit'][1]['url']
    next(r for r in lifecycle['revisions'] if r['url'] == psf_url)['lifecycle'] = 'withdrawn'
    atomic_write_json(lifecycle_path(), lifecycle)

    assert set(fiscal.observations()) == {'gdp'}
    html = experience.render(experience.ROOT, topic='fiscal-deficit')
    assert '£151.6bn' not in html and 'The source revision for this measure is unavailable' in html
    assert '£3,044.6bn' in html
    assert 'Story unavailable' in warm.editorial('16-november', 'fiscal')
