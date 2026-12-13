"""Private startup diagnostics for the failed owner commissioning release."""
from contextlib import closing
from datetime import datetime
import json
import os
from pathlib import Path
import re
import sqlite3

from . import mundara_owner_commissioning as owner
from . import supabase_identity
from .blueprint_import.runtime_proof import _repository_commit
from .protected_storage import ProtectedJournal
from .security_store import SecurityStore, canonical

FLAG = 'FLORA_MUNDARA_COMMISSION_PREFLIGHT'
FAILED_SHA = '92f173ef65a8f1ef93fcf49727c11bc24f272fc6'
ATTEMPT = datetime.fromisoformat('2026-12-13T21:43:40.381693+00:00').timestamp()
CATEGORIES = (
    'release_service_identity', 'runtime_environment', 'supabase_configuration_issuer',
    'approval_manifest', 'persistent_storage_authority', 'owner_principal_workspace',
    'identity_conflict_revocation', 'database_integrity_audit', 'commissioning_receipts', 'backup_artifacts',
)


def _check(result, key, passed, reason):
    result[key] = {'status': 'PASS' if passed else 'FAIL', 'code': reason}


def _filesystem(storage, store):
    if (not storage.get('ready') or not storage.get('durable')
            or store.path != owner.DATA_ROOT / 'security' / 'authority.sqlite3'):
        return 'storage_or_authority_path_mismatch'
    if not any(row.split()[4:5] == [str(owner.DATA_ROOT)]
               for row in Path('/proc/self/mountinfo').read_text().splitlines()):
        return 'approved_disk_not_mounted'
    store._private()
    if ProtectedJournal(store).path.exists():
        return 'protected_recovery_pending'
    if _sidecars(store.path):
        return 'sqlite_sidecars_present'
    return 'authority_path_ready'


def _sidecars(path):
    return any(os.path.lexists(str(path)+suffix) for suffix in ('-wal', '-shm', '-journal'))


def _signature(path):
    info = path.stat()
    return (info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns)


def _authority(db, result, plan):
    complete = (db.execute('PRAGMA integrity_check').fetchall() == [('ok',)]
                and db.execute("SELECT value FROM meta WHERE key='schema'").fetchone() == ('1',)
                and db.execute('PRAGMA foreign_key_check').fetchone() is None)
    _check(result, 'database_integrity_audit', complete, 'integrity_schema_or_foreign_keys_failed' if not complete else 'integrity_ok')
    if not complete:
        return
    try:
        owner._audit_chain(db)
    except ValueError:
        _check(result, 'database_integrity_audit', False, 'audit_chain_invalid')
        return
    _check(result, 'database_integrity_audit', True, 'integrity_and_audit_valid')

    db.row_factory = sqlite3.Row
    principal = db.execute('SELECT enabled FROM principals WHERE user_id=?', (owner.USER,)).fetchone()
    try:
        membership = owner._membership(db)
        occupied = db.execute('SELECT 1 FROM memberships WHERE workspace_id=?', (owner.WORKSPACE,)).fetchone()
        if principal and not principal['enabled']:
            _check(result, 'owner_principal_workspace', False, 'owner_principal_disabled')
        elif not membership and (principal or occupied):
            _check(result, 'owner_principal_workspace', False, 'owner_workspace_exists_without_approved_binding')
        else:
            _check(result, 'owner_principal_workspace', True,
                   'exact_membership_present' if membership else 'approved_identity_and_workspace_absent')
    except (ValueError, PermissionError, TypeError):
        membership = None
        _check(result, 'owner_principal_workspace', False, 'owner_membership_conflicts')

    row = None
    if plan is not None:
        try:
            row = owner._existing_binding(db, plan['issuer'], plan['subject'])
            valid = not row or (row['active'] is True and principal is not None and membership is not None)
            _check(result, 'identity_conflict_revocation', valid,
                   'no_conflict' if valid else 'link_revoked_or_missing_authority')
        except (ValueError, TypeError, KeyError, PermissionError):
            _check(result, 'identity_conflict_revocation', False, 'identity_binding_conflict_or_invalid')

    receipt = db.execute('SELECT value FROM meta WHERE key=?', (owner.RECEIPT,)).fetchone()
    audit = db.execute("""SELECT event,payload,digest FROM audit
        WHERE event IN ('mundara_owner_commissioning','bootstrap_applied','supabase_binding_reviewed')""").fetchall()
    related = [(a['event'], a['digest']) for a in audit
               if plan and json.loads(a['payload']).get('approval_reference') == plan['approval']]
    final = {value for event, value in related if event == 'mundara_owner_commissioning'}
    if plan is None:
        _check(result, 'commissioning_receipts', False, 'manifest_required_for_attempt_attribution')
    elif receipt:
        saved = json.loads(receipt[0])
        verified = (saved['audit'] in final and saved['issuer'] == plan['issuer']
                    and saved['state'] in ('active', 'rolled_back') and row is not None
                    and row['active'] is (saved['state'] == 'active')
                    and bool(principal and principal['enabled'] and membership))
        _check(result, 'commissioning_receipts', verified,
               'previous_transaction_committed' if verified else 'receipt_audit_or_binding_mismatch')
    else:
        _check(result, 'commissioning_receipts', not related,
               'no_attempt_receipt_or_audit' if not related else 'attempt_audit_without_completion_receipt')


def _session_key_valid():
    from cryptography.fernet import Fernet
    try:
        Fernet(os.getenv('FLORA_SUPABASE_SESSION_KEY', '').encode('ascii'))
    except (ValueError, UnicodeError):
        return False
    return True


def inspect(storage, *, pilot_requested, raw):
    result = {key: {'status': 'FAIL', 'code': 'prerequisite_unavailable'} for key in CATEGORIES}
    commit = _repository_commit()
    release_checks = {
        'repository_sha_valid': bool(re.fullmatch(r'[a-f0-9]{40}', commit)),
        'render_sha_matches': os.getenv('RENDER_GIT_COMMIT') == commit,
        'service_id_matches': os.getenv('RENDER_SERVICE_ID') == owner.SERVICE,
    }
    release_ok = all(release_checks.values())
    _check(result, 'release_service_identity', release_ok, 'exact_release_and_service' if release_ok else 'release_or_service_mismatch')
    result['release_service_identity']['checks'] = release_checks
    runtime_checks = {
        'pilot_disabled': not pilot_requested,
        'public_origin_matches': os.getenv('FLORA_PUBLIC_ORIGIN') == owner.ORIGIN,
        'provider_is_local': os.getenv('FLORA_AUTH_PROVIDER', 'local') == 'local',
        'commissioning_disarmed': os.getenv(owner.ARM) in (None, 'disabled'),
    }
    runtime = all(runtime_checks.values())
    _check(result, 'runtime_environment', runtime,
           'local_and_disarmed' if runtime else 'origin_pilot_provider_or_arming_mismatch')
    result['runtime_environment']['checks'] = runtime_checks

    issuer = None
    try:
        issuer = supabase_identity.Provider.configured().issuer
    except PermissionError:
        _check(result, 'supabase_configuration_issuer', False, 'provider_configuration_invalid')
        result['supabase_configuration_issuer']['checks'] = {
            'project_url_format_valid': bool(re.fullmatch(
                r'https://[a-z0-9]{20}\.supabase\.co', os.getenv('FLORA_SUPABASE_URL', ''))),
            'publishable_key_format_valid': bool(re.fullmatch(
                r'sb_publishable_[A-Za-z0-9_-]{12,256}', os.getenv('FLORA_SUPABASE_PUBLISHABLE_KEY', ''))),
            'session_key_format_valid': _session_key_valid(),
        }
    plan = None
    try:
        envelope = json.loads(raw) if len(raw) <= 4096 else None
        if (not isinstance(envelope, dict) or set(envelope) != {'diagnostic_commit', 'previous_manifest'}
                or envelope['diagnostic_commit'] != commit):
            raise ValueError('diagnostic envelope mismatch')
        previous = envelope['previous_manifest']
        expected = previous['issuer']
        if issuer is not None:
            _check(result, 'supabase_configuration_issuer', issuer == expected,
                   'configured_issuer_matches' if issuer == expected else 'configured_issuer_mismatch')
        if not re.fullmatch(r'https://[a-z0-9]{20}\.supabase\.co/auth/v1', expected):
            raise ValueError('invalid issuer')
        plan = owner._approval(canonical(previous), expected, FAILED_SHA)
        if plan['action'] != 'activate' or ATTEMPT >= plan['expires']:
            raise ValueError('historic activation not valid at attempt')
        _check(result, 'approval_manifest', True, 'previous_manifest_valid_at_attempt')
    except (ValueError, TypeError, PermissionError, KeyError):
        plan = None
        _check(result, 'approval_manifest', False, 'diagnostic_or_previous_manifest_invalid')

    store = SecurityStore()
    try:
        reason = _filesystem(storage, store)
        _check(result, 'persistent_storage_authority', reason == 'authority_path_ready', reason)
        if reason == 'authority_path_ready' and release_ok and runtime:
            artifacts = any(store.path.parent.glob('owner-commission-*'))
            _check(result, 'backup_artifacts', True, 'backup_artifacts_present' if artifacts else 'no_backup_artifacts')
            before = _signature(store.path)
            with closing(sqlite3.connect(store.path.as_uri()+'?mode=ro&immutable=1', uri=True)) as db:
                _authority(db, result, plan)
            if before != _signature(store.path) or _sidecars(store.path) or ProtectedJournal(store).path.exists():
                for key in CATEGORIES[4:]:
                    _check(result, key, False, 'authority_changed_during_inspection')
    except (OSError, ValueError, PermissionError, KeyError, TypeError, sqlite3.Error):
        _check(result, 'persistent_storage_authority', False, 'authority_unreadable_or_invalid')
        for key in CATEGORIES[5:]:
            _check(result, key, False, 'authority_inspection_unavailable')

    return result


def run_if_requested(storage, *, pilot_requested):
    raw = os.getenv(FLAG)
    if raw in (None, '', 'disabled'):
        return False
    try:
        results = inspect(storage, pilot_requested=pilot_requested, raw=raw)
    except Exception:
        results = {key: {'status': 'FAIL', 'code': 'preflight_unavailable'} for key in CATEGORIES}
    print(canonical({'event': 'mundara_owner_commissioning_preflight', 'checks': results}), flush=True)
    return True
