"""The three Lloyds Main compositions over existing eligible public projections."""
from html import escape

from . import intelligence_presentation as presentation
from . import lloyds_financials as finance


def fact(facts, key, rewrite=None):
    item = facts.get(key)
    if not item or not presentation.eligible(item):
        return ''
    label = rewrite(item) if rewrite else item.text
    if label:
        presentation.note_editorial_sources(item.sources)
    return escape(label)


def row(href, label, cells, *, kind, **route):
    columns = ''.join('<span class="lp-cell">'+content+'</span>' for content in cells)
    return (f'<a class="lp-row canvas-region" data-canvas-region="{kind}" '
            f'aria-label="{escape(label, quote=True)}" href="{escape(href(**route), quote=True)}">'
            f'{columns}</a>')


def visual_bars(income, profit, maximum, signed):
    """Two signed values share one scale, including when a report records a loss."""
    chart = '<span class="ll-economics-bars' + (' ll-signed' if signed else '') + '">'
    for label, value, style in (('Income', income, 'income'), ('Profit', profit, 'profit')):
        zero = 50 if signed else 0
        extent = abs(value) * (100 - zero) / maximum
        start = zero - extent if value < 0 else zero
        chart += (f'<span class="ll-measure"><span>{label}</span><span class="ll-scale" aria-hidden="true">'
                  f'<i class="ll-{style}" style="--start:{start:.4f}%;--extent:{extent:.4f}%"></i></span>'
                  f'<strong>£{money(value)}m</strong></span>')
    return chart + '</span>'


def stage(label, content, status):
    return (f'<span class="ll-stage ll-{status}"><small>{label}</small>'
            f'<span>{content or "Undisclosed in retained evidence"}</span></span>')


def money(value, *, sign=False):
    return f'{value:+,}' if sign else f'{value:,}'


def landscape(href, facts, data, opening, group_readings):
    businesses = (
        ('Retail', 'retail', 'Households · mortgages, savings and vehicle finance',
         'Interest spread and fees, less credit and asset-finance costs'),
        ('Commercial Banking', 'commercial', 'Businesses and institutions · credit, trade and payments',
         'Loan spread plus service income, less credit, funding and delivery costs'),
        ('Insurance, Pensions & Investments', 'retirement', 'Protection, retirement and investment customers',
         'Policy and investment income, administration and capital use'),
        ('Other and Group functions', 'central', 'Central reporting perimeter',
         'Central income, shared costs and adjustments flow into the Group result'),
    )
    end = '2026-06-30'
    amounts = {}
    for _, key, _, _ in businesses:
        scope = finance.DIVISIONS[key]
        current = finance.values(finance.select(data, ('net', 'segment_pbt'), end, scope=scope),
                                 monetary_bridge=True, basis=('Underlying segment reporting',) * 2)
        previous = finance.select(data, ('segment_pbt',), '2025-06-30', scope=scope)
        latest = finance.select(data, ('segment_pbt',), end, scope=scope)
        prior = ()
        if all((*previous, *latest)) and finance.public_statements.comparable_durations(
            tuple(line for line, _ in latest), tuple(line for line, _ in previous)
        ):
            prior = finance.values(previous)
        amounts[key] = (current, prior)
    maximum = max((abs(value) for current, _ in amounts.values() for value in current), default=1) or 1
    signed = any(value < 0 for current, _ in amounts.values() for value in current)
    rows = []
    for label, key, customers, mechanism in businesses:
        current, prior = amounts[key]
        value, change = '—', '—'
        if current:
            income, profit = current
            value = visual_bars(income, profit, maximum, signed)
            if prior:
                change = f'<strong>{money(profit - prior[0], sign=True)}m</strong><span class="lp-secondary">vs H1 2025</span>'
        destination = dict(focus=key, subject=key) if key != 'central' else dict(focus='economics', detail='central')
        rows.append(row(href, label, (f'<strong>{escape(label)}</strong><span>{escape(customers)}</span>',
                                     value, '<span class="ll-mechanism">'+escape(mechanism)+'</span>'+change), kind='business', **destination))
        if key == 'commercial':
            branches = '<div class="ll-business-branches" aria-label="Commercial Banking management businesses">'
            for name, description, detail in zip(
                finance.MANAGEMENT_BUSINESSES,
                ('Business credit, deposits and day-to-day banking', 'Corporate finance, trade, cash and foreign exchange'),
                ('business-banking', 'institutional-banking'),
            ):
                loans = finance.values(finance.select(data, ('business_net_loans',), end, scope=name, start=''),
                                       basis=('Reported management business balances',))
                metric = f'<strong>£{loans[0]}bn</strong> net customer loans · June 2026' if loans else ''
                branches += row(href, name, (f'<strong>{escape(name)}</strong>', escape(description), metric),
                                kind='business', focus='commercial', detail=detail, subject='commercial')
            rows.append(branches+'<small>The Commercial Banking profit above is combined. The loan figures are balances.</small></div>')
    deposits = fact(facts, 'LBG-Q326-DEPOSITS',
                    lambda item: f'£{item.value}bn customer deposits' if item.value is not None else '')
    customers = fact(facts, 'LBG-V2-CUSTOMERS')
    supports = ''
    if customers:
        supports += row(href, 'Customers and brands', ('<strong>Customers and brands</strong>', customers,
                         'Brands, legal entities and reporting businesses have distinct boundaries.'),
                        kind='business', focus='group', detail='brands')
    segment_bridge = finance.half_year_bridge(data, end)
    summary = [f'<span><strong>{escape(value)}</strong> {escape(label)}</span>'
               for value, label in group_readings]
    if segment_bridge:
        summary.append(f'<span><strong>£{money(segment_bridge[0]+segment_bridge[1])}m</strong> H1 Group underlying segment sum</span>')
    if deposits:
        summary.append(f'<span><strong>{deposits}</strong> Group stock · Sep 2026</span>')
    strip = '<div class="lp-balance">'+''.join(summary)+'</div>' if summary else ''
    structure = (
        ('Customer funding', deposits or 'Deposits and liquidity', 'funding'),
        ('Group income and costs', 'Interest and other income, costs and credit losses', 'income'),
        ('Capital and returns', 'Capital supports future lending and investment', 'capital'),
    )
    cycle = '<nav class="ll-capital-cycle" aria-label="Group value creation">'
    for label, explanation, detail in structure:
        cycle += row(href, label, (f'<strong>{label}</strong>', explanation),
                     kind='money', focus='economics', detail=detail)
    cycle += '</nav>'
    return ('<section class="lloyds-primary lp-landscape" aria-label="Lloyds profit and business model">'
            '<h2>Where Lloyds earns its profit</h2>'+strip+cycle+
            '<p class="lp-basis">H1 2026 · income after lease depreciation and underlying pretax profit · GBP million. The two bars share one scale and a zero line.</p>'
            + ''.join(rows) + '<div class="lp-group">'+opening+'</div>'
            + '<div class="lp-support">'+supports+'</div></section>')


def inside(href, facts):
    def fte(key):
        return fact(facts, key, lambda item: f'{item.value:,.0f} employee FTEs · Dec 2025'
                    if item.value is not None else '')

    def evidence(key, short=None):
        return fact(facts, key, short)

    rows = (
        ('Retail lending', 'Household credit · income checks support underwriting', 'journey-credit', 'retail',
         evidence('LBG-CE-MORTGAGESPEED', lambda item: 'Income verification: days to seconds'
                  if 'from days to seconds' in item.text else ''),
         fte('LBG-CE-FTERETAIL'), 'Vertex AI', 'LBG-CE-VERTEX'),
        ('Business & Commercial Banking', 'Digital origination and customer service', 'digital-business', 'commercial',
         evidence('LBG-CE-BCBDIGITAL'), '', 'Amanda Murphy · Business & Commercial Banking', 'LBG-V2-MURPHY'),
        ('Corporate & Institutional Banking', 'Cash, trade, FX and settlement support client activity', 'journey-payments', 'commercial',
         evidence('LBG-CE-FXVOLUME'), '', 'Natasha Condon leads Transaction Banking and reports to John Langley', 'LBG-V2-CONDONREPORT'),
        ('Insurance, pensions & wealth', 'Distribution, account administration and investment', 'journey-insurance', 'retirement',
         evidence('LBG-CE-INVESTMENTACCOUNTS', lambda item: f'{item.value:,.0f} accounts opened · FY2025'
                  if item.value is not None else ''),
         fte('LBG-CE-FTEINSURANCE'), 'Chirantan Barua · Wealth & Insurance', 'LBG-V2-BARUA'),
        ('Finance & shared services', 'Capital, performance, people and delivery capacity', 'journey-finance', 'operations',
         ('Other functions: '+other if (other := fte('LBG-CE-FTEOTHER')) else ''),
         '', 'William Chalmers · Group CFO', 'LBG-V2-CHALMERS'),
    )
    commercial_employees = fte('LBG-CE-FTECOMMERCIAL')
    body = '<section class="lloyds-primary lp-inside" aria-label="Business operating evidence"><h2>How the businesses deliver</h2>'
    body += ('<p class="lp-basis ll-map-note">Select a business to follow its work and evidence. '
             'Dotted lines lead to Group context. Business-level dependencies and costs may be undisclosed.</p>')
    for title, activity, detail, subject, outcome, people, label, gate in rows:
        leadership = evidence(gate, lambda _: label)
        body += row(href, title, (f'<strong>{escape(title)}</strong><span>{escape(activity)}</span>',
                                  stage('Reported outcome' if subject != 'operations' else 'Other functions workforce',
                                        outcome, 'observed'),
                                  stage('People or technology' if subject != 'operations' else 'Group functions',
                                        '<br>'.join(filter(None, (people, leadership))), 'context')),
                    kind='operating', focus='operations', detail=detail, subject=subject)
    if total := fte('LBG-CE-FTE25'):
        body += '<p class="lp-basis ll-group-workforce"><strong>Group employee total</strong> · '+total+'</p>'
    if commercial_employees:
        body += '<p class="lp-basis">Commercial Banking: '+commercial_employees+' across BCB and CIB. No management-business staff split.</p>'
    body += ('<h3>Group processes and shared capabilities</h3>'
             '<p class="lp-basis">These capabilities are disclosed at their own scope. Business-level dependencies and costs remain undisclosed.</p>'
             '<div class="lp-support ll-shared-network">')
    for title, text, keys, focus, detail in (
        ('Risk & controls', 'Customer safeguards, judgement and operational resilience.',
         ('LBG-V2-HUMANCONTROL',), 'operations', 'journey-risk'),
        ('Envoy in fraud operations', 'Colleague decision support with human judgement and override.',
         ('LBG-V2-FRAUDWORKFLOW', 'LBG-V2-HUMANCONTROL'), 'applications', 'fraud'),
        ('Microsoft in colleague work', 'Licensed colleague activity describes adoption rather than economic return.',
         ('LBG-V2-MSADOPTION',), 'applications', 'frontier'),
        ('Cloud and release delivery', 'Company-reported delivery indicators. Workload scope and baselines vary.',
         ('LBG-CE-CLOUD', 'LBG-CE-DATACENTRES', 'LBG-CE-RELEASES'), 'applications', 'platform-delivery'),
        ('Branch and customer access', 'Published access plans and related workforce scope.',
         ('LBG-BRAND26-TIMING',), 'programmes', 'brand'),
        ('Visa settlement pilot', 'Scoped settlement test with Corporate Markets Jersey.',
         ('LBG-CE-SETTLEMENTSPEED', 'LBG-CE-JERSEY'), 'applications', 'settlement'),
    ):
        reports = tuple(evidence(key) for key in keys)
        if all(reports):
            body += row(href, title, (f'<strong>{title}</strong>', '<br>'.join(reports), text),
                        kind='operating', focus=focus, detail=detail)
    body += row(href, 'Customer operations', ('<strong>Customer operations</strong>',
                'Reported complaints and service outcomes', 'Compare products within their disclosed legal-bank perimeter.'),
                kind='operating', focus='operations', detail='service')
    body += row(href, 'Business capabilities', ('<strong>Business capabilities</strong>',
                'Customer, funding and delivery activity', 'Explore the underlying work and the dependencies the evidence supports.'),
                kind='operating', focus='capabilities')
    if workforce := fte('LBG-CE-FTE25'):
        body += row(href, 'Workforce distribution', ('<strong>Workforce distribution</strong>',
                    workforce, 'Compare reported populations and the allocation to operating businesses.'),
                    kind='organisation', focus='people', detail='employees')
    body += row(href, 'Organisation & workforce', ('<strong>Organisation & workforce</strong>',
                         'Executive roles, workforce distribution and oversight', 'Explore business and Group responsibilities.'),
                kind='organisation', focus='people', detail='leadership')
    return body+'</div></section>'


def forces(href, facts, data):
    def reported(keys):
        return '<br>'.join(filter(None, (fact(facts, key) for key in keys)))

    checkpoint = finance.values(finance.select(data, ('cir', 'rote'), '2026-09-30'))
    fy = finance.values(finance.select(data, ('fy25_rote', 'fy25_rote_ex_motor'), '2025-12-31'))
    ambition = fact(facts, 'LBG-A2030-CIR', lambda item: f'Below {item.value}% cost/income by 2030'
                    if item.value is not None else '')
    actuals = finance.select(data, ('cir', 'rote'), '2026-09-30')
    guidance = ('FY2026 guidance: below 50% cost/income and above 16% RoTE'
                if all(actuals) and all(pair[0].source.source_revision == finance.OBJECTIVES for pair in actuals)
                else '')
    savings = fact(facts, 'LBG-A2030-SAVINGS', lambda item: f'About £{item.value}bn expected gross savings'
                   if item.value is not None else '')
    record = []
    if checkpoint and guidance:
        # One marker for each observation and threshold, with a common 0–100% axis.
        for title, value, limit in (('Cost / income', checkpoint[0], 50), ('Return on tangible equity', checkpoint[1], 16)):
            track = (f'<span class="ll-threshold" aria-hidden="true" '
                     f'style="--actual:{value}%;--target:{limit}%"><i></i><b></b></span>'
                     if 0 <= value <= 100 else '')
            record.append(f'<span class="ll-target-track"><span>{title}</span><strong>{value}%</strong>{track}</span>')
    if checkpoint and guidance:
        record.append('<small class="ll-chart-note">Solid: 9M 2026 actual. Dashed: FY2026 guidance threshold. Scale: 0–100%.</small>')
    elif checkpoint:
        record.append(f'<strong>{checkpoint[0]}% cost/income · {checkpoint[1]}% RoTE</strong><span>9M 2026 checkpoint</span>')
    if fy:
        record.append(f'<span>FY2025 RoTE {fy[0]}% · {fy[1]}% excluding motor finance charge</span>')
    programme = reported(('LBG-AR25-MIGRATION', 'UK-PRA-REPORT27'))
    scale = reported(('LBG-A2030-INVESTMENT',))
    rows = (
        ('Earnings and efficiency', ''.join(record), '<br>'.join(filter(None, (guidance, ambition, savings, scale))),
         'How much of the gain survives remediation, credit losses and the cost of change?', 'objective-efficiency'),
        ('Renewal and service continuity', programme, reported(('LBG-A2030-PLATFORMS',)),
         'Which services must stay reliable through migration? Check entity scope before judging reporting readiness.', 'objective-reporting'),
        ('Customer growth and payments', reported(('LBG-Q326-CURVE',)), reported(('LBG-A2030-WALLET',)),
         'Did customers adopt the proposition, and can the incremental economics justify the next investment?', 'objective-payments'),
        ('AI and productivity', reported(('LBG-AI26-REPORTED',)), reported(('LBG-AI26-EXPECTED',)),
         'Separate usage and attributed value from full-cost realised operating savings.', 'objective-ai'),
        ('Distribution and customer access', reported(('LBG-CE-DISTRIBUTION25',)), reported(('LBG-CE-DISTRIBUTION26', 'LBG-BRAND26-TIMING')),
         'Match service outcomes and channel cost to actual customer populations.', 'objective-distribution'),
    )
    body = '<section class="lloyds-primary lp-forces" aria-label="Management decision ledger"><h2>What management must decide</h2>'

    horizons = (
        ('2026', 'Deliver and protect service', 'LBG-AR25-MIGRATION', 'objective-renewal'),
        ('2027', 'Sequence investment', 'LBG-A2030-INVESTMENT', 'objective-investment'),
        ('2030', 'Lower cost to serve', 'LBG-A2030-CIR', 'objective-efficiency'),
    )
    track = '<nav class="ll-horizons" aria-label="Management priority horizons">'
    for year, title, key, detail in horizons:
        if fact(facts, key):
            track += row(href, title, (f'<strong>{year}</strong>', escape(title)), kind='timeline',
                         focus='strategy', detail=detail)
    body += track+'</nav><h3 class="ll-agenda-label">What would change the decision</h3>'
    for title, actual, intent, question, detail in rows:
        if actual or intent:
            body += row(href, title, (f'<strong>{title}</strong>', stage('Reported position', actual, 'observed'),
                         stage('Published direction', intent, 'target'), stage('Evidence to seek', question, 'question')),
                        kind='analysis', focus='strategy', detail=detail)
    peer = finance.peer_profit(data, href(focus='competition', detail='sources').split('#')[0]+'#financial-evidence')
    if peer:
        body += '<h3>Peer earnings on matching periods</h3>'+peer
    return body+'<div class="lp-support">'+row(
        href, 'Prepare for the executive decision', ('<strong>Prepare for the executive decision</strong>',
                                                       'CFO, COO and CEO investigation paths',
                                                       'Follow the evidence, competing explanations and unanswered questions.'),
        kind='timeline', focus='strategy', detail='investigations')+row(
        href, 'SWOT and alternatives', ('<strong>SWOT and alternatives</strong>', 'Customer, market and competitive context',
                                         'Review business pressure without inferring supplier demand.'),
        kind='analysis', focus='analysis')+'</div></section>'
