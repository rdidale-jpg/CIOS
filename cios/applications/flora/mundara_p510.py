"""P5.10 industry perimeter and role crosswalk; not an economic classification."""
from html import escape
from .mundara_views import ROOT

PROFILES = {'banking/pay-uk': ('Pay.UK', 'Payments and settlement infrastructure', 'pay-uk'),
 'banking/goldman-sachs': ('Goldman Sachs (UK operations)', 'Investment banking and advisory', 'goldman-sachs'),
 'banking/3i': ('3i Group', 'Private equity and private capital', '3i'),
 'banking/lowell': ('Lowell (UK customer service)', 'Debt purchasing and collection', 'lowell'),
 'banking/aviva': ('Aviva', 'Insurance and pensions', 'aviva'),
 'banking/schroders': ('Schroders (asset and wealth management)', 'Asset and wealth management', 'schroders'),
 'banking/lseg': ('London Stock Exchange Group', 'Markets and financial infrastructure', 'lseg'),
 'banking/experian': ('Experian (UK credit information)', 'Credit information and risk services', 'experian'),
 'banking/fca': ('Financial Conduct Authority', 'Regulation and oversight', 'fca'),
 'aviation/menzies': ('Menzies Aviation', 'Ground handling, cargo and fuel services', 'menzies'),
 'aviation/caa': ('Civil Aviation Authority', 'Regulation and oversight', 'caa'),
 'energy/national-gas': ('National Gas', 'Gas transmission', 'national-gas'),
 'energy/cadent': ('Cadent', 'Gas distribution', 'cadent'),
 'energy/united-utilities': ('United Utilities', 'Water and wastewater (adjacent utility)', 'united-utilities'),
 'energy/ofgem': ('Ofgem', 'Regulation and oversight', 'ofgem'),
 'central-government/met-office': ('Met Office', 'Trading funds and public service bodies', 'met-office'),
 'telecommunications/giffgaff': ('giffgaff', 'Virtual and retail network services', 'giffgaff'),
 'telecommunications/nexfibre': ('nexfibre', 'Wholesale and fixed networks', 'nexfibre')}
NEW_PROFILES = {ROOT+'/'+route: (name, ROOT+'/'+route.split('/')[0], group, direct)
                for route, (name, group, direct) in PROFILES.items()}

# Analytical roles, not official industrial codes, mutually exclusive company
# classifications, or permission to aggregate the corresponding measures.
# Each role maps to the existing directory groups (where present).
SCOPES = {
    'banking': (
        'Banking and wider financial services',
        'The banking overview describes the major-bank cohort. This wider financial-services ecosystem includes other financial businesses and enabling services; banking ratios do not describe them. Debt collection and credit bureaus are enabling activities, not automatically part of financial-services statistical totals.',
        (
            ('Core banking', (
                ('Deposit-taking banks', ('Banks',)), ('Mutuals and building societies', ('Building societies',)),
                ('Digital-first banks', ('Digital-first banks',)), ('Specialist lenders', ('Specialist lenders',)),
                ('Credit unions and other consumer-finance models', ()))),
            ('Wider financial services', (
                ('Investment banking and advisory', ('Investment banking and advisory',)),
                ('Private equity and private capital', ('Private equity and private capital',)),
                ('Asset and wealth management', ('Asset and wealth management',)),
                ('Insurance and pensions', ('Insurance and pensions',)),
                ('Markets and financial infrastructure', ('Markets and financial infrastructure',)),
                ('Reinsurance and insurance intermediaries', ()), ('Private credit and hedge funds', ()))),
            ('Enabling and oversight roles', (
                ('Payments and settlement infrastructure', ('Payments and settlement infrastructure',)),
                ('Credit information and risk services', ('Credit information and risk services',)),
                ('Debt purchasing and collection', ('Debt purchasing and collection',)),
                ('Regulation and oversight', ('Regulation and oversight',)),
                ('Brokerage, custody and independent servicing', ()))),
        )),
    'aviation': (
        'Commercial aviation ecosystem',
        'The overview figures concern global airlines, not airport, cargo, engineering or other aviation suppliers combined. UK airport activity is a separate measure.',
        (
            ('Core operations', (('Passenger airlines', ('Airlines',)), ('Airports and airport groups', ('Airports','Airport groups')),
                                 ('Air navigation services', ('Air navigation services',)), ('Dedicated freight airlines', ()))),
            ('Upstream and operational partners', (('Aircraft and engine services', ('Aircraft and engine services',)),
                ('Ground handling, cargo and fuel services', ('Ground handling, cargo and fuel services','Ground services')),
                ('Independent maintenance and repair', ()), ('Aircraft leasing and fleet finance', ()))),
            ('Oversight and enabling services', (('Regulation and oversight', ('Regulation and oversight',)),
                                                ('Travel distribution, catering and specialised airport services', ()))),
        )),
    'central-government': (
        'Central government delivery ecosystem',
        'Departmental spending limits are not all public expenditure. Departments, their agencies, independent bodies and trading funds have different reporting and delivery responsibilities. Local and devolved government remain separate.',
        (
            ('Policy and delivery', (('Ministerial and non-ministerial departments', ('Departments and policy owners',)),
                ('Delivery and assurance bodies', ('Delivery and assurance bodies',)))),
            ('Separate public service bodies', (('Trading funds and public service bodies', ('Trading funds and public service bodies',)),
                ('Independent regulators', ('Independent regulators',)))),
            ('Enabling services and wider public sector', (('Digital delivery and shared services', ('Digital delivery and shared services',)),
                ('Public corporations, devolved and local government interfaces', ()))),
        )),
    'energy': (
        'Energy and utilities ecosystem',
        'RIIO-3 is a Great Britain network price-control determination, not the whole energy sector or the water industry. Generation, networks, retail and water have different economics.',
        (
            ('Core energy', (('Production and generation', ('Energy production and networks','Energy production and supply')),
                ('Electricity transmission and distribution', ('Transmission and distribution networks',)),
                ('Gas transmission', ('Gas transmission',)), ('Gas distribution', ('Gas distribution',)),
                ('Retail supply and customer services', ('Supply and customer energy services',)))),
            ('Related infrastructure and services', (('Flexibility and energy services', ('Flexible power and energy services',)),
                ('Storage and flexibility asset operators', ()), ('Water and wastewater (adjacent utility)', ('Water and wastewater (adjacent utility)',)))),
            ('Enabling and oversight roles', (('System operation and planning', ('System operation and planning',)),
                ('Regulation and oversight', ('Regulation and oversight',)), ('Metering and network engineering suppliers', ()))),
        )),
    'telecommunications': (
        'Telecommunications ecosystem',
        'Full-fibre availability, take-up and connections refer to fixed full-fibre only. Mobile services, towers, wholesale networks, satellite and data centres are different scopes; partners and brands are not additive market totals.',
        (
            ('Core connectivity', (('Integrated fixed and mobile operators', ('Integrated network and services','Mobile and fixed networks')),
                ('Wholesale and fixed networks', ('Wholesale and fixed networks',)),
                ('Retail connectivity and virtual operators', ('Retail connectivity services','Virtual and retail network services')))),
            ('Related infrastructure', (('Shared wireless infrastructure', ('Shared wireless infrastructure',)),
                ('Supporting connectivity and data centres', ('Supporting connectivity and data centres',)),
                ('Satellite and specialised connectivity', ()))),
            ('Enabling and oversight roles', (('Network equipment, infrastructure delivery and distributors', ()),
                ('Spectrum, standards and regulatory oversight', ()))),
        )),
    'technology': (
        'Technology ecosystem',
        'The Digital Sector statistical definition overlaps telecommunications and includes activities outside these provider districts. Provider roles are not additive revenue or GVA populations.',
        (
            ('Core provider roles', (('Semiconductor intellectual property', ('Semiconductor intellectual property',)),)),
            ('Related and enabling roles', (('Technology distribution and channels', ()),
                ('Partner ecosystems, standards and assurance', ()))),
        )),
}


def scope_map(parent, groups, *, technology_districts=()):
    """Use rendered, Source-gated directory groups, never a count of the market."""
    key = parent.rsplit('/', 1)[-1]
    title, note, tiers = SCOPES[key]
    if key == 'technology':
        # Existing primary district taxonomy is authoritative; show its active
        # labels, without recasting provider membership or duplicating cards.
        tiers = (tiers[0], ('Retained provider districts', tuple((label, (label,)) for label in technology_districts)), tiers[1])
    chunks = []
    for tier, roles in tiers:
        if not roles:
            continue
        items = []
        for label, matches in roles:
            connected = any(groups.get(group) for group in matches)
            status = 'Connected evidence below' if connected else 'Coverage to investigate'
            items.append(f'<li>{escape(label)} · <small>{status}</small></li>')
        chunks.append(f'<h3>{escape(tier)}</h3><ul>{"".join(items)}</ul>')
    return (f'<section id="ecosystem-coverage" class="p52-coverage"><h2>{escape(title)}</h2>'
            f'<p>{escape(note)}</p><details><summary>Explore operating roles and coverage gaps</summary>'
            '<p>These analytical roles are not official industry classifications. Connected means at least one currently displayed example, not comprehensive coverage.</p>'
            + ''.join(chunks) + '</details></section>')
