"""Landscape compositions over Lloyds' existing public facts and financial projections."""
from decimal import Decimal
from html import escape
import re

from . import lloyds_assessment, lloyds_financials as finance, intelligence_presentation as presentation
from .research_intelligence import model, source_import
from .lloyds_primary import fact, row
from .lloyds_twin_visual import ART
from .visual_streams import ASSET_BASE


DESTINATIONS = (
    ('group', '', 'Overview'),
    ('group', 'purpose', 'Purpose & Strategy'),
    ('group', 'portfolio', 'Businesses & Brands'),
    ('group', 'customers', 'Customers & Markets'),
    ('economics', '', 'Financial Performance'),
    ('group', 'position', 'Competitive Position'),
)
IDENTITY = tuple('LBG-LS-' + part for part in ('PURPOSE', 'VISION', 'PILLARS', 'PROMISE'))
PORTFOLIO = (
    ('Retail Banking', 'Households', 'Mortgages, savings, cards and vehicle finance',
     ('BANK', 'BOS', 'MBNA', 'BLACKHORSE', 'LEX', 'TUSKER'), 'retail', ''),
    ('Business & Commercial Banking', 'SMEs and other businesses', 'Credit, deposits and day-to-day banking',
     (), 'commercial', 'business-banking'),
    ('Corporate & Institutional Banking', 'Corporates and institutions', 'Lending, liquidity, trade and payments',
     (), 'commercial', 'institutional-banking'),
    ('Insurance, Pensions & Investments', 'Protection, retirement and wealth customers', 'Protection, retirement savings and advice',
     ('WIDOWS', 'WEALTH'), 'retirement', ''),
    ('Group and central functions', 'Group reporting', 'Central items and shared functions',
     (), 'economics', 'central'),
)
BRANDS = {
    'BANK': 'Lloyds Bank', 'BOS': 'Bank of Scotland', 'MBNA': 'MBNA', 'BLACKHORSE': 'Black Horse',
    'LEX': 'Lex Autolease', 'TUSKER': 'Tusker', 'WIDOWS': 'Scottish Widows', 'WEALTH': 'Lloyds Wealth',
}

BRAND_DRIVERS = {
    'BANK': ('retail', 'Deposits, product mix, repricing and service cost'),
    'BOS': ('retail', 'Customer relationships across personal and business banking'),
    'MBNA': ('retail', 'Credit pricing, acquisition, servicing and losses'),
    'BLACKHORSE': ('retail', 'Dealer distribution, affordability, funding and expected losses'),
    'LEX': ('retail', 'Rentals, funding, depreciation and resale values'),
    'TUSKER': ('retail', 'Employer distribution and vehicle-lease economics'),
    'WIDOWS': ('retirement', 'Administration, policy obligations, distribution and capital'),
    'WEALTH': ('retirement', 'Funded client assets, advice and service costs'),
}


def brand_selector(href, facts, show):
    links = []
    for key, label in BRANDS.items():
        if key == show or not fact(facts, 'LBG-V2-' + key):
            continue
        url = escape(href(focus='group', detail='brand-' + key.lower()), quote=True)
        links.append(f'<a class="canvas-region" data-canvas-region="business" href="{url}">{escape(label)}</a>')
    return ('<nav class="ll-brand-selector" aria-label="Explore brands">'
            + ''.join(links) + '</nav>') if links else ''


def brand(href, facts, key):
    fact_key = 'LBG-V2-' + key
    if not (copy := fact(facts, fact_key)):
        return '<p>The current brand evidence is unavailable.</p>'
    focus, drivers = BRAND_DRIVERS[key]
    return (f'<p class="le-deck">{copy}</p><h2>What shapes the economics</h2><p>{escape(drivers)}.</p>'
            '<p class="lp-basis">These are economic mechanisms. Group reporting does not assign measured profit or a one-to-one segment boundary to this brand.</p>'
            + row(href, 'Explore the related reporting business', (
                '<strong>Explore the related reporting business</strong>', 'Customers, economics and leadership'),
                kind='business', focus=focus, subject=focus)
            + brand_selector(href, facts, key))


MARKETS = ('LBG-LS-MORTGAGE', 'LBG-LS-INSURANCE')


def public_facts(data):
    """Keep withdrawals effective across the maintained page and its retained report."""
    links = {
        'LL-LANDSCAPE-STRATEGY': ('PR-LBG-A2030', IDENTITY),
        'LL-LANDSCAPE-ANNUAL': ('LCE-ANNUAL-OPERATIONS', MARKETS),
    }
    sources = {row['id']: row for row in data['sources']}
    claims = {row['id']: row for row in data['claims']}
    result = {}
    for source_id, (linked_id, keys) in links.items():
        source = sources.get(source_id)
        if not source or source_import.working_restricted(source) or source.get('restrictions'):
            continue
        if source_id == 'LL-LANDSCAPE-ANNUAL':
            report = sources.get('PR-LBG-AR25')
            if not report or source_import.working_restricted(report) or report.get('restrictions'):
                continue
        try:
            source_import.document_use_allowed(source, linked_id=linked_id)
        except (OSError, KeyError, ValueError, PermissionError):
            continue
        for key in keys:
            claim = claims.get(key, {})
            if (claim.get('asset_id') != 'BK-ENT-001' or claim.get('source_ids') != [source_id]
                    or source_import.working_restricted(claim)):
                continue
            try:
                if model.primary_claim_supported(data, claim) and (item := presentation.claim_view(data, claim)):
                    result[key] = item
            except (OSError, KeyError, ValueError):
                continue
    return result


def mortgage_share(href, facts):
    item = facts.get(MARKETS[0])
    if not item or not fact(facts, MARKETS[0]):
        return ''
    cells = item.sources[0].quote.split()
    if len(cells) != 5 or any(not re.fullmatch(r'[0-9]{1,2}\.[0-9]', cell) for cell in cells):
        return ''
    values = [Decimal(cell) for cell in cells]
    axis_limit = max(25, int(max(values)) + 5)
    points = [(40 + 72 * i, 146 - float(value) * 117 / axis_limit)
              for i, value in enumerate(values)]
    trace = ' '.join(f'{x},{y:.1f}' for x, y in points)
    labels = ''.join(f'<circle cx="{x}" cy="{y:.1f}" r="4"/>'
                     f'<text x="{x}" y="{y-12:.1f}" text-anchor="middle">{value}%</text>'
                     f'<text x="{x}" y="165" text-anchor="middle">{year}</text>'
                     for (x, y), value, year in zip(points, values, range(2021, 2026)))
    summary = '; '.join(f'{year}: {value}%' for year, value in zip(range(2021, 2026), values))
    url = escape(href(focus='group', detail='sources'), quote=True)
    return ('<figure class="ll-market-trace"><figcaption><strong>Lloyds mortgage share</strong>'
            '<span>Issuer-reported share of total gross lending flow</span></figcaption>'
            f'<a href="{url}" class="canvas-region" data-canvas-region="financial-chart" '
            f'aria-label="Inspect mortgage share evidence. {summary}">'
            '<svg viewBox="0 0 370 174" aria-hidden="true">'
            f'<path d="M30 24V146H338" class="ll-trace-axis"/><text x="2" y="32">{axis_limit}%</text>'
            '<text x="14" y="148">0%</text>'
            f'<polyline points="{trace}"/>{labels}</svg></a></figure>'
            '<p class="lp-basis">Gross lending flow measures lending during the year. The outstanding book reflects accumulated balances, repayments and other movements.</p>')


def left(href, focus, detail, subject):
    active = next((label for destination, selection, label in DESTINATIONS
                   if (destination, selection) == (focus, detail)), None)
    if active is None:
        if focus == 'economics':
            active = 'Financial Performance'
        elif focus in {'retail', 'commercial', 'retirement'} or detail == 'brands' or detail.startswith('brand-'):
            active = 'Businesses & Brands'
        else:
            active = 'Overview'
    links = []
    for destination, selection, label in DESTINATIONS:
        current = ' aria-current="page"' if label == active else ''
        route = escape(href(focus=destination, detail=selection, subject=subject), quote=True)
        links.append(f'<a href="{route}"{current}>{escape(label)}</a>')
    return ('<aside id="left" data-region="left" class="ll-landscape-left" aria-label="Lloyds Landscape">'
            '<div class="le-sticky"><button type="button" class="le-compact" aria-expanded="true" '
            f'aria-label="Explore Lloyds" aria-describedby="ll-landscape-selected" aria-controls="enterprise-scene">'
            f'Explore Lloyds · {escape(active)} <span aria-hidden="true">−</span></button>'
            f'<span id="ll-landscape-selected" hidden>Current Landscape facet: {escape(active)}</span>'
            '<div id="enterprise-scene"><nav class="ll-landscape-nav" aria-label="Landscape destinations">'
            + ''.join(links) + '</nav></div></div></aside>')


def portfolio(href, facts, *, customers=False, compact=False):
    rows = []
    for name, market, products, brands, focus, detail in PORTFOLIO:
        if customers and focus == 'economics':
            continue
        labels = ' · '.join(BRANDS[key] for key in brands if fact(facts, 'LBG-V2-' + key))
        heading = market if customers else name
        summary = name if customers else market
        rows.append(row(href, f'Explore {heading}', (
            f'<strong>{escape(heading)}</strong><span>{escape(summary)}</span>',
            f'<span>{escape(products)}</span>' + (f'<small>{escape(labels)}</small>' if labels else ''),
        ), kind='business', focus=focus, detail=detail, subject=focus))
    limit = ('<p class="lp-basis">Commercial Banking reports BCB and CIB together. '
             'The brands shown indicate customer propositions and can span reporting businesses.</p>')
    if compact:
        limit = ''
    return '<div class="ll-portfolio">' + ''.join(rows) + '</div>' + limit


def businesses(href, facts, data):
    end = '2026-06-30'
    amounts = {}
    for key, scope in finance.DIVISIONS.items():
        lines = finance.select(data, ('segment_pbt',), end, scope=scope)
        reported = finance.values(lines, monetary_bridge=True, basis=('Underlying segment reporting',))
        if reported:
            amounts[key] = reported[0]
    magnitude = max((abs(value) for value in amounts.values()), default=0)
    branches = []
    for key, name, customer, detail in (
        ('retail', 'Retail', 'Households, deposits and lending', ''),
        ('commercial', 'Commercial Banking', 'Business financing and transaction services', ''),
        ('retirement', 'Insurance, Pensions & Investments', 'Protection, workplace and wealth', ''),
        ('central', 'Other / central', 'Central items and Group reporting', 'central'),
    ):
        mapped = 'economics' if key == 'central' else key
        url = escape(href(focus=mapped, detail=detail, subject=mapped), quote=True)
        bar = ''
        if magnitude and key in amounts and amounts[key] >= 0:
            amount = amounts[key]
            bar = (f'<strong>£{amount:,}m</strong><meter min="0" max="{magnitude}" value="{amount}" '
                   f'aria-label="{escape(name)} underlying pretax profit, million pounds">{amount}</meter>')
        branches.append(f'<a class="canvas-region" data-canvas-region="business" href="{url}">'
                        f'<h3>{escape(name)}</h3><span>{escape(customer)}</span>{bar}</a>')
    reporting = ('<p class="lp-basis">H1 2026 underlying segment pretax profit · common zero-based scale. '
                 'Commercial Banking combines BCB and CIB.</p>') if amounts else ''
    branches = ''.join(branches)
    return ('<section class="ll-business-tree"><h2>How the Group reports its businesses</h2><div>'
            + branches + '</div>' + reporting + '</section>'
            + '<section class="ll-management-scope"><h2>Explore the businesses behind the reporting</h2>'
            + portfolio(href, facts) + '</section>'
            + '<section><h2>Follow a customer brand</h2>' + brand_selector(href, facts, '') + '</section>')


def economic_engine(href, data):
    bridge = finance.comparable_group_change(data)
    if not bridge:
        return ''
    current, change, deltas = bridge
    target = href(focus='economics', detail='income')
    heading = '<h2>What moved statutory profit</h2>'
    lead = (f'<strong>£{current / 1000}bn</strong><span>Group pretax profit · nine months to September 2026</span>')
    movements = finance.chart.bars(
        'Movement by driver', f'Nine months to September · 2026 vs 2025 · £m · total change {change:+,}m',
        [(label, delta) for (_, label), delta in zip(finance.COMPONENTS, deltas)],
        target=target, waterfall=True)
    return '<section class="ll-economic-engine">' + heading + '<div>' + lead + '</div>' + movements + '</section>'


def overview(href, facts, data):
    purpose = fact(facts, IDENTITY[0], lambda _: 'Helping Britain Prosper')
    promise = fact(facts, IDENTITY[3], lambda _: 'A simpler, smarter and more connected customer experience')
    scale = finance.values(finance.select(data, ('pbt',), '2026-09-30'),
                           monetary_bridge=True, basis=('Statutory',))
    scale_text = f'<span><strong>£{scale[0] / 1000}bn</strong> statutory pretax profit · nine months to September 2026</span>' if scale else ''
    identity = ('<div class="ll-landscape-identity"><p class="eyebrow">UK-focused financial services group</p>'
                '<h2>Banking, protection and investment across a customer’s life</h2>'
                + (f'<p><strong>{purpose}</strong> · published corporate purpose</p>' if purpose else '')
                + (f'<p>{promise} · published direction</p>' if promise else '') + scale_text + '</div>')
    image = ('<figure><img src="' + escape(ASSET_BASE + ART, quote=True)
             + '" width="768" height="1152" alt="Illustration of customer and operating spaces in a banking group"></figure>')
    return ('<div class="ll-enterprise-portrait">' + identity + image + '</div>'
            + portfolio(href, facts, compact=True))


def reading(href, facts, identifier, text, *, data=None):
    assessment = lloyds_assessment.load()
    if not assessment:
        return ''
    finding = (assessment.get('landscape') if identifier == 'landscape-interpretation' else
               next((item for item in assessment['findings'] if item['id'] == identifier), None))
    inputs = lloyds_assessment.evidence_inputs(facts, data=data)
    if not finding or any(lloyds_assessment.status(finding, inputs)):
        return ''
    for key in finding['evidence']:
        presentation.note_editorial_sources(inputs[key][0].sources)
    anchor = identifier if identifier == 'landscape-interpretation' else 'finding-' + identifier
    target = href(focus='group', detail='assessment').split('#', 1)[0] + '#' + anchor
    return (f'<a class="canvas-region ll-landscape-reading" data-canvas-region="analysis" href="{escape(target, quote=True)}">'
            f'<strong>What the evidence suggests</strong><span>{escape(text)}</span>'
            '<small>Reasoning, evidence and what could change the view</small></a>')


def purpose(href, facts):
    sections = []
    for key, label in zip(IDENTITY, ('Purpose', 'Vision', 'Strategic pillars', 'Customer promise')):
        if copy := fact(facts, key):
            sections.append(f'<div><dt>{label}</dt><dd>{copy}</dd></div>')
    priorities = []
    for title, key, focus, detail in (
        ('Grow the core', MARKETS[0], 'group', 'customers'),
        ('Innovate to deepen and diversify', 'LBG-A2030-WALLET', 'strategy', 'objective-payments'),
        ('Simplify to outperform', 'LBG-A2030-PLATFORMS', 'strategy', 'objective-renewal'),
    ):
        copy = ('Investigate origination and share in the core mortgage market'
                if key == MARKETS[0] and fact(facts, key) else fact(facts, key))
        if copy:
            priorities.append(row(href, title, (f'<strong>{title}</strong>', copy), kind='strategy',
                                  stream='landscape' if focus == 'group' else 'forces', focus=focus, detail=detail))
    priorities = ''.join(priorities)
    return (('<h2>Follow the strategic choices</h2><div class="ll-strategy-architecture">'+priorities+'</div>' if priorities else '')
            + '<dl class="ll-strategy-identity">' + ''.join(sections) + '</dl>'
            + '<p class="lp-basis">A standalone official mission was not established from the source reviewed.</p>'
            + row(href, 'How management is executing', (
                '<strong>How management is executing</strong>', 'Progress, pressures and trade-offs'),
                kind='timeline', stream='forces', focus='strategy', detail='goals'))


def customers(href, facts):
    group = fact(facts, 'LBG-V2-CUSTOMERS')
    distribution = fact(facts, 'LBG-BRAND26-TIMING')
    insurance = fact(facts, MARKETS[1])
    return ('<h2>Different relationships create different kinds of value</h2>'
            + (f'<p class="le-deck">{group}</p>' if group else '')
            + mortgage_share(href, facts)
            + portfolio(href, facts, customers=True)
            + (f'<p>{insurance}</p>' if insurance else '')
            + (f'<h2>Digital and physical access</h2><p>{distribution}</p>' if distribution else '')
            + reading(href, facts, 'landscape-interpretation',
                      'Customer reach gives Lloyds scale. Share of new mortgage lending fell in 2025 compared with 2024, while remaining above 2023.')
            + '<p class="lp-basis">Comparable peer product-market shares, switching and retention series remain open.</p>')


def position(href, facts, data):
    target = href(focus='group', detail='sources').split('#', 1)[0] + '#financial-evidence'
    return ('<h2>Lloyds and NatWest at Group level</h2>'
            + finance.peer_efficiency(data, target)
            + '<h2>Funding scale and statutory earnings</h2>'
            + finance.peer_position(data, target) + finance.peer_profit(data, target)
            + reading(href, facts, 'peer',
                      'Lloyds had the larger reported deposit balance in this comparison. Similar half-year pretax profit opens a question about returns, portfolio mix and costs rather than establishing a winner.', data=data)
            + mortgage_share(href, facts)
            + '<h2>Where the comparison changes</h2>'
            + portfolio(href, facts, customers=True)
            + row(href, 'Explore banking competition', (
                '<strong>Explore banking competition</strong>', 'Payments alternatives and the limits of complaint counts'),
                kind='analysis', stream='forces', focus='competition'))
