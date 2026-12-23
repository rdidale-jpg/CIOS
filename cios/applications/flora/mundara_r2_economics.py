"""UK Digital Sector evidence and commercial analysis for the Technology Twin."""

from decimal import Decimal
from html import escape

SUBJECT = 'uk-digital-sector'
_GVA_PATH = (
    'economic-estimates-digital-sector-annual-2010-to-2024-and-regional-2010-to-2022-gross-value-added'
)
_JOBS_PATH = 'economic-estimates-employment-in-the-digital-sector-january-2025-to-december-2025'
_INVESTMENT_PATH = 'data-investment-in-the-uk-2024'
_ENERGY_PATH = 'vision-for-an-ai-enabled-clean-energy-system'
_PUBLISHER = 'Department for Science, Innovation and Technology'
_GOV_UK = 'https://www.gov.uk/'

DOCUMENTS = {
    'r2-dsit-gva': (
        _PUBLISHER, f'{_GOV_UK}government/statistics/{_GVA_PATH}/{_GVA_PATH}',
        'Digital Sector Annual and Regional Gross Value Added', '2026-02-12',
        'UK annual 2010 to 2024 · 2024 provisional', 'official_statistics',
        '8231b3d1cd475f7b6ac0a5d4d7a55154492f26e09acaf977917a5b77e08566fd',
        _GOV_UK, 'Selected official UK annual estimates. Reshaped statistics, no charts or prose copied.',
    ),
    'r2-dsit-jobs': (
        _PUBLISHER, f'{_GOV_UK}government/statistics/{_JOBS_PATH}/{_JOBS_PATH}',
        'Employment in the Digital Sector', '2026-10-01',
        'January to December 2025 · UK', 'official_statistics',
        'c3f949a37335b7e649a339b125bf05139a86cd093f2f7d77b525f57a6aaab23a',
        _GOV_UK, 'Selected Annual Population Survey estimates. Published as Official Statistics in Development.',
    ),
    'r2-dsit-ai': (
        _PUBLISHER, f'{_GOV_UK}government/publications/ai-adoption-research/ai-adoption-research',
        'AI adoption survey report 2025 (web version)', '2026-01-28',
        'UK business fieldwork · 12 February to 2 May 2025', 'official_statistics',
        '0d01d41212449beee493650170a4a4e50270322371aa13c36c9e025b2d6379e3',
        _GOV_UK, 'Government-commissioned business survey. Retained independent paraphrases and isolated percentages.',
    ),
    'r2-dsit-data-investment': (
        _PUBLISHER, f'{_GOV_UK}government/publications/{_INVESTMENT_PATH}/{_INVESTMENT_PATH}',
        'Data investment in the UK, 2024', '2026-03-31', 'UK calendar year 2024', 'official_statistics',
        'b77a6aa34b7225241c1074fddeac762ce2b71ea5db09e2500a370fd03f7d4c7a',
        _GOV_UK, 'Published research estimates based on cost of in-house production and selected national accounts.',
    ),
    'r2-desnz-ai-energy': (
        'Department for Energy Security and Net Zero',
        f'{_GOV_UK}government/calls-for-evidence/{_ENERGY_PATH}/{_ENERGY_PATH}-html',
        'Vision for an AI-enabled clean energy system', '2026-09-08',
        'September 2026 call for evidence', 'issuer_announcement',
        '8244dca936bf84ac40ed5d91d71a4360bfdb98c38f3d70a00dc95cec8ea495f5',
        _GOV_UK, 'Primary policy consultation. Describes possibilities and constraints; cited data retain attribution.',
    ),
}
ORGANISATION_SOURCES = {SUBJECT: tuple(DOCUMENTS)}
RETRIEVED = {
    'r2-dsit-gva': '2026-12-14T22:26:04Z',
    'r2-dsit-jobs': '2026-12-14T22:26:04Z',
    'r2-dsit-ai': '2026-12-14T22:26:05Z',
    'r2-dsit-data-investment': '2026-12-14T22:39:04Z',
    'r2-desnz-ai-energy': '2026-12-14T22:39:04Z',
}
PUBLIC_LINKS = {
    'r2-dsit-gva': f'{_GOV_UK}government/statistics/{_GVA_PATH}',
    'r2-dsit-jobs': f'{_GOV_UK}government/statistics/{_JOBS_PATH}',
    'r2-dsit-ai': f'{_GOV_UK}government/publications/ai-adoption-research',
    'r2-dsit-data-investment': f'{_GOV_UK}government/publications/{_INVESTMENT_PATH}',
    'r2-desnz-ai-energy': f'{_GOV_UK}government/calls-for-evidence/{_ENERGY_PATH}',
}

ROWS = {
    'r2-dsit-gva': (
        ('r2-digital-output', 'finance', 'Digital activity accounted for 6.8% of UK value added',
         'DSIT estimates £177.2 billion of UK Digital Sector GVA in 2024 at current prices, up from a revised '
         '£168.5 billion in 2023. GVA measures the value added by production. It cannot be reconciled by adding '
         'provider turnover or treated as a measure of technology purchasing.',
         'DSIT Digital Sector · UK calendar years · nominal · 2024 provisional', 'Sections 4.2 and 5.1',
         (('2023 revised GVA', '168.5', 'GBP billion'), ('2024 provisional GVA', '177.2', 'GBP billion'),
          ('2024 share of UK GVA', '6.8', '%'))),
        ('r2-digital-real-growth', 'finance', 'Digital output grew faster than UK output overall',
         'DSIT provisionally estimates that real Digital Sector GVA rose by 3.3% between 2023 and 2024. The '
         'economy-wide comparison includes digital activity. DSIT revised the previous 2022 to 2023 digital '
         'estimate from −1.6% to +6.0%, so decisions should use the latest consistent statistical vintage.',
         'Real GVA change · UK · 2023 to 2024 · provisional', 'Sections 4.2 and 5.1, Figure 1',
         (('Digital Sector', '3.3', '%'), ('UK all industries', '1.1', '%'))),
        ('r2-digital-subsectors', 'market', 'Programming and consultancy contributed the largest share',
         'Computer programming, consultancy and related activities represented 42.6% of 2024 Digital Sector '
         'GVA and grew an estimated 9.0% in real terms from 2023. Telecommunications represented 19.3% of '
         'nominal digital GVA and declined an estimated 2.9% in real terms. Film, TV, video, radio and music '
         'alone accounted for 13.7% of digital GVA, so the published scope extends beyond the eight districts.',
         'DSIT Digital Sector subgroups · UK calendar year 2024 · provisional',
         'Section 5.2, Figures 3 and 4',
         (('Programming, consultancy and related activities', '42.6', '%'),
          ('Telecommunications', '19.3', '%'), ('Film, TV, video, radio and music', '13.7', '%'),
          ('Other Digital Sector subgroups', '24.5', '%'))),
    ),
    'r2-dsit-jobs': (
        ('r2-digital-jobs', 'people', 'Digital Sector jobs increased in the central estimate',
         'DSIT estimates approximately 1.81 million filled jobs in 2025, compared with 1.77 million in 2024. '
         'The 2025 bounds were 1.74 to 1.87 million. Sampling uncertainty means the increase should not be '
         'treated as proven growth. Filled jobs measure posts, not unique people or full-time equivalents.',
         'Annual Population Survey · UK filled jobs · Official Statistics in Development',
         'Sections 4 and 5.1, Table 1',
         (('2024 estimated filled jobs', '1.77', 'million'), ('2025 estimated filled jobs', '1.81', 'million'),
          ('2025 lower confidence bound', '1.74', 'million'), ('2025 upper confidence bound', '1.87', 'million'))),
        ('r2-digital-job-mix', 'people', 'Programming and consultancy dominate the jobs mix',
         'Computer programming, consultancy and related activities accounted for 58.1% of estimated Digital '
         'Sector filled jobs in 2025. The share uses the survey’s industry definitions and does not measure '
         'Mundara’s Technology services district. A comparison to the 2024 GVA share alone cannot establish '
         'subsector productivity because it mixes years and measures.',
         'DSIT Digital Sector subgroups · UK filled jobs · 2025', 'Section 5.2, Figure 3',
         (('Programming, consultancy and related activities', '58.1', '%'),
          ('Film, TV, video, radio and music', '12.7', '%'), ('Telecommunications', '9.2', '%'),
          ('Publishing excluding translation and interpretation', '8.0', '%'),
          ('Manufacturing of electronics and computers', '4.5', '%'))),
    ),
    'r2-dsit-ai': (
        ('r2-ai-business-adoption', 'strategy', 'Adoption varied materially by business size',
         'In DSIT’s survey, 16% of UK businesses reported using at least one AI technology and 5% said they '
         'planned to adopt. Reported current use was 36% among large businesses, 23% among mid-sized businesses '
         'and 14% among micro businesses. The 3,500 telephone interviews targeted a person overseeing technology '
         'and do not measure informal use outside that person’s knowledge.',
         'DSIT-commissioned survey · UK businesses · February to May 2025',
         'Executive summary and AI adoption rates',
         (('UK businesses overall', 16, '%'), ('Large businesses', 36, '%'),
          ('Mid-sized businesses', 23, '%'), ('Micro businesses', 14, '%'))),
        ('r2-ai-use-mix', 'technology', 'Reported use was concentrated in language tools',
         'Among AI users in the survey, 85% reported using natural language processing or text generation, '
         'while 7% reported agentic AI. The figures do not measure the share of all businesses, cover '
         'mutually exclusive tool categories or show which tools were deployed at production scale.',
         'DSIT-commissioned survey · UK businesses using AI · February to May 2025',
         'Executive summary and AI technologies used',
         (('Language processing or text generation', 85, '%'), ('Agentic AI', 7, '%'))),
        ('r2-ai-revenue-signal', 'strategy', 'Most AI users reported no change in revenue',
         'Among surveyed AI users, 77% said they had seen no revenue change since adoption and 12% reported '
         'an increase. These are self-reported outcomes, without a causal estimate. Test adoption depth, '
         'the cost of integrating controls and the economics of moving from pilot to supported service.',
         'DSIT-commissioned survey · UK businesses using AI · February to May 2025',
         'AI impact on business revenue, Figure 25',
         (('No change in revenue', 77, '%'), ('Increase in revenue', 12, '%'))),
    ),
    'r2-dsit-data-investment': (
        ('r2-data-investment', 'finance', 'Most estimated UK data investment was produced in-house',
         'DSIT estimates £287–303 billion across the UK economy in 2024. About 85% was attributed to creating '
         'assets in-house, using assumptions about labour time and the share of R&D produced in-house. The '
         'study includes some spending already captured in the national accounts and estimates additional '
         'assets created at work. The range measures investment on this basis. Digital Sector GVA and '
         'supplier revenues use different measures.',
         'UK economy · estimated investment in data assets · 2024 current prices',
         'Executive summary, sections 2–3 and appendix A',
         (('Lower estimate', 287, 'GBP billion'), ('Upper estimate', 303, 'GBP billion'),
          ('Estimated share produced in-house', 85, '%'))),
        ('r2-public-data-investment', 'finance', 'Public-sector data investment is a subset of the UK estimate',
         'DSIT estimates £47–48 billion for the public sector in 2024. A separate DSIT study estimated about '
         '£30 billion annually using a different method and scope. The underlying time-use assumptions mainly '
         'reflect private-sector organisations. Before assessing a sale, establish which costs the buyer already '
         'incurs internally and whether any of those activities are funded for external delivery.',
         'UK public sector · estimated investment in data assets · 2024 current prices',
         'Section 4 and appendix A',
         (('Lower estimate', 47, 'GBP billion'), ('Upper estimate', 48, 'GBP billion'))),
    ),
    'r2-desnz-ai-energy': (
        ('r2-ai-energy-adoption', 'strategy', 'Energy AI depends on operational integration and assurance',
         'In its call for evidence, DESNZ points to more than 200,000 NESO balancing instructions in June 2025, '
         'about ten times the December 2023 volume. This counts balancing instructions. The consultation identifies '
         'fragmented data, legacy integration and accountability as barriers. Test forecasting or decision support '
         'against measured performance and fallback procedures. More autonomous scenarios are exploratory.',
         'Great Britain electricity system context · policy consultation published September 2026',
         'A more distributed, dynamic and digital system; Barriers to near-term adoption; Key risks to test',
         ()),
    ),
}

# Districts group market roles and intersect. These lenses are analytical
# mechanisms for enquiry, not observations about a named provider.
_DISTRICT_MODELS = {
    'applications': ('Software and applications', 'Recurring licence or subscription, implementation and support',
                     'Separate list price, renewal terms, implementation costs and actual adoption.'),
    'cloud': ('Cloud and data platforms', 'Metered capacity, commitments and managed platform services',
              'Check utilisation, committed spend, data movement and cloud portability.'),
    'ai': ('AI and decision intelligence', 'Model access, task consumption and workflow integration',
           'Compare the all-in cost of a task at the same output quality, including human review.'),
    'cyber': ('Cybersecurity', 'Coverage-based subscriptions and managed response',
              'Determine which domains are covered, who responds to incidents and where tools overlap.'),
    'services': ('Technology services', 'Project milestones, delivery capacity and recurring managed services',
                 'Check who carries scope risk, how the work is staffed and what can be reused.'),
    'channels': ('Channels and distribution', 'Resale spread, vendor incentives, credit and attachment of services',
                 'Distinguish gross billings from recognised revenue and monitor working capital.'),
    'infrastructure': ('Physical infrastructure and connectivity', 'Capacity contracts, equipment and utilisation',
                       'Test power, network provision, physical occupancy and the cost of additional capacity.'),
    'frontier': ('Semiconductors and quantum', 'IP, hardware sales, research partnerships and development commitments',
                 'Check what has moved from research or design into commercially delivered products.'),
}


def _source_note(record):
    return (f'<details><summary>Source, basis and limits</summary><p>{escape(record["perimeter"])}</p>'
            f'<p><a href="{escape(record["url"], quote=True)}">{escape(record["source_title"])}</a> '
            f'· {escape(record["publisher"])} · {escape(record["date"])}</p>'
            f'<p>{escape(record["locator"])} · Reviewed revision <code>{escape(record["revision"])}</code></p>'
            '</details>')


def _finding(record, presentation):
    from .mundara_twin_analysis import Measure, comparison

    details = _source_note(record)
    summary = f'<p>{escape(record["summary"])}</p>'
    if record['id'] == 'r2-ai-energy-adoption':
        summary += '<p><a href="/mundara/uk/energy?view=forces">Explore operational change in energy</a></p>'
    elif record['id'] == 'r2-public-data-investment':
        summary += '<p><a href="/mundara/uk/central-government?view=inside">Explore public-service delivery</a></p>'
    if presentation == 'bars':
        values = [Measure(metric['label'], Decimal(str(metric['value'])), f'{metric["value"]}{metric["unit"]}')
                  for metric in record['metrics']]
        return comparison(record['title'], values, record['perimeter'], summary + details)
    metrics = ''.join(f'<div><dt>{escape(metric["label"])}</dt>'
                      f'<dd>{escape(str(metric["value"]))} {escape(metric["unit"])}</dd></div>'
                      for metric in record['metrics'])
    measures = f'<dl class="twin-measures">{metrics}</dl>' if metrics else ''
    return f'<article><h3>{escape(record["title"])}</h3>{summary}{measures}{details}</article>'


def render(view='landscape', district=None, *, compact=False):
    """Build industry evidence using the same revision gate as the enterprise views."""
    if view == 'inside' or district:
        models = {district: _DISTRICT_MODELS[district]} if district in _DISTRICT_MODELS else _DISTRICT_MODELS
        rows = ''.join(f'<article><h3>{escape(label)}</h3><p>{escape(mechanism)}</p><p>{escape(question)}</p></article>'
                       for label, mechanism, question in models.values())
        return ('<section aria-label="District economics"><h2>How the districts earn and spend</h2>'
                '<p>These commercial mechanisms frame comparisons. The provider groups overlap, and they cannot '
                'be mapped one-to-one to DSIT’s statistical subgroups.</p>' + rows + '</section>')
    if view not in {'landscape', 'forces'}:
        return ''
    from .mundara_twin_evidence import published_evidence

    available = published_evidence(SUBJECT, include_r2=True)
    if view == 'forces':
        title = 'AI demand and the economics of adoption'
        rows = [record for record in available if record['topic'] in {'strategy', 'technology', 'market'}]
    else:
        title = 'UK Digital Sector economics'
        rows = [record for record in available if record['topic'] in {'finance', 'market', 'people'}]
    if compact and view == 'landscape':
        headline = next((record for record in rows if record['id'] == 'r2-digital-output'), None)
        copy = f'<p>{escape(headline["summary"])}</p>' if headline else ''
        return (f'<article><h2>{title}</h2>{copy}'
                '<details><summary>Sector measures and reporting basis</summary>'
                '<p><a href="/mundara/uk/technology?topic=economics">UK Digital Sector detailed measures</a></p>'
                '</details></article>')
    grouping = {'r2-digital-real-growth', 'r2-digital-subsectors', 'r2-digital-job-mix', 'r2-ai-business-adoption',
                'r2-ai-use-mix', 'r2-ai-revenue-signal'}
    evidence = ''.join(_finding(row, 'bars' if row['id'] in grouping else 'measures') for row in rows)
    return (f'<section aria-label="{title}"><h2>{title}</h2>'
            + (evidence or '<p>No eligible industry findings are available.</p>') + '</section>')
