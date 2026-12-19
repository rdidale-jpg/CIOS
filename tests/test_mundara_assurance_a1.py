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
        'defra-rpa-controls',
        'nats',
        'bank-payments',
        'nhs-fdp',
        'nc-ip',
    }
    assert all(r.source and r.revision and r.test for r in rows)
    statuses = {r.key: r.disposition for r in rows}
    for key in ('ho-scbp', 's1-gbr-retail', 'dwp-dasi', 'odf5-tsb-integration', 'bt-transformation'):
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
    for row in rows:
        status, page, _ = web(row.link, authenticated=False)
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
        status, page, _ = web(place + '?view=opportunities', authenticated=False)
        assert status == 200 and 'Local confidential test' not in page
        assert 'Commercial evidence' in page
    assert sales_pipeline.get_opportunity(private['id'], actor[3]) == private
