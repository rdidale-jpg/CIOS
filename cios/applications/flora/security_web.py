"""Small browser boundary. No public provisioning or administration routes."""
from __future__ import annotations
from html import escape
import os
import re
import sqlite3
from urllib.parse import parse_qs, urlsplit

from .security_store import SecurityStore, COOKIE, PREAUTH, cookie_token, session_cookie

CSRF_COOKIE = '__Host-flora_csrf'
PASSWORD_LINKS = {'/auth/accept-invite': 'invite', '/auth/reset-password': 'recovery'}
AUTH_PATHS = {'/auth/sign-in','/auth/enroll','/auth/workspace','/auth/sign-out','/auth/forgot-password', '/auth/register', *PASSWORD_LINKS}


def origin_valid(headers):
    origin = os.getenv('FLORA_PUBLIC_ORIGIN','')
    parsed = urlsplit(origin)
    return bool(origin and parsed.scheme == 'https' and parsed.hostname and not parsed.username
                and not parsed.password and not parsed.path and not parsed.query and not parsed.fragment
                and headers.get('Origin','') == origin)


def clean_target(handler):
    words = handler.requestline.split()
    parsed = urlsplit(handler.path)
    return bool(len(words)==3 and words[1]==handler.path and not parsed.scheme and not parsed.netloc
                and not parsed.fragment and not re.search(r'[%\\;\x00-\x20\x7f]',parsed.path)
                and '//' not in parsed.path and all(p not in {'.','..'} for p in parsed.path.split('/')))


def page(title, content):
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{escape(title)}</title><style>*{{box-sizing:border-box}}html{{background:#f7f3eb;color:#173e32}}body{{font:18px/1.5 system-ui;max-width:40rem;margin:2rem auto;padding:1rem}}h1{{font:42px/1.15 Georgia,serif;letter-spacing:-.03em}}input,select,button{{font:inherit;display:block;width:100%;max-width:100%;padding:.7rem;margin:.7rem 0;border:1px solid #9aab9c;border-radius:8px;background:#fffdf8;color:#173e32}}label{{display:block;margin-top:1rem}}button{{background:#173e32;color:#fffdf8;cursor:pointer;min-height:48px}}a{{display:inline-block;padding:.6rem;color:#173e32;min-height:44px}}a:first-child{{font-weight:600;letter-spacing:.15em;text-decoration:none}}:focus-visible{{outline:3px solid #996f25;outline-offset:4px}}@media(max-width:420px){{body{{margin:.5rem auto}}h1{{font-size:34px}}}}</style></head><body><a href="/flora">FLORA</a><h1>{escape(title)}</h1>{content}</body></html>'''


def form(path, csrf, content, label):
    return f'<form method="post" action="{path}"><input type="hidden" name="csrf" value="{escape(csrf)}">{content}<button type="submit">{escape(label)}</button></form>'


def email_redirect_script():
    """Dashboard invitations may fall back to the configured Site URL."""
    return ('<script>(()=>{const p=new URLSearchParams(location.hash.slice(1));'
            'const kind=p.get("type"),token=p.get("access_token");'
            'const routes={invite:"/auth/accept-invite",recovery:"/auth/reset-password"};'
            'if(!Object.hasOwn(routes,kind)||!token||token.length>10000||'
            '!/^[A-Za-z0-9_-]+\\.[A-Za-z0-9_-]+\\.[A-Za-z0-9_-]+$/.test(token))return;'
            'history.replaceState(null,"",location.pathname);'
            'location.replace(routes[kind]+"#"+new URLSearchParams({type:kind,access_token:token}));})();</script>')


def auth_get(handler, path):
    from .mundara_welcome import page as welcome_page
    store = SecurityStore()
    external = False
    try:
        from .supabase_identity import selected, Provider
        external = selected()
        if path == '/auth/register':
            address = os.getenv('FLORA_MUNDARA_ACCESS_EMAIL','')
            request = (f'<p><a href="mailto:{escape(address, quote=True)}">Request access</a></p>'
                       if re.fullmatch(r'[A-Za-z0-9._+-]+@[A-Za-z0-9.-]+', address)
                       else '<p>Contact your Mundara workspace owner to request access.</p>')
            handler._html(welcome_page('Request access', '<p>Mundara Alpha is invitation only. If you already have an invitation, open the link in your email to set your password.</p>'+request+'<a href="/auth/sign-in">Back to sign in</a>','/auth/register'))
            return
        if path in PASSWORD_LINKS or path == '/auth/forgot-password':
            if not external:
                handler._html(page('Sign in','<a href="/auth/sign-in">Sign in</a>'), status=404)
                return
            token, csrf = store.preauth()
            if path == '/auth/forgot-password':
                title = 'Reset your password'
                fields = '<label>Email<input type="email" name="email" maxlength="254" autocomplete="email" required></label>'
                content = form(path, csrf, fields, 'Send reset email')
            else:
                title = 'Set your password'
                fields = ('<input type="hidden" name="token_hash" id="link-token">'
                          '<input type="hidden" name="access_token">'
                          '<label>New password (at least 15 characters)<input type="password" name="password" minlength="15" maxlength="1024" autocomplete="new-password" required></label>')
                content = ('<p id="link-status" role="status">Open the link from your email to continue.</p>'
                           + form(path, csrf, fields, 'Save password')
                           + '<script>(()=>{const p=new URLSearchParams(location.hash.slice(1));'
                             'history.replaceState(null,"",location.pathname);'
                             'const field=document.getElementById("link-token"), form=field.form;'
                             'const hash=p.get("token_hash")||"", access=p.get("access_token")||"";'
                             f'const standard=!hash&&p.get("type")==="{PASSWORD_LINKS[path]}"&&access.length<=10000&&'
                             '/^[A-Za-z0-9_-]+\\.[A-Za-z0-9_-]+\\.[A-Za-z0-9_-]+$/.test(access);'
                             'const custom=!access&&/^[A-Za-z0-9_-]{16,256}$/.test(hash);'
                             'form.hidden=!(standard||custom);'
                             'if(standard)form.elements.access_token.value=access;'
                             'if(custom)field.value=hash;'
                             'if(!form.hidden)document.getElementById("link-status").hidden=true;})();</script>')
            handler._html(welcome_page(title,content+'<p><a href="/auth/sign-in">Back to sign in</a></p>', path),set_cookie=[session_cookie(token,PREAUTH,600),session_cookie(csrf,CSRF_COOKIE,600)])
            return
        if external and path == '/auth/enroll':
            handler._html(page('Sign in','<p>Use your individual account.</p><a href="/auth/sign-in">Sign in</a>'),status=404)
            return
        if external and path in {'/auth/sign-in','/pilot-sign-in'}:
            try:
                Provider.configured()
            except PermissionError:
                handler._html(welcome_page('Sign in unavailable','<p>You can continue exploring public intelligence.</p><a href="/mundara/uk">Explore Mundara</a>',path),status=503)
                return
        if path in {'/auth/sign-in','/auth/enroll','/pilot-sign-in'}:
            token, csrf = store.preauth()
            if path == '/auth/enroll':
                title='Set your password'
                fields='<label>Private enrollment token<input name="enrollment_token" autocomplete="off" required></label><label>New password (at least 15 characters)<input type="password" name="password" minlength="15" maxlength="1024" autocomplete="new-password" required></label>'
                target='/auth/enroll'
            else:
                title='Sign in'
                fields='<label>Account identifier<input name="user_id" autocomplete="username" required></label><label>Password<input type="password" name="password" autocomplete="current-password" required></label><p><a href="/auth/enroll">Use a private enrollment token</a></p>'
                target='/auth/sign-in'
            if external:
                from .mundara_welcome import signin
                document = signin(csrf)
            else:
                document = page(title,form(target,csrf,fields,title))
            handler._html(document,set_cookie=[session_cookie(token,PREAUTH,600),session_cookie(csrf,CSRF_COOKIE,600)])
        elif path == '/auth/workspace':
            csrf=cookie_token(handler.headers,CSRF_COOKIE)
            choices=store.choices(cookie_token(handler.headers))
            fields='<label for="flora-workspace">Workspace</label><select id="flora-workspace" name="workspace_id" required>'+''.join(f'<option value="{escape(w)}">{escape(w)}</option>' for w in choices)+'</select>'
            content=form(path,csrf,fields,'Select workspace') if choices else '<p>No active workspace membership. Contact your deployment operator.</p>'
            handler._html(welcome_page('Select workspace',content+form('/auth/sign-out',csrf,'','Sign out'),path))
        else:
            destination = '<input type="hidden" name="return_to_explore" value="1">'
            handler._html(welcome_page('Sign out',
                form('/auth/sign-out', cookie_token(handler.headers, CSRF_COOKIE), destination, 'Sign out'), path))
    except (OSError,sqlite3.Error):
        if external:
            handler._html(welcome_page('Sign in unavailable','<p>You can continue exploring public intelligence.</p><a href="/mundara/uk">Explore Mundara</a>',path),status=503)
            return
        handler._html(page('Privileged operations disabled','<p>Security storage unavailable. Public Banking remains readable.</p><a href="/auth/sign-in">Sign In</a>'),status=200 if path == '/pilot-sign-in' else 503)
    except PermissionError:
        handler._html(welcome_page('Session unavailable','<p>Your session is unavailable or expired. <a href="/auth/sign-in">Sign in</a></p>',path),status=403)


def read_form(handler, maximum=1024*1024):
    if handler.headers.get('Transfer-Encoding') or len(handler.headers.get_all('Content-Length',[])) != 1:
        raise PermissionError('Invalid request framing')
    length=int(handler.headers.get('Content-Length','0'))
    if length < 0 or length > maximum:
        raise PermissionError('Request too large')
    raw=handler.rfile.read(length)
    if len(raw) != length:
        raise PermissionError('Incomplete request')
    if 'multipart/form-data' in handler.headers.get('Content-Type',''):
        from .web.app import _parse_multipart
        fields,_=_parse_multipart(handler.headers,raw)
        return raw,{k:[v] for k,v in fields.items()}
    if handler.headers.get('Content-Type','').split(';')[0] != 'application/x-www-form-urlencoded':
        raise PermissionError('Unsupported request format')
    return raw,parse_qs(raw.decode('utf-8'),keep_blank_values=True,max_num_fields=200)


def one(fields,key):
    values=fields.get(key,[])
    if len(values)!=1:
        raise PermissionError('Request verification failed')
    return values[0]


def auth_post(handler,path):
    store=SecurityStore()
    _,fields=read_form(handler,16384)
    csrf=one(fields,'csrf')
    if path == '/auth/forgot-password':
        store.request_password_recovery(one(fields,'email'),os.getenv('FLORA_PUBLIC_ORIGIN',''),cookie_token(handler.headers,PREAUTH),csrf)
        from .mundara_welcome import page as welcome_page
        handler._html(welcome_page('Check your email','<p>If an account can receive a reset email, it will arrive shortly.</p><a href="/auth/sign-in">Back to sign in</a>','/auth/forgot-password'),
                      set_cookie=session_cookie('',PREAUTH,0))
    elif path in PASSWORD_LINKS:
        access = one(fields, 'access_token') if 'access_token' in fields else ''
        store.set_provider_password(one(fields,'token_hash'),PASSWORD_LINKS[path],one(fields,'password'),
                                    cookie_token(handler.headers,PREAUTH),csrf,access_token=access)
        handler._redirect('/auth/sign-in',set_cookie=session_cookie('',PREAUTH,0))
    elif path == '/auth/enroll':
        store.enroll(one(fields,'enrollment_token'),one(fields,'password'),cookie_token(handler.headers,PREAUTH),csrf)
        handler._redirect('/auth/sign-in',set_cookie=session_cookie('',PREAUTH,0))
    elif path == '/auth/sign-in':
        token,csrf=store.login(one(fields,'user_id'),one(fields,'password'),cookie_token(handler.headers,PREAUTH),csrf)
        handler._redirect('/auth/workspace',set_cookie=[session_cookie(token),session_cookie(csrf,CSRF_COOKIE),session_cookie('',PREAUTH,0)])
    elif path == '/auth/workspace':
        token,csrf=store.select(cookie_token(handler.headers),csrf,one(fields,'workspace_id'))
        from .supabase_identity import selected
        destination = '/blueprint-import/history'
        if selected():
            context = store.resolve(token)
            from .mundara_profile import landing
            destination = (landing({'Cookie': COOKIE+'='+token})
                           if 'commercial_context.view' in context.effective_capabilities else '/mundara/uk')
        handler._redirect(destination,set_cookie=[session_cookie(token),session_cookie(csrf,CSRF_COOKIE)])
    elif path == '/auth/sign-out':
        store.logout(cookie_token(handler.headers),csrf)
        from .supabase_identity import selected
        # The archived local Flora form still returns to its legacy home.
        destination = '/mundara/uk' if selected() or fields.get('return_to_explore') == ['1'] else '/flora'
        handler._redirect(destination,set_cookie=[session_cookie('',COOKIE,0),session_cookie('',CSRF_COOKIE,0)])
    else:
        raise PermissionError('Route unavailable')


def private_read(handler):
    """Only existing handlers with resource-level guards are reachable."""
    if not clean_target(handler):
        return False
    parsed=urlsplit(handler.path)
    from .security import verified_context
    from .access import require_capability
    context=verified_context(handler.headers)
    if context is None:
        return False
    from .public_routes import owner_inspection_request_target
    if owner_inspection_request_target(handler.path):
        from .access import is_cios_owner
        return is_cios_owner(handler.headers)
    ident=r'[A-Za-z0-9][A-Za-z0-9_.:@-]{0,127}'
    path=parsed.path
    if path in {'/industries/banking','/enterprises/lloyds'}:
        from .financial_intelligence.analyst import authorise_request
        return authorise_request(handler.path,headers=handler.headers)
    if path in {'/blueprint-import','/blueprint-import/history','/digital-twins'} or re.fullmatch(r'/blueprint-import/'+ident+r'(?:/(?:inspect|review|promote|intelligence|explore|health|research-brief|diagnostics|mission|restage|staging-history|archive|cancel|delete)|/aspects/'+ident+r'|/enterprises/'+ident+r')?',path):
        require_capability(handler.headers,'package.inspect')
        return True
    if re.fullmatch(r'/digital-twins/'+ident+r'/(?:canvas(?:/tiles/'+ident+r'(?:/lineage)?)?|executive-intelligence-brief)',path):
        # Existing Canvas service enforces its independent resource ACL.
        return True
    if re.fullmatch(r'/ai-financial-report/'+ident,path):
        from .document_review import read_run
        try:
            read_run(path.rsplit('/',1)[1], headers=handler.headers)
            return True
        except (OSError, ValueError, PermissionError):
            return False
    if path in {'/flora/sales/pipeline', '/flora/sales/new'} or re.fullmatch(r'/flora/sales/opp-[a-f0-9]{32}', path):
        require_capability(handler.headers, 'commercial_context.view')
        return True
    from .offers import READ_PATHS
    if path in READ_PATHS:
        require_capability(handler.headers, 'commercial_context.view')
        return True
    if path == '/settings/general':
        require_capability(handler.headers,'package.inspect')
        return True
    if path == '/operations/storage-recovery':
        require_capability(handler.headers,'storage.recover')
        return True
    return False


def mutation_capability(path):
    from .offers import WRITE_PATHS
    if path in WRITE_PATHS: return 'commercial_context.edit'
    ident=r'[A-Za-z0-9][A-Za-z0-9_.:@-]{0,127}'
    if path in {'/flora/sales/capture', '/flora/sales/create'} or re.fullmatch(r'/flora/sales/opp-[a-f0-9]{32}/save', path): return 'commercial_context.edit'
    if path=='/operations/storage-recovery': return 'storage.recover'
    if path in {'/blueprint-import/upload', '/financial-research/refresh'}: return 'package.upload'
    if re.fullmatch(r'/blueprint-import/'+ident+r'/(?:approve)',path): return 'candidate.promote'
    if re.fullmatch(r'/blueprint-import/'+ident+r'/(?:prepare-review|mark-reviewed|reviews|evidence-mapping|identity|stage|restage|researcher-observation|mission|decline|cancel|delete)',path): return 'package.review'
    if re.fullmatch(r'/digital-twins/'+ident+r'/executive-intelligence-brief/generate',path): return 'package.review'
    if re.fullmatch(r'/digital-twins/'+ident+r'/canvas/feedback',path): return 'commercial_context.edit'
    if re.fullmatch(r'/ai-financial-report/'+ident+r'/review',path): return 'package.review'
    if re.fullmatch(r'/ai-financial-report/'+ident+r'/apply',path): return 'candidate.promote'
    return ''


def decorate_forms(html,headers):
    csrf=cookie_token(headers,CSRF_COOKIE)
    if not csrf:
        return html
    # Supply session-bound CSRF to existing same-origin forms without scripts.
    hidden=f'<input type="hidden" name="csrf" value="{escape(csrf)}">'
    def decorate(match):
        text = match[0]
        if re.search(r"name\s*=\s*['\"]csrf['\"]", text, re.I):
            return text
        return text.replace('>', '>' + hidden, 1)
    return re.sub(r"<form\b[^>]*\bmethod\s*=\s*['\"]post['\"][^>]*>.*?</form\s*>", decorate, html, flags=re.I | re.S)


def scoped_settings_page(headers):
    """Only the verified selected membership; no disk roots or global metadata."""
    from .access import require_capability
    context = require_capability(headers, 'package.inspect')
    content = ('<p>Selected workspace: ' + escape(context.workspace) + '</p>'
               '<p>Signed in as: ' + escape(context.user_id) + '</p>'
               '<p>Active membership: verified</p>'
               '<p>Available capabilities: ' + escape(', '.join(sorted(context.effective_capabilities))) + '</p>'
               '<p>Private resources also require their existing ACL and exact workspace scope.</p>'
               '<a href="/auth/workspace">Choose workspace</a>')
    return page('Workspace access settings', content)
