"""Resolve reviewed PUBLIC subject packages to existing PRIVATE owner scope.

No caller can specify a private target. The reviewed immutable workload signs
the complete public packet; the server alone supplies the already reviewed
mapping. A mapping is neither an ACL nor Source nor promotion permission.
The existing delivery/admission owners still check all those boundaries.
"""
from copy import deepcopy
from dataclasses import replace
from datetime import datetime, timezone
from hashlib import sha256
from io import BytesIO
from types import SimpleNamespace
import base64
import os
import zipfile

from . import integration_attestation as att, integration_delivery as d
from .memory import structured_facts as facts
from .memory.models import stable_observation_fingerprint, stable_observation_id

SCHEMA = 'groe-public-subject-v1'
BINDINGS_ENV = 'FLORA_GROE_PUBLIC_SUBJECT_BINDINGS'
PIN_ENV = 'FLORA_GROE_PUBLIC_SUBJECT_BINDINGS_SHA256'
MARKER = 'public_subject'
PUBLIC = 'public-review'
SECTORS = ('banking','aviation','government','technology','telecommunications','energy')
POLICY_FIELDS = {'sector','subject','allowed_axes','max_atoms','confidence','valid_until',
                 'version','lane','max_groups_per_cycle','proposal_group'}


def require(ok):
    if not ok:
        raise PermissionError('Public subject binding unavailable')


def marker(policy):
    d._keys(policy,POLICY_FIELDS)
    require(policy['sector'] in SECTORS and isinstance(policy['subject'],str)
            and 0<len(policy['subject'])<=300 and policy['lane'] in ('monetary','structured','mixed')
            and policy['version']==facts.policy_for_lane(policy['lane']))
    return dict(schema=SCHEMA,sector=policy['sector'],subject=policy['subject'],
                lane=policy['lane'],policy_sha256=att.digest(policy))


def public_scope(binding):
    identity=att.digest([binding['sector'],binding['subject'],binding['lane']])
    return dict(owner_id=PUBLIC,workspace_id=PUBLIC,enterprise_id='research-'+identity[:40]), 'review-'+identity[:40]


def _configured(binding):
    raw=os.getenv(BINDINGS_ENV,'')
    pin=os.getenv(PIN_ENV,'')
    if not raw and not pin:
        from .integration_subject_commission import configured
        return configured(binding)
    require(0<len(raw)<=1000000 and d._hex(pin) and sha256(raw.encode()).hexdigest()==pin)
    config=d._json(raw)
    d._keys(config,('schema','bindings'))
    require(config['schema']==SCHEMA and isinstance(config['bindings'],list)
            and 0<len(config['bindings'])<=250)
    targets=[]
    seen=set(); scopes=set(); policy_ids=set()
    for entry in config['bindings']:
        d._keys(entry,('policy','scope','policy_id'))
        m=marker(entry['policy'])
        scope=entry['scope']; d._keys(scope,('owner_id','workspace_id','enterprise_id'))
        require(all(d._id(v) and v!=PUBLIC and not v.startswith('research-') for v in scope.values())
                and d._id(entry['policy_id']) and not entry['policy_id'].startswith('review-'))
        subject=(m['sector'],m['subject'],m['lane'])
        target=(tuple(sorted(scope.items())),m['lane'])
        require(subject not in seen and target not in scopes and entry['policy_id'] not in policy_ids)
        seen.add(subject); scopes.add(target); policy_ids.add(entry['policy_id'])
        if m==binding: targets.append(entry)
    require(len(targets)==1 and d._time(targets[0]['policy']['valid_until'])>datetime.now(timezone.utc))
    return targets[0],pin


def binding_receipt(binding):
    entry,_=_configured(binding)
    return {'marker':binding,'entry_sha256':att.digest(entry)}


def recheck(receipt,scope,policy_id):
    d._keys(receipt,('marker','entry_sha256'))
    entry,_=_configured(receipt['marker'])
    require(att.digest(entry)==receipt['entry_sha256'] and entry['scope']==scope
            and entry['policy_id']==policy_id)


def _eid(e, enterprise):
    line=e['dot_lineage']
    if 'fact_identity' in e:
        axis=[e['scope'],e['fact_identity'],e['basis'],'actual',e['unit']]
        return 'EVID-FACT-'+d._digest([enterprise,axis,e['period'],[e['source_url'],line['source_revision']],
                                      e['page_range'],e['fact_value']])[:24].upper()
    return 'EVID-LI6-'+d._digest([enterprise,e['scope'],e['accounting_basis'],e['affected_attribute'],
            e['source_url'],line['source_revision'],e['page_range'],e['reported_amount']])[:24].upper()


def _manifest(review,files,count,enterprise):
    prefix={'monetary':'li6-','structured':'li8-','mixed':'li9-'}[review['fact_lane']]
    return dict(package_id=prefix+d._digest([review['checkpoint'],review['group_id'],enterprise])[:24],
        package_version='1.0.0',enterprise_id=enterprise,profile_version='1.0',
        files=[dict(path=p,sha256=sha256(b).hexdigest(),required=True) for p,b in files.items()],
        record_sets=[dict(record_class=k,path=f'records/{k}.ndjson',count=count,required=True)
                     for k in ('evidence','observation')])


def _rows(rows,review,scope,policy):
    # The public reviewer needs marker/scope only; canonical owner imports
    # belong exclusively to the existing server-side validation path.
    from .blueprint_import import automatic_promotion as auto
    p=SimpleNamespace(identity=SimpleNamespace(enterprise_id=scope['enterprise_id']),
                      workspace_id=scope['workspace_id'],package_ref='public-binding',
                      package_sha256=review['archive_sha256'],import_run_id='public-binding')
    record=SimpleNamespace(enterprise_id=scope['enterprise_id'],workspace_id=scope['workspace_id'])
    candidate=[dict(validation_status='accepted',validation_findings=[],source_package_ref=p.package_ref,
        source_package_sha256=p.package_sha256,import_run_id=p.import_run_id,candidate_object_class=r['record_class'],
        truth_class=r['truth_class'],original_source_id=r['external_id'],payload=r['payload']) for r in rows]
    _,deps,claims,evidence,_,_,_=auto._packet(p,candidate,record,
       {tuple(a) for a in policy['allowed_axes']},policy['max_atoms'],policy['version'])
    require(set(deps)==set(d._pairs(review['dependencies'])) and claims==set(review['claim_fingerprints']))
    require(auto.facts.lane_for_evidence(evidence.values())==review['fact_lane'])
    for e in evidence.values():
        line=e['dot_lineage']
        require(all(line[k]==review[v] for k,v in (('dot_checkpoint','checkpoint'),('dot_group_id','group_id'),
                    ('dot_group_sha256','group_sha256'),('dot_file','research_path'))))
        if 'fact_identity' in e:
            require(line['reported_subject']==policy['subject'])
        else:
            require(e['supported_claim'].startswith(policy['subject']+' reported '))
        require(_eid(e,scope['enterprise_id'])==e['evidence_id'])


def _rebind_archive(raw,review,scope,policy):
    from .blueprint_import import automatic_promotion as auto
    paths=['blueprint_manifest.json','records/evidence.ndjson','records/observation.ndjson']
    require(0<len(raw)<=d.MAX_ARCHIVE_BYTES and sha256(raw).hexdigest()==review['archive_sha256'])
    with zipfile.ZipFile(BytesIO(raw)) as z:
        members=z.infolist()
        require([m.filename for m in members]==paths and all(not m.is_dir() and m.flag_bits==0
                 and m.compress_type==zipfile.ZIP_STORED for m in members)
                 and sum(m.file_size for m in members)<=auto.MAX_PACKET_BYTES)
        content={p:z.read(p) for p in paths}
    files={p:content[p] for p in paths[1:]}
    rows={}
    for kind,path in zip(('evidence','observation'),paths[1:]):
        rows[kind]=[d._json(line) for line in files[path].splitlines()]
        for r in rows[kind]:
            d._keys(r,('external_id','record_class','truth_class','payload'))
            require(r['record_class']==kind and r['truth_class']==('evidence_backed' if kind=='evidence' else 'observed'))
    count=len(rows['evidence'])
    require(0<count<=policy['max_atoms'] and len(rows['observation'])==count
            and d._json(content[paths[0]])==_manifest(review,files,count,review['scope']['enterprise_id']))
    _rows(rows['evidence']+rows['observation'],review,review['scope'],policy)
    ids={}; enterprise=scope['enterprise_id']
    for r in rows['evidence']:
        e=r['payload'];old=e['evidence_id']; e['enterprise_id']=enterprise
        e['evidence_id']=_eid(e,enterprise); r['external_id']=e['evidence_id']; ids[old]=e['evidence_id']
    for r in rows['observation']:
        o=r['payload']; o['enterprise_id']=enterprise
        o['supporting_evidence_ids']=[ids[x] for x in o['supporting_evidence_ids']]
        fp=stable_observation_fingerprint(enterprise,o['observation_type'],o['atomic_statement'],
                                          o['affected_attribute'],o['observation_date'])
        o['observation_fingerprint']=fp; o['observation_id']=stable_observation_id(fp);r['external_id']=o['observation_id']
        require(o['confidence']==policy['confidence'])
    files={f'records/{k}.ndjson':b''.join(d.canonical_bytes(r)+b'\n' for r in v) for k,v in rows.items()}
    manifest=_manifest(review,files,count,enterprise)
    stream=BytesIO()
    with zipfile.ZipFile(stream,'w') as z:
        for name,content in [('blueprint_manifest.json',d.canonical_bytes(manifest)),*files.items()]:
            z.writestr(zipfile.ZipInfo(name,date_time=(2026,1,1,0,0,0)),content)
    output=stream.getvalue()
    claims=sorted(d._digest(r['payload']) for r in rows['evidence'])
    require(len(output)<=d.MAX_ARCHIVE_BYTES)
    _rows(rows['evidence']+rows['observation'],review|{'archive_sha256':sha256(output).hexdigest(),
          'claim_fingerprints':claims},scope,policy)
    return output,claims


def bind(packet,verified,scope_check):
    """After the actual signature verification, before any canonical write."""
    original=deepcopy(packet)
    review=original['review']; binding=review[MARKER]
    d._keys(binding,('schema','sector','subject','lane','policy_sha256'))
    require(binding['schema']==SCHEMA and d._hex(binding['policy_sha256']))
    for purpose in ('review','queue','offer'):
        if original[purpose] is not None: verified.check(purpose,original[purpose])
    public,pid=public_scope(binding)
    require(review['scope']==public and review['policy_id']==pid and review['fact_lane']==binding['lane'])
    entry,pin=_configured(binding); scope=entry['scope']; policy=entry['policy']; target=entry['policy_id']
    scope_check(scope)  # existing persisted owner ACL; never creates a scope
    mapped=deepcopy(packet); r=mapped['review'];del r[MARKER]
    # The live catalogue commitment was content-bound to the original
    # signature and is rechecked by verified.check (including guard below).
    # Preserve the existing downstream private review/storage schema.
    if att.CATALOGUE_BINDING in r:
        require(verified.catalogue is not None and r.pop(att.CATALOGUE_BINDING)==att.catalogue_binding(verified.catalogue))
    d._keys(r,d._REVIEW_FIELDS|{'fact_lane'})
    queue=mapped['queue'];d._keys(queue,d._BASE_FIELDS|{'groups'})
    require(isinstance(queue['groups'],list) and len(queue['groups'])==1)
    item=queue['groups'][0];d._keys(item,('checkpoint','group_id','scope','policy_id','priority'))
    require(all(item[k]==r[k] for k in ('checkpoint','group_id','scope','policy_id')))
    o=mapped['offer']
    if o is not None:
        require(o['scope']==public and o['policy_id']==pid and o['archive_sha256']==r['archive_sha256']
                 and o['complete_group_sha256']==r['group_sha256'] and policy['proposal_group']==r['group_sha256']
                 and all(o[k]==policy[v] for k,v in (('allowed_axes','allowed_axes'),('max_atoms','max_atoms'),
                    ('valid_until','valid_until'),('policy_version','version'),('fact_lane','lane'),
                    ('max_groups_per_cycle','max_groups_per_cycle'))))
    raw=base64.b64decode(mapped['archive'],validate=True)
    archive,claims=_rebind_archive(raw,r,scope,policy)
    r.update(scope=scope,policy_id=target,archive_sha256=sha256(archive).hexdigest(),claim_fingerprints=claims)
    item.update(scope=scope,policy_id=target)
    if o is not None: o.update(scope=scope,policy_id=target,archive_sha256=r['archive_sha256'])
    mapped['archive']=base64.b64encode(archive).decode()
    def guard(purpose):
        verified.check(purpose,original[purpose])
        require(_configured(binding)==(entry,pin))
        scope_check(scope)
    return mapped,replace(verified,review_digest=att.digest(r),queue_digest=att.digest(queue),
                          offer_digest=att.digest(o) if o is not None else None,local_binding_guard=guard)
