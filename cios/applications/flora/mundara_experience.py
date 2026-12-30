"""Mundara's public composition over Flora's existing intelligence owners."""
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass
from decimal import Decimal
from html import escape as e
from pathlib import Path
from urllib.parse import urlencode

from . import easyjet_capabilities, intelligence_presentation as presentation, visual_v2, mundara_r2
from .mundara_views import ROOT, VIEWS, _company, _evidence, _policy
from .mundara_investment import investment
from .mundara_navigation import visitor_link
from . import mundara_connections as connected, mundara_twin_analysis as twin_analysis, mundara_decisions
from . import mundara_free, mundara_p41, mundara_p5, mundara_p51, mundara_p53


@dataclass(frozen=True)
class Place:
    title: str
    art: str
    parent: str
    detail: str
    domain: str = ''
    enterprise: bool = False


ENERGY = ROOT + '/energy'
GRID = ENERGY + '/national-grid'
BANKING = ROOT + '/banking'
AVIATION = ROOT + '/aviation'
TELECOM = connected.TELECOM
COST_SHOCKS = ('0', '0.5', '1', '1.5', '2')
PERSPECTIVES = {**VIEWS, 'tools': 'Tools Library'}
PLACES = {
    ROOT: Place('United Kingdom', 'uk', '', '/flora'),
    ENERGY: Place('Energy & Utilities', 'energy', ROOT, '/macro?market=GB'),
    GRID: Place('National Grid', 'energy', ENERGY, '', enterprise=True),
    BANKING: Place('UK Banking', 'banking', ROOT, '/industries/banking', 'banking'),
    BANKING + '/lloyds': Place('Lloyds Banking Group', 'lloyds', BANKING, '/enterprises/lloyds', 'banking', True),
    TELECOM: Place('Telecommunications', 'warm-telecom', ROOT, '/visual-v2/pestle?market=GB&factor=technological'),
    connected.BT: Place('BT Group', 'warm-telecom', TELECOM, '', enterprise=True),
    connected.TECH: Place('Technology', 'warm-technology', ROOT, ''),
    **{connected.TECH+'/'+key: Place(label, 'warm-technology', connected.TECH, '', enterprise=True)
       for key, label in connected.SUPPLIERS.items()},
    **{connected.TECH+'/'+key: Place(row['label'], 'warm-technology', connected.TECH, '', enterprise=True)
       for key, row in mundara_r2.providers().items() if key not in {'arm', 'bt', *connected.SUPPLIERS}},
    connected.ARM: Place('Arm', 'warm-technology', connected.TECH, '', enterprise=True),
    connected.GOV: Place('Central Government', 'warm-government', ROOT, ''),
    connected.DEFRA: Place('Defra', 'warm-government', connected.GOV, '', enterprise=True),
    AVIATION: Place('Commercial Aviation', 'aviation', ROOT, '/industries/aviation', 'aviation'),
    **{path: Place(profile.name, profile.art, profile.parent, '', enterprise=True)
       for path, profile in mundara_p53.PROFILES.items()},
    AVIATION + '/easyjet': Place('easyJet', 'easyjet', AVIATION, '/enterprises/easyjet', 'aviation', True),
}
INDUSTRIES = (
    ('Banking', BANKING, 'How funding and credit support customers'),
    ('Commercial Aviation', AVIATION, 'How airlines turn capacity into earnings'),
    ('Energy & Utilities', ENERGY, 'How networks connect investment to capacity'),
    ('Technology', connected.TECH, 'Eight districts, providers and comparisons'),
    ('Central Government', connected.GOV, 'How policy and delivery connect'),
    ('Telecommunications', TELECOM, 'Connectivity dependencies in the UK economy'),
)

STYLE = """
 .p72-reference-lead{margin:0 0 14px}.p72-reference-lead h1{font-size:clamp(1.65rem,3.5vw,2.75rem);margin:0 0 10px}.p72-reference-lead figure{margin:0}.p72-reference-lead figure img{display:block;width:100%;height:auto;max-height:300px;object-fit:contain;object-position:center;background:#f2f0e7;border-radius:7px}.p72-reference-lead figcaption{font-size:.75rem;color:var(--muted);margin:4px 0}
:root{--ink:#244c3c;--muted:#5b6c5f;--bg:#f4f1e7;--panel:#fffdf6;--desk:#ececdf;--line:#d1dbcc;--gold:#aa8756}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:14px/1.55 system-ui,sans-serif}
a{color:inherit;text-decoration-color:#8da78d;text-underline-offset:.22em}a:focus-visible,summary:focus-visible{outline:3px solid var(--gold);outline-offset:3px}
h1,h2,h3{font:normal 1.5rem/1.15 Georgia,serif;margin:0 0 .55em}h1{font-size:clamp(2rem,3.8vw,3.35rem)}
p{margin:0 0 .85em}small{color:var(--muted)}code{overflow-wrap:anywhere}img{display:block;width:100%;object-fit:cover}
.mast,.frame{max-width:1600px;margin:auto;padding:12px 24px}.mast,.mast nav,.perspective,.hero,.breadcrumbs{display:flex;align-items:center;gap:12px;flex-wrap:wrap}
.mast{justify-content:flex-start;border-bottom:1px solid #d4d8c9;background:#fbf9f1}.flora-link{margin-left:auto}.brand-strap{font-size:.72rem;color:var(--muted);max-width:125px}.brand{font:27px Georgia,serif;letter-spacing:4px;text-decoration:none}.mast nav a,.perspective a{padding:8px 10px;text-decoration:none;border-radius:4px}
a[aria-current]{background:#dce7d4;font-weight:700}.mast nav{gap:4px}.hero{isolation:isolate;position:relative;min-height:112px;align-items:end;padding:14px 18px;background:#244c3c;color:white;border-radius:6px;overflow:hidden}
.left nav{background:#244c3c;padding-inline:10px;border-radius:4px}.left nav a{color:white;border-color:#567363}.left nav a:hover{color:#f2e9d8}.hero img{position:absolute;inset:0;height:100%;z-index:0}.hero:before{content:"";position:absolute;inset:0;background:linear-gradient(0deg,#142c20dc,transparent 90%);z-index:1}.hero .breadcrumbs,.hero>span{position:relative;z-index:2}
.perspective{padding:8px 0;border-bottom:1px solid var(--line);margin-bottom:10px;gap:4px}.perspective .place-label{font:1.2rem Georgia,serif;margin-right:auto}.perspective a{min-height:36px}.perspective a{background:#efeee4;border:1px solid var(--line)}.perspective a[aria-current]{background:#dce7d4}
.shell{display:grid;grid-template-columns:minmax(150px, .75fr) minmax(0,2.65fr) minmax(215px,1fr);gap:16px;align-items:start}
.shell>*{min-width:0}.left,.desk,.centre article,.entry{padding:14px;background:var(--panel);border:1px solid var(--line);border-radius:6px}.centre article{padding:20px}
.operating-map .flow small{display:block;margin-top:4px;overflow-wrap:anywhere}
.left img{height:clamp(120px,15vw,225px);border-radius:4px;margin:0 0 12px}.left nav{display:grid}.left nav a{padding:8px 0;border-bottom:1px solid var(--line)}
.desk{background:var(--desk)}.desk h2{font-size:1.35rem}.desk dl{margin:0}.desk dt,.kicker{font-size:.72rem;font-weight:750;letter-spacing:.09em;text-transform:uppercase;color:#536b56}.desk dd{margin:2px 0 12px}
.centre article{margin:0 0 12px}.centre details{margin-top:12px}summary{cursor:pointer}.centre ul{padding-left:24px}
.deck{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:9px;margin:12px 0}.entry{display:block;text-decoration:none}.entry strong,.entry span{display:block}.entry span{color:var(--muted)}
.metrics{display:flex;gap:18px;flex-wrap:wrap;border-bottom:1px solid var(--line);margin-bottom:12px;padding-bottom:10px}.metrics strong,.amount{font:1.85rem Georgia,serif}
.bars{list-style:none;padding:0!important}.bars li{display:grid;grid-template-columns:minmax(110px,1.25fr) 2fr 3rem;align-items:center;gap:7px;margin:.45em 0}.bars meter{width:100%;height:14px;accent-color:#6b8970}.bars meter::-webkit-meter-optimum-value{background:#718e74}.measure-strip{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin:12px 0}.measure-strip div{padding:12px;background:#dfe8d9;border-radius:4px}.measure-strip strong{display:block;font:1.65rem Georgia,serif}
.flow{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));list-style:none;padding:0!important;gap:7px}.flow li{padding:10px;background:#e5ecdd;border-top:3px solid #769579}
.split{display:flex;height:15px;background:#ae8765;border-radius:6px;overflow:hidden}.split span:first-child{background:#466b59}.split span:nth-child(2){background:#7e9f7d}
.skip{position:absolute;left:12px;top:-100px;background:white;padding:10px}.skip:focus{top:8px;z-index:4}
/* Aviation Silver · perspective shell, adapted to usable container width. */
.frame{container-type:inline-size}
.shell{grid-template-columns:minmax(150px,18fr) minmax(0,58fr) minmax(205px,24fr)}
.centre{container-type:inline-size}
.centre h1{font-size:clamp(1.9rem,6.3cqi,2.8rem);text-wrap:balance;overflow-wrap:break-word}
.centre h2{font-size:clamp(1.2rem,4.4cqi,1.6rem)}
.shell article,.entry,.desk,.left{overflow-wrap:break-word}
.centre .entry,.m-worlds .m-card{min-width:0}
.bars li{grid-template-columns:minmax(7rem,1.4fr) minmax(0,2fr) minmax(3.7rem,max-content)}
.bars strong{text-align:right;font-variant-numeric:tabular-nums}
.measure-strip div{min-width:0;overflow-wrap:anywhere}.measure-strip strong{font-size:clamp(1.08rem,4cqi,1.65rem)}
.desk-jump{display:none}.centre form{display:flex;flex-wrap:wrap;gap:8px;align-items:center}.centre button,.centre select{font:inherit;color:inherit;border:1px solid var(--line);background:#e5ecdd;padding:7px;border-radius:4px;max-width:100%}
.gva-map{display:flex;gap:3px;height:2rem;border-radius:5px;overflow:hidden;margin:12px 0 4px}
.gva-map span{min-width:2px}.gva-map span:nth-child(1){background:#476d56}.gva-map span:nth-child(2){background:#7b977d}
.gva-map span:nth-child(3){background:#af986b}.gva-map span:nth-child(4){background:#b2bb92}
.gva-legend{display:flex;flex-wrap:wrap;gap:8px 14px;padding:0;list-style:none}
.gva-legend a{display:inline-block;padding:6px 0}.gva-legend strong{font-variant-numeric:tabular-nums}
.gva-legend li::before{content:"";display:inline-block;width:10px;height:10px;border-radius:2px;margin-right:5px;background:#476d56}
.gva-legend li:nth-child(2)::before{background:#7b977d}.gva-legend li:nth-child(3)::before{background:#af986b}.gva-legend li:nth-child(4)::before{background:#b2bb92}
.left nav a[aria-current]{color:#244c3c;background:#dce7d4;border-radius:4px;padding-left:6px}
@container (max-width:900px){
 .shell{grid-template-columns:minmax(0,1fr) minmax(190px,28%)}
 .left{grid-column:1/-1;display:flex;align-items:center;flex-wrap:wrap;gap:6px 10px;padding:8px 10px}
 .left img,.left .kicker,.left h2{display:none}.left nav{display:flex;flex-wrap:wrap;gap:4px 9px}
 .left nav a{padding:7px 4px;border:0}.hero{min-height:94px}
}
@container (max-width:735px){
 .shell{grid-template-columns:minmax(0,1fr)}
 .desk-jump{display:inline-block;margin-left:auto}.desk{grid-column:1}
}
@container (max-width:550px){.hero{min-height:80px}.centre article{padding:12px}.deck,.flow{grid-template-columns:1fr}.gva-legend{gap:3px 10px}}
@container (max-width:350px){
 .bars li{grid-template-columns:minmax(0,1fr) minmax(0,1fr) minmax(3.1rem,max-content);gap:5px}
 .measure-strip{grid-template-columns:1fr}.measure-strip div{display:flex;gap:10px;align-items:center}
}
@media(max-width:700px){.mast,.frame{padding-inline:12px}.brand-strap{display:none}.mast nav{order:3;width:100%}.mast nav a{padding:6px 8px}}
@media print{
 @page{margin:13mm}
 body{background:white;font-size:10pt;color:#172d22}
 .mast,.frame{max-width:none;margin:0;padding:0}.frame,.centre{container-type:normal}
 .mast nav,.flora-link,.skip,.desk-jump,.left,.perspective a:not([aria-current]){display:none!important}
 .hero{min-height:70px;print-color-adjust:exact;-webkit-print-color-adjust:exact}
 .shell{display:block}.centre h1,.m-home h1{font-size:24pt}.centre h2{font-size:15pt}
 .centre article,.desk,.m-card,.m-small{break-inside:avoid;background:white}.hero .breadcrumbs a,.hero .breadcrumbs,.hero span{color:white}
 .desk{margin-top:10mm}.gva-map,.gva-legend,.bars,.measure-strip{print-color-adjust:exact;-webkit-print-color-adjust:exact}
 .home-hero,.m-hero{min-height:140px}.m-hero-art,.m-card-art{min-height:100px;print-color-adjust:exact;-webkit-print-color-adjust:exact}
 .m-worlds,.m-lower{grid-template-columns:repeat(2,minmax(0,1fr))}.deck{grid-template-columns:repeat(2,minmax(0,1fr))}
}

"""


def _link(url, label, current=False):
    selected = ' aria-current="page"' if current else ''
    return f'<a href="{e(url, quote=True)}"{selected}>{e(label)}</a>'


def _art(name):
    return f'<img src="/mundara/art/{e(name)}" alt="" width="768" height="400">'


from contextlib import contextmanager
from contextvars import ContextVar

_SIGNED_IN = ContextVar('mundara_authenticated_navigation', default=False)
_NAV_HEADERS = ContextVar('mundara_preference_headers', default=None)


def signed_in():
    return _SIGNED_IN.get()


def commercial_navigation():
    return _NAV_HEADERS.get() is not None


def perspectives(choices):
    return tuple((key, label) for key, label in choices.items()
                 if commercial_navigation() or key not in {'opportunities', 'tools'})


def public_deck(rows):
    return _deck(row for row in rows if commercial_navigation() or visitor_link(row[1]))


def personal_mission():
    from .commercial_mission import resolve_commercial_mission
    headers = _NAV_HEADERS.get()
    return resolve_commercial_mission(headers) if headers else None


@contextmanager
def navigation(headers):
    from .access import require_capability
    from .security import verified_context

    context = verified_context(headers) if headers else None
    try:
        commercial = bool(context and require_capability(headers, 'commercial_context.view'))
    except (PermissionError, OSError):
        commercial = False
    token = _SIGNED_IN.set(bool(context and context.verified_human))
    preferences = _NAV_HEADERS.set(headers if commercial else None)
    try:
        yield
    finally:
        _NAV_HEADERS.reset(preferences)
        _SIGNED_IN.reset(token)


def _document(title, body, current, *, warm=False, growth_url=''):
    from . import mundara_editorial, mundara_p54, mundara_atlas, mundara_p8

    links = (('/', 'Insight Atlas'), (ROOT, 'Explore'), (mundara_atlas.METHOD, 'Explained'))
    if signed_in():
        links += ((mundara_atlas.PERSONAL, 'My Atlas'),)
    if growth_url or commercial_navigation():
        links += (('/mundara/profile', 'My Profile'), (growth_url or '/mundara/opportunities', 'My Opportunities'))
    links += (('/auth/sign-out', 'Sign out'),) if growth_url or signed_in() else (('/auth/sign-in', 'Sign in'),)
    nav = ''.join(_link(url, label, url == current) for url, label in links)
    warm_style = (Path(__file__).with_name('mundara_art') / 'warm.css').read_text() if warm else ''
    primary = f'<nav aria-label="Primary">{nav}</nav>'
    p5_style = mundara_p5.STYLE + mundara_p51.STYLE + mundara_p53.STYLE + (mundara_p54.STYLE if 'p54-' in body else '') if 'class="p5-layout"' in body else ''
    p5_script = mundara_p5.SCRIPT + (mundara_p54.SCRIPT if 'p54-' in body else '') if p5_style else ''
    navigation_status = mundara_p5.navigation_status() if 'id="p5-context"' in body else ''
    free = not signed_in() and not growth_url
    body = mundara_p8.utility(body, current)
    access = mundara_p8.account(signed_in())

    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
    <meta name="viewport" content="width=device-width,initial-scale=1"><meta name="application-name" content="Groe"><meta name="description" content="Groe — Insight. Investment. Sales."><meta property="og:site_name" content="Groe"><title>{e(title)} · Groe</title>
    <style>{STYLE}{warm_style}{mundara_free.STYLE + mundara_editorial.STYLE if free else ''}{mundara_editorial.P41_STYLE}{mundara_editorial.P43_STYLE if free else ''}{p5_style}{mundara_atlas.STYLE}{mundara_p8.STYLE}</style></head><body{' class="free-surface"' if free else ''}><a class="skip" href="#content">Skip to intelligence</a>
    <header class="mast"><a class="brand" href="/" aria-label="groe">gr<span class="p8-mark" aria-hidden="true"></span>e</a><span class="brand-strap">Insight. Investment. Sales.</span>{primary}{access}
    </header><div class="frame">{body}</div>{navigation_status}{p5_script}</body></html>"""


def _warm_banner(label):
    return f'<div class="hero">{_art("home")}<span>{e(label)}</span></div>'


def _deck(rows):
    return '<div class="deck">' + ''.join(
        f'<a class="entry" href="{e(url, quote=True)}"><strong>{e(label)} →</strong><span>{e(copy)}</span></a>'
        for label, url, copy in rows
    ) + '</div>'


def _desk(take, why, challenge, watch, question, evidence):
    if not signed_in():
        return (f'<details id="intelligence-desk"><summary>Supporting evidence</summary>{evidence}</details>'
                if evidence else '')
    rows = (('What matters', take), ('Why it matters', why), ('Challenge the conclusion', challenge),
            ('What to watch', watch), ('Next question', question))
    return '<aside class="desk" id="intelligence-desk" aria-labelledby="desk-title"><h2 id="desk-title">Intelligence Desk</h2><dl>' + ''.join(
        f'<dt>{label}</dt><dd>{e(value)}</dd>' for label, value in rows
    ) + '</dl><details><summary>Supporting evidence</summary>' + evidence + '</details></aside>'


def _sources(rows):
    return '<ul>' + ''.join(
        '<li>' + _link(row['url'], row['title']) + ' · ' + e(row.get('locator', '')) + '</li>'
        for row in rows
    ) + '</ul>'


def _article(title, text):
    return f'<article><h2>{e(title)}</h2><p>{e(text)}</p></article>'


def _flow(*steps):
    return '<ol class="flow">' + ''.join(f'<li>{e(step)}</li>' for step in steps) + '</ol>'


OUTPUT_GROUPS = (
    ('services', 'Services', 'GHIJKLMNOPQRST'),
    ('production', 'Production', 'BCDE'),
    ('construction', 'Construction', 'F'),
    ('agriculture', 'Agriculture & fishing', 'A'),
)
COUNTRY_TOPICS = {
    'landscape': (('economy', 'UK Economy'), ('industries', 'Industries'))
                 + tuple((key, label) for key, label, _ in OUTPUT_GROUPS),
    'forces': (('political', 'Political'), ('economic', 'Growth and demand'), ('social', 'Social'),
               ('technological', 'Technology'), ('legal', 'Regulation'), ('environmental', 'Climate and energy')),
    'inside': (('flows', 'Income and demand'), ('infrastructure', 'Infrastructure dependencies')),
    'opportunities': (('power', 'Power and capacity'), ('resilience', 'Resilience and reporting')),
}


LOCAL_TOPICS = {
    (connected.TECH, 'landscape'): (('economics', 'UK Digital Sector economics'), ('enterprises', 'Provider directory'), *connected.LABELS.items()),
    (BANKING, 'inside'): (('payments', 'Payments and controls'),),
    (BANKING + '/lloyds', 'landscape'): (('divisions', 'Divisional returns'), ('funding', 'Customer funding')),
    (AVIATION, 'landscape'): (('economics', 'Industry economics'), ('capacity', 'Capacity and demand')),
    (AVIATION + '/easyjet', 'landscape'): (('fleet', 'Fleet'), ('network', 'Network')),
    (AVIATION + '/easyjet', 'inside'): tuple(easyjet_capabilities.CAPABILITIES.items()),
    (AVIATION + '/easyjet', 'forces'): tuple(easyjet_capabilities.CAPABILITIES.items()),
    (ENERGY, 'landscape'): (('overview', 'Industry overview'), ('economics', 'Economics'), ('enterprises', 'Enterprises')),
    (ENERGY, 'forces'): (('allowance', 'Regulatory allowance'),),
    (ENERGY, 'inside'): (('value-system', 'Value system'), ('suppliers', 'Suppliers & relationships'), ('connected', 'Connected intelligence')),
    (ENERGY, 'opportunities'): (('investigations', 'Commercial investigations'), ('programmes', 'Programmes'), ('buying', 'Buying & suppliers'), ('watchpoints', 'Watchpoints')),
    (GRID, 'landscape'): (('overview', 'Overview'), ('financial-performance', 'Financial performance'), ('investment', 'Investment reconciliation')),
}


def _topics(path, view):
    if path in mundara_p53.PROFILES:
        return ()
    if path == ROOT:
        return COUNTRY_TOPICS[view]
    topics = LOCAL_TOPICS.get((path, view), ())
    keys = dict(topics)
    topics += tuple(item for item in mundara_p5.topics(path,view) if item[0] not in keys)
    if path in {route for _, route, _ in INDUSTRIES} and view == 'landscape' and 'enterprises' not in dict(topics):
        topics += (('enterprises', 'Enterprises'),)
    keys = dict(topics)
    topics += tuple(item for item in twin_analysis.TOPICS.get(view, ()) if item[0] not in keys)
    if view == 'forces' and path in mundara_decisions.BRIEFS:
        topics = (('decision', 'Decision brief'),) + topics
    return topics + (('qualification', 'Commercial investigation'),) if view == 'opportunities' else topics


def valid_topic(path, view, topic):
    if path in mundara_p53.PROFILES:
        return view in {"landscape", "inside", "forces"} and topic is None
    if topic is None:
        return True
    if path == ROOT and view == 'landscape':
        from .mundara_fiscal import MEASURES

        if topic in {'fiscal', 'coverage', 'structure'} or (topic.startswith('fiscal-') and topic[7:] in MEASURES):
            return True
    return view in VIEWS and topic in dict(_topics(path, view))


def valid_back(path, back):
    view, sep, topic = back.partition('.')
    return view in VIEWS and (not sep or bool(topic) and valid_topic(path,view,topic))


def _return_url(path, back):
    view, sep, topic = back.partition('.')
    if sep:
        return _topic_url(view, topic, path)
    return path if view=='landscape' else path+'?view='+view


def _topic_url(view, key, path=ROOT):
    return path + '?view=' + view + '&topic=' + key


def _output_map(districts):
    groups = [(key, label, sum(row['weight_per_thousand'] for row in districts if row['sic'] in sections))
              for key, label, sections in OUTPUT_GROUPS]
    bands = ''.join(f'<span style="flex:{weight}"></span>' for _, _, weight in groups)
    legend = ''.join('<li>' + _link(_topic_url('landscape', key), f'{label} {weight / 10:.1f}%') + '</li>'
                     for key, label, weight in groups)
    return f"""<article id="structure"><h2>Where the UK creates value</h2>
    <figure><figcaption>Share of UK GVA · 2024 · current basic prices</figcaption>
    <div class="gva-map" aria-hidden="true">{bands}</div><ul class="gva-legend">{legend}</ul></figure>
    <small>Groups sum the published rounded SIC weights. The shares can exceed 100% in total due to rounding.</small></article>"""


def _output_rows(rows):
    bars = []
    for row in rows:
        share = row['weight_per_thousand'] / 10
        label = e(row['label'], quote=True)
        bars.append(f'<li><span>{label}</span><meter min="0" max="20" value="{share}" aria-label="{label} share of UK GVA"></meter><strong>{share:.1f}%</strong></li>')
    return '<ul class="bars">' + ''.join(bars) + '</ul>'


def _policy_timeline(factors):
    """Index milestones only when their dated disclosures are available."""
    reviewed = dict(factors)
    milestones = (
        ('environmental', 'January 2027', 'FCA reporting periods begin for specified listed issuers', 'January 2027'),
        ('environmental', '2028', 'First reporting under those FCA rules', '2028'),
    )
    entries = []
    for key, when, label, date_marker in milestones:
        item = reviewed.get(key)
        if item and item['sources'] and date_marker in item['text']:
            entries.append(f'<li><strong>{e(when)}</strong><br>{e(label)}</li>')
    if not entries:
        return ''
    return ('<aside class="ed-rail"><h3>Policy timetable</h3><ol class="ed-timeline">'
            + ''.join(entries) + '</ol></aside>')


def _country(view, topic=None):
    data = visual_v2.basis()
    growth = data['growth']
    districts = sorted(data['districts'], key=lambda row: row['weight_per_thousand'], reverse=True)
    evidence = _sources(data['sources']) + '<p>' + _link(ROOT+'?topic=economy#national-accounts', 'Full national accounts view') + '</p>'
    if not signed_in():
        evidence += '<p>' + _link(ROOT+'?topic=coverage', 'Explainability & Coverage') + '</p>'
        if view == 'landscape' and topic == 'economy':
            evidence += '<p>' + _link(ROOT+'?view=inside&topic=infrastructure', 'Infrastructure dependencies') + '</p>'
    if view == 'landscape':
        from . import leadership_agenda as agenda
        if agenda.fingerprint(data) != agenda._pins().get('existing_economy'):
            title = 'National accounts temporarily unavailable'
            return title, _deck(INDUSTRIES), _desk(title, 'The underlying data revision needs review.', 'No figures are shown for an unrecognised dataset.', 'A reviewed ONS revision.', 'Which industry do you want to explore?', evidence)
        if topic == 'industries':
            title = 'One economy, different operating models'
            return title, _deck(INDUSTRIES) + _output_map(districts), _desk(
                'Each industry turns different inputs into value.', 'A shared shock can affect margins, capacity and demand in different ways.',
                'Broad SIC sections do not measure the smaller industries shown here.', 'Whether a change is shared or specific to an industry.',
                'Which operating model makes the change commercially important?', evidence)
        selected = next(((label, sections) for key, label, sections in OUTPUT_GROUPS if key == topic), None)
        if selected:
            label, sections = selected
            rows = [row for row in districts if row['sic'] in sections]
            main = f'<article><h2>Contribution by SIC section</h2><p>Percentage of UK GVA, 2024, at current basic prices.</p>{_output_rows(rows)}</article>'
            children = {'services': INDUSTRIES[:2] + INDUSTRIES[3:], 'production': INDUSTRIES[2:3]}
            main += _deck(children.get(topic, ()))
            return label, main + _output_map(districts), _desk(
                f'{label} is one part of UK value added.', 'The section breakdown identifies where activity is concentrated.',
                'A large share of current-price output does not establish faster growth or higher productivity.',
                'Volume changes and revised national accounts.', 'Which section has the most exposure to the change you are investigating?', evidence)
        indicators = f"""<div class="metrics"><div><strong>{e(data['display_total'])}</strong><br>2024 UK GVA · current basic prices</div>
        <div><strong>{growth['value_pct']:.1f}%</strong><br>Real GDP change · {e(growth['period'])}<br><small>vs {e(growth['comparison'])}</small></div></div>
        {_output_map(districts)}"""
        if not signed_in() and topic == 'economy':
            from .mundara_warm import fiscal_summary, economic_context

            indicators = ('<div class="ed-columns ed-economy"><div>' + indicators + economic_context() + '</div>'
                          + fiscal_summary() + '</div>')
        main = indicators + f"""
        {mundara_free.operating_sequence('How output, income and demand connect', (
            ('Production', 'Labour and capital turn intermediate inputs into value added. The sector chart shows where this happened.'),
            ('Income', 'Production creates wages and operating surplus. Taxes and transfers change the income available to spend.'),
            ('Demand', 'Consumption, investment, government spending and exports determine demand. Imports serve demand without adding UK output.'),
        ))}
        <article><h2>Public finances and shared infrastructure</h2>
        <p>Use the fiscal series for comparable annual spending, taxes, debt and borrowing. Debt is a stock. Spending and borrowing are flows. Energy and connectivity can constrain delivery at a specific site.</p></article>
        {("<p>" + _link(ROOT+"?view=inside&topic=infrastructure", "Infrastructure dependencies") + "</p>") if signed_in() else ""}
        <details><summary>All industry contributions</summary>{_output_rows(districts)}</details>"""
        desk = ('The output base is broad and recent growth was services-led.', 'Sector mix gives a better starting point for commercial questions than the national average.',
                'The GDP growth period and GVA structure year differ. Broad sectors are wider than the industry twins.',
                'Whether output growth spreads to production and construction.', 'Which part of a customer’s market is actually growing?')
        return 'The shape of the UK economy', main, _desk(*desk, evidence)
    if view == 'forces':
        keys = (topic,) if topic else tuple(key for key, _ in COUNTRY_TOPICS['forces'])
        factors = [(key, visual_v2.insight(key)) for key in keys]
        main = ''.join(f'<article><p class="p41-factor">{e(visual_v2.FACTORS[key][0])}</p><h3>{e(item["title"])}</h3><p>{e(item["text"])}</p><p>{e(item["effect"])}</p><details><summary>Evidence and limits</summary><p>{e(item["details"])}</p>{_sources(item["sources"])}</details></article>' for key, item in factors)
        main += _flow('Order and demand outlook', 'Capacity or resilience constraint', 'Enterprise decision to investigate')
        if topic:
            item = factors[0][1]
            return dict(COUNTRY_TOPICS['forces'])[topic], main, _desk(
                item['title'], item['effect'], item['details'], 'A dated change in obligations, exposure or operating outcomes.',
                'Which industry or enterprise has evidence of this effect?', _sources(item['sources']))
        desk = ('Growth and resilience pressures reach different enterprises through different channels.', 'A capacity bottleneck and a demand shortfall imply different commercial responses.',
                'An aggregate movement establishes no enterprise impact.', 'Policy timing and actual capacity evidence.', 'Which dependency would first constrain delivery?')
        if not signed_in():
            shifts = (
                ('Demand and growth', 'Sector mix determines how changes in aggregate demand translate into individual business performance.'),
                ('Capacity and resilience', 'Infrastructure, skills and technology can constrain delivery even when demand exists.'),
                ('Policy and obligations', 'Timing, scope and accountable bodies determine which requirements actually affect a service.'),
            )
            cards = ''.join(
                f'<article class="p41-force"><p class="p41-factor">{e(visual_v2.FACTORS[key][0])}</p>'
                f'<h3>{e(item["title"])}</h3><p>{e(item["text"])}</p></article>'
                for key, item in factors)
            support = ''.join(
                f'<section><h3>{e(visual_v2.FACTORS[key][0])}</h3><p>{e(item["effect"])}</p>'
                f'<p>{e(item["details"])}</p>{_sources(item["sources"])}'
                f'<p>{_link(_topic_url("forces", key), "Detailed " + visual_v2.FACTORS[key][0].lower() + " context")}</p></section>'
                for key, item in factors)
            main = (mundara_p41.strategic_brief(shifts)
                    + '<section class="p43-pestle" aria-label="PESTLE analysis"><h2>PESTLE · External forces</h2>'
                    '<p>Reviewed UK context, not an inference about a particular industry or company.</p>'
                    f'<div class="p41-force-grid">{cards}</div></section>'
                    '<div class="p43-country-outlook"><section class="p43-outlook"><h2>Future outlook</h2>'
                    '<ul><li>Will real growth broaden across the economy?</li>'
                    '<li>Where do infrastructure or skills constrain delivery?</li>'
                    '<li>Which obligations are effective, and what are the measured outcomes?</li></ul></section>'
                    + _policy_timeline(factors) + '</div>'
                    '<details class="p43-evidence"><summary>Evidence and limits</summary>'
                    + support + '<section><h3>National accounts</h3>' + evidence + '</section></details>')
            return 'Forces shaping the UK', main, '' 
        return 'What is changing the UK?', main, _desk(*desk, evidence)

    if view == 'inside':
        main = _article('Production creates income', 'Businesses create value added from labour, capital and intermediate inputs. Industry GVA shows where that activity takes place.') + _flow('Production and services', 'Household and business income', 'Demand and investment')
        infrastructure = _article('Infrastructure changes what can be delivered', 'Energy and connectivity underpin business activity. Test dependencies at site and project level before assuming that a national constraint applies.') + _deck(INDUSTRIES)
        if topic == 'infrastructure':
            return 'Infrastructure dependencies', infrastructure + _flow('Energy supply', 'Digital infrastructure', 'Service delivery'), _desk(
                'Electricity and connectivity can constrain a delivery timetable.', 'The bottleneck can sit outside the end customer’s own estate.',
                'A national dependency does not establish a constraint at a named site.', 'Connection and commissioning dates.',
                'Which specific service or site depends on the milestone?', _link(ENERGY+'?view=inside', 'Inspect the energy operating mechanism'))
        if topic != 'flows':
            main += infrastructure
        desk = ('The economy connects through demand, financing and shared infrastructure.', 'A limit at an upstream supplier can affect industries that do not buy directly from it.',
                'The flows describe mechanisms. They are not quantified input–output or company relationships.',
                'Named investment projects, financing decisions and delivery dates.', 'Which upstream milestone controls a customer’s timetable?')
        return 'How the UK economy works', main, _desk(*desk, evidence)
    main = _article('Power and digital capacity', 'Grid investment and demand for reliable connectivity form a research lead. Validate geography, commissioning dates, demand and the buyer before drawing a commercial conclusion.')
    resilience = _article('Resilience and reporting', 'Policy and sector evidence point to changes worth investigating. Establish the effective obligations, affected workflow and incumbent capability.')
    if topic == 'resilience':
        return 'Resilience and reporting', resilience + _deck(INDUSTRIES[:2]), _desk(
            'Identify the regulation and its reporting scope.', 'An effective date changes planning only for organisations and workflows it covers.',
            'A rule establishes no unmet need or open procurement.', 'A named organisation’s published readiness or delivery plan.',
            'What requirement is new, and which existing capability addresses it?', _link(_topic_url('forces', 'legal'), 'Inspect the UK regulatory context'))
    if topic == 'power':
        return 'Power and digital capacity', main + _deck(INDUSTRIES[2:]), _desk(
            'An infrastructure milestone can govern when demand is serviceable.', 'Dates and location determine whether the constraint matters commercially.',
            'A company investment figure is not a site connection commitment.', 'Published connection timing and the named operator.',
            'Which location and customer decision are linked?', _link(ENERGY+'?view=opportunities', 'Investigate network project signals'))
    main += resilience
    main += _flow('Research lead: plausible issue', 'Buying signal: evidenced action', 'Qualified opportunity: governed in Groe Sales') + _deck(INDUSTRIES)
    desk = ('Power availability and operational resilience warrant targeted investigation.', 'The value comes from validating a specific decision and its constraints.',
            'An announced programme or policy is insufficient to establish buying intent.',
            'A named buyer, procurement notice or funded delivery milestone.', 'Who owns the decision and what evidence would show it is open?')
    return 'Where change could become work', main, _desk(*desk, evidence)


ECONOMIC_MODELS = {
    'banking': {
        'industry': ('Funding, credit and customer outcomes', 'Banks turn funding into lending and services. The spread must absorb operating costs, impairment and capital costs.',
                     ('Collect deposits and wholesale funding', 'Deploy credit and deliver payments', 'Absorb loss and earn returns')),
        'enterprise': ('How Lloyds makes money', 'Retail and Commercial Banking link deposits, lending and payments. Insurance, pensions and investments earn on a different basis.',
                       ('Attract and retain customers', 'Deploy funding and price risk', 'Earn income after operating costs and impairment')),
        'inside': ('Customer operations, payments and credit', 'A decision at origination affects servicing, fraud checks and collections downstream.',
                   ('Originate and approve', 'Service and control', 'Resolve exceptions and recover')),
        'forces': ('Rates, competition and resilience', 'Repricing affects funding and lending at different speeds. Operational resilience requirements also affect how changes are delivered.',
                   ('Repricing or regulation', 'Product and operating response', 'Check outcomes and control performance')),
        'question': 'Which customer or operating outcome would establish that the intended change is working?',
        'signals': ('LBG-A2030-PLATFORMS', 'LBG-ENVOY-CONTROLS', 'LBG-BRAND26-TIMING'),
    },
    'aviation': {
        'industry': ('How flying converts activity into returns', 'Airlines sell capacity that expires at departure while aircraft, people and infrastructure must be financed ahead of demand.',
                     ('Commit fleet and slots', 'Sell seats and ancillary services', 'Fly, recover and turn aircraft')),
        'enterprise': ('How easyJet turns aircraft time into value', 'Network choices and customer demand govern how quickly planned seat capacity becomes revenue. Recovery cost and asset utilisation change the outcome.',
                       ('Deploy aircraft to a route', 'Convert demand into bookings', 'Deliver the schedule and recover disruption')),
        'inside': ('From schedule to reliable operation', 'Fleet availability, crew and ground turnaround affect both completion and recovery. A disrupted rotation can affect later departures.',
                   ('Plan the rotation', 'Coordinate aircraft, crew and ground', 'Recover and protect the next flight')),
        'forces': ('Cost, capacity and customer demand', 'Fuel, airport constraints and disruption can affect unit economics. Network mix and the ability to reprice determine who absorbs the effect.',
                   ('Cost or demand change', 'Adjust schedule and price', 'Track utilisation and recovery')),
        'question': 'Which measured operating outcome would justify changing fleet, airport or recovery practice?',
        'signals': ('AV-MRO', 'AV-CHAT', 'AV-FLEET', 'AV-NETWORK'),
    },
}


def _industry_facts(path, place, model, view):
    from .supabase_identity import public_read

    with public_read():
        return _eligible_industry_facts(path, place, model, view)


def _eligible_industry_facts(path, place, model, view):
    from .research_intelligence import source_import
    from .visual_streams import Context, current_data

    if path == AVIATION + '/easyjet':
        from . import easyjet_capabilities
        ids = ('AV-FLEET', 'AV-NETWORK') if view == 'landscape' else model['signals']
        data = easyjet_capabilities._data()
        return tuple(item for key in ids if (item := easyjet_capabilities.fact(data, key)))
    if path == BANKING + '/lloyds':
        from .lloyds_gold import facts_for
        data = current_data(Context('lloyds', 'landscape'))
        facts = facts_for(data)
        ids = ('LBG-Q326-PROFIT', 'LBG-Q326-DEPOSITS') if view == 'landscape' else model['signals']
        return tuple(facts[key] for key in ids if key in facts)
    if place.enterprise:
        return ()
    from .research_intelligence.model import load_assessment
    data = load_assessment(place.domain)
    if source_import.working_restricted(data):
        return ()
    return tuple(
        item for claim in data['claims']
        if claim['asset_id'] == data['industry_twin_id']
        and claim.get('verification') == 'source_supported'
        and (item := presentation.claim_view(data, claim)) is not None
        and presentation.eligible(item)
    )[:4]


def _sector(path, place, view, topic=None):
    model = ECONOMIC_MODELS[place.domain]
    if view == 'opportunities':
        title = 'Which change is still open?'
        text = 'Use current disclosures to form a research question. Confirm the buyer, open decision and purchasing path independently.'
        steps = ('Research lead', 'Evidence of a buying signal', 'Qualify in the authorised workspace')
    else:
        key = ('enterprise' if place.enterprise else 'industry') if view == 'landscape' else view
        title, text, steps = model[key]
    try:
        facts = _industry_facts(path, place, model, view)
    except (ValueError, OSError, KeyError, PermissionError):
        facts = ()
    focused = {
        'fleet': ('Fleet availability', 'Fleet size is one input to deployable capacity. Maintenance, crew and aircraft configuration help determine usable seats.', '356 aircraft'),
        'network': ('Network planning', 'Route count describes network breadth. Check frequency, seasonality and route contribution before inferring market strength.', '1,202 routes'),
        'capacity': ('Airport capacity and passenger demand', 'Airport passenger journeys describe throughput. Slots and turnaround determine when airlines can serve that demand.', '302m passenger journeys'),
        'funding': ('Customer funding', 'Deposit balances help fund lending. The cost, mix and stability of those balances matter for margin and liquidity.', 'deposits'),
        'payments': ('Payments and controls', 'A payment moves from initiation through authorisation and settlement. Exceptions, fraud controls and third-party reporting affect service continuity.', 'reporting'),
    }.get(topic)
    if (path == AVIATION + '/easyjet' and topic in easyjet_capabilities.CAPABILITIES
            and view in {'inside', 'forces'}):
        from .supabase_identity import public_read
        from .visual_streams import Context

        title = easyjet_capabilities.CAPABILITIES[topic]
        with public_read():
            body = easyjet_capabilities.capability(Context('easyjet', view, detail=topic),
                                                   easyjet_capabilities._data(), embedded=True)
        return title, '<article>' + body + '</article>', _desk(
            title, text, 'The operating sequence describes a mechanism. Outcomes depend on the cited disclosures.',
            'Changes in availability, customer demand and service outcomes.',
            model['question'], _link('#content', 'Inspect the capability evidence'))
    if focused:
        title, text, marker = focused
        selected = [item for item in facts if marker.casefold() in item.text.casefold()]
        proof = ''.join(presentation.render(item, compact=True) for item in selected)
        main = _article(title, text) + '<article><h2>Reported evidence</h2>' + (proof or '<p>There is no eligible disclosure for this topic.</p>') + '</article>'
        return title, main + _deck([('Detailed intelligence', _detail(place, view), 'Continue in the existing operating view')]), _desk(
            title, text, 'The measure or policy applies only to its named scope and period.',
            'Evidence of operating performance, timing or changes in exposure.', model['question'],
            proof or _link(_detail(place, view), 'Inspect detailed intelligence'))
    if topic == 'divisions':
        title = 'Divisional returns'
        comparison = _lloyds_comparisons() or '<p>The comparable reported division figures are currently unavailable.</p>'
        return title, comparison, _desk(
            'The businesses earn returns on different models.', 'A group result can mask different performance across operating segments.',
            'The comparison uses underlying profit before tax for the same half year. It does not measure statutory profit or risk-adjusted returns.',
            'Income, operating costs and impairment by division.', 'Which line explains the principal difference?',
            _link('/enterprises/lloyds?stream=landscape&focus=economics&detail=divisions', 'Inspect the financial reconciliation'))
    public_industry = not place.enterprise and topic is None and view in {'landscape', 'inside'}
    if public_industry:
        from .supabase_identity import public_read
        with public_read():
            selected = (('finance', 'market') if view == 'landscape' else ())
            facts = tuple(dict((item.text, item) for key in selected
                               for item in twin_analysis.statements('', place.domain, key)).values())
    market = None
    if path == AVIATION and view == 'landscape' and topic is None and not signed_in():
        market = next((item for item in facts if '302m passenger journeys' in item.text), None)
    facts_html = ''.join(presentation.render(item, compact=True) for item in facts if item is not market)
    main = f'<article id="mechanism"><h2>{e(title)}</h2><p>{e(text)}</p>{_flow(*steps)}</article>'
    if place.enterprise and place.domain == 'banking' and view == 'landscape':
        main += _lloyds_comparisons()
    outlook = None
    if not place.enterprise and place.domain == 'aviation' and view == 'landscape':
        outlook = next((item for item in facts if all(value in item.text for value in ('USD1.165trn', 'USD23bn', '2.0%'))), None)
        if topic is None:
            main = mundara_free.opening(path, view) or main
        if outlook is not None:
            main = _aviation_economics(outlook, market) + main
        elif market is not None:
            main = ('<article><h2>UK airport throughput</h2>' + presentation.render(market, compact=True)
                    + '</article>' + main)
    if public_industry:
        if place.domain == 'banking' and view == 'landscape':
            main = mundara_free.opening(path, view) + _lloyds_comparisons(enterprise_example=True)
        if view == 'inside':
            main = mundara_free.opening(path, view) or main
        if outlook is not None:
            facts_html = ''.join(presentation.render(item, compact=True) for item in facts if item is not outlook and item is not market)
        if facts_html:
            main += '<details id="evidence"><summary>Reported industry evidence</summary>' + facts_html + '</details>'
    else:
        main += '<article id="evidence"><h2>Reported evidence</h2>' + (facts_html or '<p>No matching eligible disclosure is available for this view.</p>') + '</article>'
        if place.enterprise and _detail(place, view) and (commercial_navigation() or visitor_link(_detail(place, view))):
            main += '<p>' + _link(_detail(place, view), 'Inspect existing detailed analysis') + '</p>'
    desk = _desk(steps[0], text, 'The operating sequence is an analytical model. Disclosures apply only to their named entity and period.',
                 'Evidence of an actual change in cost, capacity, demand or customer outcomes.', model['question'],
                 facts_html or '<p>Use the detailed intelligence view to inspect the available sources.</p>')
    if public_industry and not signed_in():
        desk = ''
    elif outlook is not None:
        desk = _desk('A thin global forecast margin leaves little room for an unoffset cost shock.',
                     'Fuel, labour and turnaround costs translate into earnings quickly when yields and volumes cannot adjust.',
                     'This is global forecast arithmetic. A carrier’s route mix, hedging and pricing can produce very different results.',
                     'Unit cost excluding fuel, realised yield, load factor and operating cash flow.',
                     'Which carrier can absorb higher unit costs without eroding the economics of its network?',
                     presentation.render(outlook, compact=True))
    return title, main, desk


def _aviation_economics(outlook, market=None):
    measures = '<div class="measure-strip"><div><strong>$1.165tn</strong>Global revenue</div><div><strong>$23bn</strong>Net profit</div><div><strong>2.0%</strong>Net margin</div></div>'
    basis = '<details><summary>Forecast basis and source</summary>' + presentation.render(outlook, compact=True) + '</details>'
    traffic = ('<h3>UK airport throughput</h3>' + presentation.render(market, compact=True)
               + '<p>The UK and Crown Dependency traffic series and global forecast cover different populations.</p>'
               if market is not None else '')
    return (
        '<article><p class="kicker">Global airline outlook · June 2026 forecast</p>'
        + measures + '<h2>From passenger spend to profit and cash</h2>'
        + _flow('Passenger and ancillary revenue', 'Fuel, labour, airport and asset costs', 'Earnings and reinvestment')
        + '<p><strong>Test a cost shock.</strong> At a 2% net margin, a cost increase equal to 1% of revenue would halve earnings if revenue, tax and all other costs were unchanged.</p>'
        + '<p>That is a sensitivity example. A carrier’s network mix, hedging and ability to reprice can change the result.</p>'
        + basis + traffic + '</article>')


def _lloyds_comparisons(*, enterprise_example=False):
    from . import lloyds_gold as gold
    from .supabase_identity import public_read

    with public_read():
        lines = gold.economic_lines(gold.economic_research('lloyds-h1'))
        labels = (('retail', 'Retail'), ('commercial', 'Commercial Banking'),
                  ('retirement', 'Insurance, Pensions & Investments'), ('central', 'Equity & Central'))
        rows = [(label, lines[key]) for prefix, label in labels
                if (key := f'{prefix}-underlying_profit_before_tax-2026') in lines]
        if not rows:
            return ''
        maximum = max(abs(line.value.amount) for _, line in rows) or 1
        chart = ''.join(
            f'<li><span>{e(label)}</span><meter min="0" max="{maximum}" value="{abs(line.value.amount)}" aria-label="{e(label, quote=True)} absolute profit or loss"></meter><strong>{e(gold.economic_money(line))}</strong></li>'
            for label, line in rows
        )
        note = gold.economic_source_note([line for _, line in rows])
    title = 'Lloyds example · returns differ across business models' if enterprise_example else 'Different businesses, different returns'
    return f'<article><h2>{title}</h2><p>Lloyds Banking Group underlying profit before tax · six months to 30 June 2026. Bar lengths show absolute amounts. Signed values distinguish profit and loss.</p><ul class="bars">{chart}</ul>{note}</article>'


def _telecommunications(view):
    item = visual_v2.insight('technological')
    evidence = _sources(item['sources'])
    titles = {
        'landscape': 'Connectivity underpins other industries',
        'inside': 'From connectivity to service continuity',
        'forces': item['title'],
        'opportunities': 'Where is network resilience commercially material?',
    }
    steps = {
        'landscape': ('Shared networks', 'Business connectivity', 'Digital service delivery'),
        'inside': ('Connect the site', 'Operate and monitor the service', 'Recover from disruption'),
        'forces': ('Assess exposure', 'Test service dependencies', 'Verify the customer impact'),
        'opportunities': ('Identify the affected workflow', 'Find the service owner', 'Confirm a decision or funded work'),
    }
    if view == 'landscape':
        main = _article(titles[view], 'Network build, wholesale access and customer take-up drive different parts of service economics.') + _flow(*steps[view])
        proof = twin_analysis.organisation_evidence('bt', ('finance',), identifiers=('bt-finance','bt-cash'))
        if proof:
            main += '<section><h2>BT Group · Reported operator example</h2>' + proof + '</section>'
        else:
            main += '<p>No eligible comparable operator financial disclosure is available in this view.</p>'
        main += '<p>Operator results are not UK industry totals. Comparable market shares and operator economics require like-for-like evidence.</p>'
    elif view == 'inside':
        main = mundara_free.operating_sequence(titles[view], mundara_p41.OPERATIONS['telecommunications'])
        proof = twin_analysis.organisation_evidence('bt', ('operations', 'technology'), identifiers=('bt-openreach','bt-ee'))
        if proof:
            main += '<section><h2>Network footprint and service use · Operator example</h2>' + proof + '</section>'
    else:
        main = _article(titles[view], item['text']) + _flow(*steps[view])
        main += '<details><summary>Evidence and limits</summary><p>' + e(item['details']) + '</p>' + evidence + '</details>'
    desk = _desk('Connectivity is a shared operating dependency.', 'Customer-facing and operational systems depend on the service in different ways.',
                 'This view uses scoped operator or UK context, not a complete market comparison.',
                 'Published network changes and service commitments.', 'Which service and site are actually affected?', evidence) if signed_in() else ''
    return titles[view], main, desk


def _detail(place, view):
    if place.enterprise:
        stream = view if view in {'inside', 'forces'} else 'landscape'
        return f'{place.detail}?stream={stream}'
    if place.domain == 'aviation':
        lens = {'inside': 'value-chain', 'forces': 'pestle', 'opportunities': 'commercial'}.get(view)
        if lens:
            return f'{place.detail}?lens={lens}'
    return place.detail


def _energy(path, view, topic=None):
    company, policy = investment(public=True)
    evidence = _evidence(company, policy, public=True)
    enterprise = path == GRID
    title = 'Where National Grid is investing' if enterprise else 'How network investment becomes capacity'
    if view == 'forces':
        title = 'Funding and delivery are different milestones'
        main = _policy(policy, evidence_jump=signed_in() or topic is not None) + _flow('Regulatory allowance', 'Network delivery', 'Available connections')
    elif view == 'inside':
        title = 'Transmission and distribution'
        if enterprise:
            main = _article(title, 'Transmission moves electricity across the high-voltage network. Local distribution connects it to homes and businesses. The two regulated activities have different delivery constraints.')
            main += _flow('Power enters the network', 'Transmission carries it across regions', 'Distribution connects customers') + _company(company, evidence_jump=signed_in() or topic is not None)
        else:
            main = mundara_free.operating_sequence('From network planning to usable connections', mundara_p41.OPERATIONS['energy'])
    elif view == 'opportunities':
        title = 'Which connection or project is changing?'
        main = _article(title, 'Match a customer’s location and timetable to a named network project. Verify the operator, connection date and any public procurement before treating the dependency as a buying signal.')
        main += _flow('Identify the site', 'Check the network milestone', 'Confirm buying intent separately')
    else:
        main = _company(company, evidence_jump=signed_in() or topic is not None)
    if topic == 'allowance':
        return 'Regulatory allowance', _policy(policy) + evidence, _desk(
            'The allowance applies to specified Great Britain activities.', 'Allowances and delivery milestones answer different questions.',
            'The allowance does not measure either National Grid actuals or industry-wide expenditure.',
            'Operator milestones and the scope of future decisions.', 'Which regulated activity covers the asset?',
            evidence.replace('id="evidence"', 'id="desk-evidence"'))
    if topic in {'investment','financial-performance','economics'}:
        return dict(_topics(path, view))[topic], _company(company) + evidence, _desk(
            'The reported UK segments are part of Group capital investment.', 'The reconciliation separates UK network investment from the other Group segments.',
            'The figures cover one company and one six-month period.', 'The equivalent-period movement in each UK segment.',
            'Which segment explains the change, and what operational outcome followed?', evidence.replace('id="evidence"', 'id="desk-evidence"'))
    if topic == 'enterprises':
        text = _deck([('National Grid',GRID,'Inspect the UK segments and their Group investment contribution')])
        return 'Enterprises', text, _desk('National Grid is the connected public enterprise.', 'It provides one measured contribution to network investment.', 'The view does not establish coverage of all operators.', 'Comparable disclosures by other operators.', 'Which operator and regulatory regime cover the asset?', evidence)
    context = {
        'suppliers': ('Supplier relationships need named evidence', 'Regulatory funding and capital investment do not identify a supplier, buyer or contract award. The public release has no eligible supplier register for this industry.'),
        'connected': ('Power and digital capacity', 'Grid connections can constrain a site timetable. The commercial dependency remains a hypothesis until the operator, location and date are confirmed.'),
        'programmes': ('From allowance to programme delivery', 'Identify a dated, named delivery programme before comparing it against the regulatory allowance. This view has no verified project schedule.'),
        'buying': ('Check the route to market', 'Establish a named buyer, notice and procurement stage. An investment increase is not evidence of a buying decision.'),
        'watchpoints': ('Connection and energisation dates', 'Track confirmed delivery milestones at the specific location. Compare them with the customer’s capacity and timing requirement.'),
    }.get(topic)
    if context:
        title, copy = context
        return title, _article(title,copy), _desk(title,copy,'Investigations remain separate from accepted opportunities.','New project or procurement evidence.','What dated source would resolve the uncertainty?',evidence)
    if enterprise or topic is not None or view != 'inside':
        main += evidence if enterprise or topic is not None else _evidence(company, None, public=True)
    if not enterprise and topic is None and not signed_in():
        return title, main, ''
    return title, main, _desk(
        'Network capacity affects when customers can connect.',
        'Investment and regulatory allowances illuminate different parts of the delivery chain.',
        'The allowance and the company figures differ in entity, time and activity. Neither is total UK investment.',
        'Energisation, connection milestones and published project changes.',
        'Which named site is affected and what would confirm the timing?', evidence.replace('id="evidence"', 'id="desk-evidence"'))


def _section_links(path, place, view):
    if path == ROOT:
        return tuple((_topic_url(view, key), label) for key, label in COUNTRY_TOPICS[view] if key not in {'economy', 'industries'})
    # National Grid's original deep link remains valid. One link in the rail
    # opens the common financial view while retaining the reported investment.
    links = [(_topic_url(view, key, path), label) for key, label in _topics(path, view)
             if (path, key) != (GRID, 'financial-performance')]
    if place.parent == ROOT:
        links = [(url, label) for url, label in links if url != _topic_url('landscape', 'enterprises', path)]
    elif place.parent:
        links.append((place.parent + '?view=' + view, PLACES[place.parent].title))
    return links


def _context_heading(path, place, view, topic=None):
    # The primary Explore link already returns to the country. Only a deeper
    # enterprise needs its immediate industry parent, not a second Home link.
    crumbs = [(PLACES[place.parent].title, place.parent)] if place.parent and place.parent != ROOT else []
    trail = ' <span aria-hidden="true">/</span> '.join(_link(url, label) for label, url in crumbs)
    choices = list(mundara_free.TWIN_TABS.items())
    industry = place.parent == ROOT
    if industry:
        choices.insert(2, ('enterprises', 'Enterprises'))
    if commercial_navigation():
        choices += [('opportunities', 'Opportunities'), ('blueprint', 'AI Blueprint'), ('tools', 'Tools Library')]
    current = 'enterprises' if industry and view == 'landscape' and topic == 'enterprises' else view
    back = view + ('.' + topic if topic else '')
    urls = {'enterprises': _topic_url('landscape', 'enterprises', path),
            'blueprint': path+'?'+urlencode({'view':'tools','back':back})+'#ai-blueprint',
            'tools': path+'?'+urlencode({'view':'tools','back':back})}
    tabs = ''.join(_link(urls.get(key, path+'?view='+key), label, current == key)
                   for key, label in choices)
    return mundara_p41.industry_header(path, place, trail,
        '<nav class="perspective" aria-label="Perspectives">' + tabs + '</nav>')


def _p41_special(path, place, view, topic):
    heading = _context_heading(path, place, view, topic)
    slug = path.rsplit('/', 1)[-1]
    if topic == 'enterprises':
        main = mundara_p41.directory(path)
    else:
        main = mundara_p41.forces(slug, editorial=not signed_in())
        # Keep the existing scoped Factory projection. It remains separate from
        # the public analysis and uses its original authority and Source gates.
        if path == BANKING and (headers := _NAV_HEADERS.get()) is not None:
            from .memory.commercial_views import commercial_change
            change = commercial_change('lloyds', view, headers)
            if change:
                main += '<details><summary>Reviewed Lloyds strategic evidence</summary>' + change + '</details>'
    main, proof = mundara_p5.split_sources(main)
    identity = mundara_p41.industry_header(path, place, '', '')
    # Existing owner-approved industry artwork belongs in the native reading
    # canvas, not only the compressed masthead. Preserve the force content,
    # exploration rail and Source handling; no new factual assertion.
    if view == 'forces' and topic is None and path in {connected.GOV, ENERGY, connected.TECH, TELECOM}:
        main = (f'<header class="p72-reference-lead"><h1>{e(place.title)}</h1>'
                f'<figure>{mundara_p51.image(place.art, "Conceptual illustration of " + place.title, eager=True)}'
                '<figcaption>Conceptual illustration</figcaption></figure></header>' + main)
        identity = ''
    return _document(place.title, identity + mundara_p5.rail(path, view, topic, main, proof), ROOT, warm=True)


def render(path, view='landscape', topic=None):
    from . import mundara_warm, mundara_p55_intelligence
    place = PLACES[path]
    if path in mundara_p53.PROFILES:
        if not valid_topic(path, view, topic):
            raise PermissionError("Scoped research profiles are read-only")
        main, proof = mundara_p53.render(path, view)
        if view == 'landscape' and topic is None and 'id="intelligence-brief"' not in main:
            main += mundara_p55_intelligence.brief(path)
        return _document(place.title, mundara_p5.rail(path, view, topic, main, proof, read_only=True), ROOT, warm=True)
    if view == 'tools':
        return tools(path)
    # Calibrated design classes are native compositions, not decorations
    # wrapped around the legacy reading body. Legacy aliases still dispatch below.
    composition = mundara_p51.composition(path, view, topic)
    if composition is not None:
        main, proof = composition
        if view == 'landscape' and topic is None and path != ROOT and 'id="intelligence-brief"' not in main:
            main += mundara_p55_intelligence.brief(path)
        # Preserve the verified Factory disclosure under the existing request
        # authority and source-lifecycle checks, in the scoped evidence panel.
        if topic is None and path in {BANKING, BANKING + '/lloyds'} and view in {'landscape', 'inside', 'forces'}:
            headers = _NAV_HEADERS.get()
            if headers is not None:
                from .memory.commercial_views import commercial_change
                change = commercial_change('lloyds', view, headers)
                if change:
                    label = 'Lloyds · Enterprise evidence' if path == BANKING else 'Reviewed evidence'
                    proof = (proof or '') + f'<section aria-label="{label}"><h2>{label}</h2>{change}</section>'
        return _document(place.title, mundara_p5.rail(path, view, topic, main, proof or '<p>No eligible disclosure for this scope.</p>'), ROOT, warm=True)
    if place.parent == ROOT and ((view == 'forces' and topic is None) or (view == 'landscape' and topic == 'enterprises')):
        return _p41_special(path, place, view, topic)
    if path == ROOT and view == 'landscape':
        if topic in {None,'industries'}:
            return mundara_warm.gallery({})
        if topic in {'fiscal', 'coverage'} or topic.startswith('fiscal-'):
            return mundara_warm.fiscal(coverage=topic == 'coverage', selected=topic.removeprefix('fiscal-'))
    if view == 'forces' and topic == 'decision' and path in mundara_decisions.BRIEFS:
        selection = mundara_decisions.render(path)
    else:
        selection = twin_analysis.render(path, place, view, topic) if path != ROOT else None
    if selection:
        title, main, desk = selection
        if view == 'landscape':
            context = [] if place.parent == ROOT else [(child.title, _topic_url(view, topic, route), 'Compare the organisation on its own reporting basis')
                       for route, child in PLACES.items() if child.parent == path]
            if path == connected.GOV:
                context.append(('UK Fiscal History', ROOT+'?topic=fiscal', 'Compare national receipts, spending, debt and borrowing'))
            if context:
                if path == connected.GOV and not signed_in():
                    main += '<details><summary>UK public spending and receipts</summary>' + _deck(context) + '</details>'
                else:
                    main += '<h2>Economic context</h2>' + _deck(context)
    elif place.parent == connected.TECH and path != connected.ARM:
        from .mundara_suppliers import perspective
        title, main, desk = perspective(path.rsplit('/', 1)[-1], view, topic)
    elif path == ROOT:
        title, main, desk = _country(view, topic)
    elif path == TELECOM:
        title, main, desk = _telecommunications(view)
    elif path in connected.MODELS:
        title, main, desk = connected.perspective(path, view, topic)
    elif place.domain:
        title, main, desk = _sector(path, place, view, topic)
    else:
        title, main, desk = _energy(path, view, topic)
    public_inside = view == 'inside' and topic is None and not commercial_navigation()
    if path == connected.TECH:
        from .mundara_r2_economics import render as economics
        if topic in connected.LABELS:
            main = economics(district=topic) + main
        elif topic in {None, 'economics'} and view != 'opportunities':
            economic_context = economics(view, compact=(view == 'landscape' and topic is None))
            main = main + economic_context if view == 'inside' else economic_context + main
        if view == 'opportunities' or public_inside:
            programmes = mundara_r2.industry_opportunities(public=public_inside)
            main = (main + '<details><summary>Documented programme relationships</summary>' + programmes + '</details>') if public_inside else programmes + main
    if place.enterprise and (view == 'opportunities' or public_inside) and (place.parent != connected.TECH or path == connected.ARM):
        slug = path.rsplit('/', 1)[-1]
        if path in {connected.ARM, connected.BT}:
            from .mundara_suppliers import available, detail
            offers = available(slug).values()
            if offers:
                main += f'<section><h2>Researched {e(place.title)} propositions</h2>' + ''.join(
                    f'<article><h3>{e(item.name)}</h3>{detail(item, matched=False)}</article>' for item in offers
                ) + '</section>'
            main += mundara_r2.investigations(slug, offers)
        else:
            main += mundara_r2.investigations(slug)
    if topic is None and place.enterprise and view in {'landscape', 'inside'}:
        slug = path.rsplit('/', 1)[-1]
        main = twin_analysis.operating_map(path, slug, view) + main
    if path in {BANKING, BANKING + '/lloyds'} and ((place.enterprise and topic is None) or topic in {'finance', 'market', 'operations', 'partners', 'strategy'}):
        peers = twin_analysis.banking_context(view, 'finance' if topic == 'market' else topic)
        if peers:
            main += peers
    if topic is None and view in {'landscape', 'inside', 'forces'}:
        from .mundara_ie1 import identifiers

        example = {BANKING: 'lloyds', AVIATION: 'easyjet', connected.GOV: 'defra',
                   BANKING + '/lloyds': 'lloyds', AVIATION + '/easyjet': 'easyjet'}.get(path)
        if example:
            evidence = twin_analysis.organisation_evidence(example, view, identifiers=identifiers(example))
            if evidence:
                label = 'Enterprise example' if not place.enterprise else 'Reported enterprise evidence'
                main += f'<section aria-label="{label}"><h2>{label}</h2>{evidence}</section>'
    if topic is None and place.enterprise and path in {connected.ARM, connected.BT, connected.DEFRA}:
        briefing = twin_analysis.organisation_evidence(path.rsplit('/', 1)[-1], view, include_r2=path in {connected.ARM, connected.BT})
        if briefing:
            main = '<section aria-label="Reported evidence">' + briefing + '</section>' + main
    if path in {connected.GOV, connected.DEFRA} and (topic is None or topic in {'finance', 'operations', 'strategy'}):
        from .mundara_government_evidence import render as government_evidence

        evidence = government_evidence(view)
        main = main + evidence if view == 'inside' else evidence + main
    if topic is None and path in {BANKING, BANKING + '/lloyds'} and view in {'landscape', 'inside', 'forces'}:
        headers = _NAV_HEADERS.get()
        if headers is not None:
            from .memory.commercial_views import commercial_change
            change = commercial_change('lloyds', view, headers)
            if change:
                label = 'Lloyds · Enterprise evidence' if path == BANKING else 'Reviewed evidence'
                main = f'<section aria-label="{label}"><h2>{label}</h2>{change}</section>' + main
    if topic is None and path in mundara_decisions.BRIEFS:
        main = '<p>' + _link(_topic_url('forces', 'decision', path), 'Open decision brief') + '</p>' + main
    if (view == 'opportunities' and topic is None) or public_inside:
        from .mundara_assurance import overview
        from .mundara_research_request import TWIN_PATHS
        slug = path.rsplit('/', 1)[-1]
        if not place.enterprise:
            evidence = overview('' if path == ROOT else slug, public=public_inside)
            main = (main + '<details><summary>Public commercial evidence</summary>' + evidence + '</details>') if public_inside else evidence + main
        elif slug in TWIN_PATHS or slug == 'fujitsu':
            evidence = overview(enterprise=slug, public=public_inside)
            main = (main + '<details><summary>Public commercial evidence</summary>' + evidence + '</details>') if public_inside else evidence + main
    if path != ROOT and view == 'opportunities':
        from .mundara_commercial import url as commercial_url
        domain = (place.parent if place.enterprise else path).rsplit('/', 1)[-1]
        main += '<p>' + _link(commercial_url('expiring', domain), 'Review contract end dates') + '</p>'
        if domain in connected.QUALIFICATION:
            main += '<p>' + _link(commercial_url('programmes', domain, domain), 'Open commercial detail') + '</p>'
        investigation = _topic_url(view, 'qualification', path)
        if topic == 'qualification':
            title = 'Commercial investigation'
            main = connected.inquiry(path) + main
        else:
            main = '<p>' + _link(investigation, 'Open commercial investigation') + '</p>' + main
    if place.enterprise:
        if commercial_navigation() and (brief := mundara_decisions.BRIEFS.get(path)):
            from .mundara_research_request import PATH as RESEARCH
            selector = urlencode({'enterprise': brief.entity, 'perspective': view})
            main += '<p>' + _link(RESEARCH+'?'+selector, 'Submit a private research requirement') + '</p>'
    # P6 adds only exact-source-conditioned editorial depth to the existing
    # canonical provider route; no duplicate Telecom identity or entitlement.
    if topic is None and view in {'landscape', 'inside', 'forces'}:
        from .mundara_p6_enterprises import provider_context
        main = provider_context(path, view) + main
    main, p5_evidence = mundara_p5.split_sources(main)
    # Calibrated Aviation and Banking already use the same mosaic in p51.overview.
    # Keep the existing evidence and route owner for the remaining industry roots.
    p55_overview = view == 'landscape' and topic is None and place.parent == ROOT and not place.enterprise
    if p55_overview:
        from . import mundara_p54, mundara_p57
        from .mundara_p6_experience import overview_components
        executive = mundara_p57.industry(path.rsplit('/', 1)[-1])
        main = (mundara_p51.lead(place.title, executive.headline, executive.copy, place.art, kind='industry')
                + mundara_p57.strip(executive) + overview_components(path)
                + executive.chart + mundara_p55_intelligence.brief(path)
                + mundara_p55_intelligence.reference_measures(path) + main)
        p5_evidence += executive.proof
    p58_inside = view == 'inside' and topic is None and place.parent == ROOT and not place.enterprise
    if p58_inside:
        from . import mundara_p58
        main = mundara_p58.industry_inside(path, place) + main
    if view == 'landscape' and topic is None and path != ROOT and not p55_overview:
        main += mundara_p55_intelligence.brief(path)
    # Four established reference routes previously showed the approved artwork
    # only as a compact masthead crop. Bring it into the exploration canvas
    # without adding claims, changing evidence, or claiming benchmark parity.
    reference_art = {connected.ARM: 'p55-ref-arm', connected.BT: 'p55-ref-bt',
                     connected.GOV + '/defra': 'p55-ref-defra', GRID: 'p55-ref-grid'}
    p72_reference = topic is None and view in {'landscape', 'inside', 'forces'} and path in reference_art
    if p72_reference:
        main = (f'<header class="p72-reference-lead"><h1>{e(place.title)}</h1>'
                f'<figure>{mundara_p51.image(reference_art[path], "Conceptual illustration of " + place.title, eager=True)}'
                '<figcaption>Conceptual illustration</figcaption></figure></header>' + main)
    if not signed_in():
        if path == ROOT:
            current = 'economy' if view in {'inside', 'landscape'} else view
            heading = mundara_warm.country_heading(
                path, place.title, current,
                editorial=(view == 'landscape' and topic == 'economy') or (view == 'forces' and topic is None),
            )
            subject = f'<h2>{e(title)}</h2>'
        else:
            heading = _context_heading(path, place, view, topic)
            subject = f'<h2>{e(title)}</h2>' if topic is not None and title != place.title else ''
        if topic is None:
            opening = mundara_free.opening(path, view)
            if not p58_inside and (path, view) not in {(AVIATION, 'landscape'), (AVIATION, 'inside'), (BANKING, 'landscape'), (BANKING, 'inside'), (connected.GOV, 'inside')}:
                main = main + opening if p55_overview or p72_reference else opening + main
        # Public perspectives start with the intelligence, not a collection
        # of extra navigation. Deep-link selectors remain valid in the router.
        identity = mundara_p41.industry_header(path, place, '', '')
        if p55_overview or p58_inside or p72_reference:
            identity = ''
        return _document(place.title, identity +
                         mundara_p5.rail(path,view,topic,subject+main+desk,p5_evidence),
                         ROOT, warm=True)
    back = view + ('.'+topic if topic else '')
    links = {'tools':path+'?'+urlencode({'view':'tools','back':back})}
    side = ''.join(_link(url, label, topic is not None and url == _topic_url(view, topic, path))
                   for url, label in _section_links(path, place, view))
    tools_panel = ''
    if commercial_navigation():
        tools_panel = ('<details><summary>Tools Library</summary><p>'
                       + _link(links['tools'], 'Open contextual Tools Library')
                       + '</p><p>' + _link('/macro?market=GB', 'UK macro context') + '</p></details>')
    if path == ROOT:
        current = 'economy' if view == 'landscape' else view
        heading = mundara_warm.country_heading(path, place.title, current)
    else:
        heading = _context_heading(path, place, view, topic)
    if view in {'landscape', 'forces', 'inside'}:
        # Retain authorised evidence and actions, using the same return navigation.
        identity = mundara_p41.industry_header(path, place, '', '')
        if p55_overview or p58_inside or p72_reference:
            identity = ''
        return _document(place.title, identity + mundara_p5.rail(path,view,topic,main+desk,p5_evidence),ROOT,warm=True)
    body = f"""{heading}<div class="shell">
    <aside class="left" aria-label="Context"><h2>Related intelligence</h2><nav aria-label="Related intelligence">{side}</nav>{tools_panel}<a class="desk-jump" href="#intelligence-desk">Intelligence Desk ↓</a></aside>
    <main class="centre" id="content" tabindex="-1"><p class="kicker">{e(place.title)} / {e(VIEWS[view])}</p><h1>{e(title)}</h1>{main}</main>
    {desk}</div>"""
    return _document(place.title, body, ROOT, warm=True)


def home(headers=None):
    from .mundara_warm import editorial
    from .security_web import email_redirect_script
    from .supabase_identity import selected
    document = editorial(headers=headers)
    try:
        return document.replace('</head>', email_redirect_script()+'</head>', 1) if selected() else document
    except PermissionError:
        return document


def _margin_scenario(cost, context=None, back='landscape'):
    from .mundara_analysis import cost_comparison
    from .research_intelligence.model import load_assessment
    from .supabase_identity import public_read

    with public_read():
        try:
            data = load_assessment('aviation')
            claim = next(row for row in data['claims'] if row['id'] == 'AV-ECON')
            item = presentation.claim_view(data, claim)
        except (OSError, ValueError, KeyError, StopIteration):
            item = None
    if not item or not presentation.eligible(item) or '2.0% net margin' not in item.text:
        return _article('Cost sensitivity', 'The source forecast needed for this scenario is unavailable.')
    starting_margin = Decimal('2.0')
    selected_cost = Decimal(cost)
    result = starting_margin - selected_cost
    options = ''.join(f'<option value="{key}"{" selected" if key == cost else ""}>{key} percentage points</option>'
                      for key in COST_SHOCKS)
    hidden = '' if context is None else f'<input type="hidden" name="context" value="{e(context,quote=True)}"><input type="hidden" name="back" value="{e(back,quote=True)}">'
    return f"""<article><h2>How much of the margin could a cost increase absorb?</h2>
    <form action="/mundara/scenarios" method="get">{hidden}<label for="cost-shock">Cost increase as a share of revenue</label>
    <select name="cost" id="cost-shock">{options}</select> <button type="submit">Run scenario</button></form>
    <div class="measure-strip"><div><strong>2.0%</strong>Forecast net margin</div><div><strong>{e(cost)} pp</strong>Assumed cost increase</div>
    <div><strong>{result:.1f}%</strong>Illustrative net margin</div></div>
    <p>Global airlines, 2026 IATA June forecast. Subtract the cost increase from the starting margin, holding revenue, tax and other costs fixed.</p>
    <p>A sensitivity illustration. Carrier mix, repricing, tax and changes in demand can alter the outcome.</p>
    {cost_comparison(starting_margin, selected_cost, map(Decimal, COST_SHOCKS))}
    {presentation.render(item, compact=True)}</article>"""


def _analysis_layout(place, title, main, desk, links, return_link=''):
    rail = ''.join(_link(url, label) for label, url in links)
    body = f"""<div class="hero">{_art(place.art)}<span>{e(place.title)} / {e(title)}</span></div>
    <div class="shell"><aside class="left" aria-label="Analysis context"><h2>{e(place.title)}</h2>
    <nav aria-label="Analysis topics">{rail}</nav><a class="desk-jump" href="#intelligence-desk">Intelligence Desk ↓</a></aside>
    <main class="centre" id="content" tabindex="-1">{return_link}<h1>{e(title)}</h1>{main}</main>{desk}</div>"""
    return _document(title, body, ROOT, warm=True)


def workbench(path, cost='1', context=None, back='landscape'):
    if path.endswith('/growth'):
        from .mundara_warm import opportunities
        return opportunities()
    place = PLACES[context or ROOT]
    centre = '<section id="cost-sensitivity">' + _margin_scenario(cost, context, back) + '</section>'
    centre += _deck([
        ('UK macro scenario explorer', '/macro?market=GB', 'Check how the same UK pressure might affect different industries'),
        ('National forces', ROOT + '?view=forces', 'Inspect the source basis and limits of each pressure'),
        ('Network capacity', ENERGY + '?view=forces', 'Explore regulatory funding and delivery milestones'),
    ])
    desk = _desk('Test how a cost change could affect margins.', 'The starting margin limits how much cost an airline could absorb.',
                 'This is a global aviation example with fixed revenue, tax and other costs. No selected company or industry forecast is implied.',
                 'A revised margin forecast, changes in traffic or pass-through to fares.',
                 'What would have to change for the margin to hold?', _link('#cost-sensitivity', 'Inspect the forecast and assumption'))
    links = [('Cost sensitivity', '#cost-sensitivity')]
    return_link = ''
    if context is not None:
        tools_url = context + '?' + urlencode({'view': 'tools', 'back': back})
        return_link = '<p>' + _link(tools_url, '← Return to ' + place.title + ' tools') + '</p>'
        links.append(('Originating intelligence', _return_url(context, back)))
    return _analysis_layout(place, 'Scenario Lab', centre, desk, links, return_link)


def tools(path, back='landscape'):
    from .mundara_analysis import force_review

    place = PLACES[path]
    tools_url = '/mundara/scenarios?' + urlencode({'context': path, 'back': back})
    qualification = _topic_url('opportunities', 'qualification', path) if path != ROOT else '/mundara/opportunities'
    comparisons = [
        ('UK output and growth', ROOT + '?topic=economy', 'Review how the national measures differ'),
        ('Global airline economics', _topic_url('landscape', 'economics', AVIATION), 'Compare forecast revenue, profit and margin on one basis'),
        ('Lloyds divisional returns', _topic_url('landscape', 'divisions', BANKING + '/lloyds'), 'Compare profit for the same half year'),
        ('National Grid investment', _topic_url('landscape', 'investment', GRID), 'Reconcile the company and UK segment figures for the same period'),
    ]
    briefs = [(PLACES[route].title + ' decision brief', _topic_url('forces', 'decision', route),
               'Connect dated evidence, sector pressures and the next investigation')
              for route in mundara_decisions.BRIEFS if route == path or PLACES[route].parent == path]
    centre = (
        _deck(briefs + [('Scenario Lab', tools_url, 'Compare cost assumptions against the same global airline forecast'),
               ('Commercial qualification', qualification, 'Check what is known and which buying questions remain open')]
              + ([('Proposal storyboard', '/mundara/workspace/growth#choose-opportunity', 'Choose a saved pursuit to draft or export a proposal')] if signed_in() else []))
        + '<article id="financial-comparisons"><h2>Financial comparisons</h2>'
        + '<p>Each comparison uses a stated scope and period. The different measures describe different economic questions.</p>'
        + _deck(comparisons) + '</article>'
        + force_review(_sources)
        + '<article id="ai-blueprint"><h2>AI Blueprint</h2><p>Review the evidence and scope before opening the governed Blueprint workflow.</p>'
        + _link('/blueprint-import', 'Open Blueprint') + '</article>'
    )
    links = [('Scenario Lab', tools_url), ('Financial comparisons', '#financial-comparisons'),
             ('Six forces', '#forces-review'), ('AI Blueprint', '#ai-blueprint')]
    desk = _desk('Start with the question you want to answer.', 'Inspect a comparable measure or test an assumption within its stated scope.',
                 'A UK force does not establish company exposure, and an assumption does not establish an observed outcome.',
                 'Source coverage, timing and differences in scope.', 'What evidence would change the answer?',
                 _link('#forces-review', 'Review the source notes'))
    return_link = '<p>' + _link(_return_url(path, back), '← Return to ' + place.title) + '</p>'
    return _analysis_layout(place, 'Tools Library', centre, desk, links, return_link)
