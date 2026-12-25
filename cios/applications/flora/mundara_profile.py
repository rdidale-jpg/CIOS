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
    from .mundara_experience import PLACES, Place, connected, mundara_p53
    from .research_intelligence.technology import load
    result = {route: place for route, place in PLACES.items() if place.enterprise and route not in mundara_p53.PROFILES
              and (place.parent != connected.TECH or route == connected.ARM)}
    data, _ = load()
    for row in data['providers']:
        if row['label'].casefold() in {place.title.casefold() for place in result.values()}:
            continue
        route = '/industries/technology/providers?'+urlencode({'provider': row['key']})
        result[route] = Place(row['label'], 'warm-technology', connected.TECH, row['primary_group'], enterprise=True)
    return result


def offer_choices(headers):
    from . import offer_library, offers
    catalogue = {'library:'+row['id']: (row['name'], row['family'], False) for row in offer_library.catalogue()['offers']
                 if row['stage'] == 'deep' and row['status'] == 'active'}
    state = offers.snapshot(headers=headers)
    mission = resolve_commercial_mission(headers)
    employer_matches = bool(mission and state['selected'] and
                            state['selected']['organisation'].casefold() == mission.employer.casefold())
    catalogue.update({'workspace:'+row['id']: (row['content']['name'], 'Authorised workspace offers', employer_matches)
                      for row in state['offers'] if row['current'] and row['eligible']
                      and row['state'] == 'employer_approved'})
    from .mundara_suppliers import suggestions
    for key, offer in suggestions(mission).items():
        catalogue[key] = (offer.name, 'Researched propositions', False)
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
    }
    required = ' required' if key in {'display_name_preference', 'primary_country', 'work_profile'} else ''
    if key in options:
        control = f'<select name="{key}"{required}>{_options(options[key],value)}</select>'
    else:
        control = f'<input name="{key}" value="{e(value,quote=True)}" maxlength="300"{required}>'
    return f'<label>{LABELS[key]}{control}</label>'


def fields(headers, section, *, mission):
    from .security_store import cookie_token
    from .security_web import CSRF_COOKIE
    values = asdict(mission) if mission else {}
    if section == 'organisation' and not values.get('employer'):
        employer = resolve_employer_context(headers)
        if employer:
            values['employer'] = employer.organisation
    key = section or unfinished(mission) or 'about'
    if key not in SECTIONS:
        raise ValueError('Profile section unavailable')
    title, keys = SECTIONS[key]
    status = 'New profile' if mission is None else 'Continue your profile' if unfinished(mission) else 'Your saved profile'
    csrf = e(cookie_token(headers, CSRF_COOKIE) or '', quote=True)
    body = f'<p class="kicker">{status}</p><h2>{title}</h2>'
    if mission and key in mission.profile_sections:
        body += '<p>Showing your saved values. Edit any field and save to update this section.</p>'
    if key == 'display':
        body += '<p>Mundara will prioritise your selections. The wider economic world remains available.</p>'
    if key == 'organisation':
        choices_by_reference = organisations()
        body += '<p>Match an organisation or enter its name yourself. This is a personal declaration.</p>'
        place = choices_by_reference.get(values.get('organisation_reference'))
        if place:
            from urllib.parse import parse_qs, urlsplit
            from .mundara_r2 import provider_path, sources
            from .mundara_connections import SUPPLIERS
            from .mundara_experience import PLACES, _art
            route = e(values['organisation_reference'], quote=True)
            selected_provider = parse_qs(urlsplit(values['organisation_reference']).query).get('provider', [''])[0]
            if sources(selected_provider) or selected_provider in SUPPLIERS:
                route = e(provider_path(selected_provider), quote=True)
            description = place.detail if values['organisation_reference'].startswith('/industries/technology/providers?') else ''
            from .live.source_registry import enabled_sources
            sources = enabled_sources(place.title)
            provenance = ''.join(f'<li><a href="{e(str(source.url),quote=True)}">{e(source.source_name)}</a></li>'
                                 for source in sources[:3] if source.url.scheme == 'https')
            body += (f'<article class="profile-recognition">{_art(place.art)}<div>'
                     f'<h3>{e(place.title)}</h3><p>{e(description or PLACES[place.parent].title)}</p>'
                     f'<a href="{route}">Inspect the organisation and its sources</a>'
                     + (f'<ul aria-label="Registered sources">{provenance}</ul>' if provenance else '') + '</div></article>')
        elif values.get('employer'):
            body += '<p>No researched organisation has been linked. Your declaration is saved as personal context.</p>'
    if key == 'offers':
        body += '<p>Catalogue suggestions and personal propositions are separate from employer-approved offers.</p>'
    if key == 'organisation':
        choices = ''.join(f'<option value="{e(place.title,quote=True)}" data-reference="{e(ref,quote=True)}" data-sector="{e(place.detail if ref.startswith('/industries/technology/providers?') else 'Enterprise research',quote=True)}">'
                          for ref, place in choices_by_reference.items())
        inputs = (f'<label>Organisation<input name="employer" list="profile-organisations" '
                  f'value="{e(values.get("employer",""),quote=True)}" maxlength="300" autocomplete="off"></label>'
                  f'<datalist id="profile-organisations">{choices}</datalist>'
                  '<input name="organisation_reference" type="hidden" value="">'
                  '<p id="organisation-match" aria-live="polite">Choose a match or enter your own organisation.</p>')
    elif key == 'offers':
        inputs = _offers(headers, values)
    elif key == 'display':
        inputs = _display(values)
    else:
        inputs = ''.join(_field(field, values) for field in keys)
    if key == 'organisation' and values.get('employer'):
        inputs += '<label><input type="checkbox" name="confirm_employer" value="yes"> Confirm a changed employer and clear its saved offer selections</label>'
    return (body+f'<form class="profile-form" method="post" action="{PATH}/save">'
            f'<input type="hidden" name="csrf" value="{csrf}"><input type="hidden" name="section" value="{key}">'
            f'<input type="hidden" name="profile_version" value="{mission.version if mission else 0}">{inputs}'
            '<div class="profile-actions"><button name="intent" value="save">Save and continue</button>'
            '<button name="intent" value="later" formnovalidate>Finish later</button></div><p role="status"></p></form>'+SAVE_FORM
            + (SEARCH if key in {'offers','display','organisation'} else ''))


def save(headers, form):
    if 'section' not in form:
        _save_legacy(headers, form)
        return PATH
    section = form.get('section', [''])
    if len(section) != 1 or section[0] not in SECTIONS:
        raise ValueError('Profile section unavailable')
    key = section[0]
    _, fields = SECTIONS[key]
    structured = set(DISPLAY_CHOICES) if key == 'display' and form.get('display_choices') == ['1'] else set()
    expected = set(fields)-{'selected_offer_ids'}-structured
    singleton = expected | {'csrf', 'section', 'intent', 'profile_version'}
    if (not singleton <= set(form) or set(form)-singleton-{'selected_offer_ids', 'confirm_employer', 'display_choices'}-structured
            or any(len(form[k]) != 1 or len(form[k][0]) > 300 for k in singleton)
            or form['intent'][0] not in {'save','later'}):
        raise ValueError('Invalid profile preferences')
    mission = resolve_commercial_mission(headers)
    if form['profile_version'][0] != str(mission.version if mission else 0):
        raise ProfileConflict('Your profile changed. Reload before saving.')
    prior = asdict(mission) if mission else {}
    values = {k: form[k][0].strip() for k in expected}
    for field in structured:
        selected = form.get(field, [])
        available = {*DISPLAY_CHOICES[field](), *prior.get(field, ())}
        if len(selected) > 100 or len(set(selected)) != len(selected) or not set(selected) <= available:
            raise ValueError('Review the available preferences')
        values[field] = selected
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
        choices = organisations()
        if not ref:
            matches = [key for key, place in choices.items() if place.title.casefold() == values['employer'].casefold()]
            ref = matches[0] if len(matches) == 1 else ''
            values['organisation_reference'] = ref
        if ref:
            place = choices.get(ref)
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
  const organisation = document.querySelector('input[list=profile-organisations]');
  if (organisation) organisation.addEventListener('input', () => {
    const exact = [...document.querySelectorAll('#profile-organisations option')]
      .filter(option => option.value.toLowerCase() === organisation.value.trim().toLowerCase());
    document.getElementById('organisation-match').textContent = exact.length === 1
      ? exact[0].value + ' · ' + exact[0].dataset.sector
      : exact.length > 1 ? 'Several records use this name. It will be saved as a declaration.'
      : 'No exact match yet. You can continue with your own organisation name.';
  });
  for (const filter of document.querySelectorAll('[data-choice-filter]')) {
    filter.parentElement.hidden = false;
    const panel = filter.closest('.profile-filter');
    filter.addEventListener('input', () => {
      const query = filter.value.trim().toLowerCase();
      for (const label of panel.querySelectorAll('.profile-choices label')) {
        label.hidden = !label.querySelector('input').checked && !label.textContent.toLowerCase().includes(query);
      }
      for (const group of panel.querySelectorAll('details')) {
        group.hidden = Boolean(query) && !group.querySelector('label:not([hidden])');
        if (query && !group.hidden) group.open = true;
      }
    });
  }
})();</script>"""


def save_request(handler):
    """Keep transient contention distinct from stale forms and other failures."""
    import json
    import re
    import sqlite3
    from .security_store import AuthorityWriterBusy, SecurityStore
    from .security_web import one, page, read_form

    _, values = read_form(handler, 16384)
    browser_form = handler.headers.get('X-Mundara-Profile-Save') == '1'
    try:
        with SecurityStore().mutation(handler.headers, one(values, 'csrf')):
            destination = save(handler.headers, values)
    except (ValueError, PermissionError, OSError, sqlite3.Error) as exc:
        if isinstance(exc, AuthorityWriterBusy):
            code, status, message = 'writer_busy', 503, 'Another update is finishing. Your entries are still here. Try again.'
        elif isinstance(exc, ProfileConflict):
            code, status, message = 'stale_profile', 409, 'Your saved profile has changed. Review the latest profile before saving again.'
        elif isinstance(exc, ValueError):
            code, status, message = 'invalid_profile', 422, 'Check the section and confirm any employer change before saving.'
        elif isinstance(exc, PermissionError):
            code, status, message = 'access_denied', 403, 'Sign in again before saving your profile.'
        else:
            code, status, message = 'storage_unavailable', 503, 'The profile could not be confirmed. Review your saved profile before retrying.'
        request_id = handler.headers.get('X-Request-Id','')
        print(json.dumps({'event': 'mundara_profile_save', 'reason': code,
                          'request_id': request_id if re.fullmatch(r'[a-fA-F0-9-]{8,36}', request_id) else ''}),
              flush=True)
        if browser_form:
            handler._body(json.dumps({'reason': code, 'message': message}).encode(), 'application/json', status)
        else:
            handler._html(page('Profile update', f'<p>{e(message.replace(" Your entries are still here.", ""))}</p>'
                               '<p>Use your browser’s Back button to review your entries.</p>'
                               '<p><a href="/mundara/profile">Review saved profile</a></p>'), status=status)
        return
    if browser_form:
        handler._body(json.dumps({'destination': destination}).encode(), 'application/json', 200)
    else:
        handler._redirect(destination)


class ProfileConflict(ValueError):
    """A rendered profile version was superseded by a committed save."""


SAVE_FORM = """<script>(() => {
  const form = document.querySelector('.profile-form');
  if (!window.fetch || !window.SubmitEvent) return;
  let saving = false;
  const status = form.querySelector('[role=status]');
  try {
    const saved = sessionStorage.getItem('mundara-profile-saved');
    if (saved === location.pathname + location.search) {
      sessionStorage.removeItem('mundara-profile-saved');
      status.textContent = 'Profile changes saved.';
    }
  } catch (_) { /* Saving works without browser storage. */ }
  form.addEventListener('submit', async event => {
    event.preventDefault();
    if (saving) return;
    saving = true;
    const entries = new URLSearchParams(new FormData(form));
    entries.set('intent', event.submitter?.value || 'save');
    form.setAttribute('aria-busy','true');
    status.textContent = 'Saving your profile…';
    try {
      for (let attempt = 0; attempt < 2; attempt++) {
        const response = await fetch(form.action, {method: 'POST', body: entries,
          headers: {'X-Mundara-Profile-Save':'1'}});
        const result = await response.json();
        if (response.ok && result.destination) {
          status.textContent = 'Profile changes saved.';
          try { sessionStorage.setItem('mundara-profile-saved', result.destination); } catch (_) {}
          location.assign(result.destination);
          return;
        }
        if (result.reason === 'writer_busy' && attempt === 0) {
          status.textContent = 'Waiting for another update to finish…';
          await new Promise(resolve => setTimeout(resolve, 350));
          continue;
        }
        status.textContent = result.message || 'Review your saved profile before trying again.';
        return;
      }
    } catch {
      status.textContent = 'The save could not be confirmed. Your entries are still here. Review your saved profile before retrying.';
    } finally {
      saving = false;
      form.removeAttribute('aria-busy');
    }
  });
})();</script>"""


def _industry_choices():
    from .mundara_warm import _gallery_rows
    return tuple(row[1] for row in _gallery_rows())


def _enterprise_choices():
    from .mundara_experience import PLACES, mundara_p53
    return tuple(place.title for route, place in PLACES.items() if place.enterprise and route not in mundara_p53.PROFILES)


def _subindustry_choices():
    from .offer_library import catalogue
    return tuple(row['label'] for row in catalogue()['subindustries'])


DISPLAY_CHOICES = {
    'industries': _industry_choices, 'technology_subindustries': _subindustry_choices,
    'enterprises': _enterprise_choices, 'priority_accounts': _enterprise_choices,
}


def _choice(name, key, label, checked=False):
    return (f'<label><input type="checkbox" name="{e(name,quote=True)}" value="{e(key,quote=True)}"'
            f'{" checked" if checked else ""}> {e(label)}</label>')


def _find_choices(label):
    return f'<label hidden>{e(label)}<input type="search" data-choice-filter maxlength="120"></label>'


def _display(values):
    parts = ['<input type="hidden" name="display_choices" value="1">']
    for key in SECTIONS['display'][1]:
        if key not in DISPLAY_CHOICES:
            parts.append(_field(key, values))
            continue
        chosen = tuple(values.get(key, ()))
        options = dict.fromkeys((*chosen, *DISPLAY_CHOICES[key]()))
        rows = ''.join(_choice(key, item, item, item in chosen) for item in options)
        parts.append(f'<details><summary>{LABELS[key]} · {len(chosen)} selected</summary>'
                     f'<div class="profile-filter">{_find_choices("Find "+LABELS[key].lower())}'
                     f'<div class="profile-choices">{rows}</div></div></details>')
    return ''.join(parts)


def _offers(headers, values):
    from collections import defaultdict

    from .mundara_suppliers import suggestions, detail
    research = suggestions(resolve_commercial_mission(headers))
    proposed = []
    chosen = set(values.get('selected_offer_ids', ()))
    families = defaultdict(list)
    selected, employer = [], []
    has_employer_offers = False
    empty = '<p>No eligible employer-approved offers are available for this organisation.</p>'
    for key, (label, family, approved) in offer_choices(headers).items():
        if key.startswith('workspace:'):
            label += ' · Employer-approved in your workspace'
        row = _choice('selected_offer_ids', key, label, key in chosen)
        if key in research:
            row += detail(research[key], matched=key in chosen)
            if key not in chosen:
                proposed.append(row)
                continue
        has_employer_offers |= approved
        if key in chosen:
            selected.append(row)
        elif approved:
            employer.append(row)
        else:
            families[family].append(row)
    browse = ''.join(f'<details><summary>{e(family.capitalize())}</summary>{"".join(families[family])}</details>'
                     for family in sorted(families))
    if has_employer_offers and not employer:
        empty = '<p>All eligible organisation offers are already selected.</p>'
    proposals = ('<section><h3>Public research suggestions</h3><p>Choose what you sell. Only your preferences change.</p>'
                 + ''.join(proposed) + '</section>') if proposed else ''
    return (proposals + '<section><h3>Selected offers</h3>'+(''.join(selected) or '<p>No offers selected.</p>')+'</section>'
            '<section><h3>My organisation’s suggested offers</h3>'+(''.join(employer) or empty)+'</section>'
            '<details><summary>Browse other offers</summary><div class="profile-filter">'
            + _find_choices('Find an offer') + f'<div class="profile-choices">{browse}</div></div></details>'
            '<section><h3>Add a proposition</h3>'+_field('offer_portfolio', values)+'</section>')
