"""Read-only propositions. Only a personal selection ID crosses into My Profile."""
from dataclasses import dataclass
from html import escape as e

from . import offer_library
from .mundara_connections import SUPPLIERS
from .mundara_twin_evidence import published_evidence


@dataclass(frozen=True)
class Proposition:
    slug: str
    archetype: str
    name: str
    sources: tuple
    fit: str
    question: str
    signal: tuple = ()


PORTFOLIO = (
    Proposition('ibm', 'engineering-02', 'IBM Consulting · API integration with IBM MQ', ('sbi',),
                'Banking · Integration lead. Connect new customer journeys to core processing with API Connect and reliable messaging.',
                'Which interfaces and service levels must survive a platform migration?',
                ('lloyds', 'lloyds-q326-curve', 'The acquisition raises a question about linking card journeys to existing systems. A standalone platform could remove that need.')),
    Proposition('ibm', 'data-02', 'IBM Consulting · Regulated operations on AWS', ('aws',),
                'Energy and government · Operations director. Test whether agents on Bedrock can reduce manual hand-offs while retaining audit trails.',
                'Which decision must remain with a human, and what is the current exception rate?',
                ('national-grid', 'grid-h127-connections', 'New connections make hand-offs between engineering and operations worth checking. Establish whether any approval queue actually exists.')),
    Proposition('ibm', 'strategic-cybersecurity-resilience', 'IBM Quantum Safe Transformation Services on AWS', ('aws',),
                'Government and healthcare · CISO. Identify long-lived sensitive data and plan migration of vulnerable cryptography on AWS.',
                'Is there an approved migration deadline and an inventory owner?'),
    Proposition('sopra-steria', 'cloud-01', 'Sopra Steria · Cloud transformation', ('sa-delivery',),
                'Government · CIO. Plan workload moves with service continuity controls. Confirm the cloud provider for each programme.',
                'Which agencies share the landing zone and what is already contracted?',
                ('defra', 'defra-fy26-remit', 'The supplier reports a cloud award. Defra’s distributed delivery model makes agency boundaries relevant. Confirm scope before proposing any extension.')),
    Proposition('sopra-steria', 'managed-01', 'Sopra Steria · ServiceNow managed operations', ('sa-delivery',),
                'Public services · IT service owner. Consolidate support on a domain-separated ServiceNow platform.',
                'Which service desks are due for renewal and how must tenants be isolated?',
                ('bt', 'bt-business-ai-ops', 'An existing operations partner may already cover automation. Check overlap and exclusions before proposing a service desk change.')),
    Proposition('sopra-steria', 'managed-01', 'SSCL · Shared payroll and finance', ('psc','ss','clients'),
                'Government · Shared services director. Standardise repeatable payroll and finance activity through SSCL.',
                'Who owns exceptions and which procurement route can the department use?'),
    Proposition('sopra-steria', 'strategic-digital-transformation', 'Sopra Steria Financial Services · Remediation', ('sa-finance-services',),
                'Banking · Conduct risk lead. Explore consistent case handling with a remediation platform and human oversight.',
                'Which redress decisions require independent review and who holds regulatory responsibility?'),
    Proposition('sopra-steria', 'consulting-01', 'NHS SBS · Finance and purchase-to-pay', ('nhs','fa'),
                'Health · Finance director. Reduce manual reconciliation through shared processing. Validate local ledger compatibility.',
                'Which reconciliations consume the most staff time and who approves automation?'),
)


def available(slug):
    facts = {row['id'] for row in published_evidence(slug)}
    active = {row['id'] for row in offer_library.catalogue()['offers']
              if row['stage'] == 'deep' and row['status'] == 'active'}
    return {'research:'+slug+':'+item.archetype+':'+item.sources[0]: item for item in PORTFOLIO
            if item.slug == slug and 'tech-'+item.archetype in active
            and all('r1-'+key in facts for key in item.sources)}


def suggestions(mission):
    if mission:
        employer = mission.employer.strip().casefold()
        for slug, name in SUPPLIERS.items():
            if employer == name.casefold() or (slug == 'ibm' and employer == 'ibm consulting'):
                return available(slug)
    return {}


def detail(item, *, matched):
    from .mundara_research_request import TWIN_PATHS
    sources = {row['id']: row for row in published_evidence(item.slug)}
    if not all('r1-'+key in sources for key in item.sources):
        return ''
    records = [sources['r1-'+key] for key in item.sources]
    body = f'<p>{e(item.fit)}</p><p>{e(item.question)}</p>'
    if matched and item.signal:
        customer, identifier, reason = item.signal
        signal = next((r for r in published_evidence(customer) if r['id'] == identifier), None)
        if signal:
            body += (f'<p><strong>Investigate</strong> · <a href="{TWIN_PATHS[customer]}">{e(signal["title"])}</a>'
                     f' · {e(signal["date"])}</p><p>{e(reason)} No buyer intent or deal value established.</p>')
            records.append(signal)
    return body + '<details><summary>Evidence and scope</summary>' + ''.join(
        f'<p>{e(r["summary"])}</p><p><a href="{e(r["url"])}">{e(r["locator"])}</a> · {e(r["date"])}</p>'
        for r in records) + '</details>'


def perspective(slug, view):
    from . import mundara_experience as x
    from .mundara_twin_analysis import organisation_evidence
    rows = published_evidence(slug)
    titles = {'landscape': 'Group and UK business', 'inside': 'Delivery and accountability',
              'forces': 'Pressures and priorities', 'opportunities': 'Offers to investigate'}
    topics = {'landscape': ('landscape',), 'inside': ('inside','strategy'),
              'forces': ('strategy','people','finance','operations'), 'opportunities': ()}
    body = ''.join(organisation_evidence(slug, topic) for topic in topics[view])
    if view in ('landscape','opportunities'):
        offers = available(slug)
        body += ('<h2>Public propositions</h2><p>Buyer roles and outcomes are hypotheses. '
                 'Only a workspace approver can authorise an offer.</p>')
        body += ''.join(f'<article><h3>{e(item.name)}</h3>{detail(item, matched=True)}</article>'
                        for item in offers.values()) or '<p>No eligible offers.</p>'
        body += x._link('/mundara/profile?section=offers', 'Choose personal offers in My Profile')
    question = ('Can services grow profitably alongside software and infrastructure?' if slug == 'ibm'
                else 'Can repeatable platforms offset contract transitions and consulting constraints?')
    body += f'<p><a href="/mundara/workspace/research?enterprise={slug}&amp;perspective={view}">Submit a private research requirement</a></p>'
    return titles[view], body, x._desk(
        question, 'Test group priorities against UK delivery capacity and named contracts.',
        'Compare internal delivery, the incumbent and competing integrators on transition risk and cost.',
        'Look for renewal dates, customer confirmation and named decision owners.',
        'Which legal entity would contract and who accepts the operating risk?',
        x._sources([dict(row, title=row['source_title']) for row in rows]) or '<p>No current evidence.</p>')
