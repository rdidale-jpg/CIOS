"""P7.1 display-only coverage over the existing eligible public projection.

Neither a Twin registry nor a maturity assessment. Never consumes Dot records.
"""
from dataclasses import dataclass
from html import escape as e

# Exact, existing evidence topics, each contributing at most one dimension.
DOMAINS = {
    'finance': 'Economics',
    'operations': 'Operations',
    'people': 'Leadership and people',
    'tech': 'Technology',
    'partners': 'Suppliers and relationships',
    'strategy': 'Strategy and forces',
    'market': 'Market and customers',
}


@dataclass(frozen=True)
class Depth:
    label: str
    domains: tuple


def depth(rows, statements=(), *, available=None):
    """Count distinct supported domains, not records, topics or sources."""
    if available is None:
        available = bool(rows or statements)
    if not available:
        return Depth('No selected evidence', ())
    by_id, ambiguous = {}, set()
    for row in rows:
        if not all(row.get(k) for k in ('id','revision','perimeter','period','locator','summary')):
            continue
        key = row['id']
        if key in by_id and by_id[key] != row:
            ambiguous.add(key)
        by_id[key] = row
    supported = {DOMAINS[row['topic']] for key,row in by_id.items()
                 if key not in ambiguous and row.get('topic') in DOMAINS}
    if any(getattr(fact,'scope',None) and getattr(fact,'period',None)
           and getattr(fact,'basis',None) for _,fact in statements):
        supported.add('Economics')
    domains = tuple(domain for domain in DOMAINS.values() if domain in supported)
    if len(domains) >= 3 and supported.intersection({'Economics','Operations'}):
        return Depth('Detailed', domains)
    if domains:
        return Depth('Focused', domains)
    return Depth('Depth unassessed', ())


def for_reading(reading):
    return depth(reading.rows, reading.statements, available=reading.available)


def summary(readings):
    """Native paths are already identity-owner deduplicated; count once."""
    unique = {reading.path: reading for reading in readings if reading.available}
    counts = {'Detailed': 0, 'Focused': 0, 'Depth unassessed': 0}
    for reading in unique.values():
        counts[for_reading(reading).label] += 1
    return len(unique), counts


def panel(rows, statements, *, path, view, anchor="p71-reviewed-evidence"):
    """Links to already-rendered full eligible evidence on this route."""
    result = depth(rows, statements)
    if not result.domains:
        return ''
    from .mundara_p5 import url
    topics = e(" · ".join(result.domains))
    link = f'<a href="{e(url(path,view),quote=True)}#{e(anchor,quote=True)}">Read the selected disclosures and statements</a>'
    return (f'<section class="atlas-profile-depth" aria-label="Selected evidence coverage">'
            f'<p><strong>{e(result.label)} profile evidence</strong> · {len(result.domains)} evidence topics</p>'
            f'<p>{topics}</p><p>{link}</p><small>Selected eligible material, not Twin completeness.</small></section>')
