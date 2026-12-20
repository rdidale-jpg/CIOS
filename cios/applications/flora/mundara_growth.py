"""Private Mundara Growth views over the existing Offers and Pipeline owners."""
from datetime import date
from html import escape as e
from urllib.parse import parse_qs, urlencode, urlsplit

from . import mundara_assurance as assurance
from . import mundara_experience as x, offers, sales_pipeline, seller_development
from .access import require_capability
from .buying_trigger_views import permitted_targets
from .mundara_warm import _workspace
from .offer_library_views import onboarding
from .offers_views import catalogue, company, editor, field, form, hidden, reviews
from .research_intelligence import buying_evidence as research
from .security import require_verified_human
from .seller_development_views import body as development_body


PATH = '/mundara/workspace/growth'
VIEWS = {
    'home': 'My Opportunities', 'foresight': 'Foresight', 'shape': 'Shape', 'pursue': 'Pursue', 'close': 'Close',
    'setup': 'Company and offer setup', 'offers': 'My offers', 'editor': 'Shape an offer',
    'discover': 'Discover', 'shortlists': 'Reviewed shortlists',
    'development': 'Develop opportunity', 'review': 'Offer reviews', 'evidence': 'Research evidence',
}
SELECTORS = {
    'evidence': {'record'}, 'close': {'scope'}, 'setup': {'search'}, 'editor': {'offer', 'parent', 'template'},
    'foresight': {'enterprise', 'lens'}, 'shape': {'signal'},
    'discover': {'mode', 'selected', 'cutoff', 'assessment', 'industry', 'signal', 'strength'},
    'shortlists': {'shortlist'}, 'development': {'candidate'},
}
CLOSED = frozenset({'Won', 'Lost'})
PHASES = {
    'shape': ('Convert signals into opportunities', ('Buying signals to investigate', 'Potential opportunities', 'My shaping')),
    'pursue': ('Develop customer opportunities', ('Developing opportunities', 'My pursuits', 'Pipeline value')),
    'close': ('Turn decisions into business', ('Tender submissions', 'Closing forecast', 'Business won')),
}
INDUSTRY_KEYS = {'Banking': 'banking', 'Aviation': 'aviation', 'Central Government': 'central-government',
                 'Technology': 'technology', 'Telecommunications': 'telecommunications', 'Energy & Utilities': 'energy'}
PHASE_STAGES = {'shape': {'Discovered', 'Researching'}, 'pursue': {'Validating', 'Qualified', 'Pursuit'},
                'close': {'Proposal', 'Negotiation', 'Won', 'Lost'}}
STYLE = """
<style>
.growth .phase-deck,.growth .phase-metrics{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px}
.growth .origination-deck{grid-template-columns:repeat(2,minmax(0,1fr));margin-bottom:14px}
.growth .growth-hero{display:grid;grid-template-columns:minmax(0,3fr) minmax(0,2fr);align-items:center;gap:14px;margin-block:12px;background:#edf0e1;padding:12px;border-radius:7px}
.growth .growth-hero img{width:100%;height:auto;max-height:180px;object-fit:cover;border-radius:6px}
@media(max-width:600px){.growth .origination-deck,.growth .growth-hero{grid-template-columns:1fr}}
.growth .phase-card,.growth .phase-metric{display:block;background:#fffdf6;border:1px solid var(--line);border-radius:7px;overflow:hidden;text-decoration:none}
.growth .phase-card img{width:100%;height:clamp(145px,15.5vw,225px);object-fit:cover;display:block}
.growth .origination-deck h2{font:32px/1.1 Georgia,serif}.growth .home-filters{margin:8px 0 14px}.growth .home-heading{margin:0}.growth .origin-total strong{font:30px/1 Georgia,serif;margin-right:6px}
.growth .phase-copy,.growth .phase-metric{padding:12px}
.growth .phase-copy .phase-lead{display:block;margin:10px 0}.growth .phase-lead a{text-decoration:none}
.growth .phase-copy .phase-lead strong{font:32px/1.15 Georgia,serif;margin-right:7px;color:var(--ink)}
.growth .phase-copy .phase-secondary{display:flex;flex-wrap:wrap;gap:7px;margin:10px 0}
.growth .phase-copy .phase-secondary a{font-size:12px}
.growth .phase-copy .phase-secondary a:last-child{padding-top:8px;border-top:1px solid var(--line);flex:1 0 100%}
.growth .phase-copy h2 a{text-decoration:none}
.growth .growth-filters{border:1px solid var(--line);background:#eef1e6;border-radius:5px;padding:10px}
.growth .growth-filters label{flex:2 1 165px}.growth .growth-filters label:first-of-type{flex-grow:3}
.growth .growth-filters select{max-width:none}.growth .phase-copy h2{margin:0 0 4px}
.growth .phase-metric strong{display:block;font:25px Georgia,serif}.growth .phase-metric[aria-current]{background:#dce7d4}
.growth .phase-attention{background:#ececdf;padding:12px;border-radius:6px;margin:14px 0}
.growth .phase-attention h2{margin:0 0 6px;font-size:20px}
.growth .phase-work{display:grid;grid-template-columns:minmax(0,2fr) minmax(230px,1fr);gap:14px}
.growth .phase-help{align-self:start;background:#ececdf;padding:14px;border-radius:6px}
@media(max-width:760px){.growth .phase-work{grid-template-columns:1fr}}
@media(max-width:600px){.growth .phase-deck{grid-template-columns:1fr}.growth .phase-metric{padding:8px}}
.growth .warm-panel>p{max-width:75ch}.growth .offer-grid,.growth .growth-board{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,205px),1fr));gap:12px}
.growth .offer-card,.growth .pair,.growth .growth-board section,.growth .growth-record{background:#fbf9f1;border:1px solid var(--line);border-radius:8px;padding:14px;min-width:0;overflow-wrap:anywhere}
.growth .pair,.growth .growth-record{margin-block:10px}.growth .growth-board .amount{display:block;font-size:2rem}
.growth form label{display:block;margin:8px 0}.growth select,.growth input:not([type=checkbox]),.growth textarea{background:#fffdf6;color:var(--ink);border:1px solid #a5b3a9;border-radius:5px;padding:8px;width:100%;max-width:32rem;font:inherit;display:block}
.growth textarea{min-height:4.5rem}.growth button{border:1px solid #244c3c;background:#244c3c;color:white;border-radius:5px;padding:8px 12px;font:inherit;cursor:pointer}
.growth form,.growth details,.growth fieldset{margin-block:12px}.growth fieldset{border:1px solid var(--line);min-width:0;max-width:40rem}
.growth .growth-sector-art img{max-height:130px;width:100%;object-fit:cover;border-radius:8px}
.growth .growth-filters {display:flex;flex-wrap:wrap;gap:12px;align-items:end}
.growth .growth-filters label {margin:0}.growth .growth-filters button {margin-bottom:1px}
.growth summary{cursor:pointer;font-weight:600}.growth .growth-limit{border-left:3px solid #b39054;padding-left:12px}
</style>
"""


def url(view='home', **selectors):
    return PATH + ('?' + urlencode({'view': view, **selectors}) if view != 'home' or selectors else '')


def _query(query):
    if any(not isinstance(values, list) or len(values) != 1 or not isinstance(values[0], str)
           or len(values[0]) > 120 or any(ord(c) < 32 or ord(c) == 127 for c in values[0])
           for values in query.values()):
        raise ValueError('Unsupported Growth selector')
    flat = {key: values[0] for key, values in query.items()}
    view = flat.pop('view', 'home')
    if view not in VIEWS or set(flat) - (SELECTORS.get(view, set()) | {'industry', 'offer_filter'} | ({'focus'} if view in PHASES else set())):
        raise ValueError('Unsupported Growth selector')
    return view, flat


def _link(view, title, **selectors):
    return x._link(url(view, **selectors), title)


def _may_edit(headers):
    try:
        require_capability(headers, 'commercial_context.edit')
        return True
    except PermissionError:
        return False


def post_destination(action, destination, referer):
    """Keep successful existing owner actions in the native workspace."""
    try:
        if urlsplit(referer or '').path != PATH:
            return destination
        target = urlsplit(destination)
        suffix = action.removeprefix(offers.BASE)
        routes = {
            '/onboard-company': ('/start', 'setup'), '/onboard-preferences': ('/start', 'setup'),
            '/onboard-adopt': ('', 'shape'), '/profile': ('/company', 'setup'),
            '/bind': ('/company', 'setup'), '/select': ('', 'setup'),
            '/revoke': ('/company', 'setup'), '/save': ('/edit', 'editor'),
            '/shortlist-save': ('/shortlists', 'shortlists'),
            '/development-create': ('/development', 'development'),
            '/development-save': ('/development', 'development'),
            '/development-reassess': ('/development', 'development'),
        }
        route = routes.get(suffix)
        if target.scheme or target.netloc or target.fragment or target.path == '/flora/sales/pipeline':
            return destination
        if suffix == '/transition':
            route = {'/review': ('/review','review'), '': ('','shape'),
                     '/edit':('/edit','editor')}.get(target.path.removeprefix(offers.BASE))
        if not route or target.path != offers.BASE+route[0]:
            return destination
        view, selectors = _query({'view':[route[1]], **parse_qs(target.query, strict_parsing=True, max_num_fields=5)})
        prior = parse_qs(urlsplit(referer).query, strict_parsing=True, max_num_fields=12)
        retained = {key: value for key, value in prior.items() if key in {'industry', 'offer_filter'}}
        _, retained = _query({'view': [view], **retained})
        return url(view, **{**retained, **selectors})
    except ValueError:
        return destination


def _money(rows):
    totals = sales_pipeline.totals(rows)
    labelled = [f'{amount} {label}' for label, amount in totals['amounts'].items()]
    return ' / '.join(labelled) or 'No supported amount', f'{totals["unknown"]} open records unvalued'


def _market_rows(sector, active=False, *, inventory=None):
    stages = (assurance.TENDER,) if active else assurance.SIGNALS
    rows = assurance.market() if inventory is None else inventory
    return assurance.select(rows, stages, sector)


def _market_list(sector, active=False, mission=None, *, inventory=None):
    rows = _market_rows(sector, active, inventory=inventory)
    if mission:
        from .mundara_profile import relevance
        rows.sort(key=lambda row: -relevance(mission, row.industry, row.title))
    from .mundara_commercial import url as public_url
    archive = x._link(public_url('buying', sector), 'Check buyer notices and earlier dates')
    return (''.join(assurance.card(row) for row in rows) or '<p>No qualifying records in this selection.</p>') + archive


def _phase_data(headers, personal, industry, development, inventory=None):
    inventory = assurance.market() if inventory is None else inventory

    sector = INDUSTRY_KEYS.get(industry, '')
    market = _market_rows(sector, inventory=inventory)
    active = _market_rows(sector, active=True, inventory=inventory)
    potential = assurance.select(inventory, (assurance.POTENTIAL,), sector)
    shaping = [row for row in personal if row['stage'] in PHASE_STAGES['shape']]
    pursuing = [row for row in personal if row['stage'] in PHASE_STAGES['pursue']]
    closing = [row for row in personal if row['stage'] in {'Proposal', 'Negotiation'}]
    won = [row for row in personal if row['stage'] == 'Won']
    return {
        'shape': ((len(market), 'Buyer engagement, participation and early questions'), (len(potential), 'Buyer scope with plausible external work'),
                  (len(shaping), 'My early-stage records')),
        'pursue': ((len(development), 'Private development records'), (len(pursuing), 'My qualified and working records'),
                   _money([row for row in personal if row['stage'] not in CLOSED])),
        'close': ((len(active), 'Published deadline ahead. Check amendments.'), _money(closing),
                  (len(won), 'Recorded personal wins')),
    }


def _dashboard(data, selectors, inventory):
    from .mundara_foresight import portfolio_size

    sector = INDUSTRY_KEYS.get(selectors.get('industry', ''), '')
    signal_count = len(assurance.select(inventory, (*assurance.SIGNALS, assurance.POTENTIAL, assurance.TENDER), sector))
    cards = []
    for key, art, description, total, unit in (
        ('foresight', 'growth-foresight', 'Imagine the future enterprise and prepare a conversation.',
         portfolio_size(), 'scoped research hypotheses'),
        ('discover', 'growth-discover', 'Find early signals and test addressable demand.', signal_count,
         'retained buyer signals and tenders'),
    ):
        cards.append(
            f'<article class="phase-card"><a href="{e(url(key, **selectors), quote=True)}" aria-label="Open {VIEWS[key]}">'
            + x._art(art) + f'</a><div class="phase-copy"><h2>{_link(key, VIEWS[key], **selectors)}</h2>'
            + f'<p>{description}</p><p class="origin-total"><strong>{total}</strong> {unit}</p>'
            + _link(key, 'Explore ' + VIEWS[key] + ' →', **selectors)
            + (' · ' + _link('foresight', 'Quantum use cases →', lens='quantum', **selectors) if key == 'foresight' else '')
            + '</div></article>'
        )
    for phase, (purpose, labels) in PHASES.items():
        lead_index = 1 if phase == 'shape' else 0
        lead_label = labels[lead_index]
        lead_amount = data[phase][lead_index][0]
        lead_url = e(url(phase, focus=str(lead_index), **selectors), quote=True)
        lead = f'<a href="{lead_url}"><strong>{e(str(lead_amount))}</strong> {e(lead_label)}</a>'
        secondary = ''.join(x._link(url(phase, focus=str(i), **selectors), f'{amount} · {label}')
                            for i, (label, (amount, _)) in enumerate(zip(labels, data[phase])) if i != lead_index)
        stage_url = url(phase, **selectors)
        cards.append(f'<article class="phase-card"><a href="{e(stage_url, quote=True)}" aria-label="Open {phase.title()}">'
                     + x._art('growth-' + phase) + f'</a><div class="phase-copy"><h2>{x._link(stage_url, phase.title())}</h2>'
                     + f'<p><strong>{e(purpose)}</strong></p><div class="phase-lead">{lead}</div>'
                     + '<div class="phase-secondary">' + secondary + '</div>'
                     + x._link(stage_url, f'Open {phase.title()} →') + '</div></article>')
    return ('<div class="phase-deck origination-deck">' + ''.join(cards[:2]) + '</div>'
            + '<div class="phase-deck">' + ''.join(cards[2:]) + '</div>')


def _phase_header(view, metrics, rows, selectors, selected):
    links = ''.join(
        f'<a class="phase-metric" href="{e(url(view, focus=str(i), **selectors), quote=True)}"'
        + (' aria-current="true"' if selected == str(i) else '') + '>'
        + f'<span>{e(label)}</span><strong>{e(str(value))}</strong><small>{e(note)}</small></a>'
        for i, (label, (value, note)) in enumerate(zip(PHASES[view][1], metrics))
    )
    working = [row for row in rows if row['stage'] not in CLOSED and
               (not row.get('next_action') or not row.get('evidence_reviewed'))]
    attention = ''.join('<li>' + x._link('/mundara/pursuits/' + row['id'] + '/storyboard?view=tools', row['title'])
                        + (' · Review supporting evidence' if not row.get('evidence_reviewed') else ' · Agree the next action')
                        + '</li>' for row in working[:3])
    return ('<p>' + PHASES[view][0] + '</p><div class="phase-metrics">' + links + '</div>'
            '<section class="phase-attention"><h2>Needs your attention · up to three records</h2>'
            + (f'<ul>{attention}</ul>' if attention else '<p>No open records need these checks.</p>') + '</section>')


def _context(personal, rows, sector, selectors):
    """Use genuine links so a choice opens exactly one authorised object, without a write."""
    from .mundara_growth_capture import needs_reassessment
    private = []
    for row in personal:
        label = 'Personal entry · unverified' if not row['origin_id'] else 'Saved hypothesis'
        if needs_reassessment(row):
            label = 'Evidence changed · review required'
        private.append('<li>' + x._link('/mundara/pursuits/'+row['id']+'/storyboard?view=tools',
                       row['enterprise']+' · '+row['title']) + ' · '+e(row['stage'])+' · '+label+'</li>')
    options = assurance.select(rows, (assurance.POTENTIAL, assurance.TENDER), sector)
    public = ''.join('<li>'+x._link(item.link, item.scope+' · '+item.title)+' · '+e(item.disposition)+'</li>'
                     for item in options)
    return ('<section id="choose-opportunity"><h2>Choose an opportunity</h2>'
            f'<details><summary>My saved pursuits · {len(private)}</summary>'
            + ('<ul>'+''.join(private)+'</ul>' if private else '<p>No saved pursuits in this selection.</p>') + '</details>'
            f'<details><summary>Public opportunities and tenders · {len(options)}</summary>'
            + ('<ul>'+public+'</ul>' if public else '<p>No qualifying public opportunities. Review signals in Shape.</p>')
            + '</details><p>'+_link('shape', 'Investigate buying signals', focus='0', **selectors)
            + ' · '+_link('shape', 'Review research hypotheses', **selectors)+'</p></section>')


def _pipeline(rows):
    from .mundara_growth_capture import needs_reassessment
    if not rows:
        return '<p>No Pipeline records are visible in this workspace.</p>'
    lanes = ''.join(f'<section><h3>{e(stage)}</h3><span class="amount">{sum(row["stage"]==stage for row in rows)}</span></section>'
                    for stage in sales_pipeline.STAGES)
    totals = sales_pipeline.totals(rows)
    values = ''.join('<li>' + e(label) + ' · ' + e(amount) + '</li>' for label, amount in totals['amounts'].items())
    attention = [row for row in rows if row['stage'] not in CLOSED and
                 (not row['next_action'] or not row['evidence_reviewed'])]
    review = ''.join('<li>' + x._link('/flora/sales/' + row['id'], row['title']) + '</li>' for row in attention)
    summary = ('<section><h2>Needs your attention</h2>'
               + (f'<ul>{review}</ul>' if review else '<p>No open records need these checks.</p>')
               + '<h2>Open Pipeline values</h2>'
               + (f'<ul>{values}</ul>' if values else '<p>No supported amounts recorded.</p>')
               + f'<p>{totals["unknown"]} open records without a supported value</p></section>')
    cards = ''.join('<article class="growth-record"><h3>'+x._link('/flora/sales/'+row['id'], row['title'])+'</h3>'
                    '<p>'+e(row['enterprise'])+' · '+e(row['stage'])+'</p>'
                    + ('<p>Review required · supporting evidence changed.</p>' if needs_reassessment(row)
                       else '<p>Personal entry · unverified</p>' if not row['origin_id'] else '<p>Saved hypothesis</p>')
                    + '<p>'+e(row['next_action'] or 'No next action recorded')+'</p>'
                    '<div class="warm-links">'+x._link('/mundara/pursuits/'+row['id']+'/storyboard?view=tools','Tools')
                    + x._link('/flora/sales/'+row['id'],'Explore Pipeline record')+'</div></article>' for row in rows)
    return '<div class="growth-board">'+lanes+'</div>'+summary+cards


def _sources(assessment):
    evidence = assessment.get('buying_trigger')
    if evidence is None:
        refs = ''.join('<li><p>'+e(item['statement'])+'</p>'
                       +''.join('<p>'+x._link(ref['url'],ref['title'])+'</p>' for ref in item['source_refs'])
                       +'</li>' for item in assessment['evidence_lineage'])
        return ('<details><summary>Evidence, dates and limits</summary><ul>'+refs+'</ul>'
                '<p>Unknown: '+e('; '.join(assessment['unknowns']))+'</p></details>')
    timeline = ''.join(
        '<li><p>'+e(item['statement'])+'</p><p>'+e(item['publication_date'] or 'Publication date unknown')
        +' · '+e(item['freshness'])+'</p><p>'+x._link(item['source_url'],item['source_title'])
        +' · '+e(item['locator'])+'</p><p>'+e(item['interpretation_limit'])+'</p></li>'
        for item in evidence['timeline']
    )
    return ('<details><summary>Evidence, dates and limits</summary><p>'+e(evidence['research_completeness'])
            +'</p><ul>'+(timeline or '<li>No dated signal is available in the reviewed sources.</li>')+'</ul>'
            '<p>Unknown: '+e('; '.join(evidence['unknowns']))+'</p><p>Next evidence task: '
            +e(evidence['next_evidence_task'])+'</p></details>')


def _industry(row):
    if row.get('slug') == 'bt' or row.get('enterprise_slug') == 'bt':
        return 'Telecommunications'
    label = row['industry'].removeprefix('UK ')
    return 'Aviation' if label == 'Commercial Aviation' else label


def _signal_inventory(industry, *, records=None):
    sector = INDUSTRY_KEYS.get(industry, '')
    return assurance.select(assurance.market(records=records), (
        *assurance.SIGNALS, assurance.POTENTIAL, assurance.TENDER,
        assurance.DELIVERY, assurance.MONITOR,
    ), sector)


def _signal_checks(row, record):
    bound = bool(record and record.original_sha256 == row.revision and record.organisation == row.scope)
    source_watch = row.key == 'r4-rpa-service' or row.key in assurance.ie1.QUESTIONS
    retained = bool((bound or source_watch or row.key in assurance.R2_TWIN_QUESTIONS)
                    and row.scope and row.source and row.revision and row.locator)
    statuses = (*assurance.SIGNALS, assurance.POTENTIAL, assurance.TENDER)
    catalyst = retained and (source_watch or bound and row.disposition in statuses)
    host = urlsplit(record.source_url).hostname if bound else None
    route = bool(bound and row.key in assurance.DECISIONS
                 and row.disposition in {assurance.ENGAGE, assurance.PARTICIPATE, assurance.TENDER}
                 and host in {'www.find-tender.service.gov.uk', 'www.contractsfinder.service.gov.uk'})
    return (
        ('Named source or delivery body and retained reference', retained),
        ('Specific reported catalyst', bool(catalyst)),
        ('Published engagement route', route),
        ('Independently established funded, unallocated need', False),
    )


def _signal_intelligence(row, filters, record, checks, offer_name=''):
    from . import mundara_executive as executive, mundara_reinvention as reinvention
    from .mundara_twin_evidence import published_evidence
    from .research_intelligence.registry import enterprise_reference

    question = assurance.TWIN_QUESTIONS.get(row.key) or assurance.R2_TWIN_QUESTIONS.get(row.key) or assurance.ie1.QUESTIONS.get(row.key)
    subject = enterprise_reference(question[1]) if question else None
    affected = subject.name if subject else record.organisation if record else row.scope
    today = date.today()
    score = sum(value for _, value in checks)
    checklist = ''.join(f'<li>{e(label)} · <strong>{"Retained evidence" if value else "Unproven"}</strong></li>'
                        for label, value in checks)
    timing = [record.stage_label(today)] if record else ['No buyer date established']
    if not record and row.published:
        timing.insert(0, f'Source published {row.published}')
    if record and record.deadline:
        timing.append(f'{record.deadline_kind.capitalize()} {record.deadline}')
    if record and record.end_date:
        timing.append(f'Reported end date {record.end_date}')
    if record and record.buyer_context:
        timing.append(record.buyer_context)
    decision = assurance.DECISIONS.get(row.key)
    supports_residual = (record and decision and row.revision == record.original_sha256
                         and assurance.qualify(decision, record, today) == row.disposition
                         and row.disposition in (*assurance.SIGNALS, assurance.POTENTIAL, assurance.TENDER))
    residual = (decision.residual if supports_residual and decision.residual
                else 'No separate external work has been established.')
    allocation = ('The reviewed scope is already allocated.' if row.disposition == assurance.DELIVERY
                  else 'Confirm any incumbent scope and supplier allocation in the original notice.')
    offer = (f'{offer_name} is in the current evidence-matched selection. Confirm the buyer and scope before qualifying.'
             if offer_name else 'No specific offer is confirmed. Test the evidenced need against an eligible workspace offer.')
    context = ('<h3>Why this matters now</h3>' + f'<p>{e(row.reason)}</p>'
               if record and record.summary != row.reason else '')
    if row.key == 'r4-rpa-service':
        from .mundara_twin_analysis import organisation_evidence

        awarded = organisation_evidence('defra', 'partners', identifiers={assurance.ie1.RPA_AWARD_ID})
        if awarded:
            context += '<h3>Existing allocation to investigate around</h3>' + awarded
            allocation = 'The portal and land system support is allocated. Verify the workshare beyond that award.'
    enterprise = reinvention.SIGNALS.get(row.key)
    strategy = reinvention.discover(row.key, {fact['id'] for fact in published_evidence(enterprise)}) if enterprise else ''
    explanation = (
        context + strategy + executive.measures((('Affected organisation', affected),
                              ('Timing and buyer route', ' · '.join(timing)),
                              ('Funding', 'Funding for separate external work is unconfirmed. Seller contract value is unestablished.'),
                              ('Existing work and suppliers', allocation),
                              ('Potential remaining scope', residual),
                              ('Proposition fit', offer)))
        + '<h3>Next qualification question</h3>' + f'<p>{e(row.test)}</p>'
        + f'<details><summary>Signal strength · {score}/4 evidence checks</summary><ul>{checklist}</ul>'
          '<p>The checks measure retained evidence. Funding and win probability remain separate.</p></details>'
        + '<details><summary>Source, revision and supporting links</summary>' + assurance.card(row) + '</details>'
    )
    return (
        executive.brief(f'Signal intelligence · {row.disposition}', row.title,
                        record.summary if record else row.reason, explanation,
                        action=(url('shape', signal=row.key, **filters), 'Open private shaping'))
        + '<p>' + _link('discover', 'Back to signals and offer matching', **filters) + '</p>'
    )


def _radar(q, filters, state, headers):
    from .mundara_growth_evidence import published_records

    if q.get('industry') and q['industry'] not in INDUSTRY_KEYS:
        raise ValueError('Industry unavailable')
    records = published_records()
    inventory = _signal_inventory(q.get('industry', ''), records=records)
    offer_name = ''
    if offer := filters.get('offer_filter'):
        selected = next((row for row in state['offers'] if row['id'] == offer and row['eligible']), None)
        offer_name = selected['content']['name'] if selected else ''
        strategic = bool(selected and selected.get('template_source', {}).get('id') in research.OFFER_DIMENSIONS)
        matches = offers.discover('offer', offer, date.today().isoformat(), intelligence=True, headers=headers) if strategic else ()
        references = {
            (assessment['enterprise_name'], fact['source_url'])
            for assessment in matches if assessment.get('buying_trigger', {}).get('shortlist_eligible')
            for fact in assessment['buying_trigger'].get('timeline', ())
        }
        inventory = [row for row in inventory if row.key in records
                     and (row.scope, records[row.key].source_url) in references]
    checks = {row.key: _signal_checks(row, records.get(row.key)) for row in inventory}
    counts = {key: sum(value for _, value in rules) for key, rules in checks.items()}
    strength = q.get('strength', '')
    if strength not in {'', '0', '1', '2', '3', '4'}:
        raise ValueError('Unknown signal strength')
    if identifier := q.get('signal'):
        matches = [row for row in inventory if row.key == identifier]
        if len(matches) != 1:
            return '<h2>Signal unavailable</h2><p>See the radar for current evidence.</p>' + _link('discover', 'Back to signals', **filters)
        row, = matches
        return _signal_intelligence(row, filters, records.get(row.key), checks[row.key], offer_name)
    inventory.sort(key=lambda row: (-counts[row.key], row.title.casefold()))
    if strength:
        inventory = [row for row in inventory if counts[row.key] == int(strength)]
    industry_options = ''.join(
        f'<option{" selected" if q.get("industry") == name else ""} value="{e(name, quote=True)}">{e(name or "All industries")}</option>'
        for name in ('', *INDUSTRY_KEYS)
    )
    offer_options = ''.join(
        f'<option{" selected" if identifier == filters.get("offer_filter") else ""} value="{e(identifier, quote=True)}">{e(label)}</option>'
        for identifier, label in [('', 'All offers'), *((row['id'], row['content']['name'])
            for row in state['offers'] if row['current'] and row['eligible'])]
    )
    controls = (f'<form class="growth-filters" action="{PATH}" method="get">{hidden("view", "discover")}'
                f'<label>Buyer industry<select name="industry">{industry_options}</select></label>'
                f'<label>Available offer fit<select name="offer_filter">{offer_options}</select></label>'
                f'{hidden("strength", strength)}<button>Apply filters</button></form>')
    from .mundara_commercial import url as public_register_url

    controls += '<p>' + x._link(public_register_url('expiring', INDUSTRY_KEYS.get(q.get('industry'), '')),
                               'Review contract end dates') + '</p>'
    controls += '<nav class="warm-tabs" aria-label="Signal strength">' + ''.join(
        _link('discover', label, strength=value, **filters)
        for value, label in (('', 'All strengths'), ('3', '3 checks'), ('2', '2 checks'), ('1', '1 check'))
    ) + '</nav>'
    sections = []
    for label, statuses in (
        ('Open tender and potential opportunity', (assurance.TENDER, assurance.POTENTIAL)),
        ('Buyer planning and engagement', assurance.SIGNALS),
        ('Research watchlist', (assurance.MONITOR,)),
        ('Existing or allocated work', (assurance.DELIVERY,)),
    ):
        rows = assurance.select(inventory, statuses)
        if rows:
            cells = ''.join(
                f'<article class="offer-card"><p class="kicker">{e(row.scope)} · {counts[row.key]}/4</p>'
                f'<h3>{_link("discover", row.title, signal=row.key, **filters)}</h3>'
                f'<small>{e(row.disposition)}</small><p>{e(row.reason)}</p>'
                f'<p><strong>Next check</strong> {e(row.test)}</p></article>' for row in rows
            )
            sections.append(f'<details{"" if label == "Existing or allocated work" else " open"}>'
                            f'<summary>{label} · {len(rows)}</summary><div class="offer-grid">{cells}</div></details>')
    return ('<header class="growth-hero">' + x._art('growth-discover')
            + '<div><h2>Discover the next opportunity</h2><p>Find buyer evidence and test addressable demand.</p></div></header>'
            '<section class="growth-record"><h2>Signal radar</h2>' + controls
            + (''.join(sections) or '<p>No current signals in this selection.</p>') + '</section>')


def _discovery(state, q, headers, editable):
    choices = {r['id']: r for r in state['offers'] if r['current'] and r['eligible']}
    if not choices:
        return '<p>No eligible offer is available for matching.</p>'+_link('setup', 'Set up offers')
    mode = q.get('mode', 'offer')
    if mode not in {'offer', 'account'}:
        raise ValueError('Choose an offer or account to start')
    targets = permitted_targets(headers)
    industries = sorted({_industry(row) for row in targets.values()})
    industry = q.get('industry', '')
    if industry and industry not in industries:
        if industry in INDUSTRY_KEYS:
            return '<p>No authorised matching accounts in this industry.</p>'+_link('discover','Review other industries')
        raise ValueError('Industry unavailable')
    if mode == 'offer':
        labels = {identifier: r['content']['name'] for identifier, r in choices.items()}
    else:
        labels = {slug: row['name'] for slug, row in targets.items()}
    if not labels:
        return '<p>No eligible accounts are available in this workspace.</p>'+_link('discover', 'Find customers by offer')
    selected = q.get('selected') or next(iter(labels))
    if selected not in labels:
        raise PermissionError('Selection unavailable')
    cutoff = date.fromisoformat(q.get('cutoff', date.today().isoformat())).isoformat()
    options = ''.join(f'<option value="{e(key, quote=True)}"{" selected" if key==selected else ""}>{e(label)}</option>'
                      for key, label in labels.items())
    industry_options = ''.join(f'<option value="{e(value, quote=True)}"{" selected" if value==industry else ""}>{e(value or "All industries")}</option>'
                               for value in ['', *industries])
    controls = (f'<div class="warm-links">{_link("discover","By offer",mode="offer",industry=industry)} {_link("discover","By account",mode="account",industry=industry)}</div>'
                f'<form method="get" action="{PATH}">{hidden("view","discover")}{hidden("mode",mode)}'
                f'<label>{"Offer" if mode=="offer" else "Account"}<select name="selected">{options}</select></label>'
                f'<label>Industry<select name="industry">{industry_options}</select></label>'
                f'<label>Evidence cutoff<input type="date" name="cutoff" value="{cutoff}" required></label>'
                '<button type="submit">Discover customers</button></form>')
    strategic = {identifier for identifier,row in choices.items()
                 if row.get('template_source',{}).get('id') in research.OFFER_DIMENSIONS}
    if mode == 'offer':
        results = offers.discover(mode, selected, cutoff, intelligence=selected in strategic, headers=headers)
    else:
        results = offers.discover(mode, selected, cutoff, intelligence=True, headers=headers) if strategic else []
        if selected in offers.accounts():
            general = offers.discover(mode, selected, cutoff, headers=headers)
            present = {row['offer_id'] for row in results}
            results.extend(row for row in general if row['offer_id'] not in present)
    if industry:
        results = [r for r in results if _industry(targets[r['enterprise_slug']]) == industry]
    view_params = {'mode':mode, 'selected':selected, 'cutoff':cutoff, 'industry':industry}
    if assessment_id := q.get('assessment'):
        row = next((item for item in results if item['assessment_id'] == assessment_id), None)
        if row is None:
            raise PermissionError('Assessment unavailable')
        return ('<article class="growth-record"><h2>'+e(row['enterprise_name'])+' × '+e(choices[row['offer_id']]['content']['name'])
                +'</h2><p>'+e(row['why_account'])+'</p><p><strong>Why this offer</strong> '+e(row['why_offer'])
                +'</p><p><strong>First conversation</strong> '+e(row['entry_play'])
                +'</p><p><strong>Test next</strong> '+e(row['next_validation_action'])+'</p>'+_sources(row)
                +'</article>'+_link('discover','Return to matches',**view_params))
    cards = ''.join('<article class="growth-record"><p class="kicker">'+e(row.get('buying_trigger',{}).get('tier') or 'Offer-fit hypothesis')+'</p><h2>'
                    +e(row['enterprise_name'])+' × '+e(choices[row['offer_id']]['content']['name'])+'</h2><p>'+e(row['why_account'])
                    +'</p>'+_link('discover','Inspect offer fit',assessment=row['assessment_id'],**view_params)+'</article>'
                    for row in results)
    save = ''
    eligible = [r for r in results if r.get('buying_trigger',{}).get('shortlist_eligible')]
    if mode == 'offer' and editable and eligible:
        existing = next((r for r in offers.shortlist_snapshot(headers=headers)
                         if r['offer_id']==selected and r['source_cutoff']==cutoff), None)
        fields = {'offer_id':selected, 'offer_version':choices[selected]['version'],
                  'employer_version':state['selected']['version'], 'cutoff':cutoff,
                  'registry_digest':research.DATA_SHA256, 'expected_version':existing['version'] if existing else 0}
        checks = ''.join('<label><input type="checkbox" name="assessment_ids" value="'+e(r['assessment_id'], quote=True)+'"> '
                         +e(r['enterprise_name']+' · '+r['buying_trigger']['tier'])+'</label>' for r in eligible)
        form_body = (''.join(hidden(k,v) for k,v in fields.items()) + checks
                     + field('note', '', 'Private review note', area=True)
                     + '<label><input type="checkbox" name="confirmed" value="reviewed" required> I reviewed these as research candidates.</label>')
        save = '<details><summary>Save a reviewed shortlist</summary>'+form('/shortlist-save',form_body,'Save reviewed shortlist')+'</details>'
    return controls+('<p class="growth-limit">Matches suggest a conversation. Buying intent requires separate evidence.</p>'
                     + (cards or '<p>No eligible matches are visible.</p>') + save)


def _shortlists(records, q, editable):
    if selected := q.get('shortlist'):
        records = [r for r in records if r['id'] == selected]
        if not records:
            raise PermissionError('Shortlist unavailable')
    body = '<p>Reviewed research stays private. Start individual development from an eligible, current assessment.</p>'
    for row in records:
        body += ('<article class="growth-record"><h2>Reviewed shortlist</h2><p>'+e(row['source_cutoff'])+' · '
                 +('Inputs changed · reassess' if row['stale'] else 'Reviewed snapshot')+'</p><p>'+e(row['note'])+'</p>')
        for entry in row['entries']:
            body += '<h3>'+e(entry['enterprise_name'])+' · '+e(entry['tier'])+'</h3><p>'+e(entry['why'])+'</p>'
            if editable and not row['stale'] and entry['tier'] != 'Research only':
                fields = hidden('shortlist',row['id'])+hidden('version',row['version'])+hidden('assessment',entry['assessment_id'])+hidden('confirmed','yes')
                body += form('/development-create',fields,'Develop opportunity')
        body += _link('discover','Review current matches',mode='offer',selected=row['offer_id'],cutoff=row['source_cutoff'])+'</article>'
    return body if records else body+'<p>No reviewed shortlists are visible.</p>'+_link('discover','Find customers')


def _development(rows, editable):
    body = ''
    for r in rows:
        body += ('<article class="growth-record"><h2>'+e(r['enterprise'])+'</h2><p>'+e(r['offer_name'])+' · '
                 + e('Reassess evidence' if r['stale'] else r['state'])+'</p><p>'+e(r['next_action'])
                 +'</p>'+_link('development','Open development',candidate=r['id'])+'</article>')
    return body if rows else '<p>No individual opportunities have been developed yet.</p>'+_link('shortlists','Open reviewed shortlists')


def render(query, headers):
    require_verified_human(headers)
    view, q = _query(query)
    state = offers.snapshot(headers=headers)
    editable = _may_edit(headers)
    from .mundara_profile import growth_preferences, resolve_commercial_mission
    mission = resolve_commercial_mission(headers)
    company_name = state['selected']['organisation'] if state['selected'] else 'Your authorised workspace'
    assessor = state['selected'] and state['user_id'] in state['selected']['approvers']
    industry = q.get('industry', '')
    offer_filter = q.get('offer_filter', '')
    industries = ('Banking', 'Aviation', 'Central Government', 'Technology', 'Telecommunications', 'Energy & Utilities')
    if industry and industry not in industries and view != 'discover':
        raise ValueError('Industry unavailable')
    current_offers = {row['id']: row for row in state['offers'] if row['current']}
    if mission:
        preferred_offers = set(mission.selected_offer_ids)
        current_offers = dict(sorted(current_offers.items(), key=lambda pair: 'workspace:'+pair[0] not in preferred_offers))
    if offer_filter and offer_filter not in current_offers:
        raise PermissionError('Offer unavailable')
    available_filters = {key: q[key] for key in ('industry', 'offer_filter') if q.get(key)}
    nav = [(url(key, **available_filters), VIEWS[key], key==view) for key in ('home','foresight','discover','shape','pursue','close')]
    if assessor:
        nav.append((url('review'),VIEWS['review'],view=='review'))
    nav.append(('/mundara/growth','Public Growth research',False))
    title = VIEWS[view]
    focus = q.get('focus', '')
    if focus not in {'', '0', '1', '2'}:
        raise ValueError('Unknown metric')
    personal = []
    data = {}
    if view in {'home', *PHASES}:
        personal = sales_pipeline.list_opportunities(headers=headers, filters={'owner': state['user_id']})
        personal = [row for row in personal if not industry or _industry(row) == industry]
        development = seller_development.records(headers=headers) if state['selected'] else []
        if industry:
            targets = permitted_targets(headers)
            names = {entry['name'] for entry in targets.values() if _industry(entry) == industry}
            development = [row for row in development if row['enterprise'] in names]
        inventory = assurance.market()
        data = _phase_data(headers, personal, industry, development, inventory)
    if view == 'evidence':
        from .mundara_growth_capture import inspect
        main = inspect(q.get('record', ''), headers)
    elif view == 'close':
        scope = q.get('scope','personal')
        if scope not in {'personal','workspace'}:
            raise ValueError('Unknown Pipeline scope')
        filters = {'owner':state['user_id']} if scope == 'personal' else {}
        pipeline = sales_pipeline.list_opportunities(headers=headers,filters=filters)
        if industry:
            pipeline = [row for row in pipeline if _industry(row) == industry]
        title = 'Close' if scope == 'personal' else 'Workspace Pipeline'
        if focus == '1':
            pipeline = [row for row in pipeline if row['stage'] in {'Proposal', 'Negotiation'}]
        elif focus == '2':
            pipeline = [row for row in pipeline if row['stage'] == 'Won']
        main = '<nav class="warm-tabs" aria-label="Pipeline scope">'+x._link(url('close',scope='personal',**available_filters),'My Pipeline',scope=='personal')
        main += x._link(url('close',scope='workspace',**available_filters),'Visible workspace records',scope=='workspace')+'</nav>'
        main += ('<p>Shows records you own.</p>' if scope=='personal' else '<p>Shows records you are authorised to see in this workspace.</p>')
        if focus == '0':
            main = '<p>Public buyer notices across the selected industry. No personal forecast is inferred.</p>'
            sector = INDUSTRY_KEYS.get(industry, '')
            main += _market_list(sector, active=True, mission=mission, inventory=inventory)
        else:
            main += _pipeline(pipeline)
        main += '<p>'+x._link('/flora/sales/pipeline','Open protected Pipeline')+'</p>'
    elif view == 'setup' and editable:
        main = onboarding(state,q,headers)
        if state['employers'] or state['owner']:
            main += '<details><summary>Company and reviewer settings</summary>'+company(state,headers)+'</details>'
    elif view == 'home':
        main = growth_preferences(headers) + _dashboard(data, available_filters, inventory)
        main += _context(personal, inventory, INDUSTRY_KEYS.get(industry, ''), available_filters)
        if editable:
            main += '<p>' + x._link('/mundara/profile', 'My Profile') + '</p>'
    elif view in {'shape', 'pursue'}:
        from .mundara_growth_capture import intake_panel, panel
        sector = INDUSTRY_KEYS.get(industry, '')
        if view == 'shape' and focus == '0':
            main = _market_list(sector, mission=mission, inventory=inventory)
        elif view == 'shape' and focus == '1':
            potential = assurance.select(inventory, (assurance.POTENTIAL,), sector)
            main = ''.join(assurance.card(row) for row in potential) or (
                '<p>No supported potential opportunities. Check buyer signals or the research watchlist.</p>'
                + _link('shape', 'Review the watchlist', **available_filters))
        elif view == 'shape' and focus == '2':
            main = _pipeline([row for row in personal if row['stage'] in PHASE_STAGES['shape']])
        elif view == 'pursue' and focus == '0':
            main = _development(development, editable)
        elif view == 'pursue' and focus in {'1', '2'}:
            stages = PHASE_STAGES['pursue'] if focus == '1' else set(sales_pipeline.STAGES) - CLOSED
            main = _pipeline([row for row in personal if row['stage'] in stages])
        else:
            from .mundara_growth_capture import _available
            candidates = list(_available(headers, sector))
            main = '<h2>Research hypotheses · '+str(len(candidates))+'</h2>' + panel(headers, sector, rows=candidates)
            if view == 'shape':
                main += assurance.group(assurance.select(inventory, (assurance.MONITOR,), sector), 'Research watchlist')
            if view == 'shape' and not candidates:
                main += '<p>No supported discovery questions. Check early signals or submit a private referral.</p>'
            if view == 'pursue':
                main += _development(development, editable)
        if view == 'shape':
            selected = next((row for row in _signal_inventory(industry) if row.key == q.get('signal')), None) if q.get('signal') else None
            if q.get('signal'):
                main = ((assurance.card(selected) if selected else '<p>This signal is unavailable for shaping.</p>')
                        + main)
            if editable:
                main += intake_panel(headers)
            if selected and selected.key == 'r4-rpa-service':
                main += '<p>' + x._link('/mundara/workspace/research?enterprise=defra&perspective=forces',
                                       'Record a private Defra research question about RPA') + '</p>'
            elif selected and selected.key in assurance.ie1.QUESTIONS:
                enterprise = assurance.ie1.QUESTIONS[selected.key][1]
                research_url = '/mundara/workspace/research?' + urlencode(
                    {'enterprise': enterprise, 'perspective': 'forces'}
                )
                main += '<p>' + x._link(research_url, 'Record a private research question') + '</p>'
        if state['selected']:
            main += '<p>' + _link('discover', 'Match with an offer', **available_filters) + ' · ' + _link('shortlists', 'My shortlist') + '</p>'
    elif view == 'foresight':
        from .mundara_foresight import render as foresight

        main = foresight(headers, offers._actor(headers).workspace, q.get('enterprise', ''), available_filters, q.get('lens', 'blueprint'))
    elif view == 'discover':
        main = _radar(q, available_filters, state, headers)
        if not q.get('signal'):
            if not state['selected']:
                main += '<p>Select an authorised company to use private offer matching.</p>'
                if editable:
                    main += _link('setup', 'Set up company and offers')
            elif offer_filter and not current_offers[offer_filter]['eligible']:
                main += '<p>The selected offer is unavailable for matching.</p>' + _link('discover', 'Choose an eligible offer')
            else:
                if offer_filter and q.get('mode', 'offer') == 'offer':
                    q.setdefault('selected', offer_filter)
                main += '<h2>Match against a documented need</h2>' + _discovery(state,q,headers,editable)
    elif not state['selected']:
        main = '<p>Choose an authorised company to access Offers and customer development.</p>'
        main += _link('setup', 'Set up company and offers') if editable else ''
    elif view == 'shortlists':
        main = _shortlists(offers.shortlist_snapshot(headers=headers),q,editable)
    elif view == 'development':
        if candidate := q.get('candidate'):
            record = seller_development.records(candidate,headers=headers)
            if editable:
                title, main = development_body('/development', state, q, headers)
            else:
                main = _development([record],False)
                if record['pipeline_id']:
                    main += x._link('/flora/sales/'+record['pipeline_id'],'Open authorised Pipeline record')
            main += _sources(record['assessment_snapshot'])+_link('pursue','Return to Pursue')
        else:
            main = _development(seller_development.records(headers=headers),editable)
    elif view == 'review' and assessor and editable:
        main = reviews(state)
    elif view == 'editor' and editable:
        main = editor(state,q)
    elif view == 'offers' and editable:
        main = catalogue(state)
    else:
        raise PermissionError('Growth action unavailable')
    role = 'Workspace owner' if state['owner'] else 'Offer reviewer' if assessor else 'Seller' if editable else 'Read-only'
    def options(choices, selected):
        return ''.join(f'<option value="{e(value, quote=True)}"{" selected" if value == selected else ""}>{e(label)}</option>'
                       for value, label in choices)
    if view == 'shape' and current_offers:
        main += '<details><summary>My Profile offers</summary><ul>' + ''.join(
            '<li>' + (_link('editor', row['content']['name'], offer=identifier) if editable else e(row['content']['name']))
            + '</li>' for identifier, row in current_offers.items() if not offer_filter or identifier == offer_filter
        ) + '</ul></details>'
    if view in PHASES:
        guidance = ('<aside class="phase-help"><h2>Help me</h2><p>Review the evidence before accepting a discovery. '
                    'In a saved pursuit, Tools opens qualification, research and deliverables.</p>'
                    + _link('home', 'Return to My Opportunities', **available_filters) + '</aside>')
        main = (_phase_header(view, data[view], [row for row in personal if row['stage'] in PHASE_STAGES[view]],
                              available_filters, focus) + '<div class="phase-work"><section><h2>Opportunities</h2>'
                + main + '</section>' + guidance + '</div>')
    if view in {'home', 'shape', 'pursue', 'close'}:
        filters = (f'<form class="growth-filters" method="get" action="{PATH}">{hidden("view", view)}'
                   + (hidden('scope', scope) if view == 'close' else '')
                   + (hidden('focus', focus) if focus else '')
                   + '<label>Offer<select name="offer_filter">'
                   + options([('', 'All offers'), *((key, row['content']['name']) for key, row in current_offers.items())], offer_filter)
                   + '</select></label><label>Industry<select name="industry">'
                   + options([('', 'All industries'), *((name, name) for name in industries)], industry)
                   + '</select></label><button>Apply filters</button>'
                   + (_link(view, 'Reset') if available_filters else '') + '</form>')
        if offer_filter:
            filters += '<p>Offer selection applies to matching and setup. Existing Pipeline and public records remain scoped by industry.</p>'
        if view == 'home':
            open_attr = ' open' if available_filters else ''
            main = ('<header class="home-heading"><h1>My Opportunities</h1></header>'
                    + f'<details class="home-filters"{open_attr}><summary>Offer and industry filters</summary>'
                    + filters + '</details>' + main)
        else:
            main = filters + main
    body = f'<div class="growth">{STYLE}<p class="kicker">{e(company_name)} · {role}</p>'
    sector_art = {'Banking': 'warm-banking', 'Aviation': 'aviation', 'Central Government': 'warm-government',
                  'Technology': 'warm-technology', 'Telecommunications': 'warm-telecom', 'Energy & Utilities': 'energy'}
    if art := sector_art.get(industry):
        main = '<div class="growth-sector-art">' + x._art(art) + '</div>' + main
    if view == 'home' or view in PHASES:
        actions = ''
        if assessor:
            actions = '<p>' + _link('review', 'Offer reviews') + '</p>'
        heading = '' if view == 'home' else f'<h1>{e(title)}</h1>'
        stages = '<nav class="warm-tabs" aria-label="My Opportunities stages">' + ''.join(
            x._link(url(stage, **available_filters), VIEWS[stage], stage == view)
            for stage in ('foresight', 'discover', 'shape', 'pursue', 'close')
        ) + '</nav>'
        body += f'<main class="warm-panel" id="content">{heading}{stages if view != "home" else ""}{main}{actions}</main></div>'
    else:
        body += _workspace(title,main,nav,label='Private Growth')+'</div>'
    return x._document(title, x._warm_banner('Mundara Growth · Private workspace') + body, PATH, warm=True,
                       growth_url=url('home', **available_filters))
