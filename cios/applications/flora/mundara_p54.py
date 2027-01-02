"""P5.4 — native presentation of the owner-approved illustrated intelligence.

No independent facts or entitlement decisions live here. All observations are
passed from existing public projections on each render; the only local values
are design geometry, labels, analytical questions and conceptual lenses.
"""
from html import escape as e
from pathlib import Path
from decimal import Decimal

from . import mundara_p5 as p, mundara_p51 as p51, mundara_p53 as p53

U,A,B = p.ROOT,p.AVIATION,p.BANKING

# Representative artwork anchors, not geocoded enterprise facilities.
ATLAS = {
    'aviation': ('Heathrow',(48,74),(25,69)),
    'banking': ('City of London',(75,72),(83,66)),
    'central-government': ('Westminster',(70,76),(72,85)),
    'technology': ('Cambridge',(84,62),(81,55)),
    'telecommunications': ('Manchester',(55,49),(29,43)),
    'energy-utilities': ('North Sea',(82,26),(77,19)),
}
# P8 owner-approved relief artwork: representative anchors, not geocoding.
ATLAS_P8 = {
    'aviation': ('Heathrow',(68,77),(23,81)),
    'banking': ('City of London',(78,76),(78,72)),
    'central-government': ('Westminster',(73,78),(72,90)),
    'technology': ('Cambridge',(78,65),(72,53)),
    'telecommunications': ('Manchester',(57,54),(27,43)),
    'energy-utilities': ('North Sea',(78,29),(74,22)),
}
# Compact visible atlas names; the full industry name remains the link's accessible name.
ATLAS_LABELS = {
    'aviation': 'Aviation',
    'banking': 'Banking',
    'central-government': 'Government',
    'technology': 'Technology',
    'telecommunications': 'Telecoms',
    'energy-utilities': 'Energy',
}
IDENTITIES = {
    'natwest': ('#76537b','A customer bank, powered by scale','Explore eligible reported banking economics alongside separately disclosed technology and service relationships.','UK-focused banking group'),
    'barclays': ('#367f9f','Knowledge at the point of work','Two different AI-assisted tasks illustrate how knowledge and workflow routing may change; wider adoption remains unestablished.','Diversified banking and investment banking'),
    'nationwide': ('#a63f49','Member economics, not shareholder returns','Follow the society’s reported income, costs and capital within the retained consolidated reporting scope.','Member-owned building society'),
    'british-airways': ('#294d72','Continuity is an operating discipline','A disclosed continuity-planning case distinguishes production recovery capability from future integration.','Network airline'),
    'heathrow': ('#70608b','A connected passenger experience','Explore the scope of eligible passenger-facing and separately disclosed back-office work, without inferring a single integrated programme.','Airport operator'),
}
# Qualitative interpretation of exact existing disclosures. A lens is rendered
# only if its specific identifier/financial line is eligible on this request.
LENSES = {
    'natwest': (
        ('AI collaboration','Access to technology and expertise','Customer announcement','r2-customer-natwest-openai',False),
        ('IT change management','Incident, problem, change and configuration','Historical supplier case','r2-platform-snow-natwest-case',False),
        ('Merchant payments','Tyl engineering and rollout','Scoped supplier case','r2-service-cognizant-natwest-tyl',False)),
    'barclays': (
        ('Knowledge assistance','Internal assistant for knowledge work','Supplier-described','r2-customer-barclays-claude',False),
        ('Global Markets','A separate email-routing use case','Supplier-described','r2-customer-barclays-claude',False),
        ('Wider rollout','Future coverage, not current deployment','Proposed','r2-customer-barclays-claude',True)),
    'nationwide': (
        ('Member relationships','Shares and deposits','Reported balance-sheet measure','member_shares',False),
        ('Financial intermediation','Net interest income','Reported annual measure','net_interest_income',False),
        ('Financial resilience','Capital ratio','Reported prudential measure','cet1_ratio',False)),
    'british-airways': (
        ('Continuity records','Operational teams’ continuity information','Delivered application, supplier-reported','r2-service-ntt-british-airways',False),
        ('IT disaster recovery','A production recovery module','Delivered module, supplier-reported','r2-service-ntt-british-airways',False),
        ('Connection between modules','Integration with continuity records','Future work','r2-service-ntt-british-airways',True)),
    'heathrow': (
        ('Passenger communications','Targeted communications · Marketing Cloud','Supplier-described','r2-platform-salesforce-heathrow-heathrow',False),
        ('Passenger enquiries','Service handling · Service Cloud','Supplier-described','r2-platform-salesforce-heathrow-heathrow',False),
        ('Airport retail','Commerce Cloud · integration lead Capgemini','Supplier-described','r2-platform-salesforce-heathrow-heathrow',False),
        ('Finance & HR analytics','Oracle Fusion Data Intelligence · separate programme','Supplier-described selection','r2-platform-oracle-heathrow-case',False)),
}
PROFILE_WATCH = {
    'natwest': (('From collaboration to delivery','Look for implementation milestones, defined coverage and measured outcomes.'),('A changing operating cost base','Watch comparable reporting periods and quantified productivity evidence.')),
    'barclays': (('Adoption and coverage','Watch for independently documented deployment across named teams.'),('Outcome measurement','Seek measured service, accuracy or productivity outcomes rather than deployment assumptions.')),
    'nationwide': (('Member value and financial performance','Monitor like-for-like income, funding and service measures.'),('Operational and technology change','Seek primary evidence of any specific technology capability; financial measurements alone do not establish it.')),
    'british-airways': (('From records to integration','Look for evidence that the proposed connection has been completed.'),('Operational resilience','Seek comparable recovery measures and operating coverage; no performance improvement is established.')),
    'heathrow': (('Passenger experience','Watch for current scope, expiry or renewal evidence and measurable service outcomes.'),('Back-office analytics','Seek implementation status and realised outcomes for the separately reported finance and HR programme.')),
}
METRICS = {'natwest':(('peer_income','pbt','peer_cet1'),('peer_income','pbt')),
           'nationwide':(('total_income','pretax','cet1_ratio'),('net_interest_income','pretax'))}


def esc(value):
    return e(str(value),quote=True)


def art(name, alt, *, eager=False):
    return p51.image('p54-'+name, alt, eager=eager)


def atlas(names, targets, active, filter_url, explored=frozenset(), *, intro="", counts=None, links="", dates=None):
    lines,pins,banners,extra=[],[],[],[]
    public = bool(intro)
    geometry = ATLAS_P8 if public else ATLAS
    for key in targets:
        current=' aria-current="page"' if active==key else ''
        visit_class = ' class="atlas-explored"' if key in explored else ''
        visit_label = ' · marked explored' if key in explored else ''
        count = (counts or {}).get(key)
        count_id = 'atlas-map-count-'+key
        count_copy = f'<small id="{esc(count_id)}" class="atlas-map-count">{count[0]} profiles · {count[1]} detailed</small>' if count is not None else ''
        description = f' aria-describedby="{esc(count_id)}"' if count is not None else ''
        when = (dates or {}).get(key)
        date_copy = (f'<time class="p8-map-date" datetime="{when.isoformat()}">{when:%d %b %Y} disclosure</time>'
                     if when else '<span class="p8-map-date">No dated disclosure</span>') if public else ''
        link = f'<a{visit_class} href="{esc(filter_url(key))}"{current}{description} aria-label="{esc(names[key]+visit_label)}"'
        chip = f'<span class="p55-map-chip">{esc(ATLAS_LABELS.get(key,names[key]))}{count_copy}{date_copy}</span></a>'
        if key not in geometry:
            # Added industries stay discoverable without inventing a place.
            extra.append(link+'>'+chip)
            continue
        _city,point,label=geometry[key]
        px,py=point; lx,ly=label
        lines.append(f'<line x1="{lx}" y1="{ly}" x2="{px}" y2="{py}" stroke="#385141" stroke-width="1.2" vector-effect="non-scaling-stroke"/>')
        pins.append(f'<span class="p54-map-pin" style="left:{px}%;top:{py}%" aria-hidden="true"></span>')
        label_limit=2*min(lx,100-lx)-2
        banners.append(link+f' style="left:{lx}%;top:{ly}%;--p54-label-limit:{label_limit}%">'+chip)
    more = ('<nav class="p8-extra-industries" aria-label="Other industries">'+''.join(extra)+'</nav>') if extra else ''
    asset = 'p8-atlas' if public else 'p54-atlas'
    layout = ' p8-public-atlas' if public else ''
    return (f'<figure class="p53-atlas p54-atlas{layout}">'+intro+'<div class="p54-atlas-art">'
            f'<img src="/mundara/art/{asset}" width="1122" height="1402" alt="Illustrated relief atlas of the UK with cities, ports, airports and energy infrastructure" decoding="async">'
            '<svg class="p54-leaders" viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">'+''.join(lines)+'</svg>'+''.join(pins)
            +'<nav aria-label="Explore news by industry" class="p54-map-labels">'+''.join(banners)+'</nav></div>'+more
            +'<figcaption>Illustrated representative centres, not an exhaustive or to-scale location map. '
            +('Counts describe eligible knowledge depth; dates are latest eligible publications, not integration dates. ' if public else '')
            +'<a href="/mundara/uk">All industries</a>'+links+'</figcaption></figure>')


def news_front(entries, stories, names, targets, industry, filter_url, context, *, personal='', preferences='', coming='', archive='', atlas_intro='', atlas_desk='', explored=frozenset(), atlas_counts=None, atlas_links='', atlas_dates=None):
    """All retained editorial entries, in one image-free desk.

    Existing story routes and chronology are supplied by the editorial owner.
    """
    from . import mundara_experience as x
    latest=max((item[0] for item in entries),default=None)
    values={story.title:story for story in stories}
    cards=[]
    for i,(when,_art,title,summary,sector,route,destination) in enumerate(entries):
        story=values.get(title)
        when_label=when.strftime('%d %B %Y')
        heading='h2' if not i else 'h3'
        value=(f'<div class="p54-headline-stat">{esc(story.value)}</div><small>{esc(story.basis)}</small>'
               if story and story.value else '')
        cards.append(f'<article class="p54-news-item {"p51-news-lead p54-featured" if not i else "p54-compact"}">'
                     f'<div><time datetime="{when.isoformat()}">{when_label} · {esc(sector)}</time>'
                     f'<{heading}>{x._link(route,title)}</{heading}>'
                     + (f'<p>{esc(summary)}</p>{value}' if not i else '')
                     + f'<div class="p54-story-links">{x._link(destination,"Explore the context")}</div></div>'
                     + (f'<div class="p54-compact-stat">{value}</div>' if i and value else '')+'</article>')
    heading=names[industry] if industry else 'Published developments'
    return ('<section class="p54-news"><header class="p54-news-heading"><div><h1>Insight Atlas</h1>'
            '<p>Explore the industries shaping the UK — and what’s changing.</p></div><p class="p54-note">'
            +(f'Latest reviewed publication in this news archive: <strong>{latest:%d %B %Y}</strong><br>' if latest else '')
            +'Reviewed research, not live news.</p></header><div class="p53-news-atlas p54-news-layout'
            +(' p64-atlas-layout' if atlas_intro else '')+'">'
            +atlas(names,targets,industry,filter_url,explored,intro=atlas_intro,counts=atlas_counts,links=atlas_links,dates=atlas_dates)
            +f'<section class="p54-desk">'+atlas_desk+f'<div class="p54-desk-head"><h2>{esc(heading)}</h2>'
            +(x._link('/','All reviewed news') if industry else '')+'</div>'+context
            +'<div class="p54-desk-stories">'+(''.join(cards) or '<p>No eligible reviewed developments for this industry in the retained editions. Explore its connected intelligence above.</p>')
            +'</div></section></div>'+personal+preferences+'<section id="upcoming">'+coming+'</section>'+archive+'</section>')


def directory_card(name,path,image,role,qualifier):
    from .mundara_twin_certification import directory_status
    # No invented enterprise illustration or huge placeholder for a limited profile.
    picture=p51.image(image,f'{name} interpretive artwork') if image else ''
    variant='' if image else ' p56-compact-card'
    return (f'<article class="p54-enterprise-card p52-enterprise{variant}" data-enterprise="{esc(path)}">'
            f'<a class="p54-card-hit" href="{esc(path)}">{picture}<div class="p54-card-content"><h3>{esc(name)}</h3><p>{esc(role)}</p>'
            f'<div class="p54-card-foot"><span>{esc(qualifier)}</span><span>Explore →</span></div>{directory_status(path)}</div></a></article>')


def directory_group(group, cards, *, description=''):
    if not cards:
        return ''
    return (f'<section class="p54-role-group"><h2>{esc(group)}</h2>'
            + (f'<p>{esc(description)}</p>' if description else '')
            + '<div class="p54-gallery">'+''.join(cards)+'</div></section>')


def coverage_candidates(names, *, gaps=()):
    # Candidate names are already retained research identities. Role gaps
    # describe absent coverage and never invent an enterprise/profile.
    entries = ''.join('<li>'+esc(name)+'</li>' for name in names)
    missing = ''.join('<li>'+esc(gap)+'</li>' for gap in gaps)
    return ('<details class="p52-coverage p56-directory-gaps"><summary>Research candidates · not yet connected</summary>'
            + ('<p>Names below have no currently eligible public profile here. A research candidate is not a verified enterprise profile.</p>' if entries else '<p>Additional operating roles need evidence-admitted research before profiles can be connected.</p>')
            + (f'<ul>{entries}</ul>' if entries else '')
            + (f'<h3>Priority coverage gaps</h3><ul>{missing}</ul>' if missing else '')+'</details>'
            if entries or missing else '')


def directory(parent):
    """Role-based directory; research maturity never separates peer cards."""
    from .mundara_growth_evidence import published_records
    from .supabase_identity import public_read
    aviation=parent==A
    groups={'Airlines':[], 'Airports':[]} if aviation else {'Banks':[], 'Building societies':[], 'Specialist lenders':[]}
    reference=('easyJet',p.EASYJET,'easyjet','Point-to-point airline and packaged travel') if aviation else ('Lloyds Banking Group',p.LLOYDS,'lloyds','Diversified UK banking group')
    card = directory_card
    name,path,img,role=reference
    groups['Airlines' if aviation else 'Banks'].append(card(name,path,img,role,'Reference enterprise · established journey'))
    from .mundara_p6_enterprises import directory_qualifier
    available=p53.available(parent)
    for path,profile,records,lines in available:
        slug=path.rsplit('/',1)[-1]
        qualifier='Partial profile · financial statements and disclosures' if lines and records else 'Partial profile · financial statements' if lines else 'Partial profile · scoped disclosures'
        qualifier=directory_qualifier(path,records,qualifier)
        group='Building societies' if profile.group=='Mutuals' else profile.group
        role=IDENTITIES[slug][3] if slug in IDENTITIES else (records[0]['title']+' · '+records[0]['period'] if records else group)
        groups.setdefault(group,[]).append(card(profile.name,path,'p54-'+slug if slug in IDENTITIES else None,role,qualifier))
    from .mundara_p510 import scope_map
    title='Enterprises in aviation' if aviation else 'Enterprises in banking and wider financial services'
    body=(f'<div class="p54-directory"><header class="p54-heading"><p class="kicker">{"Commercial Aviation" if aviation else "Banking"}</p>'
          f'<h1>{title}</h1><p>Explore the industry by operating role. Established journeys and partial profiles are identified separately; the directory is not a market ranking.</p></header>')
    row = None
    if aviation:
        with public_read():
            row=published_records().get('ej-dhl')
    body+=scope_map(parent, {**groups, **({'Ground services': (row,)} if row else {})})
    for group,cards in groups.items():
        body+=directory_group(group,cards)
    proof=''
    if aviation:
        if row:
            body+='<section class="p54-role-group"><h2>Ground services</h2><article class="p54-supplier"><p class="kicker">Reviewed supplier relationship</p><h3>'+p.link(p.EASYJET,'inside','dhl',text=row.organisation)+'</h3><p>'+esc(row.summary)+'</p><small>'+esc(row.published)+' · '+esc(row.stage)+'</small><p>'+p.link(p.EASYJET,'inside','dhl',text='Explore disclosed relationship →')+'</p></article></section>'
            proof=p.read_evidence(p.EASYJET,'dhl','partners')[1]
    pending=list(dict.fromkeys([profile.name for path,profile in p53.PROFILES.items() if profile.parent==parent and path not in {row[0] for row in available}]+list(p53.PENDING.get(parent, ()))))
    body+='<details class="p52-coverage"><summary>Industry coverage and comparison limits</summary><p>Scoped reviews are not completed enterprise twins. Matched reporting scope and measures are not established for all participants; no synthetic rankings.</p></details>'
    gaps=('Network and regional airline business models', 'Independent maintenance and aircraft leasing') if aviation else ('Brokerage, custody and independent servicing', 'Private credit and additional contrasting financial-services models')
    body+=coverage_candidates(pending,gaps=gaps)
    return body+p51.related(parent,'landscape','enterprises')+'</div>',proof


# P5.5 artwork and concepts are presentation only. Operating roles are not a
# partition of a reported market measure; tile sizes deliberately remain equal.
ROLE_MOSAICS = {
    A: (
        ('Commit capacity', 'Aircraft, slots, airports, crew and facilities.', 'airports'),
        ('Convert demand', 'Schedule, fares, yield, load factor and ancillary income.', 'distribution'),
        ('Deliver the journey', 'Turnaround, ground handling, engineering and passenger service.', 'fleet-maintenance'),
        ('Recover & reinvest', 'Disruption recovery, cash flow, maintenance and long-term asset economics.', 'fuel-cost'),
    ),
    B: (
        ('Funding', 'Household and business deposits, savings and wholesale funding.', 'funding-lending'),
        ('Lending', 'Mortgage and business credit origination, underwriting and servicing.', 'funding-lending'),
        ('Payments & services', 'Transactions, fraud checks, settlement and financial services.', 'payments-settlement'),
        ('Returns & resilience', 'Income, operating costs, impairment, capital and risk oversight.', 'risk-resilience'),
    ),
    U + '/central-government': (
        ('Policy & spending', 'Mandates, outcomes, funding authority and appropriations.', None),
        ('Public service delivery', 'Departments, delivery bodies and services for citizens.', None),
        ('Digital operations', 'People, platforms, service design and suppliers.', None),
        ('Outcomes & assurance', 'Public outcomes, compliance, monitoring and regulation.', None),
    ),
    U + '/technology': (
        ('Infrastructure', 'Chips, data centres, cloud and connectivity.', None),
        ('Platforms & products', 'Software, data, applications and AI capabilities.', None),
        ('Implementation', 'Systems integration, cybersecurity, services and channels.', None),
        ('Use & value', 'Adoption, skills and operating outcomes in customer industries.', None),
    ),
    U + '/telecommunications': (
        ('Build networks', 'Fibre, mobile spectrum and network capacity.', None),
        ('Wholesale access', 'Access to shared infrastructure and network assurance.', None),
        ('Retail & business', 'Customer connectivity and enterprise propositions.', None),
        ('Service & reinvestment', 'Take-up, reliability, operating cost and cash generation.', None),
    ),
    U + '/energy': (
        ('Generate & procure', 'Power generation and supply arrangements.', None),
        ('Build capacity', 'Transmission, distribution and connections investment.', None),
        ('Deliver & balance', 'Network operations, system operation and balancing demand.', None),
        ('Use & flexibility', 'Customer energy use, demand flexibility and resilience.', None),
    ),
}
ROLE_ART_SLUG = {path:path.rsplit('/',1)[-1] for path in ROLE_MOSAICS}
GVA_ART = {sic:'p55-gva-'+sic for sic in 'CFGHIJKLMNPQ'}
GVA_ART.update({'O':'warm-government','D':'energy'})


def role_mosaic(path):
    """Interpretive equal-area operating model; no market shares or new evidence."""
    rows=ROLE_MOSAICS.get(path)
    if not rows:return ''
    slug=ROLE_ART_SLUG[path]
    buttons=[];panels=[]
    for i,(label,description,topic) in enumerate(rows):
        key=f'role-{i}'
        first=i==0
        asset=f'p55-role-{slug}-{i}'
        buttons.append(f'<button class="p54-role-tile" type="button" data-p54-choice="{key}" aria-pressed="{str(first).lower()}">'
                       f'<img src="/mundara/art/{asset}" alt="" width="439" height="439" loading="lazy" decoding="async"><span>{esc(label)}</span></button>')
        panels.append(f'<div class="p54-role-detail" data-p54-panel="{key}"'+('' if first else ' hidden')+
                      f'><div><h3>{esc(label)}</h3><p>{esc(description)}</p></div>'+
                      '<div class="p56-role-links">'+p.link(path,'inside',topic,text='Explore inside')+p.link(path,'landscape','enterprises',text='Explore enterprises')+'</div></div>')
    return ('<section class="p51-stages" data-view-family="roles"><div class="p54-role-patchwork" data-p54-select>'
            f'<h2>{esc("The funding-to-returns model" if path == B else "How the industry works")}</h2><p>Operating roles · equal-sized tiles, not market shares.</p>'
            '<div class="p54-role-grid" role="group" aria-label="Illustrated operating roles">'+''.join(buttons)+'</div>'
            '<div class="p54-role-selection" aria-live="polite">'+''.join(panels)+'</div>'
            '<p class="p54-note">Interpretive watercolour · select a role to explore its context. These four mechanisms complement the economic structure.</p></div></section>')


def _treemap(rows,x,y,w,h):
    """Binary partition: exact proportional areas for the published weights."""
    if not rows:return []
    if len(rows)==1:return [(rows[0],x,y,w,h)]
    total=sum(r['weight_per_thousand'] for r in rows)
    if not total:return []
    i=0; accumulated=0
    while i<len(rows)-1 and (accumulated+rows[i]['weight_per_thousand']<=total/2 or i==0):
        accumulated+=rows[i]['weight_per_thousand']; i+=1
    part=accumulated/total
    if w*1.92>=h:
        return _treemap(rows[:i],x,y,w*part,h)+_treemap(rows[i:],x+w*part,y,w*(1-part),h)
    return _treemap(rows[:i],x,y,w,h*part)+_treemap(rows[i:],x,y+h*part,w,h*(1-part))


COLORS={'services':('#315944','#426c55','#5c7e60','#6d8769','#3c6150','#568178','#718d6c','#284f43','#617558','#79916d','#668777','#416b70','#58776b','#587166'),
        'production':('#416478','#54788a','#81a0a7','#64878d'),'construction':('#ad8b58',),'agriculture':('#879766',)}
SECTOR_ROUTES={'K':(B,'Banking'),'H':(A,'Commercial Aviation'),'O':(U+'/central-government','Central Government'),
               'J':(U+'/telecommunications','Telecommunications'),'D':(U+'/energy','Energy & Utilities'),'M':(U+'/technology','Technology')}


def mosaic(districts, year):
    from . import mundara_experience as x
    groups=[(key,label,sorted([r for r in districts if r['sic'] in codes],key=lambda r:-r['weight_per_thousand'])) for key,label,codes in x.OUTPUT_GROUPS]
    total=sum(r['weight_per_thousand'] for r in districts)
    if total<=0:return '<p>No eligible GVA weights are currently available.</p>'
    service_height=sum(r['weight_per_thousand'] for r in groups[0][2])/total*100
    tiles=[]; key_buttons=[]; details=[]; xx=0
    for idx,(key,label,rows) in enumerate(groups):
        weight=sum(r['weight_per_thousand'] for r in rows)
        if not weight:continue
        if key=='services':
            rects=_treemap(rows,0,0,100,service_height)
        else:
            width=(weight/total*100)/(100-service_height)*100
            rects=_treemap(rows,xx,service_height,width,100-service_height);xx+=width
        selected='true' if idx==0 else 'false'
        key_buttons.append(f'<button type="button" data-p54-choice="{key}" aria-pressed="{selected}"><span class="p54-swatch" style="background:{COLORS[key][0]}"></span>{esc(label)}<strong>{weight/10:.1f}%</strong></button>')
        mini=[]
        for n,(r,px,py,w,h) in enumerate(rects):
            sic=r['sic']; share=r['weight_per_thousand']/10; title=r['label']
            short={'J':'Information & comms','O':'Public admin','I':'Hospitality','R':'Arts','H':'Transport','S':'Other','E':'Water & waste'}.get(sic,title)
            tiny=' p54-tiny' if w<8 or h<11 else ''
            color=COLORS[key][n % len(COLORS[key])]
            scene=GVA_ART.get(sic)
            illustration=(f'<img class="p55-gva-art" src="/mundara/art/{scene}" alt="" loading="lazy" decoding="async">' if scene else '')
            tiles.append(f'<button type="button" class="p54-tree-tile{tiny}" data-p54-choice="{sic}" data-group="{key}" data-weight="{r["weight_per_thousand"]}" aria-pressed="false" title="{esc(title)} · {share:.1f}%" aria-label="{esc(title)} {share:.1f} percent" style="left:{px:.8f}%;top:{py:.8f}%;width:{w:.8f}%;height:{h:.8f}%;--tile:{color}">{illustration}<span>{esc(short)}</span><strong>{share:.1f}%</strong></button>')
            mini.append(f'<div class="p54-mini-row"><button type="button" data-p54-choice="{sic}" data-group="{key}" aria-pressed="false">{esc(title)}</button><b>{share:.1f}%</b><span><i style="width:{r["weight_per_thousand"]/weight*100:.7f}%"></i></span></div>')
            # Native routes must resolve through the existing Place registry.
            route=SECTOR_ROUTES.get(sic)
            if sic=="O":route=(x.connected.GOV,"Central Government")
            elif sic=="J":route=(x.TELECOM,"Telecommunications")
            elif sic=="D":route=(x.ENERGY,"Energy & Utilities")
            elif sic=="M":route=(x.connected.TECH,"Technology")
            related=(x._link(route[0],f'Explore {route[1]} as a related industry →') if route and route[0] in x.PLACES else '')
            details.append(f'<div class="p54-detail" data-p54-panel="{sic}" hidden><p class="kicker">SIC {esc(sic)} · {esc(year)}</p><h3>{esc(title)} · {share:.1f}%</h3><p>{esc(r.get("share_scope") or "UK GVA share; broader than any related Groe industry.")}</p>{related}<p>'+x._link(x._topic_url('landscape',key),'Explore the broader output group')+'</p></div>')
        details.append(f'<div class="p54-detail" data-p54-panel="{key}"'+('' if idx==0 else ' hidden')+f'><h3>{esc(label)} · {weight/10:.1f}%</h3><div class="p54-mini-lines">'+''.join(mini)+'</div><p>'+x._link(x._topic_url('landscape',key),'Explore the output group')+'</p></div>')
    return ('<section class="p52-output p54-mosaic" id="structure" data-p54-select><h2>Where Britain creates value</h2>'
            f'<p>Each district is sized by its published share of {esc(year)} UK GVA. Select a sector to explore its context. Watercolours are interpretive; small or unillustrated districts retain their proportional area.</p>'
            '<div class="p54-econ-grid"><div class="p54-treemap" role="group" aria-label="Proportional UK gross value added mosaic">'+''.join(tiles)+'</div>'
            '<div class="p54-group-key" aria-label="Select output group">'+''.join(key_buttons)+'</div></div>'
            +''.join(details)+f'<p class="p54-note">Geometry normalised to the sum of the published rounded SIC weights ({total/10:.1f}%); labels retain the reported shares. Related Groe industries are narrower than their SIC section. Current basic prices, SIC 2007.</p></section>')


def fiscal_charts(rows):
    from .mundara_fiscal import MEASURES,YEARS
    from . import mundara_experience as x, mundara_warm as w
    if not rows:return '<section><h2>Public finances over time</h2><p>Fiscal observations are currently unavailable.</p></section>', ''
    first='deficit' if 'deficit' in rows else next(iter(rows))
    buttons=[];charts=[];proof=[]
    for key,measure in MEASURES.items():
        if key not in rows:continue
        vals,src=rows[key]
        buttons.append(f'<button type="button" data-p54-choice="{key}" aria-pressed="{str(key==first).lower()}">{esc(measure.title)}</button>')
        peak=max(abs(v) for v in vals) or Decimal(1)
        mixed=any(v<0 for v in vals)
        bars=[];year_details=[]
        for j,(year,value) in enumerate(zip(YEARS,vals)):
            selected=j==len(vals)-1
            change=value-vals[j-1] if j else None
            movement=(f'<p><strong>{"+" if change>=0 else "−"}£{abs(change):,.1f}bn</strong> vs {YEARS[j-1]}</p>' if change is not None else '')
            year_details.append(f'<div class="p54-fiscal-head" data-p54-panel="{year}"'+('' if selected else ' hidden')+f'><div><p class="kicker">{esc(measure.title)} · {year}</p><div class="p54-big">£{value:,.1f}bn</div><small>{esc(measure.basis)} · current prices</small></div>{movement}</div>')
            height=abs(value)/peak*(42 if mixed else 86)
            bars.append(f'<button type="button" data-p54-choice="{year}" aria-pressed="{str(selected).lower()}" aria-label="{year}: £{value:,.1f} billion" data-value="{value}" class="p54-column {"p54-negative" if value<0 else ""}" style="--amount:{height:.6f}%"><span class="p54-column-value">{value:,.1f}</span><span class="p54-column-bar" ></span><span class="p54-column-year">{year}</span></button>')
        charts.append(f'<div data-p54-panel="{key}"'+('' if key==first else ' hidden')+'><div data-p54-select>'+''.join(year_details)+f'<div class="p54-chart-area {"p54-signed" if mixed else ""}" aria-label="{esc(measure.title)} · £bn · {esc(measure.basis)}">'+''.join(bars)+'</div></div>'
                      f'<p class="p54-note">£bn · Select a year to inspect its reported observation. {esc(measure.definition)}</p><p class="p54-note">'+x._link(src['url'],f'ONS {measure.series}')+' · '+esc(src['publication_date'])+' · '+x._link(w._fiscal_url(key),'Explore fiscal history →')+'</p></div>')
        proof.append(f'<p>{esc(measure.title)} · {esc(measure.series)} · {esc(src["publication_date"])} · {esc(measure.basis)} · '+x._link(src['url'],src['title'])+f'<br>Reviewed revision <code>{esc(src["original_sha256"])}</code></p>')
    return ('<section class="p54-section p52-fiscal-first" data-p54-select><h2>Public finances over time</h2><p>Compare retained annual observations on the same measure.</p><div class="p54-choice-bar">' + ''.join(buttons)+'</div>'+''.join(charts)+'<p class="p54-note">Nominal GDP at market prices is not GVA at basic prices. Debt is a December stock; spending and borrowing are flows. Taxes and NICs are only part of receipts.</p></section>',''.join(proof))


def national_accounts_table(data):
    """Same reviewed country extract as the mosaic, now readable in Groe.
    The caller must apply the existing exact presentation fingerprint gate.
    """
    districts = sorted(data['districts'], key=lambda row: row['sic'])
    total = sum(row['weight_per_thousand'] for row in districts)
    related = {
        'H': ((A, 'Commercial Aviation'),),
        'K': ((B, 'Banking'),),
        'J': ((U + '/technology', 'Technology'), (U + '/telecommunications', 'Telecommunications')),
    }
    rows = []
    for row in districts:
        links = ' · '.join(p.link(path, 'landscape', text=label)
                           for path, label in related.get(row['sic'], ()))
        rows.append(f'<tr data-sic="{esc(row["sic"])}" data-weight="{row["weight_per_thousand"]}">'
                    f'<td>{esc(row["sic"])}</td><th scope="row">{esc(row["label"])}'
                    + (f'<small class="p74-related">{links}</small>' if links else '')
                    + f'</th><td>{row["weight_per_thousand"]/10:.1f}%</td></tr>')
    return ('<details id="national-accounts" class="p74-national-accounts"><summary>All 20 national-accounts sectors</summary>'
            '<p>GVA is output less the goods and services used to produce it, not company revenue or GDP at market prices. '
            f'{esc(data["display_total"])} at current basic prices in {esc(data["year"])}. '
            'SIC 2007 matches these data; section U (extraterritorial activity) is outside the domestic denominator. '
            'Real estate includes imputed owner-occupier rents.</p>'
            '<table><caption>UK GVA shares · published weights divided by ten</caption>'
            '<thead><tr><th scope="col">Section</th><th scope="col">Industry</th><th scope="col">Share</th></tr></thead>'
            '<tbody>'+''.join(rows)+'</tbody></table>'
            f'<p>Displayed rounded section shares total {total/10:.1f}%; table values are not normalised. '
            'The proportional mosaic normalises geometry only. The retained source note gives a different rounded total; '
            'the exact original file is not archived, so the discrepancy is retained for review. '
            'Industry links open narrower, sometimes overlapping research perimeters rather than representing an allocation of section GVA. '
            'No unsupported sub-sector share, employment or growth estimates are shown.</p>'
            '<p>ONS data: Crown copyright, Open Government Licence. See Sources &amp; evidence for the retained reporting basis.</p></details>')


def economy():
    from . import mundara_experience as x, visual_v2, leadership_agenda as agenda
    from .mundara_fiscal import observations
    data=visual_v2.basis()
    source='<p>Pinned native national-accounts extract; original source file bytes were not archived. This is retained reviewed presentation data, not a new Source admission.</p><ul>'+''.join('<li>'+x._link(row['url'],row['title'])+' · '+esc(row.get('publication_date') or 'Publication date not retained')+' · '+esc(row.get('locator',''))+'<br>'+esc(row.get('limitation',''))+'</li>' for row in data['sources'])+'</ul>'
    from . import mundara_p57
    from dataclasses import replace
    reviewed=agenda.fingerprint(data)==agenda._pins().get('existing_economy')
    fiscal=observations()
    plot,proof=fiscal_charts(fiscal)
    executive=mundara_p57.country(data,reviewed,fiscal)
    borrowing_proof=''
    if 'deficit' in fiscal:
        _, src=fiscal['deficit']
        borrowing_proof=(f'<p>{x._link(src["url"],src["title"])} · {esc(src["publication_date"])}'
                         f' · series J5II; 2025 calendar-year flow, public sector excluding public sector banks.'
                         f'<br>Reviewed revision <code>{esc(src["original_sha256"])}</code></p>')
    executive=replace(executive,proof=source+borrowing_proof)
    artwork=('<figure class="p55-economy-panorama"><img src="/mundara/art/p55-economy-panorama" alt="Interpretive watercolour of the British economy" width="1938" height="812" loading="eager" decoding="async"></figure>'
             if reviewed else '')
    lead_class=' p51-lead' if artwork else ''
    body=(f'<div class="p54-economy"><header class="p54-econ-head p57-country-head{lead_class}" data-composition="country">'
          '<div><p class="kicker">United Kingdom</p><h1>The UK economy</h1>'
          f'<h2>{esc(executive.headline)}</h2><p>{esc(executive.copy)}</p></div>'
          +artwork+'</header>')
    body+=mundara_p57.strip(executive)
    if reviewed:
        year=data['year']
        body+=mosaic(data['districts'],year)+national_accounts_table(data)+'<p class="p54-note">Retained reviewed national-accounts extract; original source bytes were not archived. See Sources &amp; evidence for the reporting basis and limitations.</p>'
    from .mundara_p55_intelligence import brief
    from .mundara_p6_experience import country_value_flow
    body+=country_value_flow()+brief(U)+plot+'<div class="p54-native-row">'+p.link(U,'landscape','industries',text='Explore UK industries →')+'</div>'+p51.related(U,'landscape','economy',exclude=(p.url(U,'landscape','industries'),))+'</div>'
    return body,source+proof


def _latest(lines,metric):
    return max((pair for pair in lines if pair[0].metric==metric),key=lambda pair:pair[0].fiscal_year,default=None)


def _amount(fact):
    value=Decimal(fact.value)
    if fact.unit=='GBP millions':
        if abs(value)>=1000:
            formatted=f'{value/1000:,.3f}'.rstrip('0').rstrip('.')
            return f'£{formatted}bn'
        return f'£{value:,}m'
    if fact.unit=='%':return f'{value}%'
    return f'{value:,} {fact.unit}'


def _financial_context(slug,lines):
    if slug not in METRICS:
        return '<p class="p54-note">No eligible comparable enterprise financial observations in this scoped profile. The intelligence below is disclosure-led.</p>'
    metrics,compare=METRICS[slug]
    cards=[]
    for metric in metrics:
        pair=_latest(lines,metric)
        if pair:
            line,fact=pair
            from .mundara_p6_experience import metric_explainer
            cards.append(f'<div class="p54-metric"><div class="p54-big">{esc(_amount(fact))}</div><b>{esc(fact.text)}</b><small>{esc(fact.period)} · {esc(fact.basis)}<br>{esc(fact.scope)}</small>'
                         + metric_explainer(metric,_amount(fact),scope=fact.scope,period=fact.period) + '</div>')
    body='<div class="p54-profile-metrics">'+''.join(cards)+'</div>' if cards else '<p>No eligible selected financial measures are currently available.</p>'
    plots=[]
    for metric in compare:
        pairs=sorted((pair for pair in lines if pair[0].metric==metric),key=lambda pair:pair[0].fiscal_year)[-2:]
        if len(pairs)<2:continue
        (l1,f1),(l2,f2)=pairs
        if (f1.unit,f1.basis)!=(f2.unit,f2.basis) or min(f1.value,f2.value)<0:continue
        # Nationwide's reported duration/perimeter differ. Preserve both exact
        # observations but do not label the result a like-for-like trend.
        matched=f1.scope==f2.scope and l1.period.kind==l2.period.kind and abs((l1.period.end-l1.period.start).days-(l2.period.end-l2.period.start).days)<=1
        maximum=max(f1.value,f2.value) or Decimal(1)
        bars=''.join(f'<div class="p54-compare-row"><span>{line.fiscal_year}</span><div class="p54-compare-track"><i style="width:{fact.value/maximum*100:.8f}%"></i></div><b>{esc(_amount(fact))}</b></div><small>{esc(fact.period)} · {esc(fact.scope)}</small>' for line,fact in pairs)
        plots.append(f'<div class="p54-comparison-plot"><h3>{esc(f2.text)}</h3><p class="p54-note">{"Comparable reported periods" if matched else "Reported periods — not like-for-like; perimeter and/or duration differ"}</p>{bars}</div>')
    if plots:body+='<section class="p54-section"><h2>Reported measures in context</h2><div class="p54-comparison">'+''.join(plots)+'</div></section>'
    return body


def _profile_lenses(slug,records,lines):
    found={r['id']:r for r in records}; result=[]
    for title,description,status,key,future in LENSES[slug]:
        row=found.get(key)
        pair=_latest(lines,key)
        if row:
            detail=(f'<h3>{esc(title)}</h3><p>{esc(description)}</p><p><strong>Disclosed context:</strong> {esc(row["title"])}</p><p>{esc(row["summary"])}</p>'
                    f'<p class="p54-note">{esc(row["perimeter"])} · {esc(row["period"])} · Retained {esc(row["retrieved"])}</p>'+p53.source_row(row))
        elif pair:
            _,fact=pair
            detail=f'<h3>{esc(fact.text)} · {esc(_amount(fact))}</h3><p>{esc(fact.scope)} · {esc(fact.period)} · {esc(fact.basis)}</p>'+p53.financial_line(*pair)
        else:continue
        result.append((title,description,status,future,detail))
    return result


def _profile_model(lenses,heading):
    if not lenses:return '<section class="p54-section"><h2>'+esc(heading)+'</h2><p>No eligible disclosure supports the selected operating lenses.</p></section>'
    buttons=[];panels=[]
    for i,(title,description,status,future,detail) in enumerate(lenses):
        buttons.append(f'<button type="button" class="p54-model-node {"p54-proposed" if future else ""}" data-p54-choice="lens-{i}" aria-pressed="{str(i==0).lower()}"><strong>{esc(title)}</strong><span>{esc(description)}</span><small>{esc(status)}</small></button>')
        panels.append(f'<div class="p54-detail" data-p54-panel="lens-{i}"'+('' if i==0 else ' hidden')+f'><p class="kicker">{esc(status)}</p>{detail}</div>')
    return ('<section class="p54-section"><h2>'+esc(heading)+'</h2><p class="p54-note">Select a lens to inspect the precise scope of its eligible evidence. These disclosures do not establish one integrated estate.</p><div class="p54-model-grid">'+''.join(buttons)+'</div>'+''.join(panels)+'</section>')


MODEL_HEAD={'natwest':'Distinct disclosed operating relationships','barclays':'Two disclosed uses, one future ambition','nationwide':'The member model','british-airways':'Continuity and recovery','heathrow':'Passenger and back-office workflows'}
INSIDE_HEAD={'nationwide':'How the member model works','heathrow':'How the airport serves passengers','british-airways':'How continuity is organised'}
def profile(path,view):
    """Five distinct scoped identities; retain the same evidence/route owner."""
    from . import mundara_experience as x
    item=p53.PROFILES[path];slug=path.rsplit('/',1)[-1]
    records,lines=p53.evidence(item)
    accent,headline,lead,_=IDENTITIES[slug]
    title={'landscape':'Overview','inside':'Inside','forces':"What’s changing"}[view]
    heading=headline if view=='landscape' else INSIDE_HEAD.get(slug,'How the work is changing') if view=='inside' else 'What to monitor next'
    eligible=bool(records or lines)
    expected={lens[3] for lens in LENSES[slug] if lens[3].startswith('r2-')}
    if expected and not expected.issubset({r['id'] for r in records}):
        lead='Explore the currently eligible disclosed context. Other scoped disclosures are unavailable and must not be inferred.'
    body=(f'<div class="p54-profile" data-p54-profile="{slug}" style="--brand-accent:{accent}"><header class="p54-profile-lede"><div><p class="kicker">{esc(item.name)} · {esc(title)}</p><h1>{esc(heading if eligible else item.name)}</h1></div><div>'
          +f'<p>{esc(lead) if eligible else "No eligible scoped evidence is currently available."}</p><small>Scoped research profile · not a completed enterprise twin</small></div></header>')
    if not eligible:
        return body+p.link(item.parent,'landscape','enterprises',text='All industry enterprises')+'</div>',''
    from .mundara_p71_coverage import panel
    lenses=_profile_lenses(slug,records,lines)
    from .mundara_p73_depth import render as role_depth
    exploration = role_depth(path,view,records,lines)
    if view in ('landscape','inside'):
        body+='<div data-p54-select><figure class="p54-profile-hero"><div class="p54-picture">'+art(slug,f'{item.name} interpretive brand and business scene',eager=True)
        if view=='inside' and lenses:
            body+=f'<div class="p54-art-lenses" style="--lens-count:{len(lenses)}">'+''.join(f'<button type="button" data-p54-choice="lens-{i}" aria-pressed="{str(i==0).lower()}">{esc(lens[0])}</button>' for i,lens in enumerate(lenses))+'</div>'
        body+='</div><figcaption>Interpretive artwork · not a photograph or verified physical asset map.'+(' Select a lens to inspect disclosed context.' if view=='inside' else '')+'</figcaption></figure>'
        if view=='landscape':body+=_financial_context(slug,lines)+exploration
        body+=_profile_model(lenses,MODEL_HEAD[slug])+'</div>'
        if view=='inside':body+=exploration
        if view=='inside' and not records:body+='<p class="p54-note">Only financial disclosures are connected here; enterprise-specific operational and technology implementation is not established.</p>'
    else:
        body+=exploration
        body+='<section class="p54-section"><h2>Analytical questions</h2><p>Watch conditions, not verified changes or buying signals.</p><div class="p54-watch-grid">'+''.join(f'<article><p class="kicker">Hypothesis / monitoring</p><h3>{esc(t)}</h3><p>{esc(q)}</p></article>' for t,q in PROFILE_WATCH[slug])+'</div></section>'
        # External forces are contextual hypotheses, not claims of enterprise effects.
        topics=('funding-lending','technology-ecosystem','risk-resilience') if item.parent==B else ('fuel-cost','distribution','capacity-mechanism')
        qs=(('political','Which policy decisions could alter the operating context?',topics[2]),('economic','Which reported economic measures are sensitive to cost and demand?',topics[0]),('social','How might service expectations affect operating priorities?',topics[1]),('technological','Which disclosed workflow has measured outcomes?',topics[1]),('legal','Which obligations affect the relevant control mechanism?',topics[2]),('environmental','Where could resource constraints change operating economics?',topics[0]))
        body+='<section class="p54-section"><h2>External forces · PESTLE</h2><div class="p54-watch-grid">'+''.join(f'<article><h3>{esc(factor.title())}</h3><p>{esc(question)}</p>{p.link(item.parent,"inside",topic,text="Explore operating mechanism")} · {p.link(item.parent,"forces",factor,text="Industry context")}</article>' for factor,question,topic in qs)+'</div></section>'
        body+='<section class="p54-section"><h2>SWOT · analytical hypotheses</h2><div class="p54-watch-grid">'+''.join(f'<article><h3>{label}</h3><p>{question}</p></article>' for label,question in (('Strengths','Which currently eligible disclosures establish a capability or financial resource?'),('Weaknesses','Which gaps in coverage, integration or measured outcomes remain unresolved?'),('Opportunities','Which external changes warrant testing against the operating mechanisms?'),('Threats','Which cost, demand or control changes could affect the reported context?')))+'</div><p class="p54-note">Questions to test against evidence, not rated findings.</p></section>'
    body+='<div class="p54-native-row">'+p.link(path,'inside' if view=='landscape' else 'landscape',text='Explore inside →' if view=='landscape' else 'Overview →')+p.link(item.parent,'landscape','enterprises',text='All industry enterprises')+'</div>'
    if view=='landscape':
        from .mundara_p55_intelligence import brief
        body+=brief(path)
    body+=panel(records,lines,path=path,view=view)
    # Full eligible evidence remains inspectable in the native body and rail.
    body+='<div id="p71-reviewed-evidence"></div>'
    proof=''
    for row in records:
        body+='<div class="p54-source-row">'+p.row_summary(row)
        if view=='forces' and row['id'] in p53.WATCH:
            body+='<p><strong>What to monitor:</strong> '+esc(p53.WATCH[row['id']])+'</p>'
        provider=next((provider for provider,identifier in item.relationships if identifier==row['id']),None)
        if provider and x.connected.TECH+'/'+provider in x.PLACES:
            body+='<p>'+x._link(x.connected.TECH+'/'+provider,'Explore '+x.PLACES[x.connected.TECH+'/'+provider].title)+'</p>'
        detail=p53.source_row(row); proof+=detail
        body+='<details class="p53-source-line"><summary>Source and reporting basis</summary>'+detail+'</details></div>'
    if lines:
        typed=''.join(p53.financial_line(line,fact) for line,fact in lines)
        body+='<details><summary>Eligible financial statement lines and reporting basis</summary>'+typed+'</details>'
        proof+=typed if view=='landscape' else p.link(path,'landscape',text='Financial statements with exact reporting periods and source details')
    topics=(('funding-lending','Funding and lending'),('payments-settlement','Payments and settlement'),('technology-ecosystem','Technology ecosystem')) if item.parent==B else (('capacity-mechanism','Capacity mechanism'),('distribution','Customer and distribution'),('fleet-maintenance','Fleet and maintenance'))
    body+='<section class="p54-section"><h2>Explore the industry context</h2><div class="p54-native-row">'+''.join(p.link(item.parent,'inside',topic,text=label) for topic,label in topics)+p.link(item.parent,'forces',text='Industry PESTLE and evidence-qualified SWOT')+'</div></section></div>'
    return body,proof


STYLE=Path(__file__).with_name('mundara_art').joinpath('p54.css').read_text(encoding='utf-8')
SCRIPT="""<script>
(function(){
 // Stateless local controls for server-rendered eligible content. No data fetch,
 // authorisation, client fact cache or alternate router.
 document.querySelectorAll('[data-p54-select]').forEach(root=>{
  const controls=()=>Array.from(root.querySelectorAll('[data-p54-choice]')).filter(b=>b.closest('[data-p54-select]')===root);
  const panels=()=>Array.from(root.querySelectorAll('[data-p54-panel]')).filter(b=>b.parentElement.closest('[data-p54-select]')===root);
  root.addEventListener('click',event=>{
   const button=event.target.closest('[data-p54-choice]');
   if(!button||button.closest('[data-p54-select]')!==root)return;
   const key=button.dataset.p54Choice,group=button.dataset.group;
   panels().forEach(panel=>panel.hidden=panel.dataset.p54Panel!==key);
   controls().forEach(control=>control.setAttribute('aria-pressed',String(control.dataset.p54Choice===key || Boolean(group&&control.dataset.p54Choice===group))));
   if(button.closest('.p54-art-lenses')){
    const panel=panels().find(p=>p.dataset.p54Panel===key);
    if(panel)panel.scrollIntoView({block:'nearest'});
   }
  });
 });
})();
</script>"""
