"""P5.3 editorial coverage and scoped enterprise discovery.

This is a read-only presentation crosswalk, not a new intelligence owner.
Only the existing public Source projections may supply facts.
"""
from dataclasses import dataclass
from html import escape as e

from .mundara_views import ROOT
from .supabase_identity import public_read

B, A = ROOT+'/banking', ROOT+'/aviation'


@dataclass(frozen=True)
class Profile:
    name: str
    parent: str
    group: str
    relationships: tuple = ()
    direct: str = ''
    subject: tuple = ()
    growth: tuple = ()

    @property
    def art(self):
        return {B:'warm-banking', A:'aviation', ROOT+'/central-government':'warm-government',
                ROOT+'/energy':'energy', ROOT+'/telecommunications':'warm-telecom'}.get(self.parent, 'warm-technology')


PROFILES = {
    B+'/natwest': Profile('NatWest Group', B, 'Banks',
        (('openai','r2-customer-natwest-openai'), ('servicenow','r2-platform-snow-natwest-case'),
         ('cognizant','r2-service-cognizant-natwest-tyl')),
        subject=('research-subject:natwest-group-plc','NatWest Group plc')),
    B+'/barclays': Profile('Barclays', B, 'Banks', (('anthropic','r2-customer-barclays-claude'),)),
    B+'/nationwide': Profile('Nationwide Building Society', B, 'Mutuals',
        subject=('research-subject:nationwide-building-society-group','Nationwide Building Society Group')),
    B+'/hsbc-uk': Profile('HSBC UK', B, 'Banks', direct='hsbc-uk'),
    B+'/santander-uk': Profile('Santander UK', B, 'Banks', direct='santander-uk', growth=('odf5-tsb-integration',)),
    B+'/skipton': Profile('Skipton', B, 'Mutuals', direct='skipton'),
    B+'/allica': Profile('Allica', B, 'Specialist lenders', direct='allica'),
    B+'/oaknorth': Profile('OakNorth', B, 'Specialist lenders', direct='oaknorth'),
    A+'/british-airways': Profile('British Airways', A, 'Airlines', (('ntt-data','r2-service-ntt-british-airways'),)),
    A+'/heathrow': Profile('Heathrow', A, 'Airports', (('salesforce','r2-platform-salesforce-heathrow-heathrow'),
        ('oracle','r2-platform-oracle-heathrow-case'))),
}

from . import mundara_p58, mundara_p59, mundara_p59_evidence, mundara_p510, mundara_p510_evidence
PROFILES.update({path: Profile(name, parent, group, relationships,
                     direct=path.rsplit('/', 1)[-1] if path.rsplit('/', 1)[-1] in mundara_p59_evidence.ORGANISATION_SOURCES else '')
                 for path, (name, parent, group, relationships) in mundara_p58.NEW_PROFILES.items()})
PROFILES.update({path: Profile(name,parent,group,direct=direct,growth=growth)
                 for path,(name,parent,group,direct,growth) in mundara_p59.NEW_PROFILES.items()})
PROFILES.update({path: Profile(name,parent,group,direct=direct)
                 for path,(name,parent,group,direct) in mundara_p510.NEW_PROFILES.items()})

# Questions are analytical follow-ups to the exact eligible disclosure, not
# assertions of a new programme or an invitation to buy.
WATCH = {
    'r2-customer-natwest-openai': 'Which workflows moved beyond collaboration into production, and how is net benefit measured?',
    'r2-platform-snow-natwest-case': 'Which of the historically documented change processes remain in scope today?',
    'r2-service-cognizant-natwest-tyl': 'What is the current scope of merchant onboarding and payment engineering support?',
    'r2-customer-barclays-claude': 'How broadly are the disclosed knowledge and email-routing workflows used, and what controls and outcomes are evidenced?',
    'r2-service-ntt-british-airways': 'Has the proposed continuity integration been delivered, and is recovery performance measured?',
    'r2-platform-salesforce-heathrow-heathrow': 'What is the current coverage and term of the disclosed customer workflow services?',
    'r2-platform-oracle-heathrow-case': 'Has the selected back-office analytics capability been delivered, and what evidence exists of business outcomes?',
    'r31-skipton-azure': 'What post-migration decisioning and service measures are available?',
    'r31-hsbc-adoption': 'What is the current adoption and scope of the historically disclosed trade platform?',
}

PENDING = {B: ('Monzo','Starling','Coventry Building Society'),
           A: ('Ryanair','Jet2','Virgin Atlantic','Wizz Air')}
for _parent, _names in mundara_p58.PENDING.items():
    PENDING[_parent] = PENDING.get(_parent, ()) + tuple(name for name in _names if name not in mundara_p59.REPLACED_CANDIDATES and name != 'Pay.UK')
PENDING = {parent: tuple(name for name in names if name not in mundara_p59.REPLACED_CANDIDATES and name != 'Pay.UK')
           for parent, names in PENDING.items()}


def _direct_rows(profile, rows):
    # A new scoped route cannot inherit an unrelated projection just because a
    # slug matches. Existing five banking direct profiles retain their owner.
    identifiers = {row[0] for batch in (mundara_p59_evidence, mundara_p510_evidence)
                   for key in batch.ORGANISATION_SOURCES.get(profile.direct, ()) for row in batch.ROWS[key]}
    # Do not whitelist a new source or other provider: two retained R3
    # selections are tied to the existing exact P5.9 source owner.
    from .mundara_p6_enterprise_evidence import rows_for
    identifiers.update(row[0] for key in mundara_p59_evidence.ORGANISATION_SOURCES.get(profile.direct, ())
                       for row in rows_for(key, mundara_p59_evidence.DOCUMENTS[key]))
    if not identifiers:
        return list(rows)
    return [row for row in rows if row['id'] in identifiers]


def evidence(profile):
    from .mundara_twin_evidence import published_evidence
    from .financial_intelligence import public_statements as ps
    from .mundara_growth_evidence import published_records
    with public_read():
        records = _direct_rows(profile, published_evidence(profile.direct)) if profile.direct else []
        if profile.growth:
            records.extend(mundara_p59.growth_rows(profile.growth, published_records()))
        for provider, identifier in profile.relationships:
            records.extend(row for row in published_evidence(provider, include_r2=True)
                           if row['id'] == identifier)
        lines = tuple(ps.statements(ps.statement_series(profile.subject))) if profile.subject else ()
    return records, lines


def scoped_evidence_many(paths):
    """Batch scoped crosswalks against the existing Source owners."""
    from .mundara_twin_evidence import published_evidence_many
    from .mundara_growth_evidence import published_records
    selected = {path: PROFILES[path] for path in paths
                if path in mundara_p58.NEW_PROFILES or path in mundara_p59.NEW_PROFILES or path in mundara_p510.NEW_PROFILES}
    with public_read():
        direct = published_evidence_many(profile.direct for profile in selected.values() if profile.direct)
        projected = published_evidence_many(
            (provider for profile in selected.values() for provider, _ in profile.relationships),
            include_r2=True)
        growth = published_records() if any(profile.growth for profile in selected.values()) else {}
    return {path: (_direct_rows(profile, direct.get(profile.direct, ())) +
                   [row for provider, identifier in profile.relationships
                    for row in projected.get(provider, ()) if row['id'] == identifier] +
                   mundara_p59.growth_rows(profile.growth, growth), ())
            for path, profile in selected.items()}


def available(parent):
    selected = {path: profile for path, profile in PROFILES.items() if profile.parent == parent}
    scoped = scoped_evidence_many(selected)
    return [(path, profile, records, lines) for path, profile in selected.items()
            for records, lines in (scoped[path] if path in scoped else evidence(profile),) if records or lines]


def directory_cards(parent):
    rows = available(parent)
    groups = {}
    for path, profile, records, lines in rows:
        qualifier = 'Financial statements and scoped disclosures' if lines and records else (
            'Reviewed financial statements' if lines else 'Scoped reviewed disclosures')
        groups.setdefault(profile.group, []).append(
            f'<article class="p53-profile-tile"><h3><a href="{path}">{e(profile.name)}</a></h3>'
            f'<p>{qualifier}</p><p><a href="{path}?view=inside">Inside</a> · '
            f'<a href="{path}?view=forces">What’s changing</a></p></article>')
    content = ''.join(f'<section><h2>{e(group)}</h2><div class="p51-cards">{"".join(cards)}</div></section>'
                      for group, cards in groups.items())
    pending = [p.name for path, p in PROFILES.items() if p.parent == parent and path not in {r[0] for r in rows}]
    pending += list(PENDING.get(parent, ()))
    return content + ('<details class="p52-coverage"><summary>Research candidates · not yet connected</summary>'
                      '<p>No eligible scoped public profile is available here for these candidates. '
                      'Research coverage does not constitute permission to disclose.</p><ul>'
                      + ''.join(f'<li>{e(name)}</li>' for name in pending) + '</ul></details>' if pending else '')


def source_row(row):
    if row.get('original_url'):
        return (f'<p>{e(row["source_title"])} · <a href="{e(row["url"],quote=True)}">{e(row["publisher"])} (publisher)</a>'
                f' · {e(row["date"])}<br>Retrieved {e(row["retrieved"])}<br>{e(row["locator"])}'
                f'<br>Original locator <span style="overflow-wrap:anywhere">{e(row["original_url"])}</span>'
                f'<br>Reviewed revision <code>{e(row["revision"])}</code></p>')
    return (f'<p><a href="{e(row["url"],quote=True)}">{e(row["source_title"])}</a> · {e(row["publisher"])}'
            f' · {e(row["date"])}<br>{e(row["locator"])}<br>Reviewed revision <code>{e(row["revision"])}</code></p>')


def financial_line(line, fact):
    """Render the typed measurement together with scope, period and basis."""
    from . import intelligence_presentation as isp
    return (f'<div class="p53-financial-line"><h3>{e(fact.text)}</h3>'
            f'<strong>{e(str(fact.value))} {e(fact.unit)}</strong>'
            f'<p>{e(fact.scope)} · {e(fact.period)}<br>{e(fact.basis)}</p>'
            f'{isp.render(fact,compact=True)}</div>')


def render(path, view):
    from . import mundara_p54
    if path.rsplit('/', 1)[-1] in mundara_p54.IDENTITIES:
        return mundara_p54.profile(path, view)
    from . import mundara_p51 as p51, mundara_p5 as p5, mundara_experience as x
    profile = PROFILES[path]
    records, lines = evidence(profile)
    from .mundara_p6_enterprises import render as detailed_profile
    detailed = detailed_profile(path, view, profile, records, lines)
    if detailed is not None:
        return detailed
    from .mundara_p75_depth import render as dot_depth
    if path in mundara_p58.NEW_PROFILES or path in mundara_p59.NEW_PROFILES or path in mundara_p510.NEW_PROFILES:
        return mundara_p58.scoped_profile(path, view, profile, records)
    parent = profile.parent
    banking = parent == B
    parent_topics = (('funding-lending','Funding and lending'),('payments-settlement','Payments and settlement'),
                     ('technology-ecosystem','Technology ecosystem')) if banking else (
                     ('capacity-mechanism','Capacity mechanism'),('distribution','Customer and distribution'),
                     ('fleet-maintenance','Fleet and maintenance'))
    # Do not imply company-specific architecture where only sector mechanisms are known.
    mechanisms = ('Customer relationship','Service and origination','Funding and risk','Returns') if banking else (
        'Demand and booking','Capacity and service','Delivery and cost','Returns')
    nav = '<p>'+p5.link(parent,'landscape','enterprises',text='All industry enterprises')+'</p>'
    title = {'landscape':'Overview','inside':'Inside','forces':'What’s changing'}[view]
    body = (f'<header class="p51-title"><p class="kicker">{e(profile.group)} · {title}</p><h1>{e(profile.name)}</h1>'
            '<p>Scoped research profile · not a completed enterprise twin.</p>'+nav+'</header>')
    if not records and not lines:
        return body + '<p>No eligible scoped evidence is currently available. Return to the industry to explore its connected intelligence.</p>', ''
    if view == 'inside':
        # The shared illustration depicts the industry, not an enterprise facility.
        body += '<figure class="p53-sector-figure">'+p51.image(profile.art,'Conceptual sector illustration')+(
            '<figcaption>Industry illustration, not a depiction of this enterprise’s facilities or technology estate.</figcaption></figure>')
        body += p51.stages('How the industry creates value', mechanisms, note='Conceptual sector model · enterprise-specific implementation not established')
        body += '<h2>Disclosed operations and relationships</h2>'
    elif view == 'forces':
        body += '<h2>What to investigate</h2><p>Analytical questions, not reported enterprise impacts or buying signals.</p>'
        watch = (('Economic','How might funding costs and credit quality change returns?','funding-lending'),
                 ('Technological','Where might technology change delivery economics or controls?','technology-ecosystem'),
                 ('Legal','How might operational resilience obligations affect service design?','risk-resilience')) if banking else (
                 ('Economic','How might fuel and operating costs affect capacity economics?','fuel-cost'),
                 ('Technological','Could technology improve delivery reliability or customer service?','distribution'),
                 ('Political','How might airport capacity constraints affect operating choices?','capacity-mechanism'))
        body += '<div class="p5-forces">'+''.join(
            f'<article><p class="kicker">{e(factor)}</p><h3>{e(question)}</h3><p>'
            +p5.link(parent,'inside',topic,text='Explore the operating mechanism')+'</p></article>' for factor,question,topic in watch)+'</div>'
        body += '<h2>Evidence to test these questions</h2>'
    else:
        body += '<figure class="p53-sector-figure">'+p51.image(profile.art,'Conceptual sector illustration')+(
            '<figcaption>Industry illustration · not company-specific artwork.</figcaption></figure>')
        if lines:
            # Show only the latest eligible record for each selected measure on its own
            # reporting basis. No cross-enterprise or incompatible period comparisons.
            measures = {'pbt','pretax','profit_before_tax','total_income','peer_income','peer_deposits','peer_cet1'}
            selected = {}
            for line, fact in lines:
                if line.metric in measures and (line.metric not in selected or
                    line.fiscal_year > selected[line.metric][0].fiscal_year):
                    selected[line.metric] = (line, fact)
            if selected:
                body += '<section><h2>Reported financial context</h2><div class="p51-cards">'+''.join(
                    financial_line(line,fact) for line,fact in selected.values())+'</div></section>'
        body += '<h2>Reviewed disclosures</h2>'
    from .mundara_p71_coverage import panel
    body += dot_depth(path,view,records)
    body += panel(records,lines,path=path,view=view)
    body += '<div id="p71-reviewed-evidence"></div>'
    if records:
        # The source details stay with the record wherever the claim is displayed.
        for row in records:
            body += p5.row_summary(row)
            if view == 'forces' and row['id'] in WATCH:
                body += '<p><strong>What to monitor:</strong> '+e(WATCH[row['id']])+'</p>'
            # Relationship navigation is kept distinct from a canonical customer
            # binding. Link only to an existing native provider profile.
            provider = next((provider for provider, identifier in profile.relationships
                             if identifier == row['id']), None)
            provider_path = x.connected.TECH+'/'+provider if provider else ''
            if provider_path in x.PLACES:
                body += '<p>'+x._link(provider_path,'Explore '+x.PLACES[provider_path].title)+'</p>'
            body += '<details class="p53-source-line"><summary>Source and reporting basis</summary>'+source_row(row)+'</details>'
    elif view != 'landscape':
        body += '<p>Only financial disclosures are connected here; operational details are not established.</p>'
    if lines and view == 'landscape':
        body += '<details><summary>Eligible financial statement lines and reporting basis</summary>'+''.join(
            financial_line(line,fact) for line,fact in lines)+'</details>'
    elif lines:
        body += '<p>'+p5.link(path,'landscape',text='Inspect eligible financial statements and reporting basis')+'</p>'
    body += '<section><h2>Explore the industry context</h2><div class="p51-related"><div>'+''.join(
        p5.link(parent,'inside',key,text=label) for key,label in parent_topics)+'</div></div><p>'+p5.link(
        parent,'forces',text='Industry PESTLE and evidence-qualified SWOT')+'</p></section>'
    proof = ''.join(source_row(row) for row in records)
    if lines:
        proof += '<p>'+p5.link(path,'landscape',text='Financial statements with exact reporting periods and source details')+'</p>'
    return body, proof


STYLE = """
.p5-layout[data-p5-layout="news-front"]{display:block;max-width:1360px;margin:12px auto 32px}
.p53-news-atlas{display:grid;grid-template-columns:minmax(0,1.05fr) minmax(0,1fr);gap:clamp(16px,3vw,40px);align-items:start;margin:20px 0 28px}
.p53-news-atlas>*{min-width:0}.p53-atlas{margin:0}.p53-atlas-art{position:relative;background:#f4f0e4;border-radius:5px;overflow:hidden}
.p53-atlas-art img{width:100%;height:auto;display:block;object-fit:contain}
.p53-atlas-banners{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:6px;margin:9px 0}
.p53-atlas-banners a{display:block;min-height:44px;padding:11px 10px;background:#fdfbf3;border:1px solid #98ae98;border-left:4px solid #648574;border-radius:4px;text-decoration:none;font-weight:650}
.p53-atlas-banners a[aria-current]{background:#d9e5d3;border-color:#456b54}
.p53-atlas figcaption,.p53-sector-figure figcaption{font-size:.84rem;color:#586e60;margin-top:7px}
.p53-news-stories{min-width:0}.p53-news-cards{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:20px}
.p53-news-card{min-width:0;margin:0;background:transparent;border:0;border-bottom:1px solid #cbd4c5;padding:0 0 16px;overflow-wrap:break-word}
.p53-news-card img{width:100%;aspect-ratio:16/9;height:auto;object-fit:cover;border-radius:4px;margin-bottom:10px}
.p53-news-card h2,.p53-news-card h3{font-family:Georgia,serif;font-size:clamp(1.2rem,2vw,1.65rem);line-height:1.15;margin:.25em 0}
.p53-news-card time{font-size:.77rem;color:#536b5e}.p53-news-card p{margin:8px 0}
.p53-news-stories .p53-news-card img{aspect-ratio:16/8}.p53-news-stories .p53-news-card{margin-bottom:16px}
.p53-profile-links{display:flex;flex-wrap:wrap;gap:10px;margin:8px 0 18px}
.p53-profile-links a{display:inline-flex;align-items:center;min-height:44px;padding:7px 12px;background:#e8ede2;border:1px solid #a9bca7;border-radius:4px}
.p53-sector-figure{margin:16px 0 24px}.p53-sector-figure img{width:100%;height:auto;max-height:440px;object-fit:contain}
.p53-source-line{font-size:.84rem;overflow-wrap:anywhere;margin:0 0 18px}
.p53-profile-tile{border-top:2px solid #75967b!important;padding:14px!important}
.p5-layout[data-p5-layout="gallery"] #uk-explore .industry-cards{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:20px}
.p5-layout[data-p5-layout="gallery"] #uk-explore .eng-gallery-card img.industry-art{height:auto;aspect-ratio:16/9;object-fit:cover;object-position:center;width:100%;max-height:none}
.p5-layout[data-p5-layout="gallery"] #uk-explore .eng-gallery-card h3{font-size:clamp(1.25rem,2.15vw,1.8rem)}
.p5-layout[data-p5-layout="gallery"] #uk-explore .eng-gallery-card{height:100%}
@media(min-width:950px){.p53-atlas-banners{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:850px){.p53-news-atlas{grid-template-columns:minmax(0,1fr)}.p53-atlas-art img{max-height:565px}.p53-news-stories .p53-news-card img{aspect-ratio:16/9}}
@media(max-width:620px){.p53-news-cards,.p5-layout[data-p5-layout="gallery"] #uk-explore .industry-cards{grid-template-columns:minmax(0,1fr)}}
@media print{.p53-news-atlas,.p53-news-cards{display:block}.p53-news-card,.p53-atlas{break-inside:avoid}.p53-atlas-art img{max-height:350px}.p53-news-card img{max-height:180px}}
"""
STYLE += """
@media(min-width:851px){
.p53-atlas-banners{position:absolute;inset:0;display:block;margin:0;pointer-events:none}
.p53-atlas-banners a{position:absolute;max-width:47%;pointer-events:auto;box-shadow:0 2px 8px #1f3d3340;background:#fdfbf3f2;font-size:clamp(.78rem,1vw,1rem)}
.p53-atlas-banners a:nth-child(1){left:3%;top:28%}.p53-atlas-banners a:nth-child(2){right:3%;top:18%}
.p53-atlas-banners a:nth-child(3){right:3%;top:70%}.p53-atlas-banners a:nth-child(4){left:3%;top:54%}
.p53-atlas-banners a:nth-child(5){left:3%;top:79%}.p53-atlas-banners a:nth-child(6){right:3%;top:44%}
}
.free-surface .p5-layout[data-p5-layout="gallery"] .p5-main .ed-gallery #uk-explore .eng-gallery-card img.industry-art{height:auto;aspect-ratio:16/9;max-height:none;margin:0;width:100%;object-fit:cover}
.p5-layout[data-p5-layout="gallery"] #uk-explore .eng-gallery-card img.industry-art{margin:0}
@media print{.p53-atlas-banners{position:static;display:grid;grid-template-columns:repeat(2,minmax(0,1fr))}.p53-atlas-banners a{position:static;max-width:none}}
"""

STYLE += """
.p53-financial-line{border-top:2px solid #769579;padding:12px 0;min-width:0}.p53-financial-line>strong{font:1.65rem Georgia,serif}.p53-financial-line>p{font-size:.84rem;color:#536b5e;overflow-wrap:break-word;margin:8px 0}
.p53-financial-line>.intelligence-statement{padding:0!important;background:transparent!important;border:0!important;margin:0!important}
.p53-financial-line>.intelligence-statement>p:first-child{display:none}
.p53-news-card.p51-news-lead{border:0;border-bottom:1px solid #cbd4c5;border-radius:0;padding:0 0 16px;background:transparent}
.p53-news-card.p51-news-lead img{max-height:none}
@media(min-width:700px) and (max-width:850px){.p53-atlas-art{max-width:620px;margin:auto}.p53-atlas-art img{max-height:none}}
"""
