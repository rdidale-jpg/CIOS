"""Growth preferences presented through the existing mission and employer owners."""
from dataclasses import asdict
from html import escape
from urllib.parse import urlencode

from .commercial_mission import (resolve_commercial_mission, resolve_employer_context,
                                save_commercial_mission, save_employer_context)

PATH = '/mundara/profile'
LANDINGS = {'growth': '/mundara/workspace/growth?view=home', 'news': '/', 'explore': '/mundara/uk'}
FIELDS = (
    ('executive_role', 'Professional role'),
    ('organisation', 'Company'),
    ('offer_portfolio', 'Offers'),
    ('capabilities', 'Capabilities'),
    ('industries', 'Industries'),
    ('enterprises', 'Target enterprises'),
    ('geography', 'Geography'),
    ('interests', 'News and intelligence interests'),
)


def landing(headers):
    mission = resolve_commercial_mission(headers)
    if mission is None:
        return PATH
    return LANDINGS.get(mission.preferred_landing, LANDINGS['growth'])


def focus_links(headers):
    """Order public Twin links using declared interests without granting scope."""
    from .access import require_resource_scope
    from .mundara_connections import ARM, BT, DEFRA
    from .mundara_experience import GRID
    from .research_intelligence.registry import enterprise_reference
    from .security import require_verified_human

    mission = resolve_commercial_mission(headers)
    if mission is None:
        return ''
    actor = require_verified_human(headers)
    pairs = (
        ('Banking', 'Lloyds', '/mundara/uk/banking/lloyds', 'lloyds'),
        ('Aviation', 'easyJet', '/mundara/uk/aviation/easyjet', 'easyjet'),
        ('Central Government', 'Defra', DEFRA, 'defra'),
        ('Technology', 'Arm', ARM, 'arm'),
        ('Telecommunications', 'BT', BT, 'bt'),
        ('Energy & Utilities', 'National Grid', GRID, 'national-grid'),
    )
    preferred = {value.casefold() for value in (*mission.industries, *mission.enterprises)}
    matches = [pair for pair in pairs if preferred.intersection((pair[0].casefold(), pair[1].casefold()))]
    if not matches:
        return ''
    items = []
    for industry, name, route, slug in matches:
        commercial = ''
        subject = enterprise_reference(slug)
        if subject is not None:
            try:
                require_resource_scope(headers, 'commercial_context.view', subject.id, actor.workspace, require_acl=False)
                url = '/mundara/workspace/growth?' + urlencode({'view': 'discover', 'industry': industry})
                commercial = f' · <a href="{escape(url, quote=True)}">Investigate in Growth</a>'
            except PermissionError:
                pass
        items.append(f'<li><a href="{escape(route, quote=True)}">{escape(name)}</a> · {escape(industry)}{commercial}</li>')
    return '<section aria-labelledby="profile-focus"><h2 id="profile-focus">Your focus</h2><ul>'+''.join(items)+'</ul></section>'


def fields(headers):
    from .security_store import cookie_token
    from .security_web import form, CSRF_COOKIE
    mission = resolve_commercial_mission(headers)
    employer = resolve_employer_context(headers)
    values = asdict(mission) if mission else {}
    if employer:
        values.update(organisation=employer.organisation, capabilities=employer.capabilities)
    essentials, optional = [], []
    for name, label in FIELDS:
        value = values.get(name, '')
        if isinstance(value, (tuple, list)):
            value = ', '.join(value)
        required = ' required' if name in {'executive_role', 'organisation'} else ''
        group = essentials if required else optional
        group.append(f'<label>{label}<input name="{name}" value="{escape(value, quote=True)}" maxlength="300"{required}></label>')
    options = ''.join(f'<option value="{key}"{" selected" if key == values.get("preferred_landing") else ""}>{label}</option>'
                      for key, label in (('growth','My Opportunities'), ('news','News'), ('explore','Explore')))
    essentials.append(f'<label>Start on<select name="preferred_landing">{options}</select></label>')
    details = '<details><summary>Offers, targets and reading interests</summary><p>Separate entries with commas.</p>'+''.join(optional)+'</details>'
    return '<h2>Set up your Growth profile</h2>'+form(
        PATH+'/save', cookie_token(headers, CSRF_COOKIE), ''.join(essentials)+details, 'Save preferences')+focus_links(headers)


def save(headers, form):
    keys = {key for key, _ in FIELDS} | {'preferred_landing'}
    if set(form) != keys | {'csrf'} or any(len(form[k]) != 1 or len(form[k][0]) > 300 for k in keys):
        raise ValueError('Invalid profile preferences')
    data = {k: form[k][0].strip() for k in keys}
    if not data['executive_role'] or not data['organisation'] or data['preferred_landing'] not in LANDINGS:
        raise ValueError('Complete your role, company and landing page')
    employer = resolve_employer_context(headers)
    company = {k: data.pop(k) for k in ('organisation', 'capabilities')}
    save_employer_context(headers, {**(asdict(employer) if employer else {}), **company,
                                    'version': employer.version+1 if employer else 1})
    mission = resolve_commercial_mission(headers)
    prior = asdict(mission) if mission else {'commercial_objective': 'Explore commercial intelligence'}
    save_commercial_mission(headers, {**prior, **data, 'employer': company['organisation'],
                                      'version': mission.version+1 if mission else 1})
