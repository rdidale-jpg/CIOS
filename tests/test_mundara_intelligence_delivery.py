"""Exercise the release's native projections against owned lifecycle states."""
from dataclasses import replace
from datetime import date
import json

from cios.applications.flora import (
    mundara_assurance, mundara_banking_research, mundara_commercial, mundara_experience,
    mundara_growth_evidence, mundara_twin_analysis,
)
from cios.applications.flora.public_routes import public_request_target
from cios.applications.flora.research_intelligence.source_lifecycle import lifecycle_path
from tools.research.mundara_source_delivery import proposal


def owned(rows):
    path = lifecycle_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({'schema_version': '1.0', 'revisions': rows}))


def test_renewal_horizon_is_bounded_and_does_not_infer_buyer_intent():
    evidence = mundara_growth_evidence
    award = evidence.RECORDS['r4-defra-monitoring-award']
    today = date(2028, 2, 29)
    records = {
        'near': replace(award, end_date='2031-02-28'),
        'later': replace(award, end_date='2031-03-01'),
        'cancelled': replace(award, end_date='2029-01-01', stage='Cancelled'),
        'unknown': award,
    }
    assert [key for key, _ in evidence.selected_records(records, 'expiring', '', today=today)] == ['near']
    assert [key for key, _ in evidence.selected_records(records, 'expiring', '', today=today, years=5)] == ['near', 'later']
    assert public_request_target(mundara_commercial.url('expiring', 'central-government', years=5))
    assert not public_request_target('/mundara/opportunities?tab=expiring-999')
    assert not public_request_target('/mundara/opportunities?tab=buying&years=3')
    assert mundara_assurance.assess('near', records['near'], today).disposition == mundara_assurance.DELIVERY


def test_retained_banking_facts_require_exact_current_authority(monkeypatch, tmp_path):
    monkeypatch.setenv('FLORA_DATA_DIR', str(tmp_path))
    assert not mundara_twin_analysis.banking_context('landscape')

    rows = [{'url': url, 'sha256': sha, 'lifecycle': 'current'} for url, sha in mundara_banking_research.pins()]
    owned(rows)
    context = mundara_twin_analysis.banking_context('landscape')
    assert 'Skipton Group profit fell' in context
    assert 'Santander UK completed its TSB acquisition' in context
    assert 'Allica reported' in context
    rows[0]['lifecycle'] = 'withdrawn'
    owned(rows)
    assert rows[0]['sha256'] not in mundara_twin_analysis.banking_context('landscape') + mundara_twin_analysis.banking_context('inside')


def test_candidate_publication_proposal_keeps_previous_owner_decisions():
    wanted = mundara_banking_research.pins()
    url, sha = sorted(wanted)[0]
    previous = {'url': url, 'sha256': sha, 'lifecycle': 'withdrawn', 'note': 'Existing owner decision'}
    raw = json.dumps({'schema_version': '1.0', 'revisions': [previous]}).encode()
    updated, counts = proposal(raw, wanted)
    assert updated['revisions'][0] == previous
    assert counts == {'existing_decision_held': 1, 'proposed_additions': 4}
    unchanged, counts = proposal(json.dumps(updated).encode(), wanted)
    assert unchanged == updated
    assert counts == {'existing_decision_held': 1, 'already_current': 4}


def test_defra_award_and_rpa_share_runtime_source_control(monkeypatch, tmp_path):
    monkeypatch.setenv('FLORA_DATA_DIR', str(tmp_path))
    from cios.applications.flora.mundara_government_evidence import _RPA

    award = mundara_growth_evidence.RECORDS['r4-defra-monitoring-award']
    rows = [
        {'url': award.source_url, 'sha256': award.original_sha256, 'lifecycle': 'current'},
        {'url': _RPA[0], 'sha256': _RPA[1], 'lifecycle': 'current'},
    ]
    owned(rows)
    market = {row.key: row for row in mundara_assurance.market(date(2026, 12, 20))}
    assert market['r4-defra-monitoring-award'].disposition == mundara_assurance.DELIVERY
    assert market['r4-rpa-service'].disposition == mundara_assurance.MONITOR
    assert 'Defra out-of-hours protective monitoring' in mundara_assurance.overview(enterprise='defra', rows=market.values())
    assert not mundara_growth_evidence.selected_records({'award': award}, 'expiring', '')
    rows[0]['lifecycle'] = 'withdrawn'
    owned(rows)
    market = {row.key for row in mundara_assurance.market(date(2026, 12, 20))}
    assert 'r4-defra-monitoring-award' not in market
    assert 'r4-rpa-service' in market


def test_all_reference_operating_maps_link_to_native_public_topics():
    seen = set()
    for path in mundara_experience.PLACES:
        entity = path.rsplit('/', 1)[-1]
        for _, view, topic, _ in mundara_twin_analysis.OPERATING_LINKS.get(entity, ()):
            assert public_request_target(mundara_experience._topic_url(view, topic, path))
            seen.add(entity)
    assert seen == set(mundara_twin_analysis.OPERATING_LINKS)


def test_r4_signed_terms_use_the_same_lifecycle_and_renewal_filter(monkeypatch, tmp_path):
    monkeypatch.setenv('FLORA_DATA_DIR', str(tmp_path))
    evidence = mundara_growth_evidence
    records = {key: evidence.RECORDS[key] for key in evidence.R4_PROPOSED_TERMS}
    assert not records.keys() & evidence.published_records().keys()
    owned([{'url': row.source_url, 'sha256': row.original_sha256, 'lifecycle': 'current'}
           for row in records.values()])
    current = evidence.published_records()
    assert records.keys() <= current.keys()
    inside_year = evidence.selected_records(current, 'expiring', 'central-government',
                                            years=1, today=date(2026, 12, 20))
    assert [key for key, _ in inside_year] == ['r4-dft-attune-term']
    _, page, _ = mundara_commercial.content({'tab': 'expiring', 'industry': 'central-government'})
    assert 'Years ahead' in page and 'Stated end dates through' in page
    assert 'MOD enterprise analytics licensing and support' in page
    assert 'National Highways K-Portal licence renewal' in page
    allocated = mundara_assurance.assess('r4-mod-analytics-term', current['r4-mod-analytics-term'], date(2026, 12, 20))
    assert allocated.disposition == mundara_assurance.DELIVERY


def test_p571_source_delivery_append_only_and_one_attempt(monkeypatch, tmp_path):
    from cios.applications.flora.research_intelligence import source_delivery as delivery
    from cios.applications.flora import mundara_p57 as overview
    import time

    monkeypatch.setenv('FLORA_DATA_DIR', str(tmp_path))
    assert delivery._reviewed_pins() == set(delivery.PINS.values())
    path = lifecycle_path()
    path.parent.mkdir()
    previous = {'url': 'https://example.org/owner', 'sha256': 'a'*64,
                'lifecycle': 'withdrawn', 'note': 'retained metadata'}
    original = json.dumps({'schema_version': '1.0', 'revisions': [previous],
                           'owner_metadata': {'preserve': True}}).encode()
    path.write_bytes(original)
    plan = dict(commit='b'*40, approval='P571-owner-test', expires=int(time.time())+600)
    result = delivery._apply(path, plan)
    assert result['state'] == 'complete'
    assert result['counts'] == {'proposed_additions': 3}
    assert set(result['outcomes'].values()) == {'added'}
    attempt = path.parent / delivery.BATCH
    assert (attempt / 'before.json').read_bytes() == original
    assert json.loads((attempt / 'receipt.json').read_bytes()) == result
    assert result['before_sha256'] == delivery._digest(original)
    assert result['after_sha256'] == delivery._digest(path.read_bytes())
    assert 'retained metadata' not in (attempt / 'receipt.json').read_text()
    assert attempt.stat().st_mode & 0o777 == 0o700
    assert (attempt / 'before.json').stat().st_mode & 0o777 == 0o600
    document = json.loads(path.read_bytes())
    assert document['owner_metadata'] == {'preserve': True}
    assert document['revisions'][0] == previous
    assert {(r['url'], r['sha256']) for r in document['revisions'][1:]} == set(delivery.PINS.values())
    assert all(len(overview.industry(sector).stats) == 3 for sector in
               ('banking', 'central-government', 'telecommunications'))
    for row in document['revisions'][1:]:
        row['lifecycle'] = 'withdrawn'
    path.write_text(json.dumps(document))
    withdrawn = path.read_bytes()
    assert delivery._apply(path, plan) == {'state': 'already_attempted'}
    assert path.read_bytes() == withdrawn
    assert all(not overview.industry(sector).stats for sector in
               ('banking', 'central-government', 'telecommunications'))


def test_p571_source_delivery_preserves_conflicts(monkeypatch, tmp_path):
    from cios.applications.flora.research_intelligence import source_delivery as delivery
    import time
    import pytest

    monkeypatch.setenv('FLORA_DATA_DIR', str(tmp_path))
    path = lifecycle_path()
    path.parent.mkdir()
    plan = dict(commit='b'*40, approval='P571-owner-test', expires=int(time.time())+600)
    assert delivery._apply(path, plan) == {'state': 'uninitialised_no_write'}
    assert not path.exists()
    pins = list(delivery.PINS.values())
    for decision in ('withdrawn', 'superseded', 'corrected', 'restricted', 'current'):
        rows = [{'url': u, 'sha256': h if decision != 'current' else 'a'*64,
                 'lifecycle': decision} for u, h in pins]
        owned(rows)
        document, counts = delivery.proposal(path.read_bytes(), set(pins))
        assert document['revisions'] == rows
        assert counts == {'existing_decision_held': 3}
    # Duplicate key and invalid lifecycle must be rejected without any intent or write.
    for raw in (b'{"schema_version":"1.0","revisions":[],"revisions":[]}',
                json.dumps({'schema_version':'1.0','revisions':[dict(rows[0], lifecycle='unknown')]}).encode(),
                json.dumps({'schema_version':'1.0','revisions':[rows[0],rows[0]]}).encode()):
        path.write_bytes(raw)
        with pytest.raises(ValueError):
            delivery._apply(path, plan)
        assert path.read_bytes() == raw
        assert not (path.parent / delivery.BATCH).exists()
    # Hold a restriction and ambiguous currents while admitting only a new locator.
    u, h = pins[0]
    v, w = pins[1]
    rows = [dict(url=u, sha256=h, lifecycle='restricted'),
            dict(url=v, sha256=w, lifecycle='current'),
            dict(url=v, sha256='a'*64, lifecycle='current')]
    owned(rows)
    result = delivery._apply(path, plan)
    assert result['state'] == 'held_existing_decision'
    assert result['counts'] == {'existing_decision_held': 2, 'proposed_additions': 1}
    assert json.loads(path.read_bytes())['revisions'][:3] == rows


def test_p571_source_delivery_requires_exact_arm_and_environment(monkeypatch, tmp_path, capsys):
    from cios.applications.flora.research_intelligence import source_delivery as delivery
    from cios.applications.flora.blueprint_import import runtime_proof
    import time
    import pytest

    monkeypatch.setenv('FLORA_DATA_DIR', str(tmp_path))
    monkeypatch.delenv(delivery.ARM, raising=False)
    monkeypatch.setattr(runtime_proof, '_repository_commit', lambda: 'b'*40)
    owned([])
    path = lifecycle_path()
    original = path.read_bytes()
    now = int(time.time())
    plan = dict(commit='b'*40, batch=delivery.BATCH, batch_sha256=delivery.batch_digest(),
                approval='P571-owner-test', expires=now+600)
    assert delivery._approval(json.dumps(plan), 'b'*40, now=now) == plan
    for change in (dict(commit='c'*40), dict(batch='other'), dict(batch_sha256='a'*64),
                   dict(expires=now), dict(expires=now+7201), dict(approval=''), dict(extra=True)):
        with pytest.raises(PermissionError):
            delivery._approval(json.dumps(dict(plan, **change)), 'b'*40, now=now)
    storage = {'ready': True, 'durable': True}
    delivery.run_if_armed(storage, pilot_requested=False)
    assert not capsys.readouterr().out
    monkeypatch.setenv(delivery.ARM, json.dumps(plan))
    delivery.run_if_armed(storage, pilot_requested=False)
    assert 'held_or_incomplete' in capsys.readouterr().out
    assert path.read_bytes() == original
    assert not (path.parent / delivery.BATCH).exists()
    # Exercise the startup entrypoint with a substitute mounted-disk guard.
    monkeypatch.setattr(delivery, '_environment_ok', lambda s, p, c: s == storage and not p and c == 'b'*40)
    monkeypatch.setenv(delivery.ARM, json.dumps(dict(plan, commit='c'*40)))
    delivery.run_if_armed(storage, pilot_requested=False)
    assert 'held_or_incomplete' in capsys.readouterr().out
    assert path.read_bytes() == original
    monkeypatch.setenv(delivery.ARM, json.dumps(plan))
    delivery.run_if_armed(storage, pilot_requested=False)
    assert '"state": "complete"' in capsys.readouterr().out
    assert len(json.loads(path.read_bytes())['revisions']) == 3


def test_p571_source_delivery_aborts_if_register_changes(monkeypatch, tmp_path):
    from cios.applications.flora.research_intelligence import source_delivery as delivery
    import time
    import pytest

    monkeypatch.setenv('FLORA_DATA_DIR', str(tmp_path))
    owned([])
    path = lifecycle_path()
    old_writer = delivery._write_new
    changed = {'schema_version':'1.0', 'revisions':[], 'owner_update':True}

    def racing_writer(target, content, **kwargs):
        old_writer(target, content, **kwargs)
        if target.name == 'candidate.json':
            path.write_text(json.dumps(changed))

    monkeypatch.setattr(delivery, '_write_new', racing_writer)
    plan = dict(commit='b'*40, approval='P571-owner-test', expires=int(time.time())+600)
    with pytest.raises(PermissionError):
        delivery._apply(path, plan)
    assert json.loads(path.read_bytes()) == changed
    assert not (path.parent / delivery.BATCH / 'receipt.json').exists()
    assert delivery._apply(path, plan) == {'state': 'already_attempted'}
    assert json.loads(path.read_bytes()) == changed


def test_p571_source_delivery_environment_guard_and_link_refusal(monkeypatch, tmp_path):
    from cios.applications.flora.research_intelligence import source_delivery as delivery
    from pathlib import Path
    import time
    import pytest

    root = tmp_path / 'disk'
    root.mkdir()
    monkeypatch.setattr(delivery, 'DATA_ROOT', root)
    monkeypatch.setenv('FLORA_DATA_DIR', str(root))
    monkeypatch.setenv('RENDER_SERVICE_ID', delivery.SERVICE)
    monkeypatch.setenv('FLORA_PUBLIC_ORIGIN', delivery.ORIGIN)
    monkeypatch.setenv('RENDER_GIT_COMMIT', 'b'*40)
    monkeypatch.setenv('RENDER_GIT_BRANCH', 'main')
    monkeypatch.setenv('FLORA_MUNDARA_OWNER_COMMISSION', 'disabled')
    monkeypatch.setenv('FLORA_MUNDARA_COMMISSION_PREFLIGHT', 'disabled')
    real_read = Path.read_text
    def mountinfo(path, *args, **kwargs):
        if str(path) == '/proc/self/mountinfo':
            return f'100 25 1:2 / {root} rw - ext4 /dev/test rw\n'
        return real_read(path, *args, **kwargs)
    monkeypatch.setattr(Path, 'read_text', mountinfo)
    storage = {'ready':True, 'durable':True}
    assert delivery._environment_ok(storage, False, 'b'*40)
    assert not delivery._environment_ok(storage, True, 'b'*40)
    assert not delivery._environment_ok(dict(storage, durable=False), False, 'b'*40)
    assert not delivery._environment_ok(dict(storage, ready=False), False, 'b'*40)
    assert not delivery._environment_ok(storage, False, 'c'*40)
    for key, value in (('RENDER_SERVICE_ID', 'other'), ('FLORA_PUBLIC_ORIGIN', 'https://other.example'),
                       ('RENDER_GIT_BRANCH', 'other'), ('FLORA_DATA_DIR', str(tmp_path)),
                       ('FLORA_MUNDARA_OWNER_COMMISSION', 'armed'),
                       ('FLORA_MUNDARA_COMMISSION_PREFLIGHT', 'armed')):
        with monkeypatch.context() as changed:
            changed.setenv(key, value)
            assert not delivery._environment_ok(storage, False, 'b'*40)

    path = lifecycle_path()
    path.parent.mkdir()
    target = tmp_path / 'unrelated.json'
    original = b'{"schema_version":"1.0","revisions":[]}'
    target.write_bytes(original)
    path.symlink_to(target)
    plan = dict(commit='b'*40, approval='P571-owner-test', expires=int(time.time())+600)
    with pytest.raises(OSError):
        delivery._apply(path, plan)
    assert target.read_bytes() == original and path.is_symlink()
    assert not (path.parent / delivery.BATCH).exists()


def test_p59_exact_source_batch_remains_owner_bound(monkeypatch, tmp_path):
    from cios.applications.flora.research_intelligence import source_delivery as delivery
    from cios.applications.flora import mundara_p59_evidence as evidence
    from cios.applications.flora import mundara_twin_evidence as projections
    import time
    import pytest

    monkeypatch.setenv('FLORA_DATA_DIR', str(tmp_path))
    batch = delivery.P59_BATCH
    pins = delivery.batch_pins(batch)
    assert len(pins) == len(evidence.DOCUMENTS) + len(mundara_banking_research.DOCUMENTS)
    assert delivery._reviewed_pins(batch) == set(pins.values())
    assert delivery.batch_digest(batch) != delivery.batch_digest()
    assert not projections.published_evidence('monzo')
    now = int(time.time())
    plan = dict(commit='b'*40, batch=batch, batch_sha256=delivery.batch_digest(batch),
                approval='P59-owner-test', expires=now+600)
    assert delivery._approval(json.dumps(plan), 'b'*40, now=now) == plan
    for change in (dict(batch=delivery.BATCH), dict(batch_sha256='a'*64), dict(expires=now),
                   dict(commit='c'*40), dict(approval='')):
        with pytest.raises(PermissionError):
            delivery._approval(json.dumps(dict(plan, **change)), 'b'*40, now=now)
    url, sha = pins['p59-monzo']
    previous = dict(url=url, sha256=sha, lifecycle='withdrawn', note='Retain decision')
    owned([previous])
    path = lifecycle_path()
    original = path.read_bytes()
    monkeypatch.delenv(delivery.ARM, raising=False)
    delivery.run_if_armed({'ready':True,'durable':True}, pilot_requested=False)
    assert path.read_bytes() == original and not (path.parent / batch).exists()
    result = delivery._apply(path, plan)
    assert result['state'] == 'held_existing_decision'
    assert result['outcomes']['p59-monzo'] == 'existing_decision_held'
    assert result['counts'] == {'existing_decision_held':1,'proposed_additions':len(pins)-1}
    assert json.loads(path.read_bytes())['revisions'][0] == previous
    assert not projections.published_evidence('monzo')
    assert projections.published_evidence('starling')
    assert (path.parent / batch / 'before.json').read_bytes() == original
    assert json.loads((path.parent / batch / 'receipt.json').read_bytes()) == result
    assert delivery._apply(path, plan) == {'state':'already_attempted'}


def test_p510_combined_batch_preserves_earlier_exact_batches(monkeypatch, tmp_path):
    import time
    import pytest
    from cios.applications.flora.research_intelligence import source_delivery as delivery
    from cios.applications.flora import mundara_p510_evidence as evidence
    from cios.applications.flora import mundara_twin_evidence as projections

    monkeypatch.setenv('FLORA_DATA_DIR', str(tmp_path))
    assert delivery.batch_digest() == '8f629a2a22691d6211445a62ed1b5ef6a56a3fe8f0abc05750d1ce057c5d2e8e'
    assert delivery.batch_digest(delivery.P59_BATCH) == 'c618b83a601e1fe42f05dbb15462294fb024d014334593a8e2082f7ae349544b'
    pins = delivery.batch_pins(delivery.P510_BATCH)
    assert len(pins) == 59
    assert set(delivery.batch_pins(delivery.P59_BATCH).items()) <= set(pins.items())
    assert delivery._reviewed_pins(delivery.P510_BATCH) == set(pins.values())
    assert delivery.batch_digest(delivery.P510_BATCH) == '649811dc3814eaf89b7b45bfa40fcdcc48fe6a85cc5da292684ec0de03e8da5f'
    assert not projections.published_evidence('lowell')
    now = int(time.time())
    plan = dict(commit='d'*40,batch=delivery.P510_BATCH,batch_sha256=delivery.batch_digest(delivery.P510_BATCH),
                approval='P510-owner-test',expires=now+600)
    assert delivery._approval(json.dumps(plan),'d'*40,now=now) == plan
    for change in (dict(batch=delivery.P59_BATCH),dict(commit='c'*40),dict(expires=now),dict(approval='')):
        with pytest.raises(PermissionError):
            delivery._approval(json.dumps(dict(plan,**change)),'d'*40,now=now)
    doc = evidence.DOCUMENTS['p510-lowell']
    previous = dict(url=doc[1],sha256=doc[6],lifecycle='withdrawn',note='Retain owner decision')
    owned([previous])
    path = lifecycle_path()
    raw = path.read_bytes()
    monkeypatch.delenv(delivery.ARM,raising=False)
    delivery.run_if_armed({'ready':True,'durable':True},pilot_requested=False)
    assert path.read_bytes() == raw
    result = delivery._apply(path,plan)
    assert result['counts'] == {'existing_decision_held':1,'proposed_additions':58}
    assert result['outcomes']['p510-lowell'] == 'existing_decision_held'
    assert json.loads(path.read_bytes())['revisions'][0] == previous
    assert not projections.published_evidence('lowell')
    assert projections.published_evidence('3i')
    assert (path.parent / delivery.P510_BATCH / 'before.json').read_bytes() == raw
    assert delivery._apply(path,plan) == {'state':'already_attempted'}


# P6 economic composition proofs are collected in this existing, explicitly
# named G1 test module as well as the focused taxonomy module. No assurance
# workflow path or required check changes.
from tests.test_mundara_p6_taxonomy import (  # noqa: E402,F401
    test_six_crosswalks_distinguish_statistical_and_ecosystem_scope,
    test_uk_context_uses_one_pinned_country_extract,
    test_country_pin_change_disables_context,
    test_digital_composition_shares_one_denominator_and_rounding,
    test_exact_source_withdrawal_replacement_or_ambiguity_removes_whole_map,
    test_digital_measurement_mismatch_fails_closed,
    test_partition_rejects_nonfinite_nondisjoint_or_nonpositive_weights,
)

from tests.test_mundara_p61_economics import (  # noqa: E402,F401
    test_p61_six_exact_partition_models_and_renderer,
    test_p61_every_required_revision_is_fail_closed,
    test_p61_incorrect_source_projection_fails_closed,
    test_p61_source_delivery_preserves_existing_controls,
)
