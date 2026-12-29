"""LI-4 candidate internal worker; disabled without existing exact machine grant.

No HTTP route, credentials, grant creation, migration, scheduling or promotion.
This module will be inert on existing stores: the separately reviewed operator
migration and provisioning are NOT implemented or authorised by it.
"""
from collections import Counter
from hashlib import sha256
import json
import math
import re
import sqlite3
import time

from ..access import CANONICAL_OWNER_ROLES
from ..enterprise_canvas.access import EnterpriseCanvasAccessRepository
from ..security_store import SecurityStore, canonical, digest
from ..research_intelligence.source_lifecycle import current_revisions, revision_dependencies
from .claim_reconciliation import claim_key
from .integration_review import _source_current
from .integration_source_gate import resolve_complete_group
from .twin_inventory import fingerprints, _slice_for_authorized_record, _compare_scoped

OPERATION = 'integration.reconcile'
ID = re.compile(r'[A-Za-z0-9][A-Za-z0-9_-]{0,127}')
HEX = re.compile(r'[0-9a-f]{64}')
COMMIT = re.compile(r'[0-9a-f]{40}')
TOKEN = re.compile(r'[A-Za-z0-9_-]{43}')
MAX_GRANT_SECONDS = 86400
DENIED = 'Integration authority unavailable'


def _sha(value):
    raw = json.dumps(value, ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
    if len(raw)>262144:
        raise ValueError('Unbounded batch')
    return sha256(raw).hexdigest()


def _exact_id(value):
    return isinstance(value,str) and bool(ID.fullmatch(value)) and value!='workspace-all'


def _dependency_set(rows):
    if not isinstance(rows,list) or not rows:
        raise ValueError('Missing document dependencies')
    out=set()
    for row in rows:
        if (not isinstance(row,dict) or set(row)!={'url','sha256'} or
                not isinstance(row['url'],str) or not row['url'].startswith('https://')
                or not isinstance(row['sha256'],str) or not HEX.fullmatch(row['sha256'])):
            raise ValueError('Invalid document dependency')
        key=(row['url'],row['sha256'])
        if key in out:
            raise ValueError('Repeated document dependency')
        out.add(key)
    return out


def _binding(batch):
    if (not isinstance(batch,dict) or set(batch)!={'checkpoint','enterprise_id','workspace_id',
            'group_id','group_sha256','dependencies','candidates'}):
        raise ValueError('Malformed exact batch')
    if not all(_exact_id(batch[k]) for k in ('enterprise_id','workspace_id','group_id')):
        raise ValueError('Invalid exact resource binding')
    if (not isinstance(batch['checkpoint'],str) or not COMMIT.fullmatch(batch['checkpoint'])
            or not isinstance(batch['group_sha256'],str) or not HEX.fullmatch(batch['group_sha256'])):
        raise ValueError('Invalid immutable research binding')
    dep=_dependency_set(batch['dependencies'])
    if not isinstance(batch['candidates'],list) or not 1<=len(batch['candidates'])<=100:
        raise ValueError('Bounded complete group required')
    seen=set()
    for row in batch['candidates']:
        if (not isinstance(row,dict) or set(row)!={'candidate_id','claim'} or
            not _exact_id(row['candidate_id']) or row['candidate_id'] in seen or not isinstance(row['claim'],dict)):
            raise ValueError('Malformed or repeated claim')
        seen.add(row['candidate_id'])
    return _sha(batch),dep


def _verified_grant(db, credential, batch, batch_sha):
    # No human session token, cookie, caller-supplied Context, role or grant
    # object is accepted. A separate random internal credential is required.
    if not isinstance(credential,str) or not TOKEN.fullmatch(credential):
        raise PermissionError(DENIED)
    token_hash=digest(credential)
    if db.execute('SELECT 1 FROM tokens WHERE hash=?',(token_hash,)).fetchone():
        raise PermissionError(DENIED)
    # Absence of the candidate table in existing stores is an explicit deny.
    rows=db.execute('SELECT * FROM integration_worker_grants WHERE credential_hash=?',(token_hash,)).fetchall()
    if len(rows)!=1:
        raise PermissionError(DENIED)
    grant=rows[0]
    now=time.time()
    if (grant['active']!=1 or grant['consumed']!=0 or grant['operation']!=OPERATION or
            any(not _exact_id(grant[k]) for k in ('actor_id','grant_id','owner_id','workspace_id','enterprise_id')) or
            db.execute('SELECT 1 FROM principals WHERE user_id=?',(grant['actor_id'],)).fetchone() or
            not math.isfinite(grant['not_before']) or not math.isfinite(grant['expires']) or
            not grant['not_before']<=now<grant['expires'] or grant['expires']-grant['not_before']>MAX_GRANT_SECONDS or
            grant['checkpoint']!=batch['checkpoint'] or grant['batch_sha256']!=batch_sha or
            grant['workspace_id']!=batch['workspace_id'] or grant['enterprise_id']!=batch['enterprise_id']):
        raise PermissionError(DENIED)
    # Owner remains enabled, active, membership/owner version unchanged.
    owner=db.execute('SELECT * FROM principals WHERE user_id=? AND enabled=1',(grant['owner_id'],)).fetchone()
    membership=db.execute('SELECT * FROM memberships WHERE user_id=? AND workspace_id=? AND active=1',
                          (grant['owner_id'],grant['workspace_id'])).fetchone()
    if (not owner or not membership or owner['version']!=grant['owner_version'] or
            membership['version']!=grant['membership_version'] or
            membership['membership_id']!=grant['membership_id']):
        raise PermissionError(DENIED)
    roles=set(json.loads(membership['roles']))
    ids=set(json.loads(membership['enterprises']))
    if not roles & CANONICAL_OWNER_ROLES or not (grant['enterprise_id'] in ids or ids=={'workspace:all'}):
        raise PermissionError(DENIED)
    # Do not infer the resource from a route, canvas ID, alias or fuzzy label.
    records=[r for r in EnterpriseCanvasAccessRepository().list() if r.enterprise_id==grant['enterprise_id']]
    if len(records)!=1:
        raise PermissionError(DENIED)
    record=records[0]
    entries=[entry for entry in record.acl if entry.get('principal_id')==grant['owner_id']]
    if (record.workspace_id!=grant['workspace_id'] or record.owner_account!=grant['owner_id'] or
            len(entries)!=1 or entries[0].get('role')!='owner' or not entries[0].get('grant_source') or
            grant['resource_sha256']!=digest(canonical(record.to_dict()))):
        raise PermissionError(DENIED)
    return grant,record


def _all_current(deps,current):
    return all({rev for locator,rev in current if locator==url}=={sha} for url,sha in deps)


def _group_review(batch, dependencies, record):
    # Whole-group lifecycle and semantic binding before any inventory read.
    current=current_revisions()  # strict owned state, no published fallback
    if not _all_current(dependencies,current):
        return 'hold_group_source_revision',Counter()
    claims=[]
    for row in batch['candidates']:
        claim=row['claim']
        try:
            lineage=claim['dot_lineage']
            key,_=claim_key(claim)
            fingerprints(claim)
            claim_deps=_dependency_set(revision_dependencies(claim))
            if (lineage.get('dot_checkpoint')!=batch['checkpoint'] or
                lineage.get('dot_group_id')!=batch['group_id'] or
                lineage.get('dot_group_sha256')!=batch['group_sha256'] or
                key[0]!=record.enterprise_id or not claim_deps<=dependencies or
                claim.get('contradicts_evidence_id') or
                claim.get('contradiction_state') in ('open','unresolved','conflict') or
                not _source_current(claim,current)):
                return 'hold_group_untyped_or_unbound',Counter()
        except (ValueError,KeyError,TypeError,AttributeError,ArithmeticError):
            return 'hold_group_untyped_or_unbound',Counter()
        claims.append(claim)
    operation_proof=resolve_complete_group(_sha(batch),dependencies)
    if operation_proof is None:
        return 'hold_source_operation_not_established',Counter()
    scoped=_slice_for_authorized_record(record)
    compared=_compare_scoped(scoped,claims)
    if len(compared)!=len(claims):
        raise PermissionError(DENIED)
    if current_revisions()!=current:
        return 'hold_source_state_changed',Counter()
    if resolve_complete_group(_sha(batch),dependencies)!=operation_proof:
        return 'hold_source_operation_changed',Counter()
    counts=Counter(r['disposition'] for r in compared)
    # A completed review is not admission, certification or publication.
    return 'advisory_comparison_only_pending_independent_acceptance',counts


def reconcile_group(credential,batch):
    """Internal read-only comparison; result must stay inside Groe."""
    try:
        batch_sha,deps=_binding(batch)
        # Freeze a canonical snapshot so a mutable caller cannot alter the
        # reviewed object during authority or inventory operations.
        batch=json.loads(json.dumps(batch,allow_nan=False))
        if _sha(batch)!=batch_sha:
            raise PermissionError(DENIED)
        store=SecurityStore()
        with store.transaction() as db:
            grant,record=_verified_grant(db,credential,batch,batch_sha)
            status,counts=_group_review(batch,deps,record)
            final_grant,final_record=_verified_grant(db,credential,batch,batch_sha)
            if dict(grant)!=dict(final_grant) or record!=final_record:
                raise PermissionError(DENIED)
            # Single-use reviewed batch ticket, not a new user approval.
            if db.execute('UPDATE integration_worker_grants SET consumed=1 WHERE grant_id=? AND consumed=0',
                          (grant['grant_id'],)).rowcount!=1:
                raise PermissionError(DENIED)
            store.audit(db,'integration_reconciliation_review',actor_id=grant['actor_id'],
                        grant_id=grant['grant_id'],operation=OPERATION,disposition=status,
                        batch_sha256=batch_sha,workspace_id=grant['workspace_id'],
                        enterprise_id=grant['enterprise_id'])
            return {'scope':'private_internal_advisory_only','group_disposition':status,
                    'comparison_counts':dict(counts),'source_approval':False,
                    'canonical_admission_allowed':False,'certification_allowed':False}
    except (OSError,sqlite3.Error,ValueError,TypeError,KeyError,AttributeError,PermissionError,ArithmeticError):
        # Do not expose existence, exact scope, credential details or data store.
        raise PermissionError(DENIED) from None
