"""Native review journey for the first Mundara vertical slice."""
from html import escape
from pathlib import Path

from .mundara_investment import DOCUMENTS, investment
from .research_intelligence.unified_views import page

ROOT = '/mundara/uk'
LEVELS = {
    ROOT: 'United Kingdom',
    ROOT + '/energy': 'Energy & Utilities',
    ROOT + '/energy/national-grid': 'National Grid',
}
VIEWS = {
    'landscape': 'Landscape',
    'forces': 'Forces & Future',
    'inside': 'Inside',
    'opportunities': 'Opportunities',
}
ART_ROUTES = {f'/mundara/art/{name}': f'{name}.webp' for name in ('uk', 'home', 'energy', 'banking', 'aviation', 'lloyds', 'easyjet', 'aviation-landscape', 'aviation-inside', 'aviation-opportunities', 'warm-banking', 'warm-government', 'warm-technology', 'warm-telecom', 'growth-foresight', 'growth-discover', 'growth-shape', 'growth-pursue', 'growth-close')}
ART_ROUTES.update({f"/mundara/art/p54-{name}": f"p54-{name}.webp" for name in ("atlas", "natwest", "barclays", "nationwide", "british-airways", "heathrow")})
# P5.5 owner-approved original artwork. Static allowlist, not a file lookup.
P55_ART = tuple(f'role-{sector}-{i}' for sector in (
    'aviation', 'banking', 'central-government', 'technology',
    'telecommunications', 'energy') for i in range(4)) + tuple(
    f'gva-{sic}' for sic in 'CFGHIJKLMNPQ') + ('economy-panorama', 'ref-arm', 'ref-bt', 'ref-defra', 'ref-grid')
ART_ROUTES.update({f'/mundara/art/p55-{name}': f'p55-{name}.webp' for name in P55_ART})
# P7.4: original component scenes stored as text-encoded WebP assets.
P74_ART = ('insurance-pensions', 'financial-auxiliaries', 'land-transport', 'water-transport', 'warehousing-support', 'postal-courier', 'water-supply', 'sewerage', 'waste-recovery', 'remediation', 'publishing', 'broadcasting', 'information-services', 'other-digital', 'residential-care', 'social-work')
ART_ROUTES.update({f'/mundara/art/p74-{name}': f'p74-{name}.webp.b64' for name in P74_ART})
ART_ROUTES.update({f'/mundara/art/p8-{name}': f'p8-{name}.webp.b64' for name in ('atlas','twin','economy','enterprise','forces','commercial','evidence')})
P5_ART = ("aviation-system", "banking-system", "airport-cutaway", "bank-cutaway", "aviation-topics", "banking-topics")
ART_ROUTES.update({f"/mundara/art/{name}": f"p5/{name}.webp.b64" for name in P5_ART})
CATALOGUE_CARD = (
    '<article class="ux-card"><h2>Groe Explore</h2>'
    '<p>Follow electricity investment from the UK to National Grid.</p>'
    '<a href="/mundara/uk">Explore UK energy investment →</a></article>'
)


def artwork(path):
    asset = Path(__file__).with_name('mundara_art') / ART_ROUTES[path]
    if asset.suffix == '.b64':
        from base64 import b64decode
        return b64decode(''.join(asset.read_text().splitlines()), validate=True)
    return asset.read_bytes()


STYLE = """
.mundara{color:#263e33;background:#f8f3e7;padding:clamp(12px,3vw,36px);border-radius:16px}
.mundara a{color:#205344}.mundara a:focus-visible,.mundara summary:focus-visible{outline:3px solid #256c91;outline-offset:4px}
.mundara nav{display:flex;gap:8px 18px;flex-wrap:wrap;margin-bottom:18px}
.mundara [aria-current]{font-weight:750;text-decoration-thickness:3px;text-underline-offset:5px}
.mundara-layout{display:grid;grid-template-columns:minmax(165px,1fr) minmax(0,3fr);gap:22px}
.mundara-art{display:block;width:100%;height:clamp(160px,26vw,355px);object-fit:cover;border-radius:10px}
.mundara h1{font-family:Georgia,serif;font-size:clamp(2.2rem,5vw,4.7rem);margin:8px 0 14px}
.mundara .eyebrow{letter-spacing:.1em;text-transform:uppercase;font-size:.8rem}
.mundara-rail{display:grid;align-content:start;gap:14px}
.mundara summary{cursor:pointer;font-weight:650}.mundara details{margin:12px 0}
.mundara article,.mundara .metric{background:#fffdf7;padding:clamp(14px,2vw,24px);border-radius:12px;margin:16px 0}
.mundara .next{display:block;padding:16px;background:#e6eee1;border:1px solid #a2b79b;border-radius:10px;font-weight:700}
.mundara .amount{font:700 clamp(1.65rem,4vw,3rem) Georgia,serif}
.mundara .split{display:flex;height:19px;overflow:hidden;border-radius:16px;background:#ae8765}
.mundara .split span:first-child{background:#466b59}.mundara .split span:nth-child(2){background:#7e9f7d}
.mundara ul{padding-left:20px}.mundara code{overflow-wrap:anywhere}
@media(max-width:750px){.mundara-layout{grid-template-columns:1fr}.mundara-rail{display:flex;flex-wrap:wrap;gap:4px 16px}}
"""


def _money(millions):
    return f'£{millions/1000:,.3f}bn'


def _company(values, *, evidence_jump=True):
    if values is None:
        return '<article><h2>Investment evidence unavailable</h2><p>The cited report revision is not eligible for this view.</p></article>'
    group = values['group']
    return f"""<article id="investment"><p class="eyebrow">Reported company investment · H1 FY27</p>
    <h2><span class="amount">{_money(values['uk'])}</span> across two UK electricity segments</h2>
    <p>Up {_money(values['change'])} ({values['growth']:.1f}%) from {_money(values['prior'])} in the equivalent six months.</p>
    <div class="split" aria-hidden="true"><span style="width:{values['transmission']/group:.4%}"></span><span style="width:{values['distribution']/group:.4%}"></span></div>
    <ul><li>UK transmission {_money(values['transmission'])}</li><li>UK distribution {_money(values['distribution'])}</li>
    <li>Other group segments {_money(values['other'])}</li></ul>
    <p><strong>{_money(group)}</strong> total Group capital investment at actual exchange rates, six months to 30 September 2026.</p>
    <p>The comparison shows where this operator’s spending accelerated. It does not measure total UK or industry investment.</p>
    {'<a href="#evidence">Inspect evidence</a>' if evidence_jump else ""}</article>"""


def _policy(values, *, evidence_jump=True):
    if values is None:
        return '<article><h2>Regulatory evidence unavailable</h2></article>'
    transmission, gas_transmission, gas_distribution, total = values
    return f"""<article><p class="eyebrow">Regulatory context · Great Britain · 2026–31</p>
    <h2>£{total/1000:.1f}bn upfront RIIO-3 funding</h2>
    <p>£{transmission/1000:.1f}bn electricity transmission, £{gas_transmission/1000:.1f}bn gas transmission and £{gas_distribution/1000:.1f}bn gas distribution.</p>
    <p>Electricity distribution has a separate ED2 regime. The allowance and National Grid’s six-month actuals cover different activities, periods and organisations.</p>
    {'<a href="#evidence">Inspect evidence</a>' if evidence_jump else ""}</article>"""


def _evidence(company, policy, *, public=False):
    articles = []
    for (key, source), visible in zip(DOCUMENTS.items(), (company, policy)):
        if public and not visible:
            articles.append('<p>Revision unavailable for calculation.</p>')
            continue
        status = 'Official primary document checked for this candidate view' if visible else 'Revision unavailable for calculation'
        articles.append(f"""<p><strong>{source['publisher']}</strong> · {source['title']} · {source['publication_date']}<br>
        {source['locator']} · {status}<br>
        Source {key} · original SHA-256 <code>{source['revision']}</code><br>
        <a href="{source['rights']['attribution_url']}">Publisher website</a></p>""")
    math = ''
    if company:
        math = '<p>Change is the sum of matched-period changes in the two UK electricity segments. Growth divides that change by their combined prior-period investment.</p>'
    return '<details><summary>Evidence and calculation basis</summary><div id="evidence">' + math + ''.join(articles) + '</div></details>'


def render(path, view, headers, *, public=False):
    title = LEVELS[path]
    level = list(LEVELS).index(path)
    company, policy = investment(public=public)
    links = ' <span aria-hidden="true">›</span> '.join(
        f'<a href="{target}"{" aria-current=page" if target == path else ""}>{name}</a>'
        for target, name in list(LEVELS.items())[:level + 1]
    )
    tabs = ''.join(
        f'<a href="{path}?view={key}"{" aria-current=page" if key == view else ""}>{label}</a>'
        for key, label in VIEWS.items()
    )
    if view == 'forces':
        main = _policy(policy) + '<article><h2>Where power capacity could matter</h2><p>Test whether local grid connection dates align with data-centre and telecoms investment plans. This is a dependency hypothesis. Location, capacity and timing need project-level evidence.</p></article>'
    elif view == 'inside':
        main = _company(company) + '<article><h2>Transmission and distribution</h2><p>The report separates investment in high-voltage transmission from local distribution. Compare the two spending lines before drawing conclusions about delivery capacity.</p></article>'
    elif view == 'opportunities':
        main = '<article><h2>Questions to qualify</h2><p>Which projects drive the increase in transmission investment? Where have connection milestones changed? Establish the project, buying organisation and procurement route before pursuing a sale.</p></article>'
    else:
        main = _company(company)
        if company:
            context = (
                ('What this reveals about UK investment', 'This one operator’s two UK networks show where capital is being deployed. National accounts use a different basis and remain the source for total UK investment.'),
                ('Where network investment is accelerating', 'Transmission accounts for most of the increase across these two segments. Other network operators and water and waste sit outside this measured contribution.'),
                ('Where National Grid deployed capital', 'The two UK electricity segments explain just over half of Group capital investment. The remaining spending includes the US businesses, National Grid Ventures and other Group investment.'),
            )
            heading, narrative = context[level]
            main += f'<article><h2>{heading}</h2><p>{narrative}</p></article>'
    if level < 2:
        href, name = list(LEVELS.items())[level + 1]
        main = f'<a class="next" href="{href}?view={view}">Explore {escape(name)} →</a>' + main
    basis = '<a href="/visual-v2?market=GB">UK economy and national accounts</a></p><p><a href="/macro?market=GB">UK macro context</a>' if level == 0 else '<a href="/flora/industries">Existing Industry Twins</a>'
    private_tools = '' if public else '<p><a href="/digital-twins">Twin Explorer</a></p>'
    blueprint = '' if public else '<a href="/blueprint-import">AI Blueprint</a>'
    desk = 'Inspect the official sources behind this view.' if public else 'Read-only review of official facts. NRG-001 remains historical candidate research.'
    return page(title, f"""<style>{STYLE}</style><section class="mundara">
    <nav aria-label="Economic world">{links}</nav>
    <nav aria-label="Perspectives">{tabs}</nav>
    <div class="mundara-layout"><aside class="mundara-rail" aria-label="Contextual tools">
      <details><summary>Tools Library</summary><p>{basis}</p>{private_tools}</details>
      {blueprint}
      <details><summary>Intelligence Desk</summary><p>{desk}</p><a href="#evidence">Review source lineage</a></details>
    </aside><section><img class="mundara-art" src="{list(ART_ROUTES)[min(level, 1)]}" alt="">
    <h1>{title}</h1>{main}{_evidence(company, policy, public=public)}</section></div></section>""",
    headers, 'industries', path)
