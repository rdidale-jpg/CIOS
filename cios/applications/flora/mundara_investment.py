"""Candidate public factual projection for the isolated Mundara journey."""
from decimal import Decimal
from pathlib import Path

from .financial_intelligence.candidate_analytics import (
    Derivation, InputReference, Measurement, calculate, stable_hash,
)

from .research_intelligence.source_import import routine_factual_use
from .research_intelligence.source_lifecycle import current_revisions


def _document(publisher, host, path, title, published, period, category, revision, locator):
    url = f'https://{host}{path}'
    return {
        'publisher': publisher, 'url': url, 'retrieval_url': url, 'title': title,
        'publication_date': published, 'publication_date_evidence': 'Official publication',
        'reporting_period': period, 'retrieved_at': '2026-12-07T00:00:00Z',
        'reviewed_by': 'Mundara Sprint 1 source inspection',
        'review_notes': 'Original issuer PDF retrieved and numerical rows independently checked.',
        'source_category': category, 'document_identity': {'version': revision},
        'retention': 'minimal_facts_and_provenance', 'retained_form': 'minimal_facts_and_provenance',
        'purpose': 'attributed_analytical_working_views', 'audience': 'flora_research_views',
        'third_party_material': False, 'locator': locator, 'revision': revision,
        'rights': {
            'basis': 'ordinary_public_factual_analysis', 'expression_reuse': False,
            'contract_restriction_found': False, 'attribution_url': f'https://{host}/',
        },
    }


DOCUMENTS = {
    'nrg-ng-h127': _document(
        'National Grid plc', 'www.nationalgrid.com', '/document/601726/download',
        '2026/27 half-year results statement', '2026-11-05', 'Six months to 30 September 2026',
        'issuer_results', 'b18cec2a645beb5aea85cc71da1133291e407e6a65eab124e2ed75acd8af33f8',
        'Group capital investment table, actual exchange rates',
    ),
    'nrg-ofgem-riio3-transcript': _document(
        'Ofgem', 'www.ofgem.gov.uk',
        '/sites/default/files/2025-12/RIIO-3%20Investor%20Call%20%E2%80%93%20Final%20Determination%20transcript.pdf',
        'RIIO-3 final determination investor call', '2025-12-04', 'April 2026 to March 2031',
        'regulatory_filing', '6461dc1a3394196585695cab2e719a3704f8146c64ee2de1c879475c6e639b58',
        'Page 2, upfront funding',
    ),
}


def revision_snapshot():
    return {'schema_version': '1.0', 'revisions': [
        {'url': row['url'], 'sha256': row['revision'], 'lifecycle': 'current'}
        for row in DOCUMENTS.values()
    ]}


def _eligible(source, current):
    if (source['url'], source['revision']) not in current:
        return False
    try:
        routine_factual_use(source)
    except (ValueError, PermissionError):
        return False
    return True


def _segment_change(label, current, prior, source):
    """Compare the same issuer segment on matched actual-currency periods."""
    measurements = []
    for year, amount in ((2025, prior), (2026, current)):
        identity = {'segment': label, 'year': year, 'amount_gbp_millions': amount}
        measurement_id = f'nrg-ng-h127:{label}:{year}'
        measurements.append(Measurement(
            measurement_id=measurement_id, subject_id='National Grid plc',
            subject_name='National Grid plc', perimeter=label, metric='capital_investment',
            definition='Issuer-reported capital investment', accounting_basis='actual exchange rates',
            state='actual', period={
                'kind': 'duration', 'label': f'Six months to 30 September {year}',
                'start': f'{year}-04-01', 'end': f'{year}-09-30', 'fiscal_year_end': '03-31',
            }, value={'amount': amount, 'currency': 'GBP', 'scale': 'millions', 'unit': 'currency'},
            original_display=f'£{amount:,}m', precision_dp=0, rounding='reported_rounded',
            semantic_type='reported', source={
                'owner': 'Source', 'record_id': measurement_id, 'revision': stable_hash(identity),
                'source_id': 'nrg-ng-h127', 'source_revision': source['revision'], 'url': source['url'],
                'title': source['title'], 'publisher': source['publisher'], 'locator': source['locator'],
                'published': source['publication_date'], 'retrieved_at': source['retrieved_at'],
                'use_reference': 'ordinary_public_factual_analysis',
            },
        ))
    derivation = Derivation(
        derivation_id=f'nrg-ng-h127:{label}:change', formula='difference',
        comparison='matched_durations', inputs=tuple(
            InputReference(measurement_id=row.measurement_id, revision=row.revision)
            for row in measurements
        ),
    )
    return calculate(derivation, measurements)


def investment(*, public=False):
    """Resolve one read-only snapshot for each level, using the Source lifecycle."""
    published = Path(__file__).with_name('research_intelligence') / 'mundara_public_revisions.json'
    current = current_revisions(published=published if public else None)
    company = policy = None
    if _eligible(DOCUMENTS['nrg-ng-h127'], current):
        transmission, distribution, prior_transmission, prior_distribution = 2888, 834, 1684, 756
        other_segments = (1105, 1775, 100, 5)
        group = 6707
        uk = transmission + distribution
        prior = prior_transmission + prior_distribution
        if uk + sum(other_segments) == group:
            source = DOCUMENTS['nrg-ng-h127']
            deltas = (
                _segment_change('UK Electricity Transmission', transmission, prior_transmission, source),
                _segment_change('UK Electricity Distribution', distribution, prior_distribution, source),
            )
            change = sum(Decimal(delta['value']) for delta in deltas)
            company = {
                'transmission': transmission, 'distribution': distribution, 'group': group,
                'uk': uk, 'other': sum(other_segments), 'prior': prior, 'change': change,
                'growth': change * 100 / prior, 'input_deltas': deltas,
            }
    if _eligible(DOCUMENTS['nrg-ofgem-riio3-transcript'], current):
        transmission, gas_transmission, gas_distribution = 10300, 3200, 14600
        if transmission + gas_transmission + gas_distribution == 28100:
            policy = (transmission, gas_transmission, gas_distribution, 28100)
    return company, policy
