"""P5 exploration composition, not an intelligence store or entitlement owner.

Topics below describe analytical mechanisms, not reported corporate facts.
Every measurement/disclosure is obtained through the existing public projections.
"""
from html import escape
from .mundara_views import ROOT

AVIATION = ROOT + '/aviation'
BANKING = ROOT + '/banking'
EASYJET = AVIATION + '/easyjet'
LLOYDS = BANKING + '/lloyds'
CALIBRATED = (AVIATION, BANKING, EASYJET, LLOYDS)
FACTORS = ('political', 'economic', 'social', 'technological', 'legal', 'environmental')

# label, interpretation, test, existing native evidence topic
DETAILS = {
    AVIATION: {
        'airports': ('Airports & air traffic', 'Airport capacity is a system of terminal, runway, airspace and ground-service constraints. Passenger throughput is not the same as the number of available slots.', 'Compare airports on the same CAA reporting perimeter; distinguish traffic served from consented future capacity.', 'market'),
        'capacity-mechanism': ('Airport capacity: from permission to flown seats', 'Permission must become workable slots, aircraft rotations, scheduled seats and delivered journeys. The smallest binding constraint governs the usable capacity.', 'Which consent, operational restriction and schedule apply to the airport and the route?', 'market'),
        'fleet-maintenance': ('Fleet & maintenance', 'Fleet availability turns purchased or leased aircraft into productive aircraft time. Technical reliability, maintenance slots and crew availability constrain the usable fleet.', 'Distinguish registered aircraft, available aircraft and the flown schedule.', 'technology'),
        'distribution': ('Customer & distribution', 'Demand becomes revenue through booking, pricing, distribution and ancillary services. The channel mix matters independently of the number of seats.', 'Compare direct and indirect sales on the same population and period.', 'market'),
        'fuel-cost': ('Fuel & operating costs', 'Yield, utilisation, fuel, labour and financing determine the economics of capacity. Fleet renewal can affect several cost lines at different times.', 'Compare fuel and non-fuel unit costs and keep hedge effects and financing separate.', 'finance'),
    },
    BANKING: {
        'funding-lending': ('Funding & lending', 'Deposits and wholesale funding support assets. Pricing, credit quality, liquidity and capital requirements determine how funding can be deployed.', 'Separate balances, new lending, margin and losses; compare like periods and perimeters.', 'finance'),
        'payments-settlement': ('Payments & settlement', 'Initiation, fraud checks, clearing, settlement and reconciliation are distinct services. Failure in one can create exceptions in another.', 'Identify the operator, critical service, settlement boundary and recovery measure.', 'operations'),
        'risk-resilience': ('Risk & resilience', 'Credit, fraud, operational and liquidity risks transmit differently. Controls should be assessed against the critical service and accountable owner.', 'Identify the impact tolerance, realised loss or control outcome, and relevant regulation.', 'strategy'),
        'technology-ecosystem': ('Technology ecosystem', 'Channels, decision systems, core ledgers, payment platforms and cloud services interact. A technology partnership does not prove estate-wide deployment.', 'Identify the deployed service, its supplier scope, evidence of change and measured outcome.', 'technology'),
    },
    EASYJET: {
        'airline': ('Airline operations', 'Aircraft, crew, ground handling and route decisions combine to produce a completed flight. The cost of disruption can propagate through later rotations.', 'Describe actual operating performance alongside aircraft and schedule constraints.', 'operations'),
        'turnaround': ('The turnaround: where aircraft time meets cost', 'Arrival, offload, servicing, boarding and dispatch share a turnaround window. Parallel steps can release aircraft time only if the critical path changes.', 'Test minutes saved on the binding process and whether the schedule can use that time.', 'operations'),
        'holidays': ('easyJet holidays', 'A holiday combines aircraft capacity with accommodation and customer support. Its contribution and volumes cannot be treated as airline-only measures.', 'Reconcile the relevant segment period, price and contribution basis.', 'finance'),
        'economics': ('easyJet economics', 'Airline and Holidays economics depend on different revenue and cost drivers. Reconcile headline and statutory results before comparing performance.', 'Keep reporting periods, cost bases and segment boundaries visible.', 'finance'),
        'leadership': ('Leadership & strategy', 'Leadership priorities become meaningful when their accountable objectives, delivery scope and results are identified.', 'Separate a stated strategy from funding, implementation and measured outcome.', 'people'),
        'technology-change': ('Technology & transformation', 'Planning, customer service and ground operations can benefit from technology where deployment changes an operating constraint.', 'Test actual deployment, measured outcomes and service risk.', 'technology'),
        'suppliers': ('Suppliers & contracts', 'A disclosed relationship describes a specific scope. Contract dates, customer identity and delivery responsibility matter; expiry is not evidence of a buying decision.', 'Inspect the actual supplier role and any eligible contract end date.', 'partners'),
        'dhl': ('DHL · ground handling', 'Ground handling is one dependency in the aircraft turnaround. The precise contracted services and location determine which parts of the process a provider influences.', 'Verify the named scope and contract evidence, not group-wide attribution.', 'partners'),
    },
    LLOYDS: {
        'retail': ('Retail banking', 'Customer acquisition, deposits, mortgages, payments and servicing link relationship economics to the balance sheet. Controls and exceptions influence costs.', 'Separate new business, outstanding balances and income on their named reporting basis.', 'operations'),
        'commercial': ('Commercial banking', 'Lending, transaction services and risk assessment support businesses with different capital and operating requirements.', 'Compare the commercial division on its reported scope and period.', 'operations'),
        'insurance': ('Insurance & investments', 'Insurance, pensions and investments have different earnings, risk and capital economics from deposit-funded lending.', 'Separate divisional contribution, assets and the statutory reconciliation.', 'finance'),
        'origination': ('Mortgage origination: from relationship to earning asset', 'Acquisition, affordability, credit assessment, offer and completion lead to servicing. Approval is not necessarily completed lending.', 'Track completion, exceptions, realised cost and measured customer outcomes.', 'operations'),
        'economics': ('Lloyds economics', 'Income, operating costs and impairment determine underlying performance. Divisional returns and statutory profit are different reporting bases.', 'Reconcile like periods, reporting perimeter and the stated basis.', 'finance'),
        'leadership': ('Leadership & strategy', 'Strategic objectives need accountable outcomes, operating plans and measured progress before conclusions about delivery.', 'Separate stated priorities from completed activity and realised value.', 'people'),
        'technology-change': ('Technology & transformation', 'Platforms, data, automation and security can change the economics and resilience of particular services.', 'Identify deployed capability, service owner, control outcome and realised benefit.', 'technology'),
        'ai-value': ('AI value: from deployment to durable economic benefit', 'Adoption does not itself establish realised value. Outcome, utilisation, implementation costs, operating costs and control impacts determine durable net benefit.', 'Distinguish reported from expected benefits and gross capacity from net return.', 'technology'),
        'suppliers': ('Suppliers & contracts', 'Named partners can support bounded services or programmes. Neither an appointment nor expiry establishes unmet scope or open buying intent.', 'Inspect the named provider, scope, date and source revision.', 'partners'),
        'microsoft': ('Microsoft · workplace AI and security', 'Productivity and security tools can support bounded workplace services; avoid treating a disclosed collaboration as universal adoption.', 'Verify the actual disclosure, product scope and measured benefit.', 'partners'),
    }
}

ENTERPRISE_LENSES = {
 EASYJET: (
 ('Policy reaches the flight network', 'Rights, airspace and airport capacity constrain which rotations may be flown.', 'Check the actual route and applicable consent.', 'capacity-mechanism'),
 ('Demand does not guarantee returns', 'Yield, utilisation and unit costs determine whether passenger activity earns a return.', 'Compare measures on compatible reporting bases.', 'economics'),
 ('Connect more of the customer trip', 'Distribution, flight and holiday services create different customer relationships.', 'Test repeat purchase, conversion and contribution.', 'holidays'),
 ('Technology decisions linked to operating value', 'Automation can affect disruption recovery, planning and aircraft time.', 'Test the critical path, deployment and measurable benefit.', 'turnaround'),
 ('Service resilience and passenger obligations', 'Safety, refund and care obligations influence operating decisions and exception handling.', 'Verify the applicable obligation, service and actual outcomes.', 'airline'),
 ('Fuel transition and aircraft economics', 'Fuel availability, cost and fleet choice can change unit economics.', 'Distinguish fleet plans, deployed aircraft and actual expenditure.', 'economics')),
 LLOYDS: (
 ('Access to finance and the UK-focused franchise', 'Public policy can affect product availability, credit and accountable services.', 'Identify applicable requirements rather than the announcement.', 'retail'),
 ('Funding and credit-loss test', 'Repricing deposits and loans affects income; impairment and cost affect returns.', 'Compare reporting periods and distinguish funding balances from origination.', 'economics'),
 ('Digital relationships and inclusive service', 'Digital service and assisted access have different customer and cost outcomes.', 'Test usage, accessibility, exceptions and satisfaction.', 'retail'),
 ('Modern platforms, AI and realised benefit', 'Deployment must convert to service outcomes and durable economic value.', 'Measure attributable benefit after operating and control costs.', 'ai-value'),
 ('Capital, conduct and operational controls', 'Different regulated services require distinct assurance and accountability.', 'Check effective rule, critical service and actual control outcome.', 'commercial'),
 ('Climate exposure through customers and suppliers', 'Physical and transition risk may affect collateral and customer exposure.', 'Check the portfolio and reporting perimeter.', 'insurance'))
}

# Explicitly differentiated analytical SWOT; not ratings or company assertions.
ENTERPRISE_SWOT = {
 EASYJET: ('Aircraft and network operating capabilities', 'Exposure to perishable capacity and operating disruption', 'Demand conversion and aircraft productivity', 'Fuel cost shocks and constrained airport capacity'),
 LLOYDS: ('Customer relationships and banking service capabilities', 'Sensitivity to balance-sheet economics and legacy dependencies', 'Better service and decision quality through controlled automation', 'Credit losses, operational disruption and margin compression'),
}

MAPS = {
 AVIATION: ('aviation-system', [('distribution', 15, 57), ('airports', 50, 44), ('fleet-maintenance', 77, 44), ('fuel-cost', 61, 72), ('enterprises', 85, 20)]),
 BANKING: ('banking-system', [('funding-lending', 13, 56), ('enterprises', 47, 35), ('payments-settlement', 53, 69), ('technology-ecosystem', 70, 46), ('risk-resilience', 87, 25)]),
 EASYJET: ('airport-cutaway', [('airline', 72, 29), ('turnaround', 53, 63), ('holidays', 16, 45)]),
 LLOYDS: ('bank-cutaway', [('retail', 18, 56), ('commercial', 78, 57), ('technology-change', 53, 40)]),
}
# Cross-level connections are presentation relationships, not supplier or commercial objects.
THREADS = {
 AVIATION: (('Policy to capacity to turnaround', [(AVIATION,'forces','political'),(AVIATION,'inside','capacity-mechanism'),(EASYJET,'inside','turnaround')]),('Demand to distribution to holidays', [(AVIATION,'inside','distribution'),(AVIATION,'landscape','enterprises'),(EASYJET,'inside','holidays')]),('Fuel transition to fleet economics', [(AVIATION,'forces','environmental'),(AVIATION,'inside','fleet-maintenance'),(AVIATION,'inside','fuel-cost'),(EASYJET,'inside','economics')])),
 BANKING: (('Funding to origination to returns', [(BANKING,'inside','funding-lending'),(LLOYDS,'inside','origination'),(LLOYDS,'inside','economics')]),('Payments to resilience to technology', [(BANKING,'inside','payments-settlement'),(BANKING,'inside','risk-resilience'),(BANKING,'inside','technology-ecosystem')]),('Technology to AI value to economics', [(BANKING,'inside','technology-ecosystem'),(LLOYDS,'inside','ai-value'),(LLOYDS,'inside','economics')])),
}

def url(path, view='landscape', topic=None):
    if path == ROOT and view == 'landscape':
        return path if topic in (None,'industries') else path+'?topic='+topic
    return path + ('?view='+view if view != 'landscape' or topic else '') + ('&topic='+topic if topic else '')

def label(path, view, topic=None):
    if topic in DETAILS.get(path, {}):
        return DETAILS[path][topic][0]
    if topic == 'enterprises':
        return 'Enterprises'
    if topic in FACTORS:
        return topic.title()
    return {'landscape':'Overview','forces':"What's changing",'inside':'Inside'}[view]

def topics(path, view):
    if path in CALIBRATED and view == 'inside':
        return tuple((key, row[0]) for key, row in DETAILS[path].items())
    if path in CALIBRATED and view == 'forces':
        return tuple((key, key.title()) for key in FACTORS)
    return ()

def link(path, view, topic=None, current=False, text=None):
    from .mundara_experience import _link
    return _link(url(path,view,topic), text or label(path,view,topic), current)

def thread_links(path, topic=None):
    industry = path if path in THREADS else path.rsplit('/',1)[0]
    if industry not in THREADS:
        return ''
    groups = []
    for title, steps in THREADS[industry]:
        groups.append('<article><h3>'+escape(title)+'</h3><ol class="p5-chain">'+''.join(
            '<li>'+link(p,v,t,(p,t)==(path,topic))+'</li>' for p,v,t in steps)+'</ol></article>')
    return '<section class="p5-threads"><h2>Connected intelligence</h2>'+''.join(groups)+'</section>'

def inside_map(path):
    art, pins = MAPS[path]
    hotspots = ''.join(
        f'<a class="p5-hotspot" style="left:{left}%;top:{top}%" href="{escape(url(path,"landscape" if key=="enterprises" else "inside",key),quote=True)}">{escape(label(path,"inside",key))}</a>'
        for key,left,top in pins)
    listing = ''.join('<li>'+link(path,'inside',key)+'</li>' for key in DETAILS[path])
    if path in THREADS:
        listing += '<li>'+link(path,'landscape','enterprises')+'</li>'
    return ('<section class="p5-map"><h2>'+escape('Inside '+('commercial aviation' if path==AVIATION else 'the banking system' if path==BANKING else 'easyJet' if path==EASYJET else 'Lloyds'))+'</h2>'
            '<p>Conceptual operating system. Explore each domain, its economics and evidenced dependencies.</p>'
            f'<div class="p5-panorama"><img src="/mundara/art/{art}" alt="Conceptual illustration of the operating system">{hotspots}</div>'
            f'<ul class="p5-topics">{listing}</ul></section>'+thread_links(path))

def proof(path, key, *, facts=None):
    from . import mundara_twin_analysis as analysis, intelligence_presentation as presentation
    from .supabase_identity import public_read
    sector = ('banking' if path in (BANKING,LLOYDS) else 'aviation')
    entity = path.rsplit('/',1)[-1] if path in (EASYJET,LLOYDS) else ''
    with public_read():
        if facts is None:
            facts = analysis.statements(entity,sector,key)
        # Retain the source lifecycle and semantic labels through the current owners.
        recorded = ''.join(presentation.render(item,compact=False) for item in facts)
        if entity:
            recorded += analysis.organisation_evidence(entity,key,include_r2=True)
        if path == LLOYDS and key == 'finance':
            recorded = analysis._lloyds_finance()+recorded
        if path == BANKING and key in ('finance','operations'):
            recorded += analysis.banking_context('landscape' if key=='finance' else 'inside',key)
        if path == AVIATION and key == 'finance' and facts:
            from .mundara_experience import _aviation_economics
            recorded = _aviation_economics(facts[0])+recorded
    return recorded

def read_evidence(path, topic, key):
    """A compact public reading view plus exact source detail for the rail."""
    from . import mundara_twin_analysis as analysis, intelligence_presentation as presentation
    from .mundara_twin_evidence import published_evidence
    from .supabase_identity import public_read
    sector = 'banking' if path in (BANKING,LLOYDS) else 'aviation'
    entity = path.rsplit('/',1)[-1] if path in (EASYJET,LLOYDS) else ''
    with public_read():
        if topic == 'dhl':
            from .mundara_growth_evidence import published_records
            row = published_records().get('ej-dhl')
            if not row:
                return '', ''
            # Actual retained disclosure covers Liverpool and two extensions,
            # not the prototype's Gatwick premise.
            reading=f'<article><h3>{escape(row.title)}</h3><p>{escape(row.summary)}</p><small>{escape(row.published)} · {escape(row.stage)}</small></article>'
            source=f'<p>{escape(row.locator)} · {escape(row.published)}</p><p><a href="{escape(row.source_url,quote=True)}">{escape(row.source_title)}</a></p>'
            return reading,source
        if topic == 'microsoft':
            selected = [row for row in published_evidence('lloyds',include_r2=True) if row['id']=='r2-customer-lloyds-platforms']
            return ''.join(row_summary(row) for row in selected), analysis.organisation_evidence('lloyds','partners',include_r2=True,identifiers={'r2-customer-lloyds-platforms'})
        exact = {
            (EASYJET,'holidays'): {'ie1-air-holidays'},
            (EASYJET,'turnaround'): {'ie1-air-network','ie1-air-recovery'},
            (EASYJET,'economics'): {'easyjet-h126-units','easyjet-h126-liquidity','ie1-air-holidays','ie1-air-full-year','li1-ezj-airline-revenue-mix'},
            (LLOYDS,'ai-value'): {'ie1-bank-cost','ie1-bank-investment','r2-customer-lloyds-platforms'},
            (LLOYDS,'economics'): {'ie1-bank-cost','lloyds-q326-income','li1-lbg-interest-income'},
        }.get((path,topic))
        rows = [row for row in published_evidence(entity,include_r2=True) if (row['id'] in exact if exact else row['topic']==key)] if entity else []
        facts = [item for item in analysis.statements(entity,sector,key) if presentation.eligible(item)] if exact is None else []
        with presentation.editorial_view():
            reading = ''.join(presentation.render(item)+f'<small>{escape(item.scope)} · {escape(item.period)}</small>' for item in facts)
        reading += ''.join(row_summary(row) for row in rows)
        sources = ''.join(presentation.render(item) for item in facts)
        if rows:
            sources += analysis.organisation_evidence(entity,tuple(set(row['topic'] for row in rows)),include_r2=True,identifiers={row['id'] for row in rows})
        if path==LLOYDS and topic=='economics':
            reading += analysis._lloyds_finance()
        if path==BANKING and topic=='funding-lending':
            reading += analysis.banking_context('landscape','finance')
        if topic=='suppliers' and path==EASYJET:
            detail, detail_source = read_evidence(path,'dhl','partners')
            reading += detail
            sources += detail_source
        return reading,sources

def row_summary(row):
    metrics=''.join(f'<li>{escape(metric["label"])}: <strong>{escape(str(metric["value"]))} {escape(metric["unit"])}</strong></li>' for metric in row['metrics'])
    return (f'<article><h3>{escape(row["title"])}</h3><p>{escape(row["summary"])}</p>'
            f'<small>{escape(row["perimeter"])} · {escape(row["period"])}</small>'
            + (f'<ul>{metrics}</ul>' if metrics else '')+'</article>')

def scenario(topic):
    # Bounded, explicitly hypothetical sensitivity; only local UI arithmetic.
    scenarios = {
      'capacity-mechanism': ('Scheduled flights', 100, 0, 1000, 'Seats per flight', 100, 0, 500, 'Illustrative scheduled seats', 'Capacity is not consented slots or delivered journeys.', 'product', 1),
      'turnaround': ('Affected rotations', 4, 1, 10, 'Minutes released per rotation', 5, 0, 20, 'Illustrative minutes released', 'Released time is not a cash saving or an additional flight.', 'product', 1),
      'origination': ('Applications', 500, 100, 1000, 'Minutes released per application', 10, 0, 30, 'Illustrative hours released', 'Gross released hours are not completions or realised savings.', 'product', 60),
      'ai-value': ('Illustrative gross benefit (£m)', 50, 0, 100, 'Implementation and operating cost (£m)', 15, 0, 100, 'Illustrative net benefit (£m)', 'Assumed benefit less assumed cost, not Lloyds reported or expected benefit. Attribution and control effects still require evidence.', 'subtract', 1),
      'margin-shock': ('Starting margin (%)', 2, 0, 20, 'Extra cost as share of revenue (percentage points)', 1, 0, 10, 'Illustrative remaining margin (%)', 'Assumed starting margin less cost shock; fixed revenue, tax and other costs. Not a carrier forecast.', 'subtract', 1),
      'cost-shock': ('Illustrative revenue (£m)', 100, 0, 1000, 'Extra cost as share of revenue (%)', 1, 0, 5, 'Illustrative additional cost (£m)', 'Assumed revenue and cost shock only; no forecast of carrier earnings.', 'product', 100),
    }
    if topic not in scenarios:
        return ''
    a,av,amin,amax,b,bv,bmin,bmax,result,note,mode,divisor = scenarios[topic]
    value=(av-bv) if mode=='subtract' else av*bv/divisor
    return (f'<article class="p5-sensitivity"><h2>Illustrative sensitivity</h2><p>{escape(note)}</p>'
            f'<label>{escape(a)} <input aria-label="{escape(a,quote=True)}" type="number" min="{amin}" max="{amax}" step="1" value="{av}"></label>'
            f'<label>{escape(b)} <input aria-label="{escape(b,quote=True)}" type="number" min="{bmin}" max="{bmax}" step="1" value="{bv}"></label>'
            f'<p>{escape(result)}: <output data-mode="{mode}" data-divisor="{divisor}" aria-live="polite">{value:.3g}</output></p></article>')


def detail(path, topic):
    title, mechanism, test, evidence_key = DETAILS[path][topic]
    reading, evidence = read_evidence(path,topic,evidence_key)
    # Named supplier disclosures remain scoped; the complete native topic remains available.
    from .mundara_experience import _link, _topic_url
    native_view = 'landscape' if evidence_key in ('finance','market') else 'forces' if evidence_key=='strategy' else 'inside'
    onward = _link(_topic_url(native_view,evidence_key,path),'Inspect the supporting native intelligence')
    if topic=='suppliers':
        onward += ' · '+link(path,'inside','dhl' if path==EASYJET else 'microsoft')
    if topic=='dhl':
        onward += ' · '+link(EASYJET,'inside','turnaround')
    if topic=='microsoft':
        onward += ' · '+link(LLOYDS,'inside','ai-value')
    factor = {'finance':'economic','market':'social','operations':'legal','people':'political','technology':'technological','partners':'legal','strategy':'environmental'}[evidence_key]
    visual = (f'<img class="p5-detail-art" src="/mundara/art/{MAPS[path][0]}" alt="Conceptual operating anatomy">' if topic in ('turnaround','origination') else topic_art(path,factor))
    body = (visual+f'<article class="p5-reading"><h2>{escape(title)}</h2><p class="p5-kicker">Analytical mechanism</p>'
            f'<p>{escape(mechanism)}</p><h3>What to establish</h3><p>{escape(test)}</p></article>'
            '<section class="p5-reported"><h2>Reported context</h2>'
            +(reading or '<p>No eligible measurement or scoped disclosure is available. This is a question for further research.</p>')+'</section>'
            +scenario(topic)+f'<p>{onward}</p>'+thread_links(path,topic))
    return body,evidence

def topic_art(path, factor):
    i = FACTORS.index(factor)
    art = 'banking-topics' if path in (BANKING,LLOYDS) or path==ROOT and factor in ('economic','social','legal') else 'aviation-topics'
    # The exact same approved six-panel sheet; reserve layout and allow the
    # browser to delay fetching/decoding non-essential artwork off-screen.
    return (f'<div class="p5-topic-art" role="img" aria-label="Conceptual watercolour · {factor.title()} factors">'
            f'<img src="/mundara/art/{art}" alt="" aria-hidden="true" loading="lazy" decoding="async" '
            f'style="left:-{(i%3)*100}%;top:-{(i//3)*100}%"></div>')

def split_sources(main):
    """Move the P4.3 trailing source disclosure, including all nested detail, to the context rail."""
    marker = '<details class="p43-evidence">'
    if marker not in main:
        return main,''
    # The P4.3 renderer owns the trailing disclosure as the final component.
    body,sep,tail = main.rpartition(marker)
    return (body,sep+tail) if tail.endswith('</details>') else (main,'')

def force_evidence(path, factors, *, uk_insights=None):
    """Build only the requested disclosures, reading each validated projection once."""
    from . import mundara_p41, visual_v2, mundara_experience as x, mundara_twin_analysis as analysis
    from .supabase_identity import public_read
    factors = tuple(factors)
    if path == ROOT:
        readings = uk_insights if uk_insights is not None else visual_v2.insights(factors)
        return {key: '<p>'+escape(readings[key]['details'])+'</p>'+x._sources(readings[key]['sources'])
                for key in factors}
    if path in (AVIATION, BANKING):
        evidence, _ = mundara_p41.contextual_evidence(path.rsplit('/', 1)[-1],
                                                      factors={key.title() for key in factors})
        return {key: evidence.get(key.title(), '') for key in factors}
    if path in ENTERPRISE_LENSES:
        keys = dict(zip(FACTORS, ('strategy','finance','market','technology','operations','strategy')))
        entity = path.rsplit('/', 1)[-1]
        sector = 'banking' if path == LLOYDS else 'aviation'
        with public_read():
            grouped = analysis.statements_by_topic(entity, sector, (keys[k] for k in factors))
            rendered = {key: proof(path, key, facts=items) for key, items in grouped.items()}
        return {factor: rendered[keys[factor]] for factor in factors}
    return {key: '' for key in factors}


def forces(path, topic=None):
    from . import mundara_p41, visual_v2, mundara_experience as x
    slug = path.rsplit('/',1)[-1]
    if path in ENTERPRISE_LENSES:
        lenses = ENTERPRISE_LENSES[path]
        swot = ENTERPRISE_SWOT[path]
        proofs = {k: lambda evidence_key=t: proof(path,evidence_key) for k,t in zip(FACTORS,('strategy','finance','market','technology','operations','strategy'))}
    elif path in (AVIATION,BANKING):
        lenses = [(a,b,c,('airports','fuel-cost','distribution','fleet-maintenance','airports','fuel-cost')[i] if path==AVIATION else ('funding-lending','funding-lending','payments-settlement','technology-ecosystem','risk-resilience','risk-resilience')[i]) for i,(a,b,c) in enumerate(mundara_p41.LENSES[slug])]
        swot=mundara_p41.SWOT[slug]
        evidence,_ = mundara_p41.contextual_evidence(slug)
        proofs={k:lambda value=evidence.get(k.title(),''): value for k in FACTORS}
    else:
        lenses=[];swot=()
        for k in FACTORS:
            item=visual_v2.insight(k)
            lenses.append((item['title'],item['text'],item['effect'],''))
        proofs={k:lambda key=k: '<p>'+escape(visual_v2.insight(key)['details'])+'</p>'+x._sources(visual_v2.insight(key)['sources']) for k in FACTORS}
    if topic:
        i=FACTORS.index(topic); title,mechanism,test,target=lenses[i]
        next_links=link(path,'inside',target) if target else link(AVIATION,'forces',topic,text='Aviation')+' · '+link(BANKING,'forces',topic,text='Banking')
        body=topic_art(path,topic)+f'<article class="p5-reading"><p class="p5-kicker">{topic.title()} · structural pressure</p><h2>{escape(title)}</h2><p>{escape(mechanism)}</p><h3>Watch conditions</h3><p>{escape(test)}</p><p>{next_links}</p></article>'+thread_links(path,topic)
        return body,proofs[topic]()
    cards=''.join(f'<article>{topic_art(path,key)}<p class="p5-kicker">{key.title()}</p><h3>{link(path,"forces",key,text=row[0])}</h3><p>{escape(row[1])}</p></article>' for key,row in zip(FACTORS,lenses))
    swot_body=''.join(f'<article><h3>{key}</h3><p>{escape(value)}</p></article>' for key,value in zip(('Strengths','Weaknesses','Opportunities','Threats'),swot))
    body='<section><h2>What’s changing</h2><p>Structural mechanisms to investigate, not forecasts or buying signals.</p><div class="p5-forces">'+cards+'</div></section>'
    if swot:
        body+='<section><h2>SWOT · analytical hypotheses</h2><div class="p5-swot">'+swot_body+'</div></section>'
    return body,''.join(f'<h3>{key.title()}</h3>{proofs[key]() or "<p>No eligible scoped disclosure.</p>"}' for key in FACTORS)

def rail(path, view, topic, main, evidence='', *, read_only=False):
    from . import mundara_experience as x
    place=x.PLACES[path]
    parent = url(path,view) if topic else (url(place.parent,'landscape','industries') if place.parent==ROOT else url(place.parent) if place.parent else url(ROOT,'landscape','industries'))
    if not topic and view!='landscape': parent=url(path,'landscape','economy' if path==ROOT else None)
    if read_only and place.parent and view=='landscape': parent=url(place.parent,'landscape','enterprises')
    if path==ROOT:
        parent = url(ROOT,'landscape','economy') if topic=='industries' or view=='forces' and not topic else url(ROOT,'landscape','industries') if view=='landscape' else parent
    parents=('<div class="p53-parent">'+link(place.parent,'landscape','industries' if place.parent==ROOT else None,text=x.PLACES[place.parent].title)+'</div>' if place.parent else '')
    if path == ROOT:
        perspectives = ''.join((link(path,'landscape','economy',view=='landscape' and topic=='economy',text='Economy'),
                                link(path,'landscape','industries',view=='landscape' and topic in (None,'industries'),text='Industries'),
                                link(path,'forces',current=view=='forces',text="What's changing")))
    else:
        perspectives = link(path,'landscape',current=view=='landscape' and topic!='enterprises',text='Overview') + link(path,'inside',current=view=='inside',text='Inside') + link(path,'forces',current=view=='forces',text="What's changing")
        if place.parent==ROOT:
            perspectives += link(path,'landscape','enterprises',view=='landscape' and topic=='enterprises',text='Enterprises')
    if not read_only and x.commercial_navigation():
        from urllib.parse import urlencode
        back=view+('.'+topic if topic else '')
        if path!=ROOT:
            perspectives += x._link(path+'?view=opportunities','Opportunities')
        tools=path+'?'+urlencode({'view':'tools','back':back})
        perspectives += x._link(tools+'#ai-blueprint','AI Blueprint')+x._link(tools,'Tools Library')
    sub=''.join(link(path,view,key,topic==key,text=title) for key,title in topics(path,view))
    if path==ROOT and view=='forces': sub=''.join(link(path,view,key,topic==key) for key in FACTORS)
    if 'id="intelligence-brief"' in main:
        sub += x._link('#intelligence-brief', 'Intelligence Brief')
    if evidence.startswith('<details class="p43-evidence">'):
        source=evidence.replace('<details class="p43-evidence">','<details class="p43-evidence" id="p5-source">',1).replace('<summary>','<summary>Sources &amp; evidence · ',1)
    else:
        source='<details class="p5-source" id="p5-source"><summary>Sources &amp; evidence</summary>'+ (evidence or '<p>Scope, reporting basis and eligible disclosures are available in the current intelligence view where retained.</p><a href="#content">Inspect current intelligence</a>')+'</details>'
    current_topics = {key for key,_ in topics(path,view)} | {'enterprises','industries','economy'}
    extra = [(key,name) for key,name in x._topics(path,view) if key not in current_topics and (path!=ROOT or key not in FACTORS)]
    if extra:
        sub += '<details class="p5-existing"><summary>Detailed intelligence</summary>'+''.join(link(path,view,key,topic==key,text=name) for key,name in extra)+'</details>'
    from .mundara_research_request import PATH, TWIN_PATHS
    entity = next((key for key,value in TWIN_PATHS.items() if value==path),None)
    panel=''
    if not read_only and x.commercial_navigation() and entity and view in ('landscape','inside','forces'):
        from urllib.parse import urlencode
        # The existing authorised private research screen is the contextual panel.
        ask = '<a class="p5-ask" href="'+escape(PATH+'?'+urlencode({'enterprise':entity,'perspective':view}),quote=True)+'">Ask Groe</a>'
    else:
        ask='<a class="p5-ask" href="#p5-investigation" aria-controls="p5-investigation" data-p5-ask>Ask Groe</a>'
        panel=('<section class="p53-investigation" id="p5-investigation" tabindex="-1" aria-labelledby="p5-investigation-title">'
               '<div class="p53-panel-heading"><h2 id="p5-investigation-title">Ask Groe</h2><a href="#content" data-p5-close-ask>Close</a></div>'
               '<p class="p51-note">Contextual investigation preview · '+escape(place.title+' · '+(label(path,view,topic) if view in ('landscape','inside','forces') else view))+'</p>'
               '<p>Explore the known evidence and unresolved questions for this subject. Live answers and private saving are not available in this preview.</p>'
               '<p><a href="#p5-source" data-p5-open-source>Inspect sources &amp; evidence</a>'
               + (' · <a href="/auth/sign-in">Sign in</a>' if not x.signed_in() else '')+'</p></section>')
    from . import mundara_p8
    explain = mundara_p8.explain_link(path, view, topic)
    from .mundara_twin_certification import subject_status
    certification = subject_status(path) if place.parent and (place.enterprise or place.parent == ROOT) else ''
    if view=='landscape' and topic is None and place.parent:
        from .integration_certification import projection
        main += projection(path)
    layout = ' data-p5-layout="gallery"' if path == ROOT and view == 'landscape' and topic == 'industries' else ''
    return (f'<div class="p5-layout"{layout}><aside class="p5-rail" id="p5-context" aria-label="Context navigation"><nav class="p5-return"><a class="p5-back" href="{escape(parent,quote=True)}">Back a screen</a><a href="{ROOT}?topic=economy">UK home</a></nav>'
            f'{parents}<h2>{escape(place.title)}</h2>{certification}<nav class="p5-perspectives" aria-label="Perspectives">{perspectives}</nav>{explain}{ask}<nav class="p5-nav" aria-label="Context topics">{sub}</nav>{source}</aside>'
            f'<main class="centre public-main p5-main" id="content" tabindex="-1">{panel}{main}</main></div>')


def navigation_status():
    """Outside the reading containers so recovery stays viewport anchored."""
    return ('<aside class="p53-navigation-status" id="p5-navigation-status" hidden aria-label="Navigation status">'
            '<p role="status" aria-live="polite" id="p5-navigation-message"></p>'
            f'<div id="p5-navigation-recovery" hidden><a id="p5-navigation-retry" href="{escape(url(ROOT,"forces"),quote=True)}">Retry</a> '
            '<button type="button" id="p5-navigation-cancel">Cancel</button></div></aside>')

STYLE = """
.twin-cert-status{font-size:.78rem;line-height:1.35;margin:5px 0;color:#52664f;overflow-wrap:anywhere}.twin-cert-status a{display:inline-block;min-height:44px;padding:6px 0}.p5-layout{display:grid;grid-template-columns:minmax(160px,22%) minmax(0,1fr);gap:clamp(12px,2vw,32px);align-items:start;margin:15px 0 30px}
.p5-rail{min-width:0;padding:16px 13px;background:#f5f3e9;border:1px solid #dedfd2;border-radius:5px;position:sticky;top:80px;max-height:calc(100vh - 100px);overflow:auto}
.p5-rail h2{font-size:1.25rem;margin:12px 0}.p5-return,.p5-nav{display:grid;gap:4px}.p5-return a,.p5-nav a,.p5-ask{display:block;min-height:38px;padding:7px 9px;text-decoration:none;border-bottom:1px solid #d8ded1}.p5-return{grid-template-columns:1fr 1fr;margin-bottom:14px}.p5-ask{background:#e4eade;border-radius:4px;margin:8px 0}.p5-ask small{display:block}.p5-source,.p5-rail .p43-evidence{margin-top:18px;overflow-wrap:anywhere}.p5-existing summary{padding:9px 0}.p5-source article{padding:4px 0;min-width:0}.p5-main{min-width:0;width:100%}.p5-kicker{font-size:.79rem;text-transform:uppercase;letter-spacing:.07em;font-weight:650;color:#5b765e}
.p5-panorama{position:relative;overflow:hidden;border-radius:5px}.p5-panorama img{width:100%;height:auto;object-fit:contain}.p5-hotspot{position:absolute;transform:translate(-50%,-50%);background:#fffdf3f2;padding:6px 10px;border:1px solid #47765b;border-radius:5px;color:#224b33;font-size:clamp(.75rem,1vw,1rem);font-weight:650;text-decoration:none;max-width:30%;text-align:center}
.p5-topics,.p5-chain{display:flex;flex-wrap:wrap;gap:8px;list-style:none;padding:0}.p5-topics li,.p5-chain li{flex:1 1 145px}.p5-topics a,.p5-chain a{display:block;padding:12px;background:#eef0e4;border-top:2px solid #769579;text-decoration:none}.p5-threads{margin-top:22px}.p5-forces,.p5-swot{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}.p5-forces article,.p5-swot article{padding:14px;border-top:2px solid #78927b;background:#fbfaf4}.p5-reading>p{font-size:1.05rem}.p5-detail-art{width:100%;height:auto;object-fit:contain;border-radius:4px;margin-bottom:12px}.p5-topic-art{background-size:300% 200%;background-repeat:no-repeat;width:100%;aspect-ratio:1.8;border-radius:4px;margin-bottom:12px}.p5-sensitivity label{display:inline-grid;gap:3px;margin:6px 10px 8px 0}.p5-sensitivity input{max-width:150px;padding:8px;font:inherit;border:1px solid #8eaa91;color:#244c3c;background:white}
/* Preserve the full six-industry gallery on a landscape iPad after adding the rail.
   The tile itself is the card: don't inherit a second padded article frame. */
.free-surface .p5-main .ed-gallery #uk-explore .eng-industry-tile{padding:0;margin:0}
@media(min-width:1000px) and (max-height:900px){
.p5-layout[data-p5-layout="gallery"]{grid-template-columns:178px minmax(0,1fr);gap:16px;margin-top:6px}
.free-surface .p5-main .ed-gallery #uk-explore .eng-gallery-card img.industry-art{height:85px}
.free-surface .p5-main .ed-gallery #uk-explore .eng-gallery-card h3{font-size:1.25rem}
}
@media(max-width:800px){.p5-layout{grid-template-columns:155px minmax(0,1fr);gap:14px}.p5-rail{padding:12px 7px}.p5-return{grid-template-columns:1fr}.p5-hotspot{font-size:.75rem}}
@media(max-width:600px){.p5-layout{grid-template-columns:minmax(0,1fr)}.p5-rail{position:static;max-height:none;display:flex;flex-wrap:wrap;align-items:center;gap:8px}.p5-rail h2,.p5-rail .p5-ask{margin:0}.p5-return{margin:0}.p5-nav{display:flex;flex-wrap:nowrap;overflow-x:auto;width:100%}.p5-nav>a{white-space:nowrap}.p5-source{margin:0;width:100%}.p5-hotspot{font-size:.8rem}}
@media(max-width:550px){.p5-forces,.p5-swot{grid-template-columns:1fr}.p5-hotspot{display:none}.p5-return a,.p5-nav a{min-height:44px}.p5-topics a{min-height:44px}}
"""
SCRIPT = """<script>
// Progressive enhancement of ordinary native links. No fetch, caching, or SPA routing.
const navStatus=document.getElementById('p5-navigation-status');
const navMessage=document.getElementById('p5-navigation-message');
const navRecovery=document.getElementById('p5-navigation-recovery');
const navRetry=document.getElementById('p5-navigation-retry');
let navTimer;
function resetNavigation(){
 clearTimeout(navTimer);
 if(navStatus){navStatus.hidden=true;navRecovery.hidden=true;}
}
function isOrdinaryClick(event,link){
 return !event.defaultPrevented && event.button===0 && !event.ctrlKey && !event.metaKey && !event.shiftKey && !event.altKey && (!link.target||link.target==='_self') && !link.hasAttribute('download');
}
function startNavigation(destination){
 if(!navStatus)return;
 clearTimeout(navTimer);
 navRetry.href=destination;
 navStatus.hidden=false;navRecovery.hidden=true;
 navMessage.textContent='Opening intelligence…';
 navTimer=setTimeout(()=>{
   navMessage.textContent='This view is taking longer than expected. Retry or cancel and keep reading.';
   navRecovery.hidden=false;
 },8000);
}
document.addEventListener('click',event=>{
 const link=event.target.closest('a[href]');
 if(!link||!isOrdinaryClick(event,link))return;
 let dest;
 try{dest=new URL(link.href,location.href);}catch(_){return;}
 if(dest.origin!==location.origin||!dest.pathname.startsWith('/mundara/uk')||dest.hash||!dest.searchParams.get('view')||dest.searchParams.get('view')!=='forces')return;
 if(link.id==='p5-navigation-retry')window.stop();
 startNavigation(dest.href);
});
document.getElementById('p5-navigation-cancel')?.addEventListener('click',()=>{
 window.stop();resetNavigation();
});
// Initial pageshow may arrive while a slow outbound navigation is pending.
// Only a restored history document needs its old navigation state cleared.
window.addEventListener('pageshow',event=>{if(event.persisted)resetNavigation();});
window.addEventListener('pagehide',resetNavigation);
const askLink=document.querySelector('[data-p5-ask]');
const askPanel=document.getElementById('p5-investigation');
if(askLink&&askPanel){
 askLink.setAttribute('aria-expanded','false');
 askLink.addEventListener('click',event=>{
  if(!isOrdinaryClick(event,askLink))return;
  event.preventDefault();askPanel.classList.add('is-open');askLink.setAttribute('aria-expanded','true');askPanel.focus();askPanel.scrollIntoView({block:'nearest'});
 });
 askPanel.querySelector('[data-p5-close-ask]').addEventListener('click',event=>{
  event.preventDefault();askPanel.classList.remove('is-open');askLink.setAttribute('aria-expanded','false');
  if(location.hash==='#p5-investigation')history.replaceState(null,'',location.pathname+location.search);
  askLink.focus();
 });
}
function openSources(){
 const source=document.getElementById('p5-source');
 if(source){source.open=true;source.scrollIntoView({block:'nearest'});source.querySelector('summary')?.focus();}
}
document.querySelectorAll('[data-p5-open-source]').forEach(link=>link.addEventListener('click',event=>{
 if(!isOrdinaryClick(event,link))return;
 event.preventDefault();openSources();
}));
if(location.hash==='#p5-source')openSources();
document.querySelectorAll('.p5-back').forEach(a=>a.addEventListener('click',e=>{
 if(e.ctrlKey||e.metaKey||e.shiftKey||e.altKey)return;
 try{const r=new URL(document.referrer),n=new URL(location.href);
 if(r.origin===n.origin && (r.pathname==='/mundara/uk'||r.pathname.startsWith('/mundara/uk/')||r.pathname==='/mundara/editions'||r.pathname==='/')&&r.href!==n.href&&history.length>1){
 e.preventDefault();history.back();
 }}catch(_){}
}));
document.querySelectorAll('.p5-sensitivity').forEach(form=>{
 const inputs=[...form.querySelectorAll('input')],o=form.querySelector('output');
 const update=()=>{if(inputs.some(i=>!i.checkValidity()||i.value==='')){o.textContent='Enter values within the stated bounds';return;}
 let a=inputs[0].valueAsNumber,b=inputs[1].valueAsNumber;
 o.textContent=(o.dataset.mode==='subtract'?a-b:a*b/Number(o.dataset.divisor)).toLocaleString('en-GB',{maximumFractionDigits:2});};
 inputs.forEach(i=>i.addEventListener('input',update));
});
</script>"""
