"""Offline integration-policy provisioning for an independently approved scope.

Uses the existing protected authority store. No runtime migration, HTTP
route, human principal, ACL, Source right, canonical write or scheduler.
Only a deployment operator with an independently reviewed exact owner
manifest may apply; this module does not establish that approval.
"""
from __future__ import annotations

from pathlib import Path
import json
import math
import os
import stat
import secrets
import time

from .access import CANONICAL_OWNER_ROLES
from .blueprint_import import automatic_promotion as auto
from .enterprise_canvas.access import EnterpriseCanvasAccessRepository
from .security_store import SecurityStore, canonical, digest
from .security_operator import private_json
from .storage import data_root

SCHEMA_KEY = 'integration_promotion_schema'
SCHEMA_VERSION = '1'
POLICIES = """CREATE TABLE integration_promotion_policies (
policy_id TEXT PRIMARY KEY, actor_id TEXT NOT NULL, credential_hash TEXT UNIQUE NOT NULL,
owner_id TEXT NOT NULL, owner_version INTEGER NOT NULL, membership_id TEXT NOT NULL,
membership_version INTEGER NOT NULL, workspace_id TEXT NOT NULL, enterprise_id TEXT NOT NULL,
operation TEXT NOT NULL, policy_version TEXT NOT NULL, not_before REAL NOT NULL,
expires REAL NOT NULL, active INTEGER NOT NULL CHECK(active IN (0,1)), max_atoms INTEGER NOT NULL,
resource_sha256 TEXT NOT NULL, allowed_axes TEXT NOT NULL)"""
RECEIPTS = """CREATE TABLE integration_promotion_receipts (
policy_id TEXT NOT NULL REFERENCES integration_promotion_policies(policy_id), import_run_id TEXT NOT NULL,
batch_sha256 TEXT NOT NULL, result TEXT NOT NULL, PRIMARY KEY(policy_id,import_run_id))"""
FIELDS = {'policy_id','actor_id','owner_id','workspace_id','enterprise_id','operation','policy_version',
          'not_before','expires','max_atoms','allowed_axes','approval_reference','operator','approved'}
DENIED = 'Exact independently approved integration policy required'


def _environment(store, expected_root, quiesced):
    # An explicit operator attestation and existing store must describe
    # the same deployment data root as the resource ACL repository.
    root=Path(expected_root).resolve(strict=True)
    if quiesced is not True or root!=data_root().resolve(strict=True) or store.path.absolute()!=SecurityStore().path.absolute():
        raise PermissionError(DENIED)
    return str(root)


def _tables(db):
    found={r['name']:r['sql'] for r in db.execute(
        "SELECT name,sql FROM sqlite_master WHERE type='table' AND name IN ('integration_promotion_policies','integration_promotion_receipts')")}
    marker=db.execute('SELECT value FROM meta WHERE key=?',(SCHEMA_KEY,)).fetchone()
    if not found and marker is None:
        return 'absent'
    if found=={'integration_promotion_policies':POLICIES,'integration_promotion_receipts':RECEIPTS} and marker and marker[0]==SCHEMA_VERSION:
        return 'current'
    raise PermissionError('Unrecognised integration authority schema; recovery review required')


def _scope(db,m):
    if (set(m)!=FIELDS or m['approved'] is not True or
            not all(auto._id(m[k]) for k in ('policy_id','actor_id','owner_id','workspace_id','enterprise_id','approval_reference','operator')) or
            m['actor_id']==m['owner_id'] or m['operation']!=auto.OPERATION or m['policy_version'] not in {auto.POLICY,*auto.facts.STRUCTURED_POLICIES} or
            db.execute('SELECT 1 FROM principals WHERE user_id=?',(m['actor_id'],)).fetchone() or
            type(m['max_atoms']) is not int or not 1<=m['max_atoms']<=auto.MAX_ATOMS):
        raise PermissionError(DENIED)
    now=time.time()
    if (any(type(m[k]) not in (int,float) or not math.isfinite(m[k]) for k in ('not_before','expires'))
            or not m['not_before']<=now<m['expires'] or m['expires']-m['not_before']>auto.MAX_SECONDS):
        raise PermissionError(DENIED)
    axes=m['allowed_axes']
    if (not isinstance(axes,list) or not 1<=len(axes)<=100 or any(
        not isinstance(a,list) or len(a)!=5 or not all(isinstance(v,str) and 0<len(v)<=300 and '*' not in v for v in a)
        or not auto.facts.allowed_axis(a,m['policy_version']) for a in axes)
        or len({tuple(a) for a in axes})!=len(axes)):
        raise PermissionError(DENIED)
    if m['policy_version']==auto.facts.JOINT_POLICY and not auto.facts.allowed_lanes(axes,m['policy_version'],'mixed'):
        raise PermissionError(DENIED)
    owner=db.execute('SELECT * FROM principals WHERE user_id=? AND enabled=1',(m['owner_id'],)).fetchone()
    mem=db.execute('SELECT * FROM memberships WHERE user_id=? AND workspace_id=? AND active=1',(m['owner_id'],m['workspace_id'])).fetchone()
    if (not owner or not mem or not set(json.loads(mem['roles']))&CANONICAL_OWNER_ROLES):
        raise PermissionError(DENIED)
    allowed=set(json.loads(mem['enterprises']))
    if m['enterprise_id'] not in allowed and allowed!={'workspace:all'}: raise PermissionError(DENIED)
    records=[r for r in EnterpriseCanvasAccessRepository().list() if r.enterprise_id==m['enterprise_id']]
    if len(records)!=1: raise PermissionError(DENIED)
    r=records[0];acl=[a for a in r.acl if a.get('principal_id')==m['owner_id']]
    if (r.workspace_id!=m['workspace_id'] or r.owner_account!=m['owner_id'] or len(acl)!=1
            or acl[0].get('role')!='owner' or not acl[0].get('grant_source')):
        raise PermissionError(DENIED)
    return {'owner_version':owner['version'],'membership_id':mem['membership_id'],
            'membership_version':mem['version'],'resource_sha256':digest(canonical(r.to_dict()))}


def _proposal(db,manifest,root):
    if manifest.get('policy_version') != auto.POLICY: raise PermissionError(DENIED)
    schema=_tables(db)
    scope=_scope(db,manifest)
    if schema=='current' and db.execute('SELECT 1 FROM integration_promotion_policies WHERE policy_id=? OR actor_id=?',
                                        (manifest['policy_id'],manifest['actor_id'])).fetchone():
        raise PermissionError('Policy or machine actor already exists; no implicit renewal')
    body={'manifest':manifest,'data_root':root,'schema_state':schema,'scope':scope,
          'generation':db.execute("SELECT value FROM meta WHERE key='generation'").fetchone()[0]}
    return body|{'digest':digest(canonical(body))}


def plan(store,manifest,*,expected_root,quiesced=False):
    """Produce a private, read-only exact prospective plan; no credential."""
    root=_environment(store,expected_root,quiesced)
    with store.transaction() as db:
        return _proposal(db,manifest,root)


def _confirm(proposed,confirmation):
    body={k:v for k,v in proposed.items() if k!='digest'}
    if not isinstance(confirmation,str) or proposed.get('digest')!=confirmation or digest(canonical(body))!=confirmation:
        raise PermissionError('Confirm the independently reviewed exact plan digest')


def apply(store,proposed,confirmation,output,*,expected_root,quiesced=False):
    """Offline-only exact plan application and one-time private delivery.

    The independent release and owner decision are operational prerequisites.
    The token is delivered to a new mode-0600 file; the authority database and
    audit retain only its digest. This grant does not resolve Source eligibility.
    """
    _confirm(proposed,confirmation)
    root=_environment(store,expected_root,quiesced)
    output=Path(output)
    # Delivery must not be in canonical storage, or overwrite an existing file.
    absolute=output.resolve(strict=False)
    parent=output.parent.resolve(strict=True)
    info=parent.stat()
    if (absolute.is_relative_to(Path(root)) or output.exists() or output.is_symlink()
            or not stat.S_ISDIR(info.st_mode) or info.st_uid!=os.geteuid() or info.st_mode&0o077
            or parent!=output.parent.absolute()):
        raise PermissionError('Separate unused private credential-delivery file required')
    created=False
    token=secrets.token_urlsafe(32)
    try:
        with store.transaction() as db:
            if _proposal(db,proposed['manifest'],root)!=proposed:
                raise PermissionError('Stale integration policy plan')
            m=proposed['manifest'];s=proposed['scope']
            if proposed['schema_state']=='absent':
                db.execute(POLICIES);db.execute(RECEIPTS)
                db.execute('INSERT INTO meta(key,value) VALUES (?,?)',(SCHEMA_KEY,SCHEMA_VERSION))
            if db.execute('SELECT 1 FROM tokens WHERE hash=?',(digest(token),)).fetchone():
                raise PermissionError('Credential collision')
            spec={k:m[k] for k in ('policy_id','actor_id','owner_id','workspace_id','enterprise_id','operation',
                                    'policy_version','not_before','expires','max_atoms')}
            spec.update(s,credential_hash=digest(token),active=1,allowed_axes=canonical(m['allowed_axes']))
            db.execute('INSERT INTO integration_promotion_policies ('+','.join(spec)+') VALUES ('+
                       ','.join('?' for _ in spec)+')',tuple(spec.values()))
            audit=store.audit(db,'integration_policy_provisioned',policy_id=m['policy_id'],actor_id=m['actor_id'],
                owner_id=m['owner_id'],workspace_id=m['workspace_id'],enterprise_id=m['enterprise_id'],
                operation=m['operation'],plan_digest=confirmation,operator=m['operator'],
                approval_reference=m['approval_reference'],expires=m['expires'])
            # The file either contains the one-time opaque secret or is removed
            # on a failed transaction. No secret is returned or logged.
            private_json(output,{'policy_id':m['policy_id'],'credential':token});created=True
            db.execute("UPDATE meta SET value=CAST(value AS INTEGER)+1 WHERE key='generation'")
            receipt={'policy_id':m['policy_id'],'plan_digest':confirmation,'audit_digest':audit,
                     'source_permission_established':False,'canonical_admission_performed':False}
        return receipt
    except BaseException:
        if created: output.unlink(missing_ok=True)
        raise


def plan_revocation(store,policy_id,operator,approval_reference,*,expected_root,quiesced=False):
    root=_environment(store,expected_root,quiesced)
    if not all(auto._id(x) for x in (policy_id,operator,approval_reference)):raise PermissionError(DENIED)
    with store.transaction() as db:
        if _tables(db)!='current':raise PermissionError(DENIED)
        row=db.execute('SELECT * FROM integration_promotion_policies WHERE policy_id=?',(policy_id,)).fetchone()
        if not row or row['active']!=1:raise PermissionError(DENIED)
        body={'policy_id':policy_id,'operator':operator,'approval_reference':approval_reference,'data_root':root,
              'policy_fingerprint':digest(canonical(dict(row))),
              'generation':db.execute("SELECT value FROM meta WHERE key='generation'").fetchone()[0]}
        return body|{'digest':digest(canonical(body))}


def revoke(store,proposed,confirmation,*,expected_root,quiesced=False):
    _confirm(proposed,confirmation)
    _environment(store,expected_root,quiesced)
    with store.transaction() as db:
        if plan_revocation(store,proposed['policy_id'],proposed['operator'],proposed['approval_reference'],
            expected_root=expected_root,quiesced=quiesced)!=proposed:
            raise PermissionError('Stale policy revocation plan')
        db.execute('UPDATE integration_promotion_policies SET active=0 WHERE policy_id=?',(proposed['policy_id'],))
        db.execute("UPDATE meta SET value=CAST(value AS INTEGER)+1 WHERE key='generation'")
        audit=store.audit(db,'integration_policy_revoked',policy_id=proposed['policy_id'],
            operator=proposed['operator'],approval_reference=proposed['approval_reference'],plan_digest=confirmation)
        return {'policy_id':proposed['policy_id'],'revoked':True,'audit_digest':audit}
