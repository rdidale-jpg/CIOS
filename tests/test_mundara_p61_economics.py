"""Exact reviewed WGDP facts, disjoint scopes, geometry and owner lifecycle."""
from decimal import Decimal
import json
import time

import pytest

from cios.applications.flora import mundara_p61_economics as p61
from cios.applications.flora import mundara_p61_economic_evidence as batch
from cios.applications.flora import mundara_p6_taxonomy as taxonomy
from cios.applications.flora import mundara_p6_experience as experience
from cios.applications.flora import mundara_twin_evidence as evidence
from cios.applications.flora.research_intelligence import source_delivery, source_lifecycle


def _pins():
    return {(doc[1], doc[6]) for doc in batch.DOCUMENTS.values()}


def _set_current(tmp_path, pins):
    path = source_lifecycle.lifecycle_path()
    assert path.is_relative_to(tmp_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({'schema_version': '1.0', 'revisions': [
        {'url': url, 'sha256': digest, 'lifecycle': 'current'} for url, digest in sorted(pins)]}))


def test_p61_six_exact_partition_models_and_renderer(monkeypatch, tmp_path):
    monkeypatch.setenv('FLORA_DATA_DIR', str(tmp_path))
    assert all(p61.composition(slug) is None for slug in p61.PARTITIONS)
    _set_current(tmp_path, _pins())
    totals = {'banking': ('81.3', 3, 5), 'aviation': ('36.1', 5, 7),
              'central-government': ('193.6', 5, 8), 'energy': ('30.1', 6, 9),
              'technology': ('65.8', 5, 7), 'telecommunications': ('65.8', 5, 7)}
    for slug, (total, count, proofs) in totals.items():
        result = p61.composition(slug)
        assert result and result == taxonomy.composition(slug)
        assert result['unit'] == p61.UNIT
        assert result['total'] == Decimal(total)
        assert len(result['components']) == count and len(result['sources']) == proofs
        assert abs(sum(c['share'] for c in result['components']) - Decimal(100)) < Decimal('1e-20')
        html = experience.component_mosaic(result)
        assert html.count('data-component=') == count
        assert html.count('<img src="/mundara/art/') == count
        from cios.applications.flora import mundara_views
        for component in result['components']:
            scene = experience.COMPONENT_ART[component['label']]
            route = '/mundara/art/' + scene
            assert route in mundara_views.ART_ROUTES and route in html
            art = mundara_views.artwork(route)
            assert art[:4] == b'RIFF' and art[8:12] == b'WEBP'
        assert html.count('Original locator:') == proofs
        assert html.count('Exact eligible original Source revision') == proofs
        for proof in result['sources']:
            assert (proof['original_locator'], proof['revision']) in _pins()
            assert proof['revision'] in html and proof['original_locator'] in html
            assert proof['url'] == 'https://www.ons.gov.uk/'
        if result['focus']:
            assert html.count('p61-focus') == 1
        assert 'not current-price pounds or market shares' in html
    assert p61.composition('technology')['components'] == p61.composition('telecommunications')['components']


@pytest.mark.parametrize('case', ['missing', 'withdrawn', 'replaced', 'ambiguous'])
def test_p61_every_required_revision_is_fail_closed(monkeypatch, tmp_path, case):
    monkeypatch.setenv('FLORA_DATA_DIR', str(tmp_path))
    pins = _pins()
    _set_current(tmp_path, pins)
    path = source_lifecycle.lifecycle_path()
    for code in batch.DOCUMENTS:
        doc = batch.DOCUMENTS[code]
        pin = doc[1], doc[6]
        rows = [{'url': u, 'sha256': h, 'lifecycle': 'current'} for u, h in sorted(pins - {pin})]
        if case in ('withdrawn', 'replaced'):
            rows.append(dict(url=pin[0], sha256=pin[1], lifecycle='withdrawn' if case == 'withdrawn' else 'superseded'))
        if case in ('replaced', 'ambiguous'):
            rows.append(dict(url=pin[0], sha256='a'*64, lifecycle='current'))
        if case == 'ambiguous':
            rows.append(dict(url=pin[0], sha256=pin[1], lifecycle='current'))
        path.write_text(json.dumps({'schema_version': '1.0', 'revisions': rows}))
        dependent = {slug for slug, (_, _, members, checks, _) in p61.PARTITIONS.items()
                     if code == 'L4PP' or code in members or code in {parent for parent, _, _ in checks}}
        assert dependent
        for slug in p61.PARTITIONS:
            assert (p61.composition(slug) is None) == (slug in dependent)
    assert p61.composition('unknown') is None


def test_p61_incorrect_source_projection_fails_closed(monkeypatch, tmp_path):
    monkeypatch.setenv('FLORA_DATA_DIR', str(tmp_path))
    _set_current(tmp_path, _pins())
    original = evidence._published_source
    row, = original('KZZ8', _pins(), batch)
    for alteration in (
        dict(row, period='2023'), dict(row, perimeter='other'),
        dict(row, locator='2023'), dict(row, revision='a'*64),
        dict(row, metrics=[dict(row['metrics'][0], value='39.9')]),
        dict(row, metrics=[dict(row['metrics'][0], unit='GBP million')]),
        dict(row, metrics=[]),
    ):
        monkeypatch.setattr(evidence, '_published_source', lambda key,*args: (alteration,) if key=='KZZ8' else original(key,*args))
        assert p61.composition('banking') is None


def test_p61_source_delivery_preserves_existing_controls(monkeypatch, tmp_path):
    monkeypatch.setenv('FLORA_DATA_DIR', str(tmp_path))
    delivery = source_delivery
    assert delivery.batch_digest() == '8f629a2a22691d6211445a62ed1b5ef6a56a3fe8f0abc05750d1ce057c5d2e8e'
    assert delivery.batch_digest(delivery.P59_BATCH) == 'c618b83a601e1fe42f05dbb15462294fb024d014334593a8e2082f7ae349544b'
    assert delivery.batch_digest(delivery.P510_BATCH) == '649811dc3814eaf89b7b45bfa40fcdcc48fe6a85cc5da292684ec0de03e8da5f'
    assert set(delivery.batch_pins(delivery.P61_BATCH).values()) == delivery._reviewed_pins(delivery.P61_BATCH) == _pins()
    assert len(_pins()) == 32
    doc = batch.DOCUMENTS['KZZ8']
    previous = dict(url=doc[1],sha256=doc[6],lifecycle='withdrawn',note='Owner hold must remain')
    path = source_lifecycle.lifecycle_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({'schema_version':'1.0','revisions':[previous]}))
    original = path.read_bytes()
    now = int(time.time())
    plan = dict(commit='d'*40,batch=delivery.P61_BATCH,batch_sha256=delivery.batch_digest(delivery.P61_BATCH),
                approval='P61-owner-test',expires=now+600)
    assert delivery._approval(json.dumps(plan),'d'*40,now=now) == plan
    for change in (dict(commit='c'*40), dict(batch_sha256='0'*64), dict(expires=now), dict(approval='')):
        with pytest.raises(PermissionError):
            delivery._approval(json.dumps(dict(plan,**change)),'d'*40,now=now)
    monkeypatch.delenv(delivery.ARM, raising=False)
    delivery.run_if_armed({'ready':True,'durable':True},pilot_requested=False)
    assert path.read_bytes() == original
    result = delivery._apply(path,plan)
    assert result['counts'] == {'existing_decision_held':1,'proposed_additions':31}
    assert json.loads(path.read_bytes())['revisions'][0] == previous
    assert p61.composition('banking') is None
    assert all(p61.composition(slug) for slug in p61.PARTITIONS if slug != 'banking')
    assert delivery._apply(path,plan) == {'state':'already_attempted'}


def test_p74_retained_fallback_component_artwork():
    from cios.applications.flora import mundara_views, visual_v2
    labels = ['Programming, consultancy and related activities', 'Telecommunications',
              'Film, TV, video, radio and music', 'Other Digital Sector subgroups']
    labels.extend(row['label'] for row in visual_v2.basis()['districts'] if row['sic'] in 'DEOPQ')
    for label in labels:
        route = '/mundara/art/' + experience.COMPONENT_ART[label]
        art = mundara_views.artwork(route)
        assert art[:4] == b'RIFF' and art[8:12] == b'WEBP'
