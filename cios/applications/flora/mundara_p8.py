"""Groe beta visual explainability; presentation only, never admission or permissions."""
from html import escape

METHOD = '/mundara/how-mundara-knows'
MEMBERSHIP = METHOD + '#membership'
TOPICS = (('twin',
  'The living Digital Twin',
  'A picture of a business that grows as we learn more.',
  'Four illustrated layers: original documents, connected facts, an enterprise and its wider environment.',
  'Imagine being able to see how a business works, from the people who run it to the systems it relies on. '
  'Groe builds that picture from published information and adds to it when new information has been checked '
  'and is ready to use. You can follow connections rather than start a new search every time.',
  ('Find the evidence|Start with a report, announcement or another reliable source.',
   'Record what it tells us|Keep the fact, its date and where it came from.',
   'Connect the pieces|Build on what we already know about the business.',
   'Show the picture|Explore how the pieces fit together, with source links.'),
  'A Twin is never a perfect copy of a business. If we don’t know something, we leave that gap visible.',
  '/mundara/uk?topic=industries',
  'Explore the UK industries'),
 ('economy',
  'The connected UK economy',
  'See the big picture, then go deeper.',
  'A connected British landscape showing industry, services, transport, energy and communities.',
  'No industry operates on its own. Banks provide finance, energy companies power the economy, and '
  'technology supports almost every business. Start with the UK as a whole, explore an industry, then move '
  'into the individual organisations you’re interested in.',
  ('UK economy|How is the economy performing?',
   'Industries|Who makes up each part of it?',
   'Enterprises|How do individual businesses operate?'),
  'Figures are shown with their reporting period and units. The picture is illustrative, not a map of '
  'economic size. Industry classifications do not by themselves prove that two businesses trade with each '
  'other.',
  '/mundara/uk?topic=economy',
  'Explore the UK economy'),
 ('enterprise',
  'Inside an enterprise',
  'Understand what makes a business tick.',
  'Illustrated enterprise cutaway showing people, services, buildings and systems.',
  'Who makes the decisions? Where does the money come from, and where does it go? What are the most '
  'important activities, and which suppliers and technology help deliver them? Groe brings these questions '
  'together so you can understand the business, not just read about it.',
  ('Leadership|Who makes decisions?',
   'Customers|Who does the business serve?',
   'Operations|How does it deliver?',
   'Economics|How does it earn and spend money?',
   'Technology|Which systems and data matter?',
   'Suppliers|Which partners help it operate?'),
  'Some businesses are better documented than others. We show what we have evidence for rather than fill the '
  'gaps with guesses.',
  '/mundara/uk/banking?view=inside',
  'See inside UK banking'),
 ('forces',
  'What’s changing',
  'Spot the forces that could change a business.',
  'A business surrounded by changing weather, infrastructure, government, technology and communities.',
  'Interest rates, new rules, customer behaviour and technology can all change the way an industry works. '
  'Groe looks at these outside forces and asks how they might affect a particular organisation — and whether '
  'there is evidence that it is responding. We use PESTLE to group outside pressures and SWOT to consider a '
  'business’s strengths, weaknesses, opportunities and threats.',
  ('Outside pressures|Politics, the economy, society, technology, law and the environment.',
   'Business strengths and weaknesses|What helps this organisation adapt, and what might hold it back?',
   'Possible effects|Which parts of the business could be affected?',
   'Response|What has the organisation actually announced or done?'),
  'A pressure is not proof that a business will act. We distinguish what has happened from what might '
  'happen.',
  '/mundara/uk?view=forces',
  'Explore the forces shaping the UK'),
 ('commercial',
  'From insight to a decision',
  'Turn business understanding into better questions.',
  'An illustrated bridge from a wider ecosystem to business decision-making.',
  'Knowing that a business is under pressure is useful. Knowing why, where and who is affected is much more '
  'useful. Groe helps you investigate what might need to change, then find the evidence you would need '
  'before deciding what to do next.',
  ('Notice a change|What has happened?',
   'Ask a better question|Which part of the business could be affected?',
   'Test the idea|What evidence would support or challenge it?',
   'Decide what to do|Make an informed decision in your own workspace.'),
  'A possible opportunity is not a confirmed buying decision. Research helps you investigate; it does not '
  'make that decision for you. Existing workspace permissions still apply to private commercial work.',
  '/mundara/compare',
  'Compare businesses'),
 ('evidence',
  'How we know',
  'See the evidence behind what you read.',
  'Illustrated research desk with documents, evidence notes and a connected landscape.',
  'We want you to be able to check our work. Where a figure comes from, what period it covers and when it '
  'was published all matter. When a new source changes our understanding, we can update what we show. If a '
  'source is withdrawn or information conflicts, we keep that uncertainty visible.',
  ('Original source|Where did this information come from?',
   'Date and period|When was it published, and what time does it cover?',
   'What it says|Is this a reported fact, someone’s claim or our interpretation?',
   'Keep it current|Does newer information change the picture?'),
  'A recently published item is not necessarily new knowledge. We do not claim a change simply because its '
  'date is newer. If newer information replaces an earlier figure, or a source can no longer be used, what '
  'we show may change.',
  '/',
  'Return to the Insight Atlas'))


def account(verified):
    """Display only the state already known by the native shell."""
    if verified:
        return ('<div class="p8-account" aria-label="Access state"><span>Signed in</span>'
                f'<a href="{MEMBERSHIP}">Explore membership</a></div>')
    return ('<div class="p8-account" aria-label="Access state"><span>Public / Free</span>'
            f'<a href="{MEMBERSHIP}">Explore membership</a></div>')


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
    return f'<a class="p8-explain-link" href="{METHOD}#{fragment}">How this works</a>'


def utility(body, current):
    """Keep the existing reading rail only where it helps orientation. The Atlas owns its full width."""
    if current == "/" or 'id="p5-context"' in body:
        return body
    if current == METHOD:
        nav = ('<a class="p8-explain-link" href="#content" aria-current="page">Overview</a>'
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
            '<figcaption>Illustration of the idea, rather than a real business.</figcaption></figure>'
            f'<p class="p8-model-intro">{escape(intro)}</p>'
            f'<ol class="p8-diagram p8-diagram-{key}" aria-label="{escape(title,quote=True)} how it works">{diagram}</ol>'
            f'<p class="p8-model-note">{escape(note)}</p><p><a class="p8-context-link" href="{escape(url,quote=True)}">{escape(label)} →</a></p></article>')
    return ''.join(sections)


PLANS = (
    ('free', 'Free', '£0', 'Explore', 'Understand the world around a business.',
     ('Public Insight Atlas and dated intelligence',
      'UK, industry and enterprise landscapes',
      'Public operating models, forces and evidence links',
      'Browse without an account')),
    ('standard', 'Standard', '£60', 'Investigate', 'Turn understanding into deeper research.',
     ('Everything in Free',
      'Deeper enterprise and industry analysis and comparisons',
      'Supplier, contract and transformation programme research',
      'Personal research, saved investigations and watchlists')),
    ('premium', 'Premium', '£120', 'Act', 'Turn insight into a commercial strategy.',
     ('Everything in Standard',
      'Commercial Foresight and opportunity discovery',
      'Shape, Pursue and Close strategic opportunities',
      'My Opportunities, Pipeline and commercial workspace tools')),
)


def membership():
    """Public commercial proposition within the existing authorised Explained route."""
    from . import mundara_experience as x
    cards = []
    for key, name, price, outcome, description, benefits in PLANS:
        state = 'Available now' if key == 'free' else 'Proposed plan'
        items = ''.join(f'<li>{escape(benefit)}</li>' for benefit in benefits)
        action = ('<a class="p8-membership-cta" href="/mundara/uk">Explore free</a>' if key == 'free'
                  else '<p class="p8-membership-pending">Not yet available for purchase</p>')
        cards.append(f'<article class="p8-plan p8-plan-{key}" data-membership-plan="{key}">'
                     f'<p class="p8-plan-state">{state}</p><h3>{escape(name)}</h3>'
                     f'<p class="p8-plan-price"><strong>{escape(price)}</strong><span> / month</span></p>'
                     f'<h4>{escape(outcome)}</h4><p>{escape(description)}</p>'
                     f'<ul>{items}</ul>{action}</article>')
    return ('<section id="membership" class="p8-membership p8-membership-page" tabindex="-1" aria-labelledby="membership-title">'
            '<a class="p8-membership-back" href="/">← Insight Atlas</a>'
            '<header class="p8-membership-intro"><h2 id="membership-title">Explore membership</h2>'
            '<p>Choose how far you want to take your intelligence — from exploring the economy '
            'to investigating businesses and pursuing opportunities.</p>'
            '<p class="p8-membership-notice">Free is available now. Standard and Premium are proposed '
            'monthly memberships; paid tiers and subscription checkout are not enabled. VAT treatment is to be confirmed.</p></header>'
            '<section class="p8-membership-grid" aria-label="Compare membership plans">' + ''.join(cards) + '</section>'
            '<section class="p8-membership-foot"><h3>One intelligence foundation</h3>'
            '<p>Every plan is built around evidence. Public information and its sources stay accessible. '
            'Personal and commercial features require an authorised account and the appropriate workspace permissions. '
            'The proposed plans do not change your existing access.</p>'
            + ('<p>You are signed in. Your current access is unchanged.</p>' if x.signed_in() else
               '<p><a href="/auth/sign-in">Sign in to an existing account</a></p>') +
            '<p><a href="/mundara/how-mundara-knows">How Groe builds its intelligence</a></p></section></section>')


STYLE = """
/* P8.1 logo A: the connected orbit replaces the o, inheriting header ink
   on both the dark screen mast and the light print mast. */
.mast a.brand{display:inline-flex;align-items:center;gap:0;font:700 36px/.9 Georgia,serif;letter-spacing:-2.5px;color:inherit;white-space:nowrap}
.p8-mark{width:21px;height:21px;display:inline-block;flex:none;position:relative;color:inherit;border:2px solid currentColor;border-radius:50%;margin:0 1px;transform:translateY(1px) rotate(-18deg)}
.p8-mark:before{content:"";position:absolute;inset:3px;border:1px solid currentColor;border-radius:50% 50% 36% 50%;transform:rotate(45deg)}
.p8-mark:after{content:"";position:absolute;width:6px;height:6px;background:#ddc181;border-radius:50%;right:-1px;top:0;box-shadow:-14px 14px 0 -1px currentColor}
.p8-account{margin-left:auto;display:flex;gap:6px 12px;align-items:center;flex-wrap:wrap;font-size:.8rem;color:inherit}
.p8-account span{background:#e8eddf;color:#284735;border:1px solid #bacbb4;border-radius:24px;padding:5px 9px;white-space:nowrap;font-weight:650}
.p8-account a{padding:7px 2px;color:inherit}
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
/* Focused membership view within the existing Explained route. Without :has,
   the normal fragment scroll still reaches the same accessible pricing section. */
@supports selector(:has(*)){
  .atlas-method:has(> #membership:target)>:not(#membership){display:none}
  .p8-utility-shell:has(.atlas-method>#membership:target){display:block}
  .p8-utility-shell:has(.atlas-method>#membership:target)>.p8-utility{display:none}
  .atlas-method:has(> #membership:target){max-width:none}
}
.p8-membership-page{max-width:1120px;margin:0 auto;padding:clamp(16px,3vw,40px)}
.p8-membership-back{display:inline-flex;align-items:center;min-height:44px;color:#214b39;font-weight:650}
.p8-membership-intro{max-width:76ch;margin:10px 0 28px}
.atlas-method .p8-membership-intro h2{font:clamp(2.4rem,5vw,4rem)/1.06 Georgia,serif;color:#214b39;margin:0 0 12px}
.p8-membership-intro>p{font-size:1.08rem;line-height:1.55}
.p8-membership-notice{padding:10px 14px;background:#f6f0df;border-left:3px solid #b39859}
.p8-membership-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:clamp(12px,2vw,24px);align-items:stretch}
.p8-membership-grid .p8-plan{min-width:0;display:flex;flex-direction:column;gap:10px;padding:clamp(16px,2.5vw,28px);background:#f8f7ef;border:1px solid #c7d0c0;border-top:4px solid #78927b;border-radius:5px;overflow-wrap:anywhere}
.p8-membership-grid .p8-plan-standard{background:#edf0e4;border-top-color:#507858}
.p8-membership-grid .p8-plan-premium{background:#e3eadc;border-top-color:#214b39}
.p8-plan-state{font-size:.8rem;font-weight:650;color:#456247;margin:0}
.atlas-method .p8-plan h3{font:1.8rem Georgia,serif;color:#214b39;margin:0}
.p8-plan .p8-plan-price{margin:0 0 8px;line-height:1.15;color:#214b39}
.p8-plan-price strong{font:700 clamp(2.25rem,4.5vw,3.35rem)/1 Georgia,serif;letter-spacing:-1px}
.p8-plan-price span{font-size:.9rem;white-space:nowrap}
.p8-plan h4{margin:0;color:#214b39;font:1.25rem Georgia,serif}
.p8-plan>p:not(.p8-plan-price):not(.p8-plan-state){margin:0;line-height:1.45}
.p8-plan ul{padding:0 0 0 1.2em;margin:8px 0 18px;display:grid;gap:9px;line-height:1.43}
.p8-plan .p8-membership-cta,.p8-plan .p8-membership-pending{display:flex;align-items:center;justify-content:center;text-align:center;min-height:44px;padding:10px 12px;border-radius:4px;margin-top:auto!important;font-weight:650}
.p8-membership-cta{background:#214b39;color:#fff;text-decoration:none}
.p8-membership-pending{border:1px solid #78927b;color:#3b5a43;font-size:.83rem}
.p8-membership-foot{border-top:1px solid #b9c9b5;margin:32px 0 0;padding-top:18px;max-width:85ch;line-height:1.55}
.p8-membership-page a:focus-visible{outline:3px solid #a77b30;outline-offset:3px}
@media(max-width:880px){.p8-membership-grid{grid-template-columns:1fr;gap:14px}.p8-plan-price strong{font-size:2.7rem}}
.p5-main .p54-news .p8-public-atlas .p54-atlas-art,.p5-main .p54-news .p8-public-atlas figcaption{max-width:none;width:100%;margin-inline:0}
.p8-public-atlas .atlas-overview-strip{gap:8px;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));text-align:center}
.p8-public-atlas .atlas-overview-strip strong{display:block}
.p54-news .p8-public-atlas .p54-map-labels a{white-space:normal;overflow-wrap:anywhere;align-items:stretch;text-align:left}
.p8-public-atlas .p54-map-labels .p55-map-chip{box-shadow:0 3px 0 #c2c7a9,0 6px 0 #e4e0cd,0 7px 9px #25352c30;padding:7px 8px;font-size:clamp(.8rem,1.1vw,1.02rem)}
.p8-public-atlas .p55-map-chip .atlas-map-count{font-size:.72rem;line-height:1.2}
.p8-map-date{display:block;font-size:.69rem;margin-top:3px;font-weight:500;line-height:1.2}
.p8-extra-industries{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:8px;padding:8px 0}
.p8-extra-industries a{padding:10px;border:1px solid #b9c9b5;background:#f8f7ee;min-height:44px}
@media screen and (min-width:1050px){.p5-main .p54-news .p64-atlas-layout{grid-template-columns:minmax(0,67fr) minmax(0,33fr);gap:clamp(18px,2.4vw,36px);align-items:start}}
@media screen and (max-width:1049px){.p5-main .p54-news .p64-atlas-layout{grid-template-columns:minmax(0,1fr);gap:16px}.p64-atlas-layout>.p54-atlas,.p64-atlas-layout>.p54-desk{grid-column:1;grid-row:auto}.p5-main .p54-news .p8-public-atlas .p54-atlas-art{max-width:none}}
@media(max-width:1000px){.p8-utility-shell{grid-template-columns:minmax(0,1fr);gap:3px}.p8-utility{position:static;display:flex;flex-wrap:wrap;gap:5px;padding:0}.p8-utility a{min-height:44px;padding:9px}.p8-diagram{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:550px){.mast a.brand{font-size:31px}.p8-mark{width:19px;height:19px}.p8-mark:after{width:5px;height:5px;box-shadow:-12px 12px 0 -1px currentColor}.p8-account{margin-left:0}.p8-diagram,.p8-membership-grid{grid-template-columns:1fr}.p8-public-atlas .p54-atlas-art .p54-map-labels{position:static;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;padding:10px 0;pointer-events:auto}.p54-news .p8-public-atlas .p54-map-labels a{position:static;transform:none;max-width:none;width:100%;min-height:44px}.p8-public-atlas .p54-leaders,.p8-public-atlas .p54-map-pin{display:none}.p8-public-atlas .atlas-overview-strip span{font-size:.72rem}}
"""
