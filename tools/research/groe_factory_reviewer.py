"""Trusted portfolio reviewer, independent of research code and authority.

A standing, independently provisioned catalogue binds issuer originals and
semantic rules to exact owner policies. Candidate rows only select rules; they
never choose private IDs, source rights, selectors, policy or destinations.
The whole-group format admits no free prose or extra claims by construction.
Rich legacy groups require exact independent whole-field coverage. No credentials are stored.
"""
from collections import Counter
from pathlib import Path
from copy import deepcopy
from datetime import datetime, timedelta, timezone
from hashlib import sha256
import http.client
import ipaddress
import json
import os
import re
import socket
import ssl
import subprocess
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import Request, build_opener

from cios.applications.flora import integration_attestation as att, integration_delivery as d
from cios.applications.flora.memory import structured_facts as vocabulary
from . import groe_factory_delivery as factory, groe_factory_inventory as inv, groe_factory_verify as ver
from . import groe_li7_reviewer as transport, groe_factory_normalise as normalise
from . import groe_factory_series as series

CHECKPOINT = "cf9dee44799ca6852ea03cca62307b4ecbb2dbbe"
SCHEMA = "groe-portfolio-review-v1"
LEGACY_SCHEMA = "groe-portfolio-review-v2"
PUBLIC_SCHEMA = "groe-portfolio-public-review-v1"
PUBLIC_CONFIG = Path(__file__).with_name("groe_public_review_catalogue.json")
ROWS = {"id", "enterprise", "classification", "novelty", "metrics", "source_refs"}
METRIC_KEYS = {"metric", "scope", "period", "basis", "unit", "value"}
AXES = ("metric", "scope", "period", "basis", "unit")


def check(ok):
    ver.require(ok)


def keys(value, expected):
    check(type(value) is dict and set(value) == set(expected))


def text(value):
    check(isinstance(value, str) and 0 < len(value) <= 300 and not any(ord(c)<32 for c in value))
    return value


def _selector(value):
    check(type(value) is list and 0 < len(value) <= 12 and all(
        (type(v) is int and 0 <= v <= 100000) or (isinstance(v, str) and 0 < len(v) <= 300)
        for v in value))
    return tuple(value)


def _url(value):
    u=urlsplit(value)
    check(u.scheme=="https" and bool(u.hostname) and u.netloc==u.hostname
          and bool(re.fullmatch(r"[a-z0-9][a-z0-9.-]+\.[a-z]{2,}",u.hostname))
          and not u.fragment and not u.username and not u.password and not u.port
          and bool(u.path) and not any(ord(c)<33 for c in value))
    return u


def _money(binding):
    value=binding.get("money_normalization")
    if value is None:
        check("money_normalization" not in binding)
        return None
    keys(value,("candidate_axes","source_axes","source_sign")+ (("source_encoding",) if "source_encoding" in value else ()))
    check(type(value["candidate_axes"]) is list and type(value["source_axes"]) is list)
    return ver.MoneyNormalization(tuple(value["candidate_axes"]),tuple(value["source_axes"]),value["source_sign"],value.get("source_encoding","scalar"))


def _structured(binding):
    value=binding.get("structured_normalization")
    if value is None:
        check("structured_normalization" not in binding)
        return None
    keys(value,("candidate_axes","source_axes")+ (("source_encoding",) if "source_encoding" in value else ()))
    check(type(value["candidate_axes"]) is list and type(value["source_axes"]) is list)
    return ver.StructuredNormalization(tuple(value["candidate_axes"]),tuple(value["source_axes"]),value.get("source_encoding","scalar"))


def catalogue(config):
    """Validate independent operator config once; ambiguity is a hard HOLD."""
    keys(config,("schema","policies","bindings"))
    check(config["schema"]==SCHEMA and type(config["policies"]) is list
          and type(config["bindings"]) is list and 0<len(config["policies"])<=250
          and 0<len(config["bindings"])<=10000)
    policies={}; ids=set()
    for p in config["policies"]:
        keys(p,("sector","subject","scope","policy_id","allowed_axes","max_atoms",
                "confidence","valid_until","version","lane","max_groups_per_cycle","proposal_group"))
        check(p["sector"] in inv.SECTORS and d._id(p["policy_id"]) and p["policy_id"] not in ids)
        text(p["subject"]); keys(p["scope"],("owner_id","workspace_id","enterprise_id"))
        check(all(d._id(v) for v in p["scope"].values()) and p["scope"]["enterprise_id"]!="workspace-all")
        check(p["lane"] in ("monetary","structured","mixed") and p["version"]==vocabulary.policy_for_lane(p["lane"])
              and type(p["max_atoms"]) is int and 1<=p["max_atoms"]<=20
              and type(p["confidence"]) is int and 0<=p["confidence"]<=100
              and type(p["max_groups_per_cycle"]) is int and 1<=p["max_groups_per_cycle"]<=10)
        check(datetime.now(timezone.utc)<d._time(p["valid_until"])<=datetime.now(timezone.utc)+timedelta(days=30))
        check(p["proposal_group"] is None or (isinstance(p["proposal_group"],str) and inv.SHA.fullmatch(p["proposal_group"])))
        axes=p["allowed_axes"]
        check(type(axes) is list and 0<len(axes)<=100 and all(type(a) is list and len(a)==5 and
              all(isinstance(x,str) and 0<len(x)<=300 and "*" not in x for x in a)
              and vocabulary.allowed_axis(a,p["version"]) for a in axes))
        check(vocabulary.allowed_lanes(axes,p["version"],p["lane"]))
        check(len({tuple(a) for a in axes})==len(axes))
        key=(p["sector"],p["subject"],p["lane"]);check(key not in policies)
        policies[key]=p;ids.add(p["policy_id"])
    bindings={}
    for b in config["bindings"]:
        optional=tuple(k for k in ("money_normalization","structured_normalization") if k in b)
        check(len(optional)<=1)
        keys(b,("sector","subject","field","scope","period","basis","unit","kind","url","sha256",
                "format","selector","context","publisher","published","retrieved","locator","label","review_ref")+optional)
        for k in ("subject","field","scope","period","basis","unit","publisher","published","retrieved","locator","label"):
            text(b[k])
        check(b["sector"] in inv.SECTORS and b["format"] in ("json","csv","pdf","html","ods")
              and b["kind"] in ("decimal","label") and d._id(b["review_ref"])
              and isinstance(b["sha256"],str) and inv.SHA.fullmatch(b["sha256"]))
        _url(b["url"]);_selector(b["selector"])
        check(type(b["context"]) is list and 0<len(b["context"])<=20)
        for item in b["context"]:
            check(type(item) is list and len(item)==2)
            _selector(item[0]);text(item[1])
        if optional:
            money=_money(b)
            rule=ver.Rule(b["field"],b["subject"],b["scope"],b["period"],b["basis"],b["unit"],b["kind"],
                          (b["url"],b["sha256"]),b["format"],_selector(b["selector"]),
                          tuple((_selector(sel),v) for sel,v in b["context"]),(),money)
            if money is not None:
                ver.require_money(rule)
                check(b["label"]==money.source_axes[1] and b["unit"] in factory.prep.CURRENCIES)
            else:
                structured=_structured(b)
                from dataclasses import replace
                rule=replace(rule,structured=structured)
                ver.require_structured(rule)
                check(b["label"]==structured.source_axes[1])
        semantic=(b["sector"],b["subject"],b["field"],b["scope"],b["period"],b["basis"],b["unit"])
        pair=(b["url"],b["sha256"])
        check((semantic,pair) not in bindings)
        bindings[semantic,pair]=b
    return policies,bindings


def atomic_binding_index(bindings):
    """Match an independently approved original binding by its exact raw axes.

    Normalised aliases already checked by catalogue() can be reused for an
    atomic whole group without a hand-authored group-digest coverage assertion.
    Conflicting alias mappings are deliberately retained as ambiguity (HOLD).
    """
    index={}
    for (signature,pair),b in bindings.items():
        norm=_money(b) or _structured(b)
        raw=tuple(norm.candidate_axes) if norm is not None else tuple(signature[2:])
        index.setdefault(((*signature[:2],*raw),pair),[]).append(b)
    return index


def plan_for(group,row,policies,bindings,*,atomic_index=None):
    """Construct an exhaustive semantic plan without trusting candidate metadata.

    Exactly the atomic handoff shape is eligible. Each atom must bind uniquely
    to an independently approved original rule, including normalised aliases.
    Legacy prose/qualifiers still require an explicit lossless group review.
    """
    keys(row,ROWS)
    check(group.lane=="independent_review" and row["id"]==group.id and row["enterprise"]==group.subject
          and inv.canonical_digest(row)==group.digest and isinstance(row["classification"],str)
          and isinstance(row["novelty"],str) and type(row["source_refs"]) is list
          and 0<len(row["source_refs"])<=20)
    for ref in row["source_refs"]:
        keys(ref,("source_id","location"));text(ref["source_id"]);text(ref["location"])
    check(type(row["metrics"]) is list and 0<len(row["metrics"])<=20)
    index=atomic_binding_index(bindings) if atomic_index is None else atomic_index
    rules=[]; sources=[]; selectors=[]; raw_values=[]; lanes=set(); refs=set()
    for i,m in enumerate(row["metrics"]):
        keys(m,METRIC_KEYS)
        axis=tuple(text(m[k]) for k in AXES)
        signature=(group.sector,group.subject,*axis)
        eligible=[b for pair in group.pairs for b in index.get((signature,pair),())]
        check(len(eligible)==1)
        b=eligible[0];pair=(b["url"],b["sha256"]);refs.add(b["review_ref"])
        field,scope,period,basis,unit=(b[k] for k in ("field","scope","period","basis","unit"))
        lane="monetary" if unit in factory.prep.CURRENCIES else "structured"
        check((lane=="monetary" and b["kind"]=="decimal") or
              (field in vocabulary.PREDICATES and vocabulary.PREDICATES[field][1:]==(b["kind"],unit)))
        lanes.add(lane)
        rule=ver.Rule(field,group.subject,scope,period,basis,unit,b["kind"],pair,b["format"],
                     _selector(b["selector"]),tuple((_selector(s),v) for s,v in b["context"]),
                     ("metrics",i,"value"),_money(b),_structured(b))
        selected=tuple(("metrics",i,k) for k in AXES)
        # Only exact pre-approved aliases, not similarity or a candidate
        # canonical-key hint. Values and all context are still checked against
        # exact original bytes in factory.prepare.
        ver.candidate_axes_match(row,selected,rule,b["label"],axis)
        rules.append(rule)
        sources.append(factory.SourceBinding(pair,b["publisher"],b["published"],b["retrieved"],b["locator"],b["label"]))
        selectors.append(selected);raw_values.append(axis)
    check(bool(lanes) and len(refs)==1 and {r.source for r in rules}==set(group.pairs))
    lane="mixed" if len(lanes)==2 else next(iter(lanes));p=policies.get((group.sector,group.subject,lane));check(p is not None)
    semantic=ver.Plan(group.digest,group.id,next(iter(refs)),tuple(rules),tuple(r.candidate_pointer for r in rules))
    return factory.GroupPlan(semantic,tuple(sources),p["scope"],p["policy_id"],tuple(map(tuple,p["allowed_axes"])),
                 p["max_atoms"],p["confidence"],p["valid_until"],tuple(selectors),p["version"],lane,p["max_groups_per_cycle"],
                 tuple(raw_values))


def legacy_catalogue(config):
    """Separate whole-group review assertions from approved reusable bindings.

    An untrusted research row cannot supply this catalogue. This explicitly
    trusted semantic input is necessary for legacy prose; the machine still
    independently verifies every represented source fact and its semantics.
    """
    if config.get("schema")==SCHEMA:
        return (*catalogue(config),{})
    keys(config,("schema","policies","bindings","legacy_reviews"))
    check(config["schema"]==LEGACY_SCHEMA and type(config["legacy_reviews"]) is list
          and len(config["legacy_reviews"])<=10000)
    policies,bindings=catalogue({k:config[k] for k in ("policies","bindings")}|{"schema":SCHEMA})
    reviewed={}
    for proof in config["legacy_reviews"]:
        keys(proof,("group_sha256","group_id","review_ref","coverage","measures"))
        digest=proof["group_sha256"]
        check(isinstance(digest,str) and inv.SHA.fullmatch(digest) and digest not in reviewed
              and d._id(proof["group_id"]) and d._id(proof["review_ref"])
              and type(proof["measures"]) is list and 0<len(proof["measures"])<=20)
        reviewed[digest]=proof
    return policies,bindings,reviewed


def _legacy_semantics(group,row,blob,proof,bindings):
    """Exact full-row semantic review, never an inferred or partial import."""
    check(group.lane=="independent_review" and group.digest==proof["group_sha256"]
          and group.id==proof["group_id"] and inv.canonical_digest(row)==group.digest)
    docket_=normalise.docket(group,row,blob)
    by_pointer={m.pointer:m for m in docket_.measures}
    rules=[];sources=[];selectors=[];raw_values=[];lanes=set()
    for record in proof["measures"]:
        keys(record,("value_pointer","raw_axes","binding"))
        pointer=_selector(record["value_pointer"])
        check(pointer in by_pointer)
        measure=by_pointer[pointer];axis_values=record["raw_axes"]
        check(type(axis_values) is list and len(axis_values)==5
              and tuple(ver.pointer(row,p) for p in measure.axes)==tuple(axis_values))
        # The exact binding key is independently provisioned, not derived
        # by accepting candidate canonical_measure_key or source operation.
        a=record["binding"]
        keys(a,("field","scope","period","basis","unit","url","sha256"))
        signature=(group.sector,group.subject,*(text(a[k]) for k in ("field","scope","period","basis","unit")))
        pair=(a["url"],a["sha256"])
        check(pair in group.pairs and (signature,pair) in bindings
              and (not measure.candidate_revision or measure.candidate_revision==pair[1]))
        b=bindings[signature,pair]
        check(b["review_ref"]==proof["review_ref"])
        lane="monetary" if b["unit"] in factory.prep.CURRENCIES else "structured"
        check((lane=="monetary" and b["kind"]=="decimal") or
              (b["field"] in vocabulary.PREDICATES and vocabulary.PREDICATES[b["field"]][1:]==(b["kind"],b["unit"])))
        lanes.add(lane)
        rule=ver.Rule(b["field"],group.subject,b["scope"],b["period"],b["basis"],b["unit"],b["kind"],
                      pair,b["format"],_selector(b["selector"]),
                      tuple((_selector(s),v) for s,v in b["context"]),pointer,_money(b),_structured(b))
        source=factory.SourceBinding(pair,b["publisher"],b["published"],b["retrieved"],b["locator"],b["label"])
        # Validate raw aliases against independently reviewed source context.
        # The actual originals are still matched by factory.prepare.
        ver.candidate_axes_match(row,measure.axes,rule,source.label,tuple(axis_values))
        rules.append(rule);sources.append(source);selectors.append(measure.axes);raw_values.append(tuple(axis_values))
    pointers=tuple(r.candidate_pointer for r in rules)
    normalise.require_coverage(docket_,group,row,proof["coverage"],pointers)
    check({r.source for r in rules}==set(group.pairs))
    semantic=ver.Plan(group.digest,group.id,proof["review_ref"],tuple(rules),pointers)
    return semantic,tuple(sources),tuple(selectors),tuple(raw_values),lanes


def legacy_plan_for(group,row,blob,proof,policies,bindings):
    semantic,sources,selectors,raw_values,lanes=_legacy_semantics(group,row,blob,proof,bindings)
    check(bool(lanes))
    lane="mixed" if len(lanes)==2 else next(iter(lanes));p=policies.get((group.sector,group.subject,lane));check(p is not None)
    return factory.GroupPlan(semantic,tuple(sources),p["scope"],p["policy_id"],tuple(map(tuple,p["allowed_axes"])),
                 p["max_atoms"],p["confidence"],p["valid_until"],tuple(selectors),p["version"],lane,
                 p["max_groups_per_cycle"],tuple(raw_values))


def mixed_review_preflight(group,row,blob,proof,policies,bindings,read_original):
    """Full mixed-group verified review only: never emit a packet or offer.

    Both predecessor lane policies must independently cover each proposed axis
    and resolve to the same explicit scope. Two single-lane approvals cannot
    authorise a joint transaction; only an explicit V3 mixed policy can.
    """
    semantic,sources,selectors,raw_values,lanes=_legacy_semantics(group,row,blob,proof,bindings)
    check(lanes=={"monetary","structured"})
    money=policies.get((group.sector,group.subject,"monetary"))
    structured=policies.get((group.sector,group.subject,"structured"))
    check(money is not None and structured is not None and money["scope"]==structured["scope"]
          and money["policy_id"]!=structured["policy_id"]
          and len(semantic.rules)<=min(money["max_atoms"],structured["max_atoms"]))
    for rule in semantic.rules:
        monetary=rule.unit in factory.prep.CURRENCIES
        policy=money if monetary else structured
        unit=factory.prep.CURRENCIES[rule.unit] if monetary else rule.unit
        check([rule.scope,rule.field,rule.basis,"actual",unit] in policy["allowed_axes"])
        if not monetary:
            value=ver.candidate_amount(row,rule)
            value=format(value,"f") if rule.kind=="decimal" else value
            try:
                vocabulary.validate_value(rule.field,value,rule.basis)
            except (ValueError,TypeError,KeyError,ArithmeticError):
                raise ver.ReviewHold("Mixed group factual meaning held") from None
    result=ver.verify(group,row,semantic,read_original)
    check(result["matched_fields"]==len(semantic.rules))
    return {"status":"mixed_group_verified_owner_transaction_hold",
            "group_digest":group.digest,"matched_fields":result["matched_fields"],
            "required_stage_uses":sorted(d.STAGE_USES|d.FACT_STAGE_USES),
            "required_canonical_uses":sorted(d.CANONICAL_USES|d.FACT_CANONICAL_USES),
            "canonical_mutations":0,"production_authority":False}



def _original(url,digest,allowed):
    """Exact approved HTTPS original, public IP pinned for the TLS connection.

    No redirect, proxy, caller URL, cookies, arbitrary headers or credentials.
    """
    check((url,digest) in allowed)
    u=_url(url)
    addresses=socket.getaddrinfo(u.hostname,443,type=socket.SOCK_STREAM)
    ips=sorted({a[4][0] for a in addresses})
    check(bool(ips) and all(ipaddress.ip_address(ip).is_global and not ipaddress.ip_address(ip).is_multicast
                           and not ipaddress.ip_address(ip).is_reserved for ip in ips))
    class Pinned(http.client.HTTPSConnection):
        def connect(self):
            raw=socket.create_connection((ips[0],443),timeout=15)
            try:
                self.sock=self._context.wrap_socket(raw,server_hostname=self.host)
            except BaseException:
                raw.close()
                raise
    conn=Pinned(u.hostname,443,timeout=15,context=ssl.create_default_context())
    try:
        conn.request("GET",u.path+("?" + u.query if u.query else ""),headers={"Accept-Encoding":"identity"})
        with conn.getresponse() as response:
            check(response.status==200 and response.getheader("Content-Encoding","identity")=="identity")
            prefix=response.read(4)
            fmt="pdf" if prefix==b"%PDF" else "other"
            limit=ver.MAX_PDF_ORIGINAL if fmt=="pdf" else ver.MAX_ORIGINAL
            data=prefix+response.read(limit-len(prefix)+1)
            check(ver.original_size_allowed(data,fmt) and sha256(data).hexdigest()==digest)
            return data
    finally:
        conn.close()


def proposal(packet,plan):
    r=packet["review"]
    packet["offer"]={k:r[k] for k in ("schema","issuer_role","issued_at","expires_at")} | dict(
        kind="standing_policy_offer",policy_id=plan.policy_id,scope=plan.scope,allowed_axes=[list(a) for a in plan.allowed_axes],
        max_atoms=plan.max_atoms,valid_until=plan.valid_until,complete_group_sha256=r["group_sha256"],
        archive_sha256=r["archive_sha256"],review_reference=r["review_reference"],
        repository=d.REPO,repository_id=d.REPO_ID,research_pr=d.RESEARCH_PR,
        policy_version=plan.policy_version,fact_lane=plan.fact_lane,max_groups_per_cycle=plan.max_groups_per_cycle)
    return packet


def submit(packet):
    packet["attestation"]=transport.request_token(att.audience(packet["review"],packet["queue"],packet["offer"]))
    try:
        with build_opener(att._NoRedirect()).open(Request(transport.SUBMIT, data=d.canonical_bytes(packet),
                  headers={"Content-Type":"application/json"},method="POST"),timeout=60) as response:
            check(response.status==200 and response.geturl()==transport.SUBMIT)
            data=response.read(4097);check(len(data)<=4096)
            return json.loads(data,object_pairs_hook=ver.unique_keys)
    except HTTPError as e:
        if e.code==403:
            return {"status":"hold_or_denied","promoted_groups":0,"canonical_mutations":0}
        raise


def public_catalogue(config):
    """Public semantic rules only; the reviewer never receives private scope."""
    from cios.applications.flora import integration_subject_binding as subject
    keys(config,("schema","policies","bindings","legacy_reviews")+(("series_rules",) if "series_rules" in config else ()))
    if "series_rules" in config:
        import sys
        series.validate(config["series_rules"],reviewer=sys.modules[__name__])
    check(config["schema"]==PUBLIC_SCHEMA and type(config["policies"]) is list)
    converted=deepcopy(config);converted.pop("series_rules",None);converted["schema"]=LEGACY_SCHEMA; markers={}
    for p in converted["policies"]:
        m=subject.marker(p)
        scope,pid=subject.public_scope(m)
        check(pid not in markers)
        markers[pid]=m
        p.update(scope=scope,policy_id=pid)
    legacy_catalogue(converted)
    return converted,markers


def run(groups,rows,config,*,checkpoint,mode="dry",budget=10,window=0,read_original=None,submit_reviewed=None,stable_origins=None,rotation=None):
    mixed=type(mode) is dict
    check((mixed or mode in ("dry","proposal","deliver")) and type(budget) is int and 1<=budget<=10
          and type(window) is int and 0<=window<=1000000
          and (rotation is None or type(rotation) is int and 0<=rotation<=10**9))
    import sys
    module=sys.modules[__name__]
    raw_config=config
    original_submit=submit_reviewed
    check(not mixed or config.get("schema")==PUBLIC_SCHEMA)
    series_rules=config.get("series_rules",[]) if config.get("schema")==PUBLIC_SCHEMA else []
    if config.get("schema")==PUBLIC_SCHEMA:
        config,markers=public_catalogue(config)
        if mixed:
            check(set(mode)==set(markers) and set(mode.values())=={"proposal","deliver"}
                  and submit_reviewed is not None)
        if submit_reviewed is not None:
            original_submit=submit_reviewed
            def submit_reviewed(packet):
                from cios.applications.flora.integration_subject_binding import MARKER
                packet["review"][MARKER]=markers[packet["review"]["policy_id"]]
                return original_submit(packet)
    policies,bindings,legacy=legacy_catalogue(config)
    atomic_index=atomic_binding_index(bindings)
    allowed={pair for _,pair in bindings}
    upstream=read_original or (lambda u,h:_original(u,h,allowed))
    cache={}
    def reader(u,h):
        return cache[(u,h)] if (u,h) in cache else upstream(u,h)
    plans={};potential={};outcomes=Counter();sectors={s:Counter() for s in inv.SECTORS}
    def policy_id(g):
        return plans[g.digest].policy_id if g.digest in plans else potential[g.digest][1]
    def compiled(g):
        if g.digest in plans:return plans[g.digest]
        pending,pid=potential[g.digest]
        # The candidate pair is usable for acquisition only after exact
        # independent template match. It is not Source authority.
        allowed.update((b["url"],b["sha256"]) for b,_,_ in pending)
        bindings_=series.materialise(pending,upstream,cache,reviewer=module)
        row,_=rows[g.digest]
        plan=plan_for(g,row,policies,bindings_)
        check(plan.policy_id==pid)
        return plan
    for g in groups:
        if g.lane!="independent_review" or g.digest not in rows:continue
        if stable_origins is not None and g.digest not in stable_origins:continue
        try:
            row,blob=rows[g.digest]
            plans[g.digest]=(legacy_plan_for(g,row,blob,legacy[g.digest],policies,bindings)
                             if g.digest in legacy else plan_for(g,row,policies,bindings,atomic_index=atomic_index))
        except (ver.ReviewHold,KeyError,ValueError,TypeError,AttributeError):
            if series_rules and g.digest not in legacy:
                try:
                    potential[g.digest]=series.match(g,rows[g.digest][0],series_rules,policies,atomic_index,reviewer=module)
                except (ver.ReviewHold,KeyError,ValueError,TypeError,AttributeError):
                    pass
    eligible=set(plans)|set(potential)
    if mixed:
        # One total budget. Existing recurring lanes are not dependent on an
        # unopened lane's source/acquisition or proposal outcome. No additional
        # signed operation or fallback is minted for an unsuccessful group.
        proposed=[g for g in groups if g.digest in eligible and mode[policy_id(g)]=="proposal"]
        delivery=[g for g in groups if g.digest not in eligible or mode[policy_id(g)]=="deliver"]
        designated={p["policy_id"]:p["proposal_group"] for p in policies.values()}
        proofs=sum(designated[policy_id(g)]==g.digest for g in proposed)
        deliveries=sum(g.digest in eligible for g in delivery)
        if not deliveries:
            proposal_budget=budget
        elif budget==1:
            proposal_budget=int(bool(proofs) and rotation is not None and rotation%2==1)
        else:
            proposal_budget=min(proofs,max(1,budget//3))
        budgets=(budget-proposal_budget,proposal_budget)
        results={"outcomes":Counter(),"sectors":{sec:Counter() for sec in inv.SECTORS},
                 "attempted":0,"authority":"independent review only; existing server decides"}
        for batch,operation,limit in zip((delivery,proposed),("deliver","proposal"),budgets):
            if not limit:
                for g in batch:
                    results["outcomes"]["deferred_cycle_capacity"]+=1
                    results["sectors"][g.sector]["deferred_cycle_capacity"]+=1
                continue
            part=run(batch,rows,raw_config,checkpoint=checkpoint,mode=operation,budget=limit,
                     window=window,read_original=read_original,submit_reviewed=original_submit,
                     stable_origins=stable_origins,rotation=rotation)
            results["outcomes"].update(part["outcomes"])
            for sec,counters in part["sectors"].items():results["sectors"][sec].update(counters)
            results["attempted"]+=part["attempted"]
        results["outcomes"]=dict(results["outcomes"])
        results["sectors"]={sec:dict(v) for sec,v in results["sectors"].items()}
        return results
    if mode=="deliver":
        check(submit_reviewed is not None)
        # Bound expensive original reads even when every group fails review.
        # A trusted dispatcher can select later fair windows without changing
        # identity, scope, priority or eligibility. No retry cursor is stored
        # here; receipt/reconciliation remains a deployment prerequisite.
        ordered=[g for g in inv.fair_queue(groups) if g.digest in eligible]
        if rotation is not None:
            window=rotation % max(1,(len(ordered)+budget-1)//budget)
        picked=ordered[window*budget:(window+1)*budget]
        selected={g.digest for g in picked}
        failed=set()
        for g in picked:
            if g.digest in potential:
                try:plans[g.digest]=compiled(g)
                except (OSError,ValueError,KeyError,TypeError,AttributeError,RuntimeError):
                    failed.add(g.digest)
        result=factory.cycle([g for g in groups if (g.digest not in eligible or g.digest in selected)
                             and g.digest not in failed],rows,plans,reader,submit_reviewed,
                             checkpoint=checkpoint,budget=budget,stable_origins=stable_origins)
        for g in picked:
            if g.digest in failed:
                for counter in (result["outcomes"],result["sectors"][g.sector]):
                    counter["independent_review_hold"]=counter.get("independent_review_hold",0)+1
        for g in ordered:
            if g.digest not in selected:
                for counter in (result["outcomes"],result["sectors"][g.sector]):
                    counter["deferred_cycle_capacity"]=counter.get("deferred_cycle_capacity",0)+1
        return result
    # Dry review and explicit proposals use the same immutable semantic proof.
    # A proposal must match the independently specified first-proof digest;
    # no arbitrary first group can activate or re-scope a policy.
    attempted=0; proposed=set()
    designated={p["policy_id"]:p["proposal_group"] for p in policies.values()}
    selected=None
    if mode=="proposal" and rotation is not None:
        ordered=[g for g in inv.fair_queue(groups) if g.digest in eligible
                 and designated[policy_id(g)]==g.digest]
        window=rotation % max(1,(len(ordered)+budget-1)//budget)
        selected={g.digest for g in ordered[window*budget:(window+1)*budget]}
    for g in inv.fair_queue(groups):
        def count(reason):
            outcomes[reason]+=1;sectors[g.sector][reason]+=1
        if g.lane!="independent_review":count("held_or_revalidation");continue
        if stable_origins is not None and g.digest not in stable_origins:count("research_run_hold");continue
        if g.digest not in eligible:count("no_independent_semantic_plan");continue
        pid=policy_id(g)
        if mode=="proposal" and (designated[pid]!=g.digest or pid in proposed):
            count("not_designated_proof");continue
        if selected is not None and g.digest not in selected:
            count("deferred_cycle_capacity");continue
        if attempted>=budget:count("deferred_cycle_capacity");continue
        attempted+=1
        try:
            p=compiled(g)
            row,blob=rows[g.digest]
            origin=checkpoint if stable_origins is None else stable_origins[g.digest]
            packet=factory.prepare(g,row,p,reader,checkpoint=origin,blob=blob)
        except (OSError,ValueError,KeyError,TypeError,AttributeError,RuntimeError):
            count("independent_review_hold");continue
        if mode=="dry":
            count("verified_unsigned");continue
        check(submit_reviewed is not None);proposed.add(p.policy_id)
        try:
            result=submit_reviewed(proposal(packet,p))
            keys(result,("status","promoted_groups","canonical_mutations"))
            check(type(result["promoted_groups"]) is int and type(result["canonical_mutations"]) is int
                  and result["promoted_groups"]==result["canonical_mutations"]==0
                  and result["status"] in ("awaiting_owner_activation","held","hold_or_denied","replayed"))
            count(result["status"])
        except (OSError,ValueError,PermissionError,RuntimeError,KeyError,TypeError):
            count("uncertain_delivery")
    return {"outcomes":dict(outcomes),"sectors":{s:dict(v) for s,v in sectors.items()},
            "attempted":attempted,"authority":"independent review only; existing server decides"}


def managed_event():
    """Validate the actual GitHub payload; do not execute comment content.

    The immutable reviewer checks the same narrow caller predicate before
    requesting a token. The server independently checks the signed actor,
    event, exact reviewer/commit, pins and finite existing authority.
    """
    event=os.environ.get("GITHUB_EVENT_NAME")
    check(event in att.MANAGED_EVENTS)
    if event==att.ON_DEMAND_EVENT:
        check(os.environ.get("GITHUB_ACTOR_ID")==att.OWNER_ID)
        with open(os.environ["GITHUB_EVENT_PATH"],"rb") as f:
            raw=f.read(1048577)
        check(0<len(raw)<=1048576)
        payload=att._json(raw)
        repo=payload["repository"]; issue=payload["issue"]; comment=payload["comment"]
        check(payload["action"]=="created" and str(repo["id"])==att.REPO_ID
              and repo["full_name"]==att.REPO and str(repo["owner"]["id"])==att.OWNER_ID
              and issue["number"]==att.ON_DEMAND_ISSUE and not issue.get("pull_request")
              and str(payload["sender"]["id"])==att.OWNER_ID
              and str(comment["user"]["id"])==att.OWNER_ID
              and comment["author_association"]=="OWNER" and comment["body"]==att.ON_DEMAND_COMMAND)
    return event


def managed_schedule_configuration(*, request_token=None, opener=None, reviewer_sha=None):
    """Exact read-only phase and public-data pin from the configured live Groe.

    Never consume a caller URL, private policy, or research-branch catalogue.
    A denied or unavailable readback cannot authorise either operation.
    """
    from dataclasses import asdict
    from cios.applications.flora.integration_workload_identity import ScheduledConfigurationContext
    from .groe_factory_identity import HANDSHAKE_URL
    event=managed_event()
    check(os.environ.get("GITHUB_REPOSITORY_ID")==att.REPO_ID
          and os.environ.get("GITHUB_REPOSITORY")==att.REPO
          and os.environ.get("GITHUB_REF")=="refs/heads/main")
    if reviewer_sha is None:
        reviewer_sha=subprocess.check_output(["git","rev-parse","HEAD"],timeout=10).decode("ascii").strip()
    ctx=ScheduledConfigurationContext(reviewer_sha,os.environ["GITHUB_SHA"],
                       os.environ["GITHUB_RUN_ID"],os.environ["GITHUB_RUN_ATTEMPT"],event)
    token=(request_token or transport.request_token)(ctx.audience())
    body=att.canonical({"token":token,"context":asdict(ctx),"purpose":"portfolio_configuration"})
    client=opener or build_opener(att._NoRedirect())
    try:
        with client.open(Request(HANDSHAKE_URL,data=body,headers={"Content-Type":"application/json","Accept":"application/json"},method="POST"),timeout=15) as response:
            check(response.status==200 and response.geturl()==HANDSHAKE_URL)
            raw=response.read(4097)
    except HTTPError as exc:
        if exc.code==403:
            return "dry",None,None
        raise
    check(0<len(raw)<=4096)
    receipt=att._json(raw)
    mixed=receipt.get("mode")=="mixed"
    keys(receipt,("status","purpose","reviewer_sha","deployment_sha","run_id","run_attempt","mode","catalogue","production_authority","canonical_mutations")+(("lane_modes",) if mixed else ()))
    check(receipt["status"]=="workload_identity_verified" and receipt["purpose"]=="portfolio_configuration"
          and receipt["reviewer_sha"]==ctx.reviewer_sha and receipt["deployment_sha"]==ctx.main_sha
          and receipt["run_id"]==ctx.run_id and receipt["run_attempt"]==ctx.run_attempt
          and receipt["production_authority"] is False and type(receipt["canonical_mutations"]) is int
          and receipt["canonical_mutations"]==0 and receipt["mode"] in ("proposal","deliver","mixed"))
    pin=receipt["catalogue"];keys(pin,("commit","sha256"))
    check(att.hex_value(pin["commit"],40) and att.hex_value(pin["sha256"],64))
    url="https://raw.githubusercontent.com/"+att.REPO+"/"+pin["commit"]+"/tools/research/groe_public_review_catalogue.json"
    with client.open(Request(url,headers={"Accept-Encoding":"identity"}),timeout=25) as response:
        check(response.status==200 and response.geturl()==url and response.getheader("Content-Encoding","identity")=="identity")
        raw=response.read(2000001)
    check(0<len(raw)<=2000000 and sha256(raw).hexdigest()==pin["sha256"])
    config=json.loads(raw,object_pairs_hook=ver.unique_keys)
    _,markers=public_catalogue(config)
    if mixed:
        modes=receipt["lane_modes"]
        check(type(modes) is dict and set(modes)==set(markers) and set(modes.values())=={"proposal","deliver"})
        return modes,config,pin
    return receipt["mode"],config,pin


def scheduled_configuration(raw):
    """Standing operator configuration, never a candidate-supplied directive.

    No catalogue implies read-only inventory. A configured schedule also
    requires the independently armed matching mode in the live Source/owner
    verifier before it can even submit a proposal or append a factual group.
    """
    if not raw:
        return "dry",None
    check(len(raw)<=2000000)
    envelope=json.loads(raw,object_pairs_hook=ver.unique_keys)
    keys(envelope,("schema","mode","catalogue"))
    check(envelope["schema"]=="groe-scheduled-portfolio-v1"
          and envelope["mode"] in ("proposal","deliver"))
    if envelope["catalogue"].get("schema")==PUBLIC_SCHEMA:
        public_catalogue(envelope["catalogue"])
    else:
        legacy_catalogue(envelope["catalogue"])
    return envelope["mode"],envelope["catalogue"]


def main():
    try:
        mode=os.environ.get("LI8_MODE","dry")
        check(mode in ("dry","proposal","deliver","scheduled","on_demand"))
        checkpoint=CHECKPOINT
        origins=None
        rotation=None
        raw=os.environ.get("LI8_OPERATOR_CATALOGUE","")
        config=None
        catalogue_pin=None
        # An immutable reviewer may ship an independently reviewed public-only
        # catalogue. It contains no private identities or credentials. Do not
        # consult the research branch for a catalogue or execute its code.
        if not raw and PUBLIC_CONFIG.is_file():
            raw=PUBLIC_CONFIG.read_text(encoding="utf-8")
            public_config=json.loads(raw,object_pairs_hook=ver.unique_keys)
            check(public_config["catalogue"]["schema"]==PUBLIC_SCHEMA)
            if mode not in ("scheduled","on_demand"):
                raw=json.dumps(public_config["catalogue"])
        # Only the separately reviewed scheduled reusable workflow selects
        # this mode. No schedule/push impersonation or caller branch input.
        operational_event=None
        if mode in ("scheduled","on_demand"):
            operational_event=managed_event()
            check(operational_event==("schedule" if mode=="scheduled" else att.ON_DEMAND_EVENT)
                  and os.environ.get("GITHUB_REPOSITORY_ID")==att.REPO_ID
                  and os.environ.get("GITHUB_REF")=="refs/heads/main")
            mode,config,catalogue_pin=managed_schedule_configuration()
            if operational_event==att.ON_DEMAND_EVENT and config is None:
                # The independently armed inventory operation also returns
                # DENIED by design. Never fall back to a legacy catalogue or
                # perform expensive research after a denied on-demand readback.
                print(json.dumps({"status":"managed_configuration_unavailable",
                                  "promoted_groups":0,"canonical_mutations":0}))
                return
            if config is not None:
                # Prefer the independently configured live commitment even if
                # a historical operator catalogue remains in the job config.
                raw=att.canonical(config).decode("utf-8")
            elif raw:
                # Preserve the separate legacy configuration path. The live
                # verifier rejects an unpinned schedule whenever a managed
                # catalogue is selected; a denied readback grants no power.
                mode,config=scheduled_configuration(raw)
            number=os.environ.get("GITHUB_RUN_NUMBER","")
            check(number.isascii() and number.isdigit() and 1<=int(number)<=10**9)
            rotation=int(number)-1
        living=os.environ.get("LI8_LIVING_FEED","false")
        check(living in ("false","true") and (rotation is None or living=="true"))
        if living=="true":
            from . import groe_factory_research_feed as feed
            checkpoint=feed.fetch_head()
            reviewed_feed=feed.inspect(checkpoint)
        groups,rows=factory.load_cycle_checkpoint(checkpoint)
        if living=="true":
            origins,_=feed.route(reviewed_feed,groups)
        if not raw:
            check(mode=="dry")
            print(json.dumps({"status":"catalogue_not_provisioned","groups":len(groups),"review_candidates":len(rows),
                              "sectors":dict(Counter(g.sector for g in groups)),"promoted_groups":0,
                              "normalisation":normalise.inventory(groups,rows),"checkpoint":checkpoint,
                              "stable_origins":None if origins is None else len(origins)}))
            return
        check(len(raw)<=2000000)
        if mode!="dry":
            check(os.environ.get("GITHUB_EVENT_NAME")==(operational_event if rotation is not None else "workflow_dispatch")
                  and os.environ.get("GITHUB_REPOSITORY_ID")==att.REPO_ID
                  and os.environ.get("GITHUB_REF")=="refs/heads/main")
        def submit_managed(packet):
            if catalogue_pin is not None:
                packet["review"][att.CATALOGUE_BINDING]=catalogue_pin
            return submit(packet)
        result=run(groups,rows,config if config is not None else json.loads(raw,object_pairs_hook=ver.unique_keys),
                   checkpoint=checkpoint,mode=mode,window=int(os.environ.get("LI8_WINDOW","0")),
                   submit_reviewed=submit_managed if mode!="dry" else None,stable_origins=origins,rotation=rotation)
        print(json.dumps(result,sort_keys=True))
        # Exact zero-write replay is a legitimate recurring result. A
        # scheduled run with no eligible group is NOT confirmed admission.
        confirmed_delivery=result["outcomes"].get("promoted") or (rotation is not None and result["outcomes"].get("replayed"))
        confirmed_proposal=result["outcomes"].get("awaiting_owner_activation")
        confirmed=(confirmed_delivery or confirmed_proposal) if type(mode) is dict else (confirmed_delivery if mode=="deliver" else confirmed_proposal)
        if mode!="dry" and (result["outcomes"].get("uncertain_delivery") or not confirmed):
            raise ValueError("No confirmed intended outcome")
    except Exception:
        raise SystemExit("Portfolio review/delivery held; no automatic retry") from None


if __name__=="__main__":
    main()
