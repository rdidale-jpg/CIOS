"""Consensual self-scoped exploration preferences and explicitly shared feedback.

The existing verified-session authority database owns the transaction; no
new authority, permission, identity, Source or intelligence store is created.
Only finite public route keys are kept, never question text or raw history.
Feedback is independently and explicitly shared with the owner.
"""
from dataclasses import dataclass
from datetime import date
from html import escape as e
import json
import sqlite3
from urllib.parse import urlencode, urlsplit, parse_qsl

from .mundara_atlas import PERSONAL, ACTION, FEEDBACK, METHOD

_PREFIX='mundara:atlas:self:v1:'
_FEEDBACK='mundara:atlas:feedback:v1:'
MAX_AREAS=3000
MAX_FEEDBACK=5


@dataclass(frozen=True)
class Exploration:
    enabled: bool=False
    topics: tuple=()


def self_key(actor):
    from .security_store import canonical,digest
    # No raw actor identifier or cross-workspace lookup in the preference key.
    if not actor.verified_human or not actor.user_id or not actor.workspace or actor.workspace=='*':
        raise PermissionError('Personal Atlas unavailable')
    return digest(canonical([actor.user_id,actor.workspace]))


def _state(db,key):
    row=db.execute('SELECT value FROM meta WHERE key=?',(_PREFIX+key,)).fetchone()
    if not row:
        return Exploration()
    content=json.loads(row[0])
    if not isinstance(content,dict) or content.get('enabled') is not True:
        return Exploration()
    topics=content.get('topics',[])
    if (not isinstance(topics,list) or len(topics)>MAX_AREAS or
            any(not isinstance(t,str) or len(t)>2000 for t in topics)):
        raise ValueError('Invalid exploration preferences')
    return Exploration(True,tuple(dict.fromkeys(topics)))


def read(headers):
    if not headers:
        return None
    from .security_store import SecurityStore,cookie_token
    token=cookie_token(headers)
    if not token:
        return None
    try:
        store=SecurityStore()
        with store.transaction() as db:
            actor=store.resolve(token)
            return _state(db,self_key(actor))
    except (PermissionError,OSError,ValueError,KeyError,sqlite3.Error):
        return None


def area(path,view,topic):
    from . import mundara_experience as x
    from .public_routes import public_request_target
    if path not in x.PLACES or view not in {'landscape','inside','forces'} or not x.valid_topic(path,view,topic):
        raise ValueError('Unknown intelligence reading')
    route=path+'?'+urlencode({'view':view,**({'topic':topic} if topic is not None else {})})
    if not public_request_target(route):
        raise ValueError('Unknown intelligence reading')
    return route


def explored_industries(state,parents):
    if not state or not state.enabled:
        return set()
    from .mundara_experience import INDUSTRIES
    known={path for _,path,_ in INDUSTRIES}
    result=set()
    for target in state.topics:
        try:
            path=urlsplit(target).path
        except ValueError:
            continue
        if path in known:
            result.add(path)
        elif parents.get(path) in known:
            result.add(parents[path])
    return result


def update(db,actor,fields):
    """Called only in the verified CSRF-bound mutation transaction."""
    from .security_store import canonical
    from .security_web import one
    key=self_key(actor)
    op=one(fields,'action')
    if op not in {'enable','clear','disable','mark'}:
        raise ValueError('Unknown Atlas action')
    allowed={'csrf','action'} | ({'path','view','topic'} if op=='mark' else set())
    if set(fields)!=allowed or any(len(v)!=1 for v in fields.values()):
        raise ValueError('Unsupported Atlas fields')
    state=_state(db,key)
    destination=PERSONAL
    if op=='disable':
        db.execute('DELETE FROM meta WHERE key=?',(_PREFIX+key,))
        return destination
    if op=='enable':
        state=Exploration(True,state.topics)
    elif op=='clear':
        if not state.enabled:
            return destination
        state=Exploration(True,())
    else:
        if not state.enabled:
            raise PermissionError('Opt in first')
        target=area(one(fields,'path'),one(fields,'view'),one(fields,'topic') or None)
        destination=target
        if target in state.topics:
            return destination
        if len(state.topics)>=MAX_AREAS:
            raise ValueError('Personal Atlas limit reached; clear history to continue')
        state=Exploration(True,(*state.topics,target))
    db.execute('INSERT OR REPLACE INTO meta(key,value) VALUES(?,?)',
               (_PREFIX+key,canonical({'enabled':state.enabled,'topics':list(state.topics)})))
    return destination


def feedback(db,actor,fields):
    from .security_store import canonical
    from .security_web import one
    if set(fields)!={'csrf','feedback','share'} or one(fields,'share')!='yes':
        raise ValueError('Explicit sharing consent required')
    note=one(fields,'feedback').strip()
    if not 1<=len(note)<=600 or any(ord(c)<32 and c not in '\n\r\t' for c in note):
        raise ValueError('Invalid feedback')
    key=_FEEDBACK+self_key(actor)
    prior=db.execute('SELECT value FROM meta WHERE key=?',(key,)).fetchone()
    records=json.loads(prior[0]) if prior else []
    if not isinstance(records,list) or len(records)>=MAX_FEEDBACK:
        raise ValueError('Feedback limit reached')
    records.append({'date':date.today().isoformat(),'note':note})
    db.execute('INSERT OR REPLACE INTO meta(key,value) VALUES(?,?)',(key,canonical(records)))
    return PERSONAL


def submit(handler,action):
    """Existing origin/target checks run in web.app before this dispatch."""
    from .security import require_verified_human
    from .security_store import SecurityStore
    from .security_web import read_form,one
    require_verified_human(handler.headers)
    _,fields=read_form(handler,8192)
    store=SecurityStore()
    with store.mutation(handler.headers,one(fields,'csrf')) as actor:
        with store.transaction() as db:
            destination=(update if action==ACTION else feedback)(db,actor,fields)
    handler._redirect(destination)


def _form(headers,op,caption,extra=''):
    from .security_store import cookie_token
    from .security_web import CSRF_COOKIE,form
    csrf=cookie_token(headers,CSRF_COOKIE)
    if not csrf:
        return ''
    return form(ACTION,csrf,f'<input type="hidden" name="action" value="{op}">'+extra,caption)


def reading_control(path,view,topic,headers):
    from . import mundara_experience as x
    if not x.signed_in() or view not in {'landscape','inside','forces'}:
        return ''
    state=read(headers)
    if state is None:
        return ''
    if not state.enabled:
        return '<div class="atlas-read-control">'+x._link(PERSONAL,'Enable My Atlas (optional)')+'</div>'
    try:
        target=area(path,view,topic)
    except ValueError:
        return ''
    if target in state.topics:
        return '<div class="atlas-read-control"><span class="atlas-pill">Marked explored</span> · '+x._link(PERSONAL,'My Atlas')+'</div>'
    hidden=''.join(f'<input type="hidden" name="{name}" value="{e(value,quote=True)}">' for name,value in
                   (('path',path),('view',view),('topic',topic or '')))
    return ('<div class="atlas-read-control"><p>Keep track of this reading, only if you choose.</p>'
            +_form(headers,'mark','Mark explored',hidden)+'</div>')


def page(headers):
    from . import mundara_experience as x
    from .security import require_verified_human
    from .security_store import cookie_token
    from .security_web import CSRF_COOKIE,form
    require_verified_human(headers)
    state=read(headers)
    if state is None:
        raise PermissionError('Personal Atlas unavailable')
    parents={path:place.parent for path,place in x.PLACES.items() if place.enterprise}
    industries={path for _,path,_ in x.INDUSTRIES}
    visited=explored_industries(state,parents)&industries
    count=len(visited)
    body=('<main id="content" class="warm-panel atlas-private" tabindex="-1"><p class="kicker">Private to your account and workspace</p>'
          '<h1>My Intelligence Atlas</h1><p>Explore at your own pace. Only readings you explicitly mark are recorded; '
          'no browsing history is captured automatically and this does not measure understanding or competence.</p>')
    if state.enabled:
        body+=f'<div class="atlas-metrics"><div class="atlas-metric"><strong>{count}/{len(industries)}</strong><small>Industry areas marked explored</small></div><div class="atlas-metric"><strong>{len(state.topics)}</strong><small>Distinct marked readings (including previously available readings)</small></div></div>'
        if count==len(industries) and count:
            body+='<p class="atlas-pill">All current industry landscapes touched</p>'
        elif count>=3:
            body+='<p class="atlas-pill">Three industry areas explored</p>'
        elif count:
            body+='<p class="atlas-pill">First industry discovery</p>'
        from . import mundara_p54, mundara_warm
        targets=mundara_warm.GALLERY_TARGETS
        names={key:title for key,title,*_ in mundara_warm._gallery_rows() if key in targets}
        explored=frozenset(key for key,t in targets.items() if t[1] in visited)
        body+='<div class="atlas-private-map">'+mundara_p54.atlas(names,targets,None,lambda key:targets[key][1],explored)
        body+='<div><h2>Choose your next discovery</h2><div class="atlas-grid">'+''.join(
            f'<article class="atlas-stage"><h3>{x._link(path,label)}</h3><p>{"Explored" if path in visited else "Yet to explore"}</p></article>'
            for label,path,_ in sorted(x.INDUSTRIES,key=lambda item:item[1] in visited))+'</div></div></div>'
        body+='<details><summary>My marked readings</summary><ul>'
        from .public_routes import public_request_target
        for target in state.topics:
            parts=urlsplit(target)
            if not public_request_target(target) or parts.path not in x.PLACES:
                continue
            selector=dict(parse_qsl(parts.query))
            label=x.PLACES[parts.path].title+' · '+x.VIEWS.get(selector.get('view','landscape'),'Overview')
            if selector.get('topic'):
                label+=' · '+selector['topic'].replace('-',' ')
            body+='<li>'+x._link(target,label)+'</li>'
        body+='</ul></details>'+_form(headers,'clear','Clear my exploration history')+_form(headers,'disable','Opt out and erase history')
    else:
        body+='<p>Exploration tracking is off. You can still browse the entire public Atlas.</p>'+_form(headers,'enable','Enable private exploration tracking')
    csrf=cookie_token(headers,CSRF_COOKIE)
    if csrf:
        body+='<h2>Beta feedback or correction</h2><p>Explicitly send a product note to the Mundara owner. This is separate from private exploration history. Do not include confidential, personal or client information.</p>'
        body+=form(FEEDBACK,csrf,'<label>Your feedback<textarea name="feedback" maxlength="600" required rows="4"></textarea></label><label><input type="checkbox" name="share" value="yes" required> Share this note with the product owner</label>','Send feedback')
    body+='<p>'+x._link('/','Return to Insight Atlas')+' · '+x._link(METHOD,'How Mundara knows')+'</p></main>'
    with x.navigation(headers):
        return x._document('My Intelligence Atlas',body,PERSONAL,warm=True)


def _shared_feedback():
    """Read only explicitly shared records from the existing authority store."""
    from .security_store import SecurityStore
    notes=[]
    with SecurityStore().transaction() as db:
        for row in db.execute("SELECT value FROM meta WHERE key LIKE ?",(_FEEDBACK+'%',)):
            records=json.loads(row[0])
            if not isinstance(records,list) or any(
                    not isinstance(r,dict) or not isinstance(r.get('date'),str)
                    or not isinstance(r.get('note'),str) for r in records):
                raise ValueError('Invalid feedback record')
            notes.extend(records)
    return sorted(notes,key=lambda row:row['date'],reverse=True)


def owner_feedback(headers):
    from .mundara_users import owner
    # Authentication/authorisation failures must never be converted into a
    # successful page. Only the optional, already authorised feedback read
    # may degrade; this cannot disclose records or manufacture an empty count.
    owner(headers)
    try:
        notes=_shared_feedback()
    except (OSError, PermissionError, sqlite3.Error, ValueError, TypeError, KeyError):
        content='<p>Shared feedback unavailable. No feedback count can be verified.</p>'
    else:
        content=(''.join(f'<article><time>{e(r["date"])}</time><p>{e(r["note"])}</p></article>'
                         for r in notes[:100]) or '<p>No shared feedback.</p>')
    return ('<section id="atlas-beta-feedback"><h2>Beta feedback · explicitly shared notes</h2>'
            '<p>User-submitted notes, not verified Evidence. Private exploration histories are never shown here.</p>'
            +content+'</section>')
