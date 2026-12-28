"""Executive overview composition, not an intelligence authority.

Headlines depend on eligible, unambiguous observations at their exact scope.
No country/sector totals are inferred from enterprise financial statements.
"""
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from html import escape as e
import re


@dataclass(frozen=True)
class Overview:
    headline: str
    copy: str
    stats: tuple = ()
    scope: str = ''
    proof: str = ''
    chart: str = ''
    comparisons: tuple = ()


def _metric(row, label, unit):
    matches = [m for m in row['metrics'] if m['label'] == label and m['unit'] == unit]
    if len(matches) != 1:
        raise ValueError('ambiguous or missing metric')
    value = Decimal(str(matches[0]['value']))
    if not value.is_finite() or value < 0:
        raise ValueError('invalid overview metric')
    return value


def _row(rows, identifier):
    matches = [r for r in rows if r['id'] == identifier]
    if len(matches) != 1:
        raise ValueError('ambiguous or missing observation')
    return matches[0]


def _proof(row):
    return (f'<p><a href="{e(row["url"], quote=True)}">{e(row["source_title"])}</a> · '
            f'{e(row["publisher"])} · {e(row["date"])}<br>{e(row["locator"])}<br>'
            f'{e(row["perimeter"])} · {e(row["period"])}<br>'
            f'Observation <code>{e(row["id"])}</code> · Reviewed revision <code>{e(row["revision"])}</code></p>')


def _format(value, unit):
    value = format(value, 'f')
    if unit == '%':
        return value + '%'
    if unit == 'GBP billion':
        return '£' + value + 'bn'
    if unit == 'million':
        return value + 'm'
    return value


def _bars(title, scope, rows, unit):
    """Only explicitly matched observations or disjoint components, never mixed units."""
    maximum = max((value for _, value in rows), default=Decimal(0))
    if maximum <= 0:
        return ''
    lines = ''.join(
        f'<div class="p57-chart-row"><span>{e(label)}</span>'
        f'<span class="p57-track" aria-hidden="true"><i style="width:{value/maximum*100:.5f}%"></i></span>'
        f'<strong>{e(_format(value,unit))}</strong></div>' for label,value in rows
    )
    return (f'<section class="p57-comparison"><h2>{e(title)}</h2>'
            f'<p class="p54-note">{e(scope)} · zero-based comparison, not an estimate.</p>{lines}</section>')


def strip(item):
    if not item.stats:
        return ('<section class="p57-executive" aria-label="Defining statistics">'
                '<p class="p51-gap">The selected evidence is currently unavailable or awaiting a scope review. '
                'The operating model remains available below.</p></section>')
    from .mundara_p6_experience import metric_explainer
    cells = ''.join(f'<div><strong>{e(value)}</strong><p>{e(label)}</p><small>{e(period)}</small>'
                    + metric_explainer(label,value,scope=item.scope,period=period,comparison=dict(item.comparisons).get(label,'')) + '</div>' for value,label,period in item.stats)
    return ('<section class="p57-executive" aria-label="Defining statistics">'
            f'<div class="p51-measures p51-triple">{cells}</div>'
            f'<p class="p57-scope">{e(item.scope)}</p>'
            f'<details class="p57-proof"><summary>Sources, periods and reporting basis</summary>{item.proof}</details></section>')


def _industry_record(industry, rows):
    """Explicit scoped recipes over projected facts; fail closed on absent inputs."""
    try:
        if industry == 'banking':
            r = _row(rows, 'p57-banking-resilience')
            cet1 = _metric(r, 'Q3 2026 CET1', '%')
            lcr = _metric(r, 'September 2026 liquidity coverage, three-month moving average', '%')
            previous = _metric(r, 'Q2 2026 underlying RoTE', '%')
            current = _metric(r, 'Q3 2026 underlying RoTE', '%')
            from .mundara_human_understanding import percentage_point_reading
            title = 'Major banks remain resilient. Returns eased.' if current < previous else 'Major-bank capital, liquidity and returns'
            return Overview(title, 'Capital and liquidity protect continuity; returns measure how effectively equity is employed.',
                ((_format(cet1,'%'),'CET1 capital ratio','Q3 2026'), (_format(lcr,'%'),'Liquidity coverage','September 2026 · 3-month average'),
                 (_format(current,'%'),'Underlying return on tangible equity','Q3 2026')),
                'Bank of England major UK bank cohort, including overseas businesses. Not all UK banks or domestic banking alone.',
                _proof(r), _bars('Returns on tangible equity', 'Same major-bank cohort · quarterly underlying return on tangible equity (RoTE). '+percentage_point_reading(previous,current)+' This measures reported profitability, not the cause of the change',
                                  (('Q2 2026',previous),('Q3 2026',current)), '%'),
                (('Underlying return on tangible equity', f'Q2 2026: {_format(previous,"%")} on the same reported cohort basis.'),))
        if industry == 'central-government':
            r = _row(rows, 'p57-departmental-del')
            prior = _metric(r, '2024–25 total DEL', 'GBP billion')
            current = _metric(r, '2025–26 total DEL', 'GBP billion')
            growth = _metric(r, '2025–26 nominal DEL growth', '%')
            health = _metric(r, 'Health nominal DEL increase', 'GBP billion')
            if current <= prior or growth <= 0 or health <= 0:
                raise ValueError('unrecognised reporting direction')
            return Overview('Departmental spending rises. Health leads.',
                'Health recorded the largest increase in departmental spending in cash terms; the mix of commitments matters more than a single total.',
                ((_format(current,'GBP billion'),'Total departmental expenditure limits (DEL)','2025–26 nominal outturn'),
                 ('+'+_format(growth,'%'),'Annual DEL growth','2025–26 vs 2024–25, nominal'),
                 ('+'+_format(health,'GBP billion'),'Health DEL increase','2025–26 vs 2024–25, nominal')),
                'Central government budgetary basis: resource and capital DEL, including support to other public bodies; excludes AME.',
                _proof(r), _bars('Departmental expenditure limits', 'HM Treasury · comparable financial-year nominal outturn',
                                  (('2024–25',prior),('2025–26',current)), 'GBP billion'))
        if industry == 'telecommunications':
            r = _row(rows, 'p57-fibre')
            available = _metric(r, 'July 2026 residential premises with full-fibre availability', '%')
            uptake = _metric(r, 'July 2026 all premises with access taking a full-fibre service', '%')
            prior = _metric(r, 'July 2025 full-fibre connections', 'million')
            current = _metric(r, 'July 2026 full-fibre connections', 'million')
            if available > 100 or uptake > 100:
                raise ValueError('invalid share')
            title = 'Fibre is widespread. Take-up is the test.' if available >= 80 and current > prior else 'Fibre availability and active connections'
            return Overview(title, 'Network reach is not revenue: active connections are a separate measure of adoption.',
                ((_format(available,'%'),'Homes with full-fibre availability','July 2026 · residential premises'),
                 (_format(uptake,'%'),'Take-up where fibre is available','July 2026 · all eligible premises'),
                 (_format(current,'million'),'Active full-fibre connections','July 2026 · UK')),
                'UK fixed full-fibre only. The first percentage covers homes; the second covers residential and business premises with access. Not a common denominator or total telecom market.',
                _proof(r), _bars('Full-fibre connections grew', 'Ofcom UK provider data · matched July observations',
                                 (('2025',prior),('2026',current)), 'million'))
        if industry == 'technology':
            r = _row(rows, 'r2-digital-output')
            growth = _row(rows, 'r2-digital-real-growth')
            if r['revision'] != growth['revision']:
                raise ValueError('different statistical vintage')
            output = _metric(r, '2024 provisional GVA', 'GBP billion')
            digital = _metric(growth, 'Digital Sector', '%')
            uk = _metric(growth, 'UK all industries', '%')
            title = 'Digital output outpaces the wider economy.' if digital > uk else 'Digital output in the wider economy'
            return Overview(title, 'Growth describes output volume; its concentration and translation into provider revenue require separate evidence.',
                ((_format(output,'GBP billion'),'Digital Sector GVA','2024 · current prices, provisional'),
                 ('+'+_format(digital,'%'),'Real Digital Sector GVA growth','2023–24 · provisional'),
                 ('+'+_format(uk,'%'),'Real UK all-industry GVA growth','2023–24 · same statistical vintage')),
                'DSIT UK Digital Sector includes telecoms and media, and overlaps the wider economy. Not the sum of Groe technology districts or corporate revenues.',
                _proof(r)+_proof(growth), _bars('Real value-added growth', 'DSIT · same 2023–24 statistical vintage; all-industry figure includes digital',
                                                (('Digital Sector',digital),('UK all industries',uk)), '%'))
    except (KeyError, TypeError, ValueError, InvalidOperation):
        pass
    return Overview({
        'banking':'How the banking system works', 'central-government':'How departmental spending supports delivery',
        'telecommunications':'How connectivity creates value', 'technology':'How technology creates value',
    }[industry], 'Explore the operating roles and currently eligible intelligence.')


def industry(industry):
    from .supabase_identity import public_read
    from .mundara_twin_evidence import industry_overview_evidence, published_evidence
    if industry == 'energy':
        from .mundara_investment import investment, DOCUMENTS
        with public_read():
            _, policy = investment(public=True)
        if policy:
            electric, gas_tx, gas_dist, total = (Decimal(v)/1000 for v in policy)
            if electric + gas_tx + gas_dist == total and min(electric,gas_tx,gas_dist)>0:
                gas = gas_tx + gas_dist
                doc = DOCUMENTS['nrg-ofgem-riio3-transcript']
                proof = (f'<p><a href="https://www.ofgem.gov.uk/">Ofgem · {e(doc["title"])}</a>'
                         f' · {e(doc["publication_date"])} · {e(doc["locator"])}<br>{e(doc["reporting_period"])}'
                         f'<br>Reviewed revision <code>{e(doc["revision"])}</code>. Gas subtotal = gas transmission + gas distribution.</p>')
                return Overview('Gas leads RIIO-3 network funding.' if gas > electric else 'Upfront network funding across electricity and gas',
                    'The current regulatory period funds both electricity and gas networks; the allowances are not industry revenue or actual investment.',
                    ((_format(total,'GBP billion'),'Total upfront RIIO-3 funding','GB · April 2026–March 2031'),
                     (_format(electric,'GBP billion'),'Electricity transmission','Same determination'),
                     (_format(gas,'GBP billion'),'Gas transmission + distribution','Calculated from two separate allowances')),
                    'Ofgem RIIO-3 final determination upfront funding only. Not all UK energy activity, realised capital expenditure or supplier spend.',
                    proof, _bars('Where upfront network funding goes', 'Ofgem · non-overlapping regulated network components',
                                  (('Electricity transmission',electric),('Gas transmission',gas_tx),('Gas distribution',gas_dist)), 'GBP billion'))
        return Overview('How energy networks are funded','Explore the operating roles and currently eligible intelligence.')
    with public_read():
        rows = (published_evidence('uk-digital-sector', include_r2=True) if industry == 'technology'
                else industry_overview_evidence(industry))
    return _industry_record(industry, rows)


def aviation(facts):
    """The existing verified IATA forecast, with explicit forecast fallback."""
    if len(facts) == 1:
        item = facts[0]
        match = re.search(r'USD([0-9.]+)trn, net profit USD([0-9.]+)bn and ([0-9.]+)% net margin', item.text)
        basis = (item.text + ' ' + getattr(item,'period','')).lower()
        if match and 'forecast' in basis and 'global' in basis and ('not actuals' in basis or 'not actual results' in basis):
            revenue, profit, margin = match.groups()
            return Overview('High revenue. Thin margins.' if Decimal(margin) == Decimal('2.0') else 'Global airline revenue and net margin',
                'The route economics depend on yield, utilisation and operating cost.',
                (('$'+revenue+'tn','Revenue','2026 global forecast'),('$'+profit+'bn','Net profit','2026 global forecast'),(margin+'%','Net margin','2026 global forecast')),
                'IATA June 2026 forecast, not actual results. Global airlines; UK airport traffic is a separate population.')
    return Overview('How airline economics work','The route economics depend on yield, utilisation and operating cost.')


def country(data, reviewed, fiscal):
    """Keep the existing national-accounts pin and source-owned fiscal snapshot."""
    if not reviewed:
        return Overview('National accounts temporarily unavailable','The underlying data revision needs review.')
    growth = data['growth']
    cards = [(data['display_total'],'UK gross value added',f'{data["year"]} · current basic prices'),
             (f'{growth["value_pct"]:+.1f}%','Real GDP growth',f'{growth["period"]} vs {growth["comparison"]}')]
    title = 'Output grew. Borrowing persists.' if growth['value_pct']>0 and 'deficit' in fiscal and fiscal['deficit'][0][-1]>0 else 'UK output and public finances'
    if 'deficit' in fiscal:
        vals,src = fiscal['deficit']
        cards.append((f'£{vals[-1]:,.1f}bn','Public sector net borrowing','2025 calendar year · current prices'))
    return Overview(title,
        'Output growth and the fiscal position offer different readings of economic capacity. The periods and measures are not interchangeable.',
        tuple(cards), 'Retained 2024 UK GVA, latest eligible three-month GDP growth and separately reported ONS calendar-year borrowing; no ratio or sum across these measures.')
