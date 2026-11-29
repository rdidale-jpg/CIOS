"""Landscape compositions over Lloyds' existing public facts and financial projections."""
from decimal import Decimal
from html import escape
import re

from . import lloyds_assessment, lloyds_financials as finance, intelligence_presentation as presentation
from .research_intelligence import model, source_import
from .lloyds_primary import fact, row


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
    return (finance.chart.bars('Lloyds mortgage share',
                               'Issuer-reported share of total gross lending flow · calendar years',
                               list(zip(('2021', '2022', '2023', '2024', '2025'), values)),
                               target=href(focus='group', detail='sources'), suffix='%')
            + '<p class="lp-basis">New lending flow. Use the period series to compare share, and mortgage lending balances to compare outstanding portfolios.</p>')


def navigation(href, focus, detail):
    links = []
    for destination, selection, label in DESTINATIONS:
        active = ((destination, selection) == (focus, detail)
                  or destination == 'economics' == focus and not selection
                  or selection == 'portfolio' and (
                      focus in {'retail', 'commercial', 'retirement'} or detail.startswith('brand-')))
        current = ' aria-current="page"' if active else ''
        url = escape(href(focus=destination, detail=selection, subject=destination), quote=True)
        links.append(f'<a class="canvas-region" data-canvas-region="landscape" href="{url}"{current}>{escape(label)}</a>')
    return '<nav class="ll-landscape-nav" aria-label="Landscape destinations">' + ''.join(links) + '</nav>'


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
    return identity + portfolio(href, facts, compact=True)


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
    priorities = ''.join(
        f'<li>{copy}</li>' for key in ('LBG-A2030-WALLET', 'LBG-A2030-PLATFORMS', 'LBG-A2030-CIR')
        if (copy := fact(facts, key)))
    return ('<dl class="ll-strategy-identity">' + ''.join(sections) + '</dl>'
            + ('<h2>Choices behind the direction</h2><ul>'+priorities+'</ul>' if priorities else '')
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
            + portfolio(href, facts, customers=True)
            + (f'<p>{insurance}</p>' if insurance else '')
            + mortgage_share(href, facts)
            + (f'<h2>Digital and physical access</h2><p>{distribution}</p>' if distribution else '')
            + reading(href, facts, 'landscape-interpretation',
                      'Customer reach gives Lloyds scale. Share of new mortgage lending fell in 2025 compared with 2024, while remaining above 2023.')
            + '<p class="lp-basis">Comparable peer product-market shares, switching and retention series remain open.</p>')


def position(href, facts, data):
    target = href(focus='group', detail='sources').split('#', 1)[0] + '#financial-evidence'
    return ('<h2>Compare Group scale and earnings on the same dates</h2>'
            + finance.peer_position(data, target) + finance.peer_profit(data, target)
            + reading(href, facts, 'peer',
                      'Lloyds had the larger reported deposit balance in this comparison. Similar half-year pretax profit opens a question about returns, portfolio mix and costs rather than establishing a winner.', data=data)
            + mortgage_share(href, facts)
            + '<h2>Where the comparison changes</h2>'
            + portfolio(href, facts, customers=True)
            + row(href, 'Explore banking competition', (
                '<strong>Explore banking competition</strong>', 'Payments alternatives and the limits of complaint counts'),
                kind='analysis', stream='forces', focus='competition'))
