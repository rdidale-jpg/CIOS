"""Public editorial composition over the existing governed Twin views."""
from decimal import Decimal
from html import escape

TWIN_TABS = {'landscape': 'Overview', 'inside': 'How it works', 'forces': 'What’s changing'}

STYLE = """
.free-surface .hero{min-height:78px;margin-bottom:10px}
.free-surface .public-heading{font-size:clamp(1.8rem,4vw,3rem);margin:.25rem 0}
.free-surface .country-heading{margin-bottom:10px}
.free-surface .public-main{max-width:1150px;margin:auto}
.public-context{border-bottom:1px solid #ccd4c4;margin-bottom:12px}
.public-context summary,.public-subnav a{min-height:44px;padding:10px 12px}
.public-context>summary{display:list-item;cursor:pointer}
.public-context .place-switcher{margin:0 0 12px}
.public-subnav{display:flex;flex-wrap:wrap;gap:4px}
.public-subnav a{display:inline-flex;align-items:center}
.public-main article{margin-bottom:12px;padding:clamp(12px,2.5vw,24px);background:#fffdf6;border:1px solid #d1dbcc;border-radius:6px}
.public-main .model-sequence{list-style:none;padding:0;display:grid;gap:12px;grid-template-columns:repeat(auto-fit,minmax(min(100%,190px),1fr))}
.model-sequence li{padding:12px;border-top:3px solid #82947b;background:#edf1e6}
.model-sequence p{margin:.4rem 0 0}
.free-surface .planned-index{margin-top:16px}
.free-surface .planned-index>summary{padding:12px 0}
@media(max-width:900px){.free-surface .hero{min-height:66px}.free-surface .brand-strap{display:none}}
"""


def operating_sequence(title, steps):
    items = ''.join(
        f'<li><strong>{escape(label)}</strong><p>{escape(description)}</p></li>'
        for label, description in steps
    )
    return f'<article><h2>{escape(title)}</h2><ol class="model-sequence">{items}</ol></article>'


BANKING = (
    ('Retail and mutuals', 'Deposits fund mortgages and other lending. Pricing and the mix of instant-access and fixed deposits shape margin.'),
    ('Commercial and specialist lenders', 'Working-capital, property and specialist lending depend on underwriting and borrower cash flow. Originate-to-hold and distributed funding expose lenders differently.'),
    ('Diversified groups', 'Payments, fees and wealth can contribute alongside interest income. Compare divisions on their disclosed reporting basis.'),
)
BANKING_INSIDE = (
    ('Fund the balance sheet', 'Customer deposits and wholesale funding support lending and liquidity. Price, maturity and retention all matter.'),
    ('Decide and price', 'Assess affordability and credit risk. Tie the margin on each exposure to funding, expected losses and capital.'),
    ('Service and settle', 'Payments, fraud controls and settlement depend on reliable connections, service ownership and recovery.'),
    ('Reinvest or distribute', 'Earnings, impairments and regulatory capital shape how much capacity can be redeployed.'),
)
AVIATION = (
    ('Network and airport capacity', 'Slots, fleet time, crew and turnaround determine the seats offered. A schedule ties those choices together.'),
    ('Utilisation and yield', 'Filling more seats helps spread costs. Fare and ancillary revenue per passenger also matter, so higher load alone need not improve returns.'),
    ('Business model', 'Point-to-point carriers and connecting network carriers make different trade-offs in airport mix, connectivity and disruption recovery.'),
    ('Cost and cash', 'Fuel, maintenance, labour and aircraft financing can offset demand growth. Compare carrier profitability on a matched period and accounting basis.'),
)
AVIATION_INSIDE = (
    ('Plan', 'Match demand and slots to aircraft, crew and maintenance capacity. Airport and ground partners set hard turnaround limits.'),
    ('Sell', 'Price seats and ancillaries across direct and partner channels. Conversion, yield and the cost to acquire vary by channel.'),
    ('Operate', 'Coordinate aircraft rotation, ground handling, air traffic and engineering. Delays can propagate across a rotation.'),
    ('Recover', 'Rebook or refund where required. Measure recovery time and repeat contacts alongside service cost.'),
)
GOVERNMENT = (
    ('Set outcomes', 'Ministers and departments set policy outcomes and the rules by which schemes operate.'),
    ('Allocate and assure', 'Spending limits constrain departmental budgets. Ringfences, cash and capital allocations differ in what they can fund.'),
    ('Deliver through named bodies', 'Agencies and arm’s-length bodies carry different statutory and delivery responsibilities. For Defra, compare RPA scheme delivery with Environment Agency flood outcomes.'),
    ('Track outcomes', 'In-year expenditure, delivery throughput and outcomes answer different questions. Published results can guide investigation of the responsible service.'),
)
DEFRA = (
    ('Design and fund the scheme', 'Defra sets policy and approved funding. Scheme rules constrain eligibility and decision rights.'),
    ('Assess and pay', 'Rural Payments Agency runs application, eligibility and payment workflows. Changes to rules or messages can change demand for support.'),
    ('Monitor outcomes and exceptions', 'Validate cases, payment timing and appeals on the same scheme basis. Other delivery bodies publish separate measures.'),
)


def _matched_metrics(entity, finding, labels):
    from .mundara_twin_evidence import published_evidence

    for row in published_evidence(entity, include_r2=False):
        if row['id'] != finding:
            continue
        values = {item['label']: item for item in row['metrics']}
        if all(label in values for label in labels):
            return row, [values[label] for label in labels]
    return None, []


def economics(entity):
    """Compare matched metrics only when the original revision is eligible."""
    from .mundara_twin_analysis import Measure, comparison

    labels = {
        'lloyds': ('Operating costs 2025', 'Net income 2025', 'Operating costs 2026', 'Net income 2026'),
        'easyjet': ('Headline EBIT H1 FY25', 'Revenue H1 FY25', 'Headline EBIT H1 FY26', 'Revenue H1 FY26'),
    }[entity]
    row, items = _matched_metrics(entity, {'lloyds': 'ie1-bank-cost', 'easyjet': 'ie1-air-holidays'}[entity], labels)
    if not row or any(item['unit'] != 'GBP million' for item in items):
        return ''
    a, b, c, d = [Decimal(str(item['value'])) for item in items]
    if min(b, d) <= 0:
        return ''
    first, later = a / b * 100, c / d * 100
    title, basis, interpretation = {
        'lloyds': ('Income grew faster than operating costs',
                   'Operating costs divided by Group net income, calculated from underlying results for comparable nine-month periods to 30 September.',
                   'Income growth can lower this ratio even when costs rise. The reported figures do not isolate savings from technology or transformation.'),
        'easyjet': ('Holidays earned a higher headline margin',
                    'Headline EBIT divided by revenue, calculated for the Holidays business in matched first-half periods. Airline unit economics use a different perimeter.',
                    'Holidays revenue and headline EBIT rose together. Check selling price, volume and direct costs before attributing the margin change to one cause.'),
    }[entity]
    change = later - first
    if (entity == 'lloyds' and (change >= 0 or d <= b)) or (entity == 'easyjet' and change <= 0):
        title = 'Group operating costs relative to income' if entity == 'lloyds' else 'Holidays headline operating margin'
    if entity == 'easyjet' and not (c > a and d > b):
        interpretation = 'Check selling price, volume and direct costs before attributing the reported margin change to one cause.'
    from .mundara_human_understanding import currency_ratio_reading
    meaning = currency_ratio_reading(entity, first, later)
    bars = comparison(title, [Measure('2025', first, f'{first:.1f}%'), Measure('2026', later, f'{later:.1f}%')], basis, '')
    return (
        '<article aria-label="Financial comparison">' + bars
        + f'<p><strong>Calculation.</strong> The ratio changed by {change:+.1f} percentage points.</p>'
        + f'<p class="p8-hu-reading">{escape(meaning)}</p><p>{escape(interpretation)}</p><details><summary>Inputs, source and reporting basis</summary>'
        + '<ul>' + ''.join(f'<li>{escape(i["label"])} · £{i["value"]:,}m</li>' for i in items) + '</ul>'
        + f'<p>{escape(row["perimeter"])} · {escape(row["period"])} · {escape(row["date"])}</p>'
        + f'<a href="{escape(row["url"], quote=True)}">{escape(row["source_title"])}</a>'
        + f'<p>{escape(row["locator"])} · <code>{escape(row["revision"])}</code></p></details></article>'
    )


def opening(path, view):
    slug = path.rsplit('/', 1)[-1]
    if view == 'landscape' and slug in {'lloyds', 'easyjet'}:
        return economics(slug)
    if slug == 'banking' and view in {'landscape', 'inside'}:
        return operating_sequence(
            'Different banking models' if view == 'landscape' else 'How banks turn funding into returns',
            BANKING if view == 'landscape' else BANKING_INSIDE)
    if slug == 'aviation' and view == 'inside':
        return operating_sequence('How airlines turn scheduled capacity into delivered journeys', AVIATION_INSIDE)
    if slug == 'aviation' and view == 'landscape':
        return operating_sequence('What makes a route profitable?', AVIATION)
    if slug in {'central-government', 'defra'} and view == 'inside':
        return operating_sequence('From policy to public outcomes', GOVERNMENT if slug == 'central-government' else DEFRA)
    return ''
