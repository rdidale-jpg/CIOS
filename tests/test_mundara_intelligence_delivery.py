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
    assert not public_request_target('/mundara/opportunities?tab=expiring&years=999')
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
