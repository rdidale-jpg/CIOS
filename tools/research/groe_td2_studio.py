"""TD-2 design-review artifact, not runtime code.

Generate a standalone studio using exact *anonymous public* native snapshots
and registered artwork. Requires lxml for local design-review HTML parsing.
No JavaScript, live forms, canonical data, credentials or entitlement edits.
A public capture is not proof of owner-controlled promotion.
"""
from __future__ import annotations

import argparse
import base64
from copy import deepcopy
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from html import escape
import json
from pathlib import Path
from urllib.request import urlopen, Request
from urllib.parse import urljoin, urlsplit

from lxml import html, etree
from cios.applications.flora import mundara_views as art, mundara_p5 as p5, mundara_p51 as p51

BASE = "https://flora-current.onrender.com"
COMMIT = "e86fbf2859a70aacd4e883510f0c36b15d5a4292"
ROUTES = {
    "lloyds": "/mundara/uk/banking/lloyds", "natwest": "/mundara/uk/banking/natwest",
    "easyjet": "/mundara/uk/aviation/easyjet", "british-airways": "/mundara/uk/aviation/british-airways",
}
VIEWS = {"landscape": "?view=landscape", "inside": "?view=inside", "economics": "?view=inside&topic=economics", "forces": "?view=forces"}
BENCHMARKS = ("lloyds", "easyjet")
LABELS = {"lloyds": "Lloyds Banking Group", "natwest": "NatWest Group",
          "easyjet": "easyJet", "british-airways": "British Airways"}
TARGETS = {
    "natwest": dict(title="How customer funding becomes banking returns",
                    art="p54-natwest", stages=("Customer funding","Origination and payments","Income and credit risk","Operations and technology","Returns and resilience","Leadership and accountability"),
                    groups=(("Customer businesses",(0,1)),("Shared service and controls",(2,3)),("Direction and returns",(4,5))),
                    forces=("Which regulatory perimeter and service obligations apply?","How are funding costs, income and impairments changing?","How do customer access and service outcomes differ?","What have disclosed technology changes actually delivered?","Which resilience and conduct outcomes are measured?","Where do evidenced climate exposures and obligations sit?")),
    "british-airways": dict(title="How a network becomes a reliable passenger journey",
                           art="p54-british-airways",stages=("Network and demand","Fleet and crew","Passenger and airport service","Continuity and recovery","Airline economics","Leadership and partners"),
                           groups=(("Customer and capacity",(0,1)),("A productive aircraft and service system",(2,3)),("Direction and returns",(4,5))),
                           forces=("Which route, airport and airspace permissions apply?","How do unit revenues, fuel and labour affect returns?","Which travel demand and service trends are evidenced?","What continuity and maintenance capability is actually delivered?","Which safety, passenger and resilience obligations apply?","What fuel and fleet changes are delivered versus planned?")),
}


def _get(path):
    url = BASE + path
    with urlopen(Request(url, headers={"User-Agent":"Groe-Design-Review/1.0"}), timeout=25) as r:
        if r.status != 200 or r.url != url:
            raise ValueError("Native public response changed or redirected")
        body = r.read(2*1024*1024 + 1)
        if len(body) > 2*1024*1024:
            raise ValueError("Unbounded native view")
        return body


def known_pages():
    return [(subject,view,path+query) for subject,path in ROUTES.items() for view,query in VIEWS.items()
            if view != "economics" or subject in BENCHMARKS]


def capture(directory):
    if json.loads(_get("/deployment"))["commit_sha"] != COMMIT:
        raise ValueError("Unreviewed native release")
    directory.mkdir(parents=True, exist_ok=True)
    def one(job):
        subject, view, route = job
        raw = _get(route)
        filename = subject+"-"+view+".html"
        directory.joinpath(filename).write_bytes(raw)
        return filename, dict(route=route,sha256=sha256(raw).hexdigest(),bytes=len(raw))
    with ThreadPoolExecutor(max_workers=3) as pool:
        pages=dict(pool.map(one,known_pages()))
    if json.loads(_get("/deployment"))["commit_sha"] != COMMIT:
        raise ValueError("Native release changed during capture")
    directory.joinpath("capture.json").write_text(json.dumps(dict(commit=COMMIT,pages=pages),indent=2,sort_keys=True))


def _parse(directory, subject, view, receipt):
    name=subject+"-"+view+".html"
    raw=directory.joinpath(name).read_bytes()
    expected=receipt["pages"][name]
    route=ROUTES[subject]+VIEWS[view]
    if expected["route"]!=route or expected["sha256"]!=sha256(raw).hexdigest() or expected["bytes"]!=len(raw):
        raise ValueError("Native snapshot mismatch")
    doc=html.document_fromstring(raw)
    if len(doc.xpath("//main[@id='content']"))!=1:
        raise ValueError("Unexpected native layout")
    return doc


def _fragment(value):
    return html.fragment_fromstring(value)


def _target_proposal(doc, subject, view, directory, receipt):
    """Proposed native compositions. Reuse retained target evidence, not benchmark facts."""
    config=TARGETS[subject]
    main=doc.xpath("//main[@id='content']")[0]
    if view=="inside":
        stages=main.xpath(".//section[contains(concat(' ',normalize-space(@class),' '),' p73-journey ')]")
        if len(stages)!=1:
            raise ValueError("Existing target journey unavailable")
        journey=deepcopy(stages[0])
        stage_cards=journey.xpath(".//article[contains(concat(' ',normalize-space(@class),' '),' p73-stage ')]")
        headings=[" ".join(x.xpath("./h3[1]//text()")).strip() for x in stage_cards]
        if headings!=list(config["stages"]):
            raise ValueError("Target journey scope changed")
        for i,card in enumerate(stage_cards):
            card.set("id","td2-mechanism-"+str(i))
        for i in reversed(range(len(main))): main.remove(main[i])
        main.append(_fragment(f'<header class="p51-title"><p class="kicker">Inside {escape(LABELS[subject])} · proposed design</p><h1>{escape(config["title"])}</h1></header>'))
        main.append(_fragment('<figure class="p5-panorama">'+p51.image(config["art"],"Existing conceptual Groe enterprise illustration",eager=True)+
                              '<figcaption class="p51-note">Existing original enterprise artwork. A dedicated operating cutaway and hotspot coordinates need visual approval; these are not actual facilities.</figcaption></figure>'))
        main.append(_fragment(p51.stages("Follow a decision through the system","|".join(config["stages"]),note="Proposed conceptual mechanism; existing eligible facts remain in the linked sections.")))
        for label, indexes in config["groups"]:
            cards="".join(f'<article><h3><a href="#td2-mechanism-{i}">{escape(config["stages"][i])}</a></h3><p>Explore the existing scoped evidence and open questions.</p></article>' for i in indexes)
            main.append(_fragment(f'<section><h2>{escape(label)}</h2><div class="p51-cards">{cards}</div></section>'))
        main.append(journey)
    elif view=="economics":
        for i in reversed(range(len(main))): main.remove(main[i])
        main.append(_fragment(f'<header class="p51-title"><p class="kicker">{escape(LABELS[subject])} · proposed economics detail</p><h1>{escape(LABELS[subject])} economics</h1></header>'))
        if subject=="natwest":
            land=_parse(directory,subject,"landscape",receipt)
            selected=land.xpath("//section[contains(concat(' ',normalize-space(@class),' '),' p73-financial ')]")
            if len(selected)!=1:
                raise ValueError("Existing exact NatWest economics not available")
            main.append(deepcopy(selected[0]))
            main.append(_fragment('<section class="p51-watch"><h2>What to watch</h2><p>Compare H1 IFRS statutory consolidated income, expenses, impairment and profit only on their matching reporting basis. Existing typed statement source details remain attached above. Segment economics and the underlying bridge need separate evidence.</p></section>'))
        else:
            main.append(_fragment(p51.stages("How network airline revenue turns into returns","Capacity & yield|Fuel and crew|Airport and service costs|Operating returns",family="financial",note="Conceptual mechanism only. Do not use easyJet or IAG group values as BA airline results.")))
            main.append(_fragment('<section class="p51-watch"><h2>Reported economics</h2><p class="p51-gap">Held: an independently eligible matched-period British Airways airline-perimeter revenue and cost bridge has not been established. No substitute values or financial chart.</p></section>'))
    elif view=="forces":
        # Retain actual target disclosures and add differentiated questions, not conclusions.
        items="".join(f'<article><p class="kicker">{name}</p><h3>{escape(q)}</h3><p>Research question, not an established impact.</p></article>'
                      for name,q in zip(("Political","Economic","Social","Technological","Legal","Environmental"),config["forces"],strict=True))
        proposed=_fragment('<section class="p5-forces"><h2>External forces · PESTLE</h2>'+items+
            '<h2>SWOT · analytical hypotheses</h2><p class="p51-gap">Strengths, weaknesses, opportunities and threats require independently evidenced enterprise-specific reasoning. No unsupported SWOT conclusion is added.</p></section>')
        main.insert(0,proposed)
    elif view=="landscape":
        main.append(_fragment('<section class="p51-system-preview"><div><h2>'+escape(config["title"])+'</h2><p>Proposed Inside journey: follow the business mechanisms, underlying observations and economic model. Open the matching TD-2 preview in the design studio.</p></div>'+p51.image(config["art"])+'</section>'))
    return doc


def sanitize(doc):
    """Offline read-only presentation. Block active content and network assets."""
    for elt in doc.xpath("//script|//iframe|//object|//embed|//base|//link|//form|//meta[@http-equiv]"):
        elt.drop_tree()
    head=doc.xpath("//head")[0]
    meta=etree.Element("meta",{"http-equiv":"Content-Security-Policy",
                               "content":"default-src 'none'; img-src data:; style-src 'unsafe-inline'; font-src data:; connect-src 'none'; form-action 'none'; base-uri 'none'"})
    head.insert(0,meta)
    for elt in doc.iter():
        if not isinstance(elt.tag,str):
            continue
        for k in list(elt.attrib):
            if k.lower().startswith("on") or k.lower() in {"srcset","autofocus","action","formaction","ping","autoplay"}:
                del elt.attrib[k]
        if elt.tag=="img":
            src=elt.get("src","")
            if src in art.ART_ROUTES:
                elt.set("src","data:image/webp;base64,"+base64.b64encode(art.artwork(src)).decode())
            elif not src.startswith(("data:image/png;base64,","data:image/webp;base64,","data:image/jpeg;base64,","data:image/svg+xml;base64,")):
                elt.attrib.pop("src",None)
            elt.set("loading","eager")
        elif elt.tag=="a":
            href=elt.get("href","")
            if href.startswith("#"):
                continue
            # Only public product routes and HTTPS source attribution.
            url=urljoin(BASE,href)
            if href.startswith("/") and not href.startswith("//") and not href.startswith("/mundara/uk"):
                elt.attrib.pop("href",None); continue
            if not href or urlsplit(url).scheme!="https":
                elt.attrib.pop("href",None);continue
            elt.set("href",url);elt.set("target","_blank");elt.set("rel","noopener noreferrer")
        elif "src" in elt.attrib:
            del elt.attrib["src"]
        if elt.tag=="button":
            elt.set("disabled","disabled")
    return html.tostring(doc,encoding="unicode",method="html",doctype="<!doctype html>")


STYLE="""body{margin:0;background:#f3f0e7;color:#244c3c;font:16px/1.55 system-ui,sans-serif}*{box-sizing:border-box}header{padding:20px clamp(18px,4vw,48px);background:#fffdf6;border-bottom:1px solid #d1dbcc}h1,h2,h3{font:normal 2rem/1.2 Georgia,serif;margin:0 0 14px}h1{font-size:clamp(29px,4vw,45px)}h2{font-size:30px}h3{font-size:23px}main{max-width:1500px;padding:24px clamp(12px,3vw,36px);margin:auto}p{margin:0 0 12px}a{color:inherit;text-underline-offset:3px}nav{display:flex;gap:10px;flex-wrap:wrap;margin:12px 0 24px}nav a,.live{display:inline-block;background:#fffdf6;border:1px solid #c6d0bf;border-radius:7px;padding:10px 15px;font-weight:600}.notice{background:#e8ece0;border-left:3px solid #7b967d;padding:14px 18px;margin-bottom:16px}.comparison{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin:20px 0}.comparison article{background:#fffdf6;padding:18px;border:1px solid #d1dbcc;border-radius:8px}.row{margin:20px 0 35px}.role{color:#5b6c5f;font-size:13px;letter-spacing:.06em;text-transform:uppercase}details{background:#fffdf6;border:1px solid #d1dbcc;border-radius:8px;margin:9px 0;overflow:hidden}summary{cursor:pointer;font-weight:650;padding:15px 18px}.frame{padding:0 8px 8px}.frame p{padding:8px 10px;margin:0;font-size:13px}iframe{border:1px solid #d1dbcc;border-radius:5px;width:100%;height: min(1060px, 86vh);min-height:660px;background:#fffdf6}footer{margin-top:24px;color:#5b6c5f;font-size:13px}section{scroll-margin-top:15px}code{overflow-wrap:anywhere}@media(max-width:680px){.comparison{grid-template-columns:1fr}iframe{min-height:620px}}</style>"""


def build(directory, output):
    receipt=json.loads(directory.joinpath("capture.json").read_text())
    if receipt["commit"]!=COMMIT or len(receipt["pages"])!=14:
        raise ValueError("Unauthorised native capture scope")
    sections=[]
    for key,left,right in (("banking","lloyds","natwest"),("aviation","easyjet","british-airways")):
        sections.append(f'<section id="{key}"><h2>{key.title()} design family</h2><div class="comparison"><article><p class="role">Current benchmark</p><h3>{LABELS[left]}</h3><p>Exact native benchmark, including actual landscape, operating system, dedicated economics and forces.</p></article><article><p class="role">Calibration target</p><h3>{LABELS[right]}</h3><p>Proposed native components, preserving current scoped disclosures and explicitly holding unsupported material.</p></article></div>')
        for subject in (left,right):
            sections.append(f'<div class="row"><h3>{LABELS[subject]}</h3>')
            for view in ("inside","landscape","economics","forces"):
                proposed=subject not in BENCHMARKS
                input_view="landscape" if proposed and view=="economics" else view
                doc=_parse(directory,subject,input_view,receipt)
                if proposed:
                    doc=_target_proposal(doc,subject,view,directory,receipt)
                snap=sanitize(doc)
                label=("Proposed · " if proposed else "Native benchmark · ")+view.title()
                live_route=ROUTES[subject]+VIEWS[input_view]
                op=" open" if view=="inside" and subject==left and key=="banking" else ""
                sections.append(f'<details{op}><summary>{escape(label)}</summary><div class="frame"><p>Snapshot / design preview · no live forms or scripts. <a class="live" href="{BASE+escape(live_route)}" target="_blank" rel="noopener">Open actual native {input_view}</a></p><iframe title="{escape(LABELS[subject]+" "+label)}" sandbox="allow-popups allow-popups-to-escape-sandbox" loading="lazy" srcdoc="{escape(snap,quote=True)}"></iframe></div></details>')
            sections.append('</div>')
        sections.append('<p><a href="#top">Back to design families</a></p></section>')
    body='<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Groe · Twin Design Studio TD-2</title><style>'+STYLE+'</head><body><header id="top"><h1>Groe · Twin Design Studio</h1><p>Reference-led design calibration · owner preview</p></header><main><div class="notice">The native Lloyds and easyJet experiences are the reference — not a replacement template. Expand each view to compare it with the proposed NatWest or British Airways journey. All imagery and native styling are embedded. Linked live routes remain separate.</div><nav><a href="#banking">Banking · Lloyds / NatWest</a><a href="#aviation">Aviation · easyJet / British Airways</a></nav>'+"".join(sections)+f'<footer>Native capture commit <code>{COMMIT}</code>. Proposed target views are review artifacts only; no production deployment, factual admission, certification or source grants. Dedicated target operating cutaway artwork and hotspot geometry await owner commissioning. JavaScript disabled in all snapshots.</footer></main></body></html>'
    output.write_text(body,encoding="utf-8")


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("directory",type=Path)
    parser.add_argument("output",type=Path)
    parser.add_argument("--capture",action="store_true")
    args=parser.parse_args()
    if args.capture: capture(args.directory)
    build(args.directory,args.output)
