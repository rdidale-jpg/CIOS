"""P5.5 public intelligence roll-up.

A read-only summary of admitted public projections, not a new evidence store.
No commercial, user-specific or raw-source material is read here.
"""
from dataclasses import dataclass, replace
from datetime import date
from html import escape
import re
from urllib.parse import urlsplit

ROOT = '/mundara/uk'
TELECOM = ROOT + '/telecommunications'
TECH = ROOT + '/technology'

# One canonical identity, plus narrowly scoped, source-admitted industry membership.
TELECOM_MEMBERS = {
    'cityfibre': frozenset(('r2-breadth-cityfibre', 'r2-breadth-ecosystem-cityfibre')),
    'vodafonethree': frozenset(('r2-breadth-vodafonethree',)),
    'virgin-media-o2': frozenset(('r2-breadth-virgin-media-o2',)),
}
from .mundara_p58 import TELECOM_SUPPORT
TELECOM_MEMBERS.update(TELECOM_SUPPORT)
THEMES = {
    'finance': 'Finance and investment', 'economics': 'Finance and investment',
    'market': 'Customers and markets', 'operations': 'Operations and delivery',
    'people': 'Operations and delivery', 'technology': 'Technology and innovation',
    'strategy': 'Strategy and resilience', 'timeline': 'Strategy and resilience', 'partners': 'Suppliers and partnerships',
}
REVISION = re.compile(r'[a-f0-9]{64}\Z')


@dataclass(frozen=True)
class Observation:
    identifier: str
    revision: str
    binding: str
    topic: str
    title: str
    summary: str
    period: str
    scope: str
    published: str
    retrieved: str
    publisher: str
    source_title: str
    url: str
    locator: str
    contributors: tuple
    industries: tuple


def iso_date(value):
    value = str(value or '')
    try:
        return date.fromisoformat(value).isoformat() if len(value) == 10 else ''
    except ValueError:
        return ''


def observation(row, contributor, industry, *, binding=''):
    """Accept the public projection shape; reject incomplete provenance."""
    required = ('id', 'revision', 'title', 'summary', 'topic', 'period', 'perimeter',
                'retrieved', 'publisher', 'source_title', 'url', 'locator')
    if any(not isinstance(row.get(k), str) or not row[k].strip() for k in required):
        return None
    if (row.get('private') or row.get('owner_only') or row.get('superseded')
            or row.get('withdrawn')):
        return None
    if not REVISION.fullmatch(row['revision']) or (binding and not REVISION.fullmatch(binding)):
        return None
    try:
        url = urlsplit(row['url'])
        if url.scheme != 'https' or not url.hostname or url.username or url.password:
            return None
    except ValueError:
        return None
    retrieved = iso_date(row['retrieved'][:10])
    if not retrieved:
        return None
    published = iso_date(row.get('date')) if row.get('date') != row['period'] else ''
    return Observation(row['id'], row['revision'], binding, row['topic'], row['title'],
                       row['summary'], row['period'], row['perimeter'], published,
                       retrieved, row['publisher'], row['source_title'], row['url'],
                       row['locator'], (contributor,), (industry,))


def fold(items):
    """Deduplicate exact source-bound observations, not measures or companies.

    A conflicting payload for an exact identity is excluded, not silently chosen.
    Membership is independent of payload so one canonical enterprise can appear
    in multiple industry views without increasing the UK observation count.
    """
    grouped = {}
    conflicts = set()
    for item in items:
        if item is None:
            continue
        key = (item.identifier, item.revision, item.binding)
        if key in conflicts:
            continue
        previous = grouped.get(key)
        if previous is None:
            grouped[key] = item
        elif replace(previous, contributors=(), industries=()) != replace(item, contributors=(), industries=()):
            del grouped[key]
            conflicts.add(key)
        else:
            grouped[key] = replace(previous,
                contributors=tuple(sorted(set(previous.contributors + item.contributors))),
                industries=tuple(sorted(set(previous.industries + item.industries))))
    return tuple(sorted(grouped.values(), key=lambda item: (item.published, item.identifier, item.revision, item.binding), reverse=True))


def typed_observation(line, fact, contributor, industry):
    source = line.source
    row = dict(id='financial:'+line.measurement_id, revision=source.source_revision,
               topic='finance', title=str(fact.text),
               summary=f'{fact.value} {fact.unit} · {fact.basis} · {line.state.replace("_", " ")}',
               period=str(fact.period), perimeter=str(fact.scope),
               date=str(source.published or ''), retrieved=str(source.retrieved_at),
               publisher=source.publisher, source_title=source.title, url=source.url,
               locator=source.locator)
    return observation(row, contributor, industry, binding=source.revision)


def telecom_members(projected, places):
    """Only show connected participants with the exact admitted disclosures."""
    return tuple((TECH+'/'+slug, tuple(row for row in projected.get(slug, ())
                       if row['id'] in identifiers))
                 for slug, identifiers in TELECOM_MEMBERS.items()
                 if TECH+'/'+slug in places and any(row['id'] in identifiers for row in projected.get(slug, ())))


def collect(scope):
    from . import mundara_experience as x, mundara_p53 as p53
    from .mundara_twin_evidence import published_evidence_many
    from .supabase_identity import public_read

    places = x.PLACES
    chosen = {path: place for path, place in places.items()
              if place.enterprise and (scope == ROOT or scope == path or scope == place.parent)}
    cross = scope in (ROOT, TELECOM)
    # Scoped profile evidence is selected by its own canonical authority; it
    # cannot inherit unrelated provider records simply because names match.
    ordinary = {path: place for path, place in chosen.items() if path not in p53.PROFILES}
    keys = [path.rsplit('/', 1)[-1] for path in ordinary]
    if cross:
        keys += list(TELECOM_MEMBERS)
    items = []
    with public_read():
        projected = published_evidence_many(keys, include_r2=True)
        scoped = p53.scoped_evidence_many(chosen)
        for path, place in chosen.items():
            contributor = (path, place.title)
            industry = (place.parent, places[place.parent].title)
            if path in scoped:
                rows, lines = scoped[path]
            elif path in p53.PROFILES:
                rows, lines = p53.evidence(p53.PROFILES[path])
            else:
                rows, lines = projected.get(path.rsplit('/', 1)[-1], ()), ()
            items.extend(observation(row, contributor, industry) for row in rows)
            items.extend(typed_observation(line, fact, contributor, industry) for line, fact in lines)
        if cross:
            for path, rows in telecom_members(projected, places):
                items.extend(observation(row, (path, places[path].title),
                                         (TELECOM, places[TELECOM].title)) for row in rows)
    return fold(items)


def _link(url, label):
    return f'<a href="{escape(url, quote=True)}">{escape(label)}</a>'


# These are editorial questions attached to exact existing observation IDs,
# not additional claims, a new source authority, or causal/financial comparisons.
# Each pair must still have one unambiguous eligible observation at render time.
BANK = ROOT + '/banking'
AIR = ROOT + '/aviation'
GOV = ROOT + '/central-government'
ENERGY = ROOT + '/energy'
SIGNALS = {
    ROOT: (
        ('Growth versus returns',
         'More activity does not necessarily produce better returns. Examine the income, operating-cost and capacity levers separately on each reporting basis.',
         ((BANK+'/lloyds', 'ie1-bank-cost'), (AIR+'/easyjet', 'ie1-air-full-year'))),
        ('Digital service and resilience',
         'Automation is only commercially meaningful in the context of a named workflow, its controls, exception handling and measured outcomes. These are distinct service contexts.',
         ((BANK+'/lloyds', 'ie1-bank-fraud'), (AIR+'/easyjet', 'ie1-air-recovery'))),
        ('Investment versus adoption',
         'Network reach and intellectual-property demand indicate different stages of value realisation. Neither measures nationwide utilisation or investment returns.',
         ((TELECOM+'/bt', 'bt-openreach'), (TECH+'/arm', 'arm-demand'))),
    ),
    BANK: (
        ('Different funding and returns models',
         'Different funding and ownership models require different readings of income, costs and capital. Compare only compatible reporting periods and measures.',
         ((BANK+'/lloyds','ie1-bank-cost'), (BANK+'/skipton','r31-skipton-statutory'))),
        ('Decisioning and control',
         'A customer fraud workflow and an internal knowledge workflow involve different users, controls and outcomes. Deployment in one does not establish wider adoption.',
         ((BANK+'/lloyds','ie1-bank-fraud'), (BANK+'/barclays','r2-customer-barclays-claude'))),
    ),
    AIR: (
        ('Operational disruption and recovery',
         'Passenger disruption recovery and enterprise continuity are different resilience mechanisms. Examine delivered capability, operational coverage and measured recovery separately.',
         ((AIR+'/easyjet','ie1-air-recovery'), (AIR+'/british-airways','r2-service-ntt-british-airways'))),
        ('Airline and airport customer journeys',
         'The airline and airport occupy distinct parts of a passenger journey. Distribution and service workflows have different responsibilities and outcomes.',
         ((AIR+'/easyjet','ie1-air-channel'), (AIR+'/heathrow','r2-platform-salesforce-heathrow-heathrow'))),
    ),
    GOV: (
        ('Funding authority and accountable outcomes',
         'Departmental funding and delivery responsibilities are different perimeters. Identify which body owns a service outcome before attributing a delivery or spending decision.',
         ((GOV+'/defra','defra-fy26-outturn'), (GOV+'/defra','defra-fy26-remit'))),
    ),
    ENERGY: (
        ('Financial returns and usable capacity',
         'Financial returns and usable connections are different measures of network performance. A project or financial milestone does not establish delivered capacity.',
         ((ENERGY+'/national-grid','grid-h127-profit'), (ENERGY+'/national-grid','grid-h127-connections'))),
    ),
    TECH: (
        ('From intellectual property to commercial demand',
         'Licensing agreements and royalties capture value at different points in the intellectual-property model. End-market demand does not establish the absolute royalty base.',
         ((TECH+'/arm','arm-revenue'), (TECH+'/arm','arm-demand'))),
    ),
    TELECOM: (
        ('Build, take-up and operating roles',
         'Network availability, active connections and wholesale operating roles describe different economic mechanisms. Coverage is not uptake or equivalent to subscriber revenue.',
         ((TELECOM+'/bt','bt-openreach'), (TECH+'/cityfibre','r2-breadth-cityfibre'))),
    ),
}
# P5.9 comparisons illuminate different operating choices without constructing
# ratios across dates, entities, scopes, accounting bases or output measures.
_P59_SIGNALS = {
    BANK: (
        ('Growth models and the cost of funding',
         'A digital bank’s interest margin and a branch-based group’s deposit cost illuminate different levers. Their denominators and periods differ.',
         ((BANK+'/atom','r31-atom-nim'), (BANK+'/metro-bank','r31-metro-deposit-cost'))),
        ('Digital platforms and financial resilience',
         'Technology investment and platform customer agreements reveal different routes to service value. Do not infer common unit costs or rank group returns.',
         ((BANK+'/monzo','p59-r3tw-f014'), (BANK+'/starling','p59-r3tw-f020'))),
    ),
    AIR: (
        ('More traffic does not guarantee stronger earnings',
         'Ryanair and Virgin Atlantic report different network models, currencies, periods and profit bases. Read the traffic and return drivers independently.',
         ((AIR+'/ryanair','p59-ryanair-returns'), (AIR+'/virgin-atlantic','p59-virgin-atlantic-results'))),
        ('Airport capacity and airspace planning',
         'Runway scheduling and the future airspace business plan are linked operating mechanisms; neither is proof of delivered expansion.',
         ((AIR+'/gatwick','p59-gatwick-capacity'), (AIR+'/nats','p59-growth-nats'))),
    ),
    GOV: (
        ('Digital access and service outcomes',
         'A reported digital entry channel can still involve manual work; payment timeliness measures a different outcome. Explore both service definitions before judging efficiency.',
         ((GOV+'/dvla','p59-r4-priority-17'), (GOV+'/rural-payments-agency','p59-growth-rpa'))),
        ('Service delivery and expenditure',
         'Justice spending and health waiting-time performance represent different departmental and delivery boundaries, not comparable productivity measures.',
         ((GOV+'/ministry-of-justice','p59-r4-priority-06'), (GOV+'/dhsc','p59-r4-priority-08'))),
    ),
    ENERGY: (
        ('Regulatory allowances and capital deployment',
         'SP Transmission’s regulatory allowance and SSE’s adjusted group investment are different measures on different price bases. Neither is a common addressable market.',
         ((ENERGY+'/scottish-power-transmission','p59-scottish-power-transmission-allowance'), (ENERGY+'/sse','p59-sse-investment'))),
        ('Retail flexibility and utility software',
         'A platform’s contracted global accounts and the customer population addressed by a flexible-load programme are different measures. Verify realised participation and savings.',
         ((ENERGY+'/octopus-energy','p59-octopus-energy-platform'), (ENERGY+'/eon-next','p59-eon-next-flex'))),
    ),
    TECH: (
        ('Delivery partners and accountable users',
         'Settlement infrastructure and roadworks coordination are distinct operating contexts. A documented provider role is not proof of current procurement or comparable outcomes.',
         ((TECH+'/accenture','r2-service-accenture-rtgs'), (TECH+'/kainos','r2-service-kainos-dft-street-manager'))),
    ),
    TELECOM: (
        ('Shared sites and wholesale access',
         'Neutral-host radio sites and wholesale fixed-network services support different layers of connectivity. PXC is a BT brand during integration, not an independent consolidated peer.',
         ((TELECOM+'/cellnex-uk','p59-cellnex-uk-host'), (TELECOM+'/pxc','p59-pxc-ownership'))),
    ),
    ROOT: (
        ('Infrastructure commitments and delivered services',
         'A regulated network allowance and an airport scheduling milestone address different constraints. Neither establishes realised capital expenditure or economy-wide capacity utilisation.',
         ((ENERGY+'/scottish-power-transmission','p59-scottish-power-transmission-allowance'), (AIR+'/gatwick','p59-gatwick-capacity'))),
    ),
}
for _scope, _signals in _P59_SIGNALS.items():
    SIGNALS[_scope] = _signals + SIGNALS.get(_scope, ())

QUESTIONS = {
    'Finance and investment': 'What does this reporting basis reveal about income, cost, cash or capital, and which comparable measure would test it?',
    'Customers and markets': 'How might the reported demand or customer context affect the operating model?',
    'Operations and delivery': 'Which service, process and outcome does this observation actually establish?',
    'Technology and innovation': 'Does the disclosure describe a plan, a deployed capability or a measured outcome?',
    'Strategy and resilience': 'Which milestones or controls would confirm progress against the disclosed ambition?',
    'Suppliers and partnerships': 'What responsibility and delivery scope are established, and what remains unknown?',
    'Other reported intelligence': 'What additional evidence would establish the significance of this observation?',
}


def _source(item):
    published = ('Published '+item.published) if item.published else 'Publication date not stated'
    return (f'<details><summary>Source and reporting basis</summary><p>{_link(item.url, item.source_title)}'
            f' · {escape(item.publisher)}<br>{escape(published)} · reviewed {escape(item.retrieved)}'
            f'<br>{escape(item.locator)}<br>Observation <code>{escape(item.identifier)}</code>'
            f'<br>Reviewed revision <code>{escape(item.revision)}</code>'
            + (f'<br>Measurement binding <code>{escape(item.binding)}</code>' if item.binding else '')
            + '</p></details>')


# Exact native mechanism routes already owned by P5. Other observations
# use the canonical contributor's Inside perspective.
MECHANISMS = {
    ('ie1-bank-cost', BANK+'/lloyds'): 'economics',
    ('ie1-bank-fraud', BANK+'/lloyds'): 'technology-change',
    ('ie1-air-full-year', AIR+'/easyjet'): 'economics',
    ('ie1-air-recovery', AIR+'/easyjet'): 'turnaround',
    ('ie1-air-channel', AIR+'/easyjet'): 'holidays',
}


def _directory_link(path, label):
    return _link(path+'?view=landscape&topic=enterprises', label)


def _reading(item, *, heading='h3', gallery=False):
    # The UK industry gallery remains an industry-level catalogue. The same
    # facts keep their named contributors and evidence here, but navigation
    # proceeds through the relevant directory (or the full UK Economy brief).
    names = ' · '.join(escape(name) if gallery else _link(path, name)
                       for path, name in item.contributors)
    published = f'<time datetime="{item.published}">{item.published}</time>' if item.published else 'Publication date not stated'
    routes = [(path, topic) for (identifier, path), topic in MECHANISMS.items()
              if identifier == item.identifier and any(p == path for p, _ in item.contributors)]
    path, topic = routes[0] if routes else (item.contributors[0][0], '')
    destination = path+'?view=inside'+('&topic='+topic if topic else '')
    next_links = (' · '.join(_directory_link(path, name+' enterprises') for path, name in item.industries)
                  if gallery else _link(destination, "Explore the operating mechanism" if topic else "Explore inside"))
    return (f'<{heading}>{escape(item.title)}</{heading}><p>{escape(item.summary)}</p>'
            f'<p class="p55-brief-scope">{names}<br>{escape(item.scope)} · {escape(item.period)}<br>{published}</p>'
            + _source(item)+f'<p class="p56-next">{next_links}</p>')


def _signal_rows(items, scope):
    for title, question, keys in SIGNALS.get(scope, ()):
        matches = [tuple(item for item in items if item.identifier == identifier
                         and any(path == contributor for path, _ in item.contributors))
                   for contributor, identifier in keys]
        if all(len(rows) == 1 for rows in matches):
            pair = tuple(rows[0] for rows in matches)
            if len(set(pair)) == len(keys):
                yield title, question, pair


def render(items, scope=None, *, gallery=False):
    """Executive reading over eligible source facts; never a new intelligence store."""
    items = fold(items)
    head = '<section class="p54-brief p56-brief" id="intelligence-brief" aria-labelledby="p55-brief-title"><h2 id="p55-brief-title">Intelligence Brief</h2>'
    if not items:
        return head + '<p>No eligible public observations are currently available for this scope.</p></section>'
    contributors = dict(pair for item in items for pair in item.contributors)
    industries = dict(pair for item in items for pair in item.industries)
    groups = {}
    for item in items:
        groups.setdefault(THEMES.get(item.topic, 'Other reported intelligence'), []).append(item)
    dates = [item.published for item in items if item.published]
    coverage = (f'<div class="p55-brief-stats"><div><strong>{len(items)}</strong><span>Reviewed observations</span></div>'
                f'<div><strong>{len(contributors)}</strong><span>Contributing enterprises</span></div>'
                f'<div><strong>{len(industries)}</strong><span>Industry scopes</span></div></div>')
    # The latest publication is not necessarily the latest operating change.
    update = (f'<p class="p56-as-of">Latest dated publication in this brief: <time datetime="{max(dates)}">{max(dates)}</time>. Reporting periods differ.</p>'
              if dates else '<p class="p56-as-of">Publication dates are not established for these observations.</p>')
    cards = []
    used = set()
    paired = set()
    # A cross-sector/peer lens is visible only when both underlying facts are
    # currently eligible. Keep the source facts independent, not a synthetic KPI.
    for title, question, pair in _signal_rows(items, scope):
        if len(cards) >= 3:
            break
        paired.update(pair)
        used.update(path for item in pair for path, _ in item.contributors)
        readings = ''.join('<div class="p56-signal-reading">'+_reading(item, heading='h4', gallery=gallery)+'</div>' for item in pair)
        cards.append(f'<article class="p56-signal"><p class="kicker">Executive lens · distinct disclosures</p>'
                     f'<h3>{escape(title)}</h3><p><strong>Why it matters:</strong> {escape(question)}</p>'
                     f'<div class="p56-signal-pair">{readings}</div>'
                     '<p class="p54-note">Different reporting scopes; no common denominator or causal relationship is implied.</p></article>')
    for theme, rows in groups.items():
        if len(cards) >= 4:
            break
        candidates = [r for r in rows if r not in paired]
        if not candidates:
            continue
        item = next((r for r in candidates if any(p not in used for p, _ in r.contributors)), candidates[0])
        used.update(p for p, _ in item.contributors)
        cards.append(f'<article><p class="kicker">{escape(theme)} · reported observation</p>'
                     +_reading(item, gallery=gallery)+f'<p class="p56-why"><strong>Why it matters:</strong> {escape(QUESTIONS[theme])}</p></article>')
    # All contributors remain discoverable even when the editorial selection
    # is limited. Exact population: identities contributing to this brief only.
    ordered = sorted(contributors.items(), key=lambda pair: pair[1].casefold())
    more = (''.join(f'<li>{escape(name)}</li>' for _, name in ordered) if gallery else
            ''.join(f'<li>{_link(path, name)} <span>· {_link(path+"?view=inside","Inside")} · {_link(path+"?view=forces","What’s changing")}</span></li>'
                    for path, name in ordered))
    industry_links = ' · '.join(_directory_link(path, name)
                                for path, name in sorted(industries.items(), key=lambda pair: pair[1].casefold()))
    explain = ('<p>'+_link(ROOT+'?topic=economy#intelligence-brief', 'Explore the UK Economy Intelligence Brief with direct contributor links')+'</p>'
               if gallery else '')
    contributor_heading = 'Contributing enterprises' if gallery else 'Explore contributing enterprises'
    topic_counts = ''.join(f'<li><span>{escape(theme)}</span><strong>{len(rows)}</strong></li>' for theme, rows in groups.items())
    return (head + '<p>What matters in the reported evidence, with questions to investigate next. Distinct observations retain their dates and perimeters.</p>'
            + update + explain + '<div class="p55-brief-grid">'+''.join(cards)+'</div>'
            + f'<details class="p56-brief-coverage"><summary>Contributors and evidence coverage ({len(contributors)})</summary>{coverage}'
            + '<p>Counts describe contributing routes and evidence coverage, not unique legal entities, market size, performance or research completeness.</p>'
            + f'<ul class="p56-topic-counts">{topic_counts}</ul><h3>{contributor_heading}</h3><ul class="p56-contributors">{more}</ul>'
            + f'<h3>Explore industry directories</h3><p>{industry_links}</p></details>'
            + '<p class="p54-note">Selected source facts and analytical questions, not forecasts, rankings, buying signals or comparable aggregates. For external forces, use What’s changing.</p></section>')


def brief(scope, *, gallery=False):
    return render(collect(scope), scope, gallery=gallery)

# Exact reference issuer observations; never substitute an unrelated measure
# or label an enterprise number as an industry aggregate.
REFERENCE = {
    ROOT+'/central-government': ('defra', ('defra-fy26-outturn',)),
    ROOT+'/technology': ('arm', ('arm-revenue',)),
    TELECOM: ('bt', ('bt-h127-service-revenue', 'bt-finance')),
    ROOT+'/energy': ('national-grid', ('grid-h127-profit', 'grid-h127-connections')),
}


def reference_measures(path):
    from .mundara_twin_evidence import published_evidence
    from .mundara_experience import PLACES
    from .supabase_identity import public_read
    anchor = REFERENCE.get(path)
    if not anchor:
        return ''
    slug, identifiers = anchor
    with public_read():
        rows = {r['id']:r for r in published_evidence(slug, include_r2=True)}
    row = next((rows[key] for key in identifiers if key in rows and rows[key]['metrics']), None)
    if not row:
        return ''
    place = PLACES[path+'/'+slug]
    metrics = ''.join(f'<div><strong>{escape(str(m["value"]))} {escape(m["unit"])}</strong>'
                      f'<p>{escape(m["label"])}</p></div>' for m in row['metrics'][:3])
    return (f'<section class="p54-reference-measures"><h2>{escape(place.title)} · reported reference measures</h2>'
            f'<p>{escape(row["period"])} · {escape(row["perimeter"])}. Reference enterprise, not an industry aggregate.</p>'
            f'<div class="p51-measures p51-triple">{metrics}</div>'
            f'<p class="p54-note">{_link(row["url"], row["source_title"])} · {escape(row["locator"])}</p></section>')
