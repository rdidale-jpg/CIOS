"""Independent source-series templates for new *atomic* reporting periods.

A trusted, immutable PUBLIC catalogue can approve a reusable original-data
layout once. A research row supplies only the proposed reporting period,
original locator/digest and candidate value. No caller selector, URL pattern,
semantic mapping, source rights, publication date or private identity is used.
Explicit original context and exact bytes still have to match in prepare().
"""
from datetime import date, datetime, timezone
from hashlib import sha256
import re
from urllib.parse import urlsplit

from . import groe_factory_verify as ver

FIELDS={"sector","subject","field","scope","basis","unit","kind","format",
        "url_template","period_kind","selector","context","publication_selector",
        "publisher","label","review_ref"}
TOKENS={"period","start","end","year"}
MAX_CACHE=64*1024*1024

def require(ok):
    ver.require(ok)

def period(kind, value):
    require(isinstance(value,str))
    if kind=="day":
        require(bool(re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}",value)))
        start=end=date.fromisoformat(value)
    else:
        require(kind in ("calendar_year","april_financial_year")
                and bool(re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}/[0-9]{4}-[0-9]{2}-[0-9]{2}",value)))
        start,end=map(date.fromisoformat,value.split("/"))
        require(start.year>=1900)
        if kind=="calendar_year":
            require((start.month,start.day,end.month,end.day)==(1,1,12,31) and start.year==end.year)
        else:
            require((start.month,start.day,end.month,end.day)==(4,1,3,31) and end.year==start.year+1)
    require(1900<=start.year<=datetime.now(timezone.utc).year and end<=datetime.now(timezone.utc).date())
    return {"period":value,"start":start.isoformat(),"end":end.isoformat(),"year":str(start.year)}

def render(value, params, *, allowed=TOKENS):
    if type(value) is int:
        require(0<=value<=100000);return value
    require(isinstance(value,str) and 0<len(value)<=300)
    tokens=re.findall(r"\{([a-z_]+)\}",value)
    require(set(tokens)<=allowed and not re.search(r"[{}]",re.sub(r"\{[a-z_]+\}","",value)))
    result=re.sub(r"\{([a-z_]+)\}",lambda m:params[m[1]],value)
    require(0<len(result)<=300 and not any(ord(c)<32 for c in result))
    return result

def selector(seq,params):
    require(isinstance(seq,list) and 1<=len(seq)<=12)
    return [render(v,params) for v in seq]

def resolved(rule, params):
    # Strict URL template: fixed HTTPS host/path, no expressions in hostname,
    # query, credentials or fragments, no broad wildcard or regex.
    template=rule["url_template"]
    u=urlsplit(template)
    require(u.scheme=="https" and u.netloc==u.hostname and not any(c in u.netloc for c in "{}")
            and not u.query and not u.fragment and u.path.startswith("/")
            and not any(c in u.path for c in "*\\%") and "{" in u.path
            and "//" not in u.path and not any(part in (".","..") for part in u.path.split("/")))
    url=render(template,params,allowed={"start","end","year"})
    context=[]
    for sel,expected in rule["context"]:
        require(isinstance(expected,str))
        context.append([selector(sel,params),render(expected,params)])
    return url,selector(rule["selector"],params),context,selector(rule["publication_selector"],params)

def validate(rules,*,reviewer):
    require(isinstance(rules,list) and len(rules)<=500)
    seen=set()
    for rule in rules:
        require(isinstance(rule,dict) and set(rule)==FIELDS)
        require(rule["sector"] in reviewer.inv.SECTORS and rule["format"] in ("json","csv","ods","html","pdf")
                and rule["kind"] in ("decimal","label") and reviewer.d._id(rule["review_ref"])
                and rule["period_kind"] in ("day","calendar_year","april_financial_year"))
        for k in ("subject","field","scope","basis","unit","publisher","label"):
            reviewer.text(rule[k]);require(not any(c in rule[k] for c in "{}"))
        require(isinstance(rule["context"],list) and 1<=len(rule["context"])<=19)
        sample={"day":"2025-01-01","calendar_year":"2025-01-01/2025-12-31",
                "april_financial_year":"2025-04-01/2026-03-31"}[rule["period_kind"]]
        # Pure structure check uses an already elapsed exemplar; actual
        # candidates must independently satisfy the same date grammar.
        params=period(rule["period_kind"],sample)
        url,sel,ctx,pub=resolved(rule,params);reviewer._url(url)
        expected={v for _,v in ctx}
        require({rule["subject"],rule["scope"],rule["basis"],rule["unit"],rule["label"],sample}<=expected)
        require(len({tuple(s) for s,_ in ctx})==len(ctx) and tuple(pub) not in {tuple(s) for s,_ in ctx})
        require(tuple(sel)!=tuple(pub) and tuple(sel) not in {tuple(s) for s,_ in ctx})
        digest=reviewer.inv.canonical_digest(rule);require(digest not in seen);seen.add(digest)
    return rules

def match(group,row,rules,policies,index,*,reviewer):
    """Read no network and grant no authority; return a potential exact plan."""
    reviewer.keys(row,reviewer.ROWS)
    require(group.lane=="independent_review" and reviewer.inv.canonical_digest(row)==group.digest
            and row["id"]==group.id and row["enterprise"]==group.subject
            and isinstance(row["classification"],str) and isinstance(row["novelty"],str)
            and isinstance(row["source_refs"],list) and 1<=len(row["source_refs"])<=20
            and isinstance(row["metrics"],list) and 1<=len(row["metrics"])<=20)
    for ref in row["source_refs"]:
        reviewer.keys(ref,("source_id","location"));reviewer.text(ref["source_id"]);reviewer.text(ref["location"])
    bindings=[]; lanes=set();refs=set()
    for m in row["metrics"]:
        reviewer.keys(m,reviewer.METRIC_KEYS)
        axes=tuple(reviewer.text(m[k]) for k in reviewer.AXES)
        sig=(group.sector,group.subject,*axes)
        # Exact existing binding (including an ambiguous/failed one) has
        # precedence; never use a template to evade a known exact rule.
        require(not any(index.get((sig,pair)) for pair in group.pairs))
        possible=[]
        for rule in rules:
            if (rule["sector"],rule["subject"],*(rule[k] for k in ("field","scope","basis","unit"))) != (
                    group.sector,group.subject,axes[0],axes[1],axes[3],axes[4]):
                continue
            try:
                params=period(rule["period_kind"],axes[2])
                url,sel,ctx,pub=resolved(rule,params)
                reviewer._url(url)
            except (ValueError,TypeError,KeyError):
                continue
            for pair in group.pairs:
                if pair[0]!=url:continue
                b=dict(sector=group.sector,subject=group.subject,field=axes[0],scope=axes[1],period=axes[2],
                    basis=axes[3],unit=axes[4],kind=rule["kind"],format=rule["format"],url=url,sha256=pair[1],
                    selector=sel,context=ctx,publisher=rule["publisher"],label=rule["label"],
                    locator="Exact series selector "+str(sel),review_ref=rule["review_ref"])
                possible.append((b,pub,params["end"]))
        require(len(possible)==1)
        b,pub,end=possible[0]
        bindings.append((b,pub,end));refs.add(b["review_ref"])
        lanes.add("monetary" if b["unit"] in reviewer.factory.prep.CURRENCIES else "structured")
    require(len(refs)==1 and {(b["url"],b["sha256"]) for b,_,_ in bindings}==set(group.pairs))
    lane="mixed" if len(lanes)==2 else next(iter(lanes))
    policy=policies.get((group.sector,group.subject,lane));require(policy is not None)
    return bindings,policy["policy_id"]

def materialise(potential, read_original, cache, *, reviewer):
    """Verify original publication date and exact byte identity, bounded memory."""
    compiled={}
    today=datetime.now(timezone.utc).date()
    for b,pub,end in potential:
        pair=(b["url"],b["sha256"])
        if pair not in cache:
            raw=read_original(*pair)
            require(ver.original_size_allowed(raw,b["format"]) and sha256(raw).hexdigest()==pair[1]
                    and sum(map(len,cache.values()))+len(raw)<=MAX_CACHE)
            cache[pair]=raw
        raw=cache[pair]
        published=ver.source_select(raw,b["format"],tuple(pub))
        require(isinstance(published,str) and bool(re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}",published)))
        require(date.fromisoformat(end)<=date.fromisoformat(published)<=today)
        b=dict(b,context=[*b["context"],[pub,published]],published=published,retrieved=today.isoformat())
        signature=(b["sector"],b["subject"],*(b[k] for k in ("field","scope","period","basis","unit")))
        require((signature,pair) not in compiled)
        compiled[signature,pair]=b
    return compiled
