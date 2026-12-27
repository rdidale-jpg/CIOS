"""P6 host sections, reconciled display geometry, and fail-closed evidence."""
from decimal import Decimal
import json

import pytest

from cios.applications.flora import mundara_p6_taxonomy as p6
from cios.applications.flora import (
    leadership_agenda, mundara_r2_economics as r2, mundara_twin_evidence,
    visual_v2,
)
from cios.applications.flora.research_intelligence import source_lifecycle


SLUGS = ('banking', 'aviation', 'central-government', 'energy', 'technology', 'telecommunications')


def test_six_crosswalks_distinguish_statistical_and_ecosystem_scope():
    expected_hosts = ('K', 'H', 'O', 'D', 'J', 'J')
    for slug, host in zip(SLUGS, expected_hosts):
        reading = p6.crosswalk(slug)
        assert reading == p6.crosswalk('/mundara/uk/' + slug)
        assert reading['sections'][0][0] == host
        assert reading['classification'].startswith('UK SIC 2007')
        assert reading['perimeter'] and reading['scope_note'] and reading['overlap_note']
    assert p6.crosswalk('banking')['sections'][1][0] == 'N'
    assert 'narrower reporting cohort' in p6.crosswalk('banking')['perimeter']
    assert 'H51' in p6.crosswalk('aviation')['perimeter']
    assert 'J61' in p6.crosswalk('telecommunications')['perimeter']
    assert 'already in the DSIT Digital Sector' in p6.crosswalk('telecommunications')['overlap_note']
    assert p6.crosswalk('unknown') is None
    # These are explicit no-weight fallbacks, not unit tiles used as shares.
    assert p6.composition('banking') is None
    assert p6.composition('aviation') is None


@pytest.mark.parametrize('slug,labels,total', [
    ('central-government', ('Public administration','Education','Health & social care'), Decimal('19.4')),
    ('energy', ('Energy supply','Water & waste'), Decimal('3.1')),
])
def test_uk_context_uses_one_pinned_country_extract(slug, labels, total):
    result = p6.composition(slug)
    assert result and result['unit'] == '% of UK GVA'
    assert tuple(c['label'] for c in result['components']) == labels
    assert sum(c['value'] for c in result['components']) == result['total'] == total
    assert abs(sum(c['share'] for c in result['components']) - Decimal(100)) < Decimal('1e-20')
    assert result['source']['revision'] == leadership_agenda.fingerprint(visual_v2.basis())
    assert 'not original' in result['source']['authority']
    assert 'original source bytes not archived' in result['scope_note']


def test_country_pin_change_disables_context(monkeypatch):
    data = visual_v2.basis()
    data['districts'][0]['weight_per_thousand'] += 1
    monkeypatch.setattr(visual_v2, 'basis', lambda: data)
    assert p6.composition('central-government') is None
    assert p6.composition('energy') is None


def _dsit_pin():
    doc = r2.DOCUMENTS['r2-dsit-gva']
    return doc[1], doc[6]


def test_digital_composition_shares_one_denominator_and_rounding(monkeypatch):
    pin = _dsit_pin()
    monkeypatch.setattr(source_lifecycle, 'current_revisions', lambda **kwargs: {pin})
    tech = p6.composition('technology')
    telecom = p6.composition('telecommunications')
    assert tech and telecom and tech['title'] != telecom['title']
    assert tech['source'] == telecom['source']
    assert tech['components'] == telecom['components']
    assert tech['source']['revision'] == pin[1]
    assert tech['source']['locator'] == 'Section 5.2, Figures 3 and 4'
    assert tech['unit'] == '% of Digital Sector GVA'
    assert sum(c['value'] for c in tech['components']) == tech['total'] == Decimal('100.1')
    assert abs(sum(c['share'] for c in tech['components']) - Decimal(100)) < Decimal('1e-20')
    assert 'not a split' in tech['scope_note']
    assert 'includes telecoms and media' in tech['scope_note'] or 'including telecoms and media' in tech['scope_note']


@pytest.mark.parametrize('lifecycle_case', ['withdrawn','replaced','ambiguous'])
def test_exact_source_withdrawal_replacement_or_ambiguity_removes_whole_map(monkeypatch, tmp_path, lifecycle_case):
    pin = _dsit_pin()
    fake = (pin[0], '1' * 64)
    path = tmp_path / 'document-lifecycle.json'
    monkeypatch.setattr(source_lifecycle, 'lifecycle_path', lambda: path)
    # Start with the published release state (no owned lifecycle yet), then
    # demonstrate that an owned decision supersedes it without fallback.
    assert p6.composition('technology') is not None
    rows = {
        'withdrawn': [(pin, 'withdrawn')],
        'replaced': [(pin, 'superseded'), (fake, 'current')],
        'ambiguous': [(pin, 'current'), (fake, 'current')],
    }[lifecycle_case]
    path.write_text(json.dumps({'schema_version': '1.0', 'revisions': [
        {'url': url, 'sha256': digest, 'lifecycle': state}
        for (url, digest), state in rows
    ]}))
    assert p6.composition('technology') is None
    assert p6.composition('telecommunications') is None
    assert p6.crosswalk('technology') is not None


def test_digital_measurement_mismatch_fails_closed(monkeypatch):
    pin = _dsit_pin()
    monkeypatch.setattr(source_lifecycle, 'current_revisions', lambda **kwargs: {pin})
    projection = mundara_twin_evidence._published_source('r2-dsit-gva', {pin}, r2)
    row, = [r for r in projection if r['id'] == 'r2-digital-subsectors']
    original = dict(row)
    # A metric with a different unit or duplicate label is not an eligible
    # complete composition; never fill missing values or infer a residual.
    for bad in (
        dict(original, perimeter='Different geography'),
        dict(original, metrics=row['metrics'][:3]),
        dict(original, metrics=[dict(m, unit='GBP million') for m in row['metrics']]),
        dict(original, metrics=[row['metrics'][0],row['metrics'][0],*row['metrics'][2:]]),
    ):
        monkeypatch.setattr(mundara_twin_evidence, '_published_source', lambda *args: (bad,))
        assert p6.composition('technology') is None
    monkeypatch.setattr(mundara_twin_evidence, '_published_source', lambda *args: (row, row))
    assert p6.composition('technology') is None


@pytest.mark.parametrize('values', [
    [('One', 'NaN'), ('Two', '2')],
    [('One', '1'), ('One', '2')],
    [('One', '0'), ('Two', '2')],
    [('One', '-1'), ('Two', '2')],
    [('Only', '1')],
])
def test_partition_rejects_nonfinite_nondisjoint_or_nonpositive_weights(values):
    assert p6._partition('X', 'P', '2024', '%', values, {}, 'test') is None
