"""Rehearse startup inspection with real SQLite and no writable authority connection."""
from hashlib import sha256
import json
import sqlite3

import pytest

from cios.applications.flora import mundara_commissioning_preflight as preflight
from cios.applications.flora.security_store import canonical
from tests.test_mundara_owner_commissioning import commissioning, owner, provider, SUBJECT


@pytest.fixture
def diagnostic(commissioning, monkeypatch):
    store, plan = commissioning
    root = store.path.parent.parent
    commit = 'a'*40
    manifest = dict(plan, commit=preflight.FAILED_SHA, user=owner.USER, workspace=owner.WORKSPACE)
    raw = json.dumps(dict(diagnostic_commit=commit, previous_manifest=manifest))
    monkeypatch.setattr(preflight, '_repository_commit', lambda: commit)
    monkeypatch.setattr(owner, 'DATA_ROOT', root)
    monkeypatch.setenv('RENDER_GIT_COMMIT', commit)
    monkeypatch.setenv('RENDER_SERVICE_ID', owner.SERVICE)
    monkeypatch.setenv('FLORA_PUBLIC_ORIGIN', owner.ORIGIN)
    monkeypatch.setenv('FLORA_AUTH_PROVIDER', 'local')
    monkeypatch.setenv(owner.ARM, 'disabled')
    from pathlib import Path
    original = Path.read_text
    def mountinfo(path, *args, **kwargs):
        if str(path) == '/proc/self/mountinfo':
            return f'100 25 1:2 / {root} rw - ext4 /dev/test rw\n'
        return original(path, *args, **kwargs)
    monkeypatch.setattr(Path, 'read_text', mountinfo)
    return store, plan, raw


def inspect(diagnostic):
    return preflight.inspect(dict(ready=True, durable=True), pilot_requested=False, raw=diagnostic[2])


def test_clean_preflight_uses_only_immutable_reads(diagnostic, monkeypatch, capsys):
    store, plan, raw = diagnostic
    root = store.path.parent.parent
    before = {p: sha256(p.read_bytes()).hexdigest() for p in root.rglob('*') if p.is_file()}
    original = sqlite3.connect
    def limited(path, **kwargs):
        assert path.endswith('?mode=ro&immutable=1') and kwargs.get('uri') is True
        return original(path, **kwargs)
    monkeypatch.setattr(sqlite3, 'connect', limited)
    def forbidden(*args, **kwargs):
        pytest.fail('Preflight must not acquire an authority write transaction or call Supabase')
    monkeypatch.setattr(owner.SecurityStore, 'transaction', forbidden)
    monkeypatch.setattr(preflight.supabase_identity.Provider, 'request', forbidden)
    result = inspect(diagnostic)
    assert all(row['status'] == 'PASS' for row in result.values())
    assert result['commissioning_receipts']['code'] == 'no_attempt_receipt_or_audit'
    assert result['backup_artifacts']['code'] == 'no_backup_artifacts'
    monkeypatch.setenv(preflight.FLAG, raw)
    assert preflight.run_if_requested(dict(ready=True, durable=True), pilot_requested=False)
    log = capsys.readouterr().out
    assert SUBJECT not in log and plan['issuer'] not in log and str(root) not in log
    assert {p: sha256(p.read_bytes()).hexdigest() for p in root.rglob('*') if p.is_file()} == before


def test_preflight_distinguishes_role_uid_and_audit_failures(diagnostic):
    store, plan, _ = diagnostic
    with store.transaction() as db:
        db.execute('INSERT INTO principals(user_id) VALUES(?)', (owner.USER,))
        db.execute('INSERT INTO memberships(membership_id,user_id,workspace_id,roles,enterprises) VALUES(?,?,?,?,?)',
                   ('existing', owner.USER, owner.WORKSPACE, canonical(['seller']), canonical(['workspace:all'])))
        db.execute('INSERT INTO meta VALUES(?,?)',
                   (owner.supabase_identity.binding_key(plan['issuer'], SUBJECT),
                    canonical(dict(issuer=plan['issuer'], subject=SUBJECT, user_id=owner.USER, active=False))))
    result = inspect(diagnostic)
    assert result['owner_principal_workspace']['code'] == 'owner_membership_conflicts'
    assert result['identity_conflict_revocation']['code'] == 'link_revoked_or_missing_authority'
    with store.transaction() as db:
        db.execute("INSERT INTO audit(at,event,payload,previous,digest) VALUES(0,'invalid','{}','','invalid')")
    assert inspect(diagnostic)['database_integrity_audit']['code'] == 'audit_chain_invalid'


def test_receipt_and_backup_show_committed_attempt(diagnostic):
    store, plan, _ = diagnostic
    owner._apply(store, plan)
    result = inspect(diagnostic)
    assert result['commissioning_receipts']['code'] == 'previous_transaction_committed'
    assert result['backup_artifacts']['code'] == 'backup_artifacts_present'


def test_pending_journal_is_never_recovered(diagnostic, monkeypatch):
    store, _, _ = diagnostic
    journal = owner.ProtectedJournal(store).path
    journal.mkdir()
    sentinel = journal/'untouched'
    sentinel.write_text('content')
    def forbidden(*args, **kwargs):
        pytest.fail('Must not open or recover a pending authority journal')
    monkeypatch.setattr(sqlite3, 'connect', forbidden)
    result = inspect(diagnostic)
    assert result['persistent_storage_authority']['code'] == 'protected_recovery_pending'
    assert sentinel.read_text() == 'content'


def test_previous_issuer_and_current_settings_are_checked_separately(diagnostic, monkeypatch):
    monkeypatch.setenv('FLORA_SUPABASE_URL', 'https://'+'b'*20+'.supabase.co')
    result = inspect(diagnostic)
    assert result['approval_manifest']['status'] == 'PASS'
    assert result['supabase_configuration_issuer']['code'] == 'configured_issuer_mismatch'
    monkeypatch.setenv(owner.ARM, 'unexpected')
    monkeypatch.setenv(preflight.FLAG, diagnostic[2])
    assert preflight.run_if_requested(dict(ready=True, durable=True), pilot_requested=False)
    assert inspect(diagnostic)['runtime_environment']['code'] == 'origin_pilot_provider_or_arming_mismatch'
