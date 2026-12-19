"""Read-only public Growth projections over existing Source lifecycle and use policy."""
from calendar import monthrange
from dataclasses import dataclass
from datetime import date
from hashlib import sha256
import json
from pathlib import Path
from urllib.parse import urlsplit

from .research_intelligence.source_import import routine_factual_use
from .research_intelligence.source_lifecycle import current_revisions

_SOURCE_DIR = Path(__file__).with_name('research_intelligence')
_FACTS = _SOURCE_DIR / 'mundara_growth_facts.json'
RELEASE_REVISIONS = _SOURCE_DIR / 'mundara_public_revisions.json'
_SNAPSHOT_DIGEST = '4bf8624ec3ef5dfd57edb4e1128e0f78888cdce5008193625350488df9e2d08f'
DEFAULT_EXPIRY_HORIZON = 3
EXPIRY_HORIZONS = (1, 2, 3, 5)
R4_PROPOSED_TERMS = ('r4-mod-analytics-term', 'r4-dft-attune-term', 'r4-nh-kportal-term')
_TABS = {
    'programmes': {'programme'},
    'buying': {'procurement', 'pipeline'},
    'expiring': {'award'},
    'new': {'award', 'partnership'},
}


@dataclass(frozen=True)
class Record:
    industry: str
    kind: str
    title: str
    organisation: str
    published: str
    stage: str
    deadline: str
    deadline_kind: str
    end_date: str
    summary: str
    source_url: str
    evidence_url: str
    source_title: str
    locator: str
    original_sha256: str
    claim_id: str = ''
    assessment_source_id: str = ''
    reporting_period: str = ''
    source_category: str = ''
    retrieved_at: str = ''
    service_category: str = ''
    buyer_context: str = ''

    def valid_tab(self, tab):
        return self.kind in _TABS.get(tab, ())

    def stage_label(self, today):
        if self.end_date and self.end_date < today.isoformat():
            return self.stage + ' · stated end date passed'
        if self.deadline and self.deadline < today.isoformat():
            return self.stage + ' · ' + self.deadline_kind + ' date passed'
        return self.stage


def _load():
    try:
        raw = _FACTS.read_bytes()
    except OSError:
        return {}
    if sha256(raw).hexdigest() != _SNAPSHOT_DIGEST:
        return {}
    return {key: Record(**row) for key, row in json.loads(raw).items()}


RECORDS = _load()


def _eligible(record, revisions):
    stamp = (record.source_url, record.original_sha256)
    if stamp not in revisions:
        return False
    origin = urlsplit(record.source_url)
    allowed = {record.source_url}

    def validate_original(url):
        if url not in allowed or origin.scheme != 'https' or not origin.hostname or origin.username or origin.password:
            raise ValueError('Unexpected public Growth source')

    try:
        routine_factual_use({
            'url': record.source_url, 'retrieval_url': record.source_url,
            'publisher': record.organisation, 'title': record.source_title,
            'reporting_period': record.reporting_period or record.published, 'publication_date': record.published,
            'publication_date_evidence': 'Original public notice or issuer publication',
            'retrieved_at': record.retrieved_at or '2026-12-12T03:12:00Z',
            'reviewed_by': 'Mundara public Growth source review',
            'review_notes': record.locator,
            'source_category': record.source_category or ('regulatory_filing' if 'find-tender.service.gov.uk' in origin.netloc else 'issuer_announcement'),
            'document_identity': {'version': record.original_sha256},
            'third_party_material': False, 'retention': 'minimal_facts_and_provenance',
            'retained_form': 'minimal_facts_and_provenance', 'purpose': 'attributed_analytical_working_views',
            'audience': 'flora_research_views',
            'rights': {
                'basis': 'ordinary_public_factual_analysis', 'expression_reuse': False,
                'contract_restriction_found': False, 'attribution_url': f'https://{origin.netloc}/',
            },
        }, url_validator=validate_original)
    except (ValueError, PermissionError):
        return False
    return True


def published_records():
    """Isolate eligibility changes by source and expose no canonical or private data."""
    revisions = current_revisions(published=RELEASE_REVISIONS)
    return {key: record for key, record in RECORDS.items()
            if record.kind != 'research_support' and _eligible(record, revisions)}


def research_support(claim, source, revisions):
    """Independently retained facts for this exact historical claim and source."""
    matching = [row for row in RECORDS.values()
                if row.kind == 'research_support' and row.claim_id == claim['id']
                and row.assessment_source_id == source['id'] and row.source_url == source.get('retrieval_url')]
    if len(matching) == 1 and _eligible(matching[0], revisions):
        return matching[0]
    return None


def expiry_window(today, years=DEFAULT_EXPIRY_HORIZON):
    if years not in EXPIRY_HORIZONS:
        raise ValueError('Unsupported contract expiry horizon')
    year = today.year + years
    return today.replace(year=year, day=min(today.day, monthrange(year, today.month)[1]))


def selected_records(records, tab, industry, *, years=DEFAULT_EXPIRY_HORIZON, today=None):
    today = today or date.today()
    first, last = today.isoformat(), expiry_window(today, years).isoformat()
    matching = ((key, row) for key, row in records.items()
                if row.valid_tab(tab) and industry in ('', row.industry)
                and (tab != 'expiring' or first <= row.end_date <= last
                     and row.stage not in {'Cancelled', 'Withdrawn', 'Superseded', 'Terminated'}))
    return sorted(matching, key=lambda item: ((item[1].end_date if tab == 'expiring' else ''), item[0]))
