"""LI-7 keyless reviewer trust, separate from Source and canonical authority.

The GitHub issuer attests the specific immutable reusable workflow and exact
review payload, not the identity of a user or whether a PR has green CI.
The network read happens before the existing staging/canonical transaction.
No token or private input is logged or persisted. Absent/partial config holds.
"""
from __future__ import annotations

import base64
from dataclasses import dataclass, field
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
import re
import time
from urllib.request import HTTPRedirectHandler, Request, build_opener

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from cryptography.exceptions import InvalidSignature

MODE_ENV = 'FLORA_LI7_TRUST_MODE'
MODE = 'github_oidc_owned_source_v1'
WORKFLOW_ENV = 'FLORA_LI7_REVIEW_WORKFLOW_SHA'
SUBJECT_ENV = 'FLORA_LI7_REVIEW_SUBJECT'
SOURCE_ENV = 'FLORA_LI7_SOURCE_AUTHORITY_SHA256'
SCHEDULE_ENV = 'FLORA_GROE_PORTFOLIO_SCHEDULE_MODE'
ON_DEMAND_ENV = 'FLORA_GROE_PORTFOLIO_ON_DEMAND'
ON_DEMAND_EVENT = 'issue_comment'
ON_DEMAND_REVIEWER = '24abf87cda1e6664c318ccd114d84a17528791f9'
ON_DEMAND_ISSUE = 841
ON_DEMAND_COMMAND = 'Groe operator request: execute one bounded governed cycle.'
MANAGED_EVENTS = ('schedule', ON_DEMAND_EVENT)
CATALOGUE_COMMIT_ENV = 'FLORA_GROE_PUBLIC_REVIEW_CATALOGUE_COMMIT'
CATALOGUE_SHA_ENV = 'FLORA_GROE_PUBLIC_REVIEW_CATALOGUE_SHA256'
CATALOGUE_BINDING = 'portfolio_catalogue'
ISSUER = 'https://token.actions.githubusercontent.com'
JWKS = ISSUER + '/.well-known/jwks'
REPO = 'rdidale-jpg/CIOS'
REPO_ID = '1283098632'
OWNER_ID = '297654141'
WORKFLOW = REPO + '/.github/workflows/groe-li7-review.yml'
CALLER = REPO + '/.github/workflows/groe-li7-dispatch.yml@refs/heads/main'
MAX_TOKEN = 16384
MAX_JWKS = 65536
MAX_TOKEN_AGE = 600


class AttestationHold(ValueError):
    pass


def require(ok):
    if not ok:
        raise AttestationHold('Independent reviewer unavailable')


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False, allow_nan=False).encode()


def digest(value):
    return sha256(canonical(value)).hexdigest()


def hex_value(value, n):
    return isinstance(value, str) and re.fullmatch('[a-f0-9]{'+str(n)+'}', value) is not None


def scheduled_mode(marker=None):
    # Separate revocable production event permission; absent is a denial.
    mode=os.getenv(SCHEDULE_ENV, 'disabled')
    require(mode in ('disabled','proposal','deliver'))
    if mode!='disabled':
        from . import integration_operator_commission as commission
        return commission.effective_mode(mode,marker)
    return mode


def on_demand_enabled():
    value=os.getenv(ON_DEMAND_ENV,'disabled')
    require(value in ('disabled','enabled'))
    return value=='enabled'


def managed_event(event):
    # Distinct genuine GitHub event, never a fabricated schedule claim.
    return event=='schedule' or (event==ON_DEMAND_EVENT and on_demand_enabled())


def catalogue_pin():
    # A separate operator-approved immutable PUBLIC data revision; never a
    # caller-selected URL, private target, reviewer identity or Source grant.
    commit, sha = os.getenv(CATALOGUE_COMMIT_ENV, ''), os.getenv(CATALOGUE_SHA_ENV, '')
    if not commit and not sha:
        return None
    require(hex_value(commit, 40) and hex_value(sha, 64))
    return (commit, sha)


def catalogue_binding(pin):
    require(type(pin) is tuple and len(pin)==2 and hex_value(pin[0],40) and hex_value(pin[1],64))
    return {'commit':pin[0], 'sha256':pin[1]}


def keyless_enabled():
    mode = os.environ.get(MODE_ENV, '')
    require(mode in ('', MODE))
    # Incomplete settings must not silently fall back to the static path.
    if not mode:
        require(not any(os.getenv(x) for x in (WORKFLOW_ENV, SUBJECT_ENV, SOURCE_ENV)))
    return mode == MODE


@dataclass(frozen=True)
class Trust:
    workflow_sha: str
    subject: str
    source_pin: str

    @property
    def pins(self):
        return [digest([MODE, ISSUER, REPO_ID, OWNER_ID, WORKFLOW, CALLER,
                        self.workflow_sha, self.subject]), self.source_pin]


def configured():
    require(keyless_enabled())
    sha, sub, source = (os.getenv(x) for x in (WORKFLOW_ENV, SUBJECT_ENV, SOURCE_ENV))
    require(hex_value(sha,40) and hex_value(source,64)
            and isinstance(sub,str) and 0 < len(sub) <= 512
            and not any(ord(c)<32 or ord(c)==127 for c in sub))
    trust = Trust(sha,sub,source)
    require(trust.pins[0] != source)
    return trust


def _json(raw):
    def pairs(items):
        result = {}
        for k,v in items:
            require(k not in result)
            result[k] = v
        return result
    return json.loads(raw, object_pairs_hook=pairs, parse_constant=lambda _: require(False))


def _b64(value):
    require(isinstance(value,str) and re.fullmatch('[A-Za-z0-9_-]+',value) is not None)
    decoded=base64.urlsafe_b64decode(value+'='*((-len(value))%4))
    require(base64.urlsafe_b64encode(decoded).decode().rstrip('=')==value)
    return decoded


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):
        raise AttestationHold('Unexpected identity-provider redirect')


def fetch_jwks():
    # Fixed HTTPS identity provider, standard certificate validation; no URL or
    # key location from a token. Bounded, fail closed, no redirects or cache.
    with build_opener(_NoRedirect()).open(Request(JWKS,headers={'Accept':'application/json'}),timeout=5) as r:
        require(r.status==200 and r.geturl()==JWKS)
        raw=r.read(MAX_JWKS+1)
    require(0<len(raw)<=MAX_JWKS)
    return _json(raw)


def audience(review,queue,offer):
    # Review binds the archive SHA and claim fingerprints. This binds the
    # entire review, exact queue and optional policy offer, including scope.
    return 'urn:groe:li7:review:'+digest({'review':review,'queue':queue,'offer':offer})


@dataclass(frozen=True)
class Verified:
    trust: Trust
    expires: int
    review_digest: str
    queue_digest: str
    offer_digest: str | None
    event: str = 'workflow_dispatch'
    scheduled_authority: str = 'disabled'
    local_binding_guard: object = field(default=None, repr=False, compare=False)
    catalogue: tuple | None = None
    main_sha: str | None = None
    public_marker: tuple | None = None

    def check(self, purpose, payload):
        require(time.time() < self.expires and configured()==self.trust)
        if self.event in MANAGED_EVENTS:
            require(managed_event(self.event) and scheduled_mode(dict(self.public_marker) if self.public_marker is not None else None)==self.scheduled_authority and self.scheduled_authority!='disabled'
                    and catalogue_pin()==self.catalogue)
        if self.local_binding_guard is not None:
            self.local_binding_guard(purpose)
        expected={'review':self.review_digest,'queue':self.queue_digest,'offer':self.offer_digest}
        require(purpose in expected and expected[purpose] is not None and digest(payload)==expected[purpose])
        return datetime.fromtimestamp(self.expires,timezone.utc)


def verify(token, review, queue, offer, *, keys=None, now=None):
    """Verify a real JWT signature and all pinned identity/content conditions.

    keys/now are injectable only in direct tests; the runtime never takes
    either from network input. Same exact unexpired envelope can be replayed;
    existing group/idempotent policy transaction governs zero-write replay.
    """
    trust=configured()
    now=time.time() if now is None else now
    require(isinstance(token,str) and 0<len(token)<=MAX_TOKEN)
    encoded=token.split('.')
    require(len(encoded)==3)
    header, claims = (_json(_b64(s)) for s in encoded[:2])
    require(isinstance(header,dict) and set(header)<= {'alg','kid','typ','x5t','x5t#S256'}
            and header.get('alg')=='RS256' and header.get('typ','JWT')=='JWT'
            and isinstance(header.get('kid'),str) and 0<len(header['kid'])<=256)
    require(isinstance(claims,dict))

    event=claims.get('event_name')
    scheduled='disabled'
    catalogue=None
    public_marker=None
    if event in MANAGED_EVENTS:
        require(managed_event(event))
        if event==ON_DEMAND_EVENT:
            # A public comment is not authority. Accept only the signed
            # authenticated owner/operator trigger into the exact managed
            # commission; never the legacy manual or unpinned paths.
            from . import integration_operator_commission as commission
            require(claims.get('actor_id')==OWNER_ID and trust.workflow_sha==ON_DEMAND_REVIEWER
                    and commission.armed()
                    and catalogue_pin() is not None)
        marker=review.get('public_subject')
        if marker is not None:
            require(isinstance(marker,dict) and all(isinstance(k,str) and isinstance(v,str) for k,v in marker.items()))
            public_marker=tuple(sorted(marker.items()))
        scheduled=scheduled_mode(marker)
        require('fact_lane' in review and ((scheduled=='proposal' and offer is not None)
                or (scheduled=='deliver' and offer is None)))
        catalogue=catalogue_pin()
        if catalogue is not None:
            require('public_subject' in review and review.get(CATALOGUE_BINDING)==catalogue_binding(catalogue))
        else:
            require(CATALOGUE_BINDING not in review)
    else:
        require(event=='workflow_dispatch' and CATALOGUE_BINDING not in review)
    exact={'iss':ISSUER,'aud':audience(review,queue,offer),'sub':trust.subject,
           'repository':REPO,'repository_id':REPO_ID,'repository_owner_id':OWNER_ID,
           'ref':'refs/heads/main','ref_type':'branch','event_name':event,
           'runner_environment':'github-hosted','workflow_ref':CALLER,
           'job_workflow_ref':WORKFLOW+'@'+trust.workflow_sha,
           'job_workflow_sha':trust.workflow_sha}
    require(all(claims.get(k)==v for k,v in exact.items()))
    require(hex_value(claims.get('sha'),40) and hex_value(claims.get('workflow_sha'),40)
            and claims['sha']==claims['workflow_sha'])
    require(all(isinstance(claims.get(k),str) and claims[k].isascii() and claims[k].isdigit()
                and 0<len(claims[k])<=24 for k in ('run_id','run_attempt')))
    require(isinstance(claims.get('jti'),str) and 0<len(claims['jti'])<=128)
    require(all(type(claims.get(k)) is int for k in ('iat','nbf','exp')))
    iat,nbf,exp=(claims[k] for k in ('iat','nbf','exp'))
    # GitHub's documented OIDC JWT example backdates nbf by 600 seconds.
    # Only the exact managed scheduled route accepts that issuer convention;
    # issuance age, expiration, future clock skew and all signature/content
    # predicates stay unchanged. This does not extend token usable lifetime.
    nbf_backdate=600 if catalogue is not None else 60
    require(iat<=now+30 and nbf<=now+30 and now<exp and iat-nbf_backdate<=nbf<exp
            and 0<exp-iat<=MAX_TOKEN_AGE and now-iat<=MAX_TOKEN_AGE)
    jwks=fetch_jwks() if keys is None else keys
    require(isinstance(jwks,dict) and isinstance(jwks.get('keys'),list) and len(jwks['keys'])<=64)
    matched=[k for k in jwks['keys'] if isinstance(k,dict) and k.get('kid')==header['kid']]
    require(len(matched)==1)
    key=matched[0]
    require(key.get('kty')=='RSA' and key.get('alg','RS256')=='RS256' and key.get('use','sig')=='sig')
    modulus=int.from_bytes(_b64(key['n']),'big'); exponent=int.from_bytes(_b64(key['e']),'big')
    require(2048<=modulus.bit_length()<=4096 and exponent==65537)
    rsa.RSAPublicNumbers(exponent,modulus).public_key().verify(
        _b64(encoded[2]), '.'.join(encoded[:2]).encode('ascii'),padding.PKCS1v15(),hashes.SHA256())
    return Verified(trust,exp,digest(review),digest(queue),digest(offer) if offer is not None else None,event,scheduled,catalogue=catalogue,main_sha=claims['sha'],public_marker=public_marker)
