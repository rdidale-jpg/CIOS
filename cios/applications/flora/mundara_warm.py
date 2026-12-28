"""Warm Artwork Edition compositions over the existing Flora public owners."""
from dataclasses import dataclass
from datetime import date
from html import escape as e
from pathlib import Path
from urllib.parse import urlencode
import json

from . import mundara_commercial as commercial, mundara_experience as x
from .mundara_investment import DOCUMENTS, investment
from .mundara_views import _money

OPPORTUNITIES = commercial.OPPORTUNITIES
PROFILE = '/mundara/profile'
EDITION = '/mundara/editions'
GALLERY = x.ROOT
PAGES = frozenset((OPPORTUNITIES, PROFILE, EDITION, commercial.GROWTH, '/mundara/scenarios', '/mundara/how-mundara-knows', '/mundara/membership', '/mundara/compare'))
EDITIONS = {
    'weekly': ('9–15 November 2026', date(2026,11,9), date(2026,11,15)),
    'monthly': ('November 2026', date(2026,11,1), date(2026,11,30)),
    'previous': ('2–8 November 2026', date(2026,11,2), date(2026,11,8)),
    'october': ('October 2026', date(2026,10,1), date(2026,10,31)),
    '16-november': ('16–22 November 2026', date(2026,11,16), date(2026,11,22)),
}
STORY_IDS = ('gdp','grid','airline','fiscal','lloyds-investment')
PROFILE_SECTIONS = (
    ('Topics to prioritise', 'Use the available UK topics to focus a reading session.', GALLERY+'?view=forces'),
    ('Industries to prioritise', 'Browse the country industry gallery and switch sectors.', GALLERY),
    ('News preferences', 'Choose an edition frequency for this session.', EDITION),
    ('My organisation', 'Open the private workspace to manage organisation details.', '/flora/offers/company'),
    ('My offers', 'Open the existing private offers workspace.', '/flora/offers'),
    ('My saved pursuits', 'Open the existing private Pipeline.', '/flora/sales/pipeline'),
)


@dataclass(frozen=True)
class Story:
    key: str
    title: str
    published: date
    sector: str
    art: str
    value: str
    basis: str
    summary: str
    question: str
    destination: str
    evidence: str
    connections: tuple[tuple[str, str, str], ...]


def _stories():
    from . import leadership_agenda as agenda, visual_v2
    from .easyjet_capabilities import _data, fact
    from .mundara_fiscal import observations
    data = visual_v2.basis()
    if agenda.fingerprint(data) == agenda._pins().get('existing_economy'):
        growth = data['growth']
        source = next(row for row in data['sources'] if row['id'] == growth['source_id'])
        yield Story('gdp','Services led UK growth',date.fromisoformat(source['publication_date']),
                    'UK economy','home',f"{growth['value_pct']:.1f}%",growth['period']+' vs '+growth['comparison'],
                    'UK real GDP rose against the previous three months. Services led the change.',
                    'Which customer markets changed with services activity?',GALLERY+'?topic=economy',x._sources([source]), (
                        ('Fiscal history', _fiscal_url('gdp'), 'Compare nominal calendar-year output without mixing growth measures'),
                        ('UK forces', GALLERY+'?view=forces&topic=economic', 'Trace demand changes without inferring a company outcome'),
                    ))
    company, policy = investment(public=True)
    if company:
        yield Story('grid','National Grid increased investment in its UK electricity segments',
                    date.fromisoformat(DOCUMENTS['nrg-ng-h127']['publication_date']), 'Energy & Utilities','energy',
                    _money(company['uk']), 'Six months to 30 September 2026',
                    'Transmission accounted for most of the reported increase across the two UK electricity segments.',
                    'Which network milestones changed, and who depends on them?',x.GRID,x._evidence(company, policy, public=True), (
                        ('Energy & Utilities', x.ENERGY+'?view=inside', 'Explore network delivery and operating economics'),
                        ('National Grid tools', x.GRID+'?view=tools&back=landscape.investment', 'Investigate the evidence behind the investment view'),
                    ))
    item = fact(_data(),'AV-CHAT')
    if item:
        yield Story('airline','easyJet adds a travel discovery channel',date(2026,10,5),'Commercial Aviation','aviation',
                    '',item.period,item.text,'What would demonstrate additional bookings or a change in acquisition cost?',
                    x.AVIATION+'/easyjet',x.presentation.render(item,compact=True), (
                        ('Commercial Aviation', x.AVIATION+'?view=forces', 'Compare external demand and distribution pressures'),
                        ('Aviation analytical tools', x.AVIATION+'?view=tools&back=landscape.economics', 'Test related industry assumptions'),
                    ))
    fiscal = observations().get('deficit')
    if fiscal:
        values, source = fiscal
        yield Story('fiscal', 'Compare the annual public borrowing figures', date.fromisoformat(source['publication_date']),
                    'UK economy', 'uk', f'£{values[-1]:,.1f}bn', '2025 calendar year · current prices',
                    'The November ONS release provides comparable borrowing observations across the retained calendar years.',
                    'What other evidence would connect national borrowing to a particular department or policy?',
                    _fiscal_url('deficit'), x._sources([{**source, 'locator': 'J5II · annual observations · November 2026 release'}]), (
                        ('Central Government', x.connected.GOV+'?view=inside', 'Follow budget context into public delivery'),
                        ('UK fiscal tools', GALLERY+'?view=tools&back=landscape.fiscal-deficit', 'Investigate the evidence and return to borrowing'),
                    ))


def _edition_url(edition, story=None):
    args = {'period': edition}
    if story:
        args['story'] = story
    return EDITION + '?' + urlencode(args)


def _tabs(items):
    return '<nav class="warm-tabs" aria-label="Contextual navigation">' + ''.join(x._link(*item) for item in items) + '</nav>'


def _panel(title, body):
    return f'<main class="warm-panel" id="content" tabindex="-1"><h1>{e(title)}</h1>{body}</main>'


def _workspace(title, body, items, *, label='Personal workspace'):
    links = ''.join(x._link(*item) for item in items)
    return f"""<div class="warm-workspace">
    <aside class="left" aria-label="Workspace navigation">{x._art("uk")}
    <p class="kicker">{e(label)}</p><nav aria-label="Contextual navigation">{links}</nav></aside>
    {_panel(title, body)}</div>"""


def _cover(edition_label):
    return f"""<header class="hero weekly-cover">{x._art('home')}<div class="weekly-cover-copy">
    <span class="weekly-date"><strong>Research archive</strong><br>{e(edition_label)}</span>
    <div><h1>Groe Today</h1><p>Understand the changes that matter</p></div></div></header>"""


def _story_tile(story, edition):
    return (f'<a class="heat-tile" href="{e(_edition_url(edition,story.key),quote=True)}">'
            f'<time datetime="{story.published.isoformat()}">{story.published:%d %b %Y}</time> · {e(story.sector)}'
            f'<h3>{e(story.title)}</h3><p>{e(story.summary)}</p></a>')


STORY_CONTEXT = {
    'gdp': ('Services led the reported growth. Compare output by activity before applying the national rate to a customer market. '
            'The GDP growth observation and the current-price industry weights describe different measures and periods.'),
    'grid': ('Transmission accounted for most of the increase in the two reported UK electricity segments. '
             'Assess the milestones for the affected network before inferring new capacity or wider UK investment.'),
    'airline': ('A new discovery channel changes the booking path. Check completed bookings and acquisition cost to assess whether '
                'it attracts additional demand or shifts customers between channels.'),
    'fiscal': ('Compare borrowing on the same calendar-year basis. A movement in national borrowing does not identify a change in '
               'a specific department’s budget or a new procurement commitment.'),
}


def _retained_developments():
    from .mundara_twin_evidence import published_evidence

    choices = (
        ('lloyds', 'ie1-bank-investment', x.BANKING + '/lloyds?view=forces'),
        ('easyjet', 'ie1-air-recovery', x.AVIATION + '/easyjet?view=inside'),
        ('defra', 'ie1-rpa-closure', x.connected.DEFRA + '?view=inside'),
    )
    items = []
    for enterprise, finding, destination in choices:
        for row in published_evidence(enterprise, include_r2=False):
            if row['id'] == finding:
                items.append((row, destination))
                break
    return sorted(items, key=lambda item: item[0]['date'], reverse=True)


def _development(row, *, art=None):
    published = date.fromisoformat(row['date'])
    copy = (
        f'<time datetime="{published.isoformat()}">{published:%d %B %Y}</time>'
        f'<h3>{e(row["title"])}</h3><p>{e(row["summary"])}</p>'
    )
    if art:
        copy = f'<div class="ed-feature">{x._art(art)}<div class="ed-feature-copy">{copy}</div></div>'
    return (
        f'<article>{copy}'
        f'<details><summary>Source and reporting basis</summary><p>{e(row["period"])} · '
        f'{e(row["perimeter"])} · {e(row["locator"])}</p>'
        f'<p>{x._link(row["url"], row["source_title"])}</p>'
        f'<p>Reviewed revision <code>{e(row["revision"])}</code></p></details></article>'
    )


def _news_rail(edition):
    archive = [('weekly','Latest reviewed week'),('16-november','16–22 November'),
               ('monthly','November 2026'),('previous','2–8 November'),('october','October 2026')]
    return ('<aside class="p5-rail" aria-label="News editions"><h2>News</h2><nav class="p5-perspectives">'
            + x._link('/', 'Today') + ''.join(x._link(_edition_url(key),label,key==edition) for key,label in archive)
            + x._link('/#upcoming','Published timetable') + x._link(GALLERY+'?topic=economy','Explore UK economy')
            + '</nav></aside>')


def _news_layout(title, edition, body):
    return x._document(title, '<div class="p5-layout">'+_news_rail(edition)
                       +'<main class="centre public-main p5-main" id="content" tabindex="-1">'+body+'</main></div>', '/', warm=True)


def _public_news(edition, available, coming, *, today=False, industry=None, personal="", preferences="", headers=None):
    """Read-only editorial hierarchy over publication dates, not simulated news."""
    from datetime import timedelta
    label,start,end=EDITIONS[edition]
    entries=[]
    for story in available:
        target_edition = next((key for key in ('16-november','weekly','previous','october','monthly')
                               if EDITIONS[key][1] <= story.published <= EDITIONS[key][2]), None)
        if not target_edition:
            continue
        if not today and not start<=story.published<=end:
            continue
        route=_edition_url(target_edition if today else edition,story.key)
        entries.append((story.published,story.art,story.title,story.summary,story.sector,route,story.destination))
    for row,destination in _retained_developments():
        published=date.fromisoformat(row['date'])
        if not today and not start<=published<=end:
            continue
        detail=_edition_url('october','lloyds-investment') if row['id']=='ie1-bank-investment' else destination
        art='lloyds' if row['id']=='ie1-bank-investment' else 'easyjet' if row['id']=='ie1-air-recovery' else 'warm-government'
        entries.append((published,art,row['title'],row['summary'],'Enterprise development',detail,destination))
    entries.sort(key=lambda row:row[0],reverse=True)
    def sector_key(item):
        destination = item[-1].split('?')[0]
        return next((key for key, (_, route, *_) in GALLERY_TARGETS.items()
                     if destination == route or destination.startswith(route+'/')), None)

    def card(item, featured=False):
        when,art,title,summary,sector,route,destination=item
        return (f'<article class="p53-news-card{" p51-news-lead" if featured else ""}">{x.mundara_p51.image(art)}<div>'
                f'<time datetime="{when.isoformat()}">{when:%d %B %Y} · {e(sector)}</time>'
                f'<h{"2" if featured else "3"}>{x._link(route,title)}</h{"2" if featured else "3"}><p>{e(summary)}</p>'
                f'<p>{x._link(route,"Read the analysis")} · {x._link(destination,"Explore the context")}</p></div></article>')
    if not today:
        body='<header class="p51-title"><h1>'+e(label)+'</h1><p>Reviewed research, not live news.</p></header>'
        if entries:
            weeks={}
            for item in entries:
                week=item[0]-timedelta(days=item[0].weekday())
                weeks.setdefault(week,[]).append(item)
            for week,items in weeks.items():
                body+=f'<section id="week-{week:%d-%b}"><h2>{week:%d %B}–{week+timedelta(days=6):%d %B}</h2><div class="p53-news-cards">'+''.join(card(r) for r in items)+'</div></section>'
        else:
            body+='<p>No eligible reviewed developments are available in this edition.</p>'
        return _news_layout(label,edition,body+'<section id="upcoming">'+coming+'</section>')

    names = {key: title for key,title,*_ in _gallery_rows() if key in GALLERY_TARGETS}
    selected = [item for item in entries if not industry or sector_key(item)==industry]
    latest = max((item[0] for item in selected), default=None)
    mission = x.personal_mission()
    if mission and not industry:
        from .mundara_profile import relevance
        selected.sort(key=lambda row: -relevance(mission,row[4],row[2],row[3]))
    from . import mundara_p54
    context = ''
    if industry:
        _,route,anchor,anchor_route,_ = GALLERY_TARGETS[industry]
        links = x._link(route,'Explore '+names[industry])+x._link(route+'?view=inside','Inside '+names[industry])+x._link(anchor_route,anchor)
        if industry in {'banking','aviation'}:
            links += x._link(route+'?view=landscape&topic=enterprises','All enterprises')
            links += ''.join(x._link(path,profile.name) for path,profile,_,_ in x.mundara_p53.available(route))
        context = '<div class="p54-filter-context"><div class="p53-profile-links">'+links+'</div></div>'
    # Retain native archive and signed-in briefing below the editorial desk.
    archive = '<details class="eng-archive"><summary>Browse the dated editions</summary><ul>'+''.join(
        '<li>'+x._link(_edition_url(key),name)+'</li>' for key,(name,_,_) in sorted(EDITIONS.items(),key=lambda pair:pair[1][1],reverse=True))+'</ul></details>'
    # Native retained enterprise developments carry their subject industry.
    selected=[(*item[:4],names.get(sector_key(item),item[4]) if item[4]=='Enterprise development' else item[4],*item[5:]) for item in selected]
    from . import mundara_atlas as atlas
    coverage = atlas.world(names, GALLERY_TARGETS, selected=industry, headers=headers)
    body=mundara_p54.news_front(selected, available, names, GALLERY_TARGETS, industry,
        lambda key: EDITION+'?'+urlencode({'period':'weekly','industry':key}),context,
        personal=personal,preferences=preferences,coming=coming,archive=archive,
        atlas_intro=coverage.intro, atlas_desk=coverage.desk, explored=coverage.explored,
        atlas_counts=coverage.map_counts, atlas_links=coverage.links, atlas_dates=coverage.map_dates)
    body+=coverage.cards
    body+=atlas.ask(GALLERY_TARGETS[industry][1] if industry else '/', 'landscape', headers)
    return x._document('Insight Atlas','<div class="p5-layout" data-p5-layout="news-front"><main class="p5-main" id="content" tabindex="-1">'+body+'</main></div>','/',warm=True)


def editorial(edition='weekly', story_id=None, industry=None, headers=None):
    label, start, end = EDITIONS[edition]
    available = tuple(_stories())
    rows = sorted((row for row in available if start <= row.published <= end), key=lambda row: row.published, reverse=True)
    if story_id == 'lloyds-investment':
        retained = next(((row,destination) for row,destination in _retained_developments()
                          if row['id']=='ie1-bank-investment' and start <= date.fromisoformat(row['date']) <= end), None)
        if not retained:
            return x._document('Story unavailable', _cover(label)+_panel('Story unavailable', x._link(_edition_url(edition),'Return to the edition')), '/', warm=True)
        row,destination = retained
        body = ('<div class="p54-news p54-story"><p>'+x._link(EDITION+'?period=weekly&industry=banking','← Back to Banking news')+'</p>'
                f'<p class="kicker">Banking · {date.fromisoformat(row["date"]):%d %B %Y}</p><h1>{e(row["title"])}</h1><p>{e(row["summary"])}</p>'
                '<details><summary>Source and reporting basis</summary>'+x.mundara_p53.source_row(row)+'</details>'
                '<section class="p54-section"><h2>Explore the context</h2><p>'+x._link(destination,'Lloyds · What’s changing')+' · '+x._link(x.BANKING,'UK Banking')+' · '+
                x._link(x.BANKING+'/lloyds?view=inside&topic=economics','Lloyds economics')+' · '+
                x._link(x.BANKING+'/lloyds?view=inside&topic=technology-change','Technology & transformation')+'</p></section><p>'+x._link(_edition_url(edition),'Return to the edition')+'</p></div>')
        return _news_layout(row['title'],edition,body)
    if story_id:
        story = next((row for row in rows if row.key == story_id), None)
        if story is None:
            return x._document('Story unavailable', _cover(label)+_panel('Story unavailable', x._link(_edition_url(edition),'Return to the edition')), '/', warm=True)
        key=next((key for key,(_,route,*_) in GALLERY_TARGETS.items() if story.destination.split('?')[0]==route or story.destination.startswith(route+'/')),None)
        back=EDITION+'?'+urlencode({'period':'weekly','industry':key}) if key else '/'
        body = '<div class="p54-news p54-story"><p>'+x._link(back,'← Back to Groe Today')+'</p>'
        body += f'<p class="kicker">{e(story.sector)} · {story.published:%d %B %Y}</p><h1>{e(story.title)}</h1>'
        if story.value:
            body += f'<div class="p54-big">{e(story.value)}</div><p class="p54-note">{e(story.basis)}</p>'
        body += f'<p>{e(story.summary)}</p><section class="p54-section"><h2>What to investigate</h2><p>{e(story.question)}</p><p>{e(STORY_CONTEXT[story.key])}</p></section>'
        body += f'<details><summary>Source and reporting basis</summary>{story.evidence}</details>'
        body += '<section class="p54-section"><h2>Follow the story</h2><p>'+x._link(story.destination,'Explore the subject')+'</p>'+x.public_deck(story.connections)+'</section><p>'+x._link(_edition_url(edition),'Return to the edition')+'</p></div>'
        return _news_layout(story.title,edition,body)
    personal = ''
    if x.commercial_navigation():
        personal = ('<section class="eng-personal"><h2>Your commercial briefing</h2>'
                    '<p>Private priorities and saved pursuits are available in your workspace.</p><div class="warm-links">'
                    + x._link(OPPORTUNITIES, 'My Opportunities') + x._link('/flora/sales/pipeline', 'My Pipeline')
                    + x._link(PROFILE, 'My Profile') + '</div><h3>Priority investigations</h3><p>'
                    + x._link(OPPORTUNITIES+'?tab=programmes', 'Browse public programme research')
                    + '</p><h3>Buying milestones</h3><p>'
                    + x._link(OPPORTUNITIES+'?tab=buying', 'Inspect the buying evidence coverage') + '</p></section>')
    preferences = (x._link(PROFILE+'?section=display', 'Configure news preferences')
                   if x.commercial_navigation() else '')
    milestone = ''
    try:
        sector = x.PLACES[x.BANKING]
        facts = x._industry_facts(x.BANKING, sector, x.ECONOMIC_MODELS['banking'], 'forces')
        item = next((row for row in facts if 'PRA' in row.text and 'March 2027' in row.text), None)
    except (OSError, ValueError, KeyError):
        item = None
    if item:
        milestone = '<h3>March 2027 · PRA incident and third-party reporting</h3>' + x.presentation.render(item,compact=True)
    coming = '<div class="heat-diary"><h2>Published timetable</h2>' + milestone + '</div>' if milestone else ''
    if edition == 'weekly' or not x.signed_in():
        return _public_news(edition,available,coming,today=edition=='weekly', industry=industry, personal=personal, preferences=preferences, headers=headers)
    title = 'Monthly archive' if edition in {'monthly','october'} else 'Weekly archive'
    edition_options = (('weekly','Weekly'),('monthly','Monthly'),('previous','Previous week'),('october','Previous month'))
    options = ''.join(
        f'<a href="{e(_edition_url(key),quote=True)}"'+(' aria-current="page"' if key==edition else '')+
        f'><strong>{caption}</strong><small>{e(EDITIONS[key][0])}</small></a>'
        for key,caption in edition_options
    )
    primary = f'<nav class="eng-edition-tabs" aria-label="Intelligence editions">{options}</nav>'
    mission = x.personal_mission()
    if mission:
        from .mundara_profile import relevance
        rows.sort(key=lambda row: -relevance(mission, row.sector, row.title, row.summary))
    if rows:
        lead, *secondary = rows
        feature = (f'<article class="eng-lead-column">{x._art(lead.art)}'
                   f'<a class="heat-tile eng-feature-lead" href="{e(_edition_url(edition,lead.key),quote=True)}">'
                   f'<small>{lead.published:%d %b %Y} · {e(lead.sector)}</small><h3 class="heat-title">{e(lead.title)}</h3>'
                   f'<strong class="heat-value">{e(lead.value)}</strong><p>{e(lead.basis)}</p><p>{e(lead.summary)}</p>'
                   '<span>Read the analysis →</span></a>'
                   f'<p><strong>Why it matters.</strong> {e(STORY_CONTEXT[lead.key])}</p></article>')
        supporting = ''.join(_story_tile(row,edition) for row in secondary)
        if not secondary:
            related = []
            for row in available:
                if row.published < start:
                    archive_key = next((key for key, (_, first, last) in EDITIONS.items() if first <= row.published <= last), None)
                    if archive_key:
                        related.append(_story_tile(row,archive_key))
            supporting = ('<h3>From earlier editions</h3>'+''.join(related) if related else
                          '<p class="heat-tile">No other dated releases are available in this view.</p>')
        top = '<div class="eng-top-stories">'+feature+'<div class="eng-side-stories">'+supporting+'</div></div>'
    else:
        top = '<p>No eligible dated stories remain in this edition.</p>'
    retained = [(row,destination) for row,destination in _retained_developments() if start <= date.fromisoformat(row['date']) <= end]
    if retained:
        top += '<section><h2>Reviewed enterprise developments</h2>'
        for row,destination in retained:
            top += _development(row)
            if row['id']=='ie1-bank-investment':
                top += '<p>'+x._link(_edition_url(edition,'lloyds-investment'),'Read the Lloyds analysis')+'</p>'
        top += '</section>'
    edition_archive = sorted(EDITIONS.items(), key=lambda item: item[1][1], reverse=True)
    archive = '<details class="eng-archive"><summary>Browse the dated editions</summary><ul>' + ''.join(
        '<li>'+x._link(_edition_url(key), name, key == edition)+'</li>'
        for key, (name, _, _) in edition_archive
    )+'</ul></details>'
    body = f"""<main class="warm-panel" id="content" tabindex="-1"><section id="this-week">
    <div class="eng-edition"><div class="eng-edition-head"><h2>Intelligence editions</h2>{preferences}</div>
    {primary}<p><small>Selected, dated research. This archive is updated through reviewed editions.</small></p></div>
    <p class="kicker">UK edition · {e(label)}</p><h2>{title}</h2>{top}{personal}
    {coming}{archive}</section></main>"""
    return x._document('Groe Today',_cover(label)+body,'/',warm=True)

GALLERY_FILE = Path(__file__).with_name('mundara_art') / 'warm-gallery.json'
GALLERY_TARGETS = {
    'aviation': ('aviation', x.AVIATION, 'easyJet', x.AVIATION+'/easyjet', 'Reference enterprise'),
    'banking': ('warm-banking', x.BANKING, 'Lloyds Banking Group', x.BANKING+'/lloyds', 'Reference enterprise'),
    'central-government': ('warm-government',x.connected.GOV,'Defra',x.connected.DEFRA,'Reference department · limited evidence'),
    'technology': ('warm-technology',x.connected.TECH,'Arm',x.connected.ARM,'Eight technology districts'),
    'telecommunications': ('warm-telecom',x.TELECOM,'BT Group',x.connected.BT,'Reference operator · limited evidence'),
    'energy-utilities': ('energy', x.ENERGY, 'National Grid', x.GRID, 'Electricity network investment'),
}


def _gallery_rows():
    return json.loads(GALLERY_FILE.read_text(encoding='utf-8'))


def valid_gallery(selection):
    domains = {row[2] for row in _gallery_rows()}
    return (selection.get('domain','') in domains | {''}
            and selection.get('coverage','') in {'','developed','planned'}
            and len(selection.get('find','')) <= 80)


def country_heading(path, name, current, *, banner='', editorial=False):
    """Shared country identity and navigation above the selected perspective."""
    routes = (
        ('industries', '', 'Industries'),
        ('economy', '?topic=economy', 'Economy'),
        ('forces', '?view=forces', 'Forces & Future'),
        ('inside', '?view=inside', 'Inside'),
        ('fiscal', '?topic=fiscal', 'Fiscal History'),
    )
    if not x.signed_in():
        current = {'inside': 'economy', 'fiscal': 'economy'}.get(current, current)
        routes = (
            ('economy', '?topic=economy', 'Economy'),
            ('industries', '', 'Industries'),
            ('forces', '?view=forces', 'What’s changing'),
        )
    links = ''.join(x._link(path + query, label, key == current) for key, query, label in routes)
    coverage = x._link(path + '?topic=coverage', 'Explainability & Coverage', current == 'coverage')
    navigation = f'<nav class="warm-tabs" aria-label="{e(name, quote=True)} navigation">{links}</nav>'
    methodology = (f'<nav class="country-secondary" aria-label="Coverage and methodology">{coverage}</nav>'
                   if x.commercial_navigation() else '')
    trail = ''
    return x.mundara_p41.industry_header(path, x.PLACES[path], trail, navigation, methodology)


def gallery(selection):
    rows = _gallery_rows()
    find = selection.get('find','').strip()
    domain = selection.get('domain','')
    coverage = selection.get('coverage','')
    displayed = [r for r in rows if (not domain or r[2]==domain) and (not coverage or r[3]==coverage)
                 and find.casefold() in ' '.join((*r,GALLERY_TARGETS.get(r[0],('','',''))[2])).casefold()]

    mission = x.personal_mission()
    if mission:
        from .mundara_profile import relevance
        displayed.sort(key=lambda row: -relevance(mission, *row, *GALLERY_TARGETS.get(row[0], ())))

    # Historical filtered URLs still resolve; browsing is now an illustrated gallery.
    toolbar = ('<p>'+x._link(GALLERY, 'Clear filters')+'</p>') if find or domain or coverage else ''
    sections = []
    for status, heading in (('developed','Industry landscape'),('planned','Planned coverage')):
        cards = []
        for key,title,group,kind,description in displayed:
            if kind != status:
                continue
            if key in GALLERY_TARGETS:
                art,route,anchor,anchor_route,note = GALLERY_TARGETS[key]
                description = description.split('Arm enterprise twin')[0] if key=='technology' else description.split('Defra department')[0] if key=='central-government' else description.replace(' and BT enterprise twin','')
                image = f'<img class="industry-art" src="/mundara/art/{art}" alt="" loading="lazy" decoding="async">'
                info = f'{image}<div class="eng-domain-label">{e(group)}</div><h3>{e(title)}</h3><p>{e(description)}</p>'
                tag = f'<a class="eng-gallery-card" href="{e(route,quote=True)}">{info}</a>' if route else f'<div class="eng-gallery-card">{info}</div>'
                # One tile, one destination. Reference enterprises are reached
                # from the industry's Enterprises tab, not a second tile link.
                cards.append(f'<article class="eng-industry-tile">{tag}</article>')
            else:
                cards.append(f'<article class="eng-industry-tile is-planned"><div class="eng-gallery-card"><div class="eng-domain-label">{e(group)} · Planned</div><h3>{e(title)}</h3><p>{e(description)}</p><small>Research not yet developed</small></div></article>')
        if cards:
            if status == 'planned' and not (find or domain or coverage or x.signed_in()):
                entries = ''.join(f'<li><strong>{e(title)}</strong> · {e(description)}</li>'
                                  for _, title, _, kind, description in displayed if kind == status)
                sections.append(f'<details class="planned-index"><summary>{heading} ({len(cards)})</summary><ul>{entries}</ul></details>')
            else:
                section_heading = f'<h2 class="gallery-status-heading">{heading}</h2>' if status == 'planned' else ''
                sections.append(f'{section_heading}<div class="industry-cards">{"".join(cards)}</div>')
    style = 'warm-panel' if x.signed_in() else 'ed-gallery'
    content = f'<div class="{style}"><section id="uk-explore">{toolbar}{"".join(sections) or "<p>No industries match these filters.</p>"}</section></div>'
    heading = country_heading(GALLERY, 'United Kingdom', 'industries',
                              banner=x._warm_banner('Economic world'), editorial=not x.signed_in())
    if not (find or domain or coverage):
        from .mundara_p55_intelligence import brief
        content += brief(GALLERY, gallery=True)
    return x._document('United Kingdom · Industries', x.mundara_p5.rail(GALLERY,'landscape','industries','<header class="p51-title"><h1>UK industry landscape</h1></header>'+content), GALLERY, warm=True)


def _fiscal_url(key=''):
    return GALLERY + '?topic=fiscal' + ('-' + key if key else '')


def _fiscal_chart(measure, values):
    from .mundara_fiscal import YEARS

    maximum = max(values)
    units = '£bn · current prices · ' + measure.basis.lower()
    bars = ''.join(
        f'<li><span>{year}</span><meter min="0" max="{maximum}" value="{value}" aria-label="{year}, £{value:,.1f} billion"></meter>'
        f'<strong>£{value:,.1f}bn</strong></li>'
        for year, value in zip(YEARS, values)
    )
    change = values[-1] - values[-2]
    direction = 'increased' if change > 0 else 'decreased'
    movement = (f'{direction} by <strong>£{abs(change):,.1f}bn</strong>' if change else 'was unchanged')
    return (
        f'<p><strong>{e(measure.title)}</strong> {movement} from {YEARS[-2]} to {YEARS[-1]}.</p>'
        f'<figure class="fiscal-chart"><figcaption>{e(measure.title)} · {e(units)}</figcaption>'
        f'<ul class="bars">{bars}</ul></figure>'
    )


def economic_context():
    from .mundara_fiscal import MEASURES, YEARS, observations

    available = observations()
    items = []
    for key in ('gdp', 'spending', 'taxes', 'debt'):
        if key not in available:
            continue
        values, source = available[key]
        measure = MEASURES[key]
        basis = '2025 · ' + measure.basis.lower() + ' · current prices'
        items.append(f'<div><strong>£{values[-1]:,.1f}bn</strong><p>{e(measure.title)}</p>'
                     f'<small>{e(basis)}</small></div>')
    if not items:
        return '<p>Additional fiscal series are not currently eligible.</p>'
    proof = []
    for key in ('gdp', 'spending', 'taxes', 'debt'):
        if key in available:
            values, source = available[key]
            proof.append(f'<p>{e(MEASURES[key].title)} · {e(MEASURES[key].series)} · {e(source["publication_date"])} '
                         + x._link(source['url'], source['title']) + '</p>')
    trend = _fiscal_chart(MEASURES['gdp'], available['gdp'][0]) if 'gdp' in available else ''
    return ('<section><h2>Economic and fiscal context</h2><div class="p41-metrics">' + ''.join(items) + '</div>'
            '<p>Nominal GDP at market prices is not GVA at basic prices. Debt is a stock; expenditure and tax are flows.</p>'
            '<details><summary>Nominal output trend and reporting basis</summary>' + trend + ''.join(proof) + '</details>'
            '<small>Coverage gap: current inflation, labour-market and like-for-like real growth series are not established by these retained fiscal observations.</small></section>')


def fiscal_summary():
    from .mundara_fiscal import MEASURES, observations

    measure = MEASURES['deficit']
    row = observations().get('deficit')
    if not row:
        return ('<aside class="ed-rail"><h3>Public finances</h3>'
                + '<details><summary>Fiscal measures</summary>' + x._link(_fiscal_url(), 'Fiscal history') + '</details></aside>')
    values, source = row
    return ('<aside class="ed-rail"><h3>Public finances</h3>' + _fiscal_chart(measure, values)
            + f'<details><summary>Source and reporting basis</summary><p>{e(measure.definition)} '
            f'ONS series {e(measure.series)} · {e(source["publication_date"])}.</p>'
            + x._link(source['url'], source['title']) + '<p>'
            + x._link(_fiscal_url(), 'Fiscal history') + '</p></details></aside>')


def _fiscal_history(selected):
    from .mundara_fiscal import MEASURES, YEARS, observations

    rows = observations()
    title = 'Fiscal history'
    key = selected if selected in MEASURES else 'deficit'
    measure = MEASURES[key]
    initial = '<p>Track output, taxes, spending, borrowing, debt and interest over matched calendar years. All values are in current prices.</p>'
    cards = []
    for slug, item in MEASURES.items():
        latest = rows.get(slug)
        headline = f'£{latest[0][-1]:,.1f}bn' if latest else 'Source unavailable'
        current = ' aria-current="page"' if slug == key else ''
        cards.append(f'<a class="entry" href="{_fiscal_url(slug)}"{current}><span>{e(item.title)}</span><strong>{e(headline)}</strong><small>2025 · {e(item.basis)}</small></a>')
    cards_html = '<div class="deck" aria-label="Fiscal measures">' + ''.join(cards) + '</div>'
    source = None
    if key in rows:
        values, source = rows[key]
        plot = _fiscal_chart(measure, values)
    else:
        plot = '<p>The source revision for this measure is unavailable. The chart will return when the source can be used again.</p>'
    heading = ''.join(f'<th scope="col">{year}</th>' for year in YEARS)
    table_rows = []
    for slug, item in MEASURES.items():
        values, _ = rows[slug] if slug in rows else ((None,) * len(YEARS), None)
        amounts = ''.join(f'<td>{value:,.3f}</td>' if value is not None else '<td>—</td>' for value in values)
        table_rows.append(f'<tr><th scope="row">{e(item.title)}</th>{amounts}</tr>')
    table = (f'<details><summary>View the full historical figures</summary><div class="fiscal-overflow" tabindex="0" aria-label="Historical fiscal values">'
             f'<table class="fiscal-table"><caption>ONS, £bn at current prices</caption><thead><tr><th scope="col">Measure</th>{heading}</tr></thead>'
             f'<tbody>{"".join(table_rows)}</tbody></table></div></details>')
    evidence = ''.join(
        x._link(item['url'], item['title']) + f'<p>{e(item["publication_date"])} · {e(item["reporting_period"])} · ONS, Crown copyright, Open Government Licence.</p>'
        for item in dict((item['url'], item) for _, item in rows.values()).values()
    ) if rows else '<p>No eligible source revisions available.</p>'
    context = (
        f'<p>{e(measure.definition)} ONS series <strong>{e(measure.series)}</strong>.</p>'
        '<p>Read public spending, borrowing and interest as flows. December debt is a stock. Taxes and NICs are only part of current receipts, so subtracting them from expenditure does not reproduce net borrowing. Interest here covers central government.</p>'
        '<p>The retained editions use calendar years and do not mix annual flows with fiscal-year or partial-year announcements. Borrowing uses the positive sign for a deficit.</p>'
    )
    data_key = '<ul>' + ''.join(f'<li>{e(item.title)} · ONS {e(item.series)}</li>' for item in MEASURES.values()) + '</ul>'
    limits = '<details id="fiscal-sources"><summary>Sources, scope &amp; evidence</summary>' + context + evidence + data_key + '</details>'
    destinations = x.public_deck((
        ('Inside the UK economy', GALLERY+'?view=inside', 'Trace economic activity, income and demand'),
        ('Central Government', x.connected.GOV+'?view=inside', 'Follow funding through delivery and outcomes'),
        ('Contextual tools', GALLERY+'?view=tools&back=landscape.fiscal-'+key, 'Open the Tools Library and return to this measure'),
    ))
    nav = country_heading(GALLERY, 'United Kingdom', 'fiscal', banner=x._warm_banner('Economic world'))
    main = f'<main class="centre" id="content" tabindex="-1"><h1>{title}</h1>{initial}{cards_html}<article id="fiscal-series">{plot}<p>{e(measure.definition)}</p>{table}{limits}</article>{destinations}</main>'
    desk = x._desk(
        measure.title, measure.definition,
        'One year gives context. Compare like periods and definitions before discussing policy or commercial effects.',
        'New releases may revise earlier observations.', 'Which industry is exposed to a particular policy or budget change?',
        (x._link(source['url'], source['title']) if source else '<p>No eligible source for the selected measure.</p>') +
        ' · ' + x._link('#fiscal-sources', 'Inspect fiscal basis'),
    )
    side_links = x._link(_fiscal_url(), 'Fiscal overview', selected not in MEASURES) + ''.join(
        x._link(_fiscal_url(slug), item.title, slug == key and selected in MEASURES) for slug, item in MEASURES.items()
    )
    side = f'<aside class="left" aria-label="Context">{x._art("uk")}<h2>Fiscal measures</h2><nav aria-label="Fiscal measures">{side_links}</nav><a class="desk-jump" href="#intelligence-desk">Intelligence Desk ↓</a></aside>'
    body = (nav + f'<div class="shell warm-panel">{side}{main}{desk}</div>' if x.signed_in()
            else nav + f'<nav class="public-subnav" aria-label="Fiscal measures">{side_links}</nav>{main}')
    return x._document(title, body, GALLERY, warm=True)


def fiscal(coverage=False, selected=''):
    if not coverage:
        return _fiscal_history(selected)
    title = 'Explainability & Coverage'
    data = ('<p>The gallery shows reference and planned coverage. Published observations retain their existing provenance. '
            'Some industry references have artwork and descriptive context while intelligence remains unavailable.</p>')
    heading = country_heading(GALLERY, 'United Kingdom', 'coverage', banner=x._warm_banner('Economic world'))
    return x._document(title, heading + _panel(title, data), GALLERY, warm=True)


def opportunities(selection=None):
    title, body, nav = commercial.content(selection or {})
    if x.commercial_navigation():
        nav.append(('/mundara/workspace/growth', 'Private Growth workspace', False))
    return x._document(title, x._warm_banner('United Kingdom · Commercial intelligence') +
                       _workspace(title, body, nav, label='Commercial intelligence'), OPPORTUNITIES, warm=True)


PREFERENCES = """
<form id="reading-lens">
  <label>Topics to prioritise<select name="topic"><option value="landscape">Economic structure</option>
  <option value="forces">Forces & Future</option><option value="inside">Operating relationships</option>
  <option value="opportunities">Commercial investigations</option></select></label>
  <label>Industries to prioritise<select name="industry"><option value="">All industries</option>
  <option value="Banking">Banking</option><option value="Aviation">Commercial Aviation</option>
  <option value="Energy">Energy &amp; Utilities</option><option value="Technology">Technology</option>
  <option value="Telecommunications">Telecommunications</option><option value="Central Government">Central Government</option></select></label>
  <label>News preferences<select name="edition"><option value="weekly">Weekly</option><option value="monthly">Monthly</option></select></label>
  <label class="reading-remember"><input type="checkbox" name="remember">Remember on this browser</label>
  <div class="warm-links"><button type="submit">Save reading preferences</button>
  <button type="reset">Reset preferences</button></div>
  <output id="reading-status" aria-live="polite"></output>
</form>
<div class="warm-links"><a id="preferred-edition" href="/mundara/editions?period=weekly">Open preferred edition</a>
<a id="preferred-topic" href="/mundara/uk">Explore preferred topic</a>
<a id="preferred-industry" href="/mundara/uk">Explore preferred industry</a></div>
<script>
(() => {
 const form=document.getElementById('reading-lens');
 const key='mundara-reading-lens';
 const status=document.getElementById('reading-status');
 function links() {
   const values=new FormData(form);
   const edition=new URLSearchParams({period:values.get('edition')});
   const topic=new URLSearchParams({view:values.get('topic')});
   const industry=new URLSearchParams({find:values.get('industry')});
   document.getElementById('preferred-edition').href='/mundara/editions?'+edition;
   document.getElementById('preferred-topic').href='/mundara/uk?'+topic;
   document.getElementById('preferred-industry').href='/mundara/uk?'+industry;
 }
 try {
   const saved=localStorage.getItem(key);
   const tab=sessionStorage.getItem(key);
   const prior=JSON.parse(tab || saved || '{}') || {};
   for (const select of form.querySelectorAll('select')) {
     if ([...select.options].some(option=>option.value===prior[select.name])) select.value=prior[select.name];
   }
   form.elements.remember.checked=prior.remember==='on';
 } catch {}
 links();
 form.addEventListener('change', links);
 form.addEventListener('submit', event => {
   event.preventDefault();
   links();
   try {
     const preferences=JSON.stringify(Object.fromEntries(new FormData(form)));
     if (form.elements.remember.checked) {
       localStorage.setItem(key,preferences);
       sessionStorage.removeItem(key);
       status.textContent='Saved on this browser.';
     } else {
       localStorage.removeItem(key);
       sessionStorage.setItem(key,preferences);
       status.textContent='Saved for this browser tab.';
     }
   } catch {
     status.textContent='Preferences apply to the links below for this visit.';
   }
 });
 form.addEventListener('reset', () => {
   try {
     sessionStorage.removeItem(key);
     localStorage.removeItem(key);
     status.textContent='Reading preferences cleared.';
   } catch {
     status.textContent='The links below use default preferences for this visit.';
   }
   requestAnimationFrame(links);
 });
})();
</script>
"""


def profile(headers=None, section=None):
    from .access import require_capability
    from .mundara_profile import PATH, SECTIONS, fields, unfinished
    from .commercial_mission import resolve_commercial_mission
    from .mundara_users import owner
    try:
        require_capability(headers or {}, 'commercial_context.view')
    except PermissionError:
        body = '<p>Sign in to manage your preferences.</p>'+x._link('/auth/sign-in','Sign in')
        return x._document('Sign in', x._warm_banner('Groe')+_panel('Sign in',body), PATH,warm=True)
    mission = resolve_commercial_mission(headers)
    active = section or unfinished(mission) or 'about'
    body = fields(headers, active, mission=mission)
    body += '<details><summary>Account settings</summary><p>Use the primary navigation to sign out.</p>'
    try:
        owner(headers)
        body = '<p><a href="/mundara/twins">Twin Dashboard</a></p>' + body
        body += '<p><a href="/mundara/manage-users">Manage Users</a></p>'
    except PermissionError:
        pass
    body += '</details>'
    completed = set(mission.profile_sections if mission else ())
    groups = (
        ('About me', ('about',)),
        ('My organisation', ('organisation',)),
        ('My commercial focus', ('offers', 'ambitions')),
        ('Preferences', ('display',)),
    )
    sections = []
    for group, keys in groups:
        links = []
        for key in keys:
            current = ' aria-current="step"' if key == active else ''
            label = 'Saved' if key in completed else 'In progress' if key == active else 'To do'
            links.append(f'<a href="{PATH}?section={key}" class="profile-step"{current}>'
                         f'<div>{e(SECTIONS[key][0])}<small>{e(label)}</small></div></a>')
        title = f'<h3>{e(group)}</h3>' if len(keys) > 1 or SECTIONS[keys[0]][0] != group else ''
        sections.append(f'<div class="profile-section-group">{title}{"".join(links)}</div>')
    from .mundara_welcome import ACCOUNT_STYLE
    banner = '<header class="hero profile-banner">'+x._art('home')+'<span>United Kingdom</span></header>'
    rail = ('<aside class="profile-rail">'+x._art('uk')+
            '<nav aria-label="Profile sections">' + ''.join(sections) + '</nav></aside>')
    main = (f'<main id="content" tabindex="-1" class="profile-panel"><header class="profile-summary">'
            f'<h1>My Profile</h1><p class="profile-progress">{len(completed)} of {len(SECTIONS)} sections saved</p>'
            f'</header>{body}</main>')

    return x._document('My Profile',banner+ACCOUNT_STYLE+'<div class="profile-grid">'+rail+main+'</div>',PATH,warm=True)


def workspace_view(path, selection):
    """Known commercial selectors, shared by GET and HEAD."""
    view = selection.get('view', 'landscape')
    return (path == '/mundara/scenarios'
            or path in x.PLACES and view in {'tools', 'opportunities'}
            or path in {OPPORTUNITIES, commercial.GROWTH} and selection.get('tab') == 'pipeline'
            or path in {'/industries/technology/experience/pipeline', '/industries/technology/experience/opportunity'})


def serve(path, selection, headers=None):
    if workspace_view(path, selection) and not x.commercial_navigation():
        raise PermissionError('Commercial navigation requires an authorised workspace')
    view = selection.get('view', 'landscape')
    if path == EDITION:
        return editorial(selection.get('period','weekly'), selection.get('story'), selection.get('industry'), headers=headers)
    if path == '/mundara/membership':
        from .mundara_p8 import membership_page
        return membership_page()
    if path == '/mundara/how-mundara-knows':
        from .mundara_atlas import method
        return method()
    if path == '/mundara/compare':
        from .mundara_atlas import compare
        return compare(selection)
    if path in {OPPORTUNITIES, commercial.GROWTH}:
        return opportunities(selection)
    if path == PROFILE:
        return profile(headers, selection.get("section"))
    if path == '/mundara/scenarios':
        return x.workbench(path, selection.get('cost','1'), selection.get('context'), selection.get('back','landscape'))
    topic = selection.get('topic')
    if path == GALLERY and view == 'landscape' and topic in {None,'industries'}:
        document = gallery(selection)
        return _atlas_reading(document,path,view,topic,headers)
    if path in x.mundara_p53.PROFILES and not x.valid_topic(path, view, topic):
        raise PermissionError('Scoped research profiles are read-only')
    if view == 'tools':
        return x.tools(path, selection.get('back','landscape'))
    return _atlas_reading(x.render(path, view, topic),path,view,topic,headers)


def _atlas_reading(document,path,view,topic,headers):
    if view not in {'landscape','inside','forces'}:
        return document
    from . import mundara_atlas as atlas, mundara_atlas_private as private
    # Public pages never persist reading history. An authenticated human may
    # explicitly mark this exact reading from a CSRF-bound control.
    controls=private.reading_control(path,view,topic,headers)+(atlas.ask(path,view,headers) if topic is None else '')
    return document.replace('</main>',controls+'</main>',1) if '</main>' in document else document

