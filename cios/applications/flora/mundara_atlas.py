"""Living Insight Atlas — read-only public Source projections and owner diagnostics.

A presentation of available *readings*, not a canonical Twin registry. The
same finite route catalogue and Source adapters own identity/evidence. No
knowledge, claims, lifecycle, admission, Pipeline or source is written here.
"""
from dataclasses import dataclass, field
from datetime import date, timedelta
from html import escape as e
from urllib.parse import urlencode

from . import mundara_p71_coverage as coverage, mundara_twin_certification as certification

METHOD = '/mundara/how-mundara-knows'
PERSONAL = '/mundara/my-atlas'
ACTION = '/mundara/my-atlas/update'
FEEDBACK = '/mundara/my-atlas/feedback'
STYLE = """
.atlas-intro,.atlas-world,.atlas-method,.atlas-private{padding:18px 0}
.atlas-intro{padding:4px 0 14px}.atlas-overview-strip{display:flex;flex-wrap:wrap;gap:12px 24px;padding:9px 0;border-block:1px solid #d2ddcc}.atlas-overview-strip strong{font:1.6rem Georgia,serif;color:#2b5948}.atlas-overview-strip span{font-size:.92rem;color:#315542}.atlas-intro .atlas-note{margin:6px 0}.atlas-overview-strip a{color:inherit;text-decoration:none}.atlas-overview-strip a:hover{text-decoration:underline}.atlas-depth{font-size:.84rem;color:#315542}.atlas-depth-list{padding-left:1.1rem;margin:6px 0}.atlas-depth-list li{margin-bottom:6px}.atlas-profile-depth{padding:10px 12px;margin:12px 0;border-left:3px solid #72977f;background:#edf0e5}.atlas-profile-depth p{margin:4px 0;font-size:.86rem}.atlas-profile-depth small{color:#536d59}
.atlas-discovery-desk{padding:10px 0 14px;border-bottom:1px solid #bdcbb7}.atlas-discovery-desk h2{font:1.5rem Georgia,serif;margin:0 0 4px}.atlas-desk-row{border-top:1px solid #e1e6d7;padding:8px 0}.atlas-desk-row h3{font:1rem Georgia,serif;margin:0}.atlas-desk-row p{font-size:.88rem;line-height:1.4;margin:4px 0;overflow-wrap:anywhere}.atlas-desk-row time{color:#536d59}.p54-map-labels a.atlas-explored .p55-map-chip{background:#315d4c;color:#fffdf5;border-color:#426b57}.atlas-next{margin:12px 0}.atlas-method .atlas-stage{border-top:0;background:#f7f6ed;border:1px solid #d4dfcb}.atlas-stage img{display:block;max-width:100%;height:100px;width:100%;object-fit:cover;border-radius:5px;margin-bottom:12px}
.atlas-certification{display:flex;justify-content:center;margin:2px 0 7px;scroll-margin-top:115px}.atlas-certification a{display:flex;align-items:center;justify-content:center;flex-wrap:wrap;gap:5px 8px;min-height:44px;max-width:100%;padding:5px 8px;color:#315542;text-decoration:none;border-radius:5px;font-size:clamp(.8rem,1vw,.93rem);text-align:center}.atlas-certification a:hover,.atlas-certification a:focus-visible{text-decoration:underline}.atlas-certification-label{font-weight:650}.atlas-certification-state{color:#536d59;font-size:.88em}.twin-cert-mark{display:inline-grid;place-items:center;position:relative;flex:none;vertical-align:middle;width:1.55rem;height:1.55rem;background:#315d4c;border-radius:50%;clip-path:polygon(50% 0%,62% 9%,77% 7%,84% 22%,98% 29%,94% 45%,100% 58%,88% 68%,84% 84%,68% 86%,55% 100%,42% 91%,26% 94%,19% 80%,4% 73%,8% 56%,0% 42%,12% 31%,16% 16%,32% 14%)}.twin-cert-mark::before{content:'';position:absolute;inset:4px;border-radius:50%;background:#f7f6ed}.twin-cert-mark::after{content:'';position:absolute;width:6px;height:10px;border:solid #315d4c;border-width:0 2px 2px 0;transform:translateY(-1px) rotate(45deg)}.twin-cert-mark-key{background:#55756a}#twin-certification{scroll-margin-top:115px}.atlas-method dt{font-weight:650;margin-top:10px}.atlas-method dd{margin:4px 0 10px}
.atlas-owner-table details{overflow-wrap:anywhere}.atlas-assessments{margin:22px 0}.atlas-assessments article{margin:12px 0;padding:14px;background:#f7f6ed;border:1px solid #d4dfcb;border-radius:8px}.atlas-assessments summary{font-weight:600;cursor:pointer}

.atlas-metrics{display:flex;gap:12px;flex-wrap:wrap;margin:10px 0}
.atlas-metric{flex:1 1 140px;padding:13px 16px;background:#edf0e5;border:1px solid #d5dfcf;border-radius:8px}
.atlas-metric strong{font:2rem Georgia,serif;display:block}
.atlas-metric small,.atlas-region small,.atlas-note{color:var(--muted,#5b6c5f)}
.atlas-world h2,.atlas-method h2{font:1.8rem Georgia,serif;letter-spacing:-.02em}
.atlas-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px}
.atlas-region{background:var(--panel,#fffdf6);border:1px solid var(--line,#d1dbcc);border-radius:10px;overflow:hidden;min-width:0}
.atlas-region>img{width:100%;height:clamp(96px,11vw,150px);object-fit:cover;display:block}
.atlas-region-body{padding:13px 15px;overflow-wrap:anywhere}
.atlas-region h3{margin:0 0 8px;font:1.4rem Georgia,serif}
.atlas-region p{margin:8px 0}.atlas-region a,.atlas-private a{display:inline-block;padding:5px 0}
.atlas-source{font-size:.84rem;padding:6px 0}.atlas-source summary{cursor:pointer}
.atlas-stage{background:#e5ecdd;padding:14px;border-radius:8px;min-width:0;border-top:3px solid #77977d}
.atlas-stage h3{margin:0 0 7px;font:1.4rem Georgia,serif}
.atlas-process{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px;margin:16px 0}
.atlas-private{background:#f7f5ec;border:1px solid var(--line,#d1dbcc);padding:16px;border-radius:8px;margin:18px 0}
.atlas-private form,.atlas-read-control form{display:flex;gap:8px;flex-wrap:wrap;align-items:center}
.atlas-private textarea,.atlas-private select,.atlas-private button,.atlas-read-control button{font:inherit;color:inherit;padding:10px;border:1px solid #b2c3b3;border-radius:6px;background:#fffdf6;min-height:44px;max-width:100%}
.atlas-private textarea{width:100%;display:block}.atlas-private button,.atlas-read-control button{background:#e1eadc;cursor:pointer}
.atlas-read-control{margin:12px 0;padding:12px;background:#edf0e5;border-radius:8px}
.atlas-progress{height:10px;width:100%;accent-color:#477f69}
.atlas-pill{display:inline-block;border:1px solid #9bb2a1;padding:2px 8px;border-radius:20px;color:#315542;font-size:.83rem}
.atlas-owner-table{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}
.atlas-owner-table article>img{width:100%;height:110px;object-fit:cover;border-radius:6px}.atlas-owner-table article{background:#fffdf6;padding:12px;border:1px solid #d1dbcc;border-radius:8px}
/* The map owns coverage; the desk starts with intelligence. The compact
   translucent legend sits above the first hotspot, in the artwork itself. */
.p54-atlas-art>.atlas-intro{position:absolute;inset:7px 7px auto;z-index:3;padding:0;background:#fffdf4f5;border:1px solid #a9baa5;border-radius:5px;box-shadow:0 2px 10px #25352c24}
.p54-atlas-art>.atlas-intro .atlas-overview-strip{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:0;border:0;padding:4px 0;text-align:center}
.p54-atlas-art>.atlas-intro .atlas-overview-strip span{padding:2px 3px;font-size:clamp(.66rem,1vw,.82rem);line-height:1.15}
.p54-atlas-art>.atlas-intro .atlas-overview-strip span+span{border-left:1px solid #d2ddcc}
.p54-atlas-art>.atlas-intro .atlas-overview-strip strong{font-size:clamp(1.15rem,2vw,1.55rem);display:block;line-height:1.05}
.p64-atlas-layout .p54-atlas figcaption{display:block}
.p54-atlas .atlas-map-links{font-size:.8rem;margin:5px 0;color:var(--muted)}
/* Count-bearing chips may wrap the count onto two lines: compact only the
   visible label, not the separate 44px link target. Keep both text sizes. */
.p54-map-labels .p55-map-chip:has(>.atlas-map-count){padding:2px 4px;line-height:1.05}
.p54-map-labels .p55-map-chip .atlas-map-count{display:block;font-size:.64rem;line-height:1.05;margin-top:1px;letter-spacing:0;white-space:normal}
.p54-map-labels a[aria-current] .atlas-map-count,.p54-map-labels a.atlas-explored .atlas-map-count{color:#fffdf5}
@media screen and (min-width:851px){
.p5-main .p54-news .p64-atlas-layout{grid-template-columns:minmax(0,46fr) minmax(0,54fr);grid-template-rows:auto;column-gap:24px;row-gap:12px}
.p64-atlas-layout>.p54-atlas{grid-column:1;grid-row:1;align-self:start}
.p64-atlas-layout>.p54-desk{grid-column:2;grid-row:1}
}
@media screen and (min-width:851px) and (max-height:1000px){
.p5-main .p54-news .p54-news-layout{grid-template-columns:minmax(0,46fr) minmax(0,54fr);gap:24px}
.p5-main .p54-news .p54-atlas-art,.p5-main .p54-news .p54-atlas figcaption{max-width:min(100%,calc((100vh - 295px)*.8))}
.p5-main .p54-news .atlas-discovery-desk{padding-top:0}
.p5-main .p54-news .atlas-desk-row{padding:4px 0}
.p5-main .p54-news .atlas-desk-row p{margin:3px 0;line-height:1.35}
}
@media(max-width:550px){
.p54-atlas-art>.atlas-intro{inset:4px 4px auto}
.p54-atlas-art>.atlas-intro .atlas-overview-strip span{font-size:.6rem}
.p54-atlas-art>.atlas-intro .atlas-overview-strip strong{font-size:1rem}
.p54-map-labels .p55-map-chip .atlas-map-count{font-size:.56rem}
}
.atlas-private-map{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:20px;align-items:start}.atlas-private-map .p54-atlas{margin:0;min-width:0}.atlas-private-map .p54-atlas-art{max-width:480px}.atlas-private-map .atlas-grid{grid-template-columns:1fr 1fr}
@media(max-width:850px){.atlas-private-map{grid-template-columns:1fr}.atlas-private-map .p54-atlas-art{max-width:420px}}
@media(max-width:850px){.atlas-grid,.atlas-process{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:520px){.atlas-grid,.atlas-process,.atlas-owner-table{grid-template-columns:1fr}}
"""


@dataclass(frozen=True)
class Reading:
    path: str
    label: str
    industry: str
    rows: tuple
    financial_lines: int
    statements: tuple = ()

    @property
    def available(self):
        return bool(self.rows or self.financial_lines)


def publication(row):
    """Do not treat period labels, receipt dates or release dates as publication."""
    try:
        raw = row.get('date')
        if not isinstance(raw, str) or len(raw) != 10:
            return None
        when = date.fromisoformat(raw)
        return when if when <= date.today() else None
    except ValueError:
        return None


def latest(rows):
    candidates = [(publication(row), row) for row in rows if publication(row)]
    return max(candidates, key=lambda pair:(pair[0], str(pair[1].get('id',''))), default=(None,None))[1]


def unique(rows):
    """A finding identity and exact revision; no inflated cross-route count."""
    selected, conflict = {}, set()
    for row in rows:
        if not row.get('id') or not row.get('revision'):
            continue
        key = row['id'], row['revision']
        if key in selected and row != selected[key]:
            conflict.add(key)
        selected[key] = row
    return tuple(row for key, row in selected.items() if key not in conflict)


def inventory():
    """Live bounded projection; no cross-request cache and no private admissions.

    Scoped providers use the existing exact direct/relationship/statement
    crosswalk. Native anchors/providers use existing public evidence, not
    directory names as evidence. The two adapter populations are disjoint.
    """
    from . import mundara_experience as x, mundara_p53 as scoped
    from .mundara_twin_evidence import published_evidence_many
    from .supabase_identity import public_read

    paths = {p: v for p,v in x.PLACES.items() if v.enterprise and v.parent in
             {route for _,route,_ in x.INDUSTRIES}}
    scope = {p: scoped.PROFILES[p] for p in paths if p in scoped.PROFILES}
    native = {p: p.rsplit('/',1)[-1] for p in paths if p not in scope}
    with public_read():
        batch = scoped.scoped_evidence_many(scope)
        public = published_evidence_many(native.values(), include_r2=True)
        result = []
        for p, place in paths.items():
            if p in scope:
                rows, lines = batch[p] if p in batch else scoped.evidence(scope[p])
            else:
                rows, lines = public.get(native[p],()), ()
            result.append(Reading(p,place.title,place.parent,unique(rows),len(lines),tuple(lines)))
    return tuple(result)


def source_details(row):
    def v(key):
        return e(str(row.get(key,'') or 'Not stated'))
    # Use existing source renderer, which preserves revision, scope and attribution.
    from .mundara_p53 import source_row
    return ('<details class="atlas-source"><summary>Source and reporting basis</summary>'
            f'<p>{v("perimeter")} · {v("period")}</p><p>{v("summary")}</p>'
            +source_row(row)+f'<p>Retrieved: {v("retrieved")}. A reported disclosure is not an independently verified outcome; '
            'contrary evidence may exist. No comprehensive contradiction review is asserted here.</p></details>')


def _metric(value,label):
    return f'<div class="atlas-metric"><strong>{e(str(value))}</strong><small>{e(label)}</small></div>'


def regions(readings, targets, names):
    from .mundara_twin_evidence import industry_overview_evidence
    from .supabase_identity import public_read
    for key, (art, route, _, _, _) in targets.items():
        entries = tuple(r for r in readings if r.industry==route)
        with public_read():
            sector = tuple(industry_overview_evidence(route.rsplit('/',1)[-1]))
        candidates = [(row, r.path, r.label) for r in entries for row in r.rows]
        candidates += [(row,route,names[key]) for row in sector]
        by_date = [(publication(row),row,path,label) for row,path,label in candidates if publication(row)]
        newest = max(by_date, key=lambda item:(item[0],str(item[1].get('id','')),item[2]), default=None)
        yield key, art, route, entries, newest


@dataclass(frozen=True)
class World:
    intro: str
    desk: str
    cards: str
    explored: frozenset
    map_counts: dict = field(default_factory=dict)
    links: str = ""
    map_dates: dict = field(default_factory=dict)


def world(names, targets, *, selected=None, headers=None):
    from . import mundara_experience as x
    from . import mundara_atlas_private as private
    try:
        readings = inventory()
        parts = tuple(regions(readings, targets, names))
    except (OSError, ValueError, KeyError, TypeError):
        return World('', '<p>Coverage could not be confirmed.</p>', '', frozenset())
    state = private.read(headers)
    breadth, total_depth = coverage.summary(readings)
    from .mundara_p5 import url as native_url
    visited = private.explored_industries(state, {r.path:r.industry for r in readings})
    explored = frozenset(key for key, (_,route,*_) in targets.items() if route in visited)
    progress = (f'<span><strong>{len(explored)}/{len(targets)}</strong> industry areas marked explored</span>'
                if state and state.enabled else '')
    cards, desk, changes = [], [], []
    map_counts = {}
    map_dates = {}
    for key, art, route, entries, newest in parts:
        available, depths = coverage.summary(entries)
        map_counts[key] = (available, depths["Detailed"])
        map_dates[key] = newest[0] if newest else None
        if selected and key != selected:
            continue
        marker = ('<span class="atlas-pill">Explored</span>' if route in visited else
                  '<span class="atlas-pill">Yet to explore</span>') if state and state.enabled else ''
        evidence = '<p>No selected dated eligible disclosure. Explore the industry and its source notes.</p>'
        short = 'No selected dated disclosure'
        if newest:
            when,row,dest,subject = newest
            recent = 0 <= (date.today()-when).days <= 30
            mark = '<span class="atlas-pill">Dated within 30 days</span>' if recent else ''
            short = f'<time datetime="{when.isoformat()}">{when:%d %b %Y}</time> · {x._link(dest,row["title"])}'
            evidence = (f'<p class="atlas-note"><time datetime="{when.isoformat()}">{when:%d %B %Y}</time> · '
                        f'{e(subject)} · reviewed disclosure</p>{mark}<p><strong>{x._link(dest,row["title"])}</strong></p>'
                        +source_details(row))
        for reading in entries:
            for line, fact in reading.statements:
                # A selected, eligible typed restatement carries an explicit
                # supersedes reference in the Source-owned financial history.
                # Do not disclose superseded values or infer materiality.
                if line.supersedes:
                    changes.append(f'<li>{x._link(reading.path,reading.label)} · {e(fact.text)} · {e(fact.period)} · '
                                   f'{e(str(fact.value))} {e(fact.unit)} (restated; materiality unassessed)</li>')
        breakdown = (f'{depths["Detailed"]} detailed · {depths["Focused"]} focused'
                     + (f' · {depths["Depth unassessed"]} depth unassessed' if depths['Depth unassessed'] else ''))
        directory = native_url(route, 'landscape', 'enterprises')
        desk.append((newest[0] if newest else date.min, f'<article class="atlas-desk-row"><h3>{x._link(route,names[key])}</h3>'
                    f'<p>{short}</p></article>'))
        reading_items = []
        for reading in sorted((r for r in entries if r.available), key=lambda r:r.label.casefold()):
            d = coverage.for_reading(reading)
            reading_items.append(f'<li>{x._link(reading.path,reading.label)} · {e(d.label)}'
                                 + (f'<br><small>{e(" · ".join(d.domains))}</small>' if d.domains else '') + '</li>')
        detail = ('<details><summary>Explore profiles and topics</summary><ul class="atlas-depth-list">'
                  +''.join(reading_items)+'</ul></details>') if reading_items else '<p>No evidence-backed profile at present.</p>'
        cards.append(f'<article class="atlas-region" id="atlas-{e(key,quote=True)}" data-atlas-industry="{e(key,quote=True)}">'
                     + x.mundara_p51.image(art, 'Conceptual illustration of '+names[key])
                     +f'<div class="atlas-region-body"><h3>{x._link(route,names[key])}</h3>{marker}'+certification.directory_status(route)
                     +f'<p><strong>{available}</strong> evidence-backed profiles · {e(breakdown)}</p>'
                     +detail
                     +evidence+'<p>'+x._link(directory,'Explore enterprise directory →')+' · '+x._link(route,'Industry overview')+'</p></div></article>')
    personal = x._link(PERSONAL,'My Intelligence Atlas') if x.signed_in() else 'Sign in to enable your private Atlas.'
    world_link = "/#intelligence-world" if selected else "#intelligence-world"
    intro = ('<section class="atlas-intro" aria-label="Insight Atlas coverage"><div class="atlas-overview-strip">'
             f'<span><a href="{world_link}"><strong>{len(targets)}</strong> industries</a></span>'
             f'<span><a href="{world_link}"><strong>{breadth}</strong> evidence-backed profiles</a></span>'
             f'<span><a href="{world_link}"><strong>{total_depth["Detailed"]}</strong> detailed profiles</a></span>'
             +'</div>'+certification.discovery()+'</section>')
    links = ('<p class="atlas-map-links">'+personal+' · '
             +x._link('/mundara/compare','Compare enterprises')+'</p>'
             + ('<p class="atlas-map-links">'+progress+'</p>' if progress else ''))
    desk = ('<section class="atlas-discovery-desk"><h2>Latest intelligence by ecosystem</h2>'
            '<p class="atlas-note">Dated eligible disclosures, not live news or newly generated analysis.</p>'+''.join(markup for _when,markup in sorted(desk,key=lambda item:item[0],reverse=True))+'</section>')
    cards = ('<section class="atlas-world" id="intelligence-world"><h2>Explore the intelligence world</h2>'
             '<p>Profiles include enterprises and ecosystem organisations with selected evidence. Detailed means evidence across at least three topics, including economics or operations; it does not mean the profile is complete. Focused means fewer topics; unassessed means depth could not be classified.</p>'
             +'<div class="atlas-grid">'+''.join(cards)+'</div><h3>Documented changes</h3>'
             + ('<ul>'+''.join(dict.fromkeys(changes))+'</ul>' if changes else '<p>No eligible explicit restatement in these selected statement histories.</p>')
             + '<p class="atlas-note">A new date is not proof of a material change. Change-event history and materiality are not yet assessed across all profiles.</p></section>')
    return World(intro, desk, cards, explored, map_counts, links, map_dates)


def owner_summary():
    """Same public projection, presented only through the protected Twin Dashboard."""
    from . import mundara_experience as x
    from . import mundara_p53 as scoped, mundara_warm as warm
    try:
        readings = inventory()
    except (OSError,ValueError,KeyError,TypeError):
        return '<section class="atlas-world"><h2>Owner Intelligence Atlas</h2><p>Coverage could not be confirmed.</p></section>'
    all_rows = unique(row for r in readings for row in r.rows)
    today = date.today()
    stale_retrievals = set()
    for row in all_rows:
        try:
            if (today-date.fromisoformat(row.get('retrieved',''))).days>90:
                stale_retrievals.add(row['revision'])
        except (ValueError,TypeError):
            continue
    parts=[]
    for label,route,_ in x.INDUSTRIES:
        entries = tuple(r for r in readings if r.industry==route)
        covered = tuple(r for r in entries if r.available)
        finding_rows=unique(row for r in entries for row in r.rows)
        links=''.join('<li>'+x._link(r.path,r.label)+' · '+(e(scoped.PROFILES[r.path].group)+' · ' if r.path in scoped.PROFILES else '')+(
            f'{len(r.rows)} selected findings; {r.financial_lines} statement lines' if r.available
            else 'No selected eligible records; research connection unconfirmed')+'</li>' for r in entries)
        parts.append(f'<article>'+x.mundara_p51.image(next(t[0] for t in warm.GALLERY_TARGETS.values() if t[1]==route),'Conceptual industry illustration')+f'<h3>{x._link(route,label)}</h3><p>{len(covered)} / {len(entries)} enterprise and ecosystem profiles with selected evidence</p>'
                     f'<meter class="atlas-progress" min="0" max="{max(1,len(entries))}" value="{len(covered)}"></meter>'
                     f'<p>{len(finding_rows)} distinct finding/revision pairs. Completeness not assessed by this count.</p>'
                     f'<details><summary>Readings and evidence gaps</summary><ul>{links}</ul></details></article>')
    return ('<section class="atlas-world" id="owner-atlas"><h2>Owner Intelligence Atlas</h2>'
            '<div class="atlas-metrics">'+_metric(len(x.INDUSTRIES),'Industry landscapes')
            +_metric(sum(r.available for r in readings),'Enterprise and ecosystem profiles with selected evidence')
            +_metric(len(all_rows),'Distinct eligible finding/revision pairs')
            +_metric(len(stale_retrievals),'Represented source revisions retrieved over 90 days ago')+'</div>'
            '<div class="atlas-owner-table">'+''.join(parts)+'</div>'
            '<h3>Separate the states</h3><dl class="atlas-state-list">'
            '<dt>Candidate</dt><dd>Proposed research and validation outputs, not accepted.</dd>'
            '<dt>Retained</dt><dd>Existing assessment overlays and repository evidence, not assumed eligible.</dd>'
            '<dt>Eligible</dt><dd>Exact finding and revision pairs selected by existing Source owners.</dd>'
            '<dt>Connected</dt><dd>Native profiles with eligible selected material in this candidate.</dd>'
            '<dt>Published</dt><dd>Displayed eligible native profiles in this running instance; production deployment not inferred.</dd></dl><p><p>Candidate research and retained work are not Source eligibility. '
            'The counts above are drawn from the existing public adapters, not canonical acceptance or completed Twins. '
            'Existing assessment overlays below retain candidate observations, primary verification, contradictions and gaps. '
            'The industry, enterprise and participant requirement schedules (IT-001 / EI-001 / EIF-001, v1) '
            'must be assessed by their owning process; unassessed requirements remain unknown, not zero or complete. '
            'Dot research stays outside runtime until reviewed, eligible and connected.</p></section>')


def method():
    from . import mundara_experience as x
    stages = (
        ('Source','Start with the original report or announcement. Keep its publisher, date and revision, and check that we can use it.'),
        ('Evidence','Keep the part of the source that supports a finding, including what was measured and when. If a source is withdrawn, the finding may be removed.'),
        ('Observation','Record what the source says, and when. A reported claim is not a forecast or a buying decision.'),
        ('Connected knowledge','Bring the facts together while keeping gaps and disagreements visible. A partial picture is not a complete Twin.'),
        ('Analysis','Use the information to understand how a business works, what is changing and where further questions arise.'),
        ('Published intelligence','Show information that can be published, with its dates and sources. Private commercial work still needs the right workspace permissions.'),
    )
    from . import mundara_p8
    cards=''.join(f'<article class="atlas-stage"><h3>{e(t)}</h3><p>{e(v)}</p></article>' for t,v in stages)
    body=('<main id="content" class="warm-panel atlas-method" tabindex="-1">'
          '<h1>Explained</h1><p>How Groe helps you understand an industry or a business, from the big picture to the details that matter. '
          'Use your browser Back button to return to the page you were reading.</p>'
          +mundara_p8.illustrations()+'<details class="p8-more"><summary>How we check and organise research</summary>'
          '<div class="atlas-process">'+cards+'</div></details>'
          '<h2>Put it into practice</h2><div class="atlas-grid">'
          +''.join(f'<article class="atlas-stage"><h3>{x._link(url,label)}</h3><p>{e(note)}</p></article>' for url,label,note in (
              (x.ROOT+'?topic=economy','UK economy','See official figures and the industries behind them. Check the time period and units.'),
              (x.BANKING+'?view=inside','Operating models','Look at what a business does, who does it and how it makes money.'),
              (x.ROOT+'?view=forces','PESTLE and external forces','See what is happening outside a business. It may not affect every organisation in the same way.'),
              (x.BANKING+'?view=landscape&topic=enterprises','Enterprise exploration','Compare businesses using the same type of measure, period and reporting scope.'),
              (x.BANKING+'/lloyds?view=forces','SWOT and business response','Look at strengths, weaknesses, opportunities and threats. A possible response is not a proven result.'),
              ('/mundara/compare','Comparison','Check the time period, units and accounting basis of each figure.'),
              (x.AVIATION+'?view=forces','Questions about the future','Explore what might happen next, without assuming it will.'),
          ))+'</div><h2>What we know and what we don’t</h2><p>We link reported facts to their original sources and distinguish them from our interpretation. '
          'If evidence is missing or sources disagree, we say so. A new question does not mean a commercial opportunity has been confirmed. '
          'Some profiles are more complete than others; the source details show the reporting scope, dates and revisions.</p>'
          +certification.explained()+'<h2>Ask a question or flag a correction</h2><p>Ask Groe sends supported questions for private research review. '
          'No live AI answers are being generated. If something looks wrong, use beta feedback to tell us; please don’t include confidential information.</p>'
          +(x._link(PERSONAL,'My Atlas and beta feedback') if x.signed_in() else 'Sign in to send feedback.')+' · '+x._link('/','Return to Insight Atlas')+mundara_p8.membership()+'</main>')
    return x._document('Explained',body,METHOD,warm=True)


def ask(path,view,headers):
    """Existing authorised research request, not a new question processor."""
    from . import mundara_experience as x
    from .mundara_research_request import PATH,TWIN_PATHS,PUBLIC_LABELS
    from .security_store import cookie_token
    from .security_web import CSRF_COOKIE, form
    if not x.commercial_navigation():
        return ('<section class="atlas-private"><h2>Ask Groe</h2><p>Research questions require an authorised workspace. '
                'Live AI answers are not enabled.</p>'+x._link(METHOD,'How Groe knows and feedback')+'</section>')
    choices=[(slug,label) for slug,label in PUBLIC_LABELS.items() if path==TWIN_PATHS.get(slug)]
    if not choices:
        choices=[(slug,label) for slug,label in PUBLIC_LABELS.items()
                 if TWIN_PATHS.get(slug,'').startswith(path+'/') or path=='/']
    if not choices:
        return ('<section class="atlas-private"><h2>Ask Groe</h2><p>Research intake is not yet connected to this subject.</p>'
                +x._link(PERSONAL,'Send beta feedback')+'</section>')
    csrf=cookie_token(headers,CSRF_COOKIE)
    if not csrf:
        return ''
    view = view if view in {'landscape','inside','forces'} else 'landscape'
    fields='<label>Subject<select name="enterprise">'+''.join(f'<option value="{e(slug,quote=True)}">{e(label)}</option>' for slug,label in choices)+'</select></label>'
    fields+=f'<input type="hidden" name="perspective" value="{view}"><input type="hidden" name="pursuit" value="">'
    fields+='<label>What would you like to understand?<textarea name="question" maxlength="1000" required rows="2"></textarea></label><label>What is uncertain, or what evidence is needed?<textarea name="uncertainty" maxlength="1000" required rows="2"></textarea></label>'
    return ('<section class="atlas-private"><h2>Ask Groe</h2><p>Submit a private question to the existing research review workflow, not a live AI answer. '
            'Your existing enterprise and employer permissions still apply.</p>'+form(PATH+'/submit',csrf,fields,'Submit for review')+'</section>')


def compare(selection):
    """Scoped side-by-side review, not a new aggregated financial measure."""
    from . import mundara_experience as x
    try:
        rows=inventory()
    except (OSError,ValueError,KeyError,TypeError):
        rows=()
    available={r.path:r for r in rows if r.available}
    left,right=selection.get('left',''),selection.get('right','')
    options='<option value="">Select enterprise</option>'
    def select(name,chosen):
        return f'<label>{name.title()} enterprise<select name="{name}" required>'+options+''.join(
            f'<option value="{e(r.path,quote=True)}"{" selected" if r.path==chosen else ""}>{e(r.label)}</option>'
            for r in sorted(available.values(),key=lambda r:(r.industry,r.label.casefold())))+'</select></label>'
    body=('<main id="content" class="warm-panel atlas-method" tabindex="-1"><p class="kicker">Evidence-led comparison</p>'
          '<h1>Compare enterprise profiles</h1><p>Review reported measures and operating context alongside each other. '
          'Values are not harmonised, ranked or treated as market shares. Reporting periods, scope and units remain alongside each measure.</p>'
          '<form method="get" action="/mundara/compare" class="atlas-read-control">'+select('left',left)+select('right',right)+'<button type="submit">Compare</button></form>')
    if left and right:
        if left==right or left not in available or right not in available:
            body+='<p>Choose two different currently available profiles. Withdrawn or unavailable evidence cannot be compared.</p>'
        else:
            panels=[]
            for r in (available[left],available[right]):
                items=[]
                for row in sorted(r.rows,key=lambda row:(publication(row) or date.min,str(row.get('id'))),reverse=True):
                    metrics=row.get('metrics',())
                    if not metrics:
                        continue
                    items.append('<article><h3>'+e(row['title'])+'</h3><p>'+e(row['period'])+' · '+e(row['perimeter'])+'</p><ul>'+
                                 ''.join(f'<li>{e(str(m["label"]))}: <strong>{e(str(m["value"]))} {e(str(m["unit"]))}</strong></li>' for m in metrics)
                                 +'</ul>'+source_details(row)+'</article>')
                    if len(items)==5:
                        break
                if r.statements:
                    from .mundara_p53 import financial_line
                    items.append('<h3>Eligible typed financial statements</h3>'+''.join(financial_line(line,fact) for line,fact in r.statements[:8]))
                panels.append('<div class="atlas-region"><div class="atlas-region-body"><h2>'+x._link(r.path,r.label)+'</h2>'
                              +(''.join(items) or '<p>No selected comparable-type quantified findings in this adapter. See the enterprise for its available statements and qualitative evidence.</p>')
                              +'</div></div>')
            body+='<div class="atlas-owner-table">'+''.join(panels)+'</div><p>Matching labels alone do not establish a comparable measure; consult the underlying scope and accounting basis. No synthetic values fill gaps.</p>'
    body+='<p>'+x._link('/','Return to Insight Atlas')+'</p></main>'
    return x._document('Compare enterprise profiles',body,'/mundara/compare',warm=True)
