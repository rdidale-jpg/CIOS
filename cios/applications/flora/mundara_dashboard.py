"""Owner portfolio projection. No scheduling, promotion or private report export."""
from collections import Counter
from datetime import date
from html import escape as e

from . import mundara_experience as x, mundara_warm as warm, mundara_research_request as intake
from .mundara_connections import SUPPLIERS
from .mundara_decisions import BRIEFS
from .mundara_suppliers import available
from .mundara_twin_evidence import published_evidence
from .mundara_users import owner
from .research_intelligence import cycle, mission_adapter, model, registry, technology, understanding


def _overlay(slug, today):
    for domain, (_, entity, _) in registry.DOMAINS.items():
        if entity != slug:
            continue
        data = model.load_assessment(domain)
        review = understanding.load_review(domain)
        coverage = cycle.coverage(data, today)
        mission = mission_adapter.manifest(data, today)
        due = sum(r['age_days'] is not None and r['age_days'] > 90 for r in coverage['source_review'])
        return (f'<h4>Assessment · {e(data["enterprise_twin_id"])}</h4>'
                f'<p>Reviewed {e(review["as_of"])} · {len(review["observations"])} candidate observations · '
                f'{model.freshness(data)["primary_verified"]} primary sources retrieved · {due} sources over 90 days old</p>'
                + ''.join(f'<p>{e(c["id"])} · {e(c["status"])}</p>' for c in review['contradictions'])
                + '<details><summary>Research domains and gaps</summary>'
                + ''.join(f'<p>{e(r["label"])} · {len(r["supported_claim_ids"])} supported claims · '
                          f'{e(r["maturity"])}</p>' for r in coverage['dossier'])
                + ''.join(f'<p>{e(g["question"])}</p>' for g in data['gaps']) + '</details>'
                + f'<p>Draft mission · {e(mission["mission_name"])}</p>'
                + ''.join(f'<p>{e(t)}</p>' for t in mission['research_priorities']['current_governed_gaps']))
    return '<p>No registered assessment overlay. Observation count and verification date unknown.</p>'


def _enterprise(slug, path, rows, progress, today):
    brief = BRIEFS.get(path)
    next_step = brief.next_step if brief else 'Verify UK decision rights, contract term, incumbent scope and renewal route.'
    status = 'Partial supplier research' if slug in SUPPLIERS else 'Anchor view'
    last = max((row['retrieved'] for row in rows), default='Unknown')
    html = (f'<details class="twin-record"><summary>{e(x.PLACES[path].title)} · {status} · {len(rows)} findings</summary>'
            f'<p>{x._link(path, "Open Explore")} · Latest retrieval {last}</p>')
    if not rows:
        html += '<p>No current findings. Check the owner lifecycle before relying on this view.</p>'
    for topic, count in sorted(Counter(r['topic'] for r in rows).items()):
        html += f'<details><summary>{e(topic.title())} · {count}</summary>'
        for r in rows:
            if r['topic'] == topic:
                html += (f'<article><h4>{e(r["title"])}</h4><p>{e(r["summary"])}</p>'
                         f'<p>{x._link(r["url"], r["publisher"])} · {e(r["date"])} · {e(r["locator"])}</p>'
                         f'<small>Retrieved {r["retrieved"]} · SHA-256 {e(r["revision"])}</small></article>')
        html += '</details>'
    html += _overlay(slug, today)
    html += f'<h4>Next investigation</h4><p>{e(next_step)}</p>'
    if progress is not None:
        for (subject, view, state), count in progress.items():
            if subject == slug:
                html += x._link(f'{intake.PATH}?enterprise={slug}&perspective={view}', f'{view} · {state} ({count})')
        html += '<p>' + x._link(intake.PATH+'?enterprise='+slug, 'Request research for review') + '</p>'
    return html + '</details>'


def render(headers):
    owner(headers)
    today = date.today().isoformat()
    foundation, _ = technology.load()
    providers = foundation['providers']
    inventory = {slug: published_evidence(slug)
                 for slug in intake.TWIN_PATHS}
    try:
        progress = intake.progress_counts(headers)
    except PermissionError:
        progress = None
    rows = [row for group in inventory.values() for row in group]
    recognised = {p['label'].casefold() for p in providers} | {
        x.PLACES[path].title.casefold() for path in intake.TWIN_PATHS.values()}
    research_count = sum(len(inventory[k]) for k in SUPPLIERS)
    offer_count = sum(sum(not offer.sources[0].startswith('r2-') for offer in available(k).values()) for k in SUPPLIERS)
    from .mundara_atlas import owner_summary
    from .mundara_atlas_private import owner_feedback
    from .mundara_atlas_assessment import schedule_summary
    body = (owner_summary()+schedule_summary(headers)+owner_feedback(headers)+'<p class="kicker">World coverage · '+today+'</p>' + x._deck([
        (f'{len(x.INDUSTRIES)} industries', '#portfolio', f'{len(recognised)} distinct organisation labels across Explore and the provider directory'),
        (f'{len(inventory)} enterprise views at R1', '#portfolio', f'{sum(bool(v) for v in inventory.values())} with current public findings'),
        (f'{len(rows)} findings', '#progress', f'{len({r["revision"] for r in rows})} source revisions in this view'),
        (f'{offer_count} researched offers', '#progress', f'{research_count} findings across the R1 suppliers')])
        + '<p>Counts reflect this running version. Explore views and candidate observations do not certify canonical Twins. '
          'No separate production deployment is inferred.</p><h2 id="portfolio">Research portfolio</h2>')
    if progress is None:
        body += '<p>Reviewed commissioning requires an authorised employer workspace.</p>'
    # Existing owner session/active workspace AND exact Canvas ACL are
    # required; the existing Canvas repeats these checks on every request.
    from .memory.twin_inventory import targets, canvas_link
    try:
        canonical = targets(headers)
    except (PermissionError, ValueError, OSError, TypeError, KeyError):
        canonical = []
    body += ('<h2 id="canonical-inventory">Canonical Twin inventory</h2>'
             '<p>Private, read-only scoped model counts and typed reconciliation fingerprints; '
             'not a full export, new permission or publication.</p>')
    body += ('<ul>' + ''.join('<li>'+x._link(canvas_link(eid), eid+' · Read inventory')+'</li>'
                               for eid in canonical) + '</ul>' if canonical
             else '<p>No accessible explicit canonical Twin bindings in the selected workspace.</p>')
    nav = [('#canonical-inventory', 'Canonical Twin inventory', False), ('#owner-atlas','Owner Intelligence Atlas',False),('#atlas-schedules','Research readiness',False),('#atlas-beta-feedback','Beta feedback',False)]
    for label, route, _ in x.INDUSTRIES:
        anchor = route.split('/')[-1]
        nav.append(('#'+anchor, label, False))
        body += f'<section id="{anchor}"><h3>{x._link(route, label)}</h3>'
        for slug, path in intake.TWIN_PATHS.items():
            if x.PLACES[path].parent == route:
                body += _enterprise(slug, path, inventory[slug], progress, today)
        body += '</section>'
    body += (f'<h2 id="providers">Technology foundation</h2><p>{len(providers)} candidates · '
             f'{foundation["canonical_accepted_count"]} canonical acceptances from this package · {e(foundation["as_of"])}</p>')
    for status, count in Counter(p['profile_status'] for p in providers).items():
        body += f'<details><summary>{e(status.title())} · {count}</summary><ul>'
        for p in providers:
            if p['profile_status'] == status:
                link = intake.TWIN_PATHS.get(p['key'], '/industries/technology/experience/enterprise?enterprise='+p['key'])
                body += f'<li>{x._link(link,p["label"])} · {e(p["primary_group"])} · {e(p["identity_status"])}</li>'
        body += '</ul></details>'
    body += ('<h2 id="progress">R1 · Supplier research</h2><p>Two existing candidates. No new canonical identities.</p>'
             '<p>Current mission · Reconcile Group, local and contracting scopes. '
             'Check director mandates, buyer-side awards and partner responsibilities. Verification remains open.</p>')
    for slug, label in SUPPLIERS.items():
        portfolio = {key: item for key, item in available(slug).items() if not item.sources[0].startswith('r2-')}
        body += (f'<h3>{x._link(intake.TWIN_PATHS[slug]+"?view=opportunities",label)}</h3>'
                 f'<p>{len(inventory[slug])} current findings · {len(portfolio)} researched offers</p>'
                 + ''.join(f'<p>{e(item.name)}</p>' for item in portfolio.values()))
        body += ''.join(f'<p>{e(r["summary"])}</p>' for r in inventory[slug]
                        if r['topic'] in {'partners','technology','operations','people'})
    body += ('<h2 id="queue">Proposed research queue</h2><ol>'
             '<li>Defra and public service suppliers. Reconcile awards with buyer notices and legal entities before exploring renewals.</li>'
             '<li>Lloyds and easyJet. Close the assessment gaps above, starting with measurable integration and service baselines.</li>'
             '<li>BT, Arm and National Grid. Check platform dependencies and partner responsibilities against delivery milestones.</li></ol>'
             '<h2>Research economics</h2>'
             f'<p>{sum(len(inventory[k]) for k in inventory if k not in SUPPLIERS)} anchor findings reused. '
             'Effort and spend unmetered. Review ages above follow the assessment cycle. Other deadlines unknown. '
             'Requests require human review. No automatic execution.</p>')
    from .mundara_r2 import dashboard
    from .mundara_assurance import dashboard as commercial_quality
    body += commercial_quality() + dashboard()
    nav.insert(0, ('#commercial-quality', 'Commercial quality', False))
    nav.append(('#r2', 'UK Technology R2', False))
    from .memory.commercial_views import commercial_change
    reviewed = [
        view for view in ('landscape', 'inside', 'forces')
        if commercial_change('lloyds', view, headers)
    ]
    if reviewed:
        body += '<h2 id="banking-replay">UK Banking · Isolated admission proof</h2>'
        body += '<p>Current admitted Lloyds evidence in the selected workspace.</p>'
        body += ''.join(
            f'<p>{x._link(x.BANKING + "/lloyds?view=" + view, x.VIEWS[view])}</p>'
            for view in reviewed
        )
        nav.append(('#banking-replay', 'Banking admission proof', False))
    nav.extend([('#providers','Providers',False),('#progress','R1 changes',False),('#queue','Priorities',False)])
    with x.navigation(headers):
        return x._document('Twin Dashboard', x._warm_banner('Research portfolio') +
                           warm._workspace('Twin Dashboard', body, nav, label='Owner workspace'), '', warm=True)
