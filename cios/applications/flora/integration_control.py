"""LI-6 native activation and narrow signed machine delivery.

Existing human owner authority approves a finite exact plan. An independently
signed complete research group is not permission to create a machine grant.
The machine channel accepts one whole reviewed financial group per request,
returns only dispositions/counts, and never exports a policy credential.
Source receipts remain independently effective, not decisions created here.
"""
from __future__ import annotations

import base64
from contextlib import contextmanager, nullcontext
from datetime import datetime, timedelta, timezone
from hashlib import sha256
from html import escape
import json
import os
from pathlib import Path
from io import BytesIO
import secrets
import sqlite3
from tempfile import TemporaryDirectory
import threading
import time
import zipfile

from cryptography.exceptions import InvalidSignature
from . import integration_delivery as delivery
from . import integration_attestation as att
from . import integration_policy_operator as operator
from .blueprint_import import automatic_promotion as auto, integration_handoff as handoff
from .access import require_resource_scope, CANONICAL_OWNER_ROLES
from .enterprise_canvas.access import EnterpriseCanvasAccessRepository
from .mundara_users import owner
from .security_store import SecurityStore, canonical, digest, cookie_token
from .security_web import CSRF_COOKIE, form, page
from .research_intelligence.source_lifecycle import integration_current_revisions as current_revisions

PATH = '/mundara/integration-control'
SUBMIT = '/operations/integration/deliver'
ACTIONS = {PATH+'/'+a for a in ('activate','recurring','pause','resume','revoke','activate-portfolio','bind-portfolio','revoke-bindings')}
PREFIX = 'groe:li6:control:'
# One entire group, capped by LI-5/6 limits; no request supplies a generic command.
MAX_BODY = 900 * 1024
CADENCES = (1, 4, 24)
_LOCK = threading.Lock()
DENIED = 'Integration delivery unavailable'
OFFER_FIELDS = delivery._BASE_FIELDS | {
    'policy_id','scope','allowed_axes','max_atoms','valid_until','complete_group_sha256',
    'archive_sha256','review_reference','repository','repository_id','research_pr',
}


def _require(ok):
    if not ok:
        raise PermissionError(DENIED)


def _pins():
    try:
        if att.keyless_enabled():
            return att.configured().pins
    except att.AttestationHold:
        raise PermissionError(DENIED) from None
    p = (os.getenv(delivery.REVIEW_PIN_ENV),os.getenv(delivery.SOURCE_PIN_ENV))
    _require(all(delivery._hex(v) for v in p) and p[0] != p[1])
    return list(p)


def _scope_for_record(scope):
    """Exact persisted scope; no private model read or public-route mapping."""
    delivery._keys(scope,('owner_id','workspace_id','enterprise_id'))
    _require(all(delivery._id(v) for v in scope.values()))
    records = [r for r in EnterpriseCanvasAccessRepository().list()
               if r.enterprise_id == scope['enterprise_id']]
    _require(len(records)==1)
    r=records[0]
    _require(delivery._scope(r)==scope)
    a=[x for x in r.acl if x.get('principal_id')==scope['owner_id']]
    _require(len(a)==1 and a[0].get('role')=='owner' and bool(a[0].get('grant_source')))
    return r


def _owner_scope(scope, headers):
    actor=owner(headers)
    _require(actor.user_id==scope['owner_id'] and actor.workspace==scope['workspace_id'])
    r=_scope_for_record(scope)
    require_resource_scope(headers,'candidate.promote',r.enterprise_id,r.workspace_id)
    return actor,r


def _get(db, policy_id):
    _require(delivery._id(policy_id))
    found=db.execute('SELECT value FROM meta WHERE key=?',(PREFIX+policy_id,)).fetchone()
    return json.loads(found[0]) if found else None


def _save(db, record):
    db.execute('INSERT OR REPLACE INTO meta(key,value) VALUES (?,?)',
               (PREFIX+record['policy_id'],canonical(record)))


def _policy(db, policy_id):
    _require(operator._tables(db)=='current')
    result=db.execute('SELECT * FROM integration_promotion_policies WHERE policy_id=?',(policy_id,)).fetchone()
    _require(result is not None)
    return result


def _offer_axes(axes,policy_version=auto.POLICY,lane=None):
    _require(isinstance(axes,list) and 1<=len(axes)<=100)
    _require(all(isinstance(a,list) and len(a)==5 and all(isinstance(v,str) and 0<len(v)<=300 and '*' not in v for v in a)
                 and auto.facts.allowed_axis(a,policy_version) for a in axes))
    _require(auto.facts.allowed_lanes(axes,policy_version,lane))
    _require(len({tuple(a) for a in axes})==len(axes))
    return axes


def _privfile(directory,name,raw):
    fd=os.open(directory/name,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
    with os.fdopen(fd,'wb') as out:
        out.write(raw)


def _decode(value, maximum):
    _require(isinstance(value,str) and len(value)<=4*((maximum+2)//3))
    raw=base64.b64decode(value,validate=True)
    _require(0<len(raw)<=maximum)
    return raw


def _stable_source_digest(receipt):
    # The category revision includes its own validity and operation. Strip
    # only the receipt's short-lived transport window, not the decision.
    return delivery._digest({k:v for k,v in receipt.items() if k not in ('issued_at','expires_at')})


def _category_binding(directory,name,review,deps,*,durable=False):
    """Both independent signed decisions are required before pending review."""
    staging,stage,stage_until=delivery.source_receipt(directory,review,name,delivery.STAGE_PURPOSE,delivery.source_uses(review,delivery.STAGE_PURPOSE),deps)
    canonical_source,canon,canon_until=delivery.source_receipt(directory,review,name,delivery.CANONICAL_PURPOSE,delivery.source_uses(review,delivery.CANONICAL_PURPOSE),deps)
    categories={}
    for label,p in (('staging',staging),('canonical',canonical_source)):
        categories[label]=[list(v) for v in sorted({(d['category_id'],d['category_decision_revision']) for d in p['decisions']})]
    return categories,min(stage_until,canon_until),([_stable_source_digest(x) for x in (staging,canonical_source)] if durable else [stage,canon])


@contextmanager
def _verified_bundle(raw):
    """Temporary owner-only files; all signatures use independently pinned keys.

    No machine-supplied path, secret, identity assertion, or raw decision is
    trusted. No repository/network/data-root access is performed during decode.
    """
    _require(isinstance(raw,bytes) and 0<len(raw)<=MAX_BODY)
    packet=delivery._json(raw)
    pins=_pins()
    keyless=att.keyless_enabled()
    public_binding=None
    if keyless:
        delivery._keys(packet,('attestation','queue','review','archive','offer'))
        p=packet['review']
        # Verify exact review, queue, offer and archive commitment before any
        # scope, policy or Source access. Never persist the provider JWT.
        verified=att.verify(packet['attestation'],p,packet['queue'],packet['offer'])
        _require(verified.trust.pins==pins)
        from . import integration_operator_commission as commission
        commission.check_request(verified,p,packet['offer'])
        from . import integration_subject_binding as subjects
        if subjects.MARKER in p:
            public_binding=subjects.binding_receipt(p[subjects.MARKER])
            packet,verified=subjects.bind(packet,verified,_scope_for_record)
            p=packet['review']
        context=delivery.keyless_review(verified)
    else:
        delivery._keys(packet,('review_pub','source_pub','queue','review','staging','canonical','archive','offer'))
        keys=[_decode(packet[role+'_pub'],32) for role in ('review','source')]
        _require([sha256(k).hexdigest() for k in keys]==pins and all(len(k)==32 for k in keys))
        envelope=packet['review']
        delivery._keys(envelope,('payload','signature'))
        p=envelope['payload']
        context=nullcontext()
    _require(isinstance(p,dict))
    scope=p['scope']
    delivery._keys(scope,('owner_id','workspace_id','enterprise_id'))
    _require(all(delivery._id(v) for v in scope.values()) and delivery._hex(p['archive_sha256']))
    name=delivery._bindings(p['checkpoint'],p['group_id'],scope)
    archive=_decode(packet['archive'],delivery.MAX_ARCHIVE_BYTES)
    _require(sha256(archive).hexdigest()==p['archive_sha256'])
    with TemporaryDirectory(prefix='groe-li6-delivery-') as tmp:
        directory=Path(tmp).resolve()
        # _directory verifies mode, owner and separation from canonical/checkout.
        with delivery.native_inbox(directory), context:
            files=[('queue','queue.json'),('review','review-'+name+'.json')]
            if not keyless:
                for role,key in zip(('review','source'),keys):
                    _privfile(directory,role+'.pub',key)
                files.extend([('staging','source-staging-'+name+'.json'),('canonical','source-canonical-'+name+'.json')])
            for key, filename in files:
                data=delivery.canonical_bytes({'payload':packet[key]} if keyless else packet[key])
                _require(len(data)<=delivery.MAX_RECEIPT_BYTES)
                _privfile(directory,filename,data)
            reviewed,until,deps,claims,_=delivery._review(directory,p['checkpoint'],p['group_id'],scope)
            queue,queue_until=delivery._signed(directory,'queue.json','review')
            delivery._keys(queue,delivery._BASE_FIELDS|{'groups'})
            _require(queue['kind']=='bounded_cycle' and isinstance(queue['groups'],list) and len(queue['groups'])==1)
            item=queue['groups'][0]
            delivery._keys(item,('checkpoint','group_id','scope','policy_id','priority'))
            _require(all(item[k]==reviewed[k] for k in ('checkpoint','group_id','scope','policy_id')) and
                     type(item['priority']) is int and 1<=item['priority']<=3)
            offer=None
            if packet['offer'] is not None:
                data=delivery.canonical_bytes({'payload':packet['offer']} if keyless else packet['offer'])
                _require(len(data)<=delivery.MAX_RECEIPT_BYTES)
                _privfile(directory,'offer.json',data)
                offer,offer_until=delivery._signed(directory,'offer.json','review')
                new='fact_lane' in reviewed
                delivery._keys(offer,OFFER_FIELDS | ({'policy_version','max_groups_per_cycle','fact_lane'} if new else set()))
                if new:
                    _require(offer['policy_version']==auto.facts.policy_for_lane(delivery.lane(reviewed)) and offer['fact_lane']==delivery.lane(reviewed)
                             and type(offer['max_groups_per_cycle']) is int
                             and 1<=offer['max_groups_per_cycle']<=auto.facts.MAX_GROUPS)
                _require(offer['kind']=='standing_policy_offer' and offer['scope']==scope and
                         offer['policy_id']==reviewed['policy_id'] and
                         offer['complete_group_sha256']==reviewed['group_sha256'] and
                         offer['archive_sha256']==reviewed['archive_sha256'] and
                         offer['review_reference']==reviewed['review_reference'] and
                         offer['repository']==delivery.REPO and offer['repository_id']==delivery.REPO_ID and
                         offer['research_pr']==delivery.RESEARCH_PR and type(offer['max_atoms']) is int and
                         len(claims)<=offer['max_atoms']<=auto.MAX_ATOMS)
                _offer_axes(offer['allowed_axes'],offer.get('policy_version',auto.POLICY),offer.get('fact_lane'))
                now=datetime.now(timezone.utc)
                end=delivery._time(offer['valid_until'])
                _require(now<end and (end-now).total_seconds()<=auto.MAX_SECONDS)
                offer_until=min(offer_until,until,queue_until,end)
            else:
                offer_until=None
            # Standing Source registration is a separate, owned provenance
            # operation. Require a fully verified review/queue/offer, exact
            # existing ACL scope and bounded archive identity BEFORE calling it.
            # It cannot initialise Source state or create any tenant grant.
            if keyless and 'fact_lane' in reviewed:
                from .research_intelligence import source_registration, integration_source_authority
                from .blueprint_import.archive import inspect_zip_inventory
                from .blueprint_import.manifest import read_identity
                record=_scope_for_record(scope)
                with zipfile.ZipFile(BytesIO(archive)) as z:
                    members=z.infolist()
                    _require(len(members)<=8 and sum(m.file_size for m in members)<=auto.MAX_PACKET_BYTES)
                inventory=inspect_zip_inventory(archive)
                _require(len(inventory)<=8 and sum(x.size_bytes for x in inventory)<=auto.MAX_PACKET_BYTES
                         and len({x.path for x in inventory})==len(inventory)
                         and read_identity(archive).enterprise_id==record.enterprise_id)
                with SecurityStore().transaction() as db:
                    existing=_get(db,reviewed['policy_id'])
                    if existing is None:
                        _require(offer is not None)
                    else:
                        _require(existing['scope']==scope and existing['proposal']['pins']==pins
                                 and existing['proposal'].get('fact_lane')==delivery.lane(reviewed)
                                 and existing['state'] in ('pending','proof','recurring','proved')
                                 and existing['proposal'].get('public_binding')==public_binding)
                        if existing['state']=='pending':
                            _require(offer is not None)
                        elif existing['state']=='proved':
                            # Exact replay is already registered; no new Source
                            # use may be consumed before recurring activation.
                            _require(existing['proposal']['group']==_group({'review':reviewed}))
                        elif existing['state']=='proof':
                            _require(existing['proposal']['group']==_group({'review':reviewed}))
                bound=None if existing is None or existing['state']=='pending' else _approved_categories(existing)
                if bound is None and public_binding is not None:
                    bound=commission.category_bound(public_binding['marker'])
                source_registration.register_verified_group(reviewed,verified,integration_source_authority.owned_records(True),category_bound=bound)
            categories,source_until,source_digests=_category_binding(directory,name,reviewed,deps,durable=public_binding is not None)
            _privfile(directory,'archive-'+p['archive_sha256']+'.zip',archive)
            # No unowned/ambiguous/superseded source can reach even a proposal.
            revisions=current_revisions()
            _require(all({r for u,r in revisions if u==url}=={rev} for url,rev in deps))
            if offer_until is not None:
                offer_until=min(offer_until,source_until)
            yield dict(review=reviewed,queue=item,offer=offer,offer_until=offer_until,
                       categories=categories,deps=sorted(deps),pins=pins,source_digests=source_digests,
                       keyless=keyless,public_binding=public_binding,
                       verified=verified if keyless else None,
                       catalogue=att.catalogue_binding(verified.catalogue) if keyless and verified.catalogue is not None else None)


def _group(b):
    p=b['review']
    parts=[p[k] for k in ('checkpoint','group_id','group_sha256','archive_sha256','scope','dependencies','claim_fingerprints')]
    if 'fact_lane' in p: parts.append(p['fact_lane'])
    return digest(canonical(parts))


def _proposal(b):
    o=b['offer']; p=b['review']
    _require(o is not None)
    record=dict(policy_id=p['policy_id'],scope=p['scope'],axes=o['allowed_axes'],max_atoms=o['max_atoms'],
        expires=delivery._time(o['valid_until']).timestamp(),offer_expires=b['offer_until'].timestamp(),
        pins=b['pins'],categories=b['categories'],dependencies=[list(x) for x in b['deps']],group=_group(b),
        review_reference=o['review_reference'],offer_digest=delivery._digest(o),
        review_digest=delivery._digest(p),source_digests=b['source_digests'],priority=b['queue']['priority'])
    if 'policy_version' in o:
        record.update(policy_version=o['policy_version'],fact_lane=o['fact_lane'],
                      max_groups_per_cycle=o['max_groups_per_cycle'])
    if b.get('keyless'):
        # Private existing policy store only; needed to re-read the exact
        # Source decision at human activation, even if no new machine POST.
        record['source_binding']={k:p[k] for k in delivery.binding_fields(p)|{'issued_at','expires_at'}}
    if b.get('public_binding') is not None:
        # The independent review was verified when the proposal was stored.
        # Human approval can be later during the finite proposed standing
        # term; all Source decisions and exact private mapping are re-read
        # at approval. No expired reviewer token is ever reused for delivery.
        record['public_binding']=b['public_binding']
        record['offer_expires']=record['expires']
    if b.get('catalogue') is not None:
        record['catalogue']=b['catalogue']
    return record | {'plan_digest':digest(canonical(record))}


def _record_offer(store,b,existing):
    candidate=_proposal(b)
    record_scope=_scope_for_record(candidate['scope'])
    handoff._resolve(b['review']['checkpoint'],b['review']['group_id'],record_scope,candidate['policy_id'])
    if existing is not None:
        prior=existing['proposal']
        _require(existing['state']=='pending')
        if candidate.get('public_binding'):
            volatile={'plan_digest','offer_digest','review_digest','source_binding'}
            # Only an exact, still-unapproved managed proposal may refresh its
            # independently accepted catalogue commitment. The policy, group,
            # identity, Source decisions and all other stable terms must match.
            refresh=(prior.get('catalogue') is not None and candidate.get('catalogue') is not None
                     and prior['catalogue']!=candidate['catalogue'])
            if refresh:
                volatile.add('catalogue')
                _require(candidate['catalogue']==att.catalogue_binding(att.catalogue_pin()))
            _require(prior.get('public_binding') and prior['offer_expires']>time.time()
                     and {k:v for k,v in prior.items() if k not in volatile}==
                         {k:v for k,v in candidate.items() if k not in volatile})
            if refresh:
                with store.transaction() as db:
                    _require(_get(db,candidate['policy_id'])==existing)
                    _require(candidate['catalogue']==att.catalogue_binding(att.catalogue_pin()))
                    _save(db,dict(existing,proposal=candidate))
                    store.audit(db,'integration_control_pending_catalogue_refreshed',policy_id=candidate['policy_id'],
                                plan_digest=candidate['plan_digest'])
        else:
            _require(prior==candidate)
    if existing is None:
        record={'policy_id':candidate['policy_id'],'scope':candidate['scope'],'proposal':candidate,
                'state':'pending','promoted':0,'held':0,'replayed':0,'mutations':0,'last_outcome':'awaiting_owner'}
        with store.transaction() as db:
            _require(_get(db,record['policy_id']) is None)
            # A pending proposal is not identity/rights/admission. At most
            # one live proposal per exact twin and disjoint factual lane; a
            # predecessor monetary grant is never reinterpreted as structured.
            for row in db.execute('SELECT value FROM meta WHERE key LIKE ?',(PREFIX+'%',)):
                other=json.loads(row[0])
                _require(other['scope']!=record['scope'] or other['state'] in ('revoked','expired') or
                         not auto.facts.lanes_overlap(other['proposal'].get('fact_lane','monetary'),candidate.get('fact_lane','monetary')) or
                         (other['state']=='pending' and other['proposal']['offer_expires']<=time.time()))
            _save(db,record)
            store.audit(db,'integration_control_proposed',policy_id=record['policy_id'],plan_digest=candidate['plan_digest'])
    return {'status':'awaiting_owner_activation','promoted_groups':0,'canonical_mutations':0}


def _manifest(rec,*,owner_id,workspace_id,operator_id,approval_reference):
    p=rec['proposal']; now=time.time()
    _require((owner_id,workspace_id)==(p['scope']['owner_id'],p['scope']['workspace_id']))
    return dict(policy_id=p['policy_id'],actor_id='groe-native-'+secrets.token_hex(16),
        owner_id=owner_id,workspace_id=workspace_id,enterprise_id=p['scope']['enterprise_id'],
        operation=auto.OPERATION,policy_version=p.get('policy_version',auto.POLICY),not_before=now,expires=p['expires'],
        max_atoms=p['max_atoms'],allowed_axes=p['axes'],approval_reference=approval_reference,
        operator=operator_id,approved=True)


def _assert_plan(rec,db):
    p=rec['proposal']
    _require(p['pins']==_pins() and p['offer_expires']>time.time() and p['expires']>time.time() and
             p['expires']-time.time()<=auto.MAX_SECONDS and
             p['plan_digest']==digest(canonical({k:v for k,v in p.items() if k!='plan_digest'})))
    revisions=current_revisions()
    _require(all({r for u,r in revisions if u==url}=={rev} for url,rev in p['dependencies']))
    public_binding=p.get('public_binding')
    if public_binding is not None:
        from . import integration_subject_binding as subjects
        subjects.recheck(public_binding,p['scope'],p['policy_id'])
        _require(att.keyless_enabled())
        current=att.catalogue_pin()
        if current is not None or p.get('catalogue') is not None:
            _require(current is not None and p.get('catalogue')==att.catalogue_binding(current))
    if att.keyless_enabled():
        from .research_intelligence.integration_source_authority import resolve
        binding=p.get('source_binding')
        _require(isinstance(binding,dict) and binding['scope']==p['scope'])
        deps=delivery._pairs(binding['dependencies'])
        _require(deps==frozenset(map(tuple,p['dependencies'])))
        if public_binding is not None:
            now=datetime.now(timezone.utc)
            binding=dict(binding,issued_at=now.isoformat().replace('+00:00','Z'),
                         expires_at=min(now+timedelta(minutes=10),datetime.fromtimestamp(p['expires'],timezone.utc)).isoformat().replace('+00:00','Z'))
        decisions=[resolve(binding,purpose,uses,deps,att.configured().source_pin)
                   for purpose,uses in ((purpose,delivery.source_uses(binding,purpose)) for purpose in
                                        (delivery.STAGE_PURPOSE,delivery.CANONICAL_PURPOSE))]
        _require([(_stable_source_digest(x) if public_binding is not None else delivery._digest(x)) for x in decisions]==p['source_digests'])


def _provide(db,store,rec,actor):
    """Explicit recent human mutation only; same owner and schema as LI-5.

    Unlike the offline operator a native grant never exports a token. A
    disposable random hash is stored; only validated signed requests can
    rotate an in-memory credential for one invocation.
    """
    return _provide_scoped(db,store,rec,owner_id=actor.user_id,workspace_id=actor.workspace,
                           operator_id=actor.user_id,approval_reference='groe-control-'+rec['proposal']['plan_digest'])


def _provide_scoped(db,store,rec,*,owner_id,workspace_id,operator_id,approval_reference):
    # Internal only: callers establish independent human or exact release
    # operator authority before invoking. Always re-read actual scope/Source.
    _assert_plan(rec,db)
    m=_manifest(rec,owner_id=owner_id,workspace_id=workspace_id,operator_id=operator_id,
                approval_reference=approval_reference)
    schema=operator._tables(db)
    scope=operator._scope(db,m)
    if schema=='current':
        _require(not db.execute('SELECT 1 FROM integration_promotion_policies WHERE policy_id=?',(m['policy_id'],)).fetchone())
        target=rec['proposal'].get('fact_lane','monetary')
        for existing in db.execute('SELECT * FROM integration_promotion_policies WHERE owner_id=? AND workspace_id=? AND enterprise_id=? AND active=1',
                                  (m['owner_id'],m['workspace_id'],m['enterprise_id'])):
            if existing['policy_version']==auto.POLICY:
                lane='monetary'
            else:
                other=_get(db,existing['policy_id'])
                _require(existing['policy_version'] in auto.facts.STRUCTURED_POLICIES and other is not None
                         and other['proposal'].get('policy_version')==existing['policy_version']
                         and other['scope']==rec['scope'] and other['state'] in ('proof','proved','recurring')
                         and other['proposal']['axes']==json.loads(existing['allowed_axes']))
                lane=other['proposal']['fact_lane']
                _offer_axes(other['proposal']['axes'],existing['policy_version'],lane)
            _require(not auto.facts.lanes_overlap(lane,target))
    else:
        db.execute(operator.POLICIES); db.execute(operator.RECEIPTS)
        db.execute('INSERT INTO meta(key,value) VALUES (?,?)',(operator.SCHEMA_KEY,operator.SCHEMA_VERSION))
    fields={k:m[k] for k in ('policy_id','actor_id','owner_id','workspace_id','enterprise_id','operation','policy_version','not_before','expires','max_atoms')}
    fields.update(scope,credential_hash=digest(secrets.token_urlsafe(32)),active=1,allowed_axes=canonical(m['allowed_axes']))
    db.execute('INSERT INTO integration_promotion_policies ('+','.join(fields)+') VALUES ('+','.join('?' for _ in fields)+')',tuple(fields.values()))
    rec.update(state='proof',cadence_hours=None,policy_actor=m['actor_id'],last_outcome='first_proof_pending')
    _save(db,rec)
    store.audit(db,'integration_control_activated',policy_id=rec['policy_id'],
                owner_id=owner_id,workspace_id=workspace_id,enterprise_id=rec['scope']['enterprise_id'],
                plan_digest=rec['proposal']['plan_digest'],expires=m['expires'],
                operator=operator_id,approval_reference=approval_reference)
    db.execute("UPDATE meta SET value=CAST(value AS INTEGER)+1 WHERE key='generation'")



# One owner decision for current, independently reviewed finite policies. The
# existing individual owner route, ACL checks, evidence and revoke path remain.
PORTFOLIO_LIMIT=160
PORTFOLIO_CADENCE=1


def _portfolio_candidates(db,actor,headers):
    eligible=[]
    for row in db.execute('SELECT value FROM meta WHERE key LIKE ? ORDER BY key',(PREFIX+'%',)):
        rec=json.loads(row[0])
        if (rec['state']!='pending' or rec['scope']['owner_id']!=actor.user_id or
                rec['scope']['workspace_id']!=actor.workspace or
                rec['proposal'].get('policy_version') not in auto.facts.STRUCTURED_POLICIES):
            continue
        try:
            actor2,_=_owner_scope(rec['scope'],headers)
            _require(actor2.user_id==actor.user_id and actor2.workspace==actor.workspace)
            _assert_plan(rec,db)
        except (PermissionError,ValueError,KeyError,TypeError,OSError,delivery.DeliveryHold):
            continue  # exceptions do not block other independently eligible scopes
        eligible.append(rec)
    _require(len(eligible)<=PORTFOLIO_LIMIT)
    return eligible


def _portfolio_digest(actor,eligible):
    # Bound exact owner/workspace, every reviewed plan revision and cadence.
    # Only server-computed membership is accepted; no caller-supplied IDs.
    return digest(canonical({'purpose':'portfolio-first-proof-and-recurring','owner':actor.user_id,
        'workspace':actor.workspace,'cadence_hours':PORTFOLIO_CADENCE,
        'policies':[[r['policy_id'],r['proposal']['plan_digest']] for r in eligible]}))


def owner_activate_portfolio(headers,csrf,plan_digest):
    """One recent authenticated owner approval, all eligible existing scopes.

    An exact current reviewed inventory is required. A changed/expired plan
    cannot silently substitute another policy. No new ACL or Source permission,
    no canonical operations here. First proof and exact replay are still
    required for each policy before it becomes recurring automatically.
    """
    store=SecurityStore()
    with store.mutation(headers,csrf,recent=True) as actor:
        with store.transaction() as db:
            eligible=_portfolio_candidates(db,actor,headers)
            _require(bool(eligible) and _portfolio_digest(actor,eligible)==plan_digest)
            for rec in eligible:
                _provide(db,store,rec,actor)
                rec['portfolio_approval']=plan_digest
                rec['portfolio_cadence_hours']=PORTFOLIO_CADENCE
                if att.keyless_enabled():
                    from .research_intelligence.source_registration import approved_categories
                    rec['portfolio_categories']=approved_categories(rec['proposal']['fact_lane'])
                _save(db,rec)
            store.audit(db,'integration_control_portfolio_activated',owner_id=actor.user_id,
                        plan_digest=plan_digest,policy_count=len(eligible),cadence_hours=PORTFOLIO_CADENCE)
            return {'activated_policies':len(eligible),'canonical_mutations':0}


def owner_action(headers,csrf,action,policy_id,plan_digest,cadence=None):
    """Recent verified human, actual owner/ACL, CSRF and transactional exact plan."""
    store=SecurityStore()
    with store.mutation(headers,csrf,recent=True) as actor:
        with store.transaction() as db:
            rec=_get(db,policy_id)
            _require(rec is not None and rec['proposal']['plan_digest']==plan_digest)
            actor2,_=_owner_scope(rec['scope'],headers)
            _require(actor.user_id==actor2.user_id and actor.workspace==actor2.workspace)
            p=rec['proposal']
            if action=='activate':
                _require(rec['state']=='pending')
                _provide(db,store,rec,actor)
                return
            row=_policy(db,policy_id)
            _require(row['actor_id']==rec.get('policy_actor') and row['owner_id']==actor.user_id and
                     row['workspace_id']==actor.workspace and row['enterprise_id']==rec['scope']['enterprise_id'])
            if action=='revoke':
                _require(rec['state']!='revoked')
                db.execute('UPDATE integration_promotion_policies SET active=0,credential_hash=? WHERE policy_id=?',
                           (digest(secrets.token_urlsafe(32)),policy_id))
                rec['state']='revoked'
            elif action=='pause':
                _require(rec['state'] in ('proof','proved','recurring') and row['active']==1)
                rec['resume_state']=rec['state']; rec['state']='paused'
                db.execute('UPDATE integration_promotion_policies SET active=0,credential_hash=? WHERE policy_id=?',
                           (digest(secrets.token_urlsafe(32)),policy_id))
            elif action=='resume':
                _require(rec['state']=='paused' and row['active']==0 and rec['resume_state'] in ('proof','proved','recurring')
                         and p['pins']==_pins() and row['expires']>time.time())
                m=dict(policy_id=policy_id,actor_id=row['actor_id'],owner_id=row['owner_id'],
                       workspace_id=row['workspace_id'],enterprise_id=row['enterprise_id'],operation=row['operation'],
                       policy_version=row['policy_version'],not_before=row['not_before'],expires=row['expires'],
                       max_atoms=row['max_atoms'],allowed_axes=json.loads(row['allowed_axes']),
                       approval_reference='groe-resume-'+plan_digest,operator=actor.user_id,approved=True)
                # A different active policy for the same lane cannot be
                # displaced or made concurrent by resuming a paused grant.
                for existing in db.execute('SELECT * FROM integration_promotion_policies WHERE owner_id=? AND workspace_id=? AND enterprise_id=? AND active=1 AND policy_id!=?',
                                           (row['owner_id'],row['workspace_id'],row['enterprise_id'],policy_id)):
                    other=_get(db,existing['policy_id'])
                    lane=other['proposal'].get('fact_lane','monetary') if other else 'monetary'
                    _require(existing['policy_version'] in {auto.POLICY,*auto.facts.STRUCTURED_POLICIES}
                             and not auto.facts.lanes_overlap(lane,p.get('fact_lane','monetary')))
                binding=operator._scope(db,m)
                _require(all(row[k]==v for k,v in binding.items()))
                db.execute('UPDATE integration_promotion_policies SET active=1,credential_hash=? WHERE policy_id=?',
                           (digest(secrets.token_urlsafe(32)),policy_id))
                rec['state']=rec.pop('resume_state')
            elif action=='recurring':
                _require(rec['state']=='proved' and row['active']==1 and p['pins']==_pins() and
                         row['expires']>time.time() and type(cadence) is int and cadence in CADENCES)
                rec['state']='recurring'; rec['cadence_hours']=cadence
            else:
                raise PermissionError(DENIED)
            _save(db,rec)
            store.audit(db,'integration_control_'+action,policy_id=policy_id,owner_id=actor.user_id,
                        plan_digest=plan_digest)
            db.execute("UPDATE meta SET value=CAST(value AS INTEGER)+1 WHERE key='generation'")


def _approved_categories(rec):
    p=rec['proposal']
    result={k:list(p['categories'][k]) for k in ('staging','canonical')}
    if rec.get('portfolio_approval'):
        extra=rec.get('portfolio_categories',{})
        for k in result:result[k]=[list(v) for v in sorted(set(map(tuple,result[k]+extra.get(k,[]))))]
    return result


def _start(store,rec,b):
    """Mint one in-memory credential only for an already activated exact policy."""
    from . import integration_operator_commission as commission
    commission.check_delivery(store,rec,b)
    scope=b['review']['scope']; p=rec['proposal']; policy_id=rec['policy_id']; group=_group(b)
    approved=_approved_categories(rec)
    _require(p.get('public_binding')==b.get('public_binding'))
    if p.get('public_binding') is not None:
        from . import integration_subject_binding as subjects
        subjects.recheck(p['public_binding'],scope,policy_id)
    _require(rec['scope']==scope and p['pins']==b['pins'] and
             all(set(map(tuple,b['categories'][k]))<=set(map(tuple,approved[k])) for k in ('staging','canonical')))
    _require(rec['state'] in ('proof','recurring') and (rec['state']!='proof' or group==p['group']))
    v2=p.get('policy_version') in auto.facts.STRUCTURED_POLICIES
    _require(('fact_lane' in b['review'])==v2 and (not v2 or (p['fact_lane']==delivery.lane(b['review']) and p['policy_version']==auto.facts.policy_for_lane(p['fact_lane']))))
    if v2:
        _require(p['plan_digest']==digest(canonical({k:v for k,v in p.items() if k!='plan_digest'})))
    cycle=None
    if rec['state']=='recurring':
        now=time.time()
        if not v2:
            _require(rec.get('last_cycle',0)+rec['cadence_hours']*3600<=now)
        else:
            # Consume bounded capacity before the credential is issued; a
            # process failure, replay, HOLD or alternate archive cannot reset it.
            limit=p['max_groups_per_cycle']
            _require(type(limit) is int and 1<=limit<=auto.facts.MAX_GROUPS)
            old=rec.get('cycle')
            if old and old['opened_at']<=now<old['opened_at']+auto.facts.WINDOW_SECONDS:
                cycle={'opened_at':old['opened_at'],'groups':list(old['groups'])}
            else:
                prior=old['opened_at'] if old else rec.get('last_cycle',0)
                _require(prior+rec['cadence_hours']*3600<=now)
                cycle={'opened_at':now,'groups':[]}
            identity=b['review']['group_sha256']
            _require(identity not in cycle['groups'] and len(cycle['groups'])<limit)
            cycle['groups'].append(identity)
    record_scope=_scope_for_record(scope)
    handoff._resolve(b['review']['checkpoint'],b['review']['group_id'],record_scope,policy_id)
    token=secrets.token_urlsafe(32)
    with store.transaction() as db:
        _require(_get(db,policy_id)==rec)
        row=_policy(db,policy_id)
        _require(row['actor_id']==rec['policy_actor'] and row['active']==1 and row['expires']>time.time()
                 and row['policy_version']==p.get('policy_version',auto.POLICY))
        if v2:
            _require(json.loads(row['allowed_axes'])==p['axes'] and row['max_atoms']==p['max_atoms']
                     and row['expires']==p['expires'])
        if cycle is not None:
            rec['cycle']=cycle
            _save(db,rec)
        db.execute('UPDATE integration_promotion_policies SET credential_hash=? WHERE policy_id=?',(digest(token),policy_id))
        # Same actual existing machine authority resolver, not a shadow policy.
        grant,r,_=auto._authority(db,token)
        _require(grant['policy_id']==policy_id and delivery._scope(r)==scope)
    return token


def _finish(store,policy_id,token,result):
    with store.transaction() as db:
        rec=_get(db,policy_id); row=_policy(db,policy_id)
        # Pause/revocation can invalidate the token while a batch was settling.
        if row['credential_hash']==digest(token):
            db.execute('UPDATE integration_promotion_policies SET credential_hash=? WHERE policy_id=?',
                       (digest(secrets.token_urlsafe(32)),policy_id))
        status=result.get('status','hold_or_denied')
        rec['last_cycle']=time.time(); rec['last_outcome']=status
        mutations=result.get('canonical_mutations',0)
        if status=='promoted_factual_increment':
            rec['promoted']+=1; rec['mutations']+=mutations
        elif status=='repeat_no_change':
            rec['replayed']+=1
            if rec['state']=='proof':
                # Existing engine returns repeat only for its exact committed
                # policy/import/batch receipt, including recovery after a lost
                # response between canonical commit and aggregate bookkeeping.
                rec['state']='proved'
                if (rec.get('portfolio_cadence_hours')==PORTFOLIO_CADENCE
                        and rec.get('portfolio_approval') and row['active']==1
                        and row['expires']>time.time()):
                    # The original exact portfolio decision included recurring
                    # use. Proof/replay is the machine QA condition, not a
                    # second owner task. A changed pin cannot arm recurrence.
                    try:
                        ready=rec['proposal']['pins']==_pins()
                    except PermissionError:
                        ready=False
                    if ready:
                        rec['state']='recurring';rec['cadence_hours']=PORTFOLIO_CADENCE
                        store.audit(db,'integration_control_portfolio_recurring',policy_id=policy_id,
                                    portfolio_approval=rec['portfolio_approval'])
        else:
            rec['held']+=1
        _save(db,rec)
        store.audit(db,'integration_control_cycle',policy_id=policy_id,status=status,
                    canonical_mutations=mutations if status=='promoted_factual_increment' else 0)
        # Do not return source decisions, private identifiers, credentials or raw evaluator messages.
        return {'status':('promoted' if status=='promoted_factual_increment' else
                          'replayed' if status=='repeat_no_change' else 'held'),
                'promoted_groups':int(status=='promoted_factual_increment'),
                'canonical_mutations':mutations if status=='promoted_factual_increment' else 0}


def submit(raw):
    """One signed complete group, no ambient browser authority; fail closed."""
    empty={'status':'hold_or_denied','promoted_groups':0,'canonical_mutations':0}
    if not _LOCK.acquire(blocking=False):
        return empty
    try:
        with _verified_bundle(raw) as b:
            p=b['review'];store=SecurityStore()
            with store.transaction() as db:
                rec=_get(db,p['policy_id'])
            if rec is None or rec['state']=='pending':
                result=_record_offer(store,b,rec)
                from . import integration_operator_commission as commission
                commission.activate_offer(store,b)
                return result
            token=_start(store,rec,b)
            result={'status':'hold_or_denied','canonical_mutations':0}
            try:
                result=handoff.run_reviewed_group(token,p['checkpoint'],p['group_id'])
            except (PermissionError,ValueError,OSError,sqlite3.Error):
                pass
            outcome=_finish(store,p['policy_id'],token,result)
            from . import integration_operator_commission as commission
            commission.refresh(store)
            return outcome
    except (delivery.DeliveryHold,InvalidSignature,PermissionError,OSError,ValueError,TypeError,
            KeyError,AttributeError,ArithmeticError,sqlite3.Error,auto.AdmissionHold,zipfile.BadZipFile):
        return empty
    finally:
        _LOCK.release()


def render(headers):
    actor=owner(headers)
    csrf=cookie_token(headers,CSRF_COOKIE)
    chunks=[];portfolio='';commissioning=''
    from . import integration_subject_commission as subjects
    try:
        plan=subjects.preview(headers)
        if plan['matched']:
            labels=''.join('<li>'+escape(' · '.join(item))+'</li>' for item in plan['subjects'])
            commissioning='<section><h2>Connect existing twins</h2><p>Approve the exact matched public identities once. This does not activate promotion or Source rights.</p><ul>'+labels+'</ul>'+form(PATH+'/bind-portfolio',csrf,f'<input type="hidden" name="plan" value="{plan["digest"]}">',f'Connect {plan["matched"]} existing twin lanes')+'</section>'
    except (PermissionError,ValueError,KeyError,TypeError,OSError):
        pass
    try:
        revocation=subjects.revocation_preview(headers)
        if revocation['count']:
            commissioning+=form(PATH+'/revoke-bindings',csrf,f'<input type="hidden" name="plan" value="{revocation["digest"]}">',f'Revoke {revocation["count"]} portfolio bindings')
    except (PermissionError,ValueError,KeyError,TypeError,OSError):
        pass
    try:
        ready=bool(_pins())
    except PermissionError:
        ready=False
    with SecurityStore().transaction() as db:
        if ready:
            try:
                eligible=_portfolio_candidates(db,actor,headers)
                if eligible:
                    plan=escape(_portfolio_digest(actor,eligible),quote=True)
                    portfolio=form(PATH+'/activate-portfolio',csrf,f'<input type="hidden" name="plan" value="{plan}">',
                                   f'Approve {len(eligible)} eligible policies and hourly recurrence after proof')
            except (PermissionError,ValueError,TypeError,KeyError,OSError):
                pass
        for row in db.execute('SELECT value FROM meta WHERE key LIKE ? ORDER BY key',(PREFIX+'%',)):
            rec=json.loads(row[0])
            if rec['scope']['owner_id']!=actor.user_id or rec['scope']['workspace_id']!=actor.workspace:
                continue
            try:
                _owner_scope(rec['scope'],headers)
            except PermissionError:
                continue
            p=rec['proposal']; state=rec['state']; title=escape(rec['scope']['enterprise_id'])
            expiry=datetime.fromtimestamp(p['expires'],timezone.utc).date().isoformat()
            fields=f'<input type="hidden" name="policy" value="{escape(rec["policy_id"],quote=True)}"><input type="hidden" name="plan" value="{escape(p["plan_digest"],quote=True)}">'
            axes=''.join('<li>'+escape(' · '.join(a))+'</li>' for a in p['axes'])
            cats=''.join('<li>'+escape(label+' · '+cat+' · '+rev[:12])+'</li>'
                         for label,values in p['categories'].items() for cat,rev in values)
            controls=''
            if state=='pending' and p['offer_expires']>time.time() and ready and p['pins']==_pins():
                controls=form(PATH+'/activate',csrf,fields,'Approve this exact policy and enable first proof')
            if state=='proved':
                controls+=form(PATH+'/recurring',csrf,fields+'<label>Minimum interval between cycles<select name="cadence"><option value="1">Hourly</option><option value="4">Every four hours</option><option value="24">Daily</option></select></label>','Enable recurring promotion')
            if state in ('proof','proved','recurring'):
                controls+=form(PATH+'/pause',csrf,fields,'Pause integration')
            if state=='paused':
                controls+=form(PATH+'/resume',csrf,fields,'Resume integration')
            if state not in ('pending','revoked'):
                controls+=form(PATH+'/revoke',csrf,fields,'Revoke standing authority')
            outcome={'awaiting_owner':'Awaiting owner approval','first_proof_pending':'Awaiting first proof',
                     'promoted_factual_increment':'New facts admitted','repeat_no_change':'Replay: no change'}.get(rec['last_outcome'],'Held for review')
            interval=rec.get('cadence_hours')
            cadence_label=f'Minimum interval: {interval} hours' if interval else 'Single proof mode'
            if p.get('policy_version') in auto.facts.STRUCTURED_POLICIES:
                cadence_label+=f" · {p['max_groups_per_cycle']} distinct groups per 10-minute cycle · {p['fact_lane']} facts"
            chunks.append(f'<section><h2>{title}</h2><p>Status: <strong>{escape(state)}</strong> · valid until {expiry} · group cap {p["max_atoms"]} facts</p>'
                          f'<p>Last outcome: {escape(outcome)} · {escape(cadence_label)}</p>'
                          f'<p>Promoted: {rec["promoted"]} · Held: {rec["held"]} · Replayed: {rec["replayed"]} · Canonical increments: {rec["mutations"]}</p>'
                          f'<details><summary>Approved measurement axes</summary><ul>{axes}</ul></details>'
                          f'<details><summary>Independent Source decisions (revision prefixes)</summary><ul>{cats}</ul></details>{controls}</section>')
    return page('Intelligence Integration Control Centre',
        '<p>One finite standing policy per exact owned twin and factual lane. Only complete, independently reviewed new facts within the exact approved factual lane may be appended. '
        'Source permissions, current revisions and conflict checks apply on every delivery.</p>'
        +('<p>Independent issuer trust pins configured.</p>' if ready else '<p><strong>HOLD:</strong> independent reviewer and Source trust anchors are not configured. No native promotion can run.</p>')
        +('<p>First proof and replay are required before recurring promotion. Priorities: certification gaps, industry breadth, freshness.</p>')
        +(('<p>Portfolio approval covers only the current reviewed scopes, exact approved axes and independently effective standing Source categories at the existing pin.</p>'+portfolio) if portfolio else '')
        +commissioning
        +(''.join(chunks) if chunks else '<p>No reviewed activation proposals for your authorised twins yet.</p>')
        +'<p><a href="/mundara/uk">Back to Groe</a></p>')
