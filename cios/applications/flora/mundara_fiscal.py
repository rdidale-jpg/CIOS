"""Read-only UK fiscal presentation from pinned ONS statistical facts."""

from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha256
import json
from pathlib import Path

from .research_intelligence.source_import import routine_factual_use
from .research_intelligence.source_lifecycle import current_revisions


@dataclass(frozen=True)
class Measure:
    title: str
    series: str
    source: str
    definition: str
    scale: Decimal = Decimal('0.001')
    basis: str = 'Calendar-year flow'


MEASURES = {
    'gdp': Measure('Nominal GDP', 'YBHA', 'gdp', 'United Kingdom output at current market prices.'),
    'spending': Measure('Public sector expenditure', 'KX5Q', 'pusf',
                        'Total managed expenditure, excluding public sector banks.'),
    'taxes': Measure('Taxes & NICs', 'AHHY', 'pusf', 'Total public sector taxes and National Insurance contributions.'),
    'debt': Measure('Public sector net debt', 'HF6W', 'pusf',
                    'Net debt excluding public sector banks at the end of December.', Decimal('1'), 'December stock'),
    'deficit': Measure('Public sector borrowing', 'J5II', 'pusf',
                       'Net borrowing excluding public sector banks. Positive values show borrowing.',
                       Decimal('-0.001')),
    'interest': Measure('Central government interest', 'NMFX', 'pusf',
                        'Net interest payable in central government current expenditure.'),
}
FACTS = Path(__file__).with_name('mundara_art') / 'fiscal-series.json'
FACTS_SHA256 = '94f38e0d70c9c86eaf3bb08fd8f8803a8697b07c3f1bac1df8956c419740c5c1'
PUBLIC_REVISIONS = Path(__file__).with_name('research_intelligence') / 'mundara_public_revisions.json'
YEARS = tuple(str(year) for year in range(2020, 2026))


def _eligible(source, current):
    """Apply the existing public use policy to the inspected statistical release."""
    if (source['url'], source['original_sha256']) not in current:
        return False
    approved = {source['url'], source['retrieval_url']}

    def validate_locator(url):
        # The CSV locator contains the ONS-required ?uri query. Sources are
        # repository-pinned; neither the locator nor the data comes from a request.
        if url not in approved or not url.startswith('https://www.ons.gov.uk/'):
            raise ValueError('Unrecognised ONS locator')

    try:
        routine_factual_use({
            **source, 'publisher': 'Office for National Statistics',
            'document_identity': {'version': source['original_sha256']},
            'retrieved_at': '2026-12-11T14:13:00Z',
            'reviewed_by': 'Mundara Sprint 2 statistical source inspection',
            'review_notes': 'Official release metadata, series codes, units and period labels checked. Only minimal numerical facts are retained.',
            'source_category': 'official_statistics', 'third_party_material': False,
            'retention': 'minimal_facts_and_provenance', 'retained_form': 'minimal_facts_and_provenance',
            'purpose': 'attributed_analytical_working_views', 'audience': 'flora_research_views',
            'rights': {
                'basis': 'ordinary_public_factual_analysis', 'expression_reuse': False,
                'contract_restriction_found': False, 'attribution_url': 'https://www.ons.gov.uk/',
            },
        }, url_validator=validate_locator)
    except (PermissionError, ValueError):
        return False
    return True


def observations():
    """Resolve the current Source state before returning each retained series."""
    try:
        raw = FACTS.read_bytes()
    except OSError:
        return {}
    if sha256(raw).hexdigest() != FACTS_SHA256:
        return {}
    data = json.loads(raw)
    current = current_revisions(published=PUBLIC_REVISIONS)
    available = {key: source for key, source in data['sources'].items() if _eligible(source, current)}
    return {
        key: (tuple(Decimal(data['series'][measure.series][year]) * measure.scale for year in YEARS),
              available[measure.source])
        for key, measure in MEASURES.items() if measure.source in available
    }
