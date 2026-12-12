"""First-party public observations retain exact owner and Source boundaries."""
import json

from cios.applications.flora import mundara_twin_evidence as evidence
from cios.applications.flora.research_intelligence.source_lifecycle import lifecycle_path
from cios.applications.flora.storage import atomic_write_json


def test_first_party_evidence_uses_exact_twin_ownership(monkeypatch, tmp_path):
    monkeypatch.setenv('FLORA_DATA_DIR', str(tmp_path))
    examples = {
        'arm': ('arm-oci-roadmap', 'Arm Holdings plc'),
        'bt': ('bt-unit-ebitda', 'BT Group plc'),
        'defra': ('defra-fy26-outturn', 'Department for Environment, Food and Rural Affairs'),
        'easyjet': ('easyjet-h126-customer', 'easyJet plc'),
        'lloyds': ('lloyds-q326-income', 'Lloyds Banking Group plc'),
        'national-grid': ('grid-h127-profit', 'National Grid plc'),
    }
    observed = set()
    for key, (identifier, publisher) in examples.items():
        findings = evidence.published_evidence(key)
        assert all(row['publisher'] == publisher for row in findings)
        assert identifier in {row['id'] for row in findings}
        for finding in findings:
            assert finding['id'] not in observed
            assert finding['perimeter'] and finding['period'] and finding['locator']
            assert all(metric['label'] and metric['unit'] for metric in finding['metrics'])
            observed.add(finding['id'])
    assert not evidence.published_evidence('equinix')
    assert not evidence.published_evidence('technology/arm')


def test_recent_defra_withdrawal_keeps_prior_and_other_twin_sources(monkeypatch, tmp_path):
    monkeypatch.setenv('FLORA_DATA_DIR', str(tmp_path))
    data = json.loads(evidence._RELEASE_REVISIONS.read_text())
    active = {row['id']: row for row in evidence.published_evidence('defra')}
    revision = active['defra-fy26-outturn']['revision']
    next(row for row in data['revisions'] if row['sha256'] == revision)['lifecycle'] = 'withdrawn'
    atomic_write_json(lifecycle_path(), data)

    remaining = evidence.published_evidence('defra')
    assert all(row['revision'] != revision for row in remaining)
    assert 'defra-spending' in {row['id'] for row in remaining}
    assert 'bt-unit-ebitda' in {row['id'] for row in evidence.published_evidence('bt')}
