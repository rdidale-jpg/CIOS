"""P5.9 scoped exploration crosswalk; never canonical identity or market share."""
from urllib.parse import urlsplit
from .mundara_views import ROOT

# Name, operating role, direct public source projection, exact Growth IDs.
# Parent/subsidiary and operating brand perimeters are intentionally distinct.
PROFILES = {
    "banking/monzo": ("Monzo Bank Holding Group", "Digital-first banks", "monzo", ()),
    "banking/starling": ("Starling Group", "Digital-first banks", "starling", ()),
    "banking/coventry": ("Coventry Building Society", "Mutuals", "coventry", ()),
    "banking/atom": ("Atom Holdco Group", "Digital-first banks", "atom", ()),
    "banking/metro-bank": ("Metro Bank Holdings", "Banks", "metro-bank", ()),
    "banking/aldermore": ("Aldermore Group", "Specialist lenders", "aldermore", ()),
    "central-government/dwp": ("Department for Work and Pensions", "Departments and policy owners", "dwp", ()),
    "central-government/home-office": ("Home Office", "Departments and policy owners", "home-office", ()),
    "central-government/ministry-of-defence": ("Ministry of Defence", "Departments and policy owners", "ministry-of-defence", ()),
    "central-government/ministry-of-justice": ("Ministry of Justice", "Departments and policy owners", "ministry-of-justice", ("moj-digital",)),
    "central-government/dhsc": ("Department of Health and Social Care", "Departments and policy owners", "dhsc", ("odf5-dhsc-health",)),
    "central-government/cabinet-office": ("Cabinet Office", "Departments and policy owners", "cabinet-office", ()),
    "central-government/department-for-education": ("Department for Education", "Departments and policy owners", "department-for-education", ()),
    "central-government/desnz": ("Department for Energy Security and Net Zero", "Departments and policy owners", "desnz", ()),
    "central-government/hm-treasury": ("HM Treasury", "Departments and policy owners", "hm-treasury", ()),
    "central-government/mhclg": ("Ministry of Housing, Communities and Local Government", "Departments and policy owners", "mhclg", ()),
    "central-government/dvla": ("Driver and Vehicle Licensing Agency", "Delivery and assurance bodies", "dvla", ()),
    "central-government/environment-agency": ("Environment Agency", "Delivery and assurance bodies", "environment-agency", ()),
    "central-government/rural-payments-agency": ("Rural Payments Agency", "Delivery and assurance bodies", "rural-payments-agency", ("rpa", "defra-rpa-controls")),
    "central-government/companies-house": ("Companies House", "Delivery and assurance bodies", "companies-house", ()),
    "aviation/nats": ("NATS", "Air navigation services", "", ("nats",)),
    "aviation/london-stansted": ("London Stansted Airport", "Airports", "", ("stansted-skylinks",)),
    "aviation/london-luton": ("London Luton Airport", "Airports", "", ("odf5-luton",)),
    "aviation/ryanair": ("Ryanair Holdings", "Airlines", "ryanair", ()),
    "aviation/virgin-atlantic": ("Virgin Atlantic", "Airlines", "virgin-atlantic", ()),
    "aviation/gatwick": ("London Gatwick", "Airports", "gatwick", ()),
    "aviation/mag": ("Manchester Airports Group", "Airport groups", "mag", ()),
    "energy/sse": ("SSE", "Energy production and networks", "sse", ()),
    "energy/edf-energy": ("EDF Energy (UK activities)", "Energy production and supply", "edf-energy", ()),
    "energy/octopus-energy": ("Octopus Energy Group", "Supply and customer energy services", "octopus-energy", ()),
    "energy/eon-next": ("E.ON Next", "Supply and customer energy services", "eon-next", ()),
    "energy/neso": ("National Energy System Operator", "System operation and planning", "neso", ()),
    "energy/scottish-power-transmission": ("Scottish Power Transmission", "Transmission and distribution networks", "scottish-power-transmission", ()),
    "telecommunications/cellnex-uk": ("Cellnex UK", "Shared wireless infrastructure", "cellnex-uk", ()),
    "telecommunications/pxc": ("PXC (BT Group operating brand)", "Wholesale and fixed networks", "pxc", ()),
    "telecommunications/talktalk": ("TalkTalk (retail service brand)", "Retail connectivity services", "talktalk", ()),
}

NEW_PROFILES = {ROOT+'/'+key: (name, ROOT+'/'+key.split('/')[0], group, direct, growth)
                for key,(name,group,direct,growth) in PROFILES.items()}

# Only named, bounded programme IDs previously admitted by the public Growth owner.
# No procurement/award projection or inferred current buying activity.
GROWTH_IDS = frozenset(identifier for _,_,_,identifiers in PROFILES.values() for identifier in identifiers) | {'odf5-tsb-integration'}

def growth_rows(identifiers, published):
    if not identifiers:
        return []
    from .mundara_growth_evidence import RELEASE_REVISIONS
    from .research_intelligence.source_lifecycle import current_revisions
    current = current_revisions(published=RELEASE_REVISIONS)
    result = []
    for identifier in identifiers:
        record = published.get(identifier)
        if identifier not in GROWTH_IDS or record is None or record.kind != 'programme':
            continue
        if {digest for url,digest in current if url == record.source_url} != {record.original_sha256}:
            continue
        origin = urlsplit(record.source_url)
        result.append({'id': 'p59-growth-'+identifier, 'topic': 'operations',
            'title': record.title, 'summary': record.summary,
            'perimeter': record.organisation+' · '+record.stage,
            'period': record.reporting_period or ('Publication '+record.published),
            'date': record.published, 'retrieved': (record.retrieved_at or '2026-12-12T03:12:00Z')[:10],
            'url': origin.scheme+'://'+origin.netloc+'/', 'publisher': record.organisation,
            'source_title': record.source_title, 'locator': record.locator,
            'revision': record.original_sha256, 'original_url': record.source_url, 'metrics': []})
    return result

# Old research-candidate labels are replaced by their routed scoped profile
# label, whether or not it is currently eligible. A missing route appears once.
REPLACED_CANDIDATES = frozenset((
    'Monzo','Starling','Coventry Building Society','NATS','Gatwick','Manchester Airports Group',
    'Ryanair','Virgin Atlantic','Ministry of Defence','Ministry of Justice','Department for Education',
    'HM Treasury','NESO','Octopus Energy','SSE','EDF Energy','Cellnex UK',
))
