"""Standalone design review using original owned artwork and isolated examples.
No network access, credentials, new facts or production writes.
"""
from pathlib import Path
from html import escape as e
import argparse
import base64
from tools.research.groe_factory_preview import EXAMPLES

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / "cios/applications/flora/mundara_art"
TEMPLATE = ROOT / "docs/flora-runtime/groe-factory-td3/studio.html"
VIEWS = {"landscape": "Landscape", "inside": "Inside", "economics": "Economics", "forces": "What’s changing"}
DATA = {
 "lloyds": dict(name="Lloyds", industry="Banking", route="banking/lloyds", art="lloyds.webp", inside="p5/bank-cutaway.webp.b64",
    landscape="Scale is the advantage. Returns are the test.", inside_title="How customer relationships become returns",
    lede="Explore the connection between customer businesses, shared operating foundations and the economics of a bank.",
    stages=[("Customer relationships","Which customers, products and distribution channels generate demand?"),("Origination and funding","How do deposits, lending and funding support the customer franchise?"),("Service and payments","How does the bank process transactions and service customers?"),("Risk and controls","Where do credit risk, fraud and regulatory controls shape decisions?"),("Technology and change","Which shared capabilities support service and productivity?"),("Returns and leadership","How do income, costs, risk and capital translate into sustainable returns?")],
    points=[(18,56,0,"Retail banking"),(78,57,1,"Commercial banking"),(53,40,4,"Technology & change")],
    forces=[("Political","How could government housing and lending policy affect demand?"),("Economic","How do deposit pricing and rates affect net interest income?"),("Social","Which customer journeys need accessible service?"),("Technology","Where could AI reduce processing effort without weakening controls?"),("Legal","What changes in conduct, capital or resilience obligations matter?"),("Environmental","What transition risks could affect borrowers and collateral?")],
    next="Compare the underlying interest income movement with deposit costs and loan repricing before drawing conclusions about margin.", gap="Benchmark composition: preserve the original conceptual cutaway and native journey. Source eligibility and certification remain separate."),
 "natwest":dict(name="NatWest",industry="Banking",route="banking/natwest",art="p54-natwest.webp",inside="p54-natwest.webp",
    landscape="A customer bank, powered by scale.",inside_title="From customer funding to returns",
    lede="Design the journey around customer deposits, lending and payments, then trace costs, risk and profit in the matching reporting scope.",
    stages=[("Funding and customer demand","How do customer deposits and financing needs shape the bank?"),("Origination and payments","How are lending and payment services delivered?"),("Credit and control","How do credit assessment and controls affect risk?"),("Technology and servicing","Where do shared services enable delivery and resilience?"),("Economics","How does reported income translate into profit?"),("Accountability","Which accountable leadership roles should be evidenced?")],
    points=[],forces=[("Political","How could domestic policy affect business borrowers?"),("Economic","How sensitive are funding costs and loan demand to rates?"),("Social","How might changing branch and digital-service needs affect delivery?"),("Technology","Where can automation improve processing and service?"),("Legal","Which capital, conduct and operational resilience obligations apply?"),("Environmental","Which financed emissions and transition exposures need evidence?")],
    next="Reconcile the income-to-profit bridge before comparing statutory and underlying performance.",gap="Commission a NatWest-specific cutaway. Current existing illustration is a placeholder for the artwork direction; hotspot geometry and distinct business/segment bindings are held."),
 "easyjet":dict(name="easyJet",industry="Commercial aviation",route="aviation/easyjet",art="easyjet.webp",inside="p5/airport-cutaway.webp.b64",
    landscape="Operating returns are the test.",inside_title="How easyJet turns aircraft time into value",
    lede="See the airline and holidays businesses separately, connecting aircraft productivity, the customer journey and operating costs to economic returns.",
    stages=[("Network and demand","Where do schedules, routes and demand determine available flying?"),("Airport and turnaround","How do ground operations affect productive aircraft time?"),("Airline journey","How do fares, additional services and passenger experience relate?"),("Holidays","How does the separate package-holiday business create value?"),("Reliability and cost","Where do aircraft, crews, fuel and disruption affect delivery?"),("Returns and leadership","How do unit revenue, unit cost and asset productivity shape returns?")],
    points=[(72,29,2,"Airline"),(53,63,1,"Turnaround"),(16,45,3,"Holidays")],
    forces=[("Political","How might airport capacity or airspace policy affect routes?"),("Economic","What could fuel prices and fare demand mean for unit economics?"),("Social","How could travel preferences change leisure demand?"),("Technology","Where could better scheduling or disruption handling improve reliability?"),("Legal","Which passenger rights, safety and slot obligations constrain change?"),("Environmental","What fuel and emissions requirements affect fleet choices?")],
    next="Compare revenue per seat with cost per seat on the same airline basis; keep holidays separate.",gap="Benchmark composition: preserve the original airport cutaway. Airline revenue must never be presented as Group profit, UK-only revenue or holidays sales."),
 "british-airways":dict(name="British Airways",industry="Commercial aviation",route="aviation/british-airways",art="p54-british-airways.webp",inside="p54-british-airways.webp",
    landscape="Connectivity and a reliable journey.",inside_title="Continuity is an operating discipline",
    lede="Design around a network carrier rather than copying easyJet’s low-cost and holidays model. Examine the interdependence of aircraft, crew, passengers and connected flights.",
    stages=[("Network and connectivity","How do routes and connecting passengers shape the network?"),("Fleet and crew","How do aircraft and qualified crew availability shape planned capacity?"),("Passenger and airport service","How are departures, arrivals and connecting passengers coordinated?"),("Continuity","How does disruption propagate through a connected schedule?"),("Airline economics","What evidence is needed to link network yield, capacity and cost?"),("Accountability","Which operational and leadership responsibilities can be evidenced?")],
    points=[],forces=[("Political","How could hub capacity and transport policy affect network choices?"),("Economic","How could premium demand, currency and fuel affect returns?"),("Social","How could business and leisure travel mix change yields?"),("Technology","Where could resilience, recovery and servicing technology support continuity?"),("Legal","Which passenger, safety, employment and slot rules affect operations?"),("Environmental","What fleet, fuel and emissions constraints shape network planning?")],
    next="Acquire independently eligible BA airline reporting that matches period, geography and reporting basis before comparing margins.",gap="Commission a BA-specific network and continuity cutaway. Existing illustration is a placeholder; no hotspot coordinates or comparable airline economics released in this design.")
}
def asset(name):
    path=ART/name
    return "".join(path.read_text().split()) if name.endswith(".b64") else base64.b64encode(path.read_bytes()).decode()

def example(slug, show_title=True):
    if slug not in EXAMPLES:
        return '<div class="hold"><strong>Comparable airline economics held.</strong><p>No eligible like-for-like BA values are bound in this preview. Do not substitute IAG Group or easyJet metrics.</p></div>'
    x=EXAMPLES[slug]
    cards=''.join(f'<div class="metric"><strong>{e(v["value"])}</strong><span>{e(v["label"])}</span></div>' for v in x["values"])
    source=x["revision"]
    if slug=="natwest":
        source="NWG-EDGAR-2026-H1 b70d4a5b50e1514310b0d820d4042d5a331c118cab5bd36bfd0801f9876e2c45; NWG-EDGAR-2026-H1-POSITION 2060389d3e4a2d97d0ed1553efe8f7bace0cdc971399c6169173d966d8907579"
    heading=f'<h3>{e(x["title"])}</h3>' if show_title else ""
    return f'{heading}<p class="muted">{e(x["scope"])} · fixed historical example</p><div class="metrics">{cards}</div><p>{e(x["note"])}</p><details class="source"><summary>Source revision and reporting scope</summary><p><code>{e(source)}</code></p><p>{e(x["scope"])}</p></details>'

def chart(slug):
    rows={
      "lloyds":[("2026",11084),("2025",10106)],
      "easyjet":[("Passenger fares",2361),("Additional services",1075)],
      "natwest":[("Total income",8862),("Operating expenses",-4121),("Impairment",-423),("Profit before tax",4318)]
    }.get(slug,[])
    if not rows:return ""
    top=max(abs(n) for _,n in rows)
    bars="".join(f'<div><div class="bar-head"><span>{e(label)}</span><strong>£{n:,}m</strong></div><div class="track"><div class="bar{" cost" if n<0 else ""}" style="width:{100*abs(n)/top:.2f}%"></div></div></div>' for label,n in rows)
    return f'<div class="bars" aria-label="Reporting values in GBP million">{bars}</div>'

def panel(slug, d, view):
    key=f"{slug}-{view}"
    title={"landscape":d["landscape"],"inside":d["inside_title"],"economics":EXAMPLES.get(slug,{}).get("title","What evidence would explain airline returns?"),"forces":"Which forces could change "+d["name"]+"’s economics?"}[view]
    artwork=d["inside"] if view=="inside" else d["art"]
    caption="Original Groe conceptual illustration; not a map of real facilities."
    if view=="inside" and not d["points"]:caption="Existing enterprise illustration · dedicated cutaway to be commissioned; no factual geometry."
    points="".join(f'<a class="hotspot" href="#{key}-stage-{idx}" style="left:{x}%;top:{y}%">{e(label)}</a>' for x,y,idx,label in d["points"]) if view=="inside" else ""
    art=f'<figure><div class="art art-{list(dict.fromkeys(v[k] for v in DATA.values() for k in ("art","inside"))).index(artwork)}" role="group" aria-label="{e(d["name"])} conceptual artwork">{points}</div><figcaption class="art-credit">{e(caption)}</figcaption></figure>'
    stages=''.join(f'<article class="step" id="{key}-stage-{i}"><strong>{e(label)}</strong><p>{e(desc)}</p></article>' for i,(label,desc) in enumerate(d["stages"]))
    forces=''.join(f'<div class="force"><b>{e(k)}</b>{e(q)}</div>' for k,q in d["forces"])
    if view=="inside":
        body=art+f'<section class="section"><h2>Follow the operating mechanism</h2><p class="muted">Conceptual investigation map. Questions are not assertions about the actual estate.</p><div class="steps">{stages}</div></section><section class="section">{example(slug)}</section>'
    elif view=="landscape":
        body=art+f'<section class="section"><h2>The economic story</h2><div style="margin-top:16px">{example(slug)}</div><div class="next"><strong>Explore the operating model</strong><p>{e(d["inside_title"])}.</p><label for="view-inside" class="native">Open Inside →</label></div></section>'
    elif view=="economics":
        body=f'<section class="section">{example(slug, show_title=False)}{chart(slug)}<div class="next"><strong>Next question</strong><p>{e(d["next"])}</p></div></section>'
    else:
        body=art+f'<section class="section"><h2>External drivers to investigate</h2><p>Proposed PESTLE questions, not proven impacts or SWOT conclusions.</p><div class="forces">{forces}</div><div class="next"><strong>SWOT and enterprise impact</strong><p>Hold conclusions until the underlying facts, mechanism and scope are established.</p></div></section>'
    native="https://flora-current.onrender.com/mundara/uk/"+d["route"]+("?view=inside&topic=economics" if view=="economics" else "?view="+view)
    link=(f'<a class="native" href="{e(native)}" target="_blank" rel="noopener">Compare with the native Groe page ↗</a>' if not(view=="economics" and slug in ("natwest","british-airways")) else '<p>Dedicated native economics route not verified for this target.</p>')
    review=["The headline explains why the view matters","Artwork serves the mechanism and is legible","Facts have correct Source, scope, date and unit","The next investigation is clear"]
    checks=''.join(f'<label class="check"><input type="checkbox" data-criterion="{e(x)}">{e(x)}</label>' for x in review)
    return f'''<article class="panel {key}" data-enterprise="{slug}" data-view="{view}"><main class="canvas"><div class="intro"><div class="eyebrow">{e(d["industry"])} / {e(VIEWS[view])}</div><h1>{e(d["name"])}</h1><div class="thesis">{e(title)}</div><p class="lede">{e(d["lede"])}</p></div>{body}</main>
<aside class="inspector"><h2>Design review</h2><p>{e(d["name"])} · {e(VIEWS[view])}</p>{link}
<div class="block"><h3>Editorial headline</h3><textarea class="draft-thesis" rows="3" aria-label="Draft headline">{e(title)}</textarea><button class="primary apply-title">Apply draft</button> <button class="secondary reset-title">Reset</button><p class="edit-status" aria-live="polite"></p></div>
<div class="block"><h3>Artwork layout</h3><div class="seg"><label for="panorama">Panorama</label><label for="compact">Compact</label></div><p>{e(d["gap"])}</p></div>
<div class="block"><h3>Evidence display</h3><div class="seg"><label for="show-provenance">Show detail</label><label for="hide-provenance">Hide detail</label></div><p>Scope stays visible. These are fixed review examples, not live Source decisions.</p></div>
<div class="block"><h3>Review checklist</h3>{checks}<textarea class="notes" rows="3" placeholder="Owner’s design notes" aria-label="Owner design notes"></textarea><button class="secondary export">Export design draft</button><p>Local draft only. No approval, certification or change to Groe.</p></div>
</aside></article>'''

def build(output):
    entries=list(DATA)
    views=list(VIEWS)
    inputs=''.join(f'<input class="choice" type="radio" name="enterprise" id="{s}" aria-label="{e(DATA[s]["name"])}"{" checked" if s=="lloyds" else ""}>' for s in entries)
    inputs+=''.join(f'<input class="choice" type="radio" name="view" id="view-{v}" aria-label="{e(VIEWS[v])}"{" checked" if v=="inside" else ""}>' for v in views)
    groups={"mode":[("design","Design review"),("clean","Clean preview")],"artwork":[("panorama","Panorama"),("compact","Compact")],"evidence":[("show-provenance","Show detail"),("hide-provenance","Hide detail")]}
    for name, options in groups.items():
        inputs+=''.join(f'<input class="choice" type="radio" name="{name}" id="{id}" aria-label="{label}"{" checked" if i==0 else ""}>' for i,(id,label) in enumerate(options))
    labels=''.join(f'<label for="{s}">{e(DATA[s]["name"])}</label>' for s in entries)
    tabs=''.join(f'<label for="view-{v}">{e(VIEWS[v])}</label>' for v in views)
    selection=''
    for id in entries+["view-"+v for v in views]+[id for opts in groups.values() for id,_ in opts]:
        selection+=f'#{id}:checked~.shell label[for="{id}"]{{background:var(--ink);color:white;border-color:var(--ink)}}#{id}:focus-visible~.shell label[for="{id}"]{{outline:3px solid var(--gold);outline-offset:2px}}'
    for s in entries:
        for v in views:
            selection+=f'#{s}:checked~#view-{v}:checked~.shell .{s}-{v}{{display:grid}}'
    names=list(dict.fromkeys(d[k] for d in DATA.values() for k in ("art","inside")))
    art_css=''.join(f'.art-{i}{{background-image:url("data:image/webp;base64,{asset(name)}")}}' for i,name in enumerate(names))
    page=TEMPLATE.read_text().replace("__INPUTS__",inputs).replace("__ENTERPRISES__",labels).replace("__VIEWS__",tabs).replace("__SELECTION_CSS__",selection).replace("__ART_CSS__",art_css).replace("__PANELS__","".join(panel(s,DATA[s],v) for s in entries for v in views))
    output.write_text(page)

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("output",type=Path)
    build(parser.parse_args().output)
