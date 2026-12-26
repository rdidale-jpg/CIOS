"""Bounded, source-owned public sector observations for P5.7.

Minimal isolated facts from inspected primary releases. No canonical model,
tenant Financial run, material pressure or Pipeline promotion.
"""

DOCUMENTS = {
    'p57-boe-fsr': (
        'Bank of England', 'https://www.bankofengland.co.uk/financial-stability-report/2026/november-2026',
        'Financial Stability Report, November 2026', '2026-11-26',
        'Major UK bank cohort · Q2/Q3 and September 2026', 'regulatory_filing',
        'a58e0e0ecd722795a2d2a9f156595ac594168a5b56544f4c15dcc56a7e5ced8a',
        'https://www.bankofengland.co.uk/',
        'R3 IND-018/019/021 reviewed against newly retrieved official HTML. Isolated numerical facts; no source prose or table reproduced.',
    ),
    'p57-hmt-spending': (
        'HM Treasury',
        'https://www.gov.uk/government/statistics/public-spending-statistics-release-november-2026/public-spending-statistics-november-2026',
        'Public spending statistics, November 2026', '2026-11-18',
        '2024–25 and 2025–26 financial years', 'official_statistics',
        'bf504985bc238b1a8032e9c26c7622f10f85f8cce38eb8a73ecb46d556429479',
        'https://www.gov.uk/',
        'Official departmental budgetary outturn release; selected isolated numerical facts, not copied tables. Current prices.',
    ),
    'p57-ofcom-connected': (
        'Ofcom',
        'https://www.ofcom.org.uk/siteassets/resources/documents/research-and-data/multi-sector/infrastructure-research/connected-nations-2026/connected-nations-uk-report-2026.pdf',
        'Connected Nations 2026: UK report', '2026-12-01',
        'UK · July 2025 and July 2026', 'official_statistics',
        'b636e25c42c0ebbfd24e969c18dbcb92b1746cf0283a31cf2288edaf17180519',
        'https://www.ofcom.org.uk/',
        'Official UK provider-data analysis; verified canonical PDF bytes match the linked version. Independent factual paraphrase, no chart/table copying.',
    ),
}

RETRIEVED = {
    'p57-boe-fsr': '2026-12-26T15:13:21Z',
    'p57-hmt-spending': '2026-12-26T15:14:02Z',
    'p57-ofcom-connected': '2026-12-26T15:15:07Z',
}
PUBLIC_LINKS = {
    'p57-boe-fsr': 'https://www.bankofengland.co.uk/',
    'p57-hmt-spending': 'https://www.gov.uk/',
    'p57-ofcom-connected': 'https://www.ofcom.org.uk/',
}
INDUSTRY_SOURCES = {
    'banking': ('p57-boe-fsr',),
    'central-government': ('p57-hmt-spending',),
    'telecommunications': ('p57-ofcom-connected',),
}
ROWS = {
    'p57-boe-fsr': (
        ('p57-banking-resilience', 'finance', 'Major-bank returns eased; the Bank of England assessed capital and liquidity as resilient',
         'Quarterly underlying return on tangible equity fell from Q2 to Q3. The Bank described aggregate margins as broadly unchanged over recent quarters; capital and liquidity remained strong.',
         'Bank of England major UK bank peer group, including international operations; not domestic banking totals',
         'Section 4.1, Table 4.A and return on tangible equity discussion',
         (('Q3 2026 CET1', '14.1', '%'), ('September 2026 liquidity coverage, three-month moving average', '143', '%'),
          ('Q2 2026 underlying RoTE', '17.1', '%'), ('Q3 2026 underlying RoTE', '15.9', '%'))),
    ),
    'p57-hmt-spending': (
        ('p57-departmental-del', 'finance', 'Health contributed the largest nominal departmental spending increase',
         'Departmental expenditure limits cover resource and capital spending on the budgetary basis, including support to local government, devolved administrations and public corporations. Annually managed expenditure is outside DEL.',
         'HM Treasury central government departmental expenditure limits; financial-year nominal outturn',
         'Total expenditure and Budgeting Statistics (Tables 1–8), with total departmental expenditure limits chart',
         (('2024–25 total DEL', '595.9', 'GBP billion'), ('2025–26 total DEL', '639.9', 'GBP billion'),
          ('2025–26 nominal DEL growth', '7.4', '%'), ('Health nominal DEL increase', '12.7', 'GBP billion'))),
    ),
    'p57-ofcom-connected': (
        ('p57-fibre', 'market', 'Fibre availability and active use measure distinct stages of network delivery',
         'Full-fibre broadband connections increased by 3.3 million in the year to July 2026. Residential availability uses homes; take-up uses all residential and business premises with access. These percentages do not form a common denominator.',
         'UK fixed full-fibre broadband; Ofcom analysis of provider data; distinct residential and all-premises populations',
         'Highlights p.4, residential availability Table 2.1 p.8, take-up section and Fig.2.2 pp.11–12',
         (('July 2026 residential premises with full-fibre availability', '84', '%'),
          ('July 2026 all premises with access taking a full-fibre service', '51', '%'),
          ('July 2025 full-fibre connections', '10.6', 'million'), ('July 2026 full-fibre connections', '13.9', 'million'))),
    ),
}
