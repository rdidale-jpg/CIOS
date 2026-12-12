import json

from cios.applications.flora import mundara_decisions as decisions, mundara_experience as x
from cios.applications.flora import mundara_twin_evidence
from cios.applications.flora.public_routes import public_request_target
from cios.applications.flora.research_intelligence.source_lifecycle import lifecycle_path
from cios.applications.flora.storage import atomic_write_json


def test_decision_briefs_and_context(monkeypatch, tmp_path):
    monkeypatch.setenv('FLORA_DATA_DIR', str(tmp_path))
    assert len(decisions.BRIEFS) == 6
    for path, brief in decisions.BRIEFS.items():
        assert public_request_target(path + '?view=forces&topic=decision')
        assert not public_request_target(x.PLACES[path].parent + '?view=forces&topic=decision')
        body = x.render(path, 'forces', 'decision')
        for text in ('Decision brief', 'Outcome ownership', 'Commercial hypothesis', 'Next investigation', 'Dated evidence'):
            assert text in body
        assert 'No eligible disclosures' not in body, brief.entity
        assert public_request_target(path + '?view=tools&back=forces.decision')
        assert path + '?view=forces&amp;topic=decision' in x.tools(path, 'forces.decision')


def test_withdrawn_arm_does_not_hide_bt_or_leak_receipt(monkeypatch, tmp_path):
    monkeypatch.setenv('FLORA_DATA_DIR', str(tmp_path))
    arm = mundara_twin_evidence.published_evidence('arm')[0]
    data = json.loads(mundara_twin_evidence._RELEASE_REVISIONS.read_text())
    next(r for r in data['revisions'] if r['sha256'] == arm['revision'])['lifecycle'] = 'withdrawn'
    atomic_write_json(lifecycle_path(), data)
    withdrawn = x.render(x.connected.ARM, 'forces', 'decision')
    assert arm['title'] not in withdrawn and arm['revision'] not in withdrawn
    assert 'Oracle put Arm-designed silicon on its cloud roadmap' in withdrawn
    assert 'FY26 coverage' in x.render(x.connected.BT, 'forces', 'decision')


def test_easyjet_bundle_uses_retained_dated_inputs(monkeypatch, tmp_path):
    monkeypatch.setenv('FLORA_DATA_DIR', str(tmp_path))
    page = x.render(x.AVIATION+'/easyjet', 'forces', 'decision')
    assert '356 aircraft' in page and '1,202 routes' in page
    assert 'Skywise' in page and '5 October 2026' in page
    assert 'contract value or buying intent' in page
    from cios.applications.flora import easyjet_capabilities
    original = easyjet_capabilities._read_assessment

    def corrected():
        record = original()
        next(row for row in record['claims'] if row['id']=='AV-CHAT')['statement'] = 'Corrected source.'
        return record

    monkeypatch.setattr(easyjet_capabilities, '_read_assessment', corrected)
    page = x.render(x.AVIATION+'/easyjet', 'forces', 'decision')
    assert '5 October 2026' not in page and '356 aircraft' in page
