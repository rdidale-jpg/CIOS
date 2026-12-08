"""Warm Artwork Edition compositions over the existing Flora public owners."""
from dataclasses import dataclass
from datetime import date
from html import escape as e
from pathlib import Path
from urllib.parse import urlencode
import json

from . import mundara_experience as x
from .mundara_investment import DOCUMENTS, investment
from .mundara_views import _money

OPPORTUNITIES = '/mundara/opportunities'
PROFILE = '/mundara/profile'
EDITION = '/mundara/editions'
GALLERY = x.ROOT
PAGES = frozenset((OPPORTUNITIES, PROFILE, EDITION, '/mundara/growth', '/mundara/scenarios'))
EDITIONS = {
    'weekly': ('9–15 November 2026', date(2026,11,9), date(2026,11,15)),
    'monthly': ('November 2026', date(2026,11,1), date(2026,11,30)),
    'previous': ('2–8 November 2026', date(2026,11,2), date(2026,11,8)),
    'october': ('October 2026', date(2026,10,1), date(2026,10,31)),
}
STORY_IDS = ('gdp','grid','airline')
COMMERCIAL = {
    'funnel': 'My Opportunities', 'programmes': 'Transformation programmes',
    'buying': 'Buying activity', 'pipeline': 'My Pipeline',
    'expiring': 'Expiring contracts', 'new': 'New contracts or partnerships',
}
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


def _stories():
    from . import leadership_agenda as agenda, visual_v2
    from .easyjet_capabilities import _data, fact
    data = visual_v2.basis()
    if agenda.fingerprint(data) == agenda._pins().get('existing_economy'):
        growth = data['growth']
        source = next(row for row in data['sources'] if row['id'] == growth['source_id'])
        yield Story('gdp','Services led UK growth',date.fromisoformat(source['publication_date']),
                    'UK economy','home',f"{growth['value_pct']:.1f}%",growth['period'],
                    'UK real GDP rose against the previous three months. Services led the change.',
                    'Which customer markets changed with services activity?',GALLERY+'?topic=economy',x._sources([source]))
    company, policy = investment(public=True)
    if company:
        yield Story('grid','National Grid increased investment in its UK electricity segments',
                    date.fromisoformat(DOCUMENTS['nrg-ng-h127']['publication_date']), 'Energy & Utilities','energy',
                    _money(company['uk']), 'Six months to 30 September 2026',
                    'Transmission accounted for most of the reported increase across the two UK electricity segments.',
                    'Which network milestones changed, and who depends on them?',x.GRID,x._evidence(company, policy, public=True))
    item = fact(_data(),'AV-CHAT')
    if item:
        yield Story('airline','easyJet adds a travel discovery channel',date(2026,10,5),'Commercial Aviation','aviation',
                    '',item.period,item.text,'What would demonstrate additional bookings or a change in acquisition cost?',
                    x.AVIATION+'/easyjet',x.presentation.render(item,compact=True))


def _edition_url(edition, story=None):
    args = {'period': edition}
    if story:
        args['story'] = story
    return EDITION + '?' + urlencode(args)


def _tabs(items):
    return '<nav class="warm-tabs" aria-label="Contextual navigation">' + ''.join(x._link(*item) for item in items) + '</nav>'


def _panel(title, body):
    return f'<main class="warm-panel" id="content" tabindex="-1"><h1>{e(title)}</h1>{body}</main>'


def _workspace(title, body, items):
    links = ''.join(x._link(*item) for item in items)
    return f"""<div class="warm-workspace">
    <aside class="left" aria-label="Workspace navigation">{x._art("uk")}
    <p class="kicker">Personal workspace</p><nav aria-label="Contextual navigation">{links}</nav></aside>
    {_panel(title, body)}</div>"""


def _cover(edition_label):
    return f"""<header class="hero weekly-cover">{x._art('home')}<div class="weekly-cover-copy">
    <span class="weekly-date"><strong>Research edition</strong><br>{e(edition_label)}</span>
    <div><h1>Mundara Today</h1><p>Understand the changes that matter</p></div></div></header>"""


def _story_tile(story, edition):
    return (f'<a class="heat-tile" href="{e(_edition_url(edition,story.key),quote=True)}">'
            f'<time datetime="{story.published.isoformat()}">{story.published:%d %b %Y}</time> · {e(story.sector)}'
            f'<h3>{e(story.title)}</h3><p>{e(story.summary)}</p></a>')


def editorial(edition='weekly', story_id=None):
    label, start, end = EDITIONS[edition]
    available = tuple(_stories())
    rows = [row for row in available if start <= row.published <= end]
    if story_id:
        story = next((row for row in rows if row.key == story_id), None)
        if story is None:
            return x._document('Story unavailable', _cover(label)+_panel('Story unavailable', x._link(_edition_url(edition),'Return to the edition')), '/', warm=True)
        body = x._link(_edition_url(edition),'← Return to the edition')
        body += f'<p class="kicker">{e(story.sector)} · {story.published:%d %b %Y}</p>'
        body += x._article(story.title, story.summary)
        if story.value:
            body += f'<p class="amount">{e(story.value)}</p><p>{e(story.basis)}</p>'
        body += '<p>'+x._link(story.destination,'Explore connected intelligence →')+'</p>'
        desk = x._desk(story.title,story.summary,'The result applies to its stated period and reporting scope.','Evidence of a subsequent change.',story.question,story.evidence)
        content = f'<div class="shell warm-panel"><div></div><main class="centre" id="content" tabindex="-1">{body}</main>{desk}</div>'
        return x._document(story.title,_cover(label)+content,'/',warm=True)
    title = 'The month in intelligence' if edition in {'monthly','october'} else 'The week in intelligence'
    edition_options = (('weekly','Weekly'),('monthly','Monthly'),('previous','Previous week'),('october','Previous month'))
    options = ''.join(
        f'<a href="{e(_edition_url(key),quote=True)}"'+(' aria-current="page"' if key==edition else '')+
        f'><strong>{caption}</strong><small>{e(EDITIONS[key][0])}</small></a>'
        for key,caption in edition_options
    )
    primary = f'<nav class="eng-edition-tabs" aria-label="Intelligence editions">{options}</nav>'
    if rows:
        lead, *secondary = rows
        feature = (f'<article class="eng-lead-column">{x._art(lead.art)}'
                   f'<a class="heat-tile eng-feature-lead" href="{e(_edition_url(edition,lead.key),quote=True)}">'
                   f'<small>{lead.published:%d %b %Y} · {e(lead.sector)}</small><h3 class="heat-title">{e(lead.title)}</h3>'
                   f'<strong class="heat-value">{e(lead.value)}</strong><p>{e(lead.basis)}</p><p>{e(lead.summary)}</p>'
                   '<span>Read the analysis →</span></a><div class="eng-story-connections">'
                   +x._link(lead.destination,'Explore connected intelligence')+'</div></article>')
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
    personal = '<section class="eng-personal"><h2>Your commercial briefing</h2><p>Private priorities and saved pursuits are available in your workspace.</p><div class="warm-links">'
    personal += x._link(OPPORTUNITIES,'My Opportunities')+x._link('/flora/sales/pipeline','My Pipeline')+x._link(PROFILE,'My Profile')
    personal += '</div><h3>Priority investigations</h3><p>'+x._link(OPPORTUNITIES+'?tab=programmes','Browse public programme research')+'</p><h3>Buying milestones</h3><p>'+x._link(OPPORTUNITIES+'?tab=buying','Inspect the buying evidence coverage')+'</p></section>'
    developments = ''.join(_story_tile(row,edition) for row in rows)
    milestone = ''
    try:
        sector = x.PLACES[x.BANKING]
        facts = x._industry_facts(sector, x.ECONOMIC_MODELS['banking'], 'forces')
        item = next((row for row in facts if 'PRA' in row.text and 'March 2027' in row.text), None)
    except (OSError, ValueError, KeyError):
        item = None
    if item:
        milestone = '<h3>March 2027 · PRA incident and third-party reporting</h3>' + x.presentation.render(item,compact=True)
    coming = '<div class="heat-diary"><h2>Coming up</h2>' + (milestone or '<p>No sourced future events are scheduled in this edition.</p>') + '</div>'
    disclosure = '<details class="heat-more"><summary>Further context and executive lens</summary><p>Track changes from the national economy to specific decisions. Check whether a company announcement describes a plan, delivery or measured outcome.</p></details>'
    archive = '<details class="eng-archive"><summary>Previous editions</summary>'+x._link(_edition_url('previous'),'2–8 November 2026')+' · '+x._link(_edition_url('october'),'October 2026')+'</details>'
    body = f"""<main class="warm-panel" id="content" tabindex="-1"><section id="this-week">
    <div class="eng-edition"><div class="eng-edition-head"><h2>Intelligence editions</h2>{x._link(PROFILE+'#news','Configure news preferences →')}</div>
    {primary}<p><small>Retained Source coverage · {e(label)}. Edition coverage is incomplete.</small></p></div>
    <p class="kicker">UK edition · {e(label)}</p><h2>{title}</h2>{top}{personal}<h2>Across the economy</h2><div class="mx-editorial-grid">{developments}</div>
    {coming}{disclosure}{archive}</section></main>"""
    return x._document('Mundara Today',_cover(label)+body,'/',warm=True)

GALLERY_FILE = Path(__file__).with_name('mundara_art') / 'warm-gallery.json'
GALLERY_TARGETS = {
    'aviation': ('aviation', x.AVIATION, 'easyJet', x.AVIATION+'/easyjet', 'Connected industry and enterprise research'),
    'banking': ('warm-banking', x.BANKING, 'Lloyds Banking Group', x.BANKING+'/lloyds', 'Connected industry and enterprise research'),
    'central-government': ('warm-government', '', 'Defra', '', 'Reference artwork · no approved public department presentation'),
    'technology': ('warm-technology','/industries/technology/experience','Arm','/industries/technology/experience/enterprise?enterprise=arm','Existing Flora Technology and Arm research'),
    'telecommunications': ('warm-telecom',x.TELECOM,'BT Group','','Public macro context · BT reference awaiting eligible presentation'),
    'energy-utilities': ('energy', x.ENERGY, 'National Grid', x.GRID, 'Electricity network and enterprise investment coverage'),
}


def _gallery_rows():
    return json.loads(GALLERY_FILE.read_text(encoding='utf-8'))


def valid_gallery(selection):
    domains = {row[2] for row in _gallery_rows()}
    return (selection.get('domain','') in domains | {''}
            and selection.get('coverage','') in {'','developed','planned'}
            and len(selection.get('find','')) <= 80)


def country_landscape(current):
    return _tabs([(GALLERY,'Industries',current=='industries'),
                  (GALLERY+'?topic=economy','UK Economy',current=='economy'),
                  (GALLERY+'?topic=fiscal','Fiscal History',current=='fiscal')])


def country_perspectives(view):
    links = [(GALLERY if key=='landscape' else GALLERY+'?view='+key,label,key==view)
             for key,label in x.PERSPECTIVES.items()]
    links.append((GALLERY+'?topic=coverage','Explainability & Coverage',False))
    return _tabs(links)


def gallery(selection):
    rows = _gallery_rows()
    find = selection.get('find','').strip()
    domain = selection.get('domain','')
    coverage = selection.get('coverage','')
    displayed = [r for r in rows if (not domain or r[2]==domain) and (not coverage or r[3]==coverage)
                 and find.casefold() in ' '.join((*r,GALLERY_TARGETS.get(r[0],('','',''))[2])).casefold()]

    def options(values, current):
        return ''.join(f'<option value="{e(key,quote=True)}"{" selected" if key==current else ""}>{e(label)}</option>' for key,label in values)

    toolbar = f"""<div class="eng-gallery-toolbar"><h1>Industry landscape</h1>
    <form class="eng-gallery-controls" action="{GALLERY}">
    <label>Find an industry<input name="find" maxlength="80" value="{e(find,quote=True)}"></label>
    <label>Economic domain<select name="domain">{options([('', 'All domains')]+[(d,d) for d in sorted({r[2] for r in rows})],domain)}</select></label>
    <label>Coverage<select name="coverage">{options((('','All coverage'),('developed','Reference experiences'),('planned','Planned')),coverage)}</select></label>
    <button type="submit">Apply filters</button><a href="{GALLERY}">Clear</a></form></div>"""
    sections = []
    for status, heading in (('developed','Reference industry experiences'),('planned','Planned coverage')):
        cards = []
        for key,title,group,kind,description in displayed:
            if kind != status:
                continue
            if key in GALLERY_TARGETS:
                art,route,anchor,anchor_route,note = GALLERY_TARGETS[key]
                description = description.split('Arm enterprise twin')[0] if key=='technology' else description.split('Defra department')[0] if key=='central-government' else description.replace(' and BT enterprise twin','')
                image = f'<img class="industry-art" src="/mundara/art/{art}" alt="">'
                info = f'{image}<div class="eng-domain-label">{e(group)}</div><h3>{e(title)}</h3><p>{e(description)}</p>'
                tag = f'<a class="eng-gallery-card" href="{e(route,quote=True)}">{info}</a>' if route else f'<div class="eng-gallery-card">{info}</div>'
                anchor_html = x._link(anchor_route,anchor) if anchor_route else e(anchor)
                cards.append(f'<article class="eng-industry-tile">{tag}<div class="eng-anchor">{anchor_html}<span>{e(note)}</span></div></article>')
            else:
                cards.append(f'<article class="eng-industry-tile is-planned"><div class="eng-gallery-card"><div class="eng-domain-label">{e(group)} · Planned</div><h3>{e(title)}</h3><p>{e(description)}</p><small>Research not yet developed</small></div></article>')
        if cards:
            sections.append(f'<h2 class="gallery-status-heading">{heading}</h2><div class="industry-cards">{"".join(cards)}</div>')
    content = f'<main class="warm-panel" id="content" tabindex="-1"><section id="uk-explore">{country_perspectives("landscape")}{country_landscape("industries")}{toolbar}{"".join(sections) or "<p>No industries match these filters.</p>"}</section></main>'
    return x._document('Industry landscape', x._warm_banner('United Kingdom · Economic world')+content,GALLERY,warm=True)


def fiscal(coverage=False):
    if coverage:
        data = '<p>The gallery shows reference and planned coverage. Published observations retain their existing provenance. Some industry references have artwork and descriptive context while intelligence remains unavailable.</p>'
        data += '<p>'+x._link(GALLERY,'Review gallery coverage')+'</p>'
        title = 'Explainability & Coverage'
    else:
        rows = (
            ('Nominal GDP','Flow','Annual economic output at current prices'),
            ('Public expenditure','Flow','Government spending over the reporting year'),
            ('Taxes and NICs','Flow','Receipts over the reporting year'),
            ('Public sector net debt','Stock','Debt at the specified reporting date'),
            ('Borrowing','Flow','Deficit over the reporting period'),
            ('Government interest','Flow','Interest recorded over the reporting period'),
        )
        table = ''.join(f'<tr><th scope="row">{label}</th><td>{basis}</td><td>{definition}</td><td>Series unavailable</td></tr>' for label,basis,definition in rows)
        title = 'Fiscal history'
        data = '<p>Comparable fiscal series are unavailable in the approved release data. The series below retain their intended definitions.</p>'
        data += f'<table class="fiscal-table"><caption>Intended annual fiscal comparisons</caption><thead><tr><th>Measure</th><th>Basis</th><th>Definition</th><th>Coverage</th></tr></thead><tbody>{table}</tbody></table>'
        data += '<details><summary>Separate stocks from flows</summary><p>Compare debt at the same point in each reporting year. Compare expenditure, interest, receipts and borrowing over matched reporting periods. Use current-price GDP with fiscal amounts measured in cash terms.</p></details>'
    body = country_perspectives('landscape') + country_landscape('fiscal' if not coverage else '') + data
    return x._document(title,x._warm_banner('United Kingdom · Economic world')+_panel(title,body),GALLERY,warm=True)


def opportunities(tab='funnel'):
    stages = (('H3','Emerging demand','Explore evidenced pressures that could become commercially relevant.',GALLERY+'?view=opportunities'),
              ('H2','Shaping','Review programme research and validate the decision with the responsible organisation.',OPPORTUNITIES+'?tab=programmes'),
              ('H1','Active buying','Check for explicit buyer evidence and a current procurement route.',OPPORTUNITIES+'?tab=buying'),
              ('Live','Active pursuits','Open the protected workspace for accepted pursuits.', '/flora/sales/pipeline'))
    nav = [(OPPORTUNITIES+'?tab='+key,label,key==tab) for key,label in COMMERCIAL.items()]
    if tab == 'funnel':
        body = '<div class="po-board" aria-label="Opportunity funnel">'+''.join(
            f'<article class="po-stage"><div class="po-stage-label"><p class="kicker">{stage}</p><h2>{e(label)}</h2></div>'
            f'<div class="po-lane"><p>{e(desc)}</p>{x._link(url,"Explore "+label.lower())}</div></article>'
            for stage,label,desc,url in stages)+'</div>'
        body += '<h2>Public programme and buying evidence</h2><p>Investigations remain separate from accepted opportunities and active pursuits.</p>'
    elif tab=='programmes':
        body = x._deck([('Banking change investigations',x.BANKING+'?view=opportunities','Review the source-backed research and qualify with the buyer'),
                        ('Aviation change investigations',x.AVIATION+'?view=opportunities','Investigate capacity, resilience and operating economics'),
                        ('Energy delivery investigations',x.ENERGY+'?view=opportunities','Follow project evidence and delivery milestones')])
    elif tab=='pipeline':
        body = '<p>Personal pipeline and pursuit actions are protected in the existing workspace.</p>'+x._link('/flora/sales/pipeline','Open My Pipeline')
    else:
        descriptions = {
            'buying':'No approved buyer-confirmed opportunities are available in this public view.',
            'expiring':'No public contract expiry series is available in this release.',
            'new':'No public register of new contract awards is available in this release.',
        }
        body = '<p>'+e(descriptions[tab])+'</p><p>'+x._link('/opportunities?tab=procurement','Inspect existing Flora procurement research')+'</p>'
    return x._document(COMMERCIAL[tab],x._warm_banner('United Kingdom · Commercial intelligence')+_workspace(COMMERCIAL[tab],body,nav),OPPORTUNITIES,warm=True)


PREFERENCES = """
<form id="reading-lens">
  <label>Topics to prioritise<select name="topic"><option value="landscape">Economic structure</option>
  <option value="forces">Forces & Future</option><option value="inside">Operating relationships</option>
  <option value="opportunities">Commercial investigations</option></select></label>
  <label>Industries to prioritise<select name="industry"><option value="">All industries</option>
  <option value="Banking">Banking</option><option value="Aviation">Commercial Aviation</option>
  <option value="Energy">Energy & Utilities</option><option value="Technology">Technology</option></select></label>
  <label>News preferences<select name="edition"><option value="weekly">Weekly</option><option value="monthly">Monthly</option></select></label>
  <button type="submit">Save reading preferences</button>
  <output id="reading-status"></output>
</form>
<div class="warm-links"><a id="preferred-edition" href="/mundara/editions?period=weekly">Open preferred edition</a>
<a id="preferred-topic" href="/mundara/uk">Explore preferred topic</a>
<a id="preferred-industry" href="/mundara/uk">Explore preferred industry</a></div>
<script>
(() => {
 const form=document.getElementById('reading-lens');
 const key='mundara-reading-lens';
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
   const prior=JSON.parse(sessionStorage.getItem(key)||'{}');
   for (const select of form.querySelectorAll('select')) {
     if ([...select.options].some(option=>option.value===prior[select.name])) select.value=prior[select.name];
   }
 } catch {}
 links();
 form.addEventListener('submit', event => {
   event.preventDefault();
   links();
   const status=document.getElementById('reading-status');
   try {
     sessionStorage.setItem(key,JSON.stringify(Object.fromEntries(new FormData(form))));
     status.textContent='Saved for this browser tab.';
   } catch {
     status.textContent='Preferences apply to the links below for this visit.';
   }
 });
})();
</script>
"""


def profile():
    sections = ''.join(f'<section id="{title.lower().replace(" ","-") if title!="News preferences" else "news"}"><h2>{e(title)}</h2><p>{e(desc)}</p>{x._link(url,"Open "+title.lower())}</section>'
                       for title,desc,url in PROFILE_SECTIONS[3:])
    body = '<p>Personal records and changes are available through the protected workspace. Reading preferences apply within this browser tab.</p><section id="news"><h2>Reading preferences</h2>'+PREFERENCES+'</section>'+'<div class="profile-list">'+sections+'</div>'
    return x._document('My Profile',x._warm_banner('Personal workspace')+_workspace('My commercial profile',body,[
        (PROFILE,'My Profile',True),(PROFILE+'#news','Reading preferences',False),
        ('/flora/sales/pipeline','My saved pursuits',False),(OPPORTUNITIES+'?tab=buying','Buying activity',False),
        (GALLERY,'Explore industries',False),
    ]),PROFILE,warm=True)



def serve(path, selection):
    if path == EDITION:
        return editorial(selection.get('period','weekly'), selection.get('story'))
    if path in {OPPORTUNITIES,'/mundara/growth'}:
        return opportunities(selection.get('tab','funnel'))
    if path == PROFILE:
        return profile()
    if path == '/mundara/scenarios':
        return x.workbench(path, selection.get('cost','1'), selection.get('context'), selection.get('back','landscape'))
    view = selection.get('view','landscape')
    topic = selection.get('topic')
    if path == GALLERY and view == 'landscape' and topic in {None,'industries'}:
        return gallery(selection)
    if view == 'tools':
        return x.tools(path, selection.get('back','landscape'))
    return x.render(path, view, topic)
