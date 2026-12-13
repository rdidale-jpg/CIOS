"""Growth preferences presented through the existing mission and employer owners."""
from dataclasses import asdict
from html import escape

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


def fields(headers):
    from .security_store import cookie_token
    from .security_web import form, CSRF_COOKIE
    mission = resolve_commercial_mission(headers)
    employer = resolve_employer_context(headers)
    values = asdict(mission) if mission else {}
    if employer:
        values.update(organisation=employer.organisation, capabilities=employer.capabilities)
    inputs = []
    for name, label in FIELDS:
        value = values.get(name, '')
        if isinstance(value, (tuple, list)):
            value = ', '.join(value)
        required = ' required' if name in {'executive_role', 'organisation'} else ''
        inputs.append(f'<label>{label}<input name="{name}" value="{escape(value, quote=True)}" maxlength="300"{required}></label>')
    options = ''.join(f'<option value="{key}"{" selected" if key == values.get("preferred_landing") else ""}>{label}</option>'
                      for key, label in (('growth','My Opportunities'), ('news','News'), ('explore','Explore')))
    inputs.append(f'<label>After sign-in<select name="preferred_landing">{options}</select></label>')
    return '<h2>Set up your Growth profile</h2><p>Separate multiple interests or targets with commas.</p>'+form(
        PATH+'/save', cookie_token(headers, CSRF_COOKIE), ''.join(inputs), 'Save preferences')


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
