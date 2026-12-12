"""Private Mundara Growth views over the existing Offers and Pipeline owners."""
from datetime import date
from html import escape as e
from urllib.parse import parse_qs, urlencode, urlsplit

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
    'home': 'Growth workspace', 'shape': 'Shape', 'pursue': 'Pursue', 'close': 'Close',
    'setup': 'Company and offer setup', 'offers': 'My offers', 'editor': 'Shape an offer',
    'discover': 'Discover customers', 'shortlists': 'Reviewed shortlists',
    'development': 'Develop opportunity', 'review': 'Offer reviews',
}
SELECTORS = {
    'close': {'scope'}, 'setup': {'search'}, 'editor': {'offer', 'parent', 'template'},
    'discover': {'mode', 'selected', 'cutoff', 'assessment', 'industry'},
    'shortlists': {'shortlist'}, 'development': {'candidate'},
}
CLOSED = frozenset({'Won', 'Lost'})
STYLE = """
<style>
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
    if view not in VIEWS or set(flat) - (SELECTORS.get(view, set()) | {'industry', 'offer_filter'}):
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


def _metric_board(metrics):
    return '<div class="growth-board">'+''.join(
        f'<section><span class="amount">{count}</span>{label}</section>' for label, count in metrics
    )+'</div>'


def _summary(offers_count, shortlists, development, pipeline):
    metrics = (
        ('Current offers', offers_count, 'shape'), ('Reviewed shortlists', len(shortlists), 'shortlists'),
        ('Development records', len(development), 'pursue'),
        ('My open Pipeline records', sum(row['stage'] not in CLOSED for row in pipeline), 'close'),
    )
    return '<div class="growth-board">'+''.join(
        f'<section><span class="amount">{count}</span>{_link(view, label)}</section>'
        for label, count, view in metrics
    )+'</div>'


def _pipeline(rows):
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
                    '<p>'+e(row['next_action'] or 'No next action recorded')+'</p>'
                    '<div class="warm-links">'+x._link('/mundara/pursuits/'+row['id']+'/storyboard','Tools')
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
    return 'Banking' if row['industry'] == 'UK Banking' else row['industry']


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
    company_name = state['selected']['organisation'] if state['selected'] else 'Your authorised workspace'
    assessor = state['selected'] and state['user_id'] in state['selected']['approvers']
    industry = q.get('industry', '')
    offer_filter = q.get('offer_filter', '')
    industries = ('Banking', 'Aviation', 'Central Government', 'Technology', 'Telecommunications', 'Energy & Utilities')
    if industry and industry not in industries and view != 'discover':
        raise ValueError('Industry unavailable')
    current_offers = {row['id']: row for row in state['offers'] if row['current']}
    if offer_filter and offer_filter not in current_offers:
        raise PermissionError('Offer unavailable')
    available_filters = {key: q[key] for key in ('industry', 'offer_filter') if q.get(key)}
    nav = [(url(key, **available_filters), VIEWS[key], key==view) for key in ('home','shape','pursue','close')]
    if assessor:
        nav.append((url('review'),VIEWS['review'],view=='review'))
    nav.append(('/mundara/growth','Public Growth research',False))
    title = VIEWS[view]
    if view == 'close':
        scope = q.get('scope','personal')
        if scope not in {'personal','workspace'}:
            raise ValueError('Unknown Pipeline scope')
        filters = {'owner':state['user_id']} if scope == 'personal' else {}
        pipeline = sales_pipeline.list_opportunities(headers=headers,filters=filters)
        if industry:
            pipeline = [row for row in pipeline if _industry(row) == industry]
        title = 'My Pipeline' if scope=='personal' else 'Workspace Pipeline'
        main = '<nav class="warm-tabs" aria-label="Pipeline scope">'+x._link(url('close',scope='personal',**available_filters),'My Pipeline',scope=='personal')
        main += x._link(url('close',scope='workspace',**available_filters),'Visible workspace records',scope=='workspace')+'</nav>'
        main += ('<p>Shows records you own.</p>' if scope=='personal' else '<p>Shows records you are authorised to see in this workspace.</p>')
        main += '<p>Pipeline stages track your sales process. Evidence maturity is assessed separately.</p>'+_pipeline(pipeline)
        main += '<p>'+x._link('/flora/sales/pipeline','Open protected Pipeline')+'</p>'
    elif view == 'setup' and editable:
        main = onboarding(state,q,headers)
        if state['employers'] or state['owner']:
            main += '<details><summary>Company and reviewer settings</summary>'+company(state,headers)+'</details>'
    elif not state['selected']:
        main = '<p>Choose an authorised company to access Offers and customer development.</p>'
        main += _link('setup','Set up company and offers') if editable else '<p>Ask your workspace owner to review access.</p>'
        if view == 'home':
            main += '<p>'+_link('close','Open your Pipeline dashboard')+'</p>'
    elif view == 'home':
        records = [row for key, row in current_offers.items() if not offer_filter or key == offer_filter]
        main = _summary(len(records),offers.shortlist_snapshot(headers=headers),
                        seller_development.records(headers=headers),
                        [row for row in sales_pipeline.list_opportunities(headers=headers, filters={'owner':state['user_id']})
                         if not industry or _industry(row) == industry])
        main += x._deck([('Shape',url('shape', **available_filters),'Define what your company can credibly offer'),
                         ('Pursue',url('pursue', **available_filters),'Discover and develop customer conversations'),
                         ('Close',url('close', **available_filters),'Review the authorised Pipeline stages')])
    elif view == 'shape':
        rows = [row for key, row in current_offers.items() if not offer_filter or key == offer_filter]
        metrics = (('Current offers', len(rows)), ('Eligible for matching', sum(r['eligible'] for r in rows)),
                   ('Need seller attention', sum(not r['eligible'] for r in rows)))
        main = _metric_board(metrics)
        main += '<p>Start with a customer outcome, then add delivery evidence and review.</p>'
        main += ('<p>'+_link('setup','Configure industries and offers')+' · '+_link('editor','Create private offer')+'</p>') if editable else ''
        main += ''.join('<article class="growth-record"><p class="kicker">'+e(r['state'].replace('_',' '))
                        +'</p><h2>'+e(r['content']['name'])+'</h2><p>'+e(r['content']['outcome'])+'</p>'
                        +(_link('editor','Open offer',offer=r['id']) if editable else '')+'</article>' for r in rows)
        if not rows:
            main += '<p>No current offers are visible.</p>'
    elif view == 'pursue':
        shortlist = offers.shortlist_snapshot(headers=headers)
        development = seller_development.records(headers=headers)
        main = _metric_board((('Reviewed shortlists', len(shortlist)), ('Development records', len(development))))
        main += '<p>Review the evidence, shortlist candidate accounts and develop a next step.</p>'
        main += x._deck([('Discover customers', url('discover', **available_filters), 'Start with an offer or account'),
                         ('Reviewed shortlists', url('shortlists', **available_filters), 'Return to private research reviews')])
        from .mundara_growth_capture import panel
        domain = {'Banking': 'banking', 'Aviation': 'aviation'}.get(industry, industry)
        main += panel(headers, domain) + _development(development, editable)
    elif view == 'discover':
        if offer_filter and q.get('mode', 'offer') == 'offer' and current_offers[offer_filter]['eligible']:
            q.setdefault('selected', offer_filter)
        main = _discovery(state,q,headers,editable)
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
    if view in {'home', 'shape', 'pursue', 'close'}:
        filters = (f'<form class="growth-filters" method="get" action="{PATH}">{hidden("view", view)}'
                   + (hidden('scope', scope) if view == 'close' else '')
                   + '<label>Industry<select name="industry">'
                   + options([('', 'All industries'), *((name, name) for name in industries)], industry)
                   + '</select></label><label>Offer<select name="offer_filter">'
                   + options([('', 'All offers'), *((key, row['content']['name']) for key, row in current_offers.items())], offer_filter)
                   + '</select></label><button>Apply filters</button></form>')
        if offer_filter and view == 'close':
            filters += '<p>Pipeline records have no confirmed offer association. Industry applies to Pipeline.</p>'
        main = filters + main
    body = f'<div class="growth">{STYLE}<p class="kicker">{e(company_name)} · {role}</p>'
    sector_art = {'Banking': 'warm-banking', 'Aviation': 'aviation', 'Central Government': 'warm-government',
                  'Technology': 'warm-technology', 'Telecommunications': 'warm-telecom', 'Energy & Utilities': 'energy'}
    if art := sector_art.get(industry):
        main = '<div class="growth-sector-art">' + x._art(art) + '</div>' + main
    body += _workspace(title,main,nav,label='Private Growth')+'</div>'
    return x._document(title,x._warm_banner('Mundara Growth · Private workspace')+body,PATH,warm=True)
