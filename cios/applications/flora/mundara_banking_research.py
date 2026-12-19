"""Retained R3/R3.1 public banking facts, reviewed against exact originals."""

from urllib.parse import urlsplit

# These references require the effective owner register. They are excluded
# from the bundled release fallback and do not bind canonical enterprises.
ORGANISATION_SOURCES = {
    'skipton': ('skipton',),
    'allica': ('allica',),
    'oaknorth': ('oakpillar',),
    'hsbc-uk': ('hsbctradecorr',),
    'santander-uk': ('santander',),
}

_ORIGINALS = {
    'skipton': (
        'Skipton Building Society', 'Skipton Annual Report and Accounts 2025', None,
        'Year ended 31 December 2025', 'issuer_results',
        'https://www.skipton.co.uk/content/dam/sbs-sites/skipton-co-uk/documents/about-us/financial-results/2025/annual-reports-and-accounts-2025.pdf',
        '8ff8d794113942507e95ad5e16280a748a8f66ac8e41c2214d19c8e787e30775',
    ),
    'allica': (
        'Allica Bank Limited', 'Allica Bank Annual Report and Accounts 2025', None,
        'Year ended 31 December 2025', 'issuer_results',
        'https://www.allica.bank/hubfs/pdf/allica-bank_annual-report-2025.pdf',
        'dbf4388fa760912b03cce0b152ad65e3e1e1dc68e46671d952b5c4b1b87ad5b7',
    ),
    'oakpillar': (
        'OakNorth Bank plc', 'OakNorth Bank plc Pillar 3 disclosures 2025', None,
        'As at 31 December 2025', 'regulatory_filing',
        'https://oaknorth.co.uk/wp-content/uploads/2026/04/Pillar-3-Disclosures-OakNorth-Bank-Plc-2025-1.pdf',
        '84b5eccbe9a599659314b5e3dbc0d585fa4c817cb22ce17247acb34a50c3adff',
    ),
    'hsbctradecorr': (
        'HSBC UK Bank plc', 'HSBC UK Bank plc Interim Report 2023', None,
        'Six months ended 30 June 2023', 'issuer_results',
        'https://www.hsbc.com/-/files/hsbc/investors/hsbc-results/2023/interim/pdfs/hsbc-uk-bank-plc/230801-interim-report-2023.pdf',
        'e3b601b52275a3ea888b76357d80df5133115b9519c7f991bc6352b6a9c3ad31',
    ),
    'santander': (
        'Santander UK plc', 'Santander UK completes cash acquisition of TSB Banking Group', '2026-05-01',
        'Acquisition completed 30 April 2026', 'issuer_announcement',
        'https://www.santander.co.uk/about-santander/media-centre/press-releases/santander-uk-completes-cash-acquisition-of-tsb-banking',
        '80fcae5dd6116129efd7e395bae2e2393c6bc794cd02249d7720e3c62aa271de',
    ),
}
PUBLIC_LINKS = {key: item[5] for key, item in _ORIGINALS.items()}
RETRIEVED = {
    "skipton": "2026-12-19T10:04:47.996394+00:00",
    "allica": "2026-12-19T10:04:45.758818+00:00",
    "oakpillar": "2026-12-19T10:06:21.202535+00:00",
    "hsbctradecorr": "2026-12-19T10:15:32.844423+00:00",
    "santander": "2026-12-19T08:54:40.670591+00:00"
}
DOCUMENTS = {
    key: (publisher, url, title, published, period, category, revision,
          f'https://{urlsplit(url).hostname}/', 'Exact retained original reacquired and checked. Minimal attributed facts.')
    for key, (publisher, title, published, period, category, url, revision) in _ORIGINALS.items()
}
ROWS = {
    'skipton': (
        ('r31-skipton-statutory', 'finance', 'Skipton Group profit fell despite higher net interest income',
         'Group profit before tax fell from £318.6m to £275.2m. The perimeter includes property services, so the result cannot be read as a stand-alone mortgage business margin.',
         'Skipton Group · statutory comparison', 'Financial performance, summary Group income statement',
         (('FY2024', 318.6, 'GBP million'), ('FY2025', 275.2, 'GBP million'))),
        ('r31-skipton-azure', 'partners', 'Skipton moved mortgage decisioning onto its cloud platform',
         'The Society identifies Microsoft Azure as its cloud platform and reports a decisioning migration. Check post-migration service measures and the scope of any further work.',
         'Skipton Building Society · named platform', 'Strategic Report, mortgage decisioning and Microsoft Azure', ()),
    ),
    'allica': (
        ('r31-allica-statutory', 'finance', 'Allica statutory and underlying returns differ',
         'Allica reported £36.9m statutory profit before tax and £43.7m underlying. Check the issuer reconciliation before using either basis in a peer comparison.',
         'Allica Bank consolidated · FY2025', 'Financial review, income statement and profit bridge',
         (('Statutory profit before tax', 36.9, 'GBP million'),
          ('Underlying profit before tax', 43.7, 'GBP million'))),
        ('r31-allica-quickbooks', 'partners', 'Allica reported an accounting software integration',
         'QuickBooks integration appears among the reported Business Rewards Account developments. Terms, supplier workshare and a further buying requirement are not established.',
         'Allica Bank · Business Rewards Account', 'Strategic report, Business Rewards Account developments', ()),
    ),
    'oakpillar': (
        ('r31-oak-cet1', 'finance', 'OakNorth consolidated CET1 fell as the loan book grew',
         'Consolidated CET1 fell from 17.3% to 15.5%. Management primarily attributed the change to loan-book growth. Check changes in exposure and capital before drawing a peer resilience conclusion.',
         'OakNorth Bank · consolidated prudential basis', 'Regulatory capital commentary and capital ratios',
         (('2024 CET1', 17.3, '%'), ('2025 CET1', 15.5, '%'))),
        ('r31-oak-commitments', 'finance', 'Undrawn commitments increased',
         'Undrawn loan commitments increased from £504.2m to £644.2m. They describe committed capacity rather than lending already drawn.',
         'OakNorth Bank · year-end undrawn loan commitments', 'Credit risk, off-balance-sheet exposures',
         (('2024', 504.2, 'GBP million'), ('2025', 644.2, 'GBP million'))),
    ),
    'hsbctradecorr': (
        ('r31-hsbc-adoption', 'operations', 'HSBC UK reported trade client migration in 2023',
         'HSBC UK said more than 90% of trade clients had migrated to its API-enabled trade platform. The disclosure supports historical adoption at this perimeter. Current coverage and supplier workshare require separate evidence.',
         'HSBC UK Bank · trade clients, H1 2023', 'Business review, Trade Solutions platform', ()),
    ),
    'santander': (
        ('r3-eco-sant-tsb-close', 'strategy', 'Santander UK completed its TSB acquisition',
         'Santander UK reported completion on 30 April 2026. The share acquisition does not establish that customer contracts were transferred or that integration work is open.',
         'Santander UK plc · completed acquisition of TSB Banking Group', 'Completion announcement, opening paragraph', ()),
    ),
}


def pins():
    return {(row[1], row[6]) for row in DOCUMENTS.values()}
