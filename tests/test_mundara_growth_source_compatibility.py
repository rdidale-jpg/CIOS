"""Growth requires owner-approved originals without conflating excerpt digests."""
from hashlib import sha256

import pytest

from cios.applications.flora import mundara_growth_capture as growth
from cios.applications.flora.research_intelligence import model
from cios.applications.flora.research_intelligence.source_lifecycle import current_revisions, lifecycle_path
from cios.applications.flora.storage import atomic_write_json


def test_operational_envelope_does_not_make_release_excerpts_originals(monkeypatch, tmp_path):
    monkeypatch.setenv('FLORA_DATA_DIR', str(tmp_path))
    for domain, identifier in [('banking', 'RCO-LBG-009'), ('aviation', 'RCO-EJ-002')]:
        data = model.load_assessment(domain)
        claims = {claim['id']: claim for claim in data['claims']}
        sources = {source['id']: source for source in data['sources']}
        candidate = model.candidate(identifier, data)
        # Even deliberately matching excerpt digests cannot satisfy the policy.
        dependencies = {ref for key in candidate['claim_ids']
                        if model.primary_claim_supported(data, claims[key])
                        for ref in claims[key]['source_ids']}
        atomic_write_json(lifecycle_path(), {'schema_version': '1.0', 'revisions': [
            {'url': sources[key]['retrieval_url'], 'sha256': sources[key]['text_sha256'], 'lifecycle': 'current'}
            for key in dependencies
        ]})
        assert current_revisions()
        assert not growth._current_support(data, candidate, current_revisions())
        assert identifier not in {row['id'] for row, _ in growth._eligible_rows(domain)}


@pytest.mark.parametrize('state', ['current', 'withdrawn', 'superseded', 'missing', 'invalid', 'duplicate', 'unreadable'])
def test_verified_original_and_mixed_dependencies(monkeypatch, tmp_path, state):
    monkeypatch.setenv('FLORA_DATA_DIR', str(tmp_path))
    from cios.applications.flora.research_intelligence import registry

    monkeypatch.setattr(model, 'REPO', tmp_path)
    monkeypatch.setattr(registry, 'snapshot_boundary', lambda domain, repo: tmp_path)
    sources, claims, revisions = [], [], []
    for name in ('a', 'b'):
        quote = 'Synthetic original passage ' + name
        original = quote.encode()
        digest = sha256(original).hexdigest()
        filename = name + '.txt'
        (tmp_path / filename).write_bytes(original)
        url = 'https://www.lloydsbankinggroup.com/' + name
        sources.append({'id': name, 'url': url, 'retrieval_url': url, 'raw_path': filename, 'text_path': filename,
                        'primary_content_sha256': digest, 'text_sha256': digest, 'content_kind': 'verified_download',
                        'verification': 'primary_retrieved', 'retrieved_at': '2026-12-01T00:00:00Z'})
        claims.append({'id': name, 'asset_id': 'enterprise', 'source_ids': [name], 'verification': 'source_supported',
                       'primary_quotes': {name: quote}})
        revisions.append({'url': url, 'sha256': digest, 'lifecycle': 'current' if name == 'b' else state})
    if state != 'missing':
        atomic_write_json(lifecycle_path(), {'schema_version': '1.0', 'revisions': revisions})
    if state == 'invalid':
        lifecycle_path().write_text('{')
    elif state == 'duplicate':
        atomic_write_json(lifecycle_path(), {'schema_version': '1.0', 'revisions': revisions + revisions[:1]})
    elif state == 'unreadable':
        lifecycle_path().unlink()
        lifecycle_path().mkdir()
    current = current_revisions()
    data = {'sources': sources, 'claims': claims, 'enterprise_twin_id': 'enterprise'}
    assert bool(growth._current_support(data, {'claim_ids': ['a', 'b']}, current)) == (state == 'current')
    assert bool(growth._current_support(data, {'claim_ids': ['b']}, current)) == (
        state in {'current', 'withdrawn', 'superseded'})


def test_independently_verified_public_fact_revisions_restore_both_journeys(monkeypatch, tmp_path):
    import json
    from cios.applications.flora.mundara_growth_evidence import RELEASE_REVISIONS, RECORDS

    monkeypatch.setenv('FLORA_DATA_DIR', str(tmp_path))
    def available():
        return {domain: [r['id'] for r, _ in growth._eligible_rows(domain)]
                for domain in ('banking', 'aviation')}

    expected = {'banking': ['RCO-LBG-009'], 'aviation': ['RCO-EJ-002']}
    assert available() == expected
    owned = json.loads(RELEASE_REVISIONS.read_text())
    atomic_write_json(lifecycle_path(), owned)
    assert available() == expected
    lloyds = RECORDS['capture-curve']
    selected = next(row for row in owned['revisions']
                    if (row['url'], row['sha256']) == (lloyds.source_url, lloyds.original_sha256))
    for state in ('withdrawn', 'superseded'):
        selected['lifecycle'] = state
        atomic_write_json(lifecycle_path(), owned)
        assert available() == {'banking': [], 'aviation': ['RCO-EJ-002']}
    lifecycle_path().write_text('{')
    assert available() == {'banking': [], 'aviation': []}
