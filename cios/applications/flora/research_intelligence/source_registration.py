"""Automatic public Source registration under the existing lifecycle owner.

No new registry or public write route. The Source owner independently installs
one reviewed, revocable standing policy in its existing lifecycle envelope;
the configured Source authority pin must match its exact digest. An actual
verified immutable reviewer proves the original document dependency, not
legal rights. Neither research nor a candidate request supplies any policy.
Only minimal provenance is stored, never document copies or private scope.
"""
from datetime import datetime, timezone
from urllib.parse import urlsplit, unquote
import fcntl
import os
import re
import stat
from uuid import uuid4

from . import source_lifecycle, source_import, source_delivery
from .. import integration_attestation as att

POLICY = "automatic_source_registration_policy"
REGISTRATION = "automatic_source_registration"
MAX_FILE = 32 * 1024 * 1024
CATEGORIES = frozenset({"issuer_results", "issuer_announcement", "regulatory_filing", "official_statistics"})


def require(ok):
    if not ok:
        raise PermissionError("Standing Source registration unavailable")


def _time(value):
    require(isinstance(value, str) and value.endswith("Z"))
    return datetime.fromisoformat(value[:-1] + "+00:00")


def _id(value):
    from ..integration_delivery import _id
    return _id(value)


def _keys(obj, keys):
    require(isinstance(obj, dict) and set(obj) == set(keys))


def _locator(value, *, prefix=False):
    source_import._factual_url(value)
    u = urlsplit(value)
    decoded = unquote(u.path)
    require(u.netloc == u.hostname and u.path.startswith("/") and decoded == u.path
            and "//" not in u.path and not any(p in (".", "..") for p in u.path.split("/")))
    if prefix:
        require(u.path != "/" and u.path.endswith("/"))
    return value


# Only these closed public path grammars are accepted. A template cannot
# hide a hostname, query, percent-encoded path, traversal, regex or wildcard.
TEMPLATE_TOKENS={"asset":r"[a-z0-9]{5,32}","year":r"20[0-9]{2}","fy":r"20[0-9]{2}-[0-9]{2}"}


def _template(value):
    require(isinstance(value,str) and len(value)<=500)
    u=urlsplit(value)
    require(not any(c in u.netloc for c in "{}") and not any(c in value for c in "*%\\")
            and not u.query and not u.fragment)
    tokens=re.findall(r"\{([a-z]+)\}",u.path)
    require(set(tokens)<=set(TEMPLATE_TOKENS))
    stripped=re.sub(r"\{[a-z]+\}","2025",value)
    require(not any(c in stripped for c in "{}"))
    _locator(stripped)
    parts=re.split(r"(\{[a-z]+\})",value)
    return re.compile("".join(TEMPLATE_TOKENS[p[1:-1]] if p.startswith("{") else re.escape(p) for p in parts))


def _policy(document, *, now, trust=None):
    policy = document.get(POLICY)
    if policy is None:
        return None
    _keys(policy, ("schema", "decision_state", "authority_reference", "reviewer_sha",
                   "valid_from", "valid_until", "categories"))
    require(policy["schema"] in ("groe-standing-source-registration-v1","groe-standing-source-registration-v2")
            and policy["decision_state"] == "approved"
            and _id(policy["authority_reference"]) and att.hex_value(policy["reviewer_sha"], 40)
            and _time(policy["valid_from"]) <= now < _time(policy["valid_until"])
            and (_time(policy["valid_until"])-_time(policy["valid_from"])).days <= 366
            and isinstance(policy["categories"], list) and 0 < len(policy["categories"]) <= 500)
    if trust is not None:
        require(type(trust) is att.Trust and trust.workflow_sha == policy["reviewer_sha"]
                and trust.source_pin == att.digest(policy))
    ids = set()
    for c in policy["categories"]:
        _keys(c, ("category_id", "publisher", "document_category", "prefixes", "lanes",
                  "lawful_acquisition_reference", "cumulative_review_reference",
                  "purpose_approval", "terms_review_reference", "exceptions",
                  "max_revisions", "max_atoms_per_revision")+
                  (("url_templates",) if "url_templates" in c else ())+
                  (("public_projection",) if "public_projection" in c else ()))
        require(_id(c["category_id"]) and c["category_id"] not in ids
                and isinstance(c["publisher"], str) and 0 < len(c["publisher"]) <= 200
                and c["document_category"] in CATEGORIES
                and isinstance(c["prefixes"], list) and 0 < len(c["prefixes"]) <= 100
                and len(set(c["prefixes"])) == len(c["prefixes"])
                and isinstance(c["lanes"], list) and 0 < len(c["lanes"]) <= 3
                and len(set(c["lanes"])) == len(c["lanes"])
                and set(c["lanes"]) <= {"monetary", "structured", "mixed"}
                and _id(c["lawful_acquisition_reference"]) and _id(c["cumulative_review_reference"])
                and _id(c["terms_review_reference"]) and c["exceptions"]==[]
                and c["purpose_approval"]=="minimal_public_facts_owner_private_staging_and_retention"
                and type(c["max_revisions"]) is int and 1 <= c["max_revisions"] <= 10000
                and type(c["max_atoms_per_revision"]) is int and 1 <= c["max_atoms_per_revision"] <= 1000)
        ids.add(c["category_id"])
        for p in c["prefixes"]:
            _locator(p, prefix=True)
        if "url_templates" in c:
            require(policy["schema"]=="groe-standing-source-registration-v2"
                    and type(c["url_templates"]) is list and 0<len(c["url_templates"])<=100
                    and len(set(c["url_templates"]))==len(c["url_templates"]))
            for t in c["url_templates"]:
                _template(t)
                require(any(t.startswith(p) for p in c["prefixes"]))
        if "public_projection" in c:
            require(policy["schema"]=="groe-standing-source-registration-v2")
            pub=c["public_projection"]
            _keys(pub,("decision_reference","terms_review_reference","audience","retained_form","exceptions"))
            require(_id(pub["decision_reference"]) and _id(pub["terms_review_reference"])
                    and pub["audience"]=="public" and pub["retained_form"]=="minimal_attributed_facts"
                    and pub["exceptions"]==[])
    return policy


def _category(policy, url, lane):
    _locator(url)
    matches = [c for c in policy["categories"] if lane in c["lanes"]
               and any(url.startswith(prefix) for prefix in c["prefixes"])
               and ("url_templates" not in c or any(_template(t).fullmatch(url) for t in c["url_templates"]))]
    require(len(matches) == 1)
    return matches[0]


def _read(path):
    require(not path.is_symlink() and not path.parent.is_symlink()
            and path.is_file() and path.stat().st_size <= MAX_FILE)
    raw, info = source_delivery._read_regular(path)
    require(len(raw) <= MAX_FILE)
    document = att._json(raw)
    states = source_lifecycle.parse_revisions(document)
    require(all(state in source_delivery.STATES for state in states.values()))
    return document, raw, info


def current_registration(document, row, *, now):
    """A new automatic revision is current only while its standing category is effective.

    A previously independently current revision is not withdrawn merely because
    its additional automatic-use decision expires.
    """
    registration = row.get(REGISTRATION)
    if registration is None:
        return True
    try:
        policy = _policy(document, now=now)
        require(policy is not None and isinstance(registration, dict))
        require(registration["authority_revision"] == att.digest(policy))
        lanes=registration["lanes"]
        require(isinstance(lanes,list) and 0<len(lanes)<=3 and len(set(lanes))==len(lanes))
        require(all(_category(policy,row["url"],lane)["category_id"]==registration["category_id"]
                    for lane in lanes))
        return True
    except (ValueError, TypeError, KeyError, PermissionError, AttributeError):
        return False


def _owned(records, url, lane):
    """Existing owner negatives always win. Never replace an existing decision."""
    found = [(sector, record) for sector, record in records if record.get("url") == url]
    require(len(found) <= 1)
    if not found:
        return False
    sector, record = found[0]
    require(not source_import.working_restricted(record) and not record.get("restrictions")
            and record.get("verification") not in ("unverified", "rejected", "denied"))
    if sector in ("banking", "aviation"):
        source_import.document_use_allowed(record, sector)
    from .integration_source_authority import operation_field
    field = operation_field(lane)
    if lane=='mixed' and field not in record:
        require(not any(operation_field(x) in record for x in ('monetary','structured')))
    if field in record:
        return True
    # An older record with incomplete rights/provenance or an actual
    # restriction must be reconciled, not silently superseded.
    require(record.get("verification")=="primary_retrieved" and record.get("retrieval_url")==url
            and record.get("document_identity",{}).get("url")==url
            and source_import.routine_factual_use(record)=="minimal_factual_analysis")
    for ex in record.get("rights",{}).get("material_exceptions",[]):
        if 'bulk_collection' in ex['operations']:
            require(not (ex.get('applicable') is True or ex.get('concrete_restriction') is True
                         or ex.get('status') in {'restricted','prohibited','revoked','denied'}))
    return False


def register_verified_group(review, verified, owned_records, *, category_bound=None):
    """Register *all* eligible missing dependencies in a single atomic owner write.

    Called only within the existing authenticated delivery context, after
    verification and exact scope readback. An absent standing policy preserves
    the previous behaviour. No unreviewed document, changed/withdrawn revision,
    partial group, category mismatch, or exhausted cumulative cap is written.
    """
    from .. import integration_delivery as d
    require(type(verified) is att.Verified)
    verified.check("review", review)
    require(review.get("complete_group") is True and "fact_lane" in review
            and review.get("kind")=="reviewed_group")
    lane = d.lane(review)
    deps, claims = d._pairs(review["dependencies"]), d._claims(review["claim_fingerprints"])
    require(att.hex_value(review["group_sha256"], 64))
    path = source_lifecycle.lifecycle_path()
    # Do not initialise a new lifecycle, seed a category or grant rights.
    if not path.exists() and not path.is_symlink():
        return False
    initial, _, _ = _read(path)
    if POLICY not in initial:
        return False
    require(path.parent.resolve()==path.parent and path.resolve()==path)
    lock_path = path.with_name(path.name + ".lock")
    fd = os.open(lock_path, os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
    try:
        require(stat.S_ISREG(os.fstat(fd).st_mode) and os.fstat(fd).st_nlink==1)
        fcntl.flock(fd, fcntl.LOCK_EX)
        document, original, info = _read(path)
        now = datetime.now(timezone.utc)
        verified.check("review", review)
        policy = _policy(document, now=now, trust=verified.trust)
        require(policy is not None)
        rows = document["revisions"]
        before = att.digest(document)
        # Never write a subset of a mixed-authority group. Existing explicit
        # decisions must be resolved by the existing owner; a mixed standing
        # and legacy operation is a single exception until reconciled.
        explicit = [_owned(owned_records,url,lane) for url,_ in deps]
        if any(explicit):
            require(all(explicit))
            return False
        for url, sha in sorted(deps):
            # No silent supersession, resurrection, duplicate, or URL alias.
            matches = [r for r in rows if r["url"] == url]
            require(len(matches) <= 1 and (not matches or
                    (matches[0]["sha256"] == sha and matches[0]["lifecycle"] == "current")))
            c = _category(policy, url, lane)
            if category_bound is not None:
                from .. import integration_delivery as d
                by_purpose=_operations(policy,c,lane)
                require(all((c['category_id'],att.digest(by_purpose[p])) in
                            set(map(tuple,category_bound[label]))
                            for label,p in (('staging',d.STAGE_PURPOSE),('canonical',d.CANONICAL_PURPOSE))))
            record = matches[0] if matches else {"url":url, "sha256":sha, "lifecycle":"current"}
            registration = record.get(REGISTRATION)
            if registration is None:
                existing_count = sum(r.get(REGISTRATION, {}).get("category_id") == c["category_id"]
                                     for r in rows)
                require(existing_count < c["max_revisions"])
                registration = {"authority_revision":att.digest(policy), "category_id":c["category_id"],
                                "lanes":[lane], "publisher":c["publisher"], "document_category":c["document_category"],
                                "first_verified_at":review["issued_at"], "previously_current":bool(matches),
                                "groups":{}}
                record[REGISTRATION] = registration
                if not matches:
                    rows.append(record)
            require(current_registration(document, record, now=now)
                    and registration["category_id"]==c["category_id"] and isinstance(registration["groups"], dict))
            if lane not in registration["lanes"]:
                registration["lanes"].append(lane)
                registration["lanes"].sort()
            key = _usage_key(review)
            groups = registration["groups"]
            require(all(att.hex_value(k,64) and isinstance(v,dict) and set(v)=={"lane","atoms"}
                        and v["lane"] in registration["lanes"] and type(v["atoms"]) is int and v["atoms"]>0
                        for k,v in groups.items()))
            entry={"lane":lane,"atoms":len(claims)}
            require(key not in groups or groups[key] == entry)
            if key not in groups:
                require(sum(v["atoms"] for v in groups.values()) + len(claims) <= c["max_atoms_per_revision"])
                groups[key] = entry
        # Recheck proof and policy before mutation. Failed groups never reach write.
        verified.check("review", review)
        _policy(document, now=datetime.now(timezone.utc), trust=verified.trust)
        if att.digest(document) != before:
            # Compare identity/inode and exact bytes at commit boundary. All
            # automatically admitted pairs are committed together, or none.
            after=source_delivery._encode(document)
            require(len(after)<=MAX_FILE)
            candidate=path.with_name('.'+path.name+'.'+uuid4().hex+'.tmp')
            try:
                source_delivery._write_new(candidate,after,mode=stat.S_IMODE(info.st_mode),owner=(info.st_uid,info.st_gid))
                actual,current_info=source_delivery._read_regular(path)
                require(actual==original and source_delivery._signature(info)==source_delivery._signature(current_info))
                verified.check('review',review)
                _policy(document,now=datetime.now(timezone.utc),trust=verified.trust)
                os.replace(candidate,path)
                source_delivery._fsync_dir(path.parent)
                require(source_delivery._read_regular(path)[0]==after)
            finally:
                if candidate.exists():candidate.unlink()
            return True
        return False
    finally:
        os.close(fd)


def _usage_key(review):
    # Account for each retained use in an exact owner scope, without storing
    # the private identifiers themselves. Exact replay consumes no new budget.
    return att.digest([review["group_sha256"], review["scope"], review["fact_lane"], sorted(review["claim_fingerprints"])])


def operation(review, url, revision, purpose, authority_pin):
    """Resolve the actual standing category of an existing automatically registered revision."""
    from .. import integration_delivery as d
    now = datetime.now(timezone.utc)
    document, _, _ = _read(source_lifecycle.lifecycle_path())
    trust = att.configured()
    require(trust.source_pin == authority_pin)
    policy = _policy(document, now=now, trust=trust)
    require(policy is not None)
    records = [r for r in document["revisions"] if r["url"] == url]
    require(len(records) == 1 and records[0]["sha256"] == revision
            and records[0]["lifecycle"] == "current"
            and current_registration(document, records[0], now=now))
    registration = records[0].get(REGISTRATION)
    require(isinstance(registration, dict) and d.lane(review) in registration["lanes"]
            and registration["groups"].get(_usage_key(review))=={"lane":d.lane(review),"atoms":len(d._claims(review["claim_fingerprints"]))})
    c = _category(policy, url, d.lane(review))
    require(purpose in (d.STAGE_PURPOSE,d.CANONICAL_PURPOSE))
    categories=_operations(policy,c,d.lane(review))
    return dict(authority_revision=authority_pin, original_sha256=revision,
                lawful_acquisition_reference=c["lawful_acquisition_reference"],
                cumulative_review_reference=c["cumulative_review_reference"],
                operations=categories, exceptions=[])



def _operations(policy, category, lane):
    from .. import integration_delivery as d
    # Same exact category decision for each revision of a current series.
    review={'fact_lane':lane}
    return {p:dict(category_id=category['category_id'],authority_reference=policy['authority_reference'],
                   decision_state='approved',purpose=p,audience=d.AUDIENCE,
                   retained_form=d.retained_form(review),permitted_uses=sorted(d.source_uses(review,p)),
                   valid_from=policy['valid_from'],valid_until=policy['valid_until'],exceptions=[])
            for p in (d.STAGE_PURPOSE,d.CANONICAL_PURPOSE)}


def approved_categories(lane):
    """Read only the independently effective exact standing-policy categories.

    An owner can approve this finite set once for their existing policy. It
    does not change the Source authority, accept a new revision or approve
    any private scope. Absent registration policy leaves historical scope.
    """
    from .. import integration_delivery as d
    path=source_lifecycle.lifecycle_path()
    if not path.exists() and not path.is_symlink():
        return {'staging':[],'canonical':[]}
    document,_,_=_read(path)
    if POLICY not in document:
        return {'staging':[],'canonical':[]}
    policy=_policy(document,now=datetime.now(timezone.utc),trust=att.configured())
    result={'staging':[],'canonical':[]}
    for category in policy['categories']:
        if lane not in category['lanes']:continue
        ops=_operations(policy,category,lane)
        for label,p in (('staging',d.STAGE_PURPOSE),('canonical',d.CANONICAL_PURPOSE)):
            result[label].append([category['category_id'],att.digest(ops[p])])
    return {k:sorted(v) for k,v in result.items()}



def public_decision(url, revision, lane, *, document=None, now=None):
    """Separate narrow public-use decision on an actual current registered source.

    This is not inferred from private staging/retention. It grants no route
    or subject mapping; the public projection owner must independently bind
    the exact approved subject and typed fact. A later negative lifecycle or
    Source-owner record always holds.
    """
    now=datetime.now(timezone.utc) if now is None else now
    if document is None:
        document,_,_=_read(source_lifecycle.lifecycle_path())
    policy=_policy(document,now=now,trust=att.configured())
    require(policy is not None)
    matches=[r for r in document["revisions"] if r["url"]==url]
    require(len(matches)==1 and matches[0]["sha256"]==revision
            and matches[0]["lifecycle"]=="current" and current_registration(document,matches[0],now=now))
    meta=matches[0].get(REGISTRATION)
    category=_category(policy,url,lane)
    require(isinstance(meta,dict) and lane in meta["lanes"] and meta["category_id"]==category["category_id"]
            and "public_projection" in category)
    from .integration_source_authority import owned_records
    # Any explicit Source operation is governed separately. Do not silently
    # treat its private/legacy disposition as this standing public decision.
    require(not _owned(owned_records(True),url,lane))
    return category
