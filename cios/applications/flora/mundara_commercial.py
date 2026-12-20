"""Public investigation journeys with handoffs to existing private workspaces."""
from dataclasses import dataclass
from datetime import date
from html import escape
from urllib.parse import urlencode

from . import easyjet_capabilities as aviation, intelligence_presentation as disclosure
from . import mundara_connections as connections, mundara_experience as x, mundara_growth_evidence as evidence

OPPORTUNITIES = '/mundara/opportunities'
GROWTH = '/mundara/growth'
PIPELINE = '/flora/sales/pipeline'

TABS = {
    'funnel': 'My Opportunities', 'programmes': 'Transformation programmes',
    'buying': 'Buying activity', 'pipeline': 'My Pipeline',
    'expiring': 'Contract end dates', 'new': 'Awards, partnerships and integrations',
}

# Register semantics describe what could be published, independent of whether
# any record currently meets the existing public eligibility requirements.
REGISTERS = {
    'buying': (
        ('Public record', 'Buyer', 'Published revision', 'Stated date', 'Stage'),
        'No approved buyer-confirmed notices are available for this selection.',
        'A current notice needs a named buyer, publication date and buying stage.',
    ),
    'expiring': (
        ('Contract', 'Contracting authority', 'Stated end date', 'Status'),
        'No eligible contract expiry records are available for this selection.',
        'An end date needs explicit published support. Renewal and extension dates require their own evidence.',
    ),
    'new': (
        ('Announcement', 'Reporting organisation', 'Announcement date', 'Record type'),
        'No eligible contract awards, partnerships or integrations are available for this selection.',
        'An integration establishes a disclosed service connection. A contract award requires evidence of an actual award.',
    ),
}


@dataclass(frozen=True)
class Announcement:
    industry: str
    title: str
    organisation: str
    kind: str
    statement: disclosure.Statement


ANNOUNCEMENT_INDUSTRIES = {'easyjet-channel': 'aviation'}
EXPIRY_TABS = {'expiring' if years == evidence.DEFAULT_EXPIRY_HORIZON else f'expiring-{years}': years
               for years in evidence.EXPIRY_HORIZONS}


def _announcements():
    # The existing Aviation projection enforces the expected identity, source
    # revision, disclosure permission and withdrawal before publication.
    if statement := aviation.fact(aviation._data(), 'AV-CHAT'):
        yield 'easyjet-channel', Announcement(
            'aviation', 'Travel discovery channel', 'easyJet',
            'Product integration', statement,
        )


def sectors():
    return {path.rsplit('/', 1)[-1]: (path, place.title)
            for path, place in x.PLACES.items() if place.parent == x.ROOT}


def valid_selection(selection):
    selected_tab = selection.get('tab', 'funnel')
    tab = 'expiring' if selected_tab in EXPIRY_TABS else selected_tab
    industry = selection.get('industry', '')
    record = selection.get('record')
    available = sectors()
    fact = evidence.RECORDS.get(record)
    return (tab in TABS and (industry == '' or industry in available)
            and (not industry or tab in REGISTERS or tab == 'programmes')
            and (record is None or (
                tab == 'programmes' and record in available and record in connections.QUALIFICATION
                and industry in {'', record}) or (
                tab == 'new' and record in ANNOUNCEMENT_INDUSTRIES
                and industry in {'', ANNOUNCEMENT_INDUSTRIES[record]}) or (
                fact is not None and fact.valid_tab(tab) and industry in {'', fact.industry, fact.service_category})))


def url(tab, industry='', record='', *, years=evidence.DEFAULT_EXPIRY_HORIZON):
    args = {'tab': f'expiring-{years}' if tab == 'expiring' and years != evidence.DEFAULT_EXPIRY_HORIZON else tab}
    if industry:
        args['industry'] = industry
    if record:
        args['record'] = record
    return OPPORTUNITIES + '?' + urlencode(args)


def _filter(tab, industry, available, years=evidence.DEFAULT_EXPIRY_HORIZON):
    options = [('', 'All industries'), *((key, title) for key, (_, title) in available.items())]
    choices = ''.join(f'<option value="{escape(key)}"{" selected" if industry == key else ""}>'
                      f'{escape(label)}</option>' for key, label in options)
    horizon = f'<input type="hidden" name="tab" value="{tab}">'
    if tab == 'expiring':
        options = ''.join(f'<option value="{key}"{" selected" if value == years else ""}>{value}</option>'
                          for key, value in EXPIRY_TABS.items())
        horizon = f'<label for="expiry-years">Years ahead</label><select id="expiry-years" name="tab">{options}</select>'
    return (f'<form class="commercial-filters" method="get" action="{OPPORTUNITIES}">'
            f'<div class="commercial-sector">'
            f'<label for="commercial-industry">Industry</label><select id="commercial-industry" name="industry">{choices}'
            f'</select>{horizon}</div><button type="submit">Apply filter</button>{x._link(url(tab), "Clear filter")}</form>')


def _funnel():
    stages = (
        ('H3', 'Emerging demand', 'Explore evidenced pressures that could become commercially relevant.', x.ROOT+'?view=opportunities'),
        ('H2', 'Shaping', 'Review programme research and validate the decision with the responsible organisation.', url('programmes')),
        ('H1', 'Active buying', 'Check for explicit buyer evidence and a current procurement route.', url('buying')),
        ('Live', 'Active pursuits', 'Continue to the protected workspace for accepted pursuits.', url('pipeline')),
    )
    return '<div class="po-board" aria-label="Opportunity funnel">'+''.join(
        f'<article class="po-stage"><div class="po-stage-label"><p class="kicker">{stage}</p><h2>{label}</h2></div>'
        f'<div class="po-lane"><p>{desc}</p>{x._link(href, "Explore "+label.lower())}</div></article>'
        for stage, label, desc, href in stages
    )+'</div><h2>Public programme and buying evidence</h2><p>Research questions, published buying activity and private pursuits have separate routes.</p>'


def _investigations(industry, available):
    rows = []
    for key, (_, name) in available.items():
        if key in connections.QUALIFICATION and industry in {'', key}:
            title, question, _, _ = connections.QUALIFICATION[key]
            rows.append((title, url('programmes', industry, key), f'{name} · {question}'))
    content = x._deck(rows) if rows else '<p>No investigation is available for this industry.</p>'
    return '<h2>Explore open research questions</h2><p>Each question links to its industry context and evidence requirements.</p>' + content


def _detail(key, industry, available):
    path, name = available[key]
    title, question, checks, view = connections.QUALIFICATION[key]
    body = (
        '<article class="commercial-detail"><p class="kicker">Research question · '+escape(name)+'</p>'
        f'<h2>{escape(question)}</h2>{x._flow("Confirm scope", "Check dated evidence", "Establish buying intent")}'
        '<details><summary>Evidence to verify</summary>'
        f'<p>{escape(checks)}</p><p>Buyer, budget and award remain unconfirmed.</p></details>'
        '</article><div class="warm-links">'
        + x._link(path+'?view='+view, 'Explore the supporting perspective')
        + (x._link(x._topic_url('opportunities', 'qualification', path), 'Open the industry investigation')
           if x.commercial_navigation() else '')
        + x._link(url('buying', key), 'Check buying activity')
        + x._link(url('programmes', industry), 'Return to programme research')
        + '</div>'
    )
    return title, body


def _announcement_detail(key, industry, announcements):
    back = '<p>'+x._link(url('new', industry), 'Return to announcements')+'</p>'
    item = announcements.get(key)
    if item is None:
        return 'Announcement unavailable', '<p>No eligible public evidence is available for this record.</p>'+back
    body = ('<article class="commercial-detail">'
            f'<p class="kicker">{escape(item.kind)} · {escape(item.organisation)}</p>'
            + disclosure.render(item.statement)
            + '<p>This announcement establishes a service integration. Contract award, terms and buying intent remain unconfirmed.</p></article>'
            + '<p>'+x._link(x.AVIATION+'/easyjet', 'Explore easyJet')+'</p>'
            + ('<p>'+x._link('/mundara/workspace/growth?view=shape', 'Review research hypotheses')+'</p>' if x.commercial_navigation() else '')+back)
    return item.title, body


def _source_detail(tab, industry, key, record, review, years):
    back = '<p>'+x._link(url(tab, industry, years=years), 'Return to the register')+'</p>'
    if record is None:
        return 'Public record unavailable', '<p>No eligible source is available for this record.</p>'+back
    from .mundara_assurance import describe
    scope = record.stage_label(date.today()) + ' · ' + record.organisation
    timing = []
    if record.buyer_context:
        timing.append('<p>Buyer classification · '+escape(record.buyer_context)+'</p>')
    if record.deadline:
        timing.append(f'<p>Published {escape(record.deadline_kind)} date · {escape(record.deadline)}</p>')
    if record.end_date:
        timing.append(f'<p>Stated contract end · {escape(record.end_date)}</p>')
    sector = sectors()[record.industry][0]
    links = (x._link(record.source_url, record.source_title) + ' · ' +
             x._link(record.evidence_url, 'Published notice or original'))
    body = (
        '<article class="commercial-detail"><p class="kicker">' + escape(scope) + '</p>'
        f'<p>Published revision · {escape(record.published)}</p><p>{escape(record.summary)}</p>'
        + ''.join(timing) + describe(review)
        + '<details><summary>Sources and scope</summary><p>' + links + '</p><p>' + escape(record.locator)
        + '</p><p style="overflow-wrap:anywhere">Revision '+escape(record.original_sha256)+'</p><p>This dated public evidence does not establish a qualified pursuit. '
        'Check the buyer publication for subsequent amendments.</p></details></article>'
        + '<p>' + (x._link(sector+'?view=opportunities', 'Explore this industry’s commercial context')
                   if x.commercial_navigation() else x._link(sector, 'Explore this industry')) + '</p>'+back
    )
    return record.title, body


def _public_rows(tab, industry, records, reviews, years):
    rows = []
    for key, row in evidence.selected_records(records, tab, industry, years=years):
        stage = reviews[key].disposition + ' · ' + row.stage_label(date.today())
        values = {
            'buying': (row.organisation, row.published, row.deadline or '—', stage),
            'expiring': (row.organisation, row.end_date, stage),
            'new': (row.organisation, row.published, stage),
        }[tab]
        cells = ''.join(f'<td>{escape(value)}</td>' for value in values)
        rows.append(f'<tr><th scope="row">{x._link(url(tab, industry, key, years=years), row.title)}</th>{cells}</tr>')
    return ''.join(rows)


def _register(tab, title, industry, available, announcements, records, reviews, years):
    headings, empty, rule = REGISTERS[tab]
    caption = available[industry][1] if industry else 'All industries'
    cells = ''.join(f'<th scope="col">{heading}</th>' for heading in headings)
    rows = _public_rows(tab, industry, records, reviews, years)
    if tab == 'new':
        for key, item in announcements.items():
            if industry and industry != item.industry:
                continue
            rows += ('<tr><th scope="row">'+x._link(url('new', industry, key), item.title)+'</th>'
                     + ''.join(f'<td>{escape(value)}</td>' for value in
                               (item.organisation, item.statement.period, item.kind))+'</tr>')
    related = [(url(tab, row.industry, key, years=years), row.title, row.buyer_context)
               for key, row in evidence.selected_records(records, tab, '', years=years)
               if industry and industry == row.service_category and industry != row.industry]
    relevance = ''
    if related:
        relevance = ('<details><summary>Related purchases by other sectors</summary>'
                     '<p>Service category only. These records count once under the buyer’s sector.</p>'
                     + ''.join('<p>'+x._link(href, name)+' · '+escape(scope)+'</p>'
                               for href, name, scope in related) + '</details>')
    scope = ''
    if tab == 'expiring':
        through = evidence.expiry_window(date.today(), years)
        scope = (f'<p>Stated end dates through <time>{through}</time>. '
                 'Check amendments, extensions and successor notices before treating a date as a buying signal.</p>')
    return (_filter(tab, industry, available, years) + scope +
            f'<div class="commercial-register" role="region" aria-label="{title}" tabindex="0"><table class="fiscal-table">'
            f'<caption>{escape(caption)} · {rows.count("<tr>")} records</caption><thead><tr>{cells}</tr></thead><tbody>'
            + (rows or f'<tr><td colspan="{len(headings)}">{empty}</td></tr>')
            + '</tbody></table></div>' + relevance
            + f'<details><summary>Publication criteria</summary><p>{rule}</p></details>'
            '<p>'+x._link(url('programmes', industry), 'Explore related research questions')+'</p>')


def content(selection):
    """Render only public context and links. The Pipeline owner handles access and mutations."""
    if not valid_selection(selection):
        return 'Commercial view unavailable', '<p>Choose an industry or register from the navigation.</p>', []
    selected_tab = selection.get('tab', 'funnel')
    tab = 'expiring' if selected_tab in EXPIRY_TABS else selected_tab
    industry = selection.get('industry', '')
    record = selection.get('record')
    available = sectors()
    workspace = x.commercial_navigation()
    labels = TABS if workspace else {**TABS, 'funnel': 'Public commercial evidence'}
    nav = [(url(key, industry if key in REGISTERS or key == 'programmes' else ''),
            label, key == tab) for key, label in labels.items() if workspace or key != 'pipeline']
    title = labels[tab]
    from .mundara_assurance import HOLD, rollup
    available_records = evidence.published_records()
    reviews = {review.key: review for review in rollup(available_records, date.today())}
    records = {key: available_records[key] for key in reviews if tab != 'expiring' or reviews[key].disposition != HOLD}
    years = EXPIRY_TABS.get(selected_tab, evidence.DEFAULT_EXPIRY_HORIZON)
    if record in evidence.RECORDS:
        title, body = _source_detail(tab, industry, record, records.get(record), reviews.get(record), years)
    elif tab == 'new':
        announcements = dict(_announcements())
        if record:
            title, body = _announcement_detail(record, industry, announcements)
        else:
            body = _register(tab, title, industry, available, announcements, records, reviews, years)
    elif record:
        title, body = _detail(record, industry, available)
    elif tab == 'funnel':
        from .mundara_assurance import overview
        body = (_funnel() if workspace else '') + overview(public=not workspace)
    elif tab == 'pipeline':
        body = ('<p>Personal pursuits and Pipeline actions belong to the protected workspace.</p>'
                '<div class="warm-links">' + x._link(PIPELINE, 'Open My Pipeline') +
                x._link('/flora/offers', 'Open My offers') + '</div>')
    elif tab == 'programmes':
        published = x._deck([(row.title, url(tab, industry, key), row.organisation + ' · ' + reviews[key].disposition)
                             for key, row in evidence.selected_records(records, tab, industry)])
        publications = '<h2>Published programmes and changes</h2>'+published if published else ''
        body = _filter(tab, industry, available) + publications + (_investigations(industry, available) if workspace else '')
    else:
        body = _register(tab, title, industry, available, {}, records, reviews, years)
    if not workspace and tab == 'pipeline':
        body = '<p>Sign in to see your private Pipeline.</p>'
    return title, body, nav
