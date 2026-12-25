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
THEMES = {
    'finance': 'Finance and investment', 'economics': 'Finance and investment',
    'market': 'Customers and markets', 'operations': 'Operations and delivery',
    'people': 'Operations and delivery', 'technology': 'Technology and innovation',
    'strategy': 'Strategy and resilience', 'partners': 'Suppliers and partnerships',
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
    if row.get('private') or row.get('owner_only') or row.get('superseded'):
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
        for path, place in chosen.items():
            contributor = (path, place.title)
            industry = (place.parent, places[place.parent].title)
            if path in p53.PROFILES:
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


def render(items):
    """Quiet, source-linked editorial summary; counts describe evidence only."""
    items = fold(items)
    head = '<section class="p54-brief" id="intelligence-brief" aria-labelledby="p55-brief-title"><h2 id="p55-brief-title">Intelligence Brief</h2>'
    if not items:
        return head + '<p>No eligible public observations are currently available for this scope.</p></section>'
    contributors = {path for item in items for path, _ in item.contributors}
    industries = {path for item in items for path, _ in item.industries}
    groups = {}
    for item in items:
        groups.setdefault(THEMES.get(item.topic, 'Other reported intelligence'), []).append(item)
    coverage = (f'<div class="p55-brief-stats"><div><strong>{len(items)}</strong><span>Reviewed observations</span></div>'
                f'<div><strong>{len(contributors)}</strong><span>Contributing enterprises</span></div>'
                f'<div><strong>{len(industries)}</strong><span>Industry scopes</span></div></div>')
    cards = []
    used = set()
    for theme, rows in list(groups.items())[:4]:
        # Prefer diversity without using counts as a ranking of companies.
        item = next((r for r in rows if any(p not in used for p, _ in r.contributors)), rows[0])
        used.update(p for p, _ in item.contributors)
        names = ' · '.join(_link(path, name) for path, name in item.contributors)
        published = ('Published '+item.published) if item.published else 'Publication date not stated'
        cards.append(f'<article><p class="kicker">{escape(theme)} · {len(rows)} reviewed</p>'
                     f'<h3>{escape(item.title)}</h3><p>{escape(item.summary)}</p>'
                     f'<p class="p55-brief-scope">{names}<br>{escape(item.scope)} · {escape(item.period)}</p>'
                     f'<details><summary>Source and reporting basis</summary><p>{_link(item.url, item.source_title)}'
                     f' · {escape(item.publisher)}<br>{escape(published)} · reviewed {escape(item.retrieved)}'
                     f'<br>{escape(item.locator)}<br>Reviewed revision <code>{escape(item.revision)}</code>'
                     + (f'<br>Measurement binding <code>{escape(item.binding)}</code>' if item.binding else '')
                     + '</p></details></article>')
    return (head + '<p>Reported intelligence from connected enterprises, grouped by topic. Counts describe evidence coverage, not market size; reporting periods and scopes may differ.</p>'
            +coverage+'<div class="p55-brief-grid">'+''.join(cards)+'</div>'
            '<p class="p54-note">Selected observations, not a forecast, ranking or comparable aggregate.</p></section>')


def brief(scope):
    return render(collect(scope))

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
