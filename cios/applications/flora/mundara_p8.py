"""Groe beta visual explainability; presentation only, never admission or permissions."""
from html import escape

METHOD = '/mundara/how-mundara-knows'
TOPICS = (
    ('twin', 'The living Digital Twin', 'How evidence becomes a business model',
     'Exploded architectural layers: source documents, a network of relationships, an enterprise and its external environment.',
     'A Twin connects evidence-backed knowledge about an enterprise or an industry. It is not a replica of every system, a complete inventory or an autonomous prediction.',
     ('Source & evidence|Inspectable publication and precise reporting scope',
      'Observation|Dated fact or attributed statement',
      'Governed model|Relationships, gaps and contradictions',
      'Published intelligence|An eligible executive reading, with uncertainty retained'),
     'A view is only as complete as its supported knowledge. A beautiful illustration is not evidence.',
     '/mundara/uk?topic=industries','Explore the industry models'),
    ('economy', 'The connected UK economy', 'From the national economy to industry ecosystems',
     'Watercolour panorama of connected UK farms, factories, ports, cities, energy and transportation.',
     'National activity provides context. Industries create and exchange goods, services and capital; enterprises operate within these intersecting systems. An industry classification is not a supply-chain relationship.',
     ('Economy|Output, investment, labour and demand',
      'Industry ecosystems|Participants, flows and operating context',
      'Enterprises|Specific operations, economics and evidence'),
     'Metrics keep their units, time periods and statistical boundaries. The illustration does not encode economic share.',
     '/mundara/uk?topic=economy','Explore the UK economy'),
    ('enterprise', 'Inside an enterprise', 'Understand the operating model, not just its organisation chart',
     'Detailed cutaway of an organisation with people, systems, services, infrastructure and financial activity.',
     'Explore how leadership, customers, operations, economics, technology and supplier relationships fit together. Connections express supported relationships when a specific enterprise has evidence.',
     ('Leadership|Decisions and accountability',
      'Customers|Demand and service outcomes',
      'Operations|Activities and capabilities',
      'Economics|Income, costs and capital',
      'Technology|Systems, data and dependencies',
      'Suppliers|Partner roles and contracts'),
     'The six lenses are conceptual, not a declaration of completeness or a score for any enterprise.',
     '/mundara/uk/banking?view=inside','Explore banking operating models'),
    ('forces', 'Forces shaping the future', 'Separate external pressures from how an enterprise responds',
     'Landscape of an enterprise surrounded by transport, renewable energy, a city, society and changing weather.',
     'PESTLE frames external political, economic, social, technological, legal and environmental forces. SWOT interprets enterprise strengths, weaknesses, opportunities and threats in context.',
     ('Political · Economic|Policy, markets and affordability',
      'Social · Technological|People, demand and capabilities',
      'Legal · Environmental|Obligations and physical conditions',
      'Enterprise response|Documented response or explicitly labelled hypothesis'),
     'A pressure is not proof of an impact or an opportunity. Seek evidence for the connection and its timing.',
     '/mundara/uk?view=forces','Explore forces and future'),
    ('commercial', 'From insight to investigation', 'Distinguish a business question from a qualified opportunity',
     'Conceptual landscape of a bridge joining a business ecosystem to a decision-making workshop.',
     'A documented pressure may suggest a transformation question. A plausible hypothesis needs a named organisation, scope, supporting evidence and a reason to investigate before it is treated as a commercial decision.',
     ('Documented pressure|What is actually changing?',
      'Business question|Which activity or outcome might be affected?',
      'Testable hypothesis|What proof would confirm or disprove it?',
      'Governed decision|Review and existing workspace permissions'),
     'This is an explanatory journey, not an opportunity qualification algorithm, a prediction or an assertion of buying intent.',
     '/mundara/compare','Compare evidence-backed enterprises'),
    ('evidence', 'How intelligence stays trustworthy', 'Follow the source, dates and uncertainty',
     'Editorial research desk with sourced documents, magnifying glass, evidence notes and a connected knowledge landscape.',
     'When eligible information changes, a published view can change with it. Reported facts, attributed claims, interpretation and unresolved evidence remain distinct. A new publication is not automatically new knowledge.',
     ('Reporting period|What time does the measurement describe?',
      'Publication|When did the source make it public?',
      'Observation|When was the claim recorded?',
      'Review & publication|What is eligible to display, with provenance?'),
     'Source governs eligibility; withdrawal or supersession may remove or update a finding. Unknown values remain unknown. Changes are not proof of materiality.',
     '/','Explore the latest eligible disclosures'),
)


def account(verified):
    """Display only the state already known by the native shell."""
    if verified:
        return '<div class="p8-account" aria-label="Access state"><span>Signed in</span></div>'
    return ('<div class="p8-account" aria-label="Access state"><span>Public / Free</span>'
            f'<a href="{METHOD}#membership">Explore membership</a></div>')


def topic_for(path, view='', topic=None):
    if view in ('opportunities','tools') or path.startswith('/mundara/workspace'):
        return 'commercial'
    if view == 'forces':
        return 'forces'
    if view == 'inside':
        return 'enterprise'
    if path in ('/','/mundara/uk') and topic == 'economy':
        return 'economy'
    if path == '/mundara/compare':
        return 'evidence'
    return 'twin'


def explain_link(path, view='', topic=None):
    fragment = topic_for(path, view, topic)
    return f'<a class="p8-explain-link" href="{METHOD}#{fragment}">Explainability</a>'


def utility(body, current):
    """Only wrap native pages without the existing contextual rail."""
    if 'id="p5-context"' in body:
        return body
    if current == METHOD:
        nav = ('<a class="p8-explain-link" href="#content" aria-current="page">Explainability</a>'
               + ''.join(f'<a href="#{key}">{escape(title)}</a>' for key,title,*_ in TOPICS)
               + '<a href="#membership">Membership</a><a href="/">Insight Atlas</a>')
    else:
        nav = explain_link(current)
    return ('<div class="p8-utility-shell"><aside class="p8-utility" aria-label="Reading navigation">'
            + nav + '</aside><div class="p8-utility-body">' + body + '</div></div>')


def illustrations():
    sections = []
    for key,title,sub,alt,intro,nodes,note,url,label in TOPICS:
        diagram = ''.join(f'<li><strong>{escape(node.split("|",1)[0])}</strong>'
                          f'<span>{escape(node.split("|",1)[1])}</span></li>' for node in nodes)
        sections.append(
            f'<article class="p8-model" id="{key}" data-p8-model="{key}">'
            f'<header><h2>{escape(title)}</h2><p>{escape(sub)}</p></header>'
            f'<figure class="p8-art"><img src="/mundara/art/p8-{key}" width="1152" height="768" '
            f'alt="{escape(alt,quote=True)}" loading="{"eager" if key=="twin" else "lazy"}" decoding="async">'
            '<figcaption>Conceptual illustration · not a factual diagram of a specific enterprise</figcaption></figure>'
            f'<p class="p8-model-intro">{escape(intro)}</p>'
            f'<ol class="p8-diagram p8-diagram-{key}" aria-label="{escape(title,quote=True)} conceptual relationships">{diagram}</ol>'
            f'<p class="p8-model-note">{escape(note)}</p><p><a class="p8-context-link" href="{escape(url,quote=True)}">{escape(label)} →</a></p></article>')
    return ''.join(sections)


def membership():
    return ('<section id="membership" class="p8-membership"><h2>Access and membership</h2>'
            '<p>Public intelligence is available without an account. Sign in for authorised workspace features and private feedback. '
            'The proposed membership model is for beta discussion; paid tiers and subscription checkout are not enabled.</p>'
            '<div class="p8-membership-grid"><article><h3>Public / Free</h3><p>Explore eligible public intelligence and its evidence. No account required.</p></article>'
            '<article><h3>Associate · proposed</h3><p>Deeper investigation and saved intelligence, subject to future entitlement design.</p></article>'
            '<article><h3>Professional · proposed</h3><p>Commercial investigation and pursuit tools, subject to existing workspace and record permissions.</p></article></div>'
            '<p><a href="/auth/sign-in">Sign in to an existing account</a> · <a href="/">Continue exploring without signing in</a></p></section>')


STYLE = """
/* Connected Intelligence: native text remains the accessible brand name. */
.mast a.brand{display:inline-flex;align-items:center;gap:11px;font:700 40px/.9 Georgia,serif;letter-spacing:-3px;color:#285e4c;white-space:nowrap}
.p8-mark{width:38px;height:38px;display:inline-block;flex:none;position:relative;color:#285e4c;border:2px solid currentColor;border-radius:50%;transform:rotate(-18deg)}
.p8-mark:before{content:"";position:absolute;inset:6px;border:1.5px solid currentColor;border-radius:50% 50% 38% 50%;transform:rotate(45deg)}
.p8-mark:after{content:"";position:absolute;width:8px;height:8px;background:#b69155;border-radius:50%;left:29px;top:1px;box-shadow:-26px 27px 0 -1px #285e4c}
.p8-account{margin-left:auto;display:flex;gap:6px 12px;align-items:center;flex-wrap:wrap;font-size:.8rem;color:#345741}
.p8-account span{background:#e8eddf;border:1px solid #bacbb4;border-radius:24px;padding:5px 9px;white-space:nowrap;font-weight:650}
.p8-account a{padding:7px 2px}
.p8-utility-shell{display:grid;grid-template-columns:132px minmax(0,1fr);gap:18px;align-items:start}
.p8-utility{position:sticky;top:90px;display:grid;gap:4px;padding:8px 0}
.p8-utility>a,.p8-explain-link{display:block;min-height:44px;padding:10px 8px;line-height:1.3;overflow-wrap:anywhere;text-decoration:none;border-bottom:1px solid #d3ddce}
.p8-utility-body{min-width:0}
.p8-rail .p8-explain-link,.p5-rail .p8-explain-link,.p8-utility .p8-explain-link{font-weight:700;background:#e4ebdc;border-radius:4px;color:#214b39;margin:8px 0}
.p8-explain-link:focus-visible,.p8-context-link:focus-visible,.p8-utility a:focus-visible{outline:3px solid #a77b30;outline-offset:2px}
.p8-model{margin:32px 0 48px;padding:24px 0 26px;border-top:1px solid #b9c9b5;scroll-margin-top:110px;min-width:0}
.atlas-method .p8-model h2{font:clamp(1.9rem,3.7vw,3rem)/1.05 Georgia,serif;color:#214b39;margin:0 0 8px}
.p8-model header p{font-size:1.12rem;color:#50644f;margin:0 0 20px}
.p8-art{margin:0 0 16px;overflow:hidden;border:1px solid #d8d4c4;border-radius:7px;background:#f6f2e7}
.p8-art img{display:block;width:100%;height:auto;aspect-ratio:3/2;object-fit:contain}
.p8-art figcaption{font-size:.78rem;color:#4f5b4f;padding:8px 12px}
.p8-model-intro{font-size:1.08rem;line-height:1.65;max-width:80ch}
.p8-diagram{list-style:none;margin:20px 0;padding:0;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px}
.p8-diagram li{position:relative;min-width:0;padding:16px 12px;border-top:3px solid #779276;background:#edf0e4;min-height:94px;border-radius:4px}
.p8-diagram li strong,.p8-diagram li span{display:block;overflow-wrap:anywhere}
.p8-diagram li strong{font:1.1rem Georgia,serif;color:#244c38;margin-bottom:7px}
.p8-diagram li span{font-size:.88rem;line-height:1.45;color:#465b48}
.p8-diagram-economy{grid-template-columns:repeat(3,minmax(0,1fr))}
.p8-diagram-enterprise{grid-template-columns:repeat(3,minmax(0,1fr))}
.p8-diagram-forces{grid-template-columns:repeat(2,minmax(0,1fr))}
@media(min-width:1001px){.p8-diagram-twin li:not(:last-child):after,.p8-diagram-economy li:not(:last-child):after,.p8-diagram-commercial li:not(:last-child):after,.p8-diagram-evidence li:not(:last-child):after{content:"→";position:absolute;right:-12px;top:40%;z-index:1;color:#285e4c;font-weight:bold;background:#fffdf6;border-radius:50%;padding:0 2px}}
.p8-diagram-twin li:nth-child(1),.p8-diagram-evidence li:nth-child(1){border-top-color:#b39859}
.p8-diagram-commercial li:last-child,.p8-diagram-forces li:last-child{background:#dce7d8;border-top-color:#214b39}
.p8-model-note{border-left:3px solid #b39859;padding:8px 12px;background:#f6f0df;color:#465444;font-size:.95rem}
.p8-context-link{display:inline-block;min-height:44px;padding:10px 0;font-weight:650}
.p8-membership{margin:30px 0;scroll-margin-top:110px}
.p8-membership-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px}
.p8-membership-grid article{padding:14px;background:#edf0e4;border-top:2px solid #78927b}
.p8-membership-grid article h3{margin:0 0 6px}
.p5-main .p54-news .p8-public-atlas .p54-atlas-art,.p5-main .p54-news .p8-public-atlas figcaption{max-width:none;width:100%;margin-inline:0}
.p8-public-atlas .atlas-overview-strip{gap:8px;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));text-align:center}
.p8-public-atlas .atlas-overview-strip strong{display:block}
.p54-news .p8-public-atlas .p54-map-labels a{white-space:normal;overflow-wrap:anywhere;align-items:stretch;text-align:left}
.p8-public-atlas .p54-map-labels .p55-map-chip{box-shadow:0 3px 0 #c2c7a9,0 6px 0 #e4e0cd,0 7px 9px #25352c30;padding:7px 8px;font-size:clamp(.8rem,1.1vw,1.02rem)}
.p8-public-atlas .p55-map-chip .atlas-map-count{font-size:.72rem;line-height:1.2}
.p8-map-date{display:block;font-size:.69rem;margin-top:3px;font-weight:500;line-height:1.2}
.p8-extra-industries{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:8px;padding:8px 0}
.p8-extra-industries a{padding:10px;border:1px solid #b9c9b5;background:#f8f7ee;min-height:44px}
@media screen and (min-width:1050px){.p5-main .p54-news .p64-atlas-layout{grid-template-columns:minmax(0,63fr) minmax(0,37fr);gap:20px;align-items:start}}
@media screen and (max-width:1049px){.p5-main .p54-news .p64-atlas-layout{grid-template-columns:minmax(0,1fr);gap:16px}.p64-atlas-layout>.p54-atlas,.p64-atlas-layout>.p54-desk{grid-column:1;grid-row:auto}.p5-main .p54-news .p8-public-atlas .p54-atlas-art{max-width:710px}}
@media(max-width:1000px){.p8-utility-shell{grid-template-columns:minmax(0,1fr);gap:3px}.p8-utility{position:static;display:flex;flex-wrap:wrap;gap:5px;padding:0}.p8-utility a{min-height:44px;padding:9px}.p8-diagram{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:550px){.mast a.brand{font-size:34px}.p8-mark{width:32px;height:32px}.p8-mark:after{left:23px;top:1px;box-shadow:-21px 21px 0 -1px #285e4c}.p8-account{margin-left:0}.p8-diagram,.p8-membership-grid{grid-template-columns:1fr}.p8-public-atlas .p54-atlas-art .p54-map-labels{position:static;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;padding:10px 0;pointer-events:auto}.p54-news .p8-public-atlas .p54-map-labels a{position:static;transform:none;max-width:none;width:100%;min-height:44px}.p8-public-atlas .p54-leaders,.p8-public-atlas .p54-map-pin{display:none}.p8-public-atlas .atlas-overview-strip span{font-size:.72rem}}
"""
