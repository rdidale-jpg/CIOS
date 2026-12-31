"""Prepare an *unsigned* complete financial-group candidate from pinned Dot data.

The review service must independently confirm completeness, factual accuracy,
canonical subject/axes and original revisions before signing a reviewed receipt.
This is deterministic preparation, not a signer, authority, data import, Source
decision or production client. Never output credentials or private identifiers
to public GitHub; invoke the archive builder only inside the reviewed operator
environment with its independently established scope.
"""
from collections import Counter
from datetime import date
from decimal import Decimal, localcontext
from hashlib import sha256, sha1
import io
import json
from pathlib import Path
import re
import subprocess
import zipfile

from cios.applications.flora.integration_delivery import canonical_bytes, MAX_ARCHIVE_BYTES
from cios.applications.flora.memory.models import stable_observation_fingerprint, stable_observation_id
from cios.applications.flora.memory.financial_projection import _decimal, _format
from cios.applications.flora.blueprint_import.atomicity import validate_atomic_statement

ROOT=Path(__file__).resolve().parents[2]
DIR='docs/research/mundara-dot-pilot-20261227/'
CHECKPOINT='71826956570d62ba979adc574ade2cb13b968aad'
REFERENCE_BASE='63edd9e9efbd774aec7d80e8d0930b3ee3d41e89'
# False-completeness risk: assess each group in full. No selecting individual
# atoms from mixed, nonmonetary, unverifiable or oversized groups.
NEW='candidate_new_axis_in_reviewed_worklist'
CURRENCIES={'GBP m':'GBP','USD m':'USD','EUR m':'EUR','GBP million':'GBP','USD million':'USD','EUR million':'EUR'}
SUBJECTS={'Lloyds Banking Group plc','easyJet plc'}


def git_blob(checkpoint,path):
    if not re.fullmatch(r'[0-9a-f]{40}',checkpoint) or not path.startswith(DIR) or '..' in path.split('/') or not path.endswith('.json'):
        raise ValueError('Unapproved research locator')
    raw=subprocess.check_output(['git','show',checkpoint+':'+path],cwd=ROOT)
    if len(raw)>8*1024*1024:raise ValueError('Unbounded research input')
    return raw,sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()


def h(value):return sha256(canonical_bytes(value)).hexdigest()


def assess_group(row,manifest):
    """Return all exact dependencies and every eligible atom, or explicit HOLD."""
    reasons=set()
    metrics=row.get('metrics')
    if row.get('classification')!='fact_attributed_to_issuer_or_regulator':reasons.add('not_reported_fact_group')
    if row.get('enterprise') not in SUBJECTS:reasons.add('unreviewed_subject')
    if not isinstance(metrics,list) or not 1<=len(metrics)<=20:
        reasons.add('missing_or_oversized_complete_metric_group')
        metrics=[] if not isinstance(metrics,list) else metrics
    if any(m.get('disposition')!=NEW for m in metrics):reasons.add('mixed_revalidation_or_held_group')
    if any(m.get('unit') not in CURRENCIES for m in metrics):reasons.add('unsupported_unit_in_complete_group')
    aliases={}
    for source in manifest['sources']:
        for a in source['source_aliases']:
            md=a['metadata'];sid=md.get('source_id')
            if not isinstance(sid,str):continue
            if sid in aliases:raise ValueError('Ambiguous source alias')
            aliases[sid]=(source,md)
    refs={}
    for ref in row.get('source_refs',[]):
        sid=ref.get('source_id')
        if sid not in aliases or sid in refs or not isinstance(ref.get('location',ref.get('locator')),str):
            reasons.add('unresolved_exact_source_occurrence');continue
        refs[sid]=ref
    atoms=[];semantic=set();attrs=set();used=set();deps=set()
    if not refs:reasons.add('unresolved_exact_source_occurrence')
    for m in metrics:
        try:
            sid=m['source_id'];source,md=aliases[sid];ref=refs[sid]
            url,revision=source['exact_original_url'],source['sha256']
            if not url.startswith('https://') or not re.fullmatch(r'[0-9a-f]{64}',revision) or md['original_bytes_sha256']!=revision or md['original_url']!=url:
                raise ValueError('source')
            if m.get('source_revision_key') not in (None,source['revision_key']):raise ValueError('revision')
            locator=m.get('locator') or ref.get('location') or ref.get('locator')
            if not isinstance(locator,str) or not locator.strip():raise ValueError('locator')
            start,end=m['period'].split('/')
            if date.fromisoformat(start)>=date.fromisoformat(end) or date.fromisoformat(end)>date.today():raise ValueError('period')
            metric=m['metric'];scope=m['scope'];basis=m['basis'];currency=CURRENCIES[m['unit']]
            if not re.fullmatch(r'[a-z][a-z0-9_]{0,95}',metric) or not scope or not basis:raise ValueError('meaning')
            amount=_decimal(str(m['value']))
            with localcontext() as ctx:
                ctx.prec=220
                _decimal(str(amount.scaleb(6)))
            pub,ret=md['document_date'],md['retrieval_date']
            if date.fromisoformat(pub)>date.fromisoformat(ret):raise ValueError('source chronology')
            key=(scope,metric,basis,m['period'],currency)
            attr=(metric,m['period'])
            if key in semantic or attr in attrs:raise ValueError('ambiguous metric attribute')
            semantic.add(key);attrs.add(attr);used.add(sid);deps.add((url,revision))
            atoms.append(dict(metric=metric,scope=scope,basis=basis,period=m['period'],currency=currency,
                amount=str(amount),locator=locator,url=url,revision=revision,published=pub,retrieved=ret,
                source_alias=sid,publisher=md['publisher']))
        except (KeyError,TypeError,ValueError,ArithmeticError,AttributeError):
            reasons.add('unresolved_or_ambiguous_typed_atom')
    if used!=set(refs):reasons.add('uncovered_group_source_dependency')
    if reasons:return {'status':'hold_complete_group','reasons':sorted(reasons),'metric_count':len(metrics)}
    return {'status':'structurally_prepared_unsigned','reasons':[], 'metric_count':len(metrics),
            'atoms':atoms,'dependencies':[{'url':u,'sha256':r} for u,r in sorted(deps)]}


def load_group(checkpoint,path,expected_blob,manifest_path,expected_manifest_blob,group_id,expected_group):
    data,blob=git_blob(checkpoint,path);source,source_blob=git_blob(checkpoint,manifest_path)
    if blob!=expected_blob or source_blob!=expected_manifest_blob:raise ValueError('Research blob changed')
    rows=json.loads(data)['records']
    matches=[r for r in rows if r.get('id')==group_id]
    if len(matches)!=1 or h(matches[0])!=expected_group:raise ValueError('Complete group changed')
    return matches[0],json.loads(source)


def build_unsigned(row,manifest,*,scope,checkpoint,path,blob,policy_id,allowed_axes,review_confidence,source_labels=None):
    """Build only exact, complete, typed archive; actual independent review still required."""
    result=assess_group(row,manifest)
    if result['status']!='structurally_prepared_unsigned':return result,None
    return serialize_unsigned_atoms(row,result,scope=scope,checkpoint=checkpoint,path=path,blob=blob,
        policy_id=policy_id,allowed_axes=allowed_axes,review_confidence=review_confidence,source_labels=source_labels)


def monetary_records(atoms,*,owner,subject,group_id,group_hash,checkpoint,path,review_confidence,source_labels):
    """Pure formatting of already independently verified whole-group money positions."""
    records=[];claims=[]
    for a in atoms:
        start,end=a['period'].split('/');attr=f"financial_performance.metrics.{a['metric']}.{start}_to_{end}.actual"
        # Preserve the canonical metric identity; use a precise display label
        # for the statutory metric, not an assertion of a before/after change.
        metric_label = {"profit_before_tax": "pre-tax profit"}.get(a["metric"], a["metric"].replace("_", " "))
        statement=f"{subject} reported {metric_label} {a['currency']} {a['amount']} million for the period ended {end}."
        if not validate_atomic_statement(statement).atomic:
            raise ValueError('Non-atomic monetary statement')
        eid='EVID-LI6-'+h([owner,a['scope'],a['basis'],attr,a['url'],a['revision'],a['locator'],a['amount']])[:24].upper()
        fingerprint=stable_observation_fingerprint(owner,'financial_metric_reported',statement,attr,end)
        oid=stable_observation_id(fingerprint)
        lineage=dict(dot_checkpoint=checkpoint,dot_file=path,dot_group_id=group_id,dot_group_sha256=group_hash,
            source_url=a['url'],source_revision=a['revision'],source_locator=a['locator'],source_reported_label=source_labels[a['metric']] if source_labels is not None else a['metric'],
            publisher=a['publisher'],published=a['published'],retrieved_at=a['retrieved'],scope=a['scope'],
            basis=a['basis'],period_start=start,period_end=end,measurement_state='actual')
        amount=Decimal(a['amount'])
        with localcontext() as ctx:
            ctx.prec=220
            normalized=amount.scaleb(6)
        display={'GBP':'£','USD':'US$','EUR':'€'}[a['currency']]+_format(amount)+'m'
        e=dict(evidence_id=eid,enterprise_id=owner,source_url=a['url'],page_range=a['locator'],publication_date=a['published'],
            retrieval_date=a['retrieved'],supported_claim=statement,scope=a['scope'],enterprise_scope=a['scope'],
            accounting_basis=a['basis'],period=a['period'],state='actual',metric_identity=a['metric'],currency=a['currency'],
            display_value=display,reported_amount=a['amount'],reported_scale='million',
            normalised_amount=str(normalized),affected_attribute=attr,dot_lineage=lineage)
        o=dict(observation_id=oid,observation_fingerprint=fingerprint,enterprise_id=owner,observation_type='financial_metric_reported',
            atomic_statement=statement,observation_date=end,collection_date=a['retrieved'],affected_attribute=attr,
            supporting_evidence_ids=[eid],scope=a['scope'],effective_period=a['period'],confidence=review_confidence,
            human_provenance=dict(dot_lineage=lineage,scope=a['scope'],effective_period=a['period']))
        records.extend([('evidence','evidence_backed',eid,e),('observation','observed',oid,o)])
        claims.append(h(e))
    return records,claims


def serialize_unsigned_atoms(row,result,*,scope,checkpoint,path,blob,policy_id,allowed_axes,review_confidence,source_labels=None,subject=None,group_id=None):
    """Shared deterministic archive formatting only; never verify or grant authority.

    The legacy assessor and the independent factory verifier each supply an
    already prepared whole-group result. The server still verifies the exact
    signed group, Source operations, scope, standing policy and actual novelty.
    """
    if result['status']!='structurally_prepared_unsigned':return result,None
    if set(scope)!={'owner_id','workspace_id','enterprise_id'} or not all(re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,127}',v) and v!='workspace-all' for v in scope.values()):
        raise ValueError('Explicit candidate scope only; not an authority')
    if type(review_confidence) not in (int,float) or not 0<=review_confidence<=100:
        raise ValueError('Explicit reviewed confidence required; not an invented score')
    axes={tuple(a) for a in allowed_axes}
    if any((a['scope'],a['metric'],a['basis'],'actual',a['currency']) not in axes for a in result['atoms']):
        return {'status':'hold_complete_group','reasons':['unapproved_semantic_axis'],'metric_count':result['metric_count']},None
    if source_labels is not None:
        if (not isinstance(source_labels,dict) or set(source_labels)!={a['metric'] for a in result['atoms']}
                or not all(isinstance(v,str) and 0<len(v)<=120 and v.strip()==v
                           and not any(ord(c)<32 for c in v) for v in source_labels.values())):
            raise ValueError('Exact independently reviewed original labels required')
    # Stable statement and identity, do not copy original issuer text or use
    # caller-provided candidate IDs. No inferred/calculated value is admitted.
    records=[];claims=[];group_hash=h(row);owner=scope['enterprise_id']
    subject=row.get('enterprise') if subject is None else subject
    group_id=row.get('id') if group_id is None else group_id
    if not isinstance(subject,str) or not subject.strip() or not isinstance(group_id,str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,127}',group_id):
        raise ValueError('Explicit verified original subject and group identity required')
    try:
        records,claims=monetary_records(result['atoms'],owner=owner,subject=subject,group_id=group_id,
            group_hash=group_hash,checkpoint=checkpoint,path=path,review_confidence=review_confidence,source_labels=source_labels)
    except ValueError:
        return {'status':'hold_complete_group','reasons':['non_atomic_statement'],'metric_count':result['metric_count']},None
    files={}
    for rc in ('evidence','observation'):
        files[f'records/{rc}.ndjson']=b''.join(canonical_bytes(dict(external_id=i,record_class=r,truth_class=t,payload=p))+b'\n' for r,t,i,p in records if r==rc)
    man=dict(package_id='li6-'+h([checkpoint,group_id,owner])[:24],package_version='1.0.0',enterprise_id=owner,profile_version='1.0',
        files=[dict(path=p,sha256=sha256(b).hexdigest(),required=True) for p,b in files.items()],
        record_sets=[dict(record_class=rc,path=f'records/{rc}.ndjson',count=len(claims),required=True) for rc in ('evidence','observation')])
    stream=io.BytesIO()
    with zipfile.ZipFile(stream,'w') as z:
        for filename,content in [('blueprint_manifest.json',canonical_bytes(man)),*files.items()]:
            z.writestr(zipfile.ZipInfo(filename,date_time=(2026,1,1,0,0,0)),content)
    raw=stream.getvalue()
    if len(raw)>MAX_ARCHIVE_BYTES or sum(map(len,files.values()))+len(canonical_bytes(man))>MAX_ARCHIVE_BYTES:
        return {'status':'hold_complete_group','reasons':['oversized_archive'],'metric_count':result['metric_count']},None
    # Unsigned fields, no complete_group flag, review reference, effective
    # Source approval, signing key or actual machine token is generated.
    return dict(status='prepared_unsigned_independent_review_required',checkpoint=checkpoint,group_id=group_id,
        group_sha256=group_hash,archive_sha256=sha256(raw).hexdigest(),research_path=path,research_blob=blob,
        scope=scope,policy_id=policy_id,dependencies=result['dependencies'],claim_fingerprints=sorted(claims),
        metric_count=len(claims),authority='none'),raw
