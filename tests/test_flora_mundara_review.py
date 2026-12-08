"""Proof of the isolated journey and its existing Source boundary."""
from copy import deepcopy
from pathlib import Path

import pytest

from cios.applications.flora import mundara_investment, mundara_views
from cios.applications.flora.public_routes import public_request_target
from cios.applications.flora.research_intelligence.source_lifecycle import lifecycle_path
from cios.applications.flora.storage import atomic_write_json
from cios.applications.flora.web.mundara_review import review_target


@pytest.fixture
def isolated_source(monkeypatch, tmp_path):
    monkeypatch.setenv('FLORA_DATA_DIR', str(tmp_path))
    snapshot = mundara_investment.revision_snapshot()
    atomic_write_json(lifecycle_path(), snapshot)
    return snapshot


def test_reconciliation_shared_across_levels(isolated_source):
    company, policy = mundara_investment.investment()
    assert company['uk'] == 3722
    assert company['other'] == 2985
    assert company['group'] == 6707
    assert company['prior'] == 2440
    assert company['change'] == 1282
    assert format(company['growth'], '.1f') == '52.5'
    assert policy == (10300, 3200, 14600, 28100)
    for path in mundara_views.LEVELS:
        assert '£3.722bn' in mundara_views.render(path, 'landscape', {})
        assert '£28.1bn' in mundara_views.render(path, 'forces', {})
    assert '£28.1bn' not in mundara_views.render(mundara_views.ROOT, 'landscape', {})


@pytest.mark.parametrize('state', ['withdrawn', 'superseded', 'disputed', 'expired', 'unverified'])
def test_source_change_isolates_dependent_outputs(isolated_source, state):
    altered = deepcopy(isolated_source)
    altered['revisions'][0]['lifecycle'] = state
    replacement = deepcopy(altered['revisions'][0])
    replacement.update(sha256='0' * 64, lifecycle='current')
    altered['revisions'].append(replacement)
    atomic_write_json(lifecycle_path(), altered)
    for path in mundara_views.LEVELS:
        html = mundara_views.render(path, 'landscape', {})
        assert '£3.722bn' not in html
        assert '£1.282bn' not in html
        assert 'Revision unavailable for calculation' in html
        assert '£28.1bn' in mundara_views.render(path, 'forces', {})
    atomic_write_json(lifecycle_path(), isolated_source)
    assert mundara_investment.investment()[0]['uk'] == 3722


def test_source_restriction_and_missing_owner_state(monkeypatch, isolated_source):
    source = mundara_investment.DOCUMENTS['nrg-ng-h127']
    monkeypatch.setitem(source, 'restrictions', ['withheld in fixture'])
    assert mundara_investment.investment()[0] is None
    Path(lifecycle_path()).unlink()
    assert mundara_investment.investment() == (None, None)


def test_review_and_public_routes_share_the_finite_targets():
    for path in (*mundara_views.LEVELS, *mundara_views.ART_ROUTES):
        assert public_request_target(path)
        assert review_target(path)
    for target in ('/mundara/uk?view=bad', '/mundara/uk?view=',
                   '/mundara/uk?view=inside&view=forces', '/mundara/uk?workspace_id=private',
                   '/mundara/art/uk?view=inside', '/mundara/art/../../data', '/mundara/uk/extra'):
        assert not review_target(target)
        assert not public_request_target(target)
