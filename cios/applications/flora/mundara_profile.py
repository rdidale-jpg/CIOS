"""Guided personal preferences over the existing audited profile owners."""
from dataclasses import asdict
from html import escape as e
from urllib.parse import urlencode

from .commercial_mission import (resolve_commercial_mission, resolve_employer_context,
                                save_commercial_mission, save_employer_context)

PATH = '/mundara/profile'
LANDINGS = {'growth': '/mundara/workspace/growth?view=home', 'news': '/', 'explore': '/mundara/uk'}
ROLES = ('Sales & account growth', 'Strategic pursuits', 'Bid management', 'Sales leadership')
SECTIONS = {
    'about': ('About me', ('display_name_preference', 'primary_country', 'job_title', 'work_profile')),
    'organisation': ('My organisation', ('employer', 'organisation_reference')),
    'offers': ('My offers', ('offer_portfolio', 'selected_offer_ids')),
    'display': ('Display preferences', ('industries', 'technology_subindustries', 'enterprises',
                   'priority_accounts', 'geography', 'interests', 'editorial_preferences')),
    'ambitions': ('My ambitions', ('commercial_objective', 'target_opportunity_value',
                   'commercial_horizon', 'account_focus', 'preferred_landing')),
}
LABELS = dict(display_name_preference='Name', primary_country='Primary country', job_title='Job title (optional)',
              work_profile='Commercial work profile', employer='Organisation name',
              organisation_reference='Recognised organisation', offer_portfolio='Personal propositions',
              industries='Industries', technology_subindustries='Sub-industries', enterprises='Enterprises',
              priority_accounts='Priority accounts', geography='Commercial geographies',
              interests='News and intelligence interests', editorial_preferences='Editorial preferences',
              commercial_objective='Commercial objectives', target_opportunity_value='Target opportunity value',
              commercial_horizon='Time horizon', account_focus='Primary commercial focus',
              preferred_landing='After sign-in')


def unfinished(mission):
    if mission and mission.profile_resume_section in SECTIONS and mission.profile_resume_section not in mission.profile_sections:
        return mission.profile_resume_section
    return next((key for key in SECTIONS if not mission or key not in mission.profile_sections), '')


def landing(headers):
    mission = resolve_commercial_mission(headers)
    section = unfinished(mission)
    if section:
        return PATH if not mission else PATH+'?'+urlencode({'section': section})
    return LANDINGS.get(mission.preferred_landing, LANDINGS['growth'])


def organisations():
    from .mundara_experience import PLACES
    return {route: place for route, place in PLACES.items() if place.enterprise}


def offer_choices(headers):
    from . import offer_library, offers
    catalogue = {'library:'+row['id']: (row['name'], 'Catalogue suggestion') for row in offer_library.catalogue()['offers']
                 if row['stage'] == 'deep' and row['status'] == 'active'}
    state = offers.snapshot(headers=headers)
    catalogue.update({'workspace:'+row['id']: (row['content']['name'], 'Employer-approved')
                      for row in state['offers'] if row['current'] and row['eligible']
                      and row['state'] == 'employer_approved'})
    return catalogue


def _options(choices, value):
    return ''.join(f'<option value="{e(key, quote=True)}"{" selected" if key == value else ""}>{e(label)}</option>'
                   for key, label in choices)


def _field(key, values):
    value = values.get(key, '')
    value = ', '.join(value) if isinstance(value, (tuple, list)) else value
    options = {
        'primary_country': (('', 'Choose a country'), ('United Kingdom', 'United Kingdom')),
        'work_profile': (('', 'Choose a work profile'), *((r, r) for r in ROLES)),
        'preferred_landing': (('growth', 'My Opportunities'), ('news', 'News'), ('explore', 'Explore')),
        'organisation_reference': (('', 'Manual declaration'), *((r, p.title) for r, p in organisations().items())),
    }
    required = ' required' if key in {'display_name_preference', 'primary_country', 'work_profile'} else ''
    if key in options:
        control = f'<select name="{key}"{required}>{_options(options[key],value)}</select>'
    else:
        control = f'<input name="{key}" value="{e(value,quote=True)}" maxlength="300"{required}>'
    return f'<label>{LABELS[key]}{control}</label>'


def fields(headers, section=None):
    from .security_store import cookie_token
    from .security_web import CSRF_COOKIE
    mission = resolve_commercial_mission(headers)
    values = asdict(mission) if mission else {}
    employer = resolve_employer_context(headers)
    if employer and not values.get('employer'):
        values['employer'] = employer.organisation
    key = section or unfinished(mission) or 'about'
    if key not in SECTIONS:
        raise ValueError('Profile section unavailable')
    title, keys = SECTIONS[key]
    status = 'New profile' if mission is None else 'Continue your profile' if unfinished(mission) else 'Your saved profile'
    csrf = e(cookie_token(headers, CSRF_COOKIE) or '', quote=True)
    body = f'<p class="kicker">{status}</p><h2>{title}</h2>'
    if key == 'display':
        body += '<p>Mundara will prioritise your selections. The wider economic world remains available.</p>'
    if key == 'organisation':
        body += '<p>Match an organisation or enter its name yourself. This is a personal declaration.</p>'
        place = organisations().get(values.get('organisation_reference'))
        if place:
            from .mundara_experience import PLACES, _art
            route = e(values['organisation_reference'], quote=True)
            body += (f'<article class="profile-recognition">{_art(place.art)}<div>'
                     f'<h3>{e(place.title)}</h3><p>{e(PLACES[place.parent].title)}</p>'
                     f'<a href="{route}">Inspect the organisation and its sources</a></div></article>')
        elif values.get('employer'):
            body += '<p>No researched organisation has been linked. Your declaration is saved as personal context.</p>'
    if key == 'offers':
        body += '<p>Catalogue suggestions and personal propositions are separate from employer-approved offers.</p>'
    inputs = ''.join(_field(field, values) for field in keys if field != 'selected_offer_ids')
    if key == 'organisation':
        inputs += ('<label id="profile-organisation-search" hidden>Find an organisation'
                   '<input type="search" data-profile-search="organisation_reference" maxlength="120"></label>'
                   '<p>Choose the exact organisation if several names are similar. '
                   'You can also declare an organisation that is missing.</p>')
    if key == 'offers':
        chosen = set(values.get('selected_offer_ids', ()))
        options = ''.join(f'<label><input type="checkbox" name="selected_offer_ids" value="{e(id,quote=True)}"'
                          f'{" checked" if id in chosen else ""}> {e(name)} <small>{e(origin)}</small></label>'
                          for id, (name, origin) in offer_choices(headers).items())
        inputs += f'<details open><summary>Choose offers</summary><label id="profile-offer-search" hidden>Find an offer<input type="search" data-profile-search="offers" maxlength="120"></label><div class="profile-choices">{options}</div></details>'
    if key == 'organisation' and values.get('employer'):
        inputs += '<label><input type="checkbox" name="confirm_employer" value="yes"> Confirm a changed employer and clear its saved offer selections</label>'
    return (body+f'<form class="profile-form" method="post" action="{PATH}/save">'
            f'<input type="hidden" name="csrf" value="{csrf}"><input type="hidden" name="section" value="{key}">'
            f'<input type="hidden" name="profile_version" value="{mission.version if mission else 0}">{inputs}'
            '<div class="profile-actions"><button name="intent" value="save">Save and continue</button>'
            '<button name="intent" value="later" formnovalidate>Finish later</button></div></form>'
            + (SEARCH if key in {'offers','organisation'} else ''))


def save(headers, form):
    if 'section' not in form:
        _save_legacy(headers, form)
        return PATH
    section = form.get('section', [''])
    if len(section) != 1 or section[0] not in SECTIONS:
        raise ValueError('Profile section unavailable')
    key = section[0]
    _, fields = SECTIONS[key]
    expected = set(fields)-{'selected_offer_ids'}
    singleton = expected | {'csrf', 'section', 'intent', 'profile_version'}
    if (not singleton <= set(form) or set(form)-singleton-{'selected_offer_ids', 'confirm_employer'}
            or any(len(form[k]) != 1 or len(form[k][0]) > 300 for k in singleton)
            or form['intent'][0] not in {'save','later'}):
        raise ValueError('Invalid profile preferences')
    mission = resolve_commercial_mission(headers)
    if form['profile_version'][0] != str(mission.version if mission else 0):
        raise ValueError('Your profile changed. Reload before saving.')
    prior = asdict(mission) if mission else {}
    values = {k: form[k][0].strip() for k in expected}
    completed = set(prior.get('profile_sections', ()))
    valid = True
    if key == 'about':
        if values['primary_country'] not in ('', 'United Kingdom') or values['work_profile'] not in ('', *ROLES):
            raise ValueError('Choose an available country and work profile')
        valid = all(values[f] for f in ('display_name_preference','primary_country','work_profile'))
        if values['work_profile']:
            values['executive_role'] = prior.get('executive_role') or values['work_profile']
    elif key == 'organisation':
        ref = values['organisation_reference']
        if ref:
            place = organisations().get(ref)
            if place is None:
                raise ValueError('Organisation unavailable')
            values['employer'] = place.title
        valid = bool(values['employer'])
        employer = resolve_employer_context(headers)
        old = employer.organisation if employer else prior.get('employer','')
        if valid and old and (old != values['employer'] or (prior.get('organisation_reference') and prior['organisation_reference'] != ref)):
            if form.get('confirm_employer') != ['yes']:
                raise ValueError('Confirm the employer change before saving')
            values.update(selected_offer_ids=(), offer_portfolio=(), offer_library_employer_id='')
            completed.discard('offers')
        if valid and ref and (not prior.get('organisation_reference') or old != values['employer']):
            from .offers import snapshot
            workspace = snapshot(headers=headers)
            selected = workspace['selected']
            if selected and selected['organisation'].casefold() == values['employer'].casefold():
                values['selected_offer_ids'] = ['workspace:'+offer['id'] for offer in workspace['offers']
                    if offer['state'] == 'employer_approved' and offer['current'] and offer['eligible']]
        if valid and (not employer or old != values['employer']):
            save_employer_context(headers, {'organisation': values['employer'],
                                            'version': employer.version+1 if employer else 1})
        if not valid:
            # A deferred empty field cannot erase the existing employer context.
            values.pop('employer')
            values.pop('organisation_reference')
    elif key == 'offers':
        selected = form.get('selected_offer_ids', [])
        if len(selected) > 100 or len(set(selected)) != len(selected) or not set(selected) <= offer_choices(headers).keys():
            raise ValueError('Review the available offers')
        values['selected_offer_ids'] = selected
    elif key == 'ambitions':
        if values['preferred_landing'] not in LANDINGS:
            raise ValueError('Choose a landing page')
        values['commercial_objective'] = values['commercial_objective'] or 'Explore commercial intelligence'
    if valid and form['intent'][0] == 'save':
        completed.add(key)
    elif not valid:
        if key != 'organisation':
            completed.discard(key)
        if form['intent'][0] == 'save':
            raise ValueError('Complete this section or choose Finish later')
    saved = save_commercial_mission(headers, {
        'executive_role': 'Commercial user', 'commercial_objective': 'Explore commercial intelligence',
        **prior, **values, 'profile_sections': [section for section in SECTIONS if section in completed],
        'profile_resume_section': key if form['intent'][0] == 'later' else '',
        'version': mission.version+1 if mission else 1,
    })
    if form['intent'][0] == 'later':
        return LANDINGS['growth']
    next_section = unfinished(saved)
    if not next_section and unfinished(mission):
        return LANDINGS.get(saved.preferred_landing, LANDINGS['growth'])
    return PATH+'?'+urlencode({'section': next_section or key})


LEGACY_FIELDS = (
    ('executive_role', 'Professional role'),
    ('organisation', 'Company'),
    ('offer_portfolio', 'Offers'),
    ('capabilities', 'Capabilities'),
    ('industries', 'Industries'),
    ('enterprises', 'Target enterprises'),
    ('geography', 'Geography'),
    ('interests', 'News and intelligence interests'),
)


def _save_legacy(headers, form):
    keys = {key for key, _ in LEGACY_FIELDS} | {'preferred_landing'}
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


def relevance(mission, *terms):
    """Rank existing eligible entries without filtering or changing permission scope."""
    context = ' '.join(str(term) for term in terms).casefold()
    preferences = (*mission.industries, *mission.technology_subindustries,
                   *mission.enterprises, *mission.priority_accounts, *mission.interests,
                   *mission.editorial_preferences, *mission.geography, *mission.offer_portfolio)
    return sum(1 for preference in {x.casefold() for x in preferences if len(x) > 2}
               if preference in context)


def growth_preferences(headers):
    from .mundara_experience import _link
    mission = resolve_commercial_mission(headers)
    reminder = '<p>'+_link(PATH, 'Finish setting up My Profile')+'</p>' if unfinished(mission) else ''
    if not mission:
        return reminder
    priorities = {
        ROLES[0]: ('shape', 'Review buying signals'),
        ROLES[1]: ('pursue', 'Review active pursuits'),
        ROLES[2]: ('close&focus=1', 'Reopen proposal-stage pursuits'),
        ROLES[3]: ('home', 'Review commercial performance'),
    }
    role = priorities.get(mission.work_profile)
    links = _link('/mundara/workspace/growth?view='+role[0],role[1]) if role else ''
    from .mundara_warm import GALLERY_TARGETS, _gallery_rows
    for key,title,*_ in _gallery_rows():
        if key in GALLERY_TARGETS and relevance(mission, title, GALLERY_TARGETS[key][2]):
            art, route, name, enterprise, note = GALLERY_TARGETS[key]
            links += _link(enterprise, name)
    return reminder+('<nav class="warm-tabs" aria-label="Your focus">'+links+'</nav>' if links else '')

SEARCH = """<script>(() => {
  const input = document.querySelector('[data-profile-search]');
  const filterOffers = input.dataset.profileSearch === 'offers';
  const select = filterOffers ? null : document.querySelector('select[name=organisation_reference]');
  const choices = filterOffers ? document.querySelectorAll('.profile-choices label') : select.options;
  input.parentElement.hidden = false;
  input.addEventListener('input', () => {
    const q = input.value.toLowerCase().trim();
    for (const choice of choices) {
      choice.hidden = (filterOffers || Boolean(choice.value)) &&
        !(filterOffers ? choice.querySelector('input').checked : choice.selected) &&
        !choice.textContent.toLowerCase().includes(q);
    }
  });
})();</script>"""
