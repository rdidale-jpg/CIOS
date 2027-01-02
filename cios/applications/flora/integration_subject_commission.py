"""Single, recent-owner commissioning of exact existing public-to-private links.

Public commissioning inputs are independently reviewed and pinned, never
supplied from research or a web form. Match only already-promoted, explicitly
governed identity metadata behind existing owner ACLs. A matching name alone
cannot establish identity. A link is routing only, not any new scope, Source,
standing promotion, or recurring-event authority. Existing live checks still
apply at every use. No private IDs need to leave the server.
"""
from datetime import datetime, timedelta, timezone
from hashlib import sha256
import json
import os
import time
from urllib.parse import urlsplit

from . import integration_attestation as att, integration_delivery as d
from . import integration_subject_binding as subjects
from .blueprint_import import automatic_promotion as auto
from .blueprint_import.lifecycle import ImportLifecycleService
from .blueprint_import.models import ImportRunRecord
from .blueprint_import.registry import BlueprintPackageRegistry
from .blueprint_import.runs import ImportRunRepository
from .blueprint_import.twin_governance import GovernedIdentityResolutionRepository, project_twin_identity
from .enterprise_canvas.access import EnterpriseCanvasAccessRepository
from .mundara_users import owner
from .security_store import SecurityStore, canonical

SCHEMA='groe-public-subject-commission-v1'
PLAN_ENV='FLORA_GROE_PUBLIC_COMMISSION_PLAN'
PIN_ENV='FLORA_GROE_PUBLIC_COMMISSION_PLAN_SHA256'
PREFIX='groe:public-subject-commission:'
MAX_LINKS=160


def require(ok):
    if not ok:
        raise PermissionError('Exact existing portfolio identity unavailable')


def key(m):
    return PREFIX+att.digest([m['sector'],m['subject'],m['lane']])


def _text(value):
    require(isinstance(value,str) and 0<len(value)<=300 and not any(ord(c)<32 for c in value))
    return value


def _identity(raw):
    d._keys(raw,('public_subject_id','name','type','scope','evidence_url','evidence_sha256'))
    for k in ('public_subject_id','name','scope','evidence_url'):
        _text(raw[k])
    require(raw['type'] in ('enterprise','industry','market_participant') and d._hex(raw['evidence_sha256']))
    u=urlsplit(raw['evidence_url'])
    require(u.scheme=='https' and u.hostname and u.netloc==u.hostname and u.path and not u.fragment)
    return raw


def settings():
    raw=os.getenv(PLAN_ENV,''); pin=os.getenv(PIN_ENV,'')
    require(0<len(raw.encode())<=1000000 and d._hex(pin) and sha256(raw.encode()).hexdigest()==pin)
    plan=d._json(raw)
    d._keys(plan,('schema','reviewer_sha','source_authority_sha256','entries'))
    trust=att.configured()
    require(plan['schema']==SCHEMA and plan['reviewer_sha']==trust.workflow_sha
            and plan['source_authority_sha256']==trust.source_pin and type(plan['entries']) is list
            and 0<len(plan['entries'])<=MAX_LINKS)
    found={}; public_targets=set()
    now=datetime.now(timezone.utc)
    for entry in plan['entries']:
        d._keys(entry,('policy','identity'))
        p=entry['policy']; m=subjects.marker(p); identity=_identity(entry['identity'])
        require(p['subject']==identity['name'] and type(p['max_atoms']) is int and 1<=p['max_atoms']<=auto.MAX_ATOMS
                and type(p['confidence']) is int and 0<=p['confidence']<=100
                and type(p['max_groups_per_cycle']) is int and 1<=p['max_groups_per_cycle']<=10
                and now<d._time(p['valid_until'])<=now+timedelta(days=30)
                and d._hex(p['proposal_group']))
        from .integration_control import _offer_axes
        _offer_axes(p['allowed_axes'],p['version'],p['lane'])
        k=key(m); t=(identity['public_subject_id'],identity['type'],identity['scope'],p['lane'])
        require(k not in found and t not in public_targets)
        public_targets.add(t);found[k]=entry
    return found,pin


def _current_identity(record):
    """Read only package/run identity metadata reachable from a scoped ACL.

    No canonical model, evidence, archive or unrelated package inventory.
    Multiple current releases or missing lineage do not become name matches.
    """
    from . import integration_twin_commissioner as commissioner
    native=commissioner.current_identity(record)
    if native is not None:
        return native
    runs=ImportRunRepository(); registry=BlueprintPackageRegistry(); life=ImportLifecycleService()
    require(len(record.import_run_ids)<=10000 and len(set(record.import_run_ids))==len(record.import_run_ids))
    current=[]
    for run_id in record.import_run_ids:
        require(d._id(run_id))
        state=life.get(run_id)
        if state.state!='promoted' or not state.current:
            continue
        run=ImportRunRecord.from_dict(json.loads(runs.path_for(run_id).read_text(encoding='utf-8')))
        require(run.import_run_id==run_id and run.status=='received' and d._id(run.package_ref))
        package=registry.get(run.package_ref)
        require(package is not None and package.import_run_id==run_id and package.package_sha256==run.package_sha256
                and package.identity.enterprise_id==record.enterprise_id and package.workspace_id==record.workspace_id)
        explicit=dict(package.package_inspection)
        confirmation=GovernedIdentityResolutionRepository().get(run_id)
        if confirmation is not None:
            require(confirmation.get('import_run_id')==run_id
                    and confirmation.get('source_package_checksum')==package.package_sha256
                    and confirmation.get('source_package')==package.identity.package_id
                    and ('matched_package_ref' in confirmation or confirmation.get('decision_type')=='explicit_owner_decision'))
            explicit.update(confirmation['resolved_identity'])
        # Older Blueprint display-name fallbacks do not establish the exact
        # publicly verified identity needed for automatic routing.
        require(all(isinstance(explicit.get(k),str) and explicit[k] for k in
                    ('twin_id','twin_type','primary_subject_id','primary_subject_name',
                     'primary_subject_class','governed_scope','canonical_owner')))
        identity=project_twin_identity(package)
        require(identity.status=='recognised')
        current.append(identity)
    require(len(current)==1)
    i=current[0]
    require(i.primary_subject_class==i.twin_type and all(isinstance(v,str) and v for v in
            (i.twin_id,i.primary_subject_id,i.primary_subject_name,i.governed_scope,i.canonical_owner)))
    return {'public_subject_id':i.primary_subject_id,'name':i.primary_subject_name,'type':i.twin_type,
            'scope':i.governed_scope}, att.digest([i.twin_id,i.primary_subject_id,i.primary_subject_name,
            i.twin_type,i.governed_scope,i.canonical_owner])


def _identity_matches(expected,actual):
    return all(expected[k]==v for k,v in actual.items())


def _binding(entry,scope):
    m=subjects.marker(entry['policy'])
    # Deterministic private policy ID; no external chosen identifier. Distinct
    # policy digest prevents silently reusing an older standing grant.
    pid='portfolio-'+att.digest([m,scope])[:40]
    return dict(policy=entry['policy'],scope=scope,policy_id=pid)


def _record_for_scope(scope):
    from .integration_control import _scope_for_record
    return _scope_for_record(scope)


def _rows(db,actor,headers):
    from .integration_control import _owner_scope
    return _rows_for(db,actor.user_id,actor.workspace,lambda scope: _owner_scope(scope,headers))


def _rows_for(db,owner_id,workspace_id,assert_scope,*,include_existing=False):
    # Caller must establish independent owner authority before entering.
    entries,pin=settings()
    records=[]
    for record in EnterpriseCanvasAccessRepository().list():
        if record.owner_account!=owner_id or record.workspace_id!=workspace_id:
            continue
        try:
            scope=d._scope(record)
            assert_scope(scope)
            public,identity_sha=_current_identity(record)
            records.append((scope,public,identity_sha))
        except (PermissionError,OSError,ValueError,KeyError,TypeError,AttributeError):
            continue
    eligible=[];target=set()
    for k,entry in sorted(entries.items()):
        if not include_existing and db.execute('SELECT 1 FROM meta WHERE key=?',(k,)).fetchone():
            continue  # existing or revoked, never silently replace
        matches=[(scope,sha) for scope,public,sha in records if _identity_matches(entry['identity'],public)]
        if len(matches)!=1:
            continue
        scope,identity_sha=matches[0]
        binding=_binding(entry,scope)
        # A successful exact successor may retain a prior private policy ID.
        # Only a currently persisted exact policy+scope qualifies; the
        # ordinary legacy routing change still gets a new derived ID.
        from . import integration_portfolio_successor as successor
        if include_existing and successor.armed():
            prior=db.execute('SELECT value FROM meta WHERE key=?',(k,)).fetchone()
            if prior:
                saved=json.loads(prior[0])
                prior_binding=saved.get('binding',{})
                if saved.get('active') is True and prior_binding.get('policy')==entry['policy'] and prior_binding.get('scope')==scope:
                    require(d._id(prior_binding['policy_id']))
                    binding['policy_id']=prior_binding['policy_id']
        t=(scope['enterprise_id'],entry['policy']['lane'])
        require(t not in target);target.add(t)
        eligible.append({'key':k,'pin':pin,'identity_sha256':identity_sha,
                         'public_identity_sha256':att.digest(entry['identity']),'binding':binding,'active':True})
    return eligible,len(entries)


def _plan_digest(actor,rows):
    return att.digest({'purpose':'route-reviewed-facts-only','owner':actor.user_id,'workspace':actor.workspace,'rows':rows})


def preview(headers):
    actor=owner(headers)
    with SecurityStore().transaction() as db:
        rows,total=_rows(db,actor,headers)
        return {'digest':_plan_digest(actor,rows),'matched':len(rows),'total':total,
                'subjects':[(r['binding']['policy']['sector'],r['binding']['policy']['subject'],r['binding']['policy']['lane']) for r in rows]}


def approve(headers,csrf,plan_digest):
    actor=owner(headers); store=SecurityStore()
    with store.mutation(headers,csrf,recent=True) as verified:
        require(verified.user_id==actor.user_id and verified.workspace==actor.workspace)
        with store.transaction() as db:
            rows,_=_rows(db,verified,headers)
            require(bool(rows) and _plan_digest(verified,rows)==plan_digest)
            for r in rows:
                db.execute('INSERT INTO meta(key,value) VALUES(?,?)',(r['key'],canonical(r)))
            store.audit(db,'integration_public_subjects_bound',owner_id=actor.user_id,
                        workspace_id=actor.workspace,plan_digest=plan_digest,binding_count=len(rows))
            db.execute("UPDATE meta SET value=CAST(value AS INTEGER)+1 WHERE key='generation'")
    return {'bindings':len(rows),'canonical_mutations':0,'promotion_authority':False}


def _active_rows(db,actor):
    result=[]
    for row in db.execute('SELECT value FROM meta WHERE key LIKE ? ORDER BY key',(PREFIX+'%',)):
        r=json.loads(row[0]); scope=r['binding']['scope']
        if r['active'] is True and scope['owner_id']==actor.user_id and scope['workspace_id']==actor.workspace:
            result.append(r)
    return result


def _revocation_digest(actor,rows):
    return att.digest({'purpose':'revoke-public-subject-routing','owner':actor.user_id,'workspace':actor.workspace,'rows':rows})


def revocation_preview(headers):
    actor=owner(headers)
    with SecurityStore().transaction() as db:
        rows=_active_rows(db,actor)
        return {'digest':_revocation_digest(actor,rows),'count':len(rows)}


def revoke(headers,csrf,plan_digest):
    actor=owner(headers);store=SecurityStore()
    with store.mutation(headers,csrf,recent=True) as verified:
        require(verified.user_id==actor.user_id and verified.workspace==actor.workspace)
        with store.transaction() as db:
            rows=_active_rows(db,verified)
            require(bool(rows) and _revocation_digest(verified,rows)==plan_digest)
            for r in rows:
                r['active']=False
                db.execute('UPDATE meta SET value=? WHERE key=?',(canonical(r),r['key']))
            store.audit(db,'integration_public_subjects_revoked',owner_id=actor.user_id,
                        workspace_id=actor.workspace,plan_digest=plan_digest,binding_count=len(rows))
            db.execute("UPDATE meta SET value=CAST(value AS INTEGER)+1 WHERE key='generation'")
    return {'bindings_revoked':len(rows),'canonical_mutations':0}


def configured(marker):
    entries,pin=settings(); k=key(marker)
    entry=entries.get(k)
    require(entry is not None and subjects.marker(entry['policy'])==marker)
    with SecurityStore().transaction() as db:
        found=db.execute('SELECT value FROM meta WHERE key=?',(k,)).fetchone()
        require(found is not None)
        row=json.loads(found[0]); d._keys(row,('key','pin','identity_sha256','public_identity_sha256','binding','active'))
        require(row['active'] is True and row['key']==k
                and row['public_identity_sha256']==att.digest(entry['identity']))
        scope=row['binding']['scope']
        # Routing approval is for stable existing identity, not an expiring
        # factual policy. A freshly reviewed policy may reuse the identity,
        # but gets a new exact policy ID and needs its own standing authority.
        # A revoked or changed identity never inherits a mapping.
        binding=_binding(entry,scope)
        from . import integration_portfolio_successor as successor
        if successor.armed() and row['binding']['policy']==entry['policy']:
            from . import integration_operator_commission as operator
            state=operator._current()
            receipt=operator._receipt(db,state)
            pid=row['binding']['policy_id']
            require(d._id(pid) and receipt.get('successor_sha256')
                    and receipt['specs'][pid]['row_sha256']==att.digest(row))
            binding['policy_id']=pid
        record=_record_for_scope(scope)
        public,identity_sha=_current_identity(record)
        require(_identity_matches(entry['identity'],public) and identity_sha==row['identity_sha256'])
        # Existing principal/membership still grants actual owner scope.
        from .integration_policy_operator import _scope
        manifest=dict(policy_id=binding['policy_id'],actor_id='pending-'+att.digest(marker)[:40],**scope,
            operation=auto.OPERATION,policy_version=entry['policy']['version'],not_before=time.time()-1,
            expires=d._time(entry['policy']['valid_until']).timestamp(),max_atoms=entry['policy']['max_atoms'],
            allowed_axes=entry['policy']['allowed_axes'],approval_reference='subject-routing-check',
            operator=scope['owner_id'],approved=True)
        _scope(db,manifest)
        return binding,pin
