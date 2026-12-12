from datetime import date
import json

from cios.applications.flora import mundara_commercial as commercial, mundara_growth_evidence as growth
from cios.applications.flora.public_routes import public_request_target
from cios.applications.flora.research_intelligence.source_lifecycle import lifecycle_path
from cios.applications.flora.storage import atomic_write_json


def test_original_notice_stage_and_contract_end_keep_their_meaning(monkeypatch, tmp_path):
    monkeypatch.setenv('FLORA_DATA_DIR', str(tmp_path))
    rows = growth.published_records()
    assert rows['invest-ni'].deadline == '2027-01-18'
    assert rows['invest-ni'].stage_label(date(2027, 1, 19)) == 'Tender notice · tender submission date passed'
    assert rows['fca-dcf'].stage_label(date(2026, 12, 12)) == 'Market engagement · engagement date passed'
    assert not rows['defra-migration-gap'].valid_tab('expiring')
    assert rows['renew-dwp-actian'].end_date == '2029-02-21'
    assert rows['renew-dft-street'].end_date == '2029-07-31'
    assert not public_request_target(commercial.url('new', 'central-government', 'invest-ni'))
    assert not public_request_target(commercial.url('buying', 'banking', 'invest-ni'))
    title, body, _ = commercial.content({'tab':'buying','record':'invest-ni'})
    assert title == 'Customer relationship management system (6539628)'
    assert 'ocds-h6vhtk-07c792' in body and 'Published tender submission date · 2027-01-18' in body
    assert '/mundara/workspace/growth' not in body


def test_public_growth_withdrawal_hides_values_in_detail_and_list(monkeypatch, tmp_path):
    monkeypatch.setenv('FLORA_DATA_DIR', str(tmp_path))
    row = growth.RECORDS['invest-ni']
    snapshot = json.loads((growth._SOURCE_DIR / 'mundara_public_revisions.json').read_text())
    revision = next(x for x in snapshot['revisions'] if x['sha256'] == row.original_sha256 and x['url']==row.source_url)
    revision['lifecycle'] = 'withdrawn'
    atomic_write_json(lifecycle_path(), snapshot)
    assert 'invest-ni' not in growth.published_records()
    assert public_request_target(commercial.url('buying', 'technology', 'invest-ni'))
    title, detail, _ = commercial.content({'tab':'buying','industry':'technology','record':'invest-ni'})
    assert title == 'Public record unavailable'
    assert row.source_url not in detail and row.organisation not in detail
    _, list_body, _ = commercial.content({'tab':'buying','industry':'technology'})
    assert row.title not in list_body
    assert 'Alumni UK HubSpot' in list_body
