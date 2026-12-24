"""P5.1 native reading compositions. All quantitative/dated claims are read
from existing eligible projections; the diagrams are analytical models."""
from html import escape as e
from pathlib import Path
import json
import re
from decimal import Decimal

from . import mundara_p5 as p
from .supabase_identity import public_read

A, B, E, L, U = p.AVIATION, p.BANKING, p.EASYJET, p.LLOYDS, p.ROOT
EDGES = json.loads(Path(__file__).with_name('mundara_p51_edges.json').read_text())
FORCE_PATHS = json.loads(Path(__file__).with_name('mundara_p51_force_paths.json').read_text())
MECHANISMS = json.loads(Path(__file__).with_name('mundara_p51_mechanisms.json').read_text())

# Each process/architecture is a qualitative model: no assertion of deployment.
# Stage captions express the specific test at that junction.
DEEP = {
 (A,'airports'): ('comparison','Different gateways, different markets','Airport stand & gate|Ground handling|Airline dispatch|Air traffic|Departure & recovery','Comparable CAA Table 1 airport rows are not available in the eligible projection. UK traffic is a different reporting perimeter.'),
 (A,'capacity-mechanism'): ('mechanism','From permission to flown seats','Consent|Usable runway & slots|Aircraft rotations|Scheduled seats|Delivered journeys','Consent is not usable slots; scheduled seats are not passengers or delivered flights.'),
 (A,'fleet-maintenance'): ('architecture','Fleet availability becomes productive time','Fleet & financing|Airworthiness|Scheduled maintenance|Crew & spare capacity|Available aircraft',''),
 (A,'distribution'): ('process','Demand becomes revenue','Search & discovery|Pricing|Direct or indirect booking|Ancillary sale|Delivered travel',''),
 (A,'fuel-cost'): ('financial','Where operating costs consume margin','Yield & volume|Fuel and hedging|Non-fuel operating costs|Financing|Net return',''),
 (B,'funding-lending'): ('architecture','Balance-sheet economic engine','Deposits & wholesale funding|New asset origination|Pricing & credit|Earnings & capital','New mortgage origination is a flow; outstanding mortgages are a stock. Matched peer origination is not established.'),
 (B,'payments-settlement'): ('process','Following a payment','Customer initiates|Authentication & fraud controls|Clearing|Settlement|Confirmation & reconciliation','Clearing calculates obligations; settlement discharges them.'),
 (B,'risk-resilience'): ('architecture','Risk mechanisms','Credit risk|Funding & liquidity|Capital|Operational continuity|Conduct',''),
 (B,'technology-ecosystem'): ('architecture','Technology layers','Customer channels|Core banking|Data & cloud|Payments & control|Engineering',''),
 (E,'airline'): ('process','A day in the operating system','Network & schedule|Flight preparation|Maintenance|Customer operations|Fly & recover',''),
 (E,'turnaround'): ('mechanism','How the mechanism works','Arrival & stand|Parallel ground tasks|Boarding & readiness|Departure & recovery','Released minutes are not automatically cash savings or an additional flight.'),
 (E,'holidays'): ('process','The holiday value chain','Search & package sale|Airline capacity|Accommodation|Travel service|Package contribution','Holidays contribution is not airline-only operating profit.'),
 (E,'economics'): ('financial','Two businesses, different profit drivers','Capacity & yield|Airline costs|Holidays contribution|Liquidity & investment','Matched eligible full-year ROCE/EBIT is unavailable in this read projection; do not substitute prototype values.'),
 (E,'leadership'): ('leadership','Strategic decisions','Network & fleet|Portfolio|Capital & returns|Reliability & customer','Named accountability is shown only when retained evidence establishes it.'),
 (E,'technology-change'): ('architecture','Disclosed areas and economic tests','Planning|Disruption recovery|Customer service|Ground operations','Deployment does not establish measured operating benefit.'),
 (E,'suppliers'): ('register','Disclosed relationships','Existing work|Term and expiry|New awards|Value','Unknown dates or values are not evidence of a buying decision.'),
 (E,'dhl'): ('relationship','Relationship evidence','Ground handling|Turnaround dependency|Contract scope','No inference of open buying intent or an unsupported exact expiry.'),
 (L,'retail'): ('process','Operating mechanism','Customer relationship|Origination & decisioning|Technology|Economics','New lending is not outstanding mortgage stock.'),
 (L,'commercial'): ('process','From business relationship to income','Business customer|Lending|Payments & FX|Cash management|Returns',''),
 (L,'insurance'): ('process','The customer and service model','Workplace pensions|Protection|Wealth & investments|Technology & partners','Insurance earnings have a different basis to deposit-funded lending.'),
 (L,'origination'): ('mechanism','How the mechanism works','Customer application|Underwriting & decision|Offer & completion|Servicing & returns','Approval is not completion; released hours are not realised savings.'),
 (L,'economics'): ('financial','Where business profit is created','Income|Operating costs|Impairment|Underlying profit|Statutory reconciliation','Underlying and statutory results are not interchangeable.'),
 (L,'leadership'): ('leadership','Strategy in context','Connected finance|Simplification|Capital and returns|Transformation','Named accountability requires scoped evidence.'),
 (L,'technology-change'): ('architecture','Technology layers','Customer channels|Core platforms|Data & cloud|Workplace AI|Controls',''),
 (L,'ai-value'): ('mechanism','How the mechanism works','Capability|Workflow adoption|Measured outcome|Net benefit','Gross capacity or expected benefit is not reported net benefit.'),
 (L,'suppliers'): ('register','Disclosed relationships','In delivery|Contract term|Provider role|Commercial activity','The relationship stage is not buying intent.'),
 (L,'microsoft'): ('relationship','Relationship evidence','Workplace tools|Security|Scoped adoption|Measured benefit','Disclosure does not establish universal rollout or realised savings.'),
}

def image(art, alt='Conceptual watercolour', *, eager=False):
    # Intelligence does not depend on an illustration finishing a network request.
    loading = 'eager' if eager else 'lazy'
    return f'<img class="p51-art" src="/mundara/art/{e(art,quote=True)}" alt="{e(alt,quote=True)}" loading="{loading}" decoding="async">'

def lead(title, thesis, copy, art, action='', *, kind='overview'):
    # The country economy is a named navigation destination. Retain its
    # editorial thesis as a subtitle instead of replacing the page heading.
    heading=(f'<h1>{e(title)}</h1><p class="p52-thesis">{e(thesis)}</p>' if kind=='country'
             else f'<p class="kicker">{e(title)}</p><h1>{e(thesis)}</h1>')
    return (f'<header class="p51-lead" data-composition="{e(kind,quote=True)}"><div>{heading}'
            f'<p>{e(copy)}</p>{action}</div>{image(art)}</header>')

def stages(title, values, *, family='process', note='Conceptual operating model'):
    if isinstance(values,str): values=values.split('|')
    return (f'<section class="p51-stages" data-view-family="{family}"><h2>{e(title)}</h2><p class="p51-note">{e(note)}</p>'
            '<ol>'+''.join(f'<li><strong>{e(v[0])}</strong><p>{e(v[1])}</p></li>' if isinstance(v,(list,tuple)) else f'<li><span>{e(v)}</span></li>' for v in values)+'</ol></section>')

def related(path,view,topic=None, title='Continue exploring', exclude=()):
    links=EDGES.get(p.url(path,view,topic),())
    from .mundara_experience import _link
    links=[(url,label) for url,label in links if url not in exclude]
    return ('<section class="p51-related"><h2>'+e(title)+'</h2><div>'+''.join(_link(url,label) for url,label in links)+'</div></section>') if links else ''

def card_links(path, view, keys):
    return '<div class="p51-cards">'+''.join(f'<article>{p.link(path,view,k)}<p>{e(p.DETAILS[path][k][1])}</p></article>' for k in keys)+'</div>'

def metric_plot(entity, identifier, selections, title):
    """Aligned bars only within the same scoped evidence row and unit.
    No figures survive withdrawal of their source revision."""
    from .mundara_twin_evidence import published_evidence
    from . import mundara_twin_analysis as a
    with public_read():
        row=next((r for r in published_evidence(entity,include_r2=True) if r['id']==identifier),None)
        if not row:return '', ''
        metrics={m['label']:m for m in row['metrics']}
        rows=[metrics[key] for key in selections if key in metrics]
        if len(rows)!=len(selections) or len({m['unit'] for m in rows})!=1:return '', ''
        maximum=max(abs(Decimal(str(m['value']))) for m in rows) or 1
        chart='<section class="p51-chart p52-comparison"><h2>'+e(title)+'</h2><p class="p52-basis">'+e(row['perimeter'])+' · '+e(row['period'])+'</p>'
        if identifier=='easyjet-h126-units' and len(rows)==4 and rows[0]['unit']=='GBP' and all(label in metrics for label in ('Revenue per seat H1 FY25','Headline cost per seat H1 FY25','Revenue per seat H1 FY26','Headline cost per seat H1 FY26')):
            prior=Decimal(str(metrics['Headline cost per seat H1 FY25']['value']))-Decimal(str(metrics['Revenue per seat H1 FY25']['value']))
            current=Decimal(str(metrics['Headline cost per seat H1 FY26']['value']))-Decimal(str(metrics['Revenue per seat H1 FY26']['value']))
            chart+=f'<p class="p52-reading"><strong>£{abs(current):,.2f}</strong> {("cost above revenue" if current>=0 else "revenue above cost")} per seat in H1 FY26<small>£{abs(prior):,.2f} {("cost above revenue" if prior>=0 else "revenue above cost")} in H1 FY25; not like-for-like route economics.</small></p>'
        chart+='<ul class="bars">'
        chart+=''.join(f'<li data-tone="{("cost" if "cost" in m["label"].casefold() else "income")}"><span>{e(m["label"])}</span><meter min="0" max="{maximum}" value="{abs(Decimal(str(m["value"])))}" aria-label="{e(m["label"],quote=True)}"></meter><strong>{e(str(m["value"]))} {e(m["unit"])}</strong></li>' for m in rows)
        return chart+'</ul>'+('<p class="p51-note">Bar lengths show absolute magnitude; values retain their signs.</p>' if any(Decimal(str(m['value']))<0 for m in rows) else '')+'</section>',a.organisation_evidence(entity,row['topic'],include_r2=True,identifiers={identifier})

def airline_charts(*, group=True):
    specs=[('ie1-air-full-year',('Headline profit before tax FY25','Headline profit before tax FY26','Statutory profit before tax FY25','Statutory profit before tax FY26'),'Group operating returns · reported PBT'),
           ('easyjet-h126-units',('Revenue per seat H1 FY25','Headline cost per seat H1 FY25','Revenue per seat H1 FY26','Headline cost per seat H1 FY26'),'Airline revenue and cost per seat'),
           ('ie1-air-holidays',('Headline EBIT H1 FY25','Headline EBIT H1 FY26'),'Holidays headline EBIT')]
    charts=[];sources=[]
    for key,labels,title in specs if group else specs[1:]:
        chart,source=metric_plot('easyjet',key,labels,title)
        if chart:charts.append(chart);sources.append(source)
    return ''.join(charts),''.join(sources)

def reading(path,topic,key):
    # Current source-owned projection. Move chart sources to rail, not duplicated
    # in the principal body. Do not bypass lifecycle or create new facts.
    body, source = p.read_evidence(path,topic,key)
    if path==L and topic=='economics':
        # Existing chart renderer remains available on the finance alias.
        # Its evidence note is moved to the rail by the dedicated chart below.
        from . import mundara_twin_analysis as a
        with public_read():
            old=a._lloyds_finance()
        body=body.removesuffix(old)
        plot, basis=lloyds_chart()
        body=plot+body
        source+=basis
    if path==B and topic=='funding-lending':
        from . import mundara_twin_analysis as a
        with public_read():
            old=a.banking_context('landscape','finance')
        body=body.removesuffix(old)
        source+=old
    return body,source

def lloyds_chart():
    from . import lloyds_gold as g
    with public_read():
        lines=g.economic_lines(g.economic_research('lloyds-h1'))
        groups=(('retail','Retail'),('commercial','Commercial Banking'),('retirement','Insurance, Pensions & Investments'),('central','Equity & Central'))
        selected=[(label,lines[key]) for prefix,label in groups if (key:=f'{prefix}-underlying_profit_before_tax-2026') in lines]
        if not selected:return '', ''
        limit=max(abs(line.value.amount) for _,line in selected) or 1
        chart='<section class="p51-chart"><h2>Where business profit is created</h2><p>H1 2026 · underlying profit before tax · absolute bar lengths, signed values</p><ul class="bars">'+''.join(f'<li><span>{e(label)}</span><meter min="0" max="{limit}" value="{abs(line.value.amount)}"></meter><strong>{e(g.economic_money(line))}</strong></li>' for label,line in selected)+'</ul></section>'
        group=lines.get('group-underlying_profit_before_tax-2026')
        if len(selected)==4 and group:
            from .financial_intelligence.normalisation import SCALE_FACTORS
            subtotal=sum(line.value.amount*SCALE_FACTORS[line.value.scale] for _,line in selected[:3])
            central=selected[3][1]
            chart+=f'<p>Three operating businesses: £{subtotal/Decimal("1e9"):,.3f}bn; equity and central: {e(g.economic_money(central))}; group: {e(g.economic_money(group))}. All underlying PBT on the same H1 basis.</p>'
        return chart,g.economic_source_note([line for _,line in selected]+([group] if group else []))

def reported(body):
    return '<section class="p51-reported"><h2>Reported context</h2>'+ (body or '<p>No eligible measurement or scoped disclosure is available.</p>')+'</section>'

def supplier_register(path):
    from .mundara_twin_evidence import published_evidence
    from .mundara_growth_evidence import published_records
    entity=path.rsplit('/',1)[-1]
    rows=[]
    with public_read():
        for row in published_evidence(entity,include_r2=True):
            if row['topic']!='partners':continue
            rows.append((e(row['title']),row['summary'],row['period'],'No verified end date in this disclosure'))
        if path==E and (record:=published_records().get('ej-dhl')):
            rows.append((p.link(E,'inside','dhl',text=record.organisation),record.summary,record.published,record.end_date or 'Exact end date unavailable'))
    if not rows:return '<p>No eligible measurement or scoped disclosure is available.</p>'
    return '<div class="p51-table-scroll"><table><thead><tr><th scope="col">Disclosed relationship</th><th scope="col">Scope</th><th scope="col">Period or disclosure</th><th scope="col">Term status</th></tr></thead><tbody>'+''.join(f'<tr><th scope="row">{name}</th><td>{e(scope)}</td><td>{e(period)}</td><td>{e(term)}</td></tr>' for name,scope,period,term in rows)+'</tbody></table></div>'

def detail(path,topic):
    title,mechanism,test,key=p.DETAILS[path][topic]
    family,heading,chain,gap=DEEP[path,topic]
    body,source=reading(path,topic,key)
    art=(image(p.MAPS[path][0]) if topic in ('turnaround','origination') else p.topic_art(path,{'finance':'economic','market':'social','operations':'legal','people':'political','technology':'technological','partners':'legal','strategy':'environmental'}[key]))
    intro=f'<header class="p51-detail-title p5-reading"><div><p class="kicker">Analytical mechanism</p><h1>{e(title)}</h1><p>{e(mechanism)}</p></div>{art}</header>'
    stage_detail=MECHANISMS.get(p.url(path,'inside',topic))
    if stage_detail:
        if topic=='capacity-mechanism':stage_detail=stage_detail+[['Scheduled & delivered','Scheduled seats, actual journeys and realised capacity are separately measured.']]
        if topic=='funding-lending':stage_detail=stage_detail+[['Earnings & capital','Income, costs, expected losses and capital constrain returns.']]
        if topic=='commercial':stage_detail=stage_detail+[['Returns','Income after credit risk, operating costs and capital requirements.']]
    model=stages(heading,stage_detail or chain,family=family)
    if family in ('register','relationship'):
        register='<h3>Reported context</h3>'+supplier_register(path) if family=='register' else reported(body)
        model=f'<section class="p51-register" data-view-family="{family}"><h2>{e(heading)}</h2>{register}<h3>How to interpret the disclosure</h3>{stages("Scope and limits",chain,family=family)}</section>'
        body=''
    elif family=='financial':
        model+=reported(body)
        body=''
    elif family=='comparison':
        model='<section class="p51-chart" data-view-family="comparison"><h2>Airport comparison</h2><p>'+e(gap)+'</p><table><thead><tr><th>Measure</th><th>Eligible comparison</th></tr></thead><tbody><tr><td>Annual airport passenger throughput · CAA Table 1</td><td>Not available on matched basis</td></tr></tbody></table></section>'+model
        gap=''
    if path==E and topic in ('economics','holidays','airline'):
        if topic=='economics':plot,basis=airline_charts()
        elif topic=='holidays':plot,basis=metric_plot('easyjet','ie1-air-holidays',('Headline EBIT H1 FY25','Headline EBIT H1 FY26'),'Holidays headline EBIT')
        else:plot,basis=metric_plot('easyjet','easyjet-h126-units',('Revenue per seat H1 FY25','Headline cost per seat H1 FY25','Revenue per seat H1 FY26','Headline cost per seat H1 FY26'),'Airline revenue and cost per seat')
        model=plot+model;source+=basis
    if path==L and topic=='economics':
        plot,basis=metric_plot('lloyds','ie1-bank-cost',('Net income 2025','Net income 2026','Operating costs 2025','Operating costs 2026'),'Group income and operating costs · matched nine months')
        model+=plot;source+=basis
    scenario=p.scenario('margin-shock' if topic=='fuel-cost' else topic)
    from .mundara_experience import _link,_topic_url
    native_view='landscape' if key in ('finance','market') else 'forces' if key=='strategy' else 'inside'
    native=_link(_topic_url(native_view,key,path),'Inspect supporting native intelligence')
    # Keep canonical aliases, rather than embedding their reports as a tail.
    return (intro+model+scenario+(reported(body) if family not in ('register','relationship','financial') else '')
            +f'<section class="p51-watch"><h2>What to watch</h2><p>{e(test)}</p>'+ (f'<p class="p51-gap">{e(gap)}</p>' if gap else '')+f'<p>{native}</p></section>'
            +related(path,'inside',topic, 'Where this connects'),source)

SYSTEMS={
 A: ('The industry is a connected capacity system','Demand|Capacity|Production|Cost|Returns', (('Customer demand','distribution'),('Capacity & airport roles','airports'),('Productive aircraft','fleet-maintenance'),('Cost & returns','fuel-cost'),('Capacity permissions','capacity-mechanism')), ('Airlines','Airports & air navigation','Ground services','Aircraft & maintenance','Travel distribution')),
 B: ('A system of money, relationships and risk','Funding|Assets & origination|Payments|Risk & resilience|Returns & capital', (('Funding and assets','funding-lending'),('Payments & settlement','payments-settlement'),('Risk and resilience','risk-resilience'),('Shared technology','technology-ecosystem')), ('Banks and mutuals','Specialist lenders','Payments & infrastructure','Technology providers','Regulators')),
 E: ('How easyJet turns aircraft time into value','Capacity decision|Aircraft & crew|Turnaround|Delivered flight|Economic return', (('Customer businesses',('airline','holidays')),('A productive aircraft and service system',('turnaround','technology-change','suppliers','dhl')),('Direction and returns',('leadership','economics'))), ()),
 L: ('How customer relationships become returns','Customer relationship|Origination|Service & payments|Controls|Returns', (('Customer businesses',('retail','commercial','insurance')),('Shared service foundations',('origination','technology-change','ai-value','suppliers','microsoft')),('Direction and returns',('leadership','economics'))), ()),
}

def panorama(path):
    art,pins=p.MAPS[path]
    short={'distribution':'Distribution','airports':'Airports','fleet-maintenance':'Fleet','fuel-cost':'Fuel & costs','enterprises':'Enterprises','funding-lending':'Funding','payments-settlement':'Payments','technology-ecosystem':'Technology','risk-resilience':'Risk','airline':'Airline','turnaround':'Turnaround','holidays':'Holidays','retail':'Retail','commercial':'Commercial','technology-change':'Technology'}
    return '<div class="p5-panorama">'+image(art,'Conceptual operating system',eager=True).replace(' loading=', ' width="1672" height="941" loading=',1)+''.join(
       f'<a class="p5-hotspot" style="left:{x}%;top:{y}%" href="{e(p.url(path,"landscape" if k=="enterprises" else "inside",k),quote=True)}">{e(short[k])}</a>' for k,x,y in pins)+'</div>'

def inside(path):
    thesis, sequence, groups, roles=SYSTEMS[path]
    title={A:'Inside commercial aviation',B:'Inside the banking system',E:'Inside easyJet',L:'Inside Lloyds'}[path]
    body=f'<header class="p51-title"><p class="kicker">{e(title)}</p><h1>{e(thesis)}</h1></header>'+panorama(path)
    body+=stages('How the system creates value' if roles else 'Follow a decision through the system',sequence)
    if roles:
        body+='<section><h2>Explore the mechanisms</h2><div class="p51-cards">'+''.join(f'<article><h3>{p.link(path,"inside",k,text=label)}</h3><p>{e(p.DETAILS[path][k][1])}</p></article>' for label,k in groups)+'</div></section>'
        body+=stages('Who makes the system work?',roles,family='roles',note='Participant roles, not a market ranking')
        body+='<p>'+p.link(path,'landscape','enterprises',text='Explore enterprises and participants')+'</p>'
        body+=p.thread_links(path)
        # Connections intentionally absent from the three thread cards are
        # distinct operational questions, not a second copy of the full route list.
        if path==A:
            body+='<section class="p51-related"><h2>Demand and customer behaviour</h2><div>'+p.link(A,'forces','social')+'</div></section>'
        else:
            body+='<section class="p51-related"><h2>Forces and shared technology</h2><div>'+p.link(B,'forces','economic')+p.link(B,'forces','legal')+p.link(B,'forces','technological')+p.link(L,'inside','technology-change',text='Lloyds technology & transformation')+'</div></section>'
    else:
        for label,keys in groups:
            body+=f'<section><h2>{e(label)}</h2>{card_links(path,"inside",keys)}</section>'
        body+=related(path,'inside',title='Follow the connected intelligence')
        from . import mundara_experience as x
        if x.commercial_navigation():
            body+='<p>'+x._link(path+'?view=opportunities','Open commercial intelligence')+'</p>'
    # Preserve legacy canonical topic aliases and commercial evidence in the rail.
    source=''
    with public_read():
        from . import mundara_twin_analysis as a
        if path in (E,L): source=a.organisation_evidence(path.rsplit('/',1)[-1],'inside',include_r2=True)
        else:
            from . import intelligence_presentation as ip
            sector='aviation' if path==A else 'banking'
            source=''.join(ip.render(fact) for key in ('market','operations','technology') for fact in a.statements('',sector,key))
    # Public disclosures previously available on the Inside roots remain
    # reachable in the scoped rail; do not append the entire legacy report.
    from . import mundara_experience as x, mundara_assurance, mundara_r2
    if not x.commercial_navigation():
        scope=path.rsplit('/',1)[-1]
        source+=mundara_assurance.overview(**({'enterprise':scope} if path in (E,L) else {'industry':scope}),public=True)
        if path in (E,L):source+=mundara_r2.investigations(scope)
    return body,source

OVERVIEWS={
 A: ('Commercial Aviation','High revenue. Thin margins.','The route economics depend on yield, utilisation and operating cost.','aviation-landscape','Passenger spend & ancillary revenue|Fuel & labour|Airport & aircraft costs|Net earnings & reinvestment'),
 B: ('UK Banking','The economy’s money system','Customer funding, credit, payments and risk connect the economy to bank returns.','warm-banking','Deposits & wholesale funding|Lending|Payments|Income, costs & capital'),
 E: ('easyJet','Operating returns are the test','The airline and Holidays business have different contribution drivers.','easyjet','Flight capacity & yield|Flight delivery and cost|Packaged travel|Returns and investment'),
 L: ('Lloyds Banking Group','Scale is the advantage. Returns are the test.','Customer relationships become sustainable economic value only after service costs and risk.','lloyds','Customer relationships|Lending and services|Income|Cost & impairment|Capital and returns'),
}

def overview(path):
    from . import mundara_experience as x
    title,thesis,copy,art,chain=OVERVIEWS[path]
    body=lead(title,thesis,copy,art,kind='industry' if path in (A,B) else 'enterprise')
    system_entry='<section class="p51-system-preview"><div><h2>'+e(SYSTEMS[path][0])+'</h2><p>'+p.link(path,'inside',text='Inside '+title+' →')+'</p></div>'+image(p.MAPS[path][0])+'</section>'
    source=''
    if path==A:
        from . import mundara_twin_analysis as a, intelligence_presentation as ip
        with public_read():
            projected=a.statements_by_topic('','aviation',('finance','market'))
            facts,market=projected['finance'],projected['market']
            if facts:
                # Extract displayed numbers only from the eligible source-owned
                # statement; a changed or absent format falls back to its text.
                match=re.search(r'USD([0-9.]+)trn, net profit USD([0-9.]+)bn and ([0-9.]+)% net margin',facts[0].text)
                if match:
                    revenue,profit,margin=match.groups()
                    body+='<div class="p51-measures p51-triple">'+''.join(f'<div><strong>{e(value)}</strong><p>{e(label)} · June 2026 global forecast, not actuals</p></div>' for value,label in (('$'+revenue+'tn','Revenue'),('$'+profit+'bn','Net profit'),(margin+'%','Net margin')))+'</div>'
                # The three measures already express the first statement verbatim
                # in scope and period. Keep its full disclosure in the evidence rail.
                remaining = facts[1:] if match else facts
                if remaining:
                    with ip.editorial_view(): body+=reported(''.join(ip.render(f)+f'<small>{e(f.scope)} · {e(f.period)}</small>' for f in remaining))
                source+=''.join(ip.render(f) for f in facts)
            else:body+=reported('')
        body+=stages('From passenger spend to profit and cash',chain,family='financial')
        body+=p.scenario('margin-shock')
        with public_read():
            with ip.editorial_view():body+='<section><h2>Airport throughput</h2>'+''.join(ip.render(f)+f'<small>{e(f.scope)} · {e(f.period)}</small>' for f in market)+'<p>UK traffic and the global forecast cover different populations.</p>'+p.link(A,'inside','airports')+'</section>'
            source+=''.join(ip.render(f) for f in market)
        body+=stages('What makes a route profitable?','Demand & fare|Load factor|Aircraft time|Route cost',family='financial')
    elif path==B:
        value,source=reading(B,'funding-lending','finance')
        body+=stages('The funding-to-returns model',chain,family='financial')+reported(value)
        body+='<section><details class="p52-coverage"><summary>Mortgage origination comparison coverage</summary><p>Matched new lending share by provider is not established by the retained projection. Outstanding mortgage balances are not a substitute.</p></details>'+p.link(B,'landscape','enterprises',text='Explore banking enterprises')+'</section>'
    elif path==L:
        plot,source=lloyds_chart()
        body+=plot+stages('From customer relationship to economic value',chain,family='financial')
        reading_body,more=p.read_evidence(L,'overview','finance')
        body+=reported(reading_body);source+=more
    else:
        reading_body,source=reading(E,'economics','finance')
        charts,basis=airline_charts(group=False);source+=basis
        annual,annual_basis=metric_plot('easyjet','ie1-air-full-year',('Headline profit before tax FY25','Headline profit before tax FY26','Statutory profit before tax FY25','Statutory profit before tax FY26'),'Group operating returns · reported PBT')
        source+=annual_basis
        body+=('<section class="p52-primary"><h2>Two distinct economic engines</h2><div class="p52-paired">'+charts+'</div></section>' if charts else '')+stages('The economics of a flight',chain,family='financial')+annual+reported(reading_body)
        body+='<details class="p52-coverage"><summary>Full-year comparison coverage</summary><p>Matched full-year ROCE and EBIT figures are not available in the eligible projection. Reported measures above retain their actual periods.</p></details>'

    if path in (E,L):
        from . import mundara_free
        with public_read():
            insight=mundara_free.economics(path.rsplit('/',1)[-1])
        if insight:
            content,marker,tail=insight.rpartition('<details>')
            if marker and tail.endswith('</details></article>'):
                body+=content+'</article>';source+=marker+tail.removesuffix('</article>')
            else:body+=insight
    body+=system_entry+related(path,'landscape',title='Explore '+title,exclude=(p.url(path,'inside'), *([p.url(B,'landscape','enterprises')] if path==B else [])))
    return body,source

def directory(path):
    from . import mundara_twin_analysis as a
    from .mundara_twin_evidence import published_evidence
    from .mundara_growth_evidence import published_records
    title='Aviation enterprises' if path==A else 'Banking enterprises'
    body=lead(title,'Business models within one ecosystem','Connected reference profiles and scoped reviewed participants. Not a market ranking.', 'aviation' if path==A else 'warm-banking',kind='directory')
    source=''
    if path==A:
        body+='<section><h2>Airline business models</h2><div class="p51-cards"><article class="p52-enterprise">'+image('easyjet','easyJet conceptual watercolour')+'<div><p class="kicker">Connected reference enterprise</p><h3>'+p.link(E,'landscape',text='easyJet')+'</h3><p>Point-to-point airline and packaged travel</p></div></article></div></section>'
        body+='<section><h2>Airports, ground services and aircraft ecosystem</h2>'
        with public_read():
            row=published_records().get('ej-dhl')
            if row:
                body+='<article><h3>'+p.link(E,'inside','dhl',text=row.organisation)+'</h3><p>'+e(row.summary)+'</p><small>'+e(row.published)+' · '+e(row.stage)+'</small></article>'
                source+=p.read_evidence(E,'dhl','partners')[1]
        body+='</section>'
        body+='<details class="p52-coverage"><summary>Industry coverage and comparison limits</summary><p>Airport operators, network carriers, travel partners, OEMs and maintenance providers require eligible scoped profiles. Matched reporting period, currency and accounting basis are not available for airline peers.</p></details>'
    else:
        body+='<section><h2>Incumbent banks</h2><div class="p51-cards"><article class="p52-enterprise">'+image('lloyds','Lloyds conceptual watercolour')+'<div><p class="kicker">Connected reference enterprise</p><h3>'+p.link(L,'landscape',text='Lloyds Banking Group')+'</h3><p>Connected diversified banking reference</p></div></article>'
        body+='</div></section>'
        unavailable=[]
        with public_read():
            for label,items in [('Incumbent disclosures',(('hsbc-uk','HSBC UK'),('santander-uk','Santander UK'))),('Mutuals',(('skipton','Skipton'),)),('Specialist lenders',(('allica','Allica'),('oaknorth','OakNorth'))),('Payments & infrastructure',())]:
                cards=[]
                for key,name in items:
                    rows=published_evidence(key)
                    if rows:
                        cards.append('<article><h3>'+e(name)+'</h3><small>Reviewed disclosure · no connected Twin</small>'+''.join(p.row_summary(r) for r in rows[:1])+'</article>')
                        source+=a.organisation_evidence(key,tuple({r['topic'] for r in rows}))
                if cards:
                    body+='<section><h2>'+e(label)+'</h2><div class="p51-cards">'+''.join(cards)+'</div></section>'
                else:
                    unavailable.append(label)
        body+='<details class="p52-coverage"><summary>Industry coverage and comparison limits</summary><p>Matched new mortgage origination measure, period and perimeter are unavailable. No synthetic rankings.</p>'+('<p>Named profiles unavailable: '+e(', '.join(unavailable))+'.</p>' if unavailable else '')+'</details>'
    return body+related(path,'landscape','enterprises'),source

FORCE_THESIS={U:'The forces shaping the United Kingdom', A:'Capacity, cost and demand are moving together',B:'The battle for customer funding and trust',E:'Higher capacity is not enough',L:'Can scale become sustainable returns?'}
def force_paths(path, topic, target_path, target):
    """Keep every native edge; present it according to its role in the chain."""
    from .mundara_experience import _link
    from urllib.parse import urlsplit, parse_qs
    links = list(EDGES.get(p.url(path,'forces',topic), ()))
    if target:
        primary=p.url(target_path,'inside',target)
        if not any(url==primary for url,_ in links):
            links.insert(0,(primary,p.label(target_path,'inside',target)))
        else:
            links.sort(key=lambda pair: pair[0]!=primary)
    groups={'mechanism':[], 'impact':[], 'context':[]}
    seen=set()
    for url,label in links:
        if url in seen:continue
        seen.add(url)
        parsed=urlsplit(url); query=parse_qs(parsed.query)
        linked_factor=query.get('topic',[''])[0]
        if query.get('view')==['forces'] and linked_factor in p.FACTORS and parsed.path in p.ENTERPRISE_LENSES:
            label=p.ENTERPRISE_LENSES[parsed.path][p.FACTORS.index(linked_factor)][0]
        # Industry forces link to enterprise effect; the UK force links to
        # affected industry. Enterprise mechanisms lead to their native screens.
        if path==U or (path in (A,B) and parsed.path in (E,L)):
            group='impact'
        elif query.get('view')==['inside']:
            group='mechanism'
        else:group='context'
        groups[group].append((url,label))
    titles={'mechanism':'Explore the operating mechanism','impact':'Trace the impact','context':'Compare the wider context'}
    body=''
    for group,rows in groups.items():
        if not rows:continue
        body+=f'<section class="p53-path-group" data-path-role="{group}"><h2>{titles[group]}</h2><ul>'
        for url,label in rows:
            parsed=urlsplit(url); key=parse_qs(parsed.query).get('topic',[''])[0]
            detail=p.DETAILS.get(parsed.path,{}).get(key)
            body+=f'<li>{_link(url,label)}'+(f'<p>{e(detail[1])}</p>' if detail and group!="context" else '')+'</li>'
        body+='</ul></section>'
    return body


def forces(path,topic=None):
    from . import mundara_experience as x, mundara_p41 as p41, visual_v2
    factors=(topic,) if topic else p.FACTORS
    uk=None
    if path==U:
        uk=visual_v2.insights(factors)
        lenses={key:(item['title'],item['text'],item['effect'],'') for key,item in uk.items()}
    elif path in p.ENTERPRISE_LENSES:
        lenses=dict(zip(p.FACTORS,p.ENTERPRISE_LENSES[path]))
    else:
        dest=('airports','fuel-cost','distribution','fleet-maintenance','airports','fuel-cost') if path==A else ('funding-lending','funding-lending','payments-settlement','technology-ecosystem','risk-resilience','risk-resilience')
        lenses=dict(zip(p.FACTORS,[(*row,key) for row,key in zip(p41.LENSES[path.rsplit('/',1)[-1]],dest)]))
    disclosures=p.force_evidence(path,factors,uk_insights=uk)
    if topic:
        title,mechanism,watch,target=lenses[topic]
        source=disclosures[topic]
        authority='Reviewed external context' if path==U else 'Analytical pressure · not a verified enterprise impact'
        body=f'<header class="p51-detail-title p53-force-title"><div><p class="kicker">{e(topic.title())} · {e(x.PLACES[path].title)}</p><h1>{e(title)}</h1><p class="p53-authority">{e(authority)}</p><p>{e(mechanism)}</p></div>{p.topic_art(path,topic)}</header>'
        spec=FORCE_PATHS[p.url(path,'forces',topic)]
        target_path=A if path==E and target=='capacity-mechanism' else path
        body+=stages('How the force travels',spec['stages'],family='causal',note='Analytical transmission · not a forecast or a measured enterprise outcome')
        body+=force_paths(path,topic,target_path,target)
        # Keep factual charts strictly distinct from hypotheses and authority gaps.
        if topic=='economic' and path==E:
            chart,basis=metric_plot('easyjet','ie1-air-full-year',('Headline profit before tax FY25','Headline profit before tax FY26'),'Headline profit before tax · FY25/FY26')
            body+=chart;source+=basis
        if topic=='economic' and path==L:
            chart,basis=lloyds_chart();body+=chart;source+=basis
        if spec['lenses']:
            body+=stages('Questions for investigation',spec['lenses'],family='architecture',note='No assertion of actual deployment or measured impact.')
        body+='<section class="p53-evidence-cue"><h2>Supporting evidence</h2><p>'+('Inspect the dated, scoped disclosures separately from the analytical mechanism.' if source else 'No eligible scoped disclosure is available for this factor; treat its mechanism as a question, not an established fact.')+'</p><a href="#p5-source" data-p5-open-source>Sources &amp; evidence →</a></section>'
        if topic=='political' and path in (U,A,E):
            body+='<section><h2>Policy milestones</h2><p>Separate announcement, consent, usable capacity and delivery. Inspect dated eligible policy evidence in the source rail.</p></section>'
        body+='<section class="p51-watch"><h2>What to watch · Watch conditions</h2><p>'+e(watch)+'</p></section>'
        return body,source
    source=''.join(f'<h3>{key.title()}</h3>{disclosures[key] or "<p>No eligible scoped disclosure.</p>"}' for key in factors)
    art=x.PLACES[path].art
    body=lead(x.PLACES[path].title+' · What’s changing',FORCE_THESIS[path],'Follow a pressure into the operating model, its enterprise effects and the evidence that could change the conclusion.',art,kind='forces')
    body+='<section class="p52-force-index"><h2>External forces · PESTLE</h2><p class="p51-note">'+('Reviewed external context; enterprise effects are hypotheses.' if path==U else 'Analytical pressures and watch conditions, not measured impacts or buying signals.')+'</p><div class="p5-forces">'+''.join(f'<article>{p.topic_art(path,k)}<div class="p52-force-copy"><p class="kicker">{e(k.title())}</p><h3>{p.link(path,"forces",k,text=lenses[k][0])}</h3><p>{e(lenses[k][1])}</p><details><summary>What to watch</summary><p>{e(lenses[k][2])}</p></details></div></article>' for k in factors)+'</div></section>'
    swot=p.ENTERPRISE_SWOT.get(path) or p41.SWOT.get(path.rsplit('/',1)[-1])
    if swot:
        body+='<section><h2>SWOT · analytical hypotheses</h2><p class="p51-note">These are contextual questions to test against the scoped evidence, not rated findings.</p><div class="p5-swot">'+''.join(f'<article><h3>{k}</h3><p>{e(v)}</p></article>' for k,v in zip(('Strengths · internal','Weaknesses · internal','Opportunities · external','Threats · external'),swot))+'</div></section>'
    if uk is not None:
        body+=x._policy_timeline(uk.items())
    return body+related(path,'forces',exclude=tuple(p.url(path,'forces',k) for k in factors)),source

def economy():
    from . import mundara_experience as x, visual_v2, leadership_agenda as agenda, mundara_warm as w
    from .mundara_fiscal import MEASURES, observations
    data=visual_v2.basis(); source=x._sources(data['sources'])
    body=lead('The UK economy','A service-led economy','Production, income and demand explain where Britain creates value.','uk',p.link(U,'landscape','industries',text='Explore UK industries →'),kind='country')
    if agenda.fingerprint(data)==agenda._pins().get('existing_economy'):
        growth=data['growth'];districts=sorted(data['districts'],key=lambda r:r['weight_per_thousand'],reverse=True)
        body+=f'<div class="p51-measures"><div><strong>{e(data["display_total"])}</strong><p>2024 UK GVA · current basic prices</p></div><div><strong>{growth["value_pct"]:.1f}%</strong><p>Real GDP change · {e(growth["period"])} vs {e(growth["comparison"])}</p></div></div>'
        body+='<section class="p52-output">'+x._output_map(districts)+'</section><div class="p51-chart-row p52-fiscal-first">'
    else:body+='<div class="p51-chart-row p52-fiscal-first"><section><h2>National accounts temporarily unavailable</h2></section>'
    fiscal=observations()
    row=fiscal.get('deficit')
    body+='<section><h2>Public borrowing</h2>'
    if row:
        values,src=row;body+=w._fiscal_chart(MEASURES['deficit'],values)
        source+='<p>'+x._link(src['url'],src['title'])+' · '+e(src['publication_date'])+'</p>'
    else:body+='<p>Source currently unavailable.</p>'
    body+='</section></div><section><h2>Economic & fiscal context</h2><div class="p51-measures">'
    for key in ('gdp','spending','taxes','debt'):
        if (row:=fiscal.get(key)):
            vals,src=row;measure=MEASURES[key];body+=f'<div><strong>£{vals[-1]:,.1f}bn</strong><p>{e(measure.title)} · 2025 · {e(measure.basis)}</p></div>'
            source+=f'<p>{e(measure.title)} · {e(measure.series)} · {x._link(src["url"],src["title"])} · {e(src["publication_date"])}</p>'
    body+='</div><p>Nominal GDP at market prices is not GVA at basic prices. Debt is a stock; spending and borrowing are flows.</p></section>'
    return body+related(U,'landscape','economy',exclude=(p.url(U,'landscape','industries'),)),source

def composition(path,view,topic):
    if path in p.CALIBRATED:
        if view=='inside':
            if topic in p.DETAILS[path]:return detail(path,topic)
            if topic is None:return inside(path)
        if view=='landscape':
            if topic is None:return overview(path)
            if topic=='enterprises' and path in (A,B):return directory(path)
    if view=='forces' and path in (*p.CALIBRATED,U) and (topic is None or topic in p.FACTORS):
        return forces(path,topic)
    if (path,view,topic)==(U,'landscape','economy'):return economy()
    return None

STYLE = """
.p5-layout{grid-template-columns:196px minmax(0,1fr);gap:clamp(16px,2.3vw,32px);margin:22px 0 30px}
.p5-rail{border:0;border-radius:0;background:transparent;border-right:1px solid #d9ded4;padding:0 13px 0 0;top:16px;max-height:calc(100vh - 32px)}
.p5-rail h2{font-size:1.05rem;margin:13px 0 5px}.p5-rail a{line-height:1.25;font-size:.88rem}.p5-rail nav{gap:0}.p5-rail .p5-return{grid-template-columns:1fr}.p5-nav a[aria-current],.p5-perspectives a[aria-current]{background:#e6ebdf;border-left:3px solid #537b62;font-weight:700}
.p5-perspectives{display:grid;border-top:1px solid #d2d9ce;padding:6px 0}.p5-perspectives a{padding:8px;display:block;text-decoration:none;border-bottom:1px solid #e3e6dd}.p5-source,.p5-existing{font-size:.86rem}.p5-ask{padding:8px}
.p51-lead,.p51-detail-title,.p51-system-preview{display:grid;grid-template-columns:minmax(0,1.05fr) minmax(0,1fr);gap:20px;align-items:center;background:#f3f3e9;padding:clamp(14px,2vw,25px);border:1px solid #dce0d5;margin-bottom:22px}
.p51-lead h1,.p51-detail-title h1,.p51-title h1{font-size:clamp(1.65rem,3vw,2.8rem);line-height:1.08;margin:6px 0 12px;color:#254b39}.p51-title{margin-bottom:12px}.p51-lead p,.p51-detail-title p{line-height:1.4}.p51-art{width:100%;height:auto;display:block;object-fit:contain;border-radius:3px}.p51-detail-title .p5-topic-art{margin:0}.p51-system-preview img{max-height:250px}
.p51-stages,.p51-watch,.p51-chart,.p51-reported,.p51-register,.p51-related{margin:22px 0}.p51-stages ol{list-style:none;display:flex;flex-wrap:wrap;gap:10px;padding:0;margin:12px 0}.p51-stages li{flex:1 1 115px;min-width:0;padding:14px 9px;border-top:3px solid #73927b;background:#e8ede2;position:relative;text-align:center;font-weight:600;overflow-wrap:anywhere}.p51-stages[data-view-family=architecture] ol{display:grid;grid-template-columns:repeat(2,minmax(0,1fr))}.p51-stages[data-view-family=architecture] li{border-left:3px solid #7b967d;border-top:0}.p51-stages[data-view-family=financial] li:nth-child(even){background:#eee5cf;border-color:#ad9563}
.p51-note,.p51-gap{font-size:.9rem;color:#53635a}.p51-gap{border-left:3px solid #aa946a;padding-left:10px}.p51-cards,.p51-chart-row,.p51-measures{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px}.p51-cards article{border:1px solid #dce0d5;border-top:3px solid #829981;padding:12px;background:#fbfaf5}.p51-cards h3{margin:0 0 7px}.p51-related>div{display:flex;flex-wrap:wrap;gap:8px}.p51-related a{display:block;border:1px solid #c9d6c7;background:#eef2e8;padding:9px 12px;text-decoration:none}.p51-chart-row>section{min-width:0;background:#f8f7ef;padding:12px;border:1px solid #dce0d5}.p51-measures>div{background:#e9eee4;padding:14px}.p51-measures strong{font-size:1.5rem;color:#386149}.p51-measures p{margin:5px 0}.p51-chart meter,.p51-chart-row meter{accent-color:#789881}.p51-chart meter::-webkit-meter-optimum-value,.p51-chart-row meter::-webkit-meter-optimum-value{background:#789881}.p51-watch{background:#f4f1e7;border-left:3px solid #b5a078;padding:12px}.p51-register table,.p51-chart table{width:100%;border-collapse:collapse}.p51-chart td,.p51-chart th{padding:10px;border:1px solid #d5dbce;text-align:left}
@media(min-width:1450px){.p5-layout{grid-template-columns:215px minmax(0,1fr)}}
@media(max-width:1024px){.p5-layout{grid-template-columns:180px minmax(0,1fr)}}
@media(max-width:800px){.p5-layout{grid-template-columns:155px minmax(0,1fr)}.p51-lead,.p51-detail-title,.p51-system-preview,.p51-chart-row{grid-template-columns:1fr}.p51-lead img,.p51-detail-title .p51-art{max-height:200px}}
@media(max-width:600px){.p5-layout{grid-template-columns:minmax(0,1fr)}.p5-rail{position:static;border-right:0;border-bottom:1px solid #dce0d5;max-height:none;padding:0 0 10px}.p5-perspectives{display:flex;flex-wrap:wrap}.p51-cards,.p51-measures{grid-template-columns:1fr}}
@media print{.p5-layout{display:block}.p5-rail{position:static;max-height:none;overflow:visible;display:none}.p51-cards article,.p51-stages,.p51-lead{break-inside:avoid}.p51-lead,.p51-detail-title{display:block}.p51-art{max-height:250px}}
"""
STYLE += """
.p51-news-grid{display:grid;grid-template-columns:minmax(0,1.45fr) minmax(0,1fr);gap:18px}
.p51-news-card{display:grid;grid-template-columns:minmax(100px,32%) minmax(0,1fr);gap:12px;padding:14px 0;border-bottom:1px solid #dce0d5}
.p51-news-card img{width:100%;max-height:180px;object-fit:cover;border-radius:3px}
.p51-news-lead{display:block;background:#f1f2e8;border:1px solid #dce0d5;padding:16px}.p51-news-lead img{max-height:300px;object-fit:cover}.p51-news-card time{display:block;font-size:.85rem;color:#52655a;margin-top:6px}.p51-news-card h2,.p51-news-card h3{margin:8px 0}
@media(max-width:800px){.p51-news-grid{grid-template-columns:1fr}}
"""

STYLE += """
.p51-stages li p{font-size:.88rem;font-weight:400;line-height:1.35;margin:6px 0 0}.p51-stages li:not(:last-child)::after{content:'→';position:absolute;right:-10px;top:calc(50% - .5em);color:#557461;z-index:1}.p51-stages[data-view-family=architecture] li::after,.p51-stages[data-view-family=roles] li::after,.p51-stages[data-view-family=register] li::after{content:none}.p51-table-scroll{max-width:100%;overflow-x:auto}.p51-register th,.p51-register td{border-bottom:1px solid #d5dbce;padding:10px;text-align:left;vertical-align:top;overflow-wrap:anywhere}.p51-register th{background:#e8ede2}.p51-register td{font-size:.88rem}
"""

STYLE += ".p51-triple{grid-template-columns:repeat(3,minmax(0,1fr))}@media(max-width:700px){.p51-triple{grid-template-columns:1fr}}"


# P5.2 — compact editorial frame with evidence-led opening compositions.
STYLE += """
.p5-layout{margin-top:18px;gap:clamp(14px,2vw,28px)}
.p51-lead,.p51-detail-title{grid-template-columns:minmax(0,1.7fr) minmax(125px,1fr);gap:22px;padding:0 0 16px;background:transparent;border:0;border-bottom:1px solid #c8d1c4;margin:0 0 18px;align-items:center}
.p51-lead h1,.p51-detail-title h1,.p51-title h1{font-size:clamp(1.7rem,2.65vw,2.55rem);line-height:1.08;margin:4px 0 8px;letter-spacing:-.025em}
.p51-lead p,.p51-detail-title p{margin:5px 0 8px;max-width:64ch}.p51-lead p.kicker,.p51-detail-title p.kicker{margin-top:0}
.p51-lead>.p51-art,.p51-detail-title>.p51-art{height:clamp(110px,16vw,180px);width:100%;object-fit:cover;object-position:center 55%;border-radius:4px}
.p51-detail-title>.p5-topic-art{max-height:180px;width:100%;margin:0;align-self:center}
.p51-lead[data-composition=forces],.p51-lead[data-composition=directory]{grid-template-columns:minmax(0,2.2fr) minmax(110px,1fr)}
.p51-lead[data-composition=forces]>.p51-art,.p51-lead[data-composition=directory]>.p51-art{height:clamp(88px,11vw,132px)}
.p52-primary{margin:14px 0 20px}.p52-primary>h2{font-size:1.4rem;margin-bottom:10px}
.p52-primary .p51-chart{margin:0}
.p51-measures{gap:0;border-top:1px solid #c5d0c1;border-bottom:1px solid #c5d0c1;background:#e9eee4}
.p51-measures>div{padding:12px 16px;min-width:0;background:transparent;border-right:1px solid #c5d0c1}
.p51-measures>div:last-child{border:0}.p51-measures>div p{margin:5px 0 0;font-size:.83rem;line-height:1.35}.p51-measures strong{display:block;font:600 clamp(1.45rem,2.65vw,2.2rem)/1.15 Georgia,serif;color:#244c3a;font-variant-numeric:tabular-nums;overflow-wrap:anywhere}
.p51-measures small,.p52-basis{font-size:.79rem;color:#4e6455;line-height:1.35}.p52-basis{margin:7px 0}
.p52-output{margin:16px 0 0;padding:14px 16px;border:1px solid #cfd9c9;background:#f8f7ef}.p52-output article{padding:0;border:0;background:transparent;margin:0}.p52-output h2{margin:0 0 6px;font-size:1.35rem}.p52-output figure{margin:0}.p52-output .gva-map{height:2.3rem}.p52-output .gva-legend{margin:8px 0}
.p52-fiscal-first{grid-template-columns:1fr}.p52-fiscal-first>section{padding:12px 16px}
.p52-paired{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px;align-items:start}
.p52-comparison{background:#faf9f1;border:1px solid #d0d9ca;padding:14px 16px;min-width:0}
.p52-comparison h2{font-size:1.25rem;margin:0 0 6px;line-height:1.18}
.p52-reading{margin:10px 0 12px;padding-left:10px;border-left:3px solid #a4845d;color:#344c3e;font-size:.88rem;line-height:1.4}.p52-reading strong{font-size:1.45rem;color:#805635;display:inline-block}.p52-reading small{display:block;color:#53635a}
.p52-comparison .bars{margin:6px 0 0}.p52-comparison .bars li{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:3px 8px;margin:9px 0;font-size:.83rem;align-items:end}.p52-comparison .bars li span{grid-column:1;grid-row:1;line-height:1.25}.p52-comparison .bars li strong{grid-column:2;grid-row:1;white-space:nowrap}.p52-comparison .bars li meter{grid-column:1/-1;grid-row:2;height:10px}.p52-comparison .bars li[data-tone=cost] meter{accent-color:#a47d5c}.p52-comparison .bars li[data-tone=cost] meter::-webkit-meter-optimum-value{background:#a47d5c}.p52-comparison .bars li[data-tone=income] meter{accent-color:#477e64}.p52-comparison .bars li[data-tone=income] meter::-webkit-meter-optimum-value{background:#477e64}
.p51-system-preview{grid-template-columns:minmax(0,1.35fr) minmax(100px,1fr);gap:16px;padding:12px 0;border:0;border-top:1px solid #c8d1c4;background:transparent;align-items:center;margin:20px 0}.p51-system-preview h2{font-size:1.4rem;margin:0 0 6px}.p51-system-preview img{height:clamp(82px,12vw,145px);object-fit:cover}
.p52-coverage{margin:12px 0;padding:10px 12px;border:1px solid #d6ddcf;background:#f4f3e9;color:#4e6455;font-size:.86rem}.p52-coverage summary{cursor:pointer;font-weight:600}
.p52-enterprise{display:grid;grid-template-columns:minmax(95px,32%) minmax(0,1fr);align-items:center;gap:15px;grid-column:1/-1}.p52-enterprise img{height:120px;width:100%;object-fit:cover;object-position:center}.p52-enterprise h3{font-size:1.5rem}.p52-enterprise p{margin:4px 0}
.p52-force-index .p5-forces{grid-template-columns:repeat(3,minmax(0,1fr));gap:12px}.p52-force-index article{padding:0;border:1px solid #d3dacc;background:#faf9f1;overflow:hidden;min-width:0}.p52-force-index .p5-topic-art{margin:0;border-radius:0;aspect-ratio:2.2}.p52-force-copy{padding:12px}.p52-force-copy p.kicker{margin:0 0 5px}.p52-force-copy h3{font-size:1.15rem;margin:0 0 7px;line-height:1.2}.p52-force-copy p{font-size:.87rem;margin:6px 0 9px}.p52-force-copy details{border-top:1px solid #d1d9cc;padding-top:7px;font-size:.82rem}.p52-force-copy summary{cursor:pointer}.p52-force-link{font-weight:600}.p52-force-link a{text-decoration-thickness:1px}
.p51-stages{padding:12px 0;border-top:1px solid #d0d8ca}.p51-stages h2{font-size:1.3rem;margin:0 0 4px}.p51-stages .p51-note{margin:4px 0}.p51-stages li{font-size:.85rem;line-height:1.3;padding:12px 8px;background:#e5ebe0}.p51-stages[data-view-family=causal] li{border-top:3px solid #a4845d;background:#f1ece0}
.p51-reported>article{margin:10px 0}.p51-title{border-bottom:1px solid #c8d1c4;padding-bottom:8px}
@media(max-width:1100px){.p52-force-index .p5-forces{grid-template-columns:repeat(2,minmax(0,1fr))}.p51-lead,.p51-detail-title{gap:14px}.p51-measures>div{padding:11px}}
@media(max-width:800px){.p51-lead,.p51-detail-title,.p51-lead[data-composition=forces],.p51-lead[data-composition=directory]{grid-template-columns:minmax(0,1.6fr) minmax(86px,1fr);align-items:center}.p51-lead>.p51-art,.p51-detail-title>.p51-art{height:120px}.p51-lead[data-composition=forces]>.p51-art,.p51-lead[data-composition=directory]>.p51-art{height:90px}.p52-paired{grid-template-columns:1fr}.p51-measures.p51-triple{grid-template-columns:repeat(3,minmax(0,1fr))}.p51-system-preview{grid-template-columns:minmax(0,1.6fr) minmax(85px,1fr)}}
@media(max-width:620px){.p51-lead,.p51-detail-title,.p51-lead[data-composition=forces],.p51-lead[data-composition=directory]{grid-template-columns:minmax(0,1fr) minmax(82px,30%);gap:10px}.p51-lead>.p51-art,.p51-detail-title>.p51-art{height:100px}.p51-lead h1,.p51-detail-title h1{font-size:1.65rem}.p51-measures{grid-template-columns:repeat(2,minmax(0,1fr))}.p51-measures.p51-triple{grid-template-columns:1fr}.p51-measures.p51-triple>div{border-right:0;border-bottom:1px solid #c5d0c1}.p52-force-index .p5-forces{grid-template-columns:1fr}.p52-enterprise{grid-template-columns:minmax(82px,30%) minmax(0,1fr)}}
@media print{.p51-lead,.p51-detail-title{display:grid;grid-template-columns:1.6fr 1fr;break-inside:avoid}.p51-lead>.p51-art,.p51-detail-title>.p51-art{height:90px}.p52-primary,.p52-comparison,.p52-output,.p52-enterprise{break-inside:avoid}.p52-paired,.p52-force-index .p5-forces{grid-template-columns:repeat(2,minmax(0,1fr))}.p51-measures{print-color-adjust:exact;-webkit-print-color-adjust:exact}}
"""

STYLE += ".p51-lead p.p52-thesis{font:600 1.18rem/1.25 Georgia,serif;color:#386149;margin:4px 0 5px}"


# Constrain the public News reading grids, including WebKit's intrinsic
# sizing of replaced image elements. Keep all copy and navigation visible:
# allow the tracks and text to shrink rather than hiding horizontal overflow.
STYLE += """
.p51-news-grid,.p51-news-grid>div,.p51-news-card,.p51-news-card>div{min-width:0;max-width:100%}
.p51-news-card>img{display:block;width:100%;max-width:100%;min-width:0;height:auto}
.p51-news-card :is(h2,h3,p,a,time){white-space:normal;overflow-wrap:anywhere}
@media(max-width:800px){.p51-news-grid{grid-template-columns:minmax(0,1fr)}}
@media(max-width:420px){.p51-news-card:not(.p51-news-lead){grid-template-columns:minmax(0,1fr)}}
"""

# Owner acceptance refinement: a single typographic rail and differentiated
# editorial, operating-system and pressure compositions. Shared artwork stays
# the approved asset set; no blanket image enlargement.
STYLE += """
.p5-layout,.p5-layout[data-p5-layout="gallery"]{grid-template-columns:clamp(170px,17vw,208px) minmax(0,1fr);gap:clamp(16px,2.3vw,30px)}
.p5-layout>.p5-rail{min-width:0;padding:0 12px 0 0;border-right:1px solid #d9ded4;top:76px;max-height:calc(100vh - 90px);scrollbar-width:thin}
.p5-layout>.p5-rail h2{padding:0 8px;margin:12px 0 8px;line-height:1.25;font-size:1.05rem}
.p5-layout>.p5-rail :is(.p5-return,.p5-perspectives,.p5-nav){display:grid;grid-template-columns:minmax(0,1fr);gap:0;margin:0;padding:5px 0;border-block-start:1px solid #d8ded1}
.p5-layout>.p5-rail .p5-return{border-block-start:0;padding-top:0}
.p5-layout>.p5-rail :is(.p5-return,.p5-perspectives,.p5-nav,.p53-parent) a,.p5-layout>.p5-rail>a.p5-ask{display:block;box-sizing:border-box;min-height:38px;padding:9px 5px 9px 5px;border:0;border-inline-start:3px solid transparent;border-radius:0;text-align:left;line-height:1.3;font-size:.88rem;text-decoration:none;overflow-wrap:anywhere}
.p5-layout>.p5-rail :is(.p5-perspectives,.p5-nav) a[aria-current="page"]{border-inline-start-color:#537b62;background:#e6ebdf;font-weight:700}
.p5-layout>.p5-rail .p53-parent{padding-top:4px;border-top:1px solid #d8ded1}
.p5-layout>.p5-rail>a.p5-ask{margin:6px 0;background:#e9eee3;border-inline-start-color:#75947c;font-weight:650}
.p5-layout>.p5-rail :is(.p5-existing,.p5-source,.p43-evidence){margin:0;padding:4px 0;border-top:1px solid #d8ded1;overflow-wrap:anywhere}
.p5-layout>.p5-rail .p5-nav:empty{display:none}
.p5-layout>.p5-rail :is(.p5-existing,.p5-source,.p43-evidence)>summary{list-style:none;position:relative;display:block;padding:9px 20px 9px 8px;line-height:1.3;min-height:38px;text-align:left;font-weight:600;font-size:.86rem}
.p5-layout>.p5-rail :is(.p5-existing,.p5-source,.p43-evidence)>summary::-webkit-details-marker{display:none}
.p5-layout>.p5-rail :is(.p5-existing,.p5-source,.p43-evidence)>summary::after{content:'+';position:absolute;right:5px;top:9px;color:#42664e}
.p5-layout>.p5-rail :is(.p5-existing,.p5-source,.p43-evidence)[open]>summary::after{content:'−'}
.p5-layout>.p5-rail :is(a,summary):focus-visible{outline:2px solid #47765b;outline-offset:-2px}
.p5-topic-art{position:relative;overflow:hidden;background:#e7e9de;background-image:none!important}
.p5-topic-art>img{position:absolute;display:block;width:300%!important;height:200%!important;max-width:none!important;max-height:none!important;object-fit:fill!important;min-width:0;min-height:0;border-radius:0!important;margin:0!important}
.p53-investigation{display:none;padding:18px;margin:0 0 22px;border:1px solid #bdccbb;border-left:4px solid #537b62;background:#f2f5eb}
.p53-investigation:target,.p53-investigation.is-open{display:block}.p53-panel-heading{display:flex;align-items:center;justify-content:space-between;gap:12px}.p53-panel-heading h2{margin:0}
.p53-navigation-status{position:fixed;z-index:30;right:18px;bottom:18px;max-width:min(390px,calc(100vw - 36px));padding:12px 16px;background:#fbfaf3;border:1px solid #8ca58c;box-shadow:0 3px 12px #233e3026;border-radius:4px}
.p53-navigation-status[hidden],.p53-navigation-status [hidden]{display:none!important}.p53-navigation-status p{margin:0 0 5px}.p53-navigation-status button,.p53-navigation-status a{font:inherit;margin:4px 8px 0 0;padding:7px 10px;background:#e9eee3;border:1px solid #87a089;border-radius:3px;color:#244c3c;cursor:pointer}
.p51-lead[data-composition="country"],.p51-lead[data-composition="industry"]{grid-template-columns:minmax(0,1.1fr) minmax(0,1fr);gap:clamp(16px,3vw,32px);align-items:center}
.p51-lead[data-composition="country"]>.p51-art,.p51-lead[data-composition="industry"]>.p51-art{height:clamp(145px,19vw,180px);object-position:center 46%;object-fit:cover}
.p51-lead[data-composition="country"] h1,.p51-lead[data-composition="industry"] h1{font-size:clamp(1.7rem,2.8vw,2.6rem)}
.p51-system-preview{grid-template-columns:minmax(0,1fr) minmax(0,1.3fr);padding:18px 0;gap:20px}
.p51-system-preview img{height:clamp(110px,17vw,195px);object-fit:cover;object-position:center}
.p51-stages[data-view-family="financial"] li{padding:14px 10px;line-height:1.4;border-top:0;border-left:3px solid #75947c;text-align:left}
.p51-stages[data-view-family="financial"] li:nth-child(even){border-color:#ad9563}
.p52-force-index .p5-forces{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:0 20px}
.p52-force-index .p5-forces>article{display:grid;grid-template-columns:minmax(74px,25%) minmax(0,1fr);align-items:start;gap:12px;border:0;border-top:1px solid #c9d3c6;border-radius:0;background:transparent;padding:14px 0;margin:0;overflow:visible}
.p52-force-index .p5-topic-art{aspect-ratio:1;border-radius:3px;margin:0}
.p52-force-copy{padding:0}.p52-force-copy h3{font-size:1.15rem}.p52-force-copy details{padding-top:5px;margin-top:4px;border:0}.p52-force-copy p{font-size:.87rem;line-height:1.4}
.p53-authority{font-weight:650;font-size:.82rem;color:#55705b}
.p53-path-group{margin:20px 0;padding-top:12px;border-top:1px solid #cbd5c8}.p53-path-group h2{font-size:1.32rem;margin:0 0 8px}
.p53-path-group ul{list-style:none;padding:0!important;margin:0;display:grid;gap:0}
.p53-path-group li{padding:9px 0;border-bottom:1px solid #dce2d5;min-width:0}.p53-path-group li a{font-weight:650;text-decoration-thickness:1px;text-underline-offset:3px}.p53-path-group li p{margin:4px 0 0;color:#53635a;font-size:.88rem;line-height:1.45}
.p53-path-group[data-path-role="impact"]{background:#eff2e8;border-top:3px solid #78937b;padding:14px}
.p53-evidence-cue{border-top:1px solid #d4ddcf;padding:12px 0;margin:18px 0}.p53-evidence-cue h2{font-size:1.25rem;margin:0 0 5px}
@media(max-width:850px){.p5-layout,.p5-layout[data-p5-layout="gallery"]{grid-template-columns:164px minmax(0,1fr);gap:14px}.p5-layout>.p5-rail{padding-right:8px}.p52-force-index .p5-forces{grid-template-columns:1fr}.p52-force-index .p5-forces>article{grid-template-columns:minmax(70px,24%) minmax(0,1fr)}.p51-lead[data-composition="country"]>.p51-art,.p51-lead[data-composition="industry"]>.p51-art{height:145px}}
@media(max-width:600px){.p5-layout,.p5-layout[data-p5-layout="gallery"]{grid-template-columns:minmax(0,1fr)}.p5-layout>.p5-rail{position:static;display:grid;max-height:none;padding:0 0 10px;border-right:0;border-bottom:1px solid #d9ded4;width:100%;gap:0}.p5-layout>.p5-rail .p5-return{grid-template-columns:repeat(2,minmax(0,1fr))}.p5-layout>.p5-rail :is(.p5-return,.p5-perspectives,.p5-nav) a{min-height:44px}.p5-layout>.p5-rail :is(.p5-perspectives,.p5-nav){grid-template-columns:repeat(2,minmax(0,1fr))}.p5-layout>.p5-rail .p5-existing{grid-column:1/-1}.p51-system-preview{grid-template-columns:minmax(0,1fr) minmax(0,1fr)}.p51-lead[data-composition="country"],.p51-lead[data-composition="industry"]{grid-template-columns:minmax(0,1.25fr) minmax(0,1fr);gap:10px}.p51-lead[data-composition="country"]>.p51-art,.p51-lead[data-composition="industry"]>.p51-art{height:120px}}
@media print{.p53-navigation-status,.p53-investigation{display:none!important}.p5-layout{display:block}.p52-force-index .p5-forces{grid-template-columns:repeat(2,minmax(0,1fr))}}
"""
