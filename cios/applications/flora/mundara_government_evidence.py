"""R4's bounded, read-only projection through the existing Source owner."""
from html import escape
from urllib.parse import urlsplit

from .research_intelligence.source_import import routine_factual_use
from .research_intelligence.source_lifecycle import current_revisions

_ACCOUNTS = 'Defra annual report and accounts 2025 to 2026'
_DEFRA = (
    'https://assets.publishing.service.gov.uk/media/6a74a43abde92a23046b24a0/Defra-ARA-2025-26-laid-15July26.pdf',
    '95b32ab98981b7bad6d18bd1f4661251dc592e23bd285cbc7ada292fbe491945',
    _ACCOUNTS, 'Department for Environment, Food and Rural Affairs', '2026-12-19T13:26:44+00:00',
    'regulatory_filing', 'https://www.gov.uk/government/organisations/department-for-environment-food-rural-affairs',
)
_DRAINAGE = (
    'https://assets.publishing.service.gov.uk/media/6a4fd7392467584757371df3/EA-ARA-2025-26-Accessible_v2-E03579986.pdf',
    '17013ae59ec76e7de2b8408cda4cb41bd321e23f46afd8b236aae8691df4e263',
    'Environment Agency annual report and accounts 2025 to 2026',
    'Environment Agency', '2026-12-19T13:26:59+00:00', 'regulatory_filing',
    'https://www.gov.uk/government/organisations/environment-agency',
)
_MONITORING = (
    'https://www.find-tender.service.gov.uk/api/1.0/ocdsReleasePackages/078606-2026',
    'df42fa64857252157bf7476532e3c3c7c325219c089a7b899e0801dc6ca6e22c',
    'Find a Tender notice 078606-2026', 'Find a Tender · Defra notice',
    '2026-12-19T13:29:44+00:00', 'issuer_announcement',
    'https://www.find-tender.service.gov.uk/',
)


def _eligible(document, revisions, period):
    url, revision, title, publisher, retrieved, category, _ = document
    if (url, revision) not in revisions:
        return False
    origin = urlsplit(url)._replace(path='/', query='', fragment='').geturl()
    try:
        routine_factual_use({
            'url': url, 'retrieval_url': url, 'title': title, 'publisher': publisher,
            'reporting_period': period, 'retrieved_at': retrieved, 'source_category': category,
            'reviewed_by': 'Mundara R4 public Source inspection',
            'review_notes': 'Exact public original reviewed; retain only minimal facts and attribution.',
            'document_identity': {'version': revision}, 'third_party_material': False,
            'purpose': 'attributed_analytical_working_views', 'audience': 'flora_research_views',
            'retention': 'minimal_facts_and_provenance', 'retained_form': 'minimal_facts_and_provenance',
            'rights': {'basis': 'ordinary_public_factual_analysis', 'attribution_url': origin,
                       'expression_reuse': False, 'contract_restriction_found': False},
        })
    except (ValueError, PermissionError):
        return False
    return True


def render(perspective):
    """Only owner-current exact pins may appear. The research ledger is not a fallback."""
    revisions = current_revisions()
    period = 'Financial year ended 31 March 2026'
    rows = []
    if perspective == 'landscape' and _eligible(_DEFRA, revisions, period):
        rows.append((
            'Defra’s operating and capital budgets', _DEFRA, 'PDF page 67, audited financial analysis', period,
            'Defra group spent £7,814m against a £8,262m net Departmental Expenditure Limit. '
            '£304m of the £448m difference was on ringfenced budgets. After those ringfences, '
            'the difference was £144m. The figures cover the group and do not identify a supplier budget.',
        ))
    if perspective in {'inside', 'forces'} and _eligible(_DEFRA, revisions, period):
        rows.append((
            'Flood protection reached 34,355 properties', _DEFRA, 'PDF page 46, Figure 15', period,
            'England’s flood and coastal programme reported 34,355 properties better protected in 2025–26 '
            'and 150,170 from April 2021 to March 2026. These are protection outcomes, not contract values.',
        ))
    if perspective in {'inside', 'forces'} and _eligible(_DRAINAGE, revisions, period):
        rows.append((
            'Drainage boards delivered 277 projects', _DRAINAGE, 'PDF page 58, storm recovery and asset improvement', period,
            'The Environment Agency reported 277 projects across 94 internal drainage boards by March 2026. '
            'This is a different programme and unit of measure from properties protected. '
            'Track local delivery and programme evaluation before claiming that the outcomes overlap.',
        ))
    if perspective in {'inside', 'opportunities'} and _eligible(_MONITORING, revisions, 'Award signed 27 July 2026'):
        rows.append((
            'Out-of-hours monitoring is allocated', _MONITORING, 'Notice 078606-2026, award 1', 'Signed 27 July 2026',
            'Cyber Security Associates Ltd was named for out-of-hours monitoring to supplement Defra’s internal team. '
            'Establish who owns incident response and check any later changes before investigating adjacent work.',
        ))
    if not rows:
        return ''
    articles = []
    for heading, document, locator, measured_period, analysis in rows:
        _, revision, title, publisher, _, _, homepage = document
        visual = ''
        if perspective == 'landscape':
            visual = (
                '<dl class="twin-measures"><div><dt>Net spending limit</dt><dd>£8,262m</dd></div>'
                '<div><dt>Group spend</dt><dd>£7,814m</dd></div>'
                '<div><dt>Difference outside ringfences</dt><dd>£144m</dd></div></dl>'
                '<p><strong>Calculation.</strong> £8,262m less £7,814m gives £448m. '
                'Removing the £304m ringfenced difference leaves £144m.</p>'
            )
        articles.append(
            f'<article><h3>{escape(heading)}</h3><p>{escape(analysis)}</p>'
            + visual +
            '<details><summary>Evidence and limits</summary>'
            f'<p>{escape(title)} · {escape(locator)} · {escape(measured_period)}</p>'
            f'<p><a href="{escape(homepage, quote=True)}">{escape(publisher)}</a></p>'
            f'<p>Reviewed revision <code>{revision}</code></p></details></article>'
        )
    return '<section aria-label="Central Government research"><h2>What the evidence shows</h2>' + ''.join(articles) + '</section>'


_RPA = (
    'https://www.gov.uk/api/content/government/publications/rural-payments-agency-annual-report-and-accounts-2025-to-2026/rural-payments-agency-annual-report-and-accounts-2025-to-2026',
    'e3c7f71b823cb3dc5488c60113800bfd0e1d1d15e291e96273e1da1a4d9fd273',
    'Rural Payments Agency annual report and accounts 2025 to 2026',
    'Rural Payments Agency', '2026-12-19T13:27:00+00:00', 'regulatory_filing',
    'https://www.gov.uk/government/organisations/rural-payments-agency',
)


def rural_payments_signal():
    """A service question supported by a public operating outcome, with no buyer mandate."""
    from .mundara_assurance import MONITOR, Review

    if not _eligible(_RPA, current_revisions(), 'Financial year ended 31 March 2026'):
        return None
    return Review(
        'r4-rpa-service', 'central-government', 'Rural Payments Agency · payment service workload', MONITOR,
        'RPA reported 1,038,656 land parcel updates in 2025–26. New complaints rose from 391 to 546, '
        'while outstanding complaints fell from 49 to 38. Separately, RPA describes increased enquiries '
        'and complaints after the SFI 2024 closure and erroneous messaging to unfinished applicants. It '
        'does not give the share of annual complaints attributable to this episode.',
        'Ask the RPA scheme delivery owner which closure-message checks are in place, who owns exceptions, '
        'and whether a funded, unallocated change exists. Check RPA and Defra roles separately.',
        _RPA[6], '', '/mundara/uk/central-government/defra', _RPA[3], _RPA[1],
        '2025–26 annual accounts, Mapping and geospatial services, SFI 2024 closure and reopening, and Complaints table',
    )
