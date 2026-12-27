"""P6 statistical-economic host sections and governed contextual compositions.

SIC describes principal economic activity, not each organisation's operating
role, buying authority or membership of a wider commercial ecosystem. No
enterprise assignment, market share, canonical import or runtime source write.
"""
from decimal import Decimal, InvalidOperation


# UK mosaic retains SIC 2007 for its 2024 GVA basis. Do not silently migrate
# historical measures to SIC 2026. These are related host sections, never
# additive enterprise populations.
_CROSSWALKS = {
    'banking': (
        'Financial services and insurance',
        'UK SIC 2007 section K is the economic host. The retained major-bank overview is a narrower reporting cohort.',
        (
            ('K', 'Financial and insurance activities', 'Principal economic host: financial services, insurance and auxiliaries'),
            ('N', 'Administrative and support service activities', 'Related services: collection agencies and credit bureaus (82.91), not automatically section K'),
        ),
        'Deposit-taking, investment banking, private capital, insurance, asset management, market infrastructure and enabling services are functional roles. They are not a statistical allocation of the same group or the major-bank ratios.',
        'Do not sum company revenue, assets, assets under management, investment flows and sector GVA. Credit information and collections may sit outside K.',
    ),
    'aviation': (
        'Air transport within transport and storage',
        'UK SIC 2007 section H is the broader economic host; H51 is air transport. The overview reports global airline forecasts.',
        (
            ('H', 'Transport and storage', 'Principal host: air transport (51); support activities (52) also serve other transport modes'),
            ('C', 'Manufacturing', 'Related aircraft and engine production and maintenance'),
            ('K', 'Financial and insurance activities', 'Related fleet financing and insurance'),
            ('N', 'Administrative and support service activities', 'Related travel and leasing services'),
        ),
        'Airlines, airports, air navigation, ground services, engineering and financing operate at different layers of the commercial aviation ecosystem.',
        'Transport and storage GVA covers many non-aviation activities. Airport and other support output cannot be isolated from the broad 52 category here, and global airline revenue is not UK GVA.',
    ),
    'central-government': (
        'Public administration and wider public services',
        'UK SIC 2007 section O is the main economic host; public service delivery crosses education (P), health and social work (Q) and other activities.',
        (
            ('O', 'Public administration and defence', 'Principal host, also includes non-central government activity'),
            ('P', 'Education', 'Related delivery activity, includes public and private providers'),
            ('Q', 'Human health and social work', 'Related delivery activity, includes public and private providers'),
        ),
        'Central government is an institutional and budgetary perimeter, not the same as SIC public administration. Departments, delivery bodies, trading funds and regulators differ in responsibilities.',
        'Departmental expenditure limits are neither the GVA of O, P or Q, nor all public spending. The wider sectors include activities beyond central government.',
    ),
    'energy': (
        'Energy, water and waste',
        'UK SIC 2007 sections D and E describe electricity, gas and other utilities; extraction and industrial supply chains sit elsewhere.',
        (
            ('D', 'Electricity, gas, steam and air conditioning supply', 'Principal electricity and gas activity'),
            ('E', 'Water supply, sewerage and waste management', 'Utility and adjacent environmental activities'),
            ('B', 'Mining and quarrying', 'Related resource extraction; this section extends beyond energy'),
            ('C', 'Manufacturing', 'Related equipment and industrial value chains'),
        ),
        'Generation, transmission, distribution, retail, flexibility, system operation and water services explain how energy and utilities work. They are operating roles, not disjoint enterprise totals.',
        'RIIO-3 concerns specified regulated network allowances. It is not GVA, all network expenditure, water activity or all energy supply.',
    ),
    'technology': (
        'Information, communication and wider technology',
        'UK SIC 2007 J is an important host; technology also crosses manufacturing, professional and distribution activities. The published DSIT Digital Sector definition is a different cross-section.',
        (
            ('J', 'Information and communication', 'Principal host for software and digital services; includes telecoms and media'),
            ('C', 'Manufacturing', 'Related computer and electronic products'),
            ('M', 'Professional, scientific and technical activities', 'Related engineering, research and professional services'),
            ('G', 'Wholesale and retail trade', 'Related technology distribution activity'),
        ),
        'Compute, infrastructure, software, platforms, implementation, data and technology services are commercial capability layers and can overlap within a provider.',
        'DSIT Digital Sector includes telecommunications and media. Do not add it to SIC J, the telecom landscape, or provider revenues.',
    ),
    'telecommunications': (
        'Telecommunications within information and communication',
        'UK SIC 2007 J61 is telecommunications, within section J. Connected Nations full-fibre metrics cover a narrower activity and distinct populations.',
        (
            ('J', 'Information and communication', 'Principal host: telecommunications (61); also includes other information, software and media activity'),
            ('C', 'Manufacturing', 'Related network equipment and hardware activity'),
            ('F', 'Construction', 'Related physical infrastructure build activity'),
        ),
        'Networks, wholesale access, retail services, virtual providers, shared wireless infrastructure and specialist connectivity have different economic and ownership models.',
        'Telecommunications is already in the DSIT Digital Sector. Availability, take-up, connections, wholesale and retail revenue are not additive market totals.',
    ),
}


def crosswalk(industry_slug):
    """Explicit contextual host sections, disallowing an enterprise allocation."""
    key = str(industry_slug).rsplit('/', 1)[-1]
    row = _CROSSWALKS.get(key)
    if row is None:
        return None
    title, perimeter, sections, scope, overlap = row
    return {
        'title': title,
        'classification': 'UK SIC 2007 · retained 2024 national-accounts basis',
        'perimeter': perimeter,
        'sections': sections,
        'scope_note': scope,
        'overlap_note': overlap,
    }


def _partition(title, perimeter, period, unit, rows, source, scope_note):
    """Normalise geometry only, retaining original values and denominators."""
    try:
        rows = tuple((label, Decimal(str(value))) for label, value in rows)
        if (len(rows) < 2 or len({label for label, _ in rows}) != len(rows)
                or any(not label or not value.is_finite() or value <= 0
                       for label, value in rows)):
            return None
        total = sum((value for _, value in rows), Decimal(0))
    except (TypeError, ValueError, InvalidOperation):
        return None
    return {
        'title': title, 'perimeter': perimeter, 'period': period, 'unit': unit,
        'total': total,
        'components': tuple({
            'label': label, 'value': value, 'share': value * Decimal(100) / total,
        } for label, value in rows),
        'source': source, 'scope_note': scope_note,
    }


def _source_for_row(row, *, authority='eligible exact public Source revision'):
    return {
        'url': row['url'], 'title': row['source_title'], 'publisher': row['publisher'],
        'revision': row['revision'], 'locator': row['locator'], 'period': row['period'],
        'perimeter': row['perimeter'], 'authority': authority,
    }


def _digital_composition(slug):
    """DSIT subgroup shares are retained source-bound observations.

    This is one published denominator shared by both contextual views, never
    two additive sectors. Require one current exact revision and one complete
    observation; withdrawal or ambiguity hides the entire partition.
    """
    from . import mundara_r2_economics as r2, mundara_twin_evidence as evidence
    from .research_intelligence.source_lifecycle import current_revisions
    from .supabase_identity import public_read

    with public_read():
        current = current_revisions(published=evidence._RELEASE_REVISIONS)
        key = 'r2-dsit-gva'
        doc = r2.DOCUMENTS[key]
        if {digest for url, digest in current if url == doc[1]} != {doc[6]}:
            return None
        rows = evidence._published_source(key, current, r2)
    selected = [row for row in rows if row.get('id') == 'r2-digital-subsectors']
    if len(selected) != 1:
        return None
    row = selected[0]
    expected = (
        'Programming, consultancy and related activities',
        'Telecommunications',
        'Film, TV, video, radio and music',
        'Other Digital Sector subgroups',
    )
    try:
        if (row['revision'] != doc[6]
                or row['perimeter'] != 'DSIT Digital Sector subgroups · UK calendar year 2024 · provisional'
                or len(row['metrics']) != len(expected)):
            return None
        metrics = {m['label']: Decimal(str(m['value'])) for m in row['metrics'] if m['unit'] == '%'}
        if set(metrics) != set(expected) or any(not v.is_finite() or not 0 < v <= 100 for v in metrics.values()):
            return None
        # Published one-decimal shares total 100.1%; retain that rounding.
        if sum(metrics.values()) != Decimal('100.1'):
            return None
        title = ('Where telecommunications fits in the Digital Sector'
                 if slug == 'telecommunications' else 'Composition of the wider Digital Sector')
        return _partition(
            title, row['perimeter'], '2024 · provisional · current-price GVA',
            '% of Digital Sector GVA', tuple((k, metrics[k]) for k in expected),
            _source_for_row(row),
            'Reported shares sum to 100.1% because of rounding; tile geometry alone is normalised. '
            'This is one broader DSIT denominator, including telecoms and media. It is not a split '
            'of Mundara technology providers or of telecommunications activity.',
        )
    except (KeyError, TypeError, ValueError, InvalidOperation):
        return None


def _gva_context(slug):
    """Use the exact existing P5 country presentation pin, not new Source.

    The original bytes were not archived, so the proof explicitly identifies
    the retained presentation fingerprint. The same country rows are already
    published in the UK mosaic. No new monetary estimates are inferred.
    """
    from . import visual_v2, leadership_agenda as agenda

    try:
        data = visual_v2.basis()
        revision = agenda.fingerprint(data)
        if (revision != agenda._pins().get('existing_economy')
                or data['year'] != 2024 or data['classification'] != 'UK SIC 2007'
                or data['country'] != 'GB' or data['valuation'] != 'current basic prices'
                or data['measure'] != 'GVA' or data['denominator_per_thousand'] != 1000):
            return None
        districts = {r['sic']: r for r in data['districts']}
        if len(districts) != len(data['districts']):
            return None
        if slug == 'energy':
            codes = ('D', 'E')
            title = 'UK economic context: energy supply, water and waste'
            perimeter = 'UK SIC 2007 sections D and E; selected section context'
            scope = ('The two domestic section shares are drawn from the UK mosaic. '
                     'This does not include extraction, manufacturing or all energy services.')
        else:
            codes = ('O', 'P', 'Q')
            title = 'UK economic context: public administration and public services'
            perimeter = 'UK SIC 2007 sections O, P and Q; selected section context'
            scope = ('The three domestic section shares include activity outside central government '
                     'and public-sector bodies. They are not departmental expenditure or public budgets.')
        selected = tuple(districts[code] for code in codes)
        if any(r['source_id'] != 'ONS-GDP-2026-09' or type(r['weight_per_thousand']) is not int
               or not 0 < r['weight_per_thousand'] <= 1000 for r in selected):
            return None
        source, = [r for r in data['sources'] if r['id'] == 'ONS-GDP-2026-09']
        proof = {
            'url': source['url'], 'title': source['title'], 'publisher': 'Office for National Statistics',
            'revision': revision, 'locator': source['locator'],
            'period': '2024 UK GVA · current basic prices',
            'perimeter': perimeter, 'authority': 'Retained presentation fingerprint, not original source checksum',
        }
        return _partition(title, perimeter, '2024 · current basic prices', '% of UK GVA',
                          ((r['label'], Decimal(r['weight_per_thousand']) / Decimal(10)) for r in selected),
                          proof, scope + ' Values retain the published rounded shares of all UK GVA; '
                          'area is relative to the selected section sum only. Retained reviewed presentation '
                          'extract; original source bytes not archived.')
    except (KeyError, OSError, TypeError, ValueError, InvalidOperation):
        return None


def composition(industry_slug):
    """Return an eligible contextual partition or no weight; never estimate.

    No complete comparable banking or aviation sub-industry GVA partition is
    admitted yet. The verified candidate SUT workbook remains held because the
    Source owner does not accept query-bearing original locators. Keep the
    unweighted operating map and explain the measurement gap.
    """
    slug = str(industry_slug).rsplit('/', 1)[-1]
    if slug in ('technology', 'telecommunications'):
        return _digital_composition(slug)
    if slug in ('central-government', 'energy'):
        return _gva_context(slug)
    return None
