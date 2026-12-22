"""Native twin selectors stay bounded to the published scope and evidence owners."""

from cios.applications.flora import mundara_experience as experience, mundara_twin_analysis as twin
from cios.applications.flora.mundara_investment import DOCUMENTS, revision_snapshot
from cios.applications.flora.public_routes import public_request_target
from cios.applications.flora.research_intelligence.source_lifecycle import lifecycle_path
from cios.applications.flora.storage import atomic_write_json


def test_shared_lenses_keep_entity_context_and_reject_unknown_selectors():
    for path, place in experience.PLACES.items():
        if path == experience.ROOT:
            continue
        for view, topics in twin.TOPICS.items():
            for topic, title in topics:
                url = experience._topic_url(view, topic, path)
                assert public_request_target(url)
                html = experience.render(path, view, topic)
                assert f'<h2>{title.replace("&", "&amp;")}</h2>' in html
                assert f'<title>{place.title.replace("&", "&amp;")} · Mundara</title>' in html
                assert 'id="twin-evidence"' in html
                assert 'Intelligence Desk' not in html
                assert public_request_target(path + f'?view=tools&back={view}.{topic}')
        assert not public_request_target(path + '?view=inside&topic=finance')
        assert not public_request_target(path + '?view=landscape&topic=operations&enterprise=other')


def test_national_grid_native_finance_obeys_withdrawal(monkeypatch, tmp_path):
    monkeypatch.setenv('FLORA_DATA_DIR', str(tmp_path))
    live = experience.render(experience.GRID, 'landscape', 'finance')
    assert '£3.722bn' in live
    assert '£28.1bn' not in live
    rail = live.split('aria-label="Related intelligence"', 1)[1].split('</nav>', 1)[0]
    assert rail.count('>Financial performance</a>') == 1
    assert public_request_target(experience.GRID + '?topic=financial-performance')
    lifecycle = revision_snapshot()
    lifecycle['revisions'][0]['lifecycle'] = 'withdrawn'
    atomic_write_json(lifecycle_path(), lifecycle)
    withdrawn = experience.render(experience.GRID, 'landscape', 'finance')
    assert '£3.722bn' not in withdrawn
    assert DOCUMENTS['nrg-ng-h127']['revision'] not in withdrawn
    assert 'Revision unavailable for calculation' in withdrawn


def test_native_lloyds_financial_comparisons_and_easyjet_dated_evidence():
    lloyds = experience.render(experience.BANKING + '/lloyds', 'landscape', 'finance')
    assert 'H1 2025' in lloyds and 'H1 2026' in lloyds
    assert 'Underlying profit before tax' in lloyds
    assert 'Insurance, Pensions &amp; Investments' in lloyds
    easyjet = experience.render(experience.AVIATION + '/easyjet', 'forces', 'timeline')
    assert '2023-11-03' in easyjet
    assert '2026-10-05' in easyjet
    assert 'Skywise' in easyjet


def test_new_source_scopes_and_withdrawal_observed_on_native_routes(monkeypatch, tmp_path):
    import json
    from cios.applications.flora import mundara_twin_evidence

    monkeypatch.setenv('FLORA_DATA_DIR', str(tmp_path))
    scopes = (
        (experience.connected.ARM, 'Licensing and royalties drive different parts of revenue', 'USD billion'),
        (experience.connected.BT, 'A lower revenue year with higher reported profit before tax', '19654'),
        (experience.connected.DEFRA, 'Departmental expenditure against its voted funding', '7843.2'),
    )
    for path, title, amount in scopes:
        rendered = experience.render(path, 'landscape', 'finance')
        assert title in rendered and amount in rendered
        for other_path, other_title, _ in scopes:
            if other_path != path:
                assert other_title not in rendered

    revisions = json.loads(mundara_twin_evidence._RELEASE_REVISIONS.read_text())
    arm = mundara_twin_evidence.published_evidence('arm')[0]
    for record in revisions['revisions']:
        if record['sha256'] == arm['revision']:
            record['lifecycle'] = 'withdrawn'
    atomic_write_json(lifecycle_path(), revisions)
    for topic in (None, 'finance'):
        rendered = experience.render(experience.connected.ARM, 'landscape', topic)
        assert arm['revision'] not in rendered
        assert scopes[0][1] not in rendered
    assert scopes[1][1] in experience.render(experience.connected.BT, 'landscape', 'finance')
