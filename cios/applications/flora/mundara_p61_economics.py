"""P6.1: independently reconciled ONS output-approach economic host weights.

Only minimal selected facts from clean official series are retained. All
required exact pins must be current in the owner's lifecycle; no release
snapshot, network access, automatic admission, residual or imputation.
"""
from decimal import Decimal, InvalidOperation

from . import mundara_p61_economic_evidence as batch

UNIT = 'parts per thousand of UK GDP output weight'
PERIOD = '2024 annual GDP output-approach industry weights · 15 October 2026'
# Explicit disjoint groupings, parent checks and user-facing interpretations.
# D and E are selected complementary sections, not an invented parent.
PARTITIONS = {
    'banking': (
        'Financial and insurance activities', 'UK SIC 2007 section K',
        ('KZZ8', 'KZZ9', 'L4MJ'), (('L4OZ', ('KZZ8', 'KZZ9', 'L4MJ'), Decimal('0.1')),),
        'Financial services, insurance and auxiliaries cover the wider economic host, not banks alone. '
        'The reported component sum is 81.3 versus parent 81.2 due to rounding. '
        'Collections and credit bureaus can sit outside K; no allocation to investment banks or other individual firms.',
    ),
    'aviation': (
        'Where air transport sits in transport and storage', 'UK SIC 2007 section H',
        ('KZX8', 'KZY3', 'KZY4', 'KZY5', 'KZY6'), (('L4ON', ('KZX8', 'KZY3', 'KZY4', 'KZY5', 'KZY6'), Decimal('0')),),
        'Air transport is H51, not the full aviation ecosystem. Warehousing and support activities serve multiple modes; '
        'airports are not separately isolated here. Global airline forecast figures have a different scope.',
    ),
    'central-government': (
        'Public administration and wider public services', 'UK SIC 2007 selected sections O–Q',
        ('L4PC', 'L4PF', 'L4NA', 'L4NB', 'L4NC'),
        (('L4PD', ('L4PC', 'L4PF', 'L4PH'), Decimal('0')),
         ('L4PH', ('L4NA', 'L4NB', 'L4NC'), Decimal('0.1'))),
        'Includes activity beyond central government and public and private delivery. '
        'Reported health and care components sum to 84.3 versus published Q 84.4 (rounding); displayed total 193.6 versus O–Q 193.7. '
        'Economic output weights are not departmental expenditure, public budgets or spending shares.',
    ),
    'energy': (
        'Energy supply, water and waste', 'UK SIC 2007 selected sections D and E',
        ('KZW2', 'KZW3', 'KZW4', 'KZW5', 'KZW7', 'KZW8'),
        (('L4OB', ('KZW2', 'KZW3'), Decimal('0')),
         ('L4OC', ('KZW4', 'KZW5', 'KZW7', 'KZW8'), Decimal('0'))),
        'Selected D and E sections only, each separately reconciled to its official section weight. '
        'There is no claimed published D+E parent. Extraction, manufacturing, fuel retail and other services are outside these sections. '
        'Not RIIO-3 allowances or industry revenues.',
    ),
    'technology': (
        'Where computing sits in information and communication', 'UK SIC 2007 section J',
        ('KZY9', 'KZZ3', 'KZZ5', 'KZZ6', 'KZZ7'), (('L4OT', ('KZY9', 'KZZ3', 'KZZ5', 'KZZ6', 'KZZ7'), Decimal('0')),),
        'Section J includes telecoms and media; technology also spans other sections. '
        'The group is identical to the telecommunications contextual mosaic; do not add the two views, DSIT Digital Sector or provider revenues.',
    ),
    'telecommunications': (
        'Where telecommunications sits in information and communication', 'UK SIC 2007 section J',
        ('KZY9', 'KZZ3', 'KZZ5', 'KZZ6', 'KZZ7'), (('L4OT', ('KZY9', 'KZZ3', 'KZZ5', 'KZZ6', 'KZZ7'), Decimal('0')),),
        'Telecommunications is J61 within J; the same denominator is displayed on the technology overview. '
        'No defensible finer national-accounts J61 split was established. Fibre availability, take-up and provider revenues are not comparable weights.',
    ),
}


def _proof(row, series):
    """Homepage attribution plus exact locator as text, not an unapproved deep link."""
    return {
        'url': row['url'], 'title': row['source_title'], 'publisher': row['publisher'],
        'revision': row['revision'], 'locator': row['locator'], 'period': row['period'],
        'perimeter': row['perimeter'], 'authority': 'Exact eligible original Source revision · SHA-256',
        'original_locator': batch.DOCUMENTS[series][1],
    }


def composition(slug):
    """Read only the owned current state. No caller-selected revision set."""
    from .research_intelligence.source_lifecycle import current_revisions
    from .supabase_identity import public_read
    with public_read():
        current = current_revisions()
    return _composition_from_current(slug, current)


def _composition_from_current(slug, current):
    """Pure reviewed projection; delivery review may supply its candidate set.

    Each parent and child must have one unambiguous current revision. An
    approved original remains necessary even if a number appears elsewhere.
    """
    from . import mundara_twin_evidence as evidence
    from .mundara_p6_taxonomy import _partition
    from .supabase_identity import public_read

    definition = PARTITIONS.get(slug)
    if definition is None:
        return None
    title, perimeter, members, checks, note = definition
    required = tuple(dict.fromkeys((*members, *(p for p, _, _ in checks), 'L4PP')))
    try:
        with public_read():
            values, proofs = {}, {}
            for series in required:
                doc = batch.DOCUMENTS[series]
                if {digest for url, digest in current if url == doc[1]} != {doc[6]}:
                    return None
                rows = evidence._published_source(series, current, batch)
                if len(rows) != 1:
                    return None
                row = rows[0]
                expected = batch.FACTS[series]
                if (row['id'] != 'p61-wgdp-' + series.lower()
                        or row['revision'] != doc[6] or row['period'] != PERIOD
                        or row['perimeter'] != expected['scope'] or row['locator'] != expected['locator']
                        or len(row['metrics']) != 1):
                    return None
                metric = row['metrics'][0]
                weight = Decimal(str(metric['value']))
                if (metric['unit'] != UNIT or metric['label'] != expected['label']
                        or not weight.is_finite() or not 0 < weight <= 1000
                        or weight != Decimal(expected['weight'])):
                    return None
                values[series] = weight
                proofs[series] = _proof(row, series)
        if values['L4PP'] != Decimal('1000.0'):
            return None
        for parent, children, expected_gap in checks:
            if abs(sum(values[key] for key in children) - values[parent]) != expected_gap:
                return None
        model = _partition(title, perimeter, PERIOD, UNIT,
                           ((batch.FACTS[key]['label'], values[key]) for key in members),
                           proofs[checks[0][0] if checks else members[0]],
                           note + ' Values are published GDP output-approach weights, not current-price pounds or market shares. '
                           'Tile geometry and displayed shares use only the sum of the reported components.')
        if model:
            model['sources'] = tuple(proofs[key] for key in required)
            model['focus'] = {'aviation': 'Air transport', 'technology': 'Computer programming and consultancy',
                              'telecommunications': 'Telecommunications'}.get(slug)
            model['basis'] = 'ONS WGDP · 2024'
        return model
    except (KeyError, TypeError, ValueError, InvalidOperation):
        return None
