"""UK Technology research batches projected through Flora's existing Source owner."""

from collections import Counter
from datetime import date
from functools import cache
from html import escape
from urllib.parse import urlencode

from . import mundara_r2_breadth, mundara_r2_customers, mundara_r2_economics, mundara_r2_platforms, mundara_r2_services
from .research_intelligence import technology

BATCHES = (mundara_r2_services, mundara_r2_platforms, mundara_r2_customers, mundara_r2_breadth, mundara_r2_economics)
TECH = '/mundara/uk/technology'


def _unique(attribute):
    combined = {}
    for batch in BATCHES:
        records = getattr(batch, attribute, {})
        if combined.keys() & records.keys():
            raise ValueError('Duplicate R2 research identity')
        combined.update(records)
    return combined


DOCUMENTS = _unique('DOCUMENTS')
ROWS = _unique('ROWS')
RETRIEVED = _unique('RETRIEVED')
PUBLIC_LINKS = _unique('PUBLIC_LINKS')
PROPOSITIONS = tuple(row for batch in BATCHES for row in getattr(batch, 'PORTFOLIO', ()))
RELATIONSHIPS = tuple(row for batch in BATCHES for row in getattr(batch, 'RELATIONSHIPS', ()))


def sources(subject):
    return tuple(dict.fromkeys(
        key for batch in BATCHES for key in batch.ORGANISATION_SOURCES.get(subject, ())
    ))


@cache
def providers():
    foundation, _ = technology.load()
    return {row['key']: row for row in foundation['providers'] if sources(row['key'])}


def live_relationships(subject=None):
    """Only surface relationships with a current, eligible underlying claim."""
    from .mundara_twin_evidence import published_evidence

    findings = {}
    for row in RELATIONSHIPS:
        _, provider, _, customer, claim, _, _, _ = row
        if subject is not None and subject not in {provider, customer}:
            continue
        if provider not in findings:
            findings[provider] = {entry['id']: entry for entry in published_evidence(provider)}
        if claim in findings[provider]:
            yield row, findings[provider][claim]


def investigations(subject, offers=(), *, only_matches=False):
    """Join an eligible offer and a dated relationship on its reviewed capability."""
    from . import mundara_experience as x
    from .mundara_research_request import TWIN_PATHS

    available = {offer.archetype: offer for offer in offers}
    cards = []
    for (_, provider, customer, customer_slug, _, status, capability, question), fact in live_relationships(subject):
        provider_url = TECH + '/' + provider
        if provider == 'arm':
            provider_url = x.connected.ARM
        customer_url = TWIN_PATHS.get(customer_slug)
        customer_text = x._link(customer_url, customer) if customer_url else escape(customer)
        offer = available.get(capability)
        if only_matches and not offer:
            continue
        match = f'<p>Relevant researched offer: {escape(offer.name)}.</p>' if offer else ''
        cards.append(f'<article><h3>{escape(fact["title"])}</h3><p>{customer_text} · '
                     f'{x._link(provider_url, x.PLACES[provider_url].title)} · {escape(status)}</p>'
                     f'<p>{escape(fact["summary"])}</p>{match}<p>{escape(question)}</p>'
                     f'<small>{x._link(fact["url"], fact["publisher"])} · {escape(fact["date"])}</small></article>')
    if not cards:
        return ''
    return ('<section><h2>Commercial investigations</h2><p>Check existing scope and incumbent delivery '
            'before treating a relevant capability as a buying signal.</p>' + ''.join(cards) + '</section>')


def provider_path(key):
    if key in {'arm', 'ibm', 'sopra-steria'} or sources(key):
        return TECH + '/' + key
    return '/industries/technology/experience/enterprise?' + urlencode({'enterprise': key})


def dashboard():
    from . import mundara_experience as x
    from .mundara_suppliers import available
    from .mundara_twin_evidence import published_evidence

    foundation, _ = technology.load()
    inventory = [(row, published_evidence(row['key'])) for row in foundation['providers']]
    native = sum(bool(sources(row['key'])) or row['key'] in {'arm', 'ibm', 'sopra-steria'} for row, _ in inventory)
    researched = sum(any(s.startswith('r2-') for s in sources(row['key'])) for row, _ in inventory)
    current = {fact['id']: fact for _, facts in inventory for fact in facts if fact['id'].startswith('r2-')}
    supported = sum(any(fact['id'] in current for fact in facts) for _, facts in inventory)
    reviewed_ids = {row[0] for group in ROWS.values() for row in group}
    matters = sum(1 for _ in live_relationships())
    offers = sum(len(available(row['key'])) for row, _ in inventory)
    economy = published_evidence('uk-digital-sector')
    revisions = {fact['revision']: fact['retrieved'] for fact in (*current.values(), *economy)}
    reviewed_sources = {(record[1], record[6]) for record in DOCUMENTS.values()}
    overdue = sum((date.today() - date.fromisoformat(retrieved)).days > 90 for retrieved in revisions.values())
    result = (f'<h2 id="r2">UK Technology · R2</h2><p>80 retained provider entries. '
              f'{researched} with new research · {supported} with current R2 findings · '
              f'{native} native views · {offers} current researched offers · {matters} current relationships. '
              'R1 had three native Technology views and eight researched offers. '
              'These figures describe research coverage and do not establish canonical acceptance.</p>'
              f'<p>{len(reviewed_ids)} reviewed R2 findings in the release inventory · {len(current)} current provider '
              f'findings · {len(economy)} current industry findings · {len(reviewed_sources)} reviewed Source revisions · '
              f'{len(revisions)} represented today · {overdue} retrieved over 90 days ago. Source age is not contract status.</p>')
    categories = Counter(row['primary_group'] for row, _ in inventory)
    for category, count in categories.items():
        result += f'<details><summary>{escape(category)} · {count} entries</summary><ul>'
        for row, facts in inventory:
            if row['primary_group'] != category:
                continue
            latest = max((fact['retrieved'] for fact in facts), default='unknown')
            domains = ', '.join(sorted({fact['topic'] for fact in facts})) or 'none current'
            result += (f'<li>{x._link(provider_path(row["key"]), row["label"])} · {len(facts)} current findings · '
                       f'{escape(domains)} · latest retrieval {escape(latest)} '
                       f'· {escape(row["identity_status"])}<details><summary>Open research gaps</summary><ul>'
                + ''.join(f'<li>{escape(gap)}</li>' for gap in row['gaps']) + '</ul></details></li>')
        result += '</ul></details>'
    return result
