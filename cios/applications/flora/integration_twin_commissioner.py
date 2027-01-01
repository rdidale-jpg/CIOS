"""Commission identity-only native Twins under the existing verified owner.

The signed reviewer can wake a separately deployment-pinned finite operation;
it cannot choose subjects, grant existing resources or assert factual claims.
The authority transaction and undo journal protect baseline identity, model,
and ACL creation. No simulated Blueprint acceptance or human session.
"""
from contextlib import contextmanager, closing
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
import re
import sqlite3
import time

from . import integration_attestation as att, integration_delivery as delivery
from . import integration_operator_commission as operator, integration_subject_commission as subjects
from . import mundara_owner_commissioning as owner
from .blueprint_import.registry import BlueprintPackageRegistry
from .blueprint_import.twin_governance import project_twin_identity
from .enterprise_canvas.access import EnterpriseCanvasAccessRepository, EnterpriseCanvasAccessRecord
from .memory.repository import EnterpriseModelRepository, EvidenceRepository, ObservationRepository
from .protected_storage import ProtectedJournal
from .research_intelligence import source_delivery
from .security_store import SecurityStore, canonical, digest

ARM='FLORA_GROE_TWIN_COMMISSION'
PIN='FLORA_GROE_TWIN_COMMISSION_SHA256'
PREFIX='groe:native-twin:'
COMPLETED='groe:native-twin-batch:'
GRANT='governed_native_twin_commission'
SCHEMA='groe-native-twin-commission-v1'
MAX_TWINS=160
MAX_INVENTORY=10000


def require(ok):
    if not ok:
        raise PermissionError('Native Twin commissioning held')


def armed():
    return os.getenv(ARM) not in (None,'','disabled') or bool(os.getenv(PIN))


def native_id(identity):
    # A newly assigned native ID, never a guessed private resource ID.
    return 'twin-'+att.digest([identity['type'],identity['public_subject_id'],identity['scope']])[:40]


def _identity(ident):
    subjects._identity(ident)
    return {k:ident[k] for k in ('public_subject_id','name','type','scope')}


def _key(enterprise):
    return PREFIX+enterprise


def _row(db,enterprise):
    row=db.execute('SELECT value FROM meta WHERE key=?',(_key(enterprise),)).fetchone()
    return json.loads(row[0]) if row else None


@contextmanager
def _read_authority():
    # Preserve inventory-only callers' read-only contract.
    from .security_store import _ACTIVE
    store=SecurityStore();active=_ACTIVE.get()
    if active and active[0]==store.path.absolute():
        yield active[1]
        return
    store._private()
    with closing(sqlite3.connect(store.path.as_uri()+'?mode=ro',uri=True,timeout=5,isolation_level=None)) as db:
        db.row_factory=sqlite3.Row
        db.execute('PRAGMA query_only=ON')
        db.execute('BEGIN')
        try:yield db
        finally:db.rollback()


def current_identity(record):
    """Read back actual registration + audit + current owner ACL and model."""
    grants=[a for a in record.acl if a.get('grant_source')==GRANT]
    if not grants:
        return None
    require(len(grants)==1 and grants[0]==dict(principal_id=record.owner_account,role='owner',grant_source=GRANT))
    with _read_authority() as db:
        anchor=operator._anchor(db)
        row=_row(db,record.enterprise_id)
        require(row is not None and row['state']=='commissioned' and row['anchor']==anchor
                and row['owner']==record.owner_account==owner.USER
                and row['workspace']==record.workspace_id==owner.WORKSPACE
                and row['resource_sha256']==digest(canonical(record.to_dict()))
                and native_id(row['identity'])==record.enterprise_id
                and EnterpriseModelRepository().path_for(record.enterprise_id).is_file())
        audit=db.execute('SELECT event,payload FROM audit WHERE digest=?',(row['audit'],)).fetchone()
        require(audit is not None and audit['event']=='groe_native_twin_commissioned'
                and json.loads(audit['payload'])['registration_sha256']==att.digest({k:v for k,v in row.items() if k!='audit'}))
        if row['parent']:
            parent=EnterpriseCanvasAccessRepository().get(row['parent'])
            require(parent is not None and parent.owner_account==row['owner'] and parent.workspace_id==row['workspace'])
            require(parent.enterprise_id!=record.enterprise_id)
            parent_row=_row(db,parent.enterprise_id)
            require(parent_row is None or (parent_row['identity']['type']=='industry' and parent_row['parent'] is None))
            actual,_=subjects._current_identity(parent)
            require(actual['type']=='industry' and actual['public_subject_id']==row['parent_public_subject_id'])
        return _identity(row['identity']),att.digest(row)


def approval(commit, *, now):
    raw,pin=os.getenv(ARM,''),os.getenv(PIN,'')
    require(0<len(raw.encode())<=1000000 and att.hex_value(pin,64) and sha256(raw.encode()).hexdigest()==pin)
    plan=att._json(raw)
    delivery._keys(plan,('schema','commit','service','approval','expires','subject_plan_sha256','operator_manifest_sha256','twins'))
    if operator.armed():
        release,op_pin,entries=operator._approval(commit)
        subject_pin=release['subject_plan_sha256'];until=release['expires']
    else:
        # Identity-only commissioning is independent of factual policy and
        # may be used for later enterprises and participants without a
        # promotion lane, but cannot enable a managed delivery mode.
        require(os.getenv(att.SCHEDULE_ENV,'disabled')=='disabled')
        op_pin=subject_pin=None;entries={};until=now+7200
    require(plan['schema']==SCHEMA and plan['commit']==commit and plan['service']==owner.SERVICE
            and isinstance(plan['approval'],str) and re.fullmatch(r'[A-Za-z0-9._-]{1,100}',plan['approval'])
            and type(plan['expires']) is int and now<plan['expires']<=min(now+7200,until)
            and plan['subject_plan_sha256']==subject_pin
            and plan['operator_manifest_sha256']==op_pin
            and type(plan['twins']) is list and 0<len(plan['twins'])<=MAX_TWINS)
    specs={}
    for spec in plan['twins']:
        delivery._keys(spec,('identity','parent_public_subject_id','aliases'))
        i=spec['identity'];_identity(i)
        key=i['public_subject_id'];parent=spec['parent_public_subject_id']
        require(key not in specs and (parent is None or isinstance(parent,str) and parent!=key)
                and (i['type']!='industry' or parent is None)
                and type(spec['aliases']) is list and len(spec['aliases'])<=20
                and len(set(spec['aliases']))==len(spec['aliases'])
                and all(subjects._text(a)==a for a in spec['aliases']))
        specs[key]=spec
    # A policy cannot route to an uncommissioned subject or different identity.
    require(all(specs.get(e['identity']['public_subject_id'],{}).get('identity')==e['identity'] for e in entries.values()))
    return plan,pin,specs


def _related(i,spec):
    expected=spec['identity']
    names={expected['name'].casefold(),*(a.casefold() for a in spec['aliases'])}
    return i.get('public_subject_id')==expected['public_subject_id'] or (
        isinstance(i.get('name'),str) and i['name'].casefold() in names)


def _reconcile(db,specs):
    repo=EnterpriseCanvasAccessRepository()
    records=repo.list();packages=BlueprintPackageRegistry().list()
    require(len(records)<=MAX_INVENTORY and len(packages)<=MAX_INVENTORY
            and len({r.enterprise_id.casefold() for r in records})==len(records))
    record_ids={r.enterprise_id.casefold() for r in records}
    from .integration_control import _scope_for_record
    existing={}
    for r in records:
        if r.owner_account!=owner.USER or r.workspace_id!=owner.WORKSPACE:
            continue
        # An incomplete owned identity cannot prove absence. Do not treat
        # a legacy Canvas or unaccepted run as permission to duplicate it.
        _scope_for_record(delivery._scope(r))
        i,_=subjects._current_identity(r)
        existing[r.enterprise_id]=(r,i)
    selected={}
    for key,spec in specs.items():
        ident=spec['identity'];expected=_identity(ident); candidate=native_id(ident)
        related=[(r,i) for r,i in existing.values() if _related(i,spec)]
        require(len(related)<=1)
        if related:
            r,i=related[0]
            require(i==expected)
            selected[key]=(r.enterprise_id,False)
        else:
            require(candidate.casefold() not in record_ids and _row(db,candidate) is None
                    and not EnterpriseModelRepository().path_for(candidate).exists())
            selected[key]=(candidate,True)
        # Check registry metadata only. Never access unrelated private models.
        # Any alternate identity or unowned/unstaged duplicate is a hold.
        for p in packages:
            if p.identity.enterprise_id==selected[key][0] and not selected[key][1]:
                continue
            require(p.identity.enterprise_id.casefold()!=selected[key][0].casefold())
            if p.workspace_id!=owner.WORKSPACE:
                continue
            i=project_twin_identity(p)
            hint={'public_subject_id':i.primary_subject_id,'name':i.primary_subject_name}
            require(not _related(hint,spec))
    require(len({v[0] for v in selected.values()})==len(selected))
    # Exact parent identity, including one adopted in the same batch. Parent
    # relationships are structural membership, not canonical factual claims.
    for key,spec in specs.items():
        parent=spec['parent_public_subject_id']
        if parent is not None:
            require(parent in specs and specs[parent]['identity']['type']=='industry')
            if not selected[key][1]:
                row=_row(db,selected[key][0])
                require(row is not None and row['parent']==selected[parent][0])
    new={enterprise for enterprise,create in selected.values() if create}
    require(not any(o.enterprise_id in new for o in ObservationRepository().list()))
    require(not any(any(e.get(k) in new for k in ('enterprise_id','canonical_enterprise_id','organisation')) for e in EvidenceRepository()._stored_records()))
    return selected


def apply(store,plan,pin,specs):
    with store.transaction() as db:
        anchor=operator._anchor(db,full=True)
        selected=_reconcile(db,specs)
        prior=db.execute('SELECT value FROM meta WHERE key=?',(COMPLETED+pin,)).fetchone()
        if prior:
            require(not any(create for _,create in selected.values()))
            return {'created':0,'adopted':len(selected),'canonical_fact_writes':0}
        created=sum(create for _,create in selected.values())
        require(time.time()<plan['expires'])
        if created:ProtectedJournal(store).begin(db)
        repo=EnterpriseCanvasAccessRepository();models=EnterpriseModelRepository()
        stamp=datetime.now(timezone.utc).isoformat()
        for key,spec in sorted(specs.items(),key=lambda item:item[1]['identity']['type']!='industry'):
            enterprise,create=selected[key]
            if not create:continue
            record=EnterpriseCanvasAccessRecord('1.0','canvas-'+enterprise,enterprise,owner.WORKSPACE,owner.USER,
                (), (owner.USER,), (owner.USER,),
                (dict(principal_id=owner.USER,role='owner',grant_source=GRANT),),stamp,stamp)
            require(repo.get(enterprise) is None and not models.path_for(enterprise).exists())
            repo.save(record)
            models.save(models.get(enterprise))
            parent=spec['parent_public_subject_id']
            row=dict(schema=SCHEMA,state='commissioned',identity=spec['identity'],owner=owner.USER,
                workspace=owner.WORKSPACE,anchor=anchor,manifest_sha256=pin,approval=plan['approval'],
                parent=selected[parent][0] if parent else None,parent_public_subject_id=parent,
                resource_sha256=digest(canonical(record.to_dict())),certification='not_assessed')
            row['audit']=store.audit(db,'groe_native_twin_commissioned',registration_sha256=att.digest(row),
                                    manifest_sha256=pin)
            db.execute('INSERT INTO meta VALUES(?,?)',(_key(enterprise),canonical(row)))
        db.execute("UPDATE meta SET value=CAST(value AS INTEGER)+1 WHERE key='generation'")
        require(operator._anchor(db)==anchor)
        for key,(enterprise,_) in selected.items():
            actual,_=subjects._current_identity(repo.get(enterprise))
            require(actual==_identity(specs[key]['identity']))
        result={'created':created,'adopted':len(selected)-created,'canonical_fact_writes':0}
        audit=store.audit(db,'groe_native_twin_batch_completed',manifest_sha256=pin,anchor=anchor,**result)
        db.execute('INSERT INTO meta VALUES(?,?)',(COMPLETED+pin,canonical({'audit':audit,'anchor':anchor,'manifest_sha256':pin,**result})))
        return result


def execute(commit):
    """Called only after the signed exact managed configuration verification."""
    from .storage import startup_storage_status
    from .pilot_auth import pilot_auto_sign_in_status
    from . import integration_inventory_receipt as inventory
    require(not inventory.armed())
    status=startup_storage_status();pilot=pilot_auto_sign_in_status().requested
    require(source_delivery._environment_ok(status,pilot,commit))
    store=SecurityStore()
    require(store.path==owner.DATA_ROOT/'security'/'authority.sqlite3')
    # The finite commissioning permission is needed only for new identities;
    # subsequent recurring cycles use the independently bounded operator.
    raw,pin=os.getenv(ARM,''),os.getenv(PIN,'')
    require(0<len(raw.encode())<=1000000 and att.hex_value(pin,64) and sha256(raw.encode()).hexdigest()==pin)
    with store.transaction() as db:
        completed=db.execute('SELECT value FROM meta WHERE key=?',(COMPLETED+pin,)).fetchone()
        if completed:
            row=json.loads(completed[0])
            audit=db.execute('SELECT event,payload FROM audit WHERE digest=?',(row['audit'],)).fetchone()
            require(row['manifest_sha256']==pin and row['anchor']==operator._anchor(db)
                    and audit is not None and audit['event']=='groe_native_twin_batch_completed'
                    and json.loads(audit['payload'])=={k:v for k,v in row.items() if k!='audit'})
    if completed:
        if operator._runtime is None:operator.run_if_armed(status,pilot_requested=pilot)
        return
    plan,pin,specs=approval(commit,now=time.time())
    result=apply(store,plan,pin,specs)
    # The existing independently scoped operator prepares routing; no factual
    # admission by this commissioner, even if Source policy is unavailable.
    if operator.armed() and operator._runtime is None:
        operator.run_if_armed(status,pilot_requested=pilot)
    print(canonical({'event':'groe_native_twin_commission',**result,
                     'manifest_sha256':pin,'routing_ready':operator._runtime is not None}),flush=True)
