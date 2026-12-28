"""P6 public reading composition: economic structure is not an operating map.

No evidence is admitted here. Areas and numbers are rendered only from the
source-owned composition model; editorial role explanations are qualitative.
"""
from decimal import Decimal, InvalidOperation
from html import escape as e
import re

# Exact metric labels are interpreted only when their underlying eligible
# observations are present. These are economic meanings, not predictions.
METRIC_EXPLAINERS = {
    'UK gross value added': 'Value created in the UK: what producers earn after paying for the goods and services they use. This is not GDP at market prices.',
    'Real GDP growth': 'How much more or less the economy produces, after removing price changes.',
    'Public sector net borrowing': 'How much extra funding the public sector needed because spending exceeded income during the period, not its total debt.',
    'CET1 capital ratio': 'Ability to absorb losses: the financial cushion from common equity, measured against assets and exposures adjusted for risk.',
    'Liquidity coverage': 'Ability to meet short-term cash needs: qualifying assets that can be turned into cash compared with expected net outflows in a stress scenario.',
    'Underlying return on tangible equity': 'Profitability for shareholders: how effectively the banks generate underlying profit using shareholders’ capital, excluding intangible assets such as goodwill.',
    'Total departmental expenditure limits (DEL)': 'The controlled budgets for running departments and investing in public services. These do not include all government spending.',
    'Annual DEL growth': 'How much more or less departments spent in cash terms, before allowing for inflation.',
    'Health DEL increase': 'The extra cash spent from health departmental budgets, not a measure of better health outcomes.',
    'Homes with full-fibre availability': 'How many homes can get full-fibre broadband, whether or not they have chosen to subscribe.',
    'Take-up where fibre is available': 'Of homes and businesses that can get full fibre, the share actually using it.',
    'Active full-fibre connections': 'The number of live full-fibre services, not the number of premises the network could reach.',
    'Digital Sector GVA': 'Value created by the defined Digital Sector after its purchases from other businesses; includes overlapping telecoms and media activity.',
    'Real Digital Sector GVA growth': 'How much digital-sector output grew after allowing for price changes, not growth in company sales.',
    'Real UK all-industry GVA growth': 'How much output grew across the whole economy, including digital, after allowing for price changes.',
    'Total upfront RIIO-3 funding': 'Funding allowed by the regulator for energy networks. It is not money already spent or contracts awarded.',
    'Electricity transmission': 'Funding allowed to maintain and develop the high-voltage electricity network under this price control.',
    'Gas transmission + distribution': 'Funding allowed for the high-pressure and local gas networks, not the whole gas industry or money already spent.',
    'Revenue': 'Income reported before expenses, within the stated reporting scope.',
    'Net profit': 'Earnings left after expenses on the stated reporting basis.',
    'Net margin': 'The share of revenue left as net profit after expenses.',
    'peer_income': 'Reported income before costs and other deductions, within the stated banking group.',
    'pbt': 'Earnings left before tax, not cash available to spend or capital held against losses.',
    'peer_cet1': 'Financial cushion to absorb losses, measured against assets and exposures adjusted for risk.',
    'pretax': 'Earnings left before tax, on the stated reporting basis.',
    'member_shares': 'Money supplied by the mutual’s members in the reported member-share balance, not shareholders’ equity.',
    'net_interest_income': 'What the business earns in interest after deducting the interest it pays.',
    'cet1_ratio': 'Financial cushion to absorb losses, measured against assets and exposures adjusted for risk.',
    'underlying_profit_before_tax': 'Profit before tax after the company’s reported adjustments, not necessarily statutory profit.',
    'statutory_profit_before_tax': 'Profit before tax under the applicable accounting rules, including applicable accounting adjustments.',
    'total_income': 'Income before costs and other deductions, not the profit left over.',
    'operating_profit': 'Earnings from operating the business, before other adjustments on the reported basis.',
    'net_income': 'Income on the stated reporting definition; do not assume it is sales or profit.',
    'gross_loans': 'The amount owed on loans at the reporting date, not new loans made during the period.',
    'customer_deposits': 'Money customers held with the business at the reporting date, not sales during the period.',
    'return_on_tangible_equity': 'How effectively the business generates returns using shareholders’ capital excluding intangible assets.',
}


def metric_explainer(label, displayed_value=None, *, scope='', period='', comparison=''):
    """Plain-English reading of an actually displayed, eligible measure."""
    definition = METRIC_EXPLAINERS.get(label)
    if not definition:
        return ''
    # Currency and forecast qualifiers are asserted only for the explicitly
    # scoped global airline forecast, never inferred from the generic label.
    airline_forecast = 'global airline' in scope.lower() and 'forecast' in (scope+' '+period).lower()
    if airline_forecast:
        if label == 'Revenue':
            definition = 'Forecast income for airlines worldwide before expenses, not actual UK airline sales.'
        elif label == 'Net profit':
            definition = 'Forecast earnings left after expenses across airlines worldwide, not actual results.'
        elif label == 'Net margin':
            definition = 'Forecast share of global airline revenue left after expenses.'
    if isinstance(displayed_value,str) and re.fullmatch(r'[+-]?\d+(?:\.\d+)?%', displayed_value):
        percent=Decimal(displayed_value[:-1])
        if label == 'Net margin' and airline_forecast and Decimal(0) <= percent <= Decimal(100):
            definition=f'About ${percent:.2f} of forecast net profit per $100 of revenue.'
        elif label in {'CET1 capital ratio','peer_cet1','cet1_ratio'} and Decimal(0) <= percent <= Decimal(100):
            definition=f'Ability to absorb losses: about £{percent:.2f} of common equity capital per £100 of exposures adjusted for risk, not gross assets.'
        elif label == 'Liquidity coverage' and percent >= 0:
            definition=f'Ability to meet short-term cash needs: £{format(percent,"f")} of qualifying liquid assets per £100 of expected net cash outflows in a stress scenario.'
        elif label == 'Real GDP growth':
            definition=('Output volume expanded' if percent>0 else 'Output volume contracted' if percent<0 else 'Output volume was unchanged')+' over the stated comparison, after removing price effects.'
    return f'<p class="p6-metric-reading">{e(definition)}'+(f'<br>{e(comparison)}' if comparison else '')+'</p>'


# Artwork already used by the approved national and industry landscapes.
# Do not assign an illustration to an unrelated official component.
COMPONENT_ART = {
    'Financial services': 'p55-role-banking-0',
    'Financial service activities': 'p55-role-banking-0',
    'Air transport': 'aviation-landscape',
    'Electricity': 'p55-role-energy-0',
    'Public administration and defence': 'warm-government',
    'Public administration': 'warm-government',
    'Health & social care': 'p55-gva-Q',
    'Energy supply': 'energy',
    'Electricity and gas supply': 'energy',
    'Electricity generation and networks': 'p55-role-energy-0',
    'Gas, steam and air conditioning': 'p55-role-energy-1',
    'Residential care': 'p74-residential-care',
    'Social work without accommodation': 'p74-social-work',
    'Human health and social work': 'p55-gva-Q',
    'Programming, consultancy and related activities': 'p55-role-technology-2',
    'Education': 'p55-gva-P',
    'Human health': 'p55-gva-Q',
    'Residential care and social work': 'p55-gva-Q',
    'Telecommunications': 'warm-telecom',
    'Computer programming and consultancy': 'p55-role-technology-2',
    'Electricity transmission': 'p55-role-energy-1',
    'Gas transmission': 'p55-role-energy-1',
    'Gas distribution': 'p55-role-energy-1',
    # P7.4: original interpretive scenes for the expanded exact P6.1 labels.
    'Insurance and pensions': 'p74-insurance-pensions',
    'Financial and insurance auxiliaries': 'p74-financial-auxiliaries',
    'Land transport and pipelines': 'p74-land-transport',
    'Water transport': 'p74-water-transport',
    'Warehousing and transport support': 'p74-warehousing-support',
    'Postal and courier activities': 'p74-postal-courier',
    'Water supply': 'p74-water-supply',
    'Sewerage': 'p74-sewerage',
    'Waste and materials recovery': 'p74-waste-recovery',
    'Remediation and other waste services': 'p74-remediation',
    'Publishing': 'p74-publishing',
    'Film, TV and broadcasting': 'p74-broadcasting',
    'Information services': 'p74-information-services',
    'Film, TV, video, radio and music': 'p74-broadcasting',
    'Other Digital Sector subgroups': 'p74-other-digital',
    'Water & waste': 'p74-water-supply',
}
COLORS = ('#355d4a','#436b58','#577359','#3f6671','#7b694c','#526e79','#677e65')


def _component_rows(model):
    """Presentation-side guard: only a reconciled positive non-overlap model
    with the source-selected common denominator reaches the area renderer."""
    if not model or not model.get('components') or len(model['components']) < 2:
        return ()
    try:
        total = Decimal(model['total'])
        if not total.is_finite() or total <= 0:
            return ()
        source = model['source']
        if not all(source.get(key) for key in ('url','title','publisher','revision','locator','period','perimeter')):
            return ()
        rows = []
        for component in model['components']:
            label = component['label']
            value = Decimal(component['value'])
            share = Decimal(component['share'])
            if not label or not value.is_finite() or not share.is_finite() or value <= 0:
                return ()
            # Shares may be displayed rounded by the upstream source. Geometry
            # always uses exact admitted values and exact denominator.
            if abs(share - value / total * 100) > Decimal('0.05'):
                return ()
            rows.append((label, value, share))
        if len({row[0] for row in rows}) != len(rows) or sum(row[1] for row in rows) != total:
            return ()
        return tuple(sorted(rows, key=lambda row: row[1], reverse=True))
    except (KeyError, TypeError, InvalidOperation, ValueError, ZeroDivisionError):
        return ()


def rectangles(rows, x=Decimal(0), y=Decimal(0), w=Decimal(100), h=Decimal(100)):
    """Balanced binary partition; areas represent exact positive values."""
    if len(rows) == 1:
        return ((rows[0], x, y, w, h),)
    if not rows:
        return ()
    total = sum(row[1] for row in rows)
    cut = min(range(1, len(rows)), key=lambda i: abs(sum(row[1] for row in rows[:i]) - total/2))
    fraction = sum(row[1] for row in rows[:cut])/total
    if w * Decimal('1.9') >= h:
        return rectangles(rows[:cut],x,y,w*fraction,h) + rectangles(rows[cut:],x+w*fraction,y,w*(1-fraction),h)
    return rectangles(rows[:cut],x,y,w,h*fraction) + rectangles(rows[cut:],x,y+h*fraction,w,h*(1-fraction))


def _value(value, unit):
    if unit.startswith('% of '):
        return f'{value:.1f}% {unit[2:]}'
    if unit == 'parts per thousand of UK GDP output weight':
        return f'{value:.1f}‰ UK weight'
    if unit == 'GBP million':
        return f'£{value:,.0f}m'
    if unit == 'GBP billion':
        return f'£{value:,.1f}bn'
    return f'{value:,} {unit}'


def component_mosaic(model):
    rows = _component_rows(model)
    if not rows:
        return ''
    tiles, legend = [], []
    for index, (row,x,y,w,h) in enumerate(rectangles(rows)):
        label,value,share = row
        color = COLORS[index % len(COLORS)]
        scene = COMPONENT_ART.get(label)
        picture = (f'<img src="/mundara/art/{e(scene,quote=True)}" loading="lazy" decoding="async" alt="">' if scene else '')
        # Tiny rectangles preserve their actual area; all labels and numbers
        # remain available in the plain, readable key immediately below.
        tiny = ' p6-tiny' if w < 18 or h < 23 else ''
        focus_class = ' p61-focus' if label == model.get('focus') else ''
        label_value = f'{value:.1f}%' if model['unit'].startswith('% of ') else f'{share:.1f}%'
        tiles.append(
            f'<div class="p6-component-tile{tiny}{focus_class}" data-component="{e(label,quote=True)}" '
            f'data-value="{value}" data-share="{share}" title="{e(label,quote=True)} · {e(_value(value,model["unit"]),quote=True)}" '
            f'style="left:{x:.8f}%;top:{y:.8f}%;width:{w:.8f}%;height:{h:.8f}%;--tile:{color}">'
            f'{picture}<span>{e(label)}</span><b>{e(label_value)}</b></div>')
        legend.append(f'<li><i aria-hidden="true" style="background:{color}"></i><span>{e(label)}</span>'
                      f'<div><strong>{e(label_value)}</strong>'
                      + ('' if model['unit'].startswith('% of ') else f'<small>{e(_value(value,model["unit"]))}</small>')
                      + '</div></li>')
    source=model['source']
    proofs = model.get('sources', (source,))
    proof_html = ''.join(
        f'<p><a href="{e(proof["url"],quote=True)}">{e(proof["title"])}</a> · {e(proof["publisher"])}'
        f'<br>{e(proof["locator"])}<br>{e(proof["period"])} · {e(proof["perimeter"])}'
        + (f'<br>Original locator: <code>{e(proof["original_locator"])}</code>' if proof.get('original_locator') else '')
        + f'<br>{e(proof.get("authority","Reviewed source"))}: <code>{e(proof["revision"])}</code></p>'
        for proof in proofs)
    from .mundara_human_understanding import mosaic_reading
    focus = model.get('focus')
    focus_html = (f'<p class="p54-note">Focus: <strong>{e(focus)}</strong> within this broader economic host.</p>'
                  if focus and any(label == focus for label, _, _ in rows) else '')
    return ('<section class="p6-composition" data-p6-composition="proportional">'
            f'<h3>{e(model["title"])}</h3><p>{e(model["perimeter"])} · {e(model["period"])}</p>'
            f'<p class="p6-largest"><strong>{e(_value(Decimal(model["total"]),model["unit"]))}</strong> · sum of displayed component values</p>'
            +focus_html+f'<p class="p6-metric-reading p8-hu-reading">{e(mosaic_reading(model["unit"]))}</p>'+
            '<div class="p6-component-visual" aria-hidden="true">'+''.join(tiles)+'</div>'
            '<ul class="p6-component-key" aria-label="Reported component values">'+''.join(legend)+'</ul>'
            '<p class="p54-note">Tile areas are normalised to the sum of the displayed components. Labels retain the reported percentages where applicable; otherwise they show the component share. Illustrations are interpretive.</p>'
            f'<p class="p54-note">{e(model["scope_note"])}</p>'
            '<details><summary>Composition source and reporting basis</summary>'
            +proof_html+'</details></section>')


# P5.10 role nomenclature supplies the identities; these are explanations of
# generic functions, not claims about named enterprise implementation.
ROLE_READINGS = {
    'Deposit-taking banks': 'Mobilise customer funding and earn income from credit and services; price, funding cost and losses constrain returns.',
    'Mutuals and building societies': 'Member funding and service economics differ from shareholder-owned banking.',
    'Digital-first banks': 'Digital distribution and servicing change the route to customer acquisition and service delivery; credit and operational risk remain.',
    'Specialist lenders': 'Focus on particular borrower needs and underwriting models; funding arrangements and defaults affect returns.',
    'Credit unions and other consumer-finance models': 'Serve specific member or consumer finance needs through distinct funding and governance models.',
    'Investment banking and advisory': 'Connect issuers and investors through capital raising, transactions and advice; fee and market income have distinct drivers.',
    'Private equity and private capital': 'Commit and manage capital in investments; operating change, valuation and exit arrangements shape returns.',
    'Asset and wealth management': 'Manage client investment portfolios and advice; mandate, assets and fee arrangements define the business model.',
    'Insurance and pensions': 'Pool or manage longer-term risks and savings against claims, investment performance and obligations.',
    'Markets and financial infrastructure': 'Enable trading and post-trade activity across financial instruments; fees, volumes and controls matter.',
    'Reinsurance and insurance intermediaries': 'Transfer, place and distribute risk through separate commercial and regulatory roles.',
    'Private credit and hedge funds': 'Deploy capital through specialist investment strategies and institutional arrangements; leverage and liquidity can differ.',
    'Payments and settlement infrastructure': 'Transmit payment instructions, clear obligations and settle transfers; continuity and controls are critical.',
    'Credit information and risk services': 'Supply information used in credit assessment and decisioning; data provenance and permitted use matter.',
    'Debt purchasing and collection': 'Service or acquire debt; recovery, affordability, customer treatment and collection costs affect outcomes.',
    'Regulation and oversight': 'Set or enforce obligations and assurance requirements within the body’s remit; not provider revenue.',
    'Brokerage, custody and independent servicing': 'Enable transactions and safekeeping or servicing through specialised intermediary functions.',
    'Passenger airlines': 'Commit fleet capacity and sell journeys at different yields; operating cost and utilisation shape margin.',
    'Airports and airport groups': 'Provide airport infrastructure and access; passenger traffic, capacity and commercial services have different revenue drivers.',
    'Air navigation services': 'Coordinate safe movement and capacity in airspace; operational resilience and charging arrangements matter.',
    'Dedicated freight airlines': 'Move cargo through network, aircraft and shipment capacity; payload, route density and logistics matter.',
    'Aircraft and engine services': 'Provide or support aircraft systems and engines across their service lives; lifecycle obligations matter.',
    'Ground handling, cargo and fuel services': 'Connect ground operations, load handling and refuelling to a safe, reliable turnaround.',
    'Independent maintenance and repair': 'Restore and maintain airworthiness under approval, asset and schedule constraints.',
    'Aircraft leasing and fleet finance': 'Provide access to aircraft capital and ownership arrangements; financing and availability shape obligations.',
    'Travel distribution, catering and specialised airport services': 'Connect selling, hospitality and specialised services to passenger journeys.',
    'Ministerial and non-ministerial departments': 'Set policy or deliver statutory responsibilities within assigned funding and accountability.',
    'Delivery and assurance bodies': 'Turn mandates into delivered services or assurance; demand, service quality and outcomes are distinct measures.',
    'Trading funds and public service bodies': 'Deliver specific functions under their own reporting and, where applicable, charging arrangements.',
    'Independent regulators': 'Interpret and enforce obligations within their remit; outcomes require evidence, not procurement assumptions.',
    'Digital delivery and shared services': 'Provide service design, platforms and shared processes used by public bodies.',
    'Public corporations, devolved and local government interfaces': 'Connect delivery responsibilities across distinct public-sector governance perimeters.',
    'Production and generation': 'Produce energy using different assets and fuel inputs; volumes, prices and availability determine exposure.',
    'Electricity transmission and distribution': 'Transport electricity through high-voltage and local networks; connections, asset availability and regulatory allowances matter.',
    'Gas transmission': 'Move gas over long-distance networks and manage system constraints.',
    'Gas distribution': 'Deliver gas to local users; reliability, asset maintenance and regulated funding are distinct from gas retail.',
    'Retail supply and customer services': 'Contract for energy and serve customers; wholesale purchasing and service costs affect retail economics.',
    'Flexibility and energy services': 'Shift or respond to demand and supply constraints through service arrangements or flexible resources.',
    'Storage and flexibility asset operators': 'Store or release energy over time in response to system constraints and operating needs.',
    'Water and wastewater (adjacent utility)': 'Provide water and wastewater network services with their own regulatory and economic scope.',
    'System operation and planning': 'Coordinate supply, demand, investment planning and system resilience.',
    'Metering and network engineering suppliers': 'Supply equipment and services enabling measurement, maintenance and network delivery.',
    'Integrated fixed and mobile operators': 'Provide connectivity across network and retail operations; utilisation, capital spending and subscriptions differ.',
    'Wholesale and fixed networks': 'Build or operate infrastructure and sell access under wholesale arrangements.',
    'Retail connectivity and virtual operators': 'Serve connectivity customers using owned or purchased network access; acquisition, access and service costs matter.',
    'Shared wireless infrastructure': 'Provide shared physical infrastructure to network operators under distinct access agreements.',
    'Supporting connectivity and data centres': 'Support interconnection, compute and continuity; capacity and colocation are not telecom subscriber measures.',
    'Satellite and specialised connectivity': 'Deliver specialised network coverage with different infrastructure, capacity and service models.',
    'Network equipment, infrastructure delivery and distributors': 'Provide equipment or delivery services for network build and maintenance.',
    'Spectrum, standards and regulatory oversight': 'Coordinate access, requirements and assurance for communications infrastructure and services.',
    'Semiconductor intellectual property': 'License or develop chip designs and related intellectual property; royalties and licensing differ from device sales.',
    'Technology distribution and channels': 'Bring products to customers through distribution and channel relationships.',
    'Partner ecosystems, standards and assurance': 'Connect products and services through interoperability, integration and assurance arrangements.',
}


def _role_tiers(slug):
    from .mundara_p510 import SCOPES
    tiers = SCOPES[slug][2]
    if slug == 'technology':
        from .mundara_r2 import providers
        from .mundara_connections import LABELS
        districts = tuple(sorted({LABELS.get(row['primary_group'],row['primary_group']) for row in providers().values()}))
        tiers = (tiers[0], ('Retained provider districts',tuple((label,(label,)) for label in districts)),tiers[1])
    return tiers


def role_id(tier):
    return 'p6-role-' + re.sub(r'[^a-z0-9]+','-',tier.casefold()).strip('-')


def structure(path, *, quantitative=None):
    """Overview: crosswalk first, measured partition if eligible, otherwise a
    labelled qualitative role index. No named enterprise listing is duplicated."""
    from . import mundara_p5 as p, mundara_p6_taxonomy as taxonomy
    slug=path.rsplit('/',1)[-1]
    cross=taxonomy.crosswalk(slug)
    if quantitative is None:
        quantitative=component_mosaic(taxonomy.composition(slug))
    groups=''.join(f'<a class="p6-structure-role" href="{e(p.url(path,"inside")+"#"+role_id(tier),quote=True)}">'
                   f'<h3>{e(tier)}</h3><p>{e(" · ".join(label for label,_ in roles))}</p>'
                   '<span>Explore operating activities →</span></a>' for tier,roles in _role_tiers(slug))
    codes=''.join(f'<li><strong>{e(sic)} · {e(label)}</strong> <span>{e(relationship)}</span></li>' for sic,label,relationship in cross['sections'])
    return ('<section id="industry-structure" class="p6-structure"><h2>Economic structure</h2>'
            f'<p><strong>{e(cross["title"])}</strong> · {e(cross["perimeter"])}</p>'+ (quantitative or
            '<p class="p6-no-composition">Comparable, reconciled component weights are not currently eligible. The role groups below show structure, not market shares or GVA.</p>')
            +'<h3>Operating ecosystem</h3><div class="p6-structure-grid">'+groups+'</div>'
            '<p class="p54-note">Roles may overlap and are neither counts nor a partition of the statistical industry.</p>'
            '<details><summary>Relationship to UK economic classifications</summary>'
            f'<p>{e(cross["scope_note"])}</p><ul>{codes}</ul><p>{e(cross["overlap_note"])}</p></details>'
            '<p>'+p.link(p.ROOT,'landscape','economy',text='Explore the UK economic mosaic')+'</p></section>')


def overview_components(path):
    """Lead with measured economic structure only when eligible; otherwise
    preserve the immediately visible illustrated operating model."""
    from .mundara_p54 import role_mosaic
    from .mundara_p6_taxonomy import composition
    quant = component_mosaic(composition(path))
    editorial = structure(path, quantitative=quant)
    art = role_mosaic(path)
    return editorial + art if quant else art + editorial


def activities(path):
    """Inside: distinct activities, including wider and enabling roles, rather
    than a duplicate directory. Existing four mechanism lenses remain separate."""
    from . import mundara_p5 as p
    slug=path.rsplit('/',1)[-1]
    groups=[]
    for tier,roles in _role_tiers(slug):
        cards=[]
        for label,_ in roles:
            detail=ROLE_READINGS.get(label)
            # Technology primary districts are the existing taxonomy, not new
            # evidence. Explicitly give a question when a generic mechanism is
            # not defined; do not infer participants' activities.
            cards.append(f'<li><strong>{e(label)}</strong><p>{e(detail or "Explore how this provider district delivers value, and use its admitted evidence to test the operating and commercial model.")}</p></li>')
        groups.append(f'<section class="p6-activity-group" id="{role_id(tier)}"><h3>{e(tier)}</h3><ul>{"".join(cards)}</ul></section>')
    return ('<section id="p6-activities" class="p6-activities"><h2>Activities across the ecosystem</h2>'
            '<p>Explore the distinct operating and commercial models behind the industry. These are conceptual activity descriptions, not verified company deployments or measured market shares.</p>'
            '<div class="p6-activity-grid">'+''.join(groups)+'</div>'
            '<p>'+p.link(path,'landscape','enterprises',text='Explore enterprises, evidence and coverage gaps →')+'</p></section>')


def country_value_flow():
    """National overview conceptual value-creation loop, distinct from GVA."""
    from . import mundara_p5 as p
    items = (
        ('Demand and trade','Households, government, business investment and overseas customers create demand. Imports meet part of that demand.'),
        ('Production and services','Workers, capital and intermediate inputs combine to produce goods and services. Value added removes intermediate consumption.'),
        ('Income and public services','Production creates income through pay, business returns and taxation; public services operate within separate funding arrangements.'),
        ('Investment and capacity','Financing, skills, infrastructure and reinvestment affect future capacity and delivery.'),
    )
    return ('<section class="p6-country-flow"><h2>How Britain creates and circulates value</h2>'
            '<p>Domestic production, income, demand and investment connect through a feedback loop. This is an economic model, not quantified trade or supplier flows.</p>'
            '<ol>'+''.join(f'<li><h3>{e(title)}</h3><p>{e(copy)}</p></li>' for title,copy in items)+'</ol>'
            '<p>'+p.link(p.ROOT,'inside','flows',text='Explore income and demand')+' · '
            +p.link(p.ROOT,'inside','infrastructure',text='Explore infrastructure dependencies')+'</p></section>')


STYLE = """
.p6-metric-reading{font-size:.79rem!important;color:#2e5845;margin:9px 0 2px!important;padding-top:8px;border-top:1px solid #c9d6c6;line-height:1.4!important}
.p6-structure,.p6-activities,.p6-country-flow{margin:18px 0 24px;padding-top:15px;border-top:1px solid #c4d0c1;min-width:0}
.p6-structure h2,.p6-activities h2,.p6-country-flow h2{font-size:1.45rem;margin-bottom:9px}
.p6-structure h3,.p6-activities h3{font-size:1.15rem}
.p6-structure-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,190px),1fr));gap:9px;align-items:stretch}
.p6-structure-role{display:block;text-decoration:none;border:1px solid #c8d4c5;background:#eef1e6;padding:12px;min-width:0;}
.p6-structure-role p{font-size:.83rem;line-height:1.4;margin:0 0 9px}
.p6-structure-role h3{margin:0 0 7px}.p6-structure-role span{font-size:.85rem;text-decoration:underline;font-weight:650;}
.p6-no-composition{font-size:.87rem;border-left:3px solid #aa946a;padding-left:10px;margin:12px 0;color:#4f6555}
.p6-composition{min-width:0;margin:12px 0 18px;background:#f8f7ef;padding:13px;border:1px solid #cfd9c9}
.p6-composition h3{margin:0 0 6px}.p6-composition .p6-largest{font-size:.9rem}.p6-largest strong{font:600 1.65rem Georgia,serif}
.p6-component-visual{position:relative;width:100%;height:clamp(190px,30vw,340px);overflow:hidden;background:#e9ede3}
.p6-component-tile{box-sizing:border-box;position:absolute;background:var(--tile);color:#fff;isolation:isolate;border:1px solid #f8f7ef;padding:9px;overflow:hidden;display:flex;flex-direction:column;justify-content:end;min-width:0}
.p61-focus{outline:3px solid #e7c678;outline-offset:-4px}.p6-composition details code{overflow-wrap:anywhere}.p6-component-tile img{position:absolute;width:100%;height:100%;inset:0;object-fit:cover;z-index:-2}
.p6-component-tile:after{content:"";position:absolute;inset:0;z-index:-1;background:linear-gradient(0deg,#172f24f5 0%,#172f24bc 32%,#172f2433 62%,transparent 100%)}
.p6-component-tile.p6-tiny:after{background:linear-gradient(0deg,#172f2430,transparent)}
.p6-component-tile span{font:1rem/1.1 Georgia,serif;overflow-wrap:anywhere}.p6-component-tile b{font:600 1.35rem/1.2 Georgia,serif}
.p6-tiny span,.p6-tiny b{display:none}.p6-component-key{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,200px),1fr));gap:8px;padding:0!important;list-style:none}
.p6-component-key li{display:grid;grid-template-columns:12px minmax(0,1fr) auto;align-items:start;gap:6px;padding:7px 0;border-bottom:1px solid #d7dece;line-height:1.35;font-size:.85rem;min-width:0}
.p6-component-key li i{display:block;width:10px;height:10px;margin-top:4px}.p6-component-key li div{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}.p6-component-key li small{display:block}
.p6-activity-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,220px),1fr));gap:12px;align-items:start}
.p6-activity-group{background:#f2f2e8;border:1px solid #cbd6c8;padding:12px;scroll-margin-top:16px;min-width:0}
.p6-activity-group:target{outline:3px solid #937c55;outline-offset:1px}.p6-activity-group h3{margin:0 0 8px}
.p6-activity-group ul{padding:0!important;list-style:none;margin:0}.p6-activity-group li{border-top:1px solid #d1dbcc;padding:8px 0;font-size:.87rem;line-height:1.35}.p6-activity-group li p{margin:4px 0 0}
.p6-country-flow ol{list-style:none;padding:0!important;margin:12px 0;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:9px}
.p6-country-flow li{padding:11px;border-top:3px solid #78967b;background:#e9eee4;min-width:0}.p6-country-flow h3{font-size:1.05rem;margin:0 0 6px}.p6-country-flow li p{font-size:.85rem;line-height:1.4;margin:0}
@media(max-width:620px){.p6-structure-grid,.p6-activity-grid{grid-template-columns:1fr}}
@media(max-width:820px){.p6-component-tile{padding:6px}.p6-component-tile span{font-size:.86rem}.p6-component-tile b{font-size:1.12rem}}
@media print{.p6-composition,.p6-structure-role,.p6-activity-group{break-inside:avoid;print-color-adjust:exact;-webkit-print-color-adjust:exact}}
"""
