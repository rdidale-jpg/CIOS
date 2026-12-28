"""P6 evidence-conditioned enterprise journeys over the existing public owner.

A presentation registry, not a new fact store, canonical identity, or full-Twin
attestation. No headline, measurement or interpretation survives withdrawal of
its required exact public observation. Existing scoped and provider-native
routes, public boundaries, provenance and unresolved gaps are preserved.
"""
from dataclasses import dataclass
from html import escape as e
from decimal import Decimal, InvalidOperation

ROOT = '/mundara/uk'
B, A, G, N, T, C = (ROOT+'/'+slug for slug in (
    'banking', 'aviation', 'central-government', 'energy', 'technology', 'telecommunications'))


@dataclass(frozen=True)
class Measure:
    identifier: str
    label: str
    reading: str
    # Most measures use the existing typed metric row. A narrow display literal
    # may also be selected verbatim from the already published factual summary;
    # it is not independently supplied data, a calculation, or a new fact.
    literal: str = ''


@dataclass(frozen=True)
class Lens:
    label: str
    identifier: str
    reading: str
    question: str


@dataclass(frozen=True)
class Plan:
    industry: str
    headline: str
    headline_requires: tuple
    measures: tuple
    lenses: tuple
    gap: str


P6_PLANS = {
    B+'/starling': Plan(B, 'Banking returns and software are different value drivers.',
      ('p59-r3tw-f018', 'p59-r3tw-f020'),
      (
          Measure('p59-r3tw-f018', 'Statutory profit before tax', 'Profit before tax under accounting rules, not management-adjusted earnings.', '£217.118m'),
          Measure('p6-r3-starling-balance', 'Customer funding', 'Money customers held with the bank at the reporting date, not sales over the period.'),
          Measure('p59-r3tw-f019', 'Gross mortgage balances', 'This is the mortgage sub-balance, not total lending.', '£4.989bn'),
      ), (
          Lens('Banking returns', 'p59-r3tw-f018', 'The accounting and management profit bases answer different questions.', 'How did net interest income, credit losses and costs contribute to profit?'),
          Lens('Lending', 'p59-r3tw-f019', 'Mortgage balances show one asset category; they do not measure origination or arrears.', 'Which lending balances and credit risks changed on a reconciled basis?'),
          Lens('Balance-sheet funding', 'p6-r3-starling-balance', 'Reconcile reported funding and lending within the same consolidated group scope.', 'How have funding mix and cost changed without mixing the bank and Group perimeters?'),
          Lens('Engine platform', 'p59-r3tw-f020', 'A software agreement and named clients are separate from the bank’s balance sheet.', 'Which disclosed agreements are live, and what service outcomes are demonstrated?'),
      ), 'Leadership, operating divisions’ financial contribution, credit controls and independently verified software delivery outcomes remain incomplete.'),
    B+'/coventry': Plan(B, 'Mutual ownership. A changed group perimeter.',
      ('p59-r3tw-f034', 'p59-r3tw-f035'),
      (
          Measure('p59-r3tw-f034', 'Statutory profit before tax', 'The acquisition gain and wider group perimeter affect comparability.', '£801m'),
          Measure('p59-r3tw-f034', 'Underlying profit before tax', 'The issuer-defined underlying measure is distinct from statutory profit.', '£374m'),
          Measure('p6-r3-coventry-balance', 'Customer funding', 'This is the enlarged consolidated group, not Society-only deposits.'),
      ), (
          Lens('Member and group economics', 'p59-r3tw-f034', 'Read statutory and underlying performance on their own reporting basis.', 'Which Society-only and acquired-bank figures can be reconciled?'),
          Lens('Funding and lending', 'p6-r3-coventry-balance', 'The group reporting perimeter includes the acquired bank; this is not a market-share measure.', 'How do member funding, wholesale funding and group lending differ?'),
          Lens('Acquisition and integration', 'p59-r3tw-f035', 'Acquisition completion does not establish completion of operating or platform integration.', 'Which legal, technology and customer migrations have been verified?'),
      ), 'Separate Society and bank business models, leadership, technology estate, suppliers and customer-service performance still require deeper evidence.'),
    A+'/ryanair': Plan(A, 'Traffic and fares support returns. Costs still matter.',
      ('p59-ryanair-returns', 'p59-ryanair-unit'),
      (
          Measure('p59-ryanair-returns', 'Passengers', 'Passenger journeys carried by the group, not unique customers or the whole UK market.'),
          Measure('p59-ryanair-unit', 'Total revenue', 'Revenue includes the reported group business, not individual route profitability.'),
          Measure('p59-ryanair-returns', 'Pre-exceptional profit after tax', 'The measure excludes an exceptional provision; not statutory net profit.'),
      ), (
          Lens('Transport demand', 'p59-ryanair-returns', 'Traffic measures the journeys carried, not the profitability of individual routes.', 'How do route coverage, capacity and demand develop?'),
          Lens('Fare and cost mechanics', 'p59-ryanair-unit', 'Revenue and pre-exceptional unit cost are distinct drivers of returns.', 'What explains changes in fare, ancillary and cost per passenger?'),
          Lens('Reported returns', 'p59-ryanair-returns', 'Use the pre-exceptional profit basis consistently over time.', 'How do exceptional items reconcile to statutory profit?'),
      ), 'Fleet utilisation, fuel exposure, leadership, disruption operations, technology and supplier responsibilities are not yet established by the selected results.'),
    A+'/gatwick': Plan(A, 'Airport capacity matters alongside passenger volume.',
      ('p59-gatwick-traffic', 'p59-gatwick-capacity'),
      (
          Measure('p59-gatwick-traffic', 'Passengers', 'Passenger journeys through the airport, not unique people or an individual airline’s traffic.'),
          Measure('p59-gatwick-traffic', 'Profit for the year', 'Airport operator earnings are not airline margins.'),
          Measure('p59-gatwick-capacity', '2026 scheduled movements per hour (planned)', 'Planned flights allowed per hour; not flights actually handled or a new runway delivered.', '57'),
      ), (
          Lens('Passenger throughput', 'p59-gatwick-traffic', 'A terminal and runway operator serves the demand carried by airlines.', 'How do passenger volumes and flight mix affect the airport’s revenue streams?'),
          Lens('Airfield scheduling', 'p59-gatwick-capacity', 'Runway scheduling limits are distinct from delivered throughput.', 'What evidence confirms the planned scheduling change was realised?'),
          Lens('Airport economics', 'p59-gatwick-traffic', 'Read reported airport profit separately from airlines and service partners.', 'How do aeronautical and commercial revenue, investment and costs reconcile?'),
      ), 'Operating segment revenue, airport service quality, leadership, assets, technology and supplier contracts require further independently qualified evidence.'),
    G+'/ministry-of-defence': Plan(G, 'Budget authority is not one pool of spending.',
      ('p59-r4-priority-05', 'p59-r4-priority-05-context'),
      (
          Measure('p59-r4-priority-05', 'Non-ringfenced Resource DEL budget', 'This narrow budget excludes separately ringfenced spending; it is not the defence total.', '£36.978 billion'),
          Measure('p59-r4-priority-05', 'Distance from budget (reported)', 'A reported variance within the budget is not a measure of military output or procurement scope.', 'within 0.4%'),
      ), (
          Lens('Resource budget authority', 'p59-r4-priority-05', 'Ordinary Resource DEL and separately ringfenced allocations have different accountabilities.', 'Which reporting lines reconcile with audited spending within each perimeter?'),
          Lens('Ringfenced defence responsibilities', 'p59-r4-priority-05-context', 'The financial report distinguishes the Defence Nuclear Enterprise ringfence from wider operations.', 'Which service outcomes belong to each authorised programme and body?'),
      ), 'Operational command structures, service outcome measures, defined technology estates and supplier/contracting authority remain to be reconciled; budget amounts alone establish none of these.'),
    G+'/rural-payments-agency': Plan(G, 'Mapping and assurance underpin payment administration.',
      ('p59-r4-priority-19',),
      (
          Measure('p59-r4-priority-19', 'Land parcel updates', 'Changes combine submitted and proactively checked updates; they are not unique claimants.', '1,038,656'),
          Measure('p59-r4-priority-19', 'Visits across schemes and controls', 'Field visits are a separate operating measure, not a conversion ratio.', 'over 4,790'),
          Measure('p59-r4-priority-19-context', 'Complaints outstanding at year-end', 'An end-year stock differs from new complaints received during the year.', '38'),
      ), (
          Lens('Mapping and inspections', 'p59-r4-priority-19', 'Parcel information and field visits support separate activities in grant administration and controls.', 'How do mapping quality and verification feed authorised payment decisions?'),
          Lens('Customer experience', 'p59-r4-priority-19-context', 'Complaint inflows and unresolved cases are different service measures.', 'What transaction denominator and handling times are available?'),
          Lens('Programme and payment delivery', 'p59-growth-rpa', 'Read the disclosed programme in its stated reporting scope, separately from annual service counts.', 'Which outcomes and ownership boundaries are evidenced for the programme?'),
          Lens('Payment assurance', 'p59-growth-defra-rpa-controls', 'Controls described at their reported stage are not proof of all system capabilities.', 'What independent outcomes demonstrate control effectiveness?'),
      ), 'Agency funding, service performance denominators, technology estate, accountable leadership and suppliers require further reconciliation.'),
    N+'/sse': Plan(N, 'Capital deployment today. A larger network plan ahead.',
      ('p59-sse-investment',),
      (
          Measure('p59-sse-investment', 'Adjusted investment and capex', 'The actual measure is issuer-defined adjusted investment and capex.'),
          Measure('p59-sse-profit', 'Reported operating profit', 'This is reported operating profit; read separately from adjusted earnings.'),
          Measure('p59-sse-investment', 'Five-year investment plan', 'Announced investment plan to 2030, not realised capital expenditure.', '£33bn'),
      ), (
          Lens('Capital deployment', 'p59-sse-investment', 'Current adjusted capital investment is distinct from the forward plan.', 'Which network and production projects have commissioned assets?'),
          Lens('Operating returns', 'p59-sse-profit', 'Reported and adjusted operating profits must remain on their distinct bases.', 'How do generation, regulated networks and other segments contribute on the same basis?'),
      ), 'Segment-specific finances, operational generation and network outcomes, leadership, core platforms and named counterparties remain incompletely evidenced.'),
    N+'/edf-energy': Plan(N, 'Power production, household supply and investment are distinct.',
      ('p59-edf-energy-generation', 'p59-edf-energy-investment'),
      (
          Measure('p59-edf-energy-investment', 'UK investment during 2025', 'The reported figure is a lower bound for realised UK investment, not supplier spend.', 'over £5bn'),
          Measure('p59-edf-energy-investment', 'EBITDA', 'Issuer-reported EBITDA for UK activities, not a measure of nuclear generation alone.', '£1.9bn'),
          Measure('p59-edf-energy-generation', 'UK power demand supplied by EDF nuclear fleet', 'This is a share of UK demand; it does not measure the retail supply footprint.', 'around 12%'),
      ), (
          Lens('Generation and demand', 'p59-edf-energy-generation', 'Nuclear output and residential accounts use different denominators.', 'Which assets and customer service activities are separately evidenced?'),
          Lens('Capital and operating performance', 'p59-edf-energy-investment', 'Realised UK investment, EBITDA and a forward investment plan are distinct measures.', 'Which forward investment milestones are delivered, and against what reporting basis?'),
      ), 'Asset-level performance, generation and retail financial reconciliation, technology estate, accountable leaders and supplier responsibilities still require evidence.'),
    T+'/microsoft': Plan(T, 'Cloud scale and workplace adoption are different economics.',
      ('r2-platform-msft-annual-finance', 'r2-platform-msft-annual-strategy'),
      (
          Measure('r2-platform-msft-annual-finance', 'Group revenue', 'Global group revenue includes products and services beyond cloud.'),
          Measure('r2-platform-msft-annual-finance', 'Microsoft Cloud revenue', 'Azure is within this cloud measure, not additional to it.'),
          Measure('r2-platform-msft-annual-finance', 'Operating income', 'Group operating performance, not UK cloud margin.'),
      ), (
          Lens('Cloud and product revenue', 'r2-platform-msft-annual-finance', 'Read group scale, cloud mix and Azure growth separately.', 'Which segment disclosures reconcile cloud, product and geographic contribution?'),
          Lens('Business context and adoption', 'r2-platform-msft-annual-strategy', 'Paid seats do not establish active adoption or productivity benefit.', 'Which workflows demonstrate sustained adoption and outcomes?'),
          Lens('Service-centre workflow', 'r2-customer-easyjet-contact', 'A named contact-centre deployment has a bounded customer scope.', 'What independent measures establish customer outcomes?'),
          Lens('UK infrastructure', 'r2-platform-msft-office-footprint', 'An office move, active data-centre capacity and planned locations are distinct milestones.', 'Which planned computing capacity is operational?'),
          Lens('Competition and switching', 'r2-platform-cma-final-competition', 'A regulatory finding provides independent market context, not a Microsoft-specific UK turnover number.', 'How do switching and licensing barriers affect customer architecture choices?'),
      ), 'A full global-to-UK financial crosswalk, local decision rights, workload-level outcomes and independently confirmed contract scopes remain unresolved.'),
    T+'/kainos': Plan(T, 'Implementation services and repeatable products are distinct.',
      ('r2-service-kainos-divisions-digital', 'r2-service-kainos-divisions-workday'),
      (
          Measure('r2-service-kainos-divisions-fy26', 'Revenue', 'Reported FY26 revenue across the group, not an individual division.'),
          Measure('r2-service-kainos-divisions-fy26', 'Adjusted pre-tax profit', 'Management-adjusted earnings must not be substituted for statutory profit.'),
          Measure('r2-service-kainos-divisions-fy26', 'Revenue growth', 'Revenue growth and adjusted profit growth describe different measures.'),
      ), (
          Lens('Digital Services', 'r2-service-kainos-divisions-digital', 'Distinguish cloud and user-centred delivery from the Workday divisions.', 'What is the contribution of each reported division?'),
          Lens('Workday implementation and products', 'r2-service-kainos-divisions-workday', 'Implementation services differ from ongoing assurance and optimisation products.', 'Which customer adoption and renewal measures support each model?'),
          Lens('Application maintenance', 'r2-service-kainos-defra-adms', 'An awarded scope and value ceiling are not recognised revenue.', 'What confirmed delivery scope and milestones are available?'),
          Lens('Digital public infrastructure', 'r2-service-kainos-national-highways-lab', 'The disclosed Digital Lab relationship differs from other infrastructure agreements.', 'How is responsibility distributed among delivery partners?'),
          Lens('Service redesign', 'r2-service-kainos-dft-street-manager', 'Departmental delivery and local-authority participation are separate roles.', 'What outcome measures verify the service changes?'),
      ), 'Division-level margin, leadership accountability, current contract durations and independent customer outcomes need further reconciliation.'),
    # The existing canonical technology routes are also the Telecom directory’s
    # evidence-qualified participants. Do not create duplicate Telecom routes.
    T+'/vodafonethree': Plan(C, 'A combined operating group, not one undifferentiated service.',
      ('r2-breadth-vodafonethree',), (), (
          Lens('Integrated network and customer roles', 'r2-breadth-vodafonethree', 'The combined organisation includes two network operations; brand, service and legal scope are not interchangeable.', 'Which integration and service milestones are independently measured?'),
      ), 'Only operating identity/scope is connected. Group financials, network and spectrum data, service adoption, leadership, integration progress and named contracts require additional admitted evidence.'),
    T+'/cityfibre': Plan(C, 'Network infrastructure and retail service provision are distinct.',
      ('r2-breadth-cityfibre', 'r2-breadth-ecosystem-cityfibre'), (), (
          Lens('Build and operate the fibre network', 'r2-breadth-cityfibre', 'Network-provider and retail-service responsibilities differ.', 'Which premises passed and active partner connections are comparably reported?'),
          Lens('Wholesale connectivity', 'r2-breadth-ecosystem-cityfibre', 'Dark fibre and Ethernet are separate partner offers, not individually evidenced contracts.', 'Which partner service levels and adoption outcomes are confirmed?'),
      ), 'Current financials, capital investment, actual connections, leadership, coverage and named counterparties remain unverified on the selected evidence.'),
}

# P6.2 extends the same read projection; no new identity, Source or
# runtime record owner. Keep the original 12 plans separately for parity.
from .mundara_p62_enterprise_plans import build as _p62_plans
P62_PLANS = _p62_plans(Plan, Measure, Lens, B, A, G, N, T, C)
if set(P6_PLANS) & set(P62_PLANS):
    raise ValueError('P6.2 must not replace established P6 plans')
PLANS = {**P6_PLANS, **P62_PLANS}

# BT's canonical route is under Telecom, not the technology-provider prefix.
PROVIDER_PATHS = frozenset(path for path in PLANS if path.startswith(T+'/') or path == C+'/bt')
SCOPED_PATHS = frozenset(PLANS) - PROVIDER_PATHS

DOMAINS = (
    ('Economics & funding', frozenset({'finance','economics'})),
    ('Operating model', frozenset({'operations','market'})),
    ('Leadership & accountability', frozenset({'people','organisation'})),
    ('Technology & delivery', frozenset({'technology'})),
    ('Supplier and customer relationships', frozenset({'partners'})),
    ('Reported strategy & change', frozenset({'strategy','timeline'})),
)


def _safe_rows(records):
    # Exact source-owner rows are already governed. Fail closed on any
    # conflicting duplicate identifier; never choose a revision silently.
    choices, conflict = {}, set()
    for row in records:
        if row['id'] in choices and choices[row['id']] != row:
            conflict.add(row['id'])
        choices[row['id']] = row
    return {identifier: row for identifier, row in choices.items() if identifier not in conflict}


def _metric_value(raw, unit):
    if unit in ('GBP million','USD million','EUR million','GBP billion','USD billion','EUR billion'):
        try:
            number = Decimal(str(raw))
        except InvalidOperation:
            return f'{raw} {unit}'
        if not number.is_finite():
            return ''
        currency = {'GBP':'£', 'USD':'$', 'EUR':'€'}[unit[:3]]
        suffix = 'm' if unit.endswith('million') else 'bn'
        if suffix == 'm' and abs(number) >= 1000:
            # Large values in the original GBP/USD/EUR-million unit are
            # compacted for tablet legibility, clearly qualified if rounded.
            billion = number / Decimal(1000)
            displayed = billion.quantize(Decimal('0.01'))
            prefix = '≈' if displayed != billion else ''
            compact = format(displayed, 'f').rstrip('0').rstrip('.')
            return f'{prefix}{currency}{compact}bn'
        return f'{currency}{number:,}{suffix}'
    if unit == '%':
        return f'{raw}%'
    if unit == 'million':
        return f'{raw}m'
    return f'{raw} {unit}'


def _metric(plan, measure, rows):
    row = rows.get(measure.identifier)
    if row is None:
        return None
    if measure.literal:
        # Display precisely the retained literal only when the eligible
        # projected summary still contains it. Important qualifiers (planned,
        # over/around) belong to the label/reading, never silently actuals.
        if measure.literal not in row['summary']:
            return None
        value = measure.literal
    else:
        metrics = [m for m in row['metrics'] if m['label'] == measure.label]
        if len(metrics) != 1:
            return None
        value = _metric_value(metrics[0]['value'], metrics[0]['unit'])
    return (measure.label, value, measure.reading, row) if value else None


def directory_qualifier(path, records, fallback):
    """Do not market a deeper reading whose exact required evidence is gone."""
    plan = PLANS.get(path)
    if plan is None:
        return fallback
    rows = _safe_rows(records)
    if (not all(key in rows for key in plan.headline_requires)
            or not any(lens.identifier in rows for lens in plan.lenses)):
        return fallback
    if any(_metric(plan, measure, rows) is not None for measure in plan.measures):
        return 'Partial profile · executive reading and reported measures'
    return 'Partial profile · focused operating reading'


def _source(row):
    from .mundara_p53 import source_row
    return '<details class="p53-source-line"><summary>Source and reporting basis</summary>'+source_row(row)+'</details>'


def _metric_cards(plan, rows):
    cells = []
    for measure in plan.measures:
        metric = _metric(plan, measure, rows)
        if not metric:
            continue
        label, value, reading, row = metric
        cells.append(
            f'<div class="p54-metric" data-p6-measure="{e(row["id"],quote=True)}"><div class="p54-big">{e(value)}</div>'
            f'<b>{e(label)}</b><small>{e(row["period"])} · {e(row["perimeter"])}</small>'
            f'<p>{e(reading)}</p>{_source(row)}</div>')
    if not cells:
        return '<p class="p51-gap">No eligible quantified measures are available for this executive reading. No industry-level figure substitutes for an enterprise result.</p>'
    return '<section aria-label="Reported executive measures"><h2>Reported measures</h2><div class="p54-profile-metrics">'+''.join(cells)+'</div></section>'


def _lenses(plan, rows, *, overview=False):
    sections = []
    for lens in plan.lenses:
        row = rows.get(lens.identifier)
        if row is None:
            continue
        summary = (f'<h3>{e(lens.label)}</h3><p>{e(lens.reading)}</p>'
                   f'<small>{e(row["perimeter"])} · {e(row["period"])}</small>')
        expanded = (f'<details><summary>Read the disclosed activity</summary><h4>{e(row["title"])}</h4>'
                    f'<p>{e(row["summary"])}</p>{_source(row)}</details>' if overview else
                    f'<h4>{e(row["title"])}</h4><p>{e(row["summary"])}</p>{_source(row)}')
        sections.append(f'<article data-p6-lens="{e(lens.identifier,quote=True)}">{summary}{expanded}</article>')
    return ('<section><h2>'+('How value is created' if overview else 'How the disclosed operating activities work')+
            '</h2><p>Evidence-conditioned operating lenses; these are not an exhaustive or integrated enterprise architecture.</p>'
            '<div class="p51-cards">'+''.join(sections)+'</div></section>' if sections else
            '<p class="p51-gap">No eligible source supports the selected operating lenses.</p>')


def _watch(plan, rows):
    sections = []
    for lens in plan.lenses:
        row = rows.get(lens.identifier)
        if row is None:
            continue
        sections.append(f'<article><p class="kicker">Question to investigate</p><h3>{e(lens.label)}</h3>'
                        f'<p>{e(lens.question)}</p><small>Starting evidence: {e(row["title"])} · {e(row["period"])}</small>{_source(row)}</article>')
    return ('<section><h2>What to watch</h2><p>Analytical questions and evidence gaps, not established enterprise impacts, buying intent or new opportunities.</p>'
            '<div class="p54-watch-grid">'+''.join(sections)+'</div></section>' if sections else
            '<p class="p51-gap">No selected evidence supports a profile-specific watch question at present.</p>')


def _gaps(plan, rows):
    topics = {row['topic'] for row in rows.values()}
    statuses = ''.join(f'<li><strong>{e(label)}:</strong> '+(
        'Scoped evidence connected; completeness unassessed' if topics & domain else 'No selected eligible disclosure')+'</li>'
        for label, domain in DOMAINS)
    return ('<details class="p52-coverage"><summary>Coverage and research still required</summary><ul>'+statuses+
            f'</ul><p>{e(plan.gap)}</p><p>This is a deepened scoped reading, not a completed Enterprise Twin or a calculated coverage score.</p></details>')


def _navigation(path, plan, view):
    from .mundara_p5 import link
    return ('<div class="p54-native-row">'+
            link(path,'inside' if view=='landscape' else 'landscape',text='Explore Inside →' if view=='landscape' else 'Enterprise overview →')+
            link(path,'forces' if view!='forces' else 'inside',text="What's changing" if view!='forces' else 'Operating activities')+
            link(plan.industry,'inside',text='Explore industry operating mechanisms')+
            link(plan.industry,'landscape','enterprises',text='All industry enterprises')+'</div>')


def _section(path, view, plan, rows):
    content = _metric_cards(plan,rows)+_lenses(plan,rows,overview=True) if view == 'landscape' else (
        _lenses(plan,rows) if view == 'inside' else _watch(plan,rows))
    return content+_gaps(plan,rows)+_navigation(path,plan,view)


def _relationship_link(profile, row):
    """Preserve already reviewed provider navigation tied to an actual claim."""
    from . import mundara_experience as experience
    from .mundara_r2 import provider_path
    provider = next((provider for provider, identifier in profile.relationships
                     if identifier == row['id']), None)
    if not provider:
        return ''
    route = provider_path(provider)
    if route not in experience.PLACES or not experience.visitor_link(route):
        return ''
    return '<p>'+experience._link(route, 'Explore '+experience.PLACES[route].title)+'</p>'


def render(path, view, profile, records, lines=()):
    """Native replacement for selected P5.9 scoped public views only."""
    if path not in SCOPED_PATHS or view not in {'landscape','inside','forces'}:
        return None
    rows = _safe_rows(records)
    if not rows:
        return None  # Existing read-only scoped route's fail-closed response.
    plan = PLANS[path]
    from .mundara_p51 import lead
    title = {'landscape':'Overview','inside':'Inside','forces':"What’s changing"}[view]
    headline = (plan.headline if all(key in rows for key in plan.headline_requires) else
                'Currently eligible enterprise disclosures') if view=='landscape' else (
                    'How the reviewed activities work' if view=='inside' else 'What the evidence invites us to investigate')
    body = f'<div data-p6-enterprise="{e(path,quote=True)}" class="p54-profile" style="--brand-accent:#648574">'
    body += lead(profile.name+' · '+title, headline,
                 'Scoped research profile · deepened evidence-backed exploration; not a completed enterprise twin.',
                 profile.art, kind='enterprise')
    body += '<p class="p51-note">Interpretive sector artwork, not a depiction of this organisation’s verified facilities.</p>'
    body += _section(path,view,plan,rows)
    from .mundara_p73_depth import render as role_depth
    body += role_depth(path,view,tuple(rows.values()),lines)
    from .mundara_p75_depth import render as dot_depth
    body += dot_depth(path,view,tuple(rows.values()))
    # All original public disclosures remain reachable and inspectable on every
    # perspective, including records not selected for one executive lens.
    from .mundara_p5 import row_summary
    from .mundara_p53 import source_row, financial_line
    from .mundara_p71_coverage import panel
    body += panel(tuple(rows.values()),lines,path=path,view=view)
    body += '<div id="p71-reviewed-evidence"></div><details><summary>All eligible reviewed disclosures</summary>'+''.join(
        row_summary(row)+_source(row)+_relationship_link(profile,row) for row in rows.values())+'</details>'
    if lines:
        body += '<details><summary>Eligible financial statement lines</summary>'+''.join(
            financial_line(line,fact) for line,fact in lines)+'</details>'
    proof = ''.join(source_row(row) for row in rows.values()) + ''.join(
        financial_line(line,fact) for line,fact in lines)
    return body+'</div>', proof


def provider_context(path, view):
    """Add reading to existing canonical provider route; never replace it.

    The existing directory, router, entitlement and full detail path stay
    authoritative. No cross-industry duplicate is created.
    """
    if path not in PROVIDER_PATHS or view not in {'landscape','inside','forces'}:
        return ''
    from .supabase_identity import public_read
    from .mundara_twin_evidence import published_evidence
    plan = PLANS[path]
    with public_read():
        rows = _safe_rows(published_evidence(path.rsplit('/', 1)[-1], include_r2=True))
    if not rows or not any(lens.identifier in rows for lens in plan.lenses):
        return ''
    headline = plan.headline if all(key in rows for key in plan.headline_requires) else 'Currently eligible provider disclosures'
    from .mundara_p75_depth import render as dot_depth
    return (f'<section data-p6-enterprise="{e(path,quote=True)}" class="p54-section" style="--brand-accent:#648574"><p class="kicker">Evidence-backed executive reading</p>'
            f'<h2>{e(headline)}</h2><p>Deepened scoped reading; not a completed enterprise twin.</p>'
            +_section(path,view,plan,rows)+dot_depth(path,view,tuple(rows.values()))+'</section>')
