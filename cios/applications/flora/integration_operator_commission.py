"""Release-operator commissioning of a finite, existing-owner portfolio.

Authority originates in a separately approved exact deployment manifest, not
a GitHub identity, research input, browser session or inferred private ID.
The immutable scheduled reviewer remains the independent fact reviewer.
No new endpoint, principal, ACL, Source decision or canonical writer.
"""
from hashlib import sha256
import json
import os
import re
import sqlite3
import time

from . import integration_attestation as att, integration_delivery as d
from . import integration_subject_commission as subjects, integration_subject_binding as binding
from . import integration_policy_operator as operator
from . import integration_portfolio_successor as successor
from . import mundara_owner_commissioning as owner, supabase_identity
from .blueprint_import import automatic_promotion as auto
from .protected_storage import ProtectedJournal
from .research_intelligence import source_delivery
from .security_store import SecurityStore, canonical, digest

ARM = 'FLORA_GROE_OPERATOR_COMMISSION'
PIN = 'FLORA_GROE_OPERATOR_COMMISSION_SHA256'
PREFIX = 'groe:release-commission:'
# Process state is set only by startup on the verified mounted deployment.
# No web request can arm it. Restart reconciles the same private receipt.
_runtime = None
DENIED = 'Exact release operator commission unavailable'


class CommissionHold(PermissionError):
    """Safe fixed-stage code, never exception text or identifiers in logs."""


def require(ok):
    if not ok:
        raise PermissionError(DENIED)


def armed():
    return os.getenv(ARM) not in (None, '', 'disabled') or bool(os.getenv(PIN))


def _approval(commit):
    raw, pin = os.getenv(ARM, ''), os.getenv(PIN, '')
    require(0 < len(raw.encode()) <= 16384 and att.hex_value(pin,64)
            and sha256(raw.encode()).hexdigest()==pin)
    plan=att._json(raw)
    d._keys(plan,('schema','commit','service','approval','expires','subject_plan_sha256',
                  'reviewer_sha','source_authority_sha256','catalogue','rollout'))
    trust=att.configured(); entries, subject_pin=subjects.settings()
    require(plan['schema']=='groe-release-operator-commission-v1'
            and att.hex_value(commit,40) and plan['commit']==commit
            and plan['service']==owner.SERVICE
            and isinstance(plan['approval'],str) and re.fullmatch(r'[A-Za-z0-9._-]{1,100}',plan['approval'])
            and type(plan['expires']) is int and time.time()<plan['expires']<=time.time()+auto.MAX_SECONDS
            and plan['subject_plan_sha256']==subject_pin
            and plan['reviewer_sha']==trust.workflow_sha
            and plan['source_authority_sha256']==trust.source_pin
            and att.catalogue_pin() is not None and plan['catalogue']==att.catalogue_binding(att.catalogue_pin())
            and os.getenv(att.SCHEDULE_ENV)=='proposal'
            and not os.getenv(binding.BINDINGS_ENV) and not os.getenv(binding.PIN_ENV))
    sectors={entry['policy']['sector'] for entry in entries.values()}
    require((plan['rollout']=='aviation' and sectors=={'aviation'})
            or (plan['rollout']=='aviation_then_six' and sectors==set(binding.SECTORS)))
    # Only one explicit industry-level Aviation proof lane is needed before
    # portfolio expansion; no vague coverage or missing first-group digest.
    aviation=[entry for entry in entries.values() if entry['policy']['sector']=='aviation']
    if successor.armed():
        transition,_=successor.settings(plan,pin,entries)
        require(plan['rollout']=='aviation_then_six' and transition['proof_anchor'] in entries
                or plan['rollout']=='aviation' and sectors=={'aviation'})
    else:
        require(len(aviation)==1 and aviation[0]['identity']['type']=='industry')
    require(all(d._hex(e['policy']['proposal_group'])
                and d._time(e['policy']['valid_until']).timestamp()<=plan['expires']
                for e in entries.values()))
    return plan,pin,entries


def _anchor(db, *, full=False):
    """Read the actual former owner-commissioning receipt and live binding.

    Never initialise, repair, impersonate or export the owner. A local
    membership alone or a public display name is insufficient.
    """
    require(supabase_identity.selected())
    issuer=supabase_identity.Provider.configured().issuer
    row=db.execute('SELECT value FROM meta WHERE key=?',(owner.RECEIPT,)).fetchone()
    require(row is not None)
    receipt=json.loads(row[0])
    require(receipt['issuer']==issuer and receipt['state']=='active')
    principal=db.execute('SELECT enabled,version FROM principals WHERE user_id=?',(owner.USER,)).fetchone()
    require(principal is not None and principal['enabled']==1 and owner._membership(db) is not None)
    membership=db.execute('SELECT membership_id,version FROM memberships WHERE user_id=? AND workspace_id=?',
                          (owner.USER,owner.WORKSPACE)).fetchone()
    require(membership is not None)
    audit=db.execute('SELECT event,payload FROM audit WHERE digest=?',(receipt['audit'],)).fetchone()
    require(audit is not None and audit['event']=='mundara_owner_commissioning'
            and json.loads(audit['payload']).get('action')=='activate'
            and json.loads(audit['payload']).get('backup_sha256')==receipt['backup'])
    rows=[json.loads(r[0]) for r in db.execute("SELECT value FROM meta WHERE key LIKE 'supabase:binding:%'")]
    linked=[r for r in rows if r['user_id']==owner.USER]
    require(len(linked)==1 and linked[0]['issuer']==issuer
            and digest(supabase_identity.uuid(linked[0]['subject']))==owner.SUBJECT_DIGEST)
    require(owner._existing_binding(db,issuer,linked[0]['subject'])['active'] is True)
    if full:
        require([tuple(r) for r in db.execute('PRAGMA integrity_check')]==[('ok',)]
                and not db.execute('PRAGMA foreign_key_check').fetchone())
        owner._audit_chain(db)
    return att.digest([receipt['audit'],principal['version'],membership['membership_id'],membership['version']])


def _validate_scope(db, row, entry):
    from .integration_control import _scope_for_record
    scope=row['binding']['scope']; policy=entry['policy']; pid=row['binding']['policy_id']
    require(scope['owner_id']==owner.USER and scope['workspace_id']==owner.WORKSPACE)
    _scope_for_record(scope)
    return operator._scope(db,dict(policy_id=pid,actor_id='pending-'+att.digest(pid)[:40],
        **scope,operation=auto.OPERATION,policy_version=policy['version'],not_before=time.time()-1,
        expires=d._time(policy['valid_until']).timestamp(),max_atoms=policy['max_atoms'],
        allowed_axes=policy['allowed_axes'],approval_reference='release-scope-check',
        operator='groe-release-operator',approved=True))


def _stored(db,key):
    row=db.execute('SELECT value FROM meta WHERE key=?',(key,)).fetchone()
    return json.loads(row[0]) if row else None


def _apply(store,plan,pin,entries):
    """Bind only exact current owner ACLs, atomically and with immutable audit."""
    from .integration_control import _scope_for_record, _get
    require(not ProtectedJournal(store).path.exists())
    with store.transaction() as db:
        try:
            anchor=_anchor(db,full=True)
        except (PermissionError,OSError,ValueError,KeyError,TypeError,AttributeError,sqlite3.Error):
            raise CommissionHold('existing_owner_authority_unverified') from None
        rows,_=subjects._rows_for(db,owner.USER,owner.WORKSPACE,_scope_for_record,include_existing=True)
        if {r['key'] for r in rows}!=set(entries):
            raise CommissionHold('exact_current_twin_inventory_unavailable')
        for row in rows:
            _validate_scope(db,row,entries[row['key']])
        if successor.armed():
            return successor.apply(db,store,plan,pin,entries,rows,anchor)
        specs={r['binding']['policy_id']:{'key':r['key'],'marker':binding.marker(r['binding']['policy']),
                'binding_sha256':att.digest(r['binding']),'identity_sha256':r['identity_sha256'],
                'row_sha256':att.digest(r)} for r in rows}
        require(len(specs)==len(rows))
        key=PREFIX+pin
        body={'manifest_sha256':pin,'anchor':anchor,'specs':specs,'approval':plan['approval']}
        old=_stored(db,key)
        if old is None:
            for pid in specs:
                existing=_get(db,pid)
                require(existing is None or existing['state']=='pending')
        if old is not None:
            require({k:v for k,v in old.items() if k!='audit'}==body
                    and db.execute('SELECT 1 FROM audit WHERE digest=? AND event=?',
                                   (old['audit'],'integration_release_commission_armed')).fetchone())
            require(all(_stored(db,r['key'])==r for r in rows))
            return old
        # A previous release or owner revocation must not be silently replaced.
        # Existing exact active routing may be reused, never modified.
        for r in rows:
            current=_stored(db,r['key'])
            require(current is None or current==r)
            if current is None:
                db.execute('INSERT INTO meta VALUES(?,?)',(r['key'],canonical(r)))
        body['audit']=store.audit(db,'integration_release_commission_armed',manifest_sha256=pin,
                                  approval_reference=plan['approval'],binding_count=len(rows))
        db.execute('INSERT INTO meta VALUES(?,?)',(key,canonical(body)))
        db.execute("UPDATE meta SET value=CAST(value AS INTEGER)+1 WHERE key='generation'")
        return body


def run_if_armed(storage, *, pilot_requested):
    global _runtime
    _runtime=None
    if not armed():
        return
    stage='deployment_boundary'
    try:
        from .blueprint_import.runtime_proof import _repository_commit
        commit=_repository_commit()
        store=SecurityStore()
        require(source_delivery._environment_ok(storage,pilot_requested,commit)
                and store.path==owner.DATA_ROOT/'security'/'authority.sqlite3')
        stage='manifest_or_pins'
        plan,pin,entries=_approval(commit)
        stage='authority_or_binding'
        receipt=_apply(store,plan,pin,entries)
        _runtime={'plan':plan,'pin':pin,'receipt':receipt,'phase':'aviation','mode':'disabled'}
        stage='standing_policy_state'
        refresh(store)
        require(_runtime['mode']!='disabled')
        result={'state':'armed','bindings':len(receipt['specs']),'canonical_mutations':0}
    except CommissionHold as exc:
        _runtime=None
        result={'state':'held','reason':str(exc),'canonical_mutations':0}
    except (PermissionError,OSError,ValueError,KeyError,TypeError,AttributeError,sqlite3.Error):
        _runtime=None
        result={'state':'held','reason':stage,'canonical_mutations':0}
    print(canonical({'event':'groe_release_operator_commission',**result}),flush=True)


def _current():
    require(_runtime is not None and armed())
    # Recheck all independent deployment pins and finite term, no implicit
    # renewal. Raw manifest may not be changed after startup.
    plan,pin,_=_approval(_runtime['plan']['commit'])
    require(plan==_runtime['plan'] and pin==_runtime['pin']
            and os.getenv('RENDER_GIT_COMMIT')==plan['commit']
            and os.getenv('RENDER_SERVICE_ID')==plan['service'])
    if _runtime['receipt'].get('successor_sha256'):
        _,sha=successor.settings(plan,pin,subjects.settings()[0])
        require(sha==_runtime['receipt']['successor_sha256'])
    else:
        require(not successor.armed())
    return _runtime


def effective_mode(base, marker=None):
    if not armed():
        return base
    try:
        state=_current()
        if marker is not None and state['phase']=='successor':
            pid,_=_spec(state,marker)
            return state['lane_modes'][pid]
        return state['mode']
    except (PermissionError,ValueError,KeyError,TypeError,AttributeError):
        return 'disabled'


def _receipt(db,state):
    receipt=state['receipt']
    require(_stored(db,PREFIX+state['pin'])==receipt
            and _anchor(db)==receipt['anchor'])
    return receipt


def _phase(db,state):
    from .integration_control import _get,_policy
    receipt=_receipt(db,state)
    specs=receipt['specs']
    # Pause/revocation, missing routing, or expired grants are never reset.
    def status(pid,spec):
        row=_stored(db,spec['key'])
        require(row is not None and att.digest(row)==spec['row_sha256'])
        rec=_get(db,pid)
        if rec is None or rec['state']=='pending':
            return 'proposal',False
        require(rec.get('operator_commission')==state['pin']
                and rec['state'] in ('proof','recurring','proved'))
        policy=_policy(db,pid)
        require(policy['active']==1 and policy['expires']>time.time())
        proved=(rec['state']=='recurring' and rec['promoted']>=2 and rec['replayed']>=1 and rec['mutations']>=4)
        return 'deliver',proved
    if receipt.get('successor_sha256'):
        # Previous six lanes retain their proof. Only genuinely new lanes
        # require a proposal; all current ACL/terms are re-read above.
        history=_stored(db,successor.HISTORY+receipt['successor_sha256'])
        require(history is not None and att.digest(history)==receipt['history_sha256'])
        anchor=[(pid,spec) for pid,spec in specs.items() if spec['key']==receipt['proof_anchor']]
        require(len(anchor)==1 and status(*anchor[0])[1])
        modes={pid:status(pid,spec)[0] for pid,spec in specs.items()}
        require(all(modes[pid]=='deliver' for pid in receipt['continued']))
        return 'successor',('proposal' if 'proposal' in modes.values() else 'deliver'),modes
    aviation=[(pid,spec) for pid,spec in specs.items() if spec['marker']['sector']=='aviation']
    require(len(aviation)==1)
    phase,proved=status(*aviation[0])
    if not proved or state['plan']['rollout']=='aviation':
        return 'aviation',phase,None
    others=[status(pid,spec)[0] for pid,spec in specs.items() if spec['marker']['sector']!='aviation']
    return 'portfolio',('proposal' if 'proposal' in others else 'deliver'),None


def refresh(store):
    if not armed() or _runtime is None:
        return
    try:
        state=_current()
        with store.transaction() as db:
            phase,mode,lanes=_phase(db,state)
        state.update(phase=phase,mode=mode,lane_modes=lanes)
    except (PermissionError,OSError,ValueError,KeyError,TypeError,AttributeError,sqlite3.Error):
        _runtime['mode']='disabled'


def _spec(state,marker):
    found=[(pid,s) for pid,s in state['receipt']['specs'].items() if s['marker']==marker]
    require(len(found)==1)
    pid,spec=found[0]
    sector=marker['sector']
    if state['phase']=='successor':
        require(state['mode']!='disabled' and pid in state['lane_modes'])
    elif state['phase']=='aviation':
        require(sector=='aviation')
    elif state['mode']=='proposal':
        require(sector!='aviation')
    return pid,spec


def dispatch_modes():
    """Public pseudo-policy IDs only; mixed advice conveys no authority."""
    if not armed():
        return None
    state=_current()
    if state['phase']!='successor' or state['mode']=='disabled':
        return None
    modes=state['lane_modes']
    if len(set(modes.values()))<2:
        return None
    out={binding.public_scope(spec['marker'])[1]:modes[pid]
         for pid,spec in state['receipt']['specs'].items()}
    require(len(out)==len(modes) and set(out.values())=={'proposal','deliver'})
    return out


def _current_lane(db,state,pid):
    # Re-read the persisted state before any capability use. The handshake
    # snapshot is advisory, not permission to continue a stale operation.
    phase,mode,lanes=_phase(db,state)
    require(phase==state['phase'])
    return lanes[pid] if lanes is not None else mode


def check_request(verified,review,offer):
    """After existing cryptographic verification; before any routing/Source."""
    if not armed() or (binding.MARKER not in review and verified.event=='workflow_dispatch'):
        return
    state=_current()
    marker=review.get(binding.MARKER)
    mode=effective_mode('disabled',marker)
    require(mode in ('proposal','deliver') and att.managed_event(verified.event)
            and verified.main_sha==state['plan']['commit']
            and verified.scheduled_authority==mode
            and verified.catalogue==att.catalogue_pin())
    pid,spec=_spec(state,marker)
    # An expired/revoked owner link or changed mapping must hold BEFORE
    # source registration or even staging, not only at policy provisioning.
    with SecurityStore().transaction() as db:
        require(_current_lane(db,state,pid)==mode)
        row=_stored(db,spec['key'])
        require(row is not None and att.digest(row)==spec['row_sha256'])
        _validate_scope(db,row,subjects.settings()[0][spec['key']])
    # The public marker's immutable policy, not a caller-selected native ID,
    # determines exact first group and terms.
    if offer is not None:
        entry=subjects.settings()[0][spec['key']]
        require(review['group_sha256']==entry['policy']['proposal_group'])


def activate_offer(store,b):
    if not armed() or b['public_binding'] is None:
        return
    from . import integration_control as control
    state=_current()
    verified=b['verified']
    marker=b['public_binding']['marker']
    require(verified is not None and att.managed_event(verified.event)
            and verified.main_sha==state['plan']['commit']
            and verified.scheduled_authority=='proposal' and effective_mode('disabled',marker)=='proposal'
            and b['offer'] is not None and b['catalogue']==state['plan']['catalogue'])
    pid,spec=_spec(state,marker)
    require(pid==b['review']['policy_id'] and b['public_binding']['entry_sha256']==spec['binding_sha256'])
    with store.transaction() as db:
        require(_current_lane(db,state,pid)=='proposal')
        row=_stored(db,spec['key'])
        require(row is not None and att.digest(row)==spec['row_sha256'])
        entry=subjects.settings()[0][spec['key']]
        _validate_scope(db,row,entry)
        rec=control._get(db,pid)
        require(rec is not None and rec['state']=='pending'
                and rec['proposal'].get('public_binding')==b['public_binding']
                and rec['proposal']['catalogue']==state['plan']['catalogue']
                and rec['proposal']['group']==control._group(b)
                and entry['policy']['proposal_group']==b['review']['group_sha256'])
        # Separate, explicit operator approval of this policy's finite exact
        # terms. _provide_scoped still checks live Source, scope and conflicts.
        control._provide_scoped(db,store,rec,owner_id=owner.USER,workspace_id=owner.WORKSPACE,
            operator_id='groe-release-operator',approval_reference=state['plan']['approval'])
        if state['receipt'].get('successor_sha256'):
            allowed=category_bound(marker)
            require(all(set(map(tuple,b['categories'][k]))<=set(map(tuple,allowed[k])) for k in allowed))
            rec['portfolio_categories']=allowed
        rec.update(operator_commission=state['pin'],portfolio_approval=state['receipt']['audit'],
                   portfolio_cadence_hours=control.PORTFOLIO_CADENCE)
        # Unlike a broad portfolio grant, retain only the independently
        # effective categories actually adjudicated for this exact offer.
        control._save(db,rec)
        store.audit(db,'integration_release_commission_policy_activated',manifest_sha256=state['pin'],
                    policy_id=pid,plan_digest=rec['proposal']['plan_digest'])
    refresh(store)


def check_delivery(store,rec,b):
    if 'operator_commission' not in rec:
        # Previously authorised human/legacy policies keep their existing
        # checks; the release bridge never supplies authority for them.
        return
    state=_current()
    marker=b['public_binding']['marker']
    require(effective_mode('disabled',marker)=='deliver' and rec['operator_commission']==state['pin']
            and b['verified'] is not None and att.managed_event(b['verified'].event)
            and b['verified'].scheduled_authority=='deliver'
            and b['verified'].main_sha==state['plan']['commit']
            and b['catalogue']==state['plan']['catalogue'])
    pid,spec=_spec(state,marker)
    require(pid==rec['policy_id'] and b['public_binding']['entry_sha256']==spec['binding_sha256'])
    with store.transaction() as db:
        require(_current_lane(db,state,pid)=='deliver')
        row=_stored(db,spec['key'])
        require(row is not None and att.digest(row)==spec['row_sha256'])
        _validate_scope(db,row,subjects.settings()[0][spec['key']])


def category_bound(marker):
    """Current explicitly approved per-lane Source categories, not a grant."""
    if not armed() or not successor.armed():
        return None
    state=_current()
    _,spec=_spec(state,marker)
    entries,_=subjects.settings()
    plan,_=successor.settings(state['plan'],state['pin'],entries)
    return successor.categories(entries[spec['key']],plan['lanes'][spec['key']])
