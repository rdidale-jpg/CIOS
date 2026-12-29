"""Minimal public factual projections into native organisation twins.

Read-only. Originals and eligibility stay with Source. This adapter holds no
canonical identifiers, private reports or buying assertions. The existing
lifecycle envelope can hide any of the dated projections at request time.
"""
from pathlib import Path

from . import mundara_banking_research as banking, mundara_public_evidence as additional, mundara_r2 as r2
from . import mundara_ie1 as ie1, mundara_p59_evidence as p59, mundara_p510_evidence as p510
from . import mundara_li1_evidence as li1
from .research_intelligence.source_import import routine_factual_use
from .research_intelligence.source_lifecycle import current_revisions


_RELEASE_REVISIONS = Path(__file__).with_name('research_intelligence') / 'mundara_public_revisions.json'

# The digests identify the retrieved official HTML or PDF bytes. Only factual
# values and paraphrases are retained. The Arm shareholder letter was not used.
_DOCUMENTS = {
    'arm': (
        'Arm Holdings plc',
        'https://newsroom.arm.com/news/arm-q2-fye27-results',
        'Arm Q2 FYE27 results announcement', '2026-11-04',
        'Quarter ended 30 September 2026', 'issuer_results',
        'a66666e92e58f568fcd9bffcc156243e5d70cb108469d96cbc76c395b0388201',
        'https://newsroom.arm.com/',
        'Official newsroom text and figure alternative text. Shareholder letter excluded.',
    ),
    'bt': (
        'BT Group plc',
        'https://www.bt.com/content/dam/bt-plc/assets/documents/investors/financial-reporting-and-news/quarterly-results/fy26/h2/fy26-release.pdf',
        'BT full-year results to 31 March 2026', '2026-05-21',
        'Year ended 31 March 2026', 'issuer_results',
        '3627c4c7f670b4f35dfbcef5d83dca039f48f03bc13458c8db1f0b2b822b077b',
        'https://www.bt.com/',
        'Official results PDF, inspected narrative and financial tables.',
    ),
    'defra': (
        'Department for Environment, Food and Rural Affairs',
        'https://assets.publishing.service.gov.uk/media/6914a1209d50fc2fe81616c3/Defra-ARA-2024-25-laying.pdf',
        'Defra annual report and accounts 2024 to 2025', '2025-11-12',
        'Year ended 31 March 2025', 'regulatory_filing',
        'f2c3964fb1fa19ffa4663908dde48dc78d7bc96c0b746ffbcd3febe0751cd6a7',
        'https://assets.publishing.service.gov.uk/',
        'Official accounts PDF linked from GOV.UK. No third-party content or expression retained.',
    ),
}

_DEFRA_PUBLICATION = 'https://www.gov.uk/government/publications/defras-annual-report-and-accounts-2024-to-2025'

# Each observation has its own topic, scope and primary document locator. An
# announced target or management explanation is expressly distinct from actuals.
_ROWS = {
    'arm': (
        ('arm-revenue', 'finance', 'Licensing and royalties drive different parts of revenue',
         'Arm reported 27% year-on-year total revenue growth. Licensing and other revenue reflects agreements; royalties depend on chips using Arm technology. Licensing and other revenue contributed about 54% of the sum of the disclosed components ($773m out of $1,443m). The rounded reported total has different precision.',
         'Global group · reported quarterly revenue', 'Results highlights and results figure alternative text',
         (('Total revenue', '1.44', 'USD billion'), ('Licensing and other revenue', 773, 'USD million'), ('Royalty revenue', 670, 'USD million'))),
        ('arm-operating-income', 'finance', 'Operating income differs by accounting basis',
         'The issuer showed both GAAP and adjusted operating income. The values should be read independently of each other and do not allocate costs to licensing, royalties or the silicon business.',
         'Global group · reported quarterly operating income', 'Results figure alternative text',
         (('GAAP operating income', 201, 'USD million'), ('Non-GAAP operating income', 638, 'USD million'))),
        ('arm-silicon', 'technology', 'Commercial deliveries remain a future milestone',
         'In November 2026 Arm said its AGI CPU was on track for initial commercial deliveries in Q4 FYE27. Orders and plans do not demonstrate delivered revenue, production scale or named customer deployments.',
         'Global group · issuer outlook', 'Results highlights, AGI CPU update', ()),
        ('arm-demand', 'market', 'Data centre royalties grew within the IP model',
         'Arm reported that data centre royalties doubled against the prior-year quarter. The publication does not establish the absolute royalty base or the split between customers.',
         'Global group · issuer-reported year-on-year change', 'Results highlights, licensing and royalty discussion', ()),
    ),
    'bt': (
        ('bt-finance', 'finance', 'A lower revenue year with higher reported profit before tax',
         'Compared with FY25, revenue fell while reported profit before tax and operating cash inflow increased. Capital expenditure includes spectrum and uses the issuer’s stated definition.',
         'BT Group plc consolidated · FY26 reported measures', 'Page 2, full-year reported measures',
         (('Revenue', 19654, 'GBP million'), ('Profit before tax', 1436, 'GBP million'),
          ('Operating cash inflow', 7030, 'GBP million'), ('Capital expenditure', 5127, 'GBP million'))),
        ('bt-cash', 'finance', 'Normalised free cash flow fell while investment rose',
         'BT reported adjusted EBITDA of £8,230m, against £8,209m in FY25, and normalised free cash flow of £1,508m, against £1,598m. These are company-defined adjusted measures.',
         'BT Group plc consolidated · FY26 and FY25 adjusted measures', 'Page 2 comparative table and page 11 glossary',
         (('Adjusted EBITDA FY26', 8230, 'GBP million'), ('Adjusted EBITDA FY25', 8209, 'GBP million'),
          ('Normalised free cash flow FY26', 1508, 'GBP million'), ('Normalised free cash flow FY25', 1598, 'GBP million'))),
        ('bt-openreach', 'operations', 'Build footprint and active connections describe different outcomes',
         'Openreach’s fibre reach measures premises where the service is available. Its connections measure premises using it. The 25 million premises milestone was a December 2026 target at the date of this update.',
         'Openreach · FY26 footprint and active connections', 'Page 1, strategic priorities',
         (('Premises passed', 23, 'million'), ('Premises connected', 8.8, 'million'), ('Net additions in FY26', 2.2, 'million'))),
        ('bt-ee', 'technology', 'EE expanded 5G+ coverage',
         'BT reported EE’s 5G+ coverage rose to 73% of the population, from 43% the previous year. Coverage does not measure subscriber uptake or guarantee a service level at a site.',
         'EE · population coverage', 'Page 1, strategic priorities',
         (('FY26 coverage', 73, '%'), ('FY25 coverage', 43, '%'))),
        ('bt-transformation', 'strategy', 'Separate savings already reported from the future target',
         'BT reported £580m in gross annualised savings for FY26 and £336m in costs to achieve them. Management increased the overall programme target to £3.7bn and extended it to FY30.',
         'BT Group plc consolidated · FY26 actual and FY30 target', 'Page 1, transformation update',
         (('FY26 annualised savings', 580, 'GBP million'), ('FY26 cost to achieve', 336, 'GBP million'))),
        ('bt-business', 'partners', 'BT Business relationships span connectivity and data centres',
         'The FY26 release named BAE Systems, NIE Networks and easyJet as connectivity and security wins and described a sovereign AI data-centre partnership with Nscale. Contract value and current buying status are unverified.',
         'BT Business · issuer-reported relationships', 'Page 1, Business operating update', ()),
    ),
    'defra': (
        ('defra-spending', 'finance', 'Departmental expenditure against its voted funding',
         'Final Departmental Expenditure Limit outturn was below voted funding. Both measures use the report’s departmental expenditure basis, net of £951.9m external income. This is distinct from the UK total or the economics of a supplier.',
         'Defra departmental group · DEL, net of external income', 'Printed page 75, Financial Analysis',
         (('Voted funding', 7994.6, 'GBP million'), ('Final outturn', 7843.2, 'GBP million'), ('Underspend', 151.4, 'GBP million'))),
        ('defra-workforce', 'people', 'Group workforce covers many delivery organisations',
         'The payrolled workforce measure spans the core department and the listed delivery organisations. Forestry England is excluded. The comparison uses the same organisations.',
         'Defra group · payroll FTE at 31 March 2025 and 2024', 'Printed page 9, workforce table and perimeter note',
         (('31 March 2025', 31616.4, 'FTE'), ('31 March 2024', 31325.2, 'FTE'))),
        ('defra-water', 'operations', 'Water policy, monitoring and economic regulation have separate owners',
         'The report assigns policy and target-setting to the core department, water quality and resource monitoring and regulation to the Environment Agency, and economic regulation to Ofwat. A programme’s authority must be established separately before attributing delivery or buying decisions.',
         'Water delivery system · responsibilities stated in the annual report', 'Printed page 12, water quality performance summary', ()),
        ('defra-flood', 'strategy', 'Flood protection results exceeded the annual property target',
         'The Environment Agency reported protecting 27,543 properties in England in 2024–25, above the annual target of 25,921. The reported programme total since April 2021 was 115,815. These measures do not quantify future spend or a specific contract.',
         'England · Flood and Coastal Investment Programme · Environment Agency', 'Printed page 39, flood protection performance',
         (('Better protected in 2024–25', 27543, 'properties'), ('2024–25 annual target', 25921, 'properties'))),
    ),
}


def published_evidence_many(enterprises, *, include_r2=False):
    """Project multiple identities against one current snapshot per authority.

    The banking and retained release gates remain separate. No result survives
    the request, and a missing current revision is never repaired from another
    authority.
    """
    revisions = {}
    records = {}
    result = {}
    def current(strict):
        if strict not in revisions:
            revisions[strict] = current_revisions() if strict else current_revisions(published=_RELEASE_REVISIONS)
        return revisions[strict]
    def read(key, strict, batch=None):
        cache_key = (key, strict, getattr(batch, '__name__', None))
        if cache_key not in records:
            records[cache_key] = _published_source(key, current(strict), batch)
        return records[cache_key]
    for enterprise in dict.fromkeys(enterprises):
        sources = additional.ORGANISATION_SOURCES.get(enterprise, ())
        if include_r2:
            sources += r2.sources(enterprise)
        banking_sources = banking.ORGANISATION_SOURCES.get(enterprise, ())
        if banking_sources:
            result[enterprise] = tuple(entry for key in banking_sources
                                       if {digest for url, digest in current(True) if url == banking.DOCUMENTS[key][1]} == {banking.DOCUMENTS[key][6]}
                                       for entry in read(key, True, banking))
        elif not sources:
            result[enterprise] = ()
        else:
            result[enterprise] = (tuple(entry for key in sources for entry in read(key, False))
                                  + tuple(entry for key in ie1.SOURCES.get(enterprise, ()) for entry in read(key, False, ie1)))
        # New research (including LI-1) never falls back to the bundled release ledger.
        for batch in (p59, p510, li1):
            for key in batch.ORGANISATION_SOURCES.get(enterprise, ()):
                doc = batch.DOCUMENTS[key]
                if {digest for url, digest in current(True) if url == doc[1]} == {doc[6]}:
                    result[enterprise] += read(key, True, batch)
    return result


def published_evidence(enterprise, *, include_r2=False):
    """Read the existing owner projection, with explicit opt-in for R2 context."""
    return published_evidence_many((enterprise,), include_r2=include_r2)[enterprise]


def _published_source(key, current, batch=None):
    if batch is None:
        batch = r2 if key in r2.DOCUMENTS else additional
    recent = key in batch.DOCUMENTS
    document = batch.DOCUMENTS[key] if recent else _DOCUMENTS[key]
    publisher, url, title, published, period, category, revision, home, notes = document
    if (url, revision) not in current:
        return ()
    retrieved = batch.RETRIEVED.get(key, additional.ACQUIRED)
    source = {
        'url': url, 'retrieval_url': url, 'title': title, 'publisher': publisher,
        'publication_date': published, 'publication_date_evidence': 'Official publication',
        'reporting_period': period, 'retrieved_at': retrieved if recent else '2026-12-11T14:13:00Z',
        'reviewed_by': 'Mundara source inspection', 'review_notes': notes,
        'source_category': category, 'document_identity': {'version': revision},
        'retention': 'minimal_facts_and_provenance', 'retained_form': 'minimal_facts_and_provenance',
        'purpose': 'attributed_analytical_working_views', 'audience': 'flora_research_views',
        'third_party_material': False,
        'rights': {'basis': 'ordinary_public_factual_analysis', 'expression_reuse': False,
                   'contract_restriction_found': False, 'attribution_url': home},
    }
    try:
        routine_factual_use(source)
    except (ValueError, PermissionError):
        return ()
    default_link = _DEFRA_PUBLICATION if key == 'defra' else home
    link = batch.PUBLIC_LINKS.get(key, default_link)
    # P6 projects two bounded, reviewed R3 balance-sheet observations from
    # the same exact, already admitted P5.9 original revisions. No new pins,
    # no fallback, no relaxation of the Source owner decisions above.
    from .mundara_p6_enterprise_evidence import rows_for
    extra = rows_for(key, document) if batch is p59 else ()
    return tuple({
        'id': identifier, 'topic': topic, 'title': heading, 'summary': summary,
        'period': period, 'perimeter': perimeter, 'date': published or period, 'retrieved': source['retrieved_at'][:10], 'url': link,
        'publisher': publisher, 'source_title': title, 'locator': locator,
        'revision': revision,
        **({'original_url': url} if batch in (p59, p510) else {}),
        'metrics': [{'label': label, 'value': value, 'unit': unit} for label, value, unit in metrics],
    } for identifier, topic, heading, summary, perimeter, locator, metrics
        in _ROWS.get(key, ()) + batch.ROWS.get(key, ()) + extra)


def industry_overview_evidence(industry):
    """Read only the exact current official revisions selected for executive views.

    An existing owned lifecycle supersedes the release snapshot. Never repair,
    initialise or bypass it, or fold these sector records into enterprise Twins.
    """
    from . import mundara_overview_evidence as overview
    current = current_revisions(published=_RELEASE_REVISIONS)
    rows = []
    for key in overview.INDUSTRY_SOURCES.get(industry, ()):
        document = overview.DOCUMENTS[key]
        # Ambiguous current revisions for the same locator fail closed.
        if {digest for url, digest in current if url == document[1]} != {document[6]}:
            continue
        rows.extend(_published_source(key, current, overview))
    return tuple(rows)
