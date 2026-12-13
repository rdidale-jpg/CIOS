"""One-time Flora Current owner binding, armed only by an approved release."""
from contextlib import closing
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import sqlite3
from tempfile import mkdtemp

from . import security_operator, supabase_identity
from .protected_storage import ProtectedJournal
from .security_store import SecurityStore, canonical, digest

ARM = 'FLORA_MUNDARA_OWNER_COMMISSION'
SERVICE = 'srv-d97unhbtqb8s739huf1g'
ORIGIN = 'https://flora-current.onrender.com'
DATA_ROOT = Path('/var/data/flora')
SUBJECT_DIGEST = '69fc9e2bff41ec00e05f15d058bad0f741ddecad238565650c01dab2cc45e2a8'
USER = 'mundara-owner'
WORKSPACE = 'mundara-owner-workspace'
RECEIPT = 'mundara:owner-commissioning:v1'
BINDING = dict(user_id=USER, workspace_id=WORKSPACE, roles=['cios_owner'],
               enterprise_ids=['workspace:all'], recovery_grant=False)


def _approval(raw, issuer, commit):
    plan = json.loads(raw)
    if (not isinstance(plan, dict)
            or set(plan) != {'commit', 'issuer', 'subject', 'user', 'workspace', 'action', 'approval', 'expires'}
            or (plan['commit'], plan['issuer'], plan['user'], plan['workspace']) != (commit, issuer, USER, WORKSPACE)
            or digest(supabase_identity.uuid(plan['subject'])) != SUBJECT_DIGEST
            or plan['action'] not in ('activate', 'rollback')
            or not isinstance(plan['approval'], str) or not re.fullmatch(r'[A-Za-z0-9._-]{1,100}', plan['approval'])
            or type(plan['expires']) is not int):
        raise PermissionError('Exact owner commissioning approval required')
    return plan


def _audit_chain(db):
    previous = ''
    for stamp, event, payload, predecessor, value in db.execute(
            'SELECT at,event,payload,previous,digest FROM audit ORDER BY seq'):
        if predecessor != previous or value != digest(canonical([stamp, event, payload, previous])):
            raise ValueError('Authority audit chain cannot be verified')
        previous = value


def _backup(store, folder):
    """Use a second read connection while the authority writer lock is held."""
    target = folder / 'authority.before.sqlite3'
    fd = os.open(target, os.O_CREAT | os.O_EXCL | os.O_WRONLY | os.O_NOFOLLOW, 0o600)
    os.close(fd)
    with closing(sqlite3.connect(store.path.as_uri() + '?mode=ro', uri=True, timeout=5)) as source:
        with closing(sqlite3.connect(target)) as copy:
            source.backup(copy)
    with target.open('rb') as saved:
        os.fsync(saved.fileno())
        checksum = sha256()
        for block in iter(lambda: saved.read(1024*1024), b''):
            checksum.update(block)
    with closing(sqlite3.connect(target.as_uri() + '?mode=ro', uri=True)) as reopened:
        if (reopened.execute('PRAGMA integrity_check').fetchall() != [('ok',)]
                or reopened.execute("SELECT value FROM meta WHERE key='schema'").fetchone() != ('1',)
                or reopened.execute('PRAGMA foreign_key_check').fetchone()):
            raise ValueError('Authority backup cannot be verified')
        _audit_chain(reopened)
    for directory in (folder, store.path.parent):
        fd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)
    return checksum.hexdigest()


def _membership(db):
    row = db.execute(
        'SELECT active,recovery,roles,enterprises FROM memberships WHERE user_id=? AND workspace_id=?',
        (USER, WORKSPACE)).fetchone()
    if row and (row['active'] != 1 or row['recovery'] != 0
                or json.loads(row['roles']) != BINDING['roles']
                or json.loads(row['enterprises']) != BINDING['enterprise_ids']):
        raise PermissionError('Existing owner membership conflicts')
    return row


def _existing_binding(db, issuer, subject):
    wanted = supabase_identity.binding_key(issuer, subject)
    found = None
    for key, raw in db.execute("SELECT key,value FROM meta WHERE key LIKE 'supabase:binding:%'"):
        row = json.loads(raw)
        if key == wanted:
            if (row['issuer'], row['subject'], row['user_id']) != (issuer, subject, USER):
                raise PermissionError('Existing identity conflicts')
            found = row
        elif row['user_id'] == USER or (row['issuer'], row['subject']) == (issuer, subject):
            raise PermissionError('Existing identity conflicts')
    return found


def _create_membership(store, folder, approval):
    snapshot = folder / 'evidence'
    snapshot.mkdir(mode=0o700)
    security_operator.private_json(snapshot / 'approved-owner.json', BINDING)
    evidence = security_operator.reconcile(snapshot)
    plan = security_operator.plan(store, snapshot, dict(
        approved=True, operator='mundara-release', approval_reference=approval,
        snapshot_digest=digest(canonical(evidence)), evidence=evidence['files'], bindings=[BINDING]))
    security_operator.apply(store, snapshot, plan, plan['digest'])


def _apply(store, plan):
    issuer, subject, action = plan['issuer'], plan['subject'], plan['action']
    store._private()
    if ProtectedJournal(store).path.exists():
        raise PermissionError('Authority recovery must be completed before commissioning')
    with store.transaction() as db:
        previous = db.execute('SELECT value FROM meta WHERE key=?', (RECEIPT,)).fetchone()
        prior = json.loads(previous[0]) if previous else None
        row = _existing_binding(db, issuer, subject)
        membership = _membership(db)
        principal = db.execute('SELECT enabled FROM principals WHERE user_id=?', (USER,)).fetchone()
        if principal and not principal['enabled']:
            raise PermissionError('Existing owner principal is disabled')
        if prior:
            if prior['issuer'] != issuer or not principal or not membership or not row:
                raise PermissionError('Commissioned identity no longer matches')
            if not db.execute('SELECT 1 FROM audit WHERE digest=?', (prior['audit'],)).fetchone():
                raise PermissionError('Commissioning audit is missing')
            if action == 'activate' or prior['state'] == 'rolled_back':
                if row['active'] is not (prior['state'] == 'active'):
                    raise PermissionError('Commissioned identity was changed')
                return prior
            if not prior['introduced'] or row['active'] is not True:
                raise PermissionError('Existing owner linkage cannot be rolled back by commissioning')
        elif action != 'activate' or (row and (row['active'] is not True or not principal or not membership)):
            raise PermissionError('Owner link is missing, revoked or conflicting')
        if datetime.now(timezone.utc).timestamp() >= plan['expires']:
            raise PermissionError('Owner commissioning approval has expired')

        folder = Path(mkdtemp(prefix='owner-commission-', dir=store.path.parent))
        backup = _backup(store, folder)
        if not membership:
            if principal or db.execute('SELECT 1 FROM memberships WHERE workspace_id=?', (WORKSPACE,)).fetchone():
                raise PermissionError('Owner workspace already exists without the approved binding')
            _create_membership(store, folder, plan['approval'])
        proposal = dict(issuer=issuer, subject=subject, user_id=USER, operator='mundara-release',
                        approval_reference=plan['approval'], active=action=='activate')
        if not row or action == 'rollback':
            supabase_identity.bind_offline(store, proposal, digest(canonical(proposal)))
        result = dict(issuer=issuer, state='active' if action=='activate' else 'rolled_back',
                      introduced=not row if prior is None else prior['introduced'], backup=backup, backup_directory=folder.name)
        result['audit'] = store.audit(db, 'mundara_owner_commissioning', action=action,
                                     approval_reference=plan['approval'], backup_sha256=backup)
        db.execute('INSERT OR REPLACE INTO meta VALUES(?,?)', (RECEIPT, canonical(result)))
        return result


def run_if_armed(storage, *, pilot_requested):
    raw = os.getenv(ARM)
    if raw is None or raw == "disabled":
        return
    try:
        from .blueprint_import.runtime_proof import _repository_commit
        commit = _repository_commit()
        store = SecurityStore()
        if (not storage.get('ready') or not storage.get('durable') or pilot_requested or len(raw) > 2048
                or os.getenv('RENDER_SERVICE_ID') != SERVICE or os.getenv('FLORA_PUBLIC_ORIGIN') != ORIGIN
                or store.path != DATA_ROOT / 'security' / 'authority.sqlite3'
                or not re.fullmatch(r'[a-f0-9]{40}', commit)
                or os.getenv('RENDER_GIT_COMMIT') != commit or not supabase_identity.selected()):
            raise PermissionError('Owner release environment differs')
        mounts = Path('/proc/self/mountinfo').read_text().splitlines()
        if not any(line.split()[4:5] == [str(DATA_ROOT)] for line in mounts):
            raise PermissionError('The approved Render disk is not mounted')
        plan = _approval(raw, supabase_identity.Provider.configured().issuer, commit)
        result = _apply(store, plan)
    except (OSError, ValueError, PermissionError, KeyError, TypeError, sqlite3.Error):
        print('{"event":"mundara_owner_commissioning","state":"held"}', flush=True)
        raise SystemExit(1) from None
    print(canonical({'event': 'mundara_owner_commissioning', 'state': result['state'],
                     'audit': result['audit'], 'backup': result['backup']}), flush=True)
