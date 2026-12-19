"""UK Technology research batches projected through Flora's existing Source owner."""

from collections import Counter, defaultdict
from datetime import date
from functools import cache
from html import escape
from urllib.parse import urlencode

from . import mundara_r2_breadth, mundara_r2_customers, mundara_r2_economics, mundara_r2_platforms, mundara_r2_services
from . import mundara_r22
from .research_intelligence import technology

BATCHES = (mundara_r2_services, mundara_r2_platforms, mundara_r2_customers, mundara_r2_breadth, mundara_r2_economics, mundara_r22)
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
            findings[provider] = {entry['id']: entry for entry in published_evidence(provider, include_r2=True)}
        if claim in findings[provider]:
            yield row, findings[provider][claim]


def investigations(subject, offers=(), *, only_matches=False):
    """Join an eligible offer and a dated relationship on its reviewed capability."""
    from . import mundara_experience as x

    from .mundara_assurance import match as supported
    offers = tuple(offers)
    cards = []
    for role, fact in live_relationships(subject):
        _, provider, customer, customer_slug, _, status, _, question = role
        provider_url = provider_path(provider)
        customer_text = _customer_link(customer_slug, customer)
        options = [offer for offer in offers if supported(role, offer)]
        if only_matches and not options:
            continue
        match = ('<p>Capability references · ' + ', '.join(escape(offer.name) for offer in options) + '.</p>') if options else ''
        cards.append(f'<article><h3>{escape(fact["title"])}</h3><p>{customer_text} · '
                     f'{x._link(provider_url, x.PLACES[provider_url].title)} · {escape(status)}</p>'
                     f'<p>{escape(fact["summary"])}</p>{match}<p>{escape(question)}</p>'
                     f'<small>{x._link(fact["url"], fact["publisher"])} · {escape(fact["date"])}</small></article>')
    if not cards:
        return ''
    return ('<section><h2>Commercial investigations</h2><p>Check existing scope and incumbent delivery '
            'before treating a relevant capability as a buying signal.</p>' + ''.join(cards) + '</section>')



def industry_opportunities(*, public=False):
    from . import mundara_experience as x

    groups = defaultdict(list)
    directory = providers()
    for relationship, fact in live_relationships():
        _, supplier, customer, customer_slug, _, status, _, question = relationship
        district = directory[supplier]['primary_group']
        path = provider_path(supplier)
        link = x._link(path if public else path + '?view=opportunities', directory[supplier]['label'])
        groups[district].append(f'<li>{link} · {_customer_link(customer_slug, customer)} · {escape(status)} '
                                f'<p>{escape(question)} {x._link(fact["url"], fact["publisher"])}</p></li>')
    intro = ('<p>Supplier and customer disclosures identify work to investigate. '
             'An existing delivery relationship may limit the scope for another supplier.</p>')
    if not groups:
        return '<section><h2>Technology programme investigations</h2><p>No current evidence is available.</p></section>'
    items = ''.join(f'<details><summary>{escape(district)} · {len(records)} documented roles</summary>'
                    '<ul>' + ''.join(records) + '</ul></details>' for district, records in sorted(groups.items()))
    return '<section><h2>Technology programme investigations</h2>' + intro + items + '</section>'


def _customer_link(slug, label):
    from .mundara_experience import _link
    from .mundara_research_request import TWIN_PATHS

    path = TWIN_PATHS.get(slug)
    if not path and slug in providers():
        path = provider_path(slug)
    return _link(path, label) if path else escape(label)


def provider_path(key):
    if key == 'bt':
        return '/mundara/uk/telecommunications/bt'
    if key in {'arm', 'ibm', 'sopra-steria'} or sources(key):
        return TECH + '/' + key
    return '/industries/technology/experience/enterprise?' + urlencode({'enterprise': key})



def uncovered_topics(rows):
    domains = {row['topic'] for row in rows}
    probes = (
        ('reported economics', {'finance'}),
        ('leadership accountability', {'people'}),
        ('delivery model', {'inside', 'operations'}),
        ('products or capabilities', {'technology'}),
        ('customer or partner evidence', {'partners'}),
        ('competitive or market evidence', {'market'}),
        ('strategy and change', {'strategy', 'timeline'}),
    )
    return [label for label, scope in probes if not scope & domains]


def dashboard():
    from . import mundara_experience as x
    from .mundara_suppliers import available
    from .mundara_twin_evidence import published_evidence

    foundation, _ = technology.load()
    inventory = [(row, published_evidence(row['key'], include_r2=True)) for row in foundation['providers']]
    native = sum(bool(sources(row['key'])) or row['key'] in {'arm', 'ibm', 'sopra-steria'} for row, _ in inventory)
    researched = sum(any(s.startswith('r2-') for s in sources(row['key'])) for row, _ in inventory)
    current = {fact['id']: fact for _, facts in inventory for fact in facts if fact['id'].startswith('r2-')}
    supported = sum(any(fact['id'] in current for fact in facts) for _, facts in inventory)
    reviewed_ids = {row[0] for group in ROWS.values() for row in group}
    relationship_roles = [row for row, _ in live_relationships()]
    organisation_pairs = {(row[1], row[3] or row[2].casefold()) for row in relationship_roles}
    offers = sum(len(available(row['key'])) for row, _ in inventory)
    economy = published_evidence('uk-digital-sector', include_r2=True)
    revisions = {fact['revision']: fact['retrieved'] for fact in (*current.values(), *economy)}
    reviewed_sources = {(record[1], record[6]) for record in DOCUMENTS.values()}
    overdue = sum((date.today() - date.fromisoformat(retrieved)).days > 90 for retrieved in revisions.values())
    result = (f'<h2 id="r2">UK Technology · R2</h2><p>80 retained provider entries. '
              f'{researched} with new research · {supported} with current R2 findings · '
              f'{native} native views · {offers} current researched offers · {len(relationship_roles)} current relationship roles across {len(organisation_pairs)} supplier–customer pairs. '
              'R1 had three native Technology views and eight researched offers. '
              'A supplier–customer pair can cover several programmes, and one programme can involve several suppliers. '
              'These figures describe research coverage and do not establish canonical acceptance.</p>'
              f'<p>{len(reviewed_ids)} reviewed R2 findings in the release inventory · {len(current)} current provider '
              f'findings · {len(economy)} current industry findings · {len(reviewed_sources)} reviewed Source revisions · '
              f'{len(revisions)} represented today · {overdue} retrieved over 90 days ago. Source age is not contract status.</p>')
    cohorts = (
        ('Technology services', {row['key'] for row, _ in inventory if row['primary_group'] == 'Technology services'}),
        ('Strategic platforms and infrastructure', set(mundara_r2_platforms.ORGANISATION_SOURCES) & providers().keys()),
    )
    priority = set().union(*(keys for _, keys in cohorts))
    cohorts += (('Wider provider estate', set(providers()) - priority),)
    result += '<ul>'
    for label, keys in cohorts:
        cohort = [facts for row, facts in inventory if row['key'] in keys]
        topics = [{fact['topic'] for fact in facts} for facts in cohort]
        result += (f'<li>{escape(label)} · {len(keys)} provider entries · '
                   f'{sum(bool(facts) for facts in cohort)} with current findings · '
                   f'{sum("finance" in domains for domains in topics)} with reported economics · '
                   f'{sum("partners" in domains for domains in topics)} with partner or customer evidence</li>')
    depth = sum(len({fact['topic'] for fact in facts}) >= 4 for row, facts in inventory if row['key'] in priority)
    union = set(current) | {fact['id'] for fact in economy}
    result += (f'</ul><p>{depth} of {len(priority)} priority providers with at least four topics. '
               f'{len(union)} distinct current findings across providers and industry after shared claims are counted once.</p>')
    categories = Counter(row['primary_group'] for row, _ in inventory)
    for category, count in categories.items():
        result += f'<details><summary>{escape(category)} · {count} entries</summary><ul>'
        for row, facts in inventory:
            if row['primary_group'] != category:
                continue
            latest = max((fact['retrieved'] for fact in facts), default='unknown')
            domains = ', '.join(sorted({fact['topic'] for fact in facts})) or 'none current'
            missing = uncovered_topics(facts)
            result += (f'<li>{x._link(provider_path(row["key"]), row["label"])} · {len(facts)} current findings · '
                       f'{escape(domains)} · latest retrieval {escape(latest)} '
                       f'· {escape(row["identity_status"])}<details><summary>Open research gaps</summary><ul>'
                + ''.join(f'<li>{escape(gap)}</li>' for gap in row['gaps'])
                + (f'<li>No current finding for {escape(", ".join(missing))}.</li>' if missing else '')
                + '</ul></details></li>')
        result += '</ul></details>'
    return result + retained_programmes(foundation)


# A retained candidate can inform more than one operational role, or remain
# evidence-only. These keys identify only existing research records.
RETAINED_PROGRAMMES = {
    'programme-67-1': ('bt-servicenow',),
    'programme-67-2': ('dojo-equinix', 'dojo-aws', 'dojo-google', 'dojo-oracle'),
    'programme-67-3': ('r2-deloitte-rolls-royce',),
    'programme-67-4': (),
    'programme-67-5': ('lloyds-microsoft', 'lloyds-google'),
    'programme-67-6': ('r2-platform-oracle-lloyds-programme',),
    'programme-67-7': ('sainsburys-microsoft',),
    'programme-67-8': ('r2-platform-sap-centrica-programme',),
    'programme-67-9': ('r2-accenture-boe-rtgs',),
    'programme-67-10': ('r2-platform-salesforce-heathrow-programme',),
    'programme-67-11': ('r2-breadth-quantexa-hsbc',),
    'programme-67-12': ('r2-breadth-quantexa-standard-chartered',),
    'programme-67-13': ('r2-capgemini-bentley',),
    'programme-202-1': ('easyjet-contact',),
    'programme-202-2': ('r2-tcs-aviva',),
    'programme-202-3': ('r2-infosys-bp',),
    'programme-202-4': ('r2-equal-experts-hmrc',),
    'programme-202-5': ('dwp-hpe',),
    'programme-202-6': ('ccs-dell',),
    'programme-213-1': ('r2-platform-snowflake-aviva-programme',),
    'programme-213-2': ('r2-platform-databricks-rolls-royce-programme',),
    'programme-213-3': ('r2-breadth-crowdstrike-berkeley',),
    'programme-213-4': ('r2-breadth-rubrik-harbour',),
    'programme-213-5': ('r2-breadth-rubrik-manchester',),
    'programme-213-6': ('r2-breadth-rubrik-scotland',),
    'programme-213-7': ('r2-platform-nvidia-imperial-research',),
    'programme-213-8': (),
    'programme-222-1': ('natwest-openai',),
    'programme-222-2': ('barclays-anthropic',),
    'programme-222-3': ('r2-tcs-anthropic',),
    'programme-222-4': ('r2-tcs-anthropic',),
    'programme-222-5': ('dsit-deepmind',),
    'nhs-sbs-oracle': ('nhs-sbs-oracle',),
    'quantum-collaboration': ('r2-breadth-quantinuum-rolls-royce', 'r2-breadth-riverlane-rolls-royce'),
}

RETAINED_GAPS = {
    'programme-67-4': 'Supplier case retained as a Computacenter finding. Genesys has no provider identity in the original directory.',
    'programme-213-8': 'Fujitsu names several customers without assigning programme, scope or dates to each. No individual relationship inferred.',
}


def retained_programmes(foundation):
    active = {record[0] for record, _ in live_relationships()}
    result = []
    for candidate in foundation['relationships']:
        key = candidate['key']
        current = active.intersection(RETAINED_PROGRAMMES[key])
        status = ('Current R2 research evidence' if current else
                  RETAINED_GAPS.get(key, 'Current R2 evidence unavailable; retained candidate status applies.'))
        if current and key == 'programme-222-4':
            status += '. Diligenta use was planned within the same TCS alliance; it is not a separate award.'
        result.append('<li>' + escape(candidate['customer'] + ' · ' + candidate['participants'])
                      + ' · ' + escape(status) + '</li>')
    return ('<details><summary>34 retained programme candidates</summary>'
            '<p>Programme reconciliation preserves each candidate and separates coverage from canonical acceptance.</p>'
            '<ul>' + ''.join(result) + '</ul></details>')
