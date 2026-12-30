"""Bounded self-review refresh using existing public owners and native HTTP.

No private/canonical access, publication or new store. A completed isolated
candidate review is not a production release/authorization. No research
payload, claimed amount, template state, screenshot pass or Source permission
is accepted. The page/art readers are trusted test/operator adapters.
"""
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
import json
from hashlib import sha256

from tools.research import groe_factory_view_binding as binding, groe_native_quality as design
from cios.applications.flora import mundara_li1_evidence as li1

P5=design.p5
SLOT_SUBJECTS={
    binding.LBG:(P5.LLOYDS,P5.BANKING), binding.EZJ:(P5.EASYJET,P5.AVIATION),
    binding.AIR:(P5.AVIATION,), binding.BANK:(P5.BANKING,),
    binding.BANK_SECTOR:(P5.BANKING,), binding.AIR_SECTOR:(P5.AVIATION,),
    binding.NWG:(), binding.BA:(),
}
# Only these four have established exact native public presentation bindings.
# Cohort calculations are candidate-only, even when the industry route exists.
BOUND=frozenset((binding.LBG,binding.EZJ,binding.BANK_SECTOR,binding.AIR_SECTOR))
TWIN_ROUTES={P5.LLOYDS:binding.LBG,P5.EASYJET:binding.EZJ}
SECTOR_ROUTES={P5.BANKING:binding.BANK_SECTOR,P5.AVIATION:binding.AIR_SECTOR}


def _hash(obj):
    return sha256(json.dumps(obj,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()


def _text(node):
    return " ".join(" ".join(v for n in node.walks() for v in n.data).split())


def _elements(node,tag=None,cls=None):
    return [n for n in node.walks() if (tag is None or n.tag==tag) and (cls is None or n.has(cls))]


def _main(raw):
    return design._one(_elements(design.Document(raw).root,"main"),"native main")


def _twin_content(doc,main,slot,receipt):
    _slug,_row_id,source_id,_labels=binding.PUBLIC_ROWS[slot]
    title=li1.ROWS[source_id][0][2]
    cards=[a for a in _elements(doc,"article") if any(c.tag=="h3" and _text(c)==title for c in a.children)]
    if receipt["result"] is None:
        return [] if title not in _text(doc) else ["withdrawn_twin_claim_visible"]
    if title not in _text(main):
        return ["missing_visible_twin_claim"]
    result=receipt["result"]
    expected=[(m["label"],str(m["value"])+" "+m["unit"]) for m in result["measures"]]
    revisions={d["revision"] for d in receipt["inputs"]}
    full=0
    for card in cards:
        terms=_elements(card,"dl","twin-measures")
        if terms:
            if len(terms)!=1:
                return ["ambiguous_financial_card"]
            labels=[_text(n) for n in _elements(terms[0],"dt")]
            values=[_text(n) for n in _elements(terms[0],"dd")]
            if list(zip(labels,values,strict=True))!=expected:
                return ["rendered_measure_differs_from_owner"]
            codes={_text(n) for n in _elements(card,"code")}
            if not revisions.issubset(codes):
                return ["missing_exact_source_revision"]
            full+=1
        # Some existing summary cards use a UL instead of a DL. Check every
        # explicitly displayed metric there, not just a correct duplicate.
        for item in _elements(card,"li"):
            shown=_text(item)
            for label,value in expected:
                if shown.startswith(label+":") and shown!=label+": "+value:
                    return ["duplicated_summary_measure_differs_from_owner"]
        txt=_text(card)
        if any(s not in txt for s in (result["scope"],result["period"],result["explanation"])):
            return ["rendered_scope_or_explanation_differs_from_owner"]
    return [] if full else ["missing_exact_evidence_card"]


def _brief_snapshot(path):
    """Existing owner chooses the editorial coverage, not this integration.
    Capture all selected card identities and actual eligible source bindings.
    """
    from cios.applications.flora import mundara_p55_intelligence as brief_owner
    items=brief_owner.collect(path)
    rendered=brief_owner.render(items,path)
    return items,rendered,sha256(rendered.encode()).hexdigest()


def _brief_cards(node):
    brief=design._one([n for n in node.walks() if n.attrs.get("id")=="intelligence-brief"],"industry brief")
    cards=_elements(brief,"article")
    return cards


def _card_signature(card):
    return dict(headings=[_text(n) for n in _elements(card,"h3")],
                source_codes=[_text(n) for n in _elements(card,"code")],
                links=[n.attrs.get("href") for n in _elements(card,"a")],
                text=_text(card))


def _industry_brief_content(main,path):
    """Reconcile the existing scoped enterprise observations, not invent a
    cohort or insist a particular observation survive editorial selection.
    """
    items,rendered,_digest=_brief_snapshot(path)
    cards=_brief_cards(main)
    expected=_brief_cards(design.Document(rendered).root)
    if [_card_signature(a) for a in cards]!=[_card_signature(a) for a in expected]:
        return ["native_industry_brief_differs_from_current_owner"]
    for card in cards:
        code=[_text(n) for n in _elements(card,"code")]
        matches=[i for i in items if code==[i.identifier,i.revision]+([i.binding] if i.binding else [])]
        if len(matches)!=1:
            return ["industry_brief_source_not_uniquely_current"]
        item=matches[0]
        txt=_text(card)
        if any(s not in txt for s in (item.title,item.summary,item.period,item.scope)) or not all(
            any(n.attrs.get("href")==p for n in _elements(card,"a")) for p,_ in item.contributors):
            return ["industry_brief_subject_scope_or_revision_differs"]
    return []


def _sector_content(main,receipt):
    charts=_elements(main,"section","p6-composition")
    if receipt["result"] is None:
        return [] if not charts and _elements(main,cls="p6-no-composition") else ["unavailable_sector_composition_visible_or_unlabelled"]
    if len(charts)!=1:
        return ["missing_or_ambiguous_sector_composition"]
    chart=charts[0];result=receipt["result"]
    actual=[(n.attrs.get("data-component"),Decimal(n.attrs["data-value"])) for n in _elements(chart,cls="p6-component-tile")]
    expected=[(c["label"],Decimal(c["value"])) for c in result["components"]]
    if len(actual)!=len(expected) or dict(actual)!=dict(expected):
        return ["sector_component_differs_from_owner"]
    text=_text(chart)
    if result["scope"] not in text or result["period"] not in text:
        return ["missing_sector_reporting_scope"]
    codes={_text(n) for n in _elements(chart,"code")}
    if not {v for d in receipt["inputs"] for v in (d["revision"],d["locator"])}.issubset(codes):
        return ["missing_sector_source_provenance"]
    key=design._one(_elements(chart,"ul","p6-component-key"),"component key")
    legends=[_text(n) for n in _elements(key,"li")]
    if len(legends)!=len(expected) or any(not any(label in entry and f"{value:.1f}‰ UK weight" in entry for entry in legends) for label,value in expected):
        return ["sector_legend_differs_from_owner"]
    return []


def content(route,raw,snapshot):
    """Actual native scope/value/source readback, distinct from design PASS."""
    try:
        path,view,topic=design.ROUTES[route]
        doc=design.Document(raw).root
        main=design._one(_elements(doc,"main"),"native main")
        if path in TWIN_ROUTES and (view=="landscape" or topic=="economics"):
            return _twin_content(doc,main,TWIN_ROUTES[path],snapshot.receipts[TWIN_ROUTES[path]])
        if path in SECTOR_ROUTES and view=="landscape":
            return (_sector_content(main,snapshot.receipts[SECTOR_ROUTES[path]]) +
                    _industry_brief_content(main,path))
        return []  # design/journey only, other population/claim checks stay with existing owners
    except (KeyError,ValueError,TypeError,InvalidOperation,AttributeError):
        return ["invalid_native_content_shape"]


@dataclass(frozen=True)
class Review:
    snapshot: binding.ReviewSnapshot
    routes: dict
    digest: str


def _review(snapshot,routes):
    if set(routes)!=set(design.ROUTES) or binding._snapshot(snapshot.receipts).digest!=snapshot.digest:
        raise ValueError("Incomplete review")
    return Review(snapshot,routes,_hash({"owner":snapshot.digest,"routes":routes}))


def run(*,read_page,art_read,previous=None,stimuli=()):
    """Route only existing owner changes; verify complete finite impact set.

    Baseline first covers sixteen routes. Later owner stimuli nominate only
    their enterprise/industry views. Compare the small eight-slot inventory
    before returning; any unreported change or unstable read holds the entire
    candidate. No persisted review snapshot or production worker is created.
    """
    if previous is None:
        if tuple(stimuli):
            raise ValueError("Baseline has no change stimuli")
        snapshot=binding.initial()
        changed=nominated=tuple(sorted(binding.SLOTS))
        selected=set(design.ROUTES)
        routes={}
    else:
        if type(previous) is not Review or _review(previous.snapshot,previous.routes).digest!=previous.digest:
            raise ValueError("Unverified isolated predecessor")
        refresh=binding.refresh(previous.snapshot,stimuli)
        snapshot=refresh["snapshot"];changed=refresh["changed"];nominated=refresh["nominated"]
        subjects={s for slot in nominated for s in SLOT_SUBJECTS[slot]}
        selected={r for r,t in design.ROUTES.items() if t[0] in subjects}
        routes=dict(previous.routes)
    errors=[]
    briefs={p:_brief_snapshot(p)[2] for p in SECTOR_ROUTES}
    for route in design.ROUTES:
        if route not in selected:
            continue
        try:
            raw=read_page(route)
            d=design.evaluate(route,raw,art_read=art_read)
            problems=content(route,raw,snapshot)
            path,view,topic=design.ROUTES[route]
            covered=(path in TWIN_ROUTES and (view=="landscape" or topic=="economics")) or (path in SECTOR_ROUTES and view=="landscape")
            routes[route]=dict(page_sha256=sha256(raw.encode()).hexdigest(),design=d,
                content="HOLD" if problems else ("TARGETED_CHECKED" if covered else "JOURNEY_ONLY"),
                content_reasons=problems,brief_digest=briefs.get(route))
        except (OSError,ValueError,TypeError,AttributeError):
            routes[route]=dict(page_sha256=None,design={"disposition":"HOLD","reasons":["native_read_unavailable"]},
                content="HOLD",content_reasons=["native_read_unavailable"])
    # A previously held unselected route cannot silently become successful.
    errors.extend(r for r,out in routes.items() if out["design"]["disposition"]!="DESIGN_PASS" or out["content"]=="HOLD")
    if (binding.initial()!=snapshot or any(_brief_snapshot(p)[2]!=v or
            routes.get(p,{}).get("brief_digest")!=v for p,v in briefs.items())):
        errors.append("owner_drift_or_unreported_impact")
    candidate=_review(snapshot,routes)
    return dict(candidate=candidate,review_status="HOLD" if errors else "DESIGN_CONTENT_IMPACT_CHECKED",
                failed=tuple(sorted(errors)),rendered=tuple(r for r in design.ROUTES if r in selected),
                nominated=nominated,changed=changed,independent_unbound_slots=tuple(sorted(binding.SLOTS-BOUND)),
                publication="HOLD_NEEDS_BOUND_EXPERIENCE_AND_EFFECTIVE_PUBLICATION_AUTHORITY",
                authority="isolated public owner-read only; no canonical promotion or publication")
