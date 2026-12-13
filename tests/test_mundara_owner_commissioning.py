"""Isolated disk and existing authority services for the approved one-time binding."""
import json
import sqlite3
from contextlib import closing
import time

import pytest

from cios.applications.flora import mundara_owner_commissioning as owner
from cios.applications.flora.security_store import SecurityStore, canonical, digest
from tests.test_flora_auth2_655 import provider, URL, SUBJECT, EMAIL, PASSWORD


@pytest.fixture
def commissioning(tmp_path, provider, monkeypatch):
    monkeypatch.setenv("FLORA_DATA_DIR", str(tmp_path))
    monkeypatch.setattr(owner, 'SUBJECT_DIGEST', digest(SUBJECT))
    store = SecurityStore(tmp_path/'security'/'authority.sqlite3')
    store.initialize_offline()
    return store, dict(issuer=URL+'/auth/v1', subject=SUBJECT, action='activate',
                       approval='isolated-approval', expires=int(time.time())+60)


def counts(store):
    with store.transaction() as db:
        return tuple(db.execute(f'SELECT count(*) FROM {table}').fetchone()[0]
                     for table in ('principals', 'memberships', 'receipts', 'audit', 'meta'))


def test_bootstrap_restart_backup_and_rollback(commissioning, tmp_path):
    store, manifest = commissioning
    commercial = tmp_path/'commercial.json'
    commercial.write_bytes(b'{"private":true}')
    result = owner._apply(store, manifest)
    assert result['state'] == 'active'
    assert result['introduced']
    backup, = store.path.parent.glob('owner-commission-*/authority.before.sqlite3')
    with closing(sqlite3.connect(backup.as_uri()+'?mode=ro', uri=True)) as db:
        assert db.execute('PRAGMA integrity_check').fetchone() == ('ok',)
        assert db.execute('SELECT count(*) FROM principals').fetchone() == (0,)
    before = counts(store)
    assert owner._apply(SecurityStore(store.path), dict(manifest, expires=1)) == result
    assert counts(store) == before
    outcome = owner._apply(store, dict(manifest, action='rollback'))
    assert outcome['state'] == 'rolled_back'
    assert owner._apply(SecurityStore(store.path), manifest) == outcome
    assert owner._apply(store, dict(manifest, action='rollback')) == outcome
    assert counts(store)[:3] == before[:3]
    assert commercial.read_bytes() == b'{"private":true}'
    with store.transaction() as db:
        assert owner._existing_binding(db, manifest['issuer'], SUBJECT)['active'] is False
        owner._audit_chain(db)


@pytest.mark.parametrize('failure', ['backup', 'interrupted', 'expired', 'revoked', 'wrong_role'])
def test_protected_failures_leave_authority_unchanged(commissioning, monkeypatch, failure):
    store, manifest = commissioning
    if failure == 'backup':
        def fail(*args, **kwargs):
            raise OSError('isolated failure')
        monkeypatch.setattr(owner, '_backup', fail)
    elif failure == 'interrupted':
        def fail(*args, **kwargs):
            raise OSError('isolated failure')
        monkeypatch.setattr(owner.supabase_identity, 'bind_offline', fail)
    elif failure == 'expired':
        manifest['expires'] = 1
    else:
        with store.transaction() as db:
            db.execute('INSERT INTO principals(user_id) VALUES(?)', (owner.USER,))
            db.execute('INSERT INTO memberships(membership_id,user_id,workspace_id,roles,enterprises) VALUES(?,?,?,?,?)',
                       ('existing', owner.USER, owner.WORKSPACE,
                        canonical(['seller'] if failure=='wrong_role' else ['cios_owner']), canonical(['workspace:all'])))
            if failure == 'revoked':
                db.execute('INSERT INTO meta VALUES(?,?)',
                           (owner.supabase_identity.binding_key(manifest['issuer'], SUBJECT),
                            canonical(dict(issuer=manifest['issuer'], subject=SUBJECT,
                                           user_id=owner.USER, active=False))))
    before = counts(store)
    with pytest.raises((PermissionError, OSError)):
        owner._apply(store, manifest)
    assert counts(store) == before


def test_manifest_is_scoped_and_unarmed_start_is_inert(monkeypatch):
    monkeypatch.setattr(owner, 'SUBJECT_DIGEST', digest(SUBJECT))
    monkeypatch.delenv(owner.ARM, raising=False)
    owner.run_if_armed({}, pilot_requested=True)
    monkeypatch.setenv(owner.ARM, 'disabled')
    owner.run_if_armed({}, pilot_requested=True)
    commit = 'a'*40
    valid = dict(commit=commit, issuer=URL+'/auth/v1', subject=SUBJECT,
                 user=owner.USER, workspace=owner.WORKSPACE, action='activate',
                 approval='isolated-approval', expires=int(time.time())+60)
    assert owner._approval(json.dumps(valid), valid['issuer'], commit) == valid
    for field in ('commit','issuer','subject','user','workspace','action','approval','expires'):
        with pytest.raises((PermissionError, ValueError)):
            owner._approval(json.dumps({**valid, field: 'different!'}), valid['issuer'], commit)


def test_existing_exact_membership_is_preserved_and_can_sign_in(commissioning):
    store, manifest = commissioning
    with store.transaction() as db:
        db.execute('INSERT INTO principals(user_id) VALUES(?)', (owner.USER,))
        db.execute('INSERT INTO memberships(membership_id,user_id,workspace_id,roles,enterprises) VALUES(?,?,?,?,?)',
                   ('existing', owner.USER, owner.WORKSPACE, canonical(['cios_owner']), canonical(['workspace:all'])))
    assert owner._apply(store, manifest)['state'] == 'active'
    with store.transaction() as db:
        row, = db.execute('SELECT membership_id FROM memberships').fetchall()
        assert row[0] == 'existing'
    pre, csrf = store.preauth()
    token, csrf = store.login(EMAIL, PASSWORD, pre, csrf)
    assert store.choices(token) == [owner.WORKSPACE]
    token, _ = store.select(token, csrf, owner.WORKSPACE)
    context = store.resolve(token)
    assert (context.workspace, context.user_id) == (owner.WORKSPACE, owner.USER)
    assert 'commercial_context.view' in context.effective_capabilities


def test_invalid_audit_backup_prevents_approval_mutation(commissioning):
    store, manifest = commissioning
    with store.transaction() as db:
        db.execute("INSERT INTO audit(at,event,payload,previous,digest) VALUES(0,'invalid','{}','','invalid')")
    before = counts(store)
    with pytest.raises(ValueError, match='audit chain'):
        owner._apply(store, manifest)
    assert counts(store) == before


def test_startup_checks_service_mount_and_commit_before_applying(commissioning, monkeypatch, capsys):
    from pathlib import Path
    from cios.applications.flora.blueprint_import import runtime_proof

    store, manifest = commissioning
    root = store.path.parent.parent
    commit = 'a'*40
    manifest.update(commit=commit, user=owner.USER, workspace=owner.WORKSPACE)
    monkeypatch.setattr(runtime_proof, '_repository_commit', lambda: commit)
    monkeypatch.setattr(owner, 'DATA_ROOT', root)
    original = Path.read_text
    def mountinfo(path, *args, **kwargs):
        if str(path) == '/proc/self/mountinfo':
            return f'100 25 1:2 / {root} rw - ext4 /dev/test rw\n'
        return original(path, *args, **kwargs)
    monkeypatch.setattr(Path, 'read_text', mountinfo)
    monkeypatch.setenv(owner.ARM, json.dumps(manifest))
    monkeypatch.setenv('RENDER_GIT_COMMIT', commit)
    monkeypatch.setenv('FLORA_PUBLIC_ORIGIN', owner.ORIGIN)
    storage = dict(ready=True, durable=True)
    monkeypatch.setenv('RENDER_SERVICE_ID', 'different-service')
    with pytest.raises(SystemExit):
        owner.run_if_armed(storage, pilot_requested=False)
    assert counts(store)[:4] == (0, 0, 0, 0)
    assert json.loads(capsys.readouterr().out)['state'] == 'held'
    monkeypatch.setenv('RENDER_SERVICE_ID', owner.SERVICE)
    owner.run_if_armed(storage, pilot_requested=False)
    first = json.loads(capsys.readouterr().out)
    owner.run_if_armed(storage, pilot_requested=False)
    assert json.loads(capsys.readouterr().out) == first
    assert set(first) == {'event', 'state', 'audit', 'backup'}
    assert first['state'] == 'active'
