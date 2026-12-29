"""LI-1 bounded public factual selections from already retained revisions.

The existing strict public Evidence owner selects these only when the exact
original revision is current in the owned lifecycle. No release fallback,
private model copy, new Source revision, identity grant or canonical write.
The two reports were independently recaptured and the selected tables checked
on 29 December 2026. Source scope is the existing ordinary factual method.
"""
from .mundara_public_evidence import DOCUMENTS as EXISTING

DOCUMENTS = {
    'li1-lbg-q326': EXISTING['lloyds-q326'],
    'li1-ezj-h126': EXISTING['easyjet-h126'],
}
# DOT recorded original retrieval, independently rechecked on 29 December.
RETRIEVED = {
    'li1-lbg-q326': '2026-12-29T00:11:11.586797+00:00',
    'li1-ezj-h126': '2026-12-29T01:03:48.460641+00:00',
}
PUBLIC_LINKS = {
    'li1-lbg-q326': 'https://www.lloydsbankinggroup.com/',
    'li1-ezj-h126': 'https://corporate.easyjet.com/investors',
}
ORGANISATION_SOURCES = {'lloyds': ('li1-lbg-q326',), 'easyjet': ('li1-ezj-h126',)}
ROWS = {
    'li1-lbg-q326': (
        ('li1-lbg-interest-income', 'finance', 'Interest income is a major driver of Lloyds earnings',
         'Underlying net interest income is the difference between interest earned and interest paid, on Lloyds’ '
         'underlying reporting basis. It rose compared with the same nine months of 2025. This is not statutory '
         'profit, net interest margin or cash available for technology investment.',
         'Lloyds Banking Group · consolidated Group underlying net interest income · nine months ended '
         '30 September 2026 and 2025',
         'Printed page 2 / PDF page 3, underlying income; printed page 6 / PDF page 7, income explanation',
         (('Underlying net interest income 9M 2026', 11084, 'GBP million'),
          ('Underlying net interest income 9M 2025', 10106, 'GBP million'))),
    ),
    'li1-ezj-h126': (
        ('li1-ezj-airline-revenue-mix', 'finance', 'Passenger fares and additional services drive airline revenue',
         'The airline earns passenger revenue from flying and ancillary revenue from additional services. '
         'Both revenue pools increased compared with the same half year. These are distinct from external '
         'easyJet holidays revenue; they are not profit, UK-only activity or an annual forecast.',
         'easyJet airline reporting segment · international operations · six months ended 31 March 2026 and 2025',
         'Printed page 5, Financial Summary; PDF page 20, consolidated income statement',
         (('Passenger revenue H1 FY26', 2361, 'GBP million'),
          ('Passenger revenue H1 FY25', 2156, 'GBP million'),
          ('Airline ancillary revenue H1 FY26', 1075, 'GBP million'),
          ('Airline ancillary revenue H1 FY25', 978, 'GBP million'))),
    ),
}


def identifiers(enterprise):
    return {row[0] for source in ORGANISATION_SOURCES.get(enterprise, ()) for row in ROWS[source]}
