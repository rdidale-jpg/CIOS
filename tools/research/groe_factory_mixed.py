"""Construct one unsigned V3 archive from one complete independently verified group.

Typed money and structured positions use the exact existing formatters. There
are no intermediate subgroup archives, policy offers, Source grants or writes.
The existing Blueprint owner revalidates the complete archive and transaction.
"""
import base64
import io
import zipfile
from datetime import datetime, timedelta, timezone
from hashlib import sha256
from types import SimpleNamespace

from cios.applications.flora import integration_delivery as d
from cios.applications.flora.blueprint_import import automatic_promotion as auto
from cios.applications.flora.memory import structured_facts as vocabulary
from . import groe_factory_delivery as factory, groe_factory_facts as facts
from . import groe_factory_inventory as inv, groe_factory_verify as verify


def prepare(group,row,plan,read_original,*,checkpoint,blob):
    """Require a separate mixed policy; neither legacy policy can be combined."""
    verify.require(plan.fact_lane=='mixed' and plan.policy_version==vocabulary.JOINT_POLICY
                   and vocabulary.allowed_lanes(plan.allowed_axes,plan.policy_version,'mixed')
                   and 2<=len(plan.semantics.rules)<=plan.max_atoms<=auto.MAX_ATOMS
                   and len(plan.candidate_axes)==len(plan.sources)==len(plan.semantics.rules)
                   and (not plan.candidate_axis_values or len(plan.candidate_axis_values)==len(plan.sources))
                   and inv.first(row,'enterprise','subject','profile','entity','profile_key')==group.subject
                   and inv.first(row,'id','observation_id','group_id')==group.id)
    result=verify.verify(group,row,plan.semantics,read_original)
    verify.require(result['matched_fields']==len(plan.semantics.rules))
    monetary=[i for i,r in enumerate(plan.semantics.rules) if r.unit in factory.prep.CURRENCIES]
    structured=[i for i in range(len(plan.semantics.rules)) if i not in monetary]
    verify.require(bool(monetary) and bool(structured))
    atoms,labels=factory.format_verified_money(row,group,plan,indices=monetary)
    verify.require(all(isinstance(v,str) and 0<len(v)<=120 and v.strip()==v
                       and not any(ord(c)<32 for c in v) for v in labels.values()))
    owner=plan.scope['enterprise_id']
    records,claims=factory.prep.monetary_records(atoms,owner=owner,subject=group.subject,
        group_id=group.id,group_hash=group.digest,checkpoint=checkpoint,path=group.path,
        review_confidence=plan.confidence,source_labels=labels)
    fp=facts.FactPlan(plan.semantics,plan.sources,plan.candidate_axes,owner,
                      plan.allowed_axes,plan.candidate_axis_values)
    for e,o in facts.format_verified_pairs(group,row,fp,checkpoint=checkpoint,indices=structured):
        vocabulary.validate(e)
        records.extend([('evidence','evidence_backed',e['evidence_id'],e),
                        ('observation','observed',o['observation_id'],o|{'confidence':plan.confidence})])
        claims.append(d._digest(e))
    verify.require(len(claims)==len(set(claims))==len(plan.semantics.rules))
    # A single exact archive, one complete research digest.
    files={f'records/{kind}.ndjson':b''.join(d.canonical_bytes(
        dict(external_id=i,record_class=r,truth_class=t,payload=p))+b'\n'
        for r,t,i,p in records if r==kind) for kind in ('evidence','observation')}
    manifest=dict(package_id='li9-'+d._digest([checkpoint,group.id,owner])[:24],
        package_version='1.0.0',enterprise_id=owner,profile_version='1.0',
        files=[dict(path=p,sha256=sha256(b).hexdigest(),required=True) for p,b in files.items()],
        record_sets=[dict(record_class=k,path=f'records/{k}.ndjson',count=len(claims),required=True)
                     for k in ('evidence','observation')])
    stream=io.BytesIO()
    with zipfile.ZipFile(stream,'w') as z:
        for name,data in [('blueprint_manifest.json',d.canonical_bytes(manifest)),*files.items()]:
            z.writestr(zipfile.ZipInfo(name,date_time=(2026,1,1,0,0,0)),data)
    content=stream.getvalue()
    verify.require(len(content)<=d.MAX_ARCHIVE_BYTES)
    archive_sha=sha256(content).hexdigest()
    # Read-only exact same packet validation as the protected owner; actual
    # staging and owner/Source check are still required independently.
    pkg=SimpleNamespace(identity=SimpleNamespace(enterprise_id=owner),
        workspace_id=plan.scope['workspace_id'],package_ref='mixed-review',
        package_sha256=archive_sha,import_run_id='mixed-review')
    target=SimpleNamespace(enterprise_id=owner,workspace_id=plan.scope['workspace_id'])
    staged=[dict(validation_status='accepted',validation_findings=[],source_package_ref=pkg.package_ref,
        source_package_sha256=archive_sha,import_run_id=pkg.import_run_id,candidate_object_class=r,
        truth_class=t,original_source_id=i,payload=p) for r,t,i,p in records]
    try:
        _,deps,verified_claims,*_=auto._packet(pkg,staged,target,set(map(tuple,plan.allowed_axes)),
                                               plan.max_atoms,plan.policy_version)
    except auto.AdmissionHold:
        raise verify.ReviewHold('Mixed group failed protected packet validation') from None
    verify.require(deps==set(group.pairs) and verified_claims==set(claims))
    now=datetime.now(timezone.utc);end=d._time(plan.valid_until)
    verify.require(now<end<=now+timedelta(days=30))
    base=dict(schema=d.SCHEMA,issuer_role='review',issued_at=now.isoformat().replace('+00:00','Z'),
              expires_at=min(end,now+timedelta(minutes=10)).isoformat().replace('+00:00','Z'))
    review=base|dict(kind='reviewed_group',checkpoint=checkpoint,group_id=group.id,
        group_sha256=group.digest,archive_sha256=archive_sha,scope=plan.scope,
        dependencies=[dict(url=u,sha256=h) for u,h in sorted(deps)],
        claim_fingerprints=sorted(claims),repository=d.REPO,repository_id=d.REPO_ID,
        research_pr=d.RESEARCH_PR,research_blob=blob,research_path=group.path,complete_group=True,
        review_reference=plan.semantics.semantic_review_ref,policy_id=plan.policy_id,fact_lane='mixed')
    queue=base|dict(kind='bounded_cycle',groups=[dict(checkpoint=checkpoint,group_id=group.id,
        scope=plan.scope,policy_id=plan.policy_id,priority=min(3,group.priority+1))])
    return dict(review=review,queue=queue,offer=None,archive=base64.b64encode(content).decode())
