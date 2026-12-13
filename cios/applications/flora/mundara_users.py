"""Owner-managed colleague access using the existing CIOS authority store."""
import json
import os
import re
from dataclasses import replace
from html import escape
from urllib.parse import urlencode
from uuid import uuid4

from .access import is_cios_owner, require_resource_scope
from .security import require_verified_human
from .security_store import SecurityStore, canonical, digest
from .supabase_identity import Provider, bind_offline, selected, uuid

PATH = '/mundara/manage-users'
GRANTS = ('commercial_context.view', 'commercial_context.edit')
PREFIX = 'mundara:colleague:'
ENTERPRISES = {
    'BK-ENT-001': 'Lloyds', 'AV-ENT-001': 'easyJet',
}


def owner(headers):
    if not selected() or not is_cios_owner(headers):
        raise PermissionError('Manage Users requires an authorised Mundara owner')
    return require_verified_human(headers)


def _records(db, workspace):
    for row in db.execute("SELECT key,value FROM meta WHERE key LIKE 'mundara:colleague:%'"):
        record = json.loads(row['value'])
        if record['sponsor_workspace'] == workspace:
            yield row['key'], record


def _invitation_provider():
    key = os.getenv('FLORA_SUPABASE_INVITE_KEY', '')
    if os.getenv('FLORA_MUNDARA_COLLEAGUE_INVITES') != '1' or not re.fullmatch(r'sb_secret_[A-Za-z0-9_-]{12,256}', key):
        raise PermissionError('Colleague invitations are disabled')
    return replace(Provider.configured(), key=key)


def render(headers):
    from .security_web import form, page, CSRF_COOKIE
    from .security_store import cookie_token
    actor = owner(headers)
    with SecurityStore().transaction() as db:
        records = list(_records(db, actor.workspace))
    csrf = cookie_token(headers, CSRF_COOKIE)
    fields = '<label>Colleague email<input type="email" name="email" maxlength="254" required></label>'
    for enterprise, label in ENTERPRISES.items():
        try:
            require_resource_scope(headers, 'commercial_context.edit', enterprise, actor.workspace, require_acl=False)
        except PermissionError:
            continue
        fields += f'<label><input type="checkbox" name="enterprise" value="{enterprise}"> {label}</label>'
    invite = '<p>Invitations are disabled for this release.</p>'
    if os.getenv('FLORA_MUNDARA_COLLEAGUE_INVITES') == '1':
        invite = '<p>Each colleague receives their own private workspace. Select only the enterprise access you approve.</p>'
        invite += form(PATH+'/invite', csrf, fields, 'Send invitation')
    items = []
    for key, row in records:
        identity = key.removeprefix(PREFIX)
        status = row['status']
        revoke = '' if status == 'Revoked' else form(PATH+'/revoke', csrf,
            f'<input type="hidden" name="colleague" value="{escape(identity)}">', 'Revoke access')
        items.append(f'<li>{escape(row["email"])} · {escape(status)}{revoke}</li>')
    return page('Manage Users', invite+'<h2>Colleagues</h2><ul>'+''.join(items)+'</ul>')


def invite(headers, fields):
    actor = owner(headers)
    if set(fields)-{'csrf', 'email', 'enterprise'} or len(fields.get('email', [])) != 1:
        raise PermissionError('Invalid invitation')
    email = fields['email'][0].strip().lower()
    scope = sorted(set(fields.get('enterprise', [])))
    if not re.fullmatch(r'[^\s@]{1,100}@[^\s@]{1,150}', email) or not set(scope) <= ENTERPRISES.keys():
        raise PermissionError('Invalid invitation')
    for enterprise in scope:
        require_resource_scope(headers, 'commercial_context.edit', enterprise, actor.workspace, require_acl=False)
    origin = os.getenv('FLORA_PUBLIC_ORIGIN', '')
    if not re.fullmatch(r'https://[A-Za-z0-9.-]+(?::[0-9]+)?', origin):
        raise PermissionError('Invitation origin unavailable')
    provider = _invitation_provider()
    store = SecurityStore()
    user = 'mundara-colleague-' + uuid4().hex
    workspace = 'mundara-private-' + uuid4().hex
    with store.transaction() as db:
        if any(row['email'] == email for _, row in _records(db, actor.workspace)):
            raise PermissionError('An invitation already exists')
        result = provider.request('POST', '/invite?' + urlencode({'redirect_to': origin+'/auth/accept-invite'}),
                                  body={'email': email})
        subject = uuid(result.get('id'))
        db.execute('INSERT INTO principals(user_id) VALUES(?)', (user,))
        db.execute('INSERT INTO memberships(membership_id,user_id,workspace_id,roles,enterprises) VALUES(?,?,?,?,?)',
                   (uuid4().hex, user, workspace, canonical(GRANTS), canonical(scope)))
        proposal = dict(issuer=provider.issuer, subject=subject, user_id=user, operator=actor.user_id,
                        approval_reference='explicit-owner-colleague-invitation', active=True)
        bind_offline(store, proposal, digest(canonical(proposal)))
        db.execute('INSERT INTO meta VALUES(?,?)', (PREFIX+user, canonical(dict(
            email=email, sponsor_workspace=actor.workspace, workspace=workspace, status='Invited'))))
        store.audit(db, 'mundara_colleague_invited', operator=actor.user_id, user_id=user, workspace_id=workspace)


def registered(db, user):
    key = PREFIX+user
    row = db.execute('SELECT value FROM meta WHERE key=?', (key,)).fetchone()
    if row:
        data = json.loads(row[0])
        if data['status'] == 'Invited':
            data['status'] = 'Registered'
            db.execute('UPDATE meta SET value=? WHERE key=?', (canonical(data), key))


def revoke(headers, user):
    actor = owner(headers)
    store = SecurityStore()
    with store.transaction() as db:
        key = PREFIX+user
        row = dict(_records(db, actor.workspace)).get(key)
        if not row or row['status'] == 'Revoked' or user == actor.user_id:
            raise PermissionError('Colleague unavailable')
        store.revoke_offline(user, row['workspace'], disable=True)
        row['status'] = 'Revoked'
        db.execute('UPDATE meta SET value=? WHERE key=?', (canonical(row), key))
        store.audit(db, 'mundara_colleague_revoked', operator=actor.user_id, user_id=user)
