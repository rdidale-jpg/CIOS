"""Candidate-only native presentation contract. Never a canonical admission gate.

This read-only check compares an independently generated native page against an
explicitly versioned design contract. It neither renders untrusted research HTML
nor publishes, signs, grants rights, or chooses source eligibility. Data values,
data-dependent charts and explanations are tested at their existing evidence
owners, not frozen into image/HTML snapshots here.
"""
from dataclasses import dataclass, field
from hashlib import sha256
from html.parser import HTMLParser
import json
from pathlib import Path

from cios.applications.flora import mundara_experience as experience, mundara_p5 as p5
from cios.applications.flora import mundara_views

BASELINE = "e86fbf2859a70aacd4e883510f0c36b15d5a4292"
CONTRACT = Path(__file__).resolve().parents[2] / "docs/flora-runtime/groe-twin-factory/native-quality-v1.json"
SECTOR_VARIANTS = CONTRACT.with_name("native-quality-v1-eligible-sector.json")
SECTOR_ROUTES = {p5.BANKING:"banking", p5.AVIATION:"aviation"}
SUBJECTS = {p5.LLOYDS:"economics", p5.EASYJET:"economics",
            p5.BANKING:"funding-lending", p5.AVIATION:"capacity-mechanism"}
ROUTES = {p5.url(path,view,topic):(path,view,topic) for path,detail in SUBJECTS.items()
          for view,topic in (("landscape",None),("inside",None),("forces",None),("inside",detail))}
# Protect layout primitives and permanent exploration routes. A reported/derived
# chart may legitimately disappear when its exact Source becomes ineligible.
SHELL = frozenset({"p51-lead","p51-title","p51-detail-title","p5-panorama",
    "p51-stages","p51-system-preview","p51-related","p52-force-index",
    "p6-structure","p6-activities","p54-p58-ecosystem","p5-threads","p57-executive"})
VOID = frozenset("area base br col embed hr img input link meta param source track wbr".split())


def digest(data):
    return sha256(data).hexdigest()


@dataclass
class Node:
    tag: str
    attrs: dict = field(default_factory=dict)
    children: list = field(default_factory=list)
    data: list = field(default_factory=list)

    def walks(self):
        yield self
        for child in self.children:
            yield from child.walks()

    def has(self, name):
        return name in self.attrs.get("class","").split()

    def attribute_tuple(self, names):
        return [self.attrs.get(name,"") for name in names]


class Document(HTMLParser):
    def __init__(self, raw):
        super().__init__(convert_charrefs=True)
        self.root = Node("document")
        self.stack = [self.root]
        self.feed(raw)
        self.close()

    def handle_starttag(self,tag,attrs):
        node=Node(tag,dict(attrs))
        self.stack[-1].children.append(node)
        if tag not in VOID:
            self.stack.append(node)

    def handle_startendtag(self,tag,attrs):
        self.handle_starttag(tag,attrs)
        if tag not in VOID:
            self.handle_endtag(tag)

    def handle_endtag(self,tag):
        for i in range(len(self.stack)-1,0,-1):
            if self.stack[i].tag == tag:
                del self.stack[i:]
                return

    def handle_data(self,data):
        self.stack[-1].data.append(data)


def _one(nodes, description):
    if len(nodes)!=1:
        raise ValueError("Missing or non-unique "+description)
    return nodes[0]


def _anchors(node):
    return [a.attribute_tuple(("href","class","style","aria-current")) for a in node.walks() if a.tag=="a"]


def structure(raw):
    """Extract durable design only. No text/numeric content or current eligibility."""
    if not isinstance(raw,str) or not raw or len(raw)>2_000_000:
        raise ValueError("Invalid native page")
    doc=Document(raw).root
    all_nodes=list(doc.walks())
    main=_one([n for n in all_nodes if n.tag=="main"],"main")
    if main.attrs.get("id")!="content":
        raise ValueError("Unrecognised native content")
    nodes=list(main.walks())
    if any(n.tag in {"iframe","object","embed"} for n in nodes):
        raise ValueError("Foreign presentation")
    if any(not experience.visitor_link(n.attrs.get("href","")) for n in all_nodes
           if n.tag=="a" and n.attrs.get("href")):
        raise ValueError("Non-public navigation")
    nav={}
    for key in ("p5-return","p5-perspectives"):
        n=_one([n for n in all_nodes if n.tag=="nav" and n.has(key)],key)
        nav[key]=_anchors(n)
    art=[n.attribute_tuple(("src","class","style","alt","width","height")) for n in nodes if n.tag=="img"]
    if not art or any(row[0] not in mundara_views.ART_ROUTES for row in art):
        raise ValueError("Unknown or missing approved art")
    return {
      "styles":[digest("".join(n.data).encode()) for n in all_nodes if n.tag=="style"],
      "main":main.attribute_tuple(("id","class","style","aria-hidden"))+["hidden" in main.attrs],
      "surroundings":[n.attribute_tuple(("class","style","aria-hidden"))+["hidden" in n.attrs] for n in all_nodes if n.tag=="body" or n.has("p5-layout") or n.has("p5-rail")],
      "linked_styles":[n.attribute_tuple(("href","media","integrity")) for n in all_nodes if n.tag=="link" and "stylesheet" in n.attrs.get("rel","").split()],
      "shell":[[n.tag,n.attrs.get("class",""),n.attrs.get("style",""),"hidden" in n.attrs,n.attrs.get("data-composition",""),n.attrs.get("aria-hidden","")]
               for n in main.children if SHELL.intersection(n.attrs.get("class","").split())],
      "art":art,
      "navigation":nav,
      "hotspots":[_anchors(n) for n in nodes if n.has("p5-panorama")],
    }


def load_contract():
    c=json.loads(CONTRACT.read_text())
    if c["baseline"]!=BASELINE or set(c["routes"])!=set(ROUTES) or c["version"]!="groe-native-quality-v1":
        raise ValueError("Unreviewed design contract")
    return c


def _evaluate(route, raw, *, art_read, contract):
    """Explicit candidate result, fail closed; never changes the accepted baseline."""
    errors=[]
    try:
        c=contract
        if route not in ROUTES or route not in c["routes"]:
            raise ValueError("No approved native template for route")
        actual=structure(raw)
        expected=c["routes"][route]
        for key in ("styles","linked_styles","main","surroundings","shell","art","navigation","hotspots"):
            if actual[key]!=expected[key]:
                errors.append("protected_"+key+"_changed")
        for asset in sorted({r[0] for r in expected["art"]}):
            data=art_read(asset)
            if not isinstance(data,bytes) or digest(data)!=c["art_sha256"][asset]:
                errors.append("approved_art_bytes_changed")
    except (ValueError,KeyError,TypeError,OSError,AttributeError):
        errors.append("unrecognised_or_unavailable_native_candidate")
    return {"route":route,"disposition":"HOLD" if errors else "DESIGN_PASS",
            "reasons":sorted(set(errors)),"authority":"design check only; no publication or Source authority"}


def _sector_design_state(route):
    # Exactly the same public-owned native economic structure selection as
    # overview_components. Never accept a research/caller-provided state.
    if route not in SECTOR_ROUTES:
        return None
    from cios.applications.flora import mundara_p6_taxonomy as taxonomy
    model=taxonomy.composition(SECTOR_ROUTES[route])
    return digest(json.dumps(model,sort_keys=True,default=str,separators=(",",":")).encode()) if model else None


def evaluate(route, raw, *, art_read):
    try:
        contract=load_contract()
        selected=_sector_design_state(route)
        if selected is not None:
            c=json.loads(SECTOR_VARIANTS.read_text())
            if c["baseline"]!=BASELINE or c["version"]!="groe-native-quality-v1-sector-eligible" or set(c["routes"])!=set(SECTOR_ROUTES):
                raise ValueError("Unreviewed eligible sector design")
            contract={"routes":contract["routes"]|{route:c["routes"][route]},
                      "art_sha256":contract["art_sha256"]|c["art_sha256"]}
        result=_evaluate(route,raw,art_read=art_read,contract=contract)
        if _sector_design_state(route)!=selected:
            result=dict(result,disposition="HOLD",reasons=sorted(set(result["reasons"]+["owner_selection_changed_during_design_check"])))
        return result|{"variant":"eligible_sector" if selected is not None else "standard_or_partial",
                       "sector_selection_digest":selected}
    except (OSError,ValueError,KeyError,TypeError):
        return {"route":route,"disposition":"HOLD","reasons":["approved_contract_unavailable"],"authority":"design check only; no publication or Source authority"}


def evaluate_set(pages,*,art_read):
    """No partial release masquerades as a full benchmark regression."""
    receipts=[evaluate(r,pages.get(r),art_read=art_read) for r in ROUTES]
    return {"disposition":"DESIGN_PASS" if set(pages)==set(ROUTES) and
            all(r["disposition"]=="DESIGN_PASS" for r in receipts) else "HOLD",
            "routes":receipts, "authority":"design checks only; require content, browser and impact QA"}
