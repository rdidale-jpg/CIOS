"""Offline operator planning prototype; no grant installer or live access.

Creates a PRIVATE prospective exact-scope plan from existing authority only.
Not a grant/approval, credential creator, migration, ticket issuer or an
invitation to run against production. Use isolated stores for this proof.
"""
import json
import re

from cios.applications.flora.access import CANONICAL_OWNER_ROLES
from cios.applications.flora.enterprise_canvas.access import EnterpriseCanvasAccessRepository
from cios.applications.flora.security_store import SecurityStore, canonical, digest

ID = re.compile(r'[A-Za-z0-9][A-Za-z0-9_-]{0,127}')
OPERATION = 'integration.reconcile'
FIELDS = {'actor_id','owner_id','workspace_id','enterprise_ids','operation',
          'operator_reference','independent_review_reference','validity_days'}
DENIED = 'Prospective integration scope unavailable'


def _identifier(value):
    return isinstance(value,str) and bool(ID.fullmatch(value)) and value!='workspace-all'


def _plan(proposal):
    if not isinstance(proposal,dict) or set(proposal)!=FIELDS:
        raise ValueError('Complete exact proposal required')
    # These references identify material that an authorised operator must
    # verify later. Caller strings never establish actual approval.
    if (any(not _identifier(proposal[k]) for k in ('actor_id','owner_id','workspace_id',
              'operator_reference','independent_review_reference'))
        or proposal['actor_id']==proposal['owner_id'] or proposal['operation']!=OPERATION or
        type(proposal['validity_days']) is not int or not 1<=proposal['validity_days']<=90):
        raise ValueError('Invalid prospective operation or scope')
    ids=proposal['enterprise_ids']
    if (not isinstance(ids,list) or not 1<=len(ids)<=50 or
        any(not _identifier(x) for x in ids) or len(set(ids))!=len(ids)):
        raise ValueError('Exact non-wildcard resources required')
    return dict(proposal,enterprise_ids=sorted(ids))


def prepare_plan(proposal):
    """Private, read-only prospective scope snapshot. Never creates authority."""
    proposal=_plan(proposal)
    try:
        store=SecurityStore()
        with store.transaction() as db:
            # Existing human membership and explicit exact persisted ACL only.
            principal=db.execute('SELECT * FROM principals WHERE user_id=? AND enabled=1',
                                 (proposal['owner_id'],)).fetchone()
            member=db.execute('SELECT * FROM memberships WHERE user_id=? AND workspace_id=? AND active=1',
                              (proposal['owner_id'],proposal['workspace_id'])).fetchone()
            if (not principal or not member or
                db.execute('SELECT 1 FROM principals WHERE user_id=?',(proposal['actor_id'],)).fetchone()):
                raise PermissionError(DENIED)
            roles=set(json.loads(member['roles']))
            ids=set(json.loads(member['enterprises']))
            if not roles & CANONICAL_OWNER_ROLES or not (
                set(proposal['enterprise_ids'])<=ids or ids=={'workspace:all'}):
                raise PermissionError(DENIED)
            records=EnterpriseCanvasAccessRepository().list()
            bindings=[]
            for target in proposal['enterprise_ids']:
                matches=[r for r in records if r.enterprise_id==target]
                if len(matches)!=1:
                    raise PermissionError(DENIED)
                record=matches[0]
                acl=[x for x in record.acl if x.get('principal_id')==proposal['owner_id']]
                if (record.workspace_id!=proposal['workspace_id'] or record.owner_account!=proposal['owner_id']
                    or len(acl)!=1 or acl[0].get('role')!='owner' or not acl[0].get('grant_source')):
                    raise PermissionError(DENIED)
                bindings.append({'enterprise_id':target,'record_sha256':digest(canonical(record.to_dict()))})
            generation=db.execute("SELECT value FROM meta WHERE key='generation'").fetchone()[0]
            body={'schema':'groe-li4-prospective-delegation-v1','scope':'private_operator_review_only',
                  'proposal':proposal,'authority_generation':generation,
                  'owner_version':principal['version'],'membership_version':member['version'],
                  'membership_id':member['membership_id'],'resource_bindings':bindings,
                  'operator_approval_verified':False,'source_authority_verified':False,
                  'grant_created':False,'ticket_issuance_authorised':False}
            return body|{'plan_sha256':digest(canonical(body))}
    except (OSError,ValueError,KeyError,TypeError,PermissionError) as exc:
        raise PermissionError(DENIED) from None


def recheck_plan(plan):
    """Detect stale exact reviewed plan; matching digest is never authorisation."""
    try:
        if not isinstance(plan,dict) or plan.get('plan_sha256')!=digest(canonical({
            k:v for k,v in plan.items() if k!='plan_sha256'})):
            return 'hold_modified_plan'
        return 'exact_prospective_plan_still_current' if prepare_plan(plan['proposal'])==plan else 'hold_scope_changed'
    except (PermissionError,ValueError,KeyError,TypeError):
        return 'hold_scope_unavailable'
