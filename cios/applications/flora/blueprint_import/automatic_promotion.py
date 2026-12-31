"""LI-5 standing factual admission into the existing Blueprint engine.

Private server operation, not a public API, scheduler or alternate importer.
An unprovisioned authority store and unconfigured Source canonical-use
adapter both fail closed. The test schema is not an online migration.
"""
from contextvars import ContextVar
from dataclasses import dataclass
from datetime import datetime, timezone, date
from decimal import Decimal
from hashlib import sha256
import json
import math
import re
import sqlite3
import time

from ..access import CANONICAL_OWNER_ROLES
from ..enterprise_canvas.access import EnterpriseCanvasAccessRepository
from ..memory.claim_reconciliation import claim_key, source_key
from ..memory import structured_facts as facts
from ..memory.models import stable_observation_fingerprint, stable_observation_id
from ..memory.repository import EvidenceRepository, ObservationRepository, EnterpriseModelRepository
from ..memory.twin_inventory import _slice_for_authorized_record, fingerprints
from ..research_intelligence.source_lifecycle import integration_current_revisions as current_revisions, revision_dependencies
from ..security_store import SecurityStore, canonical, digest
from ..storage import data_path
from .archive import sha256_bytes
from .atomicity import validate_atomic_statement
from .ledger import utc_now
from .lifecycle import ImportLifecycleService
from .planning import DryRunPlanningService
from .promotion import (BlueprintPromotionError, CanonicalPromotionApproval,
                        CanonicalPromotionService, _PROMOTION_LOCK, _fp, _approval_id)
from .review import CandidateReviewDecision, review_decision_id
from .twin_governance import project_twin_identity

OPERATION='integration.promote_new_factual'
POLICY='li5-factual-append-only-v1'
MAX_SECONDS=30*86400
MAX_ATOMS=20
MAX_PACKET_BYTES=262144
EVIDENCE_FIELDS=frozenset({'evidence_id','enterprise_id','source_url','page_range','publication_date','retrieval_date',
    'supported_claim','scope','enterprise_scope','accounting_basis','period','state','metric_identity','currency',
    'display_value','reported_amount','reported_scale','normalised_amount','affected_attribute','dot_lineage','document_revisions'})
STRUCTURED_FIELDS=(EVIDENCE_FIELDS-{'accounting_basis','metric_identity','currency','display_value','reported_amount','reported_scale','normalised_amount'}) | {'fact_identity','fact_kind','fact_value','unit','basis'}
OBSERVATION_FIELDS=frozenset({'observation_id','observation_fingerprint','enterprise_id','observation_type','atomic_statement',
    'observation_date','collection_date','affected_attribute','supporting_evidence_ids','scope','effective_period','confidence','human_provenance'})
DENIED='Automatic admission authority unavailable'
ID=re.compile(r'[A-Za-z0-9][A-Za-z0-9_-]{0,127}')
HEX=re.compile(r'[0-9a-f]{64}')
COMMIT=re.compile(r'[0-9a-f]{40}')
TOKEN=re.compile(r'[A-Za-z0-9_-]{43}')
_ACTIVE=ContextVar('li5_verified_policy_execution',default=None)


class AdmissionHold(BlueprintPromotionError):
    """An explicit exception, not a default approval."""


def _id(v):
    return isinstance(v,str) and bool(ID.fullmatch(v)) and v!='workspace-all'


def _hash(v):
    raw=json.dumps(v,sort_keys=True,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode()
    if len(raw)>MAX_PACKET_BYTES: raise AdmissionHold('hold_unbounded_packet')
    return sha256(raw).hexdigest()


@dataclass(frozen=True)
class SourceAdmission:
    """Trusted Source-owner decision for the exact independently reviewed batch.

    No instance supplied by the research Dot, request, package or public
    factual-use method is accepted as an effective decision.
    """
    batch_sha256: str
    dependencies: frozenset[tuple[str,str]]
    claim_fingerprints: frozenset[str]
    owner_id: str
    workspace_id: str
    enterprise_id: str
    decision_revision: str
    permitted_uses: frozenset[str]
    purpose: str
    complete_group: bool
    expires_at: datetime


REQUIRED_USES=frozenset({'processing','numerical_reuse','canonical_factual_retention'})


def _resolve_existing_source_admission(batch_sha,dependencies,claim_fingerprints,record):
    """Resolve a separately effective signed Source operation; absent means HOLD."""
    from ..integration_delivery import source_admission
    return source_admission(batch_sha,dependencies,claim_fingerprints,record)


def _source_decision(batch_sha,deps,claims,record,lane='monetary'):
    from ..integration_delivery import source_uses,CANONICAL_PURPOSE
    required=source_uses({'fact_lane':lane},CANONICAL_PURPOSE)
    revisions=current_revisions()
    if not deps or any({r for u,r in revisions if u==url}!={rev} for url,rev in deps):
        raise AdmissionHold('hold_exact_owned_source_revision')
    proof=_resolve_existing_source_admission(batch_sha,frozenset(deps),frozenset(claims),record)
    if (not isinstance(proof,SourceAdmission) or proof.batch_sha256!=batch_sha
        or proof.dependencies!=frozenset(deps) or proof.claim_fingerprints!=frozenset(claims)
        or (proof.owner_id,proof.workspace_id,proof.enterprise_id)!=(record.owner_account,record.workspace_id,record.enterprise_id)
        or proof.complete_group is not True or proof.purpose!='owner_scoped_canonical_factual_admission'
        or not required<=proof.permitted_uses or not HEX.fullmatch(proof.decision_revision)
        or proof.expires_at.tzinfo is None or proof.expires_at<=datetime.now(timezone.utc)):
        raise AdmissionHold('hold_source_canonical_operation_or_complete_group')
    return proof


def _authority(db, credential):
    # Same protected authority store and owner/resource ACLs; no human session
    # surrogate, Context object, wildcard or caller-provided identity.
    if not isinstance(credential,str) or not TOKEN.fullmatch(credential):
        raise PermissionError(DENIED)
    h=digest(credential)
    if db.execute('SELECT 1 FROM tokens WHERE hash=?',(h,)).fetchone():
        raise PermissionError(DENIED)
    rows=db.execute('SELECT * FROM integration_promotion_policies WHERE credential_hash=?',(h,)).fetchall()
    if len(rows)!=1: raise PermissionError(DENIED)
    g=rows[0];now=time.time()
    if (g['active']!=1 or g['operation']!=OPERATION or g['policy_version'] not in {POLICY,*facts.STRUCTURED_POLICIES}
        or any(not _id(g[k]) for k in ('policy_id','actor_id','owner_id','workspace_id','enterprise_id'))
        or db.execute('SELECT 1 FROM principals WHERE user_id=?',(g['actor_id'],)).fetchone()
        or not math.isfinite(g['not_before']) or not math.isfinite(g['expires'])
        or not g['not_before']<=now<g['expires'] or g['expires']-g['not_before']>MAX_SECONDS
        or type(g['max_atoms']) is not int or not 1<=g['max_atoms']<=MAX_ATOMS):
        raise PermissionError(DENIED)
    owner=db.execute('SELECT * FROM principals WHERE user_id=? AND enabled=1',(g['owner_id'],)).fetchone()
    mem=db.execute('SELECT * FROM memberships WHERE user_id=? AND workspace_id=? AND active=1',(g['owner_id'],g['workspace_id'])).fetchone()
    if (not owner or not mem or owner['version']!=g['owner_version'] or mem['version']!=g['membership_version']
        or mem['membership_id']!=g['membership_id'] or not set(json.loads(mem['roles'])) & CANONICAL_OWNER_ROLES):
        raise PermissionError(DENIED)
    owned=set(json.loads(mem['enterprises']))
    if g['enterprise_id'] not in owned and owned!={'workspace:all'}: raise PermissionError(DENIED)
    records=[r for r in EnterpriseCanvasAccessRepository().list() if r.enterprise_id==g['enterprise_id']]
    if len(records)!=1: raise PermissionError(DENIED)
    r=records[0];entries=[a for a in r.acl if a.get('principal_id')==g['owner_id']]
    if (r.workspace_id!=g['workspace_id'] or r.owner_account!=g['owner_id'] or len(entries)!=1
        or entries[0].get('role')!='owner' or not entries[0].get('grant_source')
        or digest(canonical(r.to_dict()))!=g['resource_sha256']):
        raise PermissionError(DENIED)
    axes=json.loads(g['allowed_axes'])
    # The owner authorises exact compatible semantic axes, not arbitrary
    # candidate-defined metrics. Periods may advance within the standing term.
    if not isinstance(axes,list) or not axes or any(not isinstance(a,list) or len(a)!=5 or not all(isinstance(x,str) and x for x in a) for a in axes):
        raise PermissionError(DENIED)
    if g['policy_version']==facts.JOINT_POLICY and not facts.allowed_lanes(axes,g['policy_version'],'mixed'):
        raise PermissionError(DENIED)
    return g,r,{tuple(a) for a in axes}


def _packet(package,rows,record,axes,max_atoms,policy_version=POLICY):
    """Typed paired facts only. Entire staged batch either qualifies or holds."""
    if (not rows or len(rows)>2*max_atoms or len(rows)%2 or package.identity.enterprise_id!=record.enterprise_id
        or package.workspace_id!=record.workspace_id):
        raise AdmissionHold('hold_package_scope_or_batch_size')
    evidence={};obs=[];deps=set();groups=set();claims=set();keys=set();attrs=set();lanes=set()
    for row in rows:
        if (row.get('validation_status')!='accepted' or row.get('validation_findings')
            or row.get('source_package_ref')!=package.package_ref or row.get('source_package_sha256')!=package.package_sha256
            or row.get('import_run_id')!=package.import_run_id):
            raise AdmissionHold('hold_staging_validation_or_identity')
        cls=row.get('candidate_object_class');p=row.get('payload')
        if not isinstance(p,dict) or p.get('enterprise_id')!=record.enterprise_id or p.get('proposed_effect','create')!='create':
            raise AdmissionHold('hold_non_append_or_owner_scope')
        if any(p.get(k) for k in ('conflicts','contradicts_evidence_id','supersedes_observation_id','retired_at','contradicted_by_observation_ids','prior_canonical_version')):
            raise AdmissionHold('hold_contradiction_or_overwrite')
        if p.get('contradiction_state','none')!='none' or p.get('lifecycle_state','accepted')!='accepted':
            raise AdmissionHold('hold_noncurrent_or_disputed_candidate')
        if cls=='evidence' and row.get('truth_class')=='evidence_backed':
            structured='fact_identity' in p
            lanes.add('structured' if structured else 'monetary')
            if structured:
                if policy_version not in facts.STRUCTURED_POLICIES or set(p)-STRUCTURED_FIELDS:
                    raise AdmissionHold('hold_unsupported_structured_fields_or_policy')
                k=facts.validate(p)
                start,end=k[4].split('/')[0],k[4].split('/')[-1]
            else:
                if set(p)-EVIDENCE_FIELDS or p.get('scope')!=p.get('enterprise_scope'):
                    raise AdmissionHold('hold_unsupported_evidence_fields')
                k,amount=claim_key(p);fingerprints(p)
                start,end=k[4].split('/')
                if p.get('reported_scale')!='million' or Decimal(str(p.get('reported_amount')))*1000000!=amount:
                    raise AdmissionHold('hold_inconsistent_reported_amount')
            axis=(k[1],k[2],k[3],k[5],k[6])
            if k[5]!='actual' or axis not in axes or date.fromisoformat(end)>date.today() or not source_key(p):
                raise AdmissionHold('hold_semantic_axes_or_reported_state')
            lineage=p.get('dot_lineage',{})
            if (not COMMIT.fullmatch(lineage.get('dot_checkpoint','')) or not _id(lineage.get('dot_group_id'))
                or not HEX.fullmatch(lineage.get('dot_group_sha256','')) or lineage.get('source_locator')!=p.get('page_range')
                or not isinstance(p.get('supported_claim'),str) or not 1<=len(p['supported_claim'])<=400
                or not validate_atomic_statement(p['supported_claim']).atomic):
                raise AdmissionHold('hold_exact_research_lineage_or_atomicity')
            groups.add((lineage['dot_checkpoint'],lineage['dot_group_id'],lineage['dot_group_sha256']))
            source_rows=revision_dependencies(p)
            if not source_rows: raise AdmissionHold('hold_source_dependencies')
            for dep in source_rows:
                if not isinstance(dep,dict) or not isinstance(dep.get('url'),str) or not dep['url'].startswith('https://') or not HEX.fullmatch(dep.get('sha256','')):
                    raise AdmissionHold('hold_source_dependencies')
                deps.add((dep['url'],dep['sha256']))
            eid=p.get('evidence_id');attr=p.get('affected_attribute')
            if (not _id(eid) or eid!=row['original_source_id'] or eid in evidence or k in keys or attr in attrs
                or any((structured or existing[6] not in facts.CURRENCIES) and facts.overlaps(k,existing) for existing in keys)
                or (not structured and attr!=f'financial_performance.metrics.{k[2]}.{start}_to_{end}.actual')):
                raise AdmissionHold('hold_duplicate_identity_or_attribute')
            evidence[eid]=p;keys.add(k);attrs.add(attr);claims.add(_hash(p))
        elif cls=='observation' and row.get('truth_class')=='observed':
            if set(p)-OBSERVATION_FIELDS or type(p.get('confidence')) not in (int,float) or not 0<=p['confidence']<=100:
                raise AdmissionHold('hold_unsupported_observation_fields')
            obs.append((row,p))
        else: raise AdmissionHold('hold_unsupported_record_or_truth_class')
    if (len(groups)!=1 or len(evidence)!=len(obs)
            or (policy_version==facts.JOINT_POLICY and lanes!={'monetary','structured'})
            or (policy_version!=facts.JOINT_POLICY and len(lanes)!=1)):
        raise AdmissionHold('hold_incomplete_or_mixed_research_group')
    seen=set();oids=set()
    for row,p in obs:
        refs=p.get('supporting_evidence_ids')
        if not isinstance(refs,list) or len(refs)!=1 or refs[0] not in evidence or refs[0] in seen:
            raise AdmissionHold('hold_unpaired_observation')
        e=evidence[refs[0]];seen.add(refs[0])
        typ=facts.OBSERVATION_TYPE if 'fact_identity' in e else 'financial_metric_reported'
        end=e['period'].split('/')[-1]
        fp=stable_observation_fingerprint(record.enterprise_id,typ,e['supported_claim'],e['affected_attribute'],end)
        if (p.get('observation_type')!=typ or p.get('atomic_statement')!=e['supported_claim']
            or p.get('affected_attribute')!=e['affected_attribute'] or p.get('observation_date')!=end
            or p.get('scope')!=e['enterprise_scope'] or p.get('effective_period')!=e['period']
            or p.get('observation_fingerprint')!=fp or p.get('observation_id')!=stable_observation_id(fp)
            or p['observation_id']!=row['original_source_id'] or p['observation_id'] in oids
            or p.get('human_provenance')!={'dot_lineage':e['dot_lineage'],'scope':e['enterprise_scope'],'effective_period':e['period']}
            or p.get('collection_date')!=e['retrieval_date']):
            raise AdmissionHold('hold_observation_meaning_or_binding')
        oids.add(p['observation_id'])
    if seen!=set(evidence): raise AdmissionHold('hold_unpaired_evidence')
    batch_sha=_hash({'package_sha256':package.package_sha256,'run':package.import_run_id,'candidates':rows,
                     'enterprise':record.enterprise_id,'workspace':record.workspace_id})
    return batch_sha,deps,claims,evidence,oids,keys,attrs


def _novelty(record,evidence,oids,keys,attrs):
    """Compare against actual stored owner state, not 'no match' in LI-4 receipt."""
    er=EvidenceRepository();or_=ObservationRepository();mr=EnterpriseModelRepository()
    raw=er._stored_records();observations=or_.list()
    if any(e.get('evidence_id') in evidence for e in raw) or any(o.observation_id in oids for o in observations):
        raise AdmissionHold('hold_existing_canonical_identifier')
    scoped=_slice_for_authorized_record(record)
    _,model,obs,ev=scoped
    if model is None or set(model.attributes)!=set(mr.get(record.enterprise_id).attributes):
        raise AdmissionHold('hold_incomplete_scoped_inventory')
    own_rows=[e for e in raw if e.get('enterprise_id')==record.enterprise_id or e.get('canonical_enterprise_id')==record.enterprise_id or e.get('organisation')==record.enterprise_id]
    own_obs=[o for o in observations if o.enterprise_id==record.enterprise_id]
    if (len(own_rows)!=len(ev) or {e.get('evidence_id') for e in own_rows}!={e.get('evidence_id') for e in ev}
        or {o.observation_id for o in own_obs}!={o.observation_id for o in obs}
        or set(model.attributes)&attrs or any(o.affected_attribute in attrs for o in own_obs)):
        raise AdmissionHold('hold_incomplete_or_existing_owner_attribute')
    structured_keys={facts.key(e)[0] for e in evidence.values() if 'fact_identity' in e}
    monetary_keys=keys-structured_keys
    structured=bool(structured_keys)
    predicates={k[2] for k in keys}
    structured_predicates={k[2] for k in structured_keys}
    for e in own_rows:
        try:
            k,_=facts.key(e) if 'fact_identity' in e else claim_key(e)
        except (ValueError,TypeError,KeyError,ArithmeticError):
            # A legacy untyped statement may refer to any overlapping factual
            # predicate. Never infer novelty from a missing typed identifier.
            if (not e.get('affected_attribute') or e.get('affected_attribute') in attrs
                or e.get('metric_identity') in predicates or e.get('fact_identity') in predicates
                or (structured and facts.ambiguous_legacy(e.get('affected_attribute'),e.get('supported_claim'),structured_predicates))):
                raise AdmissionHold('hold_untyped_possible_canonical_match')
            continue
        if (k in keys or any(facts.overlaps(k,c) for c in structured_keys)
                or any(k[2]==c[2] and k[4]==c[4] for c in monetary_keys)):
            raise AdmissionHold('hold_duplicate_conflict_or_ambiguous_accounting_scope')
    if structured:
        if any(not a.startswith(facts.ATTRIBUTE_PREFIX) and facts.ambiguous_legacy(a,model.attributes[a].current_value,structured_predicates)
               for a in model.attributes):
            raise AdmissionHold('hold_untyped_possible_canonical_match')
        # Legacy identity/operation statements not encoded in the new vocabulary
        # are ambiguous where the model/observation names touch the same fact.
        for o in own_obs:
            if not o.affected_attribute.startswith(facts.ATTRIBUTE_PREFIX) and facts.ambiguous_legacy(o.affected_attribute,o.atomic_statement,structured_predicates):
                raise AdmissionHold('hold_untyped_possible_canonical_match')


def require_active_policy_execution(run_id,a,plan,package,actor,*,after_write=False):
    """Internal capability check required by the shared Blueprint executor."""
    context=_ACTIVE.get()
    if context is None: raise BlueprintPromotionError(DENIED)
    credential,db,grant,record,packet,proof,approval,before_model= context
    g,r,axes=_authority(db,credential)
    if (dict(g)!=grant or r!=record or a!=approval or actor!=g['actor_id']
        or run_id!=package.import_run_id or a.standing_policy_ref!=g['policy_id']
        or a.approval_kind!='standing_factual_policy' or _fp(plan)!=a.plan_fingerprint
        or any(e['effect_type']!='create' or e['record_class'] not in {'evidence','observation'} for e in plan['effects'])):
        raise BlueprintPromotionError(DENIED)
    batch,deps,claims,evidence,_,_,_=packet
    lane=facts.lane_for_evidence(evidence.values())
    if _source_decision(batch,deps,claims,r,lane)!=proof:
        raise AdmissionHold('hold_source_decision_changed')
    if not after_write: _novelty(record,*packet[3:])
    else:
        evidence,oids,_,attrs=packet[3:]
        model=EnterpriseModelRepository().get(r.enterprise_id)
        expected=set(before_model)|attrs
        if set(model.attributes)!=expected or any(model.attributes[k]!=v for k,v in before_model.items()):
            raise AdmissionHold('hold_unexpected_model_change')
        for e in evidence.values():
            attr=model.attributes[e['affected_attribute']]
            kind=facts.OBSERVATION_TYPE if 'fact_identity' in e else 'financial_metric_reported'
            fp=stable_observation_fingerprint(r.enterprise_id,kind,e['supported_claim'],e['affected_attribute'],e['period'].split('/')[-1])
            expected_oid=stable_observation_id(fp)
            if ((attr.current_value!=e['supported_claim'] if 'fact_identity' in e else Decimal(str(attr.current_value))!=Decimal(str(e['normalised_amount'])))
                    or expected_oid not in oids or set(attr.observation_ids)!={expected_oid} or set(attr.evidence_ids)!={e['evidence_id']}):
                raise AdmissionHold('hold_projection_readback')
        if any(not ObservationRepository().get(oid) for oid in oids):
            raise AdmissionHold('hold_observation_readback')


def run_standing_admission(credential,import_run_id):
    """One transaction using existing Blueprint staging, plan and promotion.

    Input is an opaque credential and staged import identifier only; no
    approval, policy, scope, Source decision or human identity in the request.
    A standing policy applies to compatible future groups without per-batch
    human approval; a trusted record and effective Source approval are mandatory.
    """
    if not _id(import_run_id): raise PermissionError(DENIED)
    store=SecurityStore();service=CanonicalPromotionService()
    try:
        with store.transaction() as db:
            g,r,axes=_authority(db,credential)
            packages=[p for p in service.registry.list() if p.import_run_id==import_run_id and p.identity.enterprise_id==r.enterprise_id and p.workspace_id==r.workspace_id]
            if len(packages)!=1: raise PermissionError(DENIED)
            package=packages[0]
            rows=service.staging.list_candidates(import_run_id)
            packet=_packet(package,rows,r,axes,g['max_atoms'],g['policy_version'])
            batch,deps,claims,*_=packet
            # Exact successful batch replay, still scoped to the active grant.
            receipt=db.execute('SELECT batch_sha256,result FROM integration_promotion_receipts WHERE policy_id=? AND import_run_id=?',(g['policy_id'],import_run_id)).fetchone()
            if receipt:
                if receipt['batch_sha256']!=batch: raise AdmissionHold('hold_changed_replay')
                return {'status':'repeat_no_change','canonical_mutations':0}
            if ImportLifecycleService().get(import_run_id).state=='promoted':
                raise AdmissionHold('hold_existing_promotion')
            # Preserve exact original immutable archive hash.
            if sha256_bytes(data_path(package.archive_path).read_bytes())!=package.package_sha256:
                raise AdmissionHold('hold_package_checksum')
            proof=_source_decision(batch,deps,claims,r,facts.lane_for_evidence(packet[3].values()))
            _novelty(r,*packet[3:])
            if service.reviews.latest_by_candidate(import_run_id) or service.mappings.list(import_run_id):
                raise AdmissionHold('hold_existing_review_or_mapping')
            if not _PROMOTION_LOCK.acquire(blocking=False):
                raise AdmissionHold('hold_concurrent_promotion')
            try:
                # Same recoverable whole-data-root journal used by the verified
                # human write boundary, including writes after Blueprint's file
                # compensation (e.g. policy receipt or audit commit failure).
                from ..protected_storage import ProtectedJournal
                ProtectedJournal(store).begin(db)
                # Existing append-only candidate review objects, attributed to
                # the actual non-human actor and standing policy (never a human).
                actor=g['actor_id'];reason='Verified standing factual policy '+g['policy_id']+'; exact source decision '+proof.decision_revision
                for row in rows:
                    cid=row['candidate_record_id']
                    reviewed=CandidateReviewDecision('1.0',review_decision_id(cid,'approve',actor),cid,import_run_id,
                       package.package_ref,row['original_source_id'],row['candidate_object_class'],'approve',actor,utc_now(),reason)
                    service.reviews.save(reviewed);service.ledger.append('candidate_review_decision_recorded',reviewed.to_dict())
                planner=DryRunPlanningService()
                saved_plan=planner._create_scoped_plan(import_run_id,actor,None,package,rows)
                plan=service._load_plan(import_run_id,saved_plan.plan_id)
                if (plan['expected_canonical_mutation_count']!=len(rows) or len(plan['effects'])!=len(rows)
                    or any(e['effect_type']!='create' or e['record_class'] not in {'evidence','observation'} or e.get('conflicts') for e in plan['effects'])):
                    raise AdmissionHold('hold_non_create_blueprint_effect')
                service._assert_constructor_valid(import_run_id,plan)
                service._validate_evidence_plan(import_run_id,plan,package)
                a=CanonicalPromotionApproval('1.0',_approval_id(plan['plan_id'],actor),plan['plan_id'],import_run_id,
                    package.package_ref,package.package_sha256,actor,utc_now(),reason,tuple(plan['effects']),len(rows),(),
                    'Invalid if standing authority, exact Source review, scope or staged batch changes',_fp(plan),
                    service._reviews_fingerprint(import_run_id),_fp(service.mappings.list(import_run_id)),
                    twin_identity_fingerprint=_fp(project_twin_identity(package).to_dict()),
                    candidate_fingerprint=_fp(rows),approval_kind='standing_factual_policy',standing_policy_ref=g['policy_id'])
                service.repo.save_approval(a);a=service.repo.load_approval(import_run_id,a.approval_id);service.ledger.append('canonical_promotion_approved',a.to_dict())
                before_model=EnterpriseModelRepository().get(r.enterprise_id).attributes.copy()
                token=_ACTIVE.set((credential,db,dict(g),r,packet,proof,a,before_model))
                try: result=service._execute_authorized_plan(import_run_id,a,plan,package,actor,None)
                finally: _ACTIVE.reset(token)
                if result.final_execution_status!='succeeded' or result.actual_mutation_count!=len(rows):
                    raise AdmissionHold('hold_promotion_receipt')
                # Commit receipt with authority and existing protected journal.
                db.execute('INSERT INTO integration_promotion_receipts(policy_id,import_run_id,batch_sha256,result) VALUES(?,?,?,?)',
                           (g['policy_id'],import_run_id,batch,result.promotion_execution_id))
                store.audit(db,'standing_factual_admission',policy_id=g['policy_id'],actor_id=actor,
                            workspace_id=r.workspace_id,enterprise_id=r.enterprise_id,batch_sha256=batch,
                            operation=OPERATION,execution_id=result.promotion_execution_id,mutations=result.actual_mutation_count)
                return {'status':'promoted_factual_increment','canonical_mutations':result.actual_mutation_count}
            finally: _PROMOTION_LOCK.release()
    except AdmissionHold as exc:
        return {'status':str(exc),'canonical_mutations':0}
    except (PermissionError,sqlite3.Error,OSError,ValueError,TypeError,KeyError,AttributeError,ArithmeticError):
        raise PermissionError(DENIED) from None
