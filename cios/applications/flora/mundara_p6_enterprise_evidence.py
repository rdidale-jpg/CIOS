"""Narrow factual selections from existing R3 retained original-byte captures.

No new Source pins, no Source admissions, no retained documents or canonical
writes. The source owner calls this only after the existing strict P5.9
current-revision and routine-factual-use checks. The source pointer, revision
and each reporting perimeter are the same as the retained R3 financial ledger
(docs/research/mundara-r3/priority-ledger.json). Do not infer comparable growth
or customer/market share from these absolute balances.
"""

# Retained capture R3TW-STAR26, financial comparison BK-ENT-005.
STARLING = (
    'https://www.starlingbank.com/docs/annual-reports/Starling-Group-Annual-Report-2026.pdf',
    '3246f4d93ede38b0be645dfb3d80bc2f7f3279bef3e5beadf28e05d3c1a3fb44',
    ('p6-r3-starling-balance', 'finance', 'Funding and lending on the audited balance-sheet basis',
     'Group total assets were £16,639.934m, customer lending carrying amount £5,161.359m and customer funding £12,691.991m at March 2026. The group includes Engine; lending is the audited carrying amount, not gross mortgages. Mortgage deferred fees moved into carrying amounts without prior restatement; no same-basis trend is claimed.',
     'Starling Group Holdings Limited consolidated · 31 March 2026',
     'Financial comparison retained from PDF 18–21, audited statements pp.162–163',
     (('Total assets', '16639.934', 'GBP million'),
      ('Customer lending carrying amount', '5161.359', 'GBP million'),
      ('Customer funding', '12691.991', 'GBP million'))),
)

# Retained capture R3TW-COV25, financial comparison (Coventry consolidated).
COVENTRY = (
    'https://www.coventrybuildingsociety.com/content/dam/cbs/member/pdfs/financial-results/2025/Annual-Report-and-Accounts-2025.pdf',
    '16d1b9204c046171d23082b5a17aaea4d16b4398e02fa7075e149072948d3dd3',
    ('p6-r3-coventry-balance', 'finance', 'Funding and lending within the enlarged group',
     'Group total assets were £88,239m, customer lending carrying amount £72,936m and customer funding £71,722m at December 2025. Customer funding is retail and other deposits, excluding separately identified wholesale funding. The 2025 group includes the Co-operative Bank; the prior-year group does not. These are not Society-only measures or like-for-like growth figures.',
     'Coventry Building Society consolidated · 31 December 2025',
     'Financial comparison retained from PDF 29, 132, 134',
     (('Total assets', '88239', 'GBP million'),
      ('Customer lending carrying amount', '72936', 'GBP million'),
      ('Customer funding', '71722', 'GBP million'))),
)

RETAINED = {'p59-starling': STARLING, 'p59-coventry': COVENTRY}


def rows_for(key, document):
    """Match both the explicit original locator and exact reviewed revision."""
    entry = RETAINED.get(key)
    if not entry or (document[1], document[6]) != entry[:2]:
        return ()
    return (entry[2],)
