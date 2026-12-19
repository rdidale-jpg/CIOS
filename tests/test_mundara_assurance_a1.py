"""Commercial judgement at a fixed review cut and through real, isolated request boundaries."""

from collections import Counter
from dataclasses import replace
from datetime import date
import json
import re

import pytest

from cios.applications.flora import (
    mundara_assurance as a,
    mundara_commercial as commercial,
    mundara_growth as growth,
    mundara_growth_capture as capture,
    mundara_growth_evidence as evidence,
    mundara_r2 as r2,
    mundara_suppliers as suppliers,
    sales_pipeline,
)
from cios.applications.flora.research_intelligence.source_lifecycle import lifecycle_path
from cios.applications.flora.storage import atomic_write_json
from tests.test_mundara_colleague_alpha import actor, authority, provider, web

pytestmark = pytest.mark.real_security_boundary


def test_dispositions_and_paths(web):
    groups = a.populations(a.REVIEWED)
    rows = groups['Market evidence']
    assert len(set(r.key for r in rows)) == len(rows)
    assert {r.industry for r in rows} == set(commercial.sectors())
    assert {r.key for r in a.select(rows, (a.POTENTIAL,))} == {'s1-ho-saru', 'moj-probate'}
    assert {r.key for r in a.select(rows, (a.TENDER,))} == {'invest-ni', 'bc-alumni'}
    assert {r.key for r in a.select(rows, a.SIGNALS)} == {
        'home-office',
        's1-gbr-retail',
        'defra-rpa-controls',
        'nats',
        'bank-payments',
        'nhs-fdp',
        'nc-ip',
    }
    assert all(r.source and r.revision and r.test for r in rows)
    statuses = {r.key: r.disposition for r in rows}
    assert statuses['s1-gbr-retail'] == a.PARTICIPATE
    for key in ('ho-scbp', 'dwp-dasi', 'odf5-tsb-integration', 'bt-transformation'):
        assert statuses[key] == a.MONITOR
    for key in ('ll-frontier', 'renew-dwp-actian', 'ej-dhl', 'renew-dft-street'):
        assert statuses[key] == a.DELIVERY
    assert statuses['hmrc-itsa-poc'] == a.HISTORY
    assert '19 January' in next(r.reason for r in rows if r.key == 'nhs-fdp')
    assert Counter(r.disposition for r in groups['Retained discovery candidates']) == {
        a.HOLD: 13,
        a.DISCOVERY: 2,
    }
    assert all(
        r.disposition not in (a.POTENTIAL, a.TENDER)
        for group, records in groups.items()
        if group != 'Market evidence'
        for r in records
    )
    assert len(groups['Strategic template checks']) == 50
    assert len(groups['General template checks']) == 87
    assert len(groups['Documented supplier roles']) == len(r2.RELATIONSHIPS)
    assert all(r.industry in commercial.sectors() for records in groups.values() for r in records)
    assert all(len(records) == len({r.key for r in records}) for records in groups.values())
    from urllib.parse import parse_qs, urlsplit
    for row in rows:
        workspace_view = parse_qs(urlsplit(row.link).query).get('view') == ['opportunities']
        if workspace_view:
            assert web(row.link, authenticated=False)[0] == 403
        status, page, _ = web(row.link, authenticated=workspace_view)
        assert status == 200
        if row.key in evidence.RECORDS:
            assert row.locator in page or row.locator.replace('&', '&amp;') in page


def test_counterevidence_and_review_expiry():
    row = evidence.RECORDS['s1-ho-saru']
    decision = a.DECISIONS['s1-ho-saru']
    for change in (
        dict(scope='different service'),
        dict(buyer='different buyer'),
        dict(contradiction=True),
        dict(test=''),
        dict(reason=''),
    ):
        assert a.qualify(replace(decision, **change), row, a.REVIEWED) == a.HOLD
    assert a.qualify(replace(decision, committed=True), row, a.REVIEWED) == a.DELIVERY
    assert a.qualify(decision, row, date(2027, 1, 16)) == a.MONITOR
    # Isolated counterfactuals: a finished initiative cannot qualify itself.
    for name in (
        'Mortgage income check delivered',
        'Envoy control in place',
        'Curve acquisition',
        'AI trend',
        'Quantum trend',
        'Incremental licences unknown',
    ):
        fixture = replace(
            row, title=name, organisation='Lloyds', kind='programme', deadline='', deadline_kind=''
        )
        assert a.assess('fixture', fixture, a.REVIEWED).disposition == a.CONTEXT
        completed = replace(decision, buyer='Lloyds', residual='', external_route='', committed=True)
        assert a.qualify(completed, fixture, a.REVIEWED) == a.DELIVERY
        # Separate new buyer evidence for an unallocated second phase.
        follow = replace(fixture, source_url='https://example.org/buyer/phase-two')
        second = replace(
            completed,
            committed=False,
            scope=follow.source_url,
            reason='Buyer confirms a new control gap',
            test='Check the incumbent change order',
            residual='Phase two testing',
        )
        assert a.qualify(second, follow, a.REVIEWED) != a.POTENTIAL
        second = replace(second, external_route='Independent testing invited')
        assert a.qualify(second, follow, a.REVIEWED) == a.POTENTIAL
        assert a.qualify(second, fixture, a.REVIEWED) == a.HOLD


def test_closed_corrected_and_duplicate_notices():
    row = evidence.RECORDS['invest-ni']
    for when, expected in [
        (a.REVIEWED, a.TENDER),
        (date(2027, 1, 18), a.MONITOR),
        (date(2027, 1, 19), a.HISTORY),
    ]:
        assert a.assess('invest-ni', row, when).disposition == expected
    assert '15:00' in a.assess('invest-ni', row, a.REVIEWED).reason
    assert a.assess('invest-ni', replace(row, original_sha256='0' * 64), a.REVIEWED).disposition == a.HOLD
    records = {'invest-ni': row, 'copy': row}
    assert [r.disposition for r in a.rollup(records, a.REVIEWED)] == [a.TENDER]
    records['copy'] = replace(row, organisation='Conflicting buyer')
    assert [r.disposition for r in a.rollup(records, a.REVIEWED)] == [a.HOLD]
    for state in ('Cancelled', 'Superseded', 'Withdrawn'):
        records['copy'] = replace(row, published='2026-12-18', stage=state)
        assert [r.disposition for r in a.rollup(records, a.REVIEWED)] == [a.HISTORY]


def test_lifecycle_and_private_history(web, actor):
    document = json.loads(evidence.RELEASE_REVISIONS.read_text())
    original = evidence.RECORDS['s1-ho-saru']
    before = web(capture.PATH, {'record': 'RCO-LBG-009', 'confirm': 'yes'})
    assert before[0] == 303
    key = before[2].split('/')[-1]
    saved = sales_pipeline.get_opportunity(key, actor[3])
    assert not capture.needs_reassessment(saved)
    blocked = {
        original.original_sha256,
        evidence.RECORDS['capture-curve'].original_sha256,
        r2.DOCUMENTS['r2-breadth-bt'][6],
        r2.DOCUMENTS['r2-breadth-offer-bt'][6],
    }
    for row in document['revisions']:
        if row['sha256'] in blocked:
            row['lifecycle'] = 'withdrawn'
    atomic_write_json(lifecycle_path(), document)
    assert not suppliers.available('bt')
    assert 's1-ho-saru' not in {r.key for r in a.market()}
    assert 's1-ho-saru' in {r.key for r in a.unavailable() if r.disposition == 'Withheld'}
    assert original.title not in web(commercial.url('buying', record='s1-ho-saru'), authenticated=False)[1]
    assert capture.needs_reassessment(saved)
    assert 'Evidence changed' in web(growth.PATH)[1]
    assert web(capture.PATH, {'record': 'RCO-LBG-009', 'confirm': 'yes'})[0] == 422
    lifecycle_path().write_text('broken')
    assert not a.market()
    assert not list(r2.live_relationships())
    assert all(item.disposition == a.HOLD for item in a.candidate_checks())
    atomic_write_json(lifecycle_path(), json.loads(evidence.RELEASE_REVISIONS.read_text()))
    assert not capture.needs_reassessment(saved)
    assert 's1-ho-saru' in {r.key for r in a.market()}
    assert suppliers.available('bt')
    assert sales_pipeline.get_opportunity(key, actor[3]) == saved


def test_supplier_joins_and_parent_scope(web):
    groups = a.populations(a.REVIEWED)
    checks = groups['Supplier offer checks']
    for text, verdict in [
        ('easyJet · Microsoft 365', a.REJECT),
        ('easyJet · Dynamics', a.FIT),
        ('Luxembourg Railways · Eviden · Offshore', a.REJECT),
    ]:
        assert [r.disposition for r in checks if r.title.startswith(text)] == [verdict]
    assert Counter(r.disposition for r in groups['Direct supplier hypotheses']) == {
        a.DELIVERY: 2,
        a.DISCOVERY: 1,
        a.MONITOR: 1,
    }
    horizon = [r for r in groups['Market evidence'] if r.key == 'r2-next-po-horizon']
    assert len(horizon) == int('r2-next-po-horizon' in r2.DOCUMENTS)
    assert all(r.disposition == a.MONITOR and 'two lots' in r.title for r in horizon)


def test_all_industry_drills_and_privacy(web, actor):
    private = sales_pipeline.create_opportunity(
        'lloyds', values={'title': 'Local confidential test', 'problem': 'Owner hypothesis'}, headers=actor[3]
    )
    assert web('/mundara/twins', authenticated=False)[0] == 403
    status, dashboard, _ = web('/mundara/twins')
    assert status == 200 and 'Local confidential test' not in dashboard
    assert 'Local confidential test' in web(growth.PATH)[1]
    rows = a.market()
    for industry, key in growth.INDUSTRY_KEYS.items():
        for phase, focus, states in [
            ('shape', '0', a.SIGNALS),
            ('shape', '1', (a.POTENTIAL,)),
            ('close', '0', (a.TENDER,)),
        ]:
            status, page, _ = web(growth.url(phase, focus=focus, industry=industry))
            assert status == 200
            ids = re.findall('data-review="([^"]+)"', page)
            assert sorted(ids) == sorted(r.key for r in a.select(rows, states, key))
            assert (
                f'aria-current="true"><span>{growth.PHASES[phase][1][int(focus)]}</span><strong>{len(ids)}</strong>'
                in page
            )
        place = commercial.sectors()[key][0]
        assert web(place + '?view=opportunities', authenticated=False)[0] == 403
        status, page, _ = web(place + '?view=inside', authenticated=False)
        assert status == 200 and 'Local confidential test' not in page
        assert 'Commercial evidence' in page
    assert sales_pipeline.get_opportunity(private['id'], actor[3]) == private


def test_new_bank_phase_is_admitted_as_data_only(tmp_path, monkeypatch):
    """An isolated buyer original and review, never an R3 publication."""
    from hashlib import sha256
    from dataclasses import asdict

    monkeypatch.setenv('FLORA_DATA_DIR', str(tmp_path))
    key = 'fixture-bank-second-phase'
    original = b'Fixture Bank requests independent phase two settlement testing.'
    digest = sha256(original).hexdigest()
    url = 'https://example.org/bank/settlement'
    row = replace(
        evidence.RECORDS['bank-payments'],
        title='Phase two testing',
        organisation='Fixture Bank',
        source_url=url,
        evidence_url=url,
        original_sha256=digest,
        locator='Buyer release, paragraph 1',
        source_title='Fixture release',
        stage='Programme submission',
        summary=original.decode(),
    )
    facts = tmp_path / 'facts.json'
    facts.write_text(json.dumps({key: asdict(row)}))
    monkeypatch.setattr(evidence, '_FACTS', facts)
    monkeypatch.setattr(evidence, '_SNAPSHOT_DIGEST', sha256(facts.read_bytes()).hexdigest())
    monkeypatch.setattr(evidence, 'RECORDS', evidence._load())
    release = {'schema_version': '1.0', 'revisions': [{'url': url, 'sha256': digest, 'lifecycle': 'current'}]}
    atomic_write_json(lifecycle_path(), release)
    assert evidence.published_records()[key] == row
    assert not a.select(a.market(a.REVIEWED), (a.POTENTIAL,), 'banking')
    package = json.loads(a._PACKAGE.read_bytes())
    entry = dict(
        record_digest=a.stable_hash(asdict(row)),
        observation=original.decode(),
        decision=dict(
            buyer=row.organisation,
            scope=url,
            reason='Phase one completed. New release requires verification.',
            test='Check whether an incumbent change order already covers testing.',
            residual='Phase two settlement tests',
            external_route='Independent testing requested',
            through='2027-01-03',
        ),
    )
    package['market'] = {key: entry}
    path = tmp_path / 'reviews.json'

    def load():
        path.write_text(json.dumps(package))
        data, decisions = a._read_reviews(path, sha256(path.read_bytes()).hexdigest())
        monkeypatch.setattr(a, '_PACKAGE_DATA', data)
        monkeypatch.setattr(a, 'DECISIONS', decisions)
        return [r.key for r in a.select(a.market(a.REVIEWED), (a.POTENTIAL,), 'banking')]

    assert load() == [key]
    assert a.assess(key, row, date(2027, 1, 4)).disposition == a.MONITOR
    assert a.assess(key, replace(row, summary='Changed'), a.REVIEWED).disposition == a.HOLD
    assert not a._read_reviews(path, '0' * 64)[1]
    for field, change in [
        ('external_route', ' '),
        ('buyer', 'Another bank'),
        ('committed', True),
        ('contradiction', True),
    ]:
        before = entry['decision'].copy()
        entry['decision'][field] = change
        assert not load()
        entry['decision'] = before
    entry['observation'] = 'The bank might need testing.'
    assert not load()
    entry['observation'] = original.decode()
    assert load() == [key]
    for state in ('withdrawn', 'superseded', 'corrected', 'restricted', 'current'):
        release['revisions'][0]['lifecycle'] = state
        atomic_write_json(lifecycle_path(), release)
        assert bool(a.select(a.market(a.REVIEWED), (a.POTENTIAL,), 'banking')) == (state == 'current')


def test_buyer_sector_and_amendment_lineage(web):
    market = a.market(a.REVIEWED)
    assert {r.key for r in a.select(market, (a.TENDER,), 'central-government')} == {'invest-ni', 'bc-alumni'}
    assert not a.select(market, (a.TENDER,), 'technology')
    _, tech, _ = web(commercial.url('buying', 'technology'), authenticated=False)
    _, public, _ = web(commercial.url('buying', 'central-government'), authenticated=False)
    for key in ('invest-ni', 'bc-alumni', 'school-lms', 'ea-resources'):
        assert 'record=' + key not in tech.partition('</table>')[0]
        assert 'record=' + key in tech.partition('</table>')[2]
        assert public.count('record=' + key) == 1
        assert web(commercial.url('buying', 'technology', key), authenticated=False)[0] == 200
    revisions = json.loads(evidence.RELEASE_REVISIONS.read_bytes())['revisions']
    for key in ('hmrc-itsa-poc', 'renew-dft-street', 's1-gbr-retail'):
        row = evidence.RECORDS[key]
        states = {r['lifecycle']: r['sha256'] for r in revisions if r['url'] == row.source_url}
        assert states['current'] == row.original_sha256 != states['superseded']
    row = evidence.RECORDS['s1-gbr-retail']
    assert row.deadline == '2027-02-01' and '12:00 GMT' in a.assess('s1-gbr-retail', row, a.REVIEWED).reason
    assert a.assess('s1-gbr-retail', row, date(2027, 2, 2)).disposition == a.HISTORY


def test_owner_comparison_is_read_only_and_rejects_ambiguity(tmp_path):
    from tools.research.mundara_a1_compare import compare
    from cios.applications.flora.research_intelligence.source_lifecycle import parse_revisions

    doc = json.loads(evidence.RELEASE_REVISIONS.read_bytes())
    expected = parse_revisions(doc)
    path = tmp_path / 'owner.json'
    with pytest.raises(ValueError):
        compare(path, expected)
    path.write_text(json.dumps(doc))
    assert compare(path, expected)['compatible']
    doc['revisions'][0]['lifecycle'] = 'withdrawn'
    doc['revisions'].append(dict(url='https://example.org/private', sha256='0' * 64, lifecycle='current'))
    path.write_text(json.dumps(doc))
    before = path.read_bytes()
    result = compare(path, expected)
    assert not result['compatible'] and result['counts']['withdrawn'] == 1
    assert 'https://' not in json.dumps(result) and path.read_bytes() == before
    doc['revisions'].append(doc['revisions'][0])
    path.write_text(json.dumps(doc))
    with pytest.raises(ValueError):
        compare(path, expected)


def test_review_boundaries_and_independent_permission(tmp_path, monkeypatch):
    from cios.applications.flora import leadership_agenda as agenda
    from cios.applications.flora.financial_intelligence import candidate_analytics as financial
    from cios.applications.flora.research_intelligence import historical_review as history

    from cios.applications.flora.research_intelligence import model
    from cios.applications.flora.research_intelligence.registry import snapshot_boundary

    folder = snapshot_boundary('banking', model.REPO)
    original = json.loads((folder / 'F1-BOE-LPMZ598-Candidate.json').read_bytes())
    updated = json.loads((folder / financial.SOURCE_FILE).read_bytes())
    record = json.loads(history.REVIEW.read_bytes())['financial']
    assert updated == dict(original, review_until=record['through'], revalidation=record)
    assert financial.stable_hash(updated) == financial.SOURCE_PIN
    for owner, dependency, previous in [
        ('agenda', agenda.fingerprint(agenda._pins()), agenda.REVIEW_UNTIL),
        ('financial', financial.stable_hash(original), '2026-12-16'),
    ]:
        assert history.reviewed(owner, dependency, previous, a.REVIEWED)
        assert not history.reviewed(owner, dependency, previous, date(2026, 12, 18))
        assert not history.reviewed(owner, dependency, previous, date(2027, 1, 19))
        assert not history.reviewed(owner, '0' * 64, previous, a.REVIEWED)
    path = tmp_path / 'changed.json'
    path.write_text(history.REVIEW.read_text().replace('2027-01-18', '2030-01-18'))
    monkeypatch.setattr(history, 'REVIEW', path)
    assert not agenda.agenda('banking')
    # The historical financial adapter reads the separately pinned release on every request.
    actual_path = folder / financial.SOURCE_FILE
    read = type(path).read_text
    updated['revalidation']['through'] = '2030-01-18'
    monkeypatch.setattr(
        type(path),
        'read_text',
        lambda p, *args, **kwargs: json.dumps(updated) if p == actual_path else read(p, *args, **kwargs),
    )
    with pytest.raises(PermissionError):
        financial._current_inputs('boe-household-deposit-stocks')
