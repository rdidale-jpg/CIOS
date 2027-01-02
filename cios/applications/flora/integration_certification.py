"""Exact, read-only certification/projection gate for a commissioned subject.

Source intake, private promotion, publication and certification are separate.
The operator is NOT a certification issuer. A separately owner-pinned,
independently accepted schedule/assessment may publish only while all exact
current evidence, model, authority and public journey fingerprints agree.
"""
from collections import Counter
from contextvars import ContextVar
from hashlib import sha256
from html import escape
import json
import os
import time
from pathlib import Path

from . import integration_attestation as att, integration_delivery as d
from . import integration_operator_commission as op
from . import integration_subject_commission as subjects
from . import integration_control as control
from .memory import twin_inventory as inventory, claim_reconciliation, structured_facts
from .research_intelligence import source_registration as source
from .research_intelligence.source_lifecycle import revision_dependencies
from .security_store import SecurityStore
from .protected_storage import ProtectedJournal

ARM='FLORA_GROE_CERTIFICATION_PLAN'
PIN='FLORA_GROE_CERTIFICATION_PLAN_SHA256'
SCHEMA='groe-certification-readback-v1'
SUPPRESS=ContextVar('groe_certificate_render_suppressed',default=False)
STANDARD=Path(__file__).resolve().parents[3]/'docs/flora-runtime/groe-p8-tc/Certification-Standard-v0.1.md'
DENIED=(PermissionError,ValueError,KeyError,TypeError,AttributeError,OSError,ArithmeticError)

def require(ok):
    if not ok:raise PermissionError('Certification authority or current evidence unavailable')

def armed():
    return bool(os.getenv(ARM)) or bool(os.getenv(PIN))

def _refs(value):
    require(isinstance(value,str) and 0<len(value)<=300 and not any(ord(c)<32 for c in value))
    return value

def settings():
    raw,pin=os.getenv(ARM,''),os.getenv(PIN,'')
    require(0<len(raw.encode())<=1000000 and d._hex(pin) and sha256(raw.encode()).hexdigest()==pin)
    plan=att._json(raw)
    d._keys(plan,('schema','operator_manifest_sha256','commit','source_authority_sha256',
                  'standard_sha256','standard_acceptance','approval','expires','targets'))
    state=op._current()
    require(plan['schema']==SCHEMA and plan['operator_manifest_sha256']==state['pin']
            and plan['commit']==state['plan']['commit'] and plan['source_authority_sha256']==att.configured().source_pin
            and plan['standard_sha256']==sha256(STANDARD.read_bytes()).hexdigest()
            and type(plan['expires']) is int and time.time()<plan['expires']<=state['plan']['expires'])
    _refs(plan['standard_acceptance']);_refs(plan['approval'])
    require(type(plan['targets']) is list and 0<len(plan['targets'])<=16)
    entries,_=subjects.settings()
    from . import mundara_experience as experience
    seen=set()
    for target in plan['targets']:
        d._keys(target,('path','public_subject_id','lane_keys','public_category_ids','scope','certificate'))
        path=target['path'];keys=target['lane_keys'];cats=target['public_category_ids']
        require(path in experience.PLACES and path not in seen and type(keys) is list and len(keys)>0
                and len(set(keys))==len(keys) and set(keys)<=set(entries)
                and type(cats) is list and len(set(cats))==len(cats) and all(d._id(c) for c in cats))
        seen.add(path)
        identities=[entries[k]['identity'] for k in keys]
        require(all(i==identities[0] for i in identities) and identities[0]['public_subject_id']==target['public_subject_id']
                and identities[0]['scope']==target['scope']
                and identities[0]['type'] in ('industry','enterprise'))
        place=experience.PLACES[path]
        require(place.parent and (identities[0]['type']=='enterprise')==bool(place.enterprise)
                and (place.title==identities[0]['name'] or path.endswith('/easyjet') and identities[0]['name']=='easyJet plc'
                     or path.endswith('/aviation') and identities[0]['name']=='UK Commercial Aviation'))
    return plan,state,entries

def _snapshot(target,state,entries):
    # Transaction verifies exact current owner and row; no external private ID
    # or caller-supplied route/slug is ever used to resolve a persisted record.
    store=SecurityStore()
    require(not ProtectedJournal(store).path.exists())
    with store.transaction() as db:
        receipt=op._receipt(db,state)
        specs={v['key']:v for v in receipt['specs'].values()}
        require(set(target['lane_keys'])<=set(specs))
        actual=[]
        for k in target['lane_keys']:
            row=op._stored(db,k);entry=entries[k];spec=specs[k]
            require(row is not None and row['active'] is True and att.digest(row)==spec['row_sha256']
                    and att.digest(row['binding'])==spec['binding_sha256'])
            op._validate_scope(db,row,entry)
            record=control._scope_for_record(row['binding']['scope'])
            current,identity_sha=subjects._current_identity(record)
            require(subjects._identity_matches(entry['identity'],current) and identity_sha==row['identity_sha256'])
            actual.append(record)
        require(all(r.to_dict()==actual[0].to_dict() for r in actual))
        result=inventory._slice_for_authorized_record(actual[0])
        model=result[1]
        if model is None:
            complete_scope=False
        else:
            from .memory.repository import EnterpriseModelRepository
            full=EnterpriseModelRepository().get(actual[0].enterprise_id)
            # A scoped projection cannot establish whole-twin completeness
            # while private/unbound attributes or unresolved model questions
            # have been omitted from the authorized evidence slice.
            complete_scope=(set(full.attributes)==set(model.attributes)
                            and all(u.status in ('resolved','closed') for u in full.unknowns.values())
                            and all(a.contradiction_state=='none' for a in full.attributes.values()))
        require(not ProtectedJournal(store).path.exists())
        return (*result,complete_scope)

def _current_attributes(model,observations,evidence):
    if model is None:return {}
    ev={e['evidence_id']:e for e in evidence};obs={o.observation_id:o for o in observations}
    rows={}
    for k,a in model.attributes.items():
        if a.trust_state!='trusted' or a.contradiction_state!='none':continue
        active=[obs[oid] for oid in a.observation_ids if obs[oid].affected_attribute==k
                and obs[oid].observation_date==a.last_observed_date and inventory._current_managed(obs[oid],ev)]
        if not active:continue
        refs={r for o in active for r in o.supporting_evidence_ids}
        # A conflicted, otherwise stale, or partially supported model is not a
        # current assessment. Hash the actual scoped current dependencies.
        if not refs or not refs<=set(a.evidence_ids):continue
        rows[k]=(a,active,[ev[r] for r in sorted(refs)])
    return rows

def _facts(target,entries,rows):
    allowed=target['public_category_ids']
    if not allowed:return []
    policies=[entries[k]['policy'] for k in target['lane_keys']]
    output={}
    for name,(attribute,obs,evidence) in rows.items():
        for e in evidence:
            try:
                require(e.get('affected_attribute')==name and e.get('dot_lineage'))
                structured='fact_identity' in e
                if structured:k,value=structured_facts.key(e)
                else:k,value=claim_reconciliation.claim_key(e)
                axis=[k[1],k[2],k[3],k[5],k[6]]
                require(k[5]=='actual')
                deps=revision_dependencies(e);require(deps and len(deps)==1)
                dep=deps[0];require(dep['url']==e['source_url'])
                candidates=[p for p in policies if axis in p['allowed_axes']]
                require(len(candidates)==1)
                category=source.public_decision(dep['url'],dep['sha256'],candidates[0]['lane'])
                require(category['category_id'] in allowed)
                # Public-use decision must cover the exact category, original
                # revision and typed lane; no narrative or private identifiers.
                public=dict(metric=k[2].replace('_',' '),scope=k[1],basis=k[3],period=k[4],
                         value=str(value),unit=k[6],publisher=category['publisher'],url=dep['url'],published=e['publication_date'])
                key=tuple(k[1:])
                if key in output and output[key]!=public:
                    # Multiple nonidentical attributions are held, not selected
                    # by date or confidence without review.
                    output[key]=None
                else:output[key]=public
            except DENIED:continue
    return [v for k,v in sorted(output.items()) if v is not None]

def _target(path):
    plan,state,entries=settings()
    selected=[x for x in plan['targets'] if x['path']==path]
    require(len(selected)==1)
    target=selected[0]
    record,model,observations,evidence,complete_scope=_snapshot(target,state,entries)
    rows=_current_attributes(model,observations,evidence)
    return target,model,observations,evidence,rows,complete_scope,_facts(target,entries,rows)

def projection(path):
    if not armed():return ''
    try:
        *_,facts=_target(path)
        if not facts:return ''
        return ('<section class="p5-source" aria-label="Newly verified intelligence"><h2>Newly verified intelligence</h2><ul>'
             +''.join('<li><strong>'+escape(f['metric'].capitalize())+'</strong> · '+escape(f['value']+' '+f['unit'])
                 +' · '+escape(f['period'])+'<p>'+escape(f['scope']+' · '+f['basis'])
                 +' · <a href="'+escape(f['url'],quote=True)+'">'+escape(f['publisher'])+'</a> · published '+escape(f['published'])+'</p></li>' for f in facts)
             +'</ul></section>')
    except DENIED:return ''

def _journeys(path,kind):
    from . import mundara_experience as x
    token=SUPPRESS.set(True);signed=x._SIGNED_IN.set(False);nav=x._NAV_HEADERS.set(None)
    try:
        views=[('landscape',None),('inside',None),('forces',None)]
        if kind=='industry':views.append(('landscape','enterprises'))
        result={}
        for view,topic in views:
            html=x.render(path,view,topic)
            require(isinstance(html,str) and len(html)>1000)
            result[view+(':'+topic if topic else '')]=sha256(html.encode()).hexdigest()
        return result
    finally:
        x._NAV_HEADERS.reset(nav);x._SIGNED_IN.reset(signed);SUPPRESS.reset(token)

def _fingerprint(row):
    from dataclasses import asdict
    a,obs,ev=row
    return att.digest([asdict(a),[o.to_dict() for o in sorted(obs,key=lambda x:x.observation_id)],ev])

def _assessment(target,model,observations,evidence,rows,complete_scope,facts):
    c=target['certificate'];require(isinstance(c,dict))
    d._keys(c,('decision','independent_reviewer','review_authority_reference','independent_acceptance',
              'scope_acceptance','publication_acceptance','inventory_sha256','inventory_acceptance',
              'requirements','assessment_sha256','model_sha256','projection_sha256','journeys','as_of','expires'))
    require(c['decision']=='accepted' and type(c['as_of']) is int and type(c['expires']) is int
            and 0<c['as_of']<=time.time()<c['expires'] and model is not None and complete_scope)
    for k in ('independent_reviewer','review_authority_reference','independent_acceptance','scope_acceptance',
              'publication_acceptance','inventory_acceptance'):_refs(c[k])
    require(c['independent_reviewer'] not in {'groe-release-operator','research-dot','promotion-dot'})
    require(c['model_sha256']==att.digest(model.to_dict()) and c['projection_sha256']==att.digest(facts))
    require(all(a.contradiction_state=='none' for a in model.attributes.values())
            and all(o.contradiction_state=='none' for o in observations))
    req=c['requirements'];require(type(req) is list and 0<len(req)<=10000)
    schedule=[];results=[];seen=set();families=set()
    from .mundara_twin_certification import RequirementResult,completion_blockers
    from . import mundara_experience as x
    kind='enterprise' if x.PLACES[target['path']].enterprise else 'industry'
    for item in req:
        d._keys(item,('id','family','definition','outcome','attribute_fingerprints','review_reference','non_applicability_reason'))
        i=_refs(item['id']);family=_refs(item['family']);definition=_refs(item['definition'])
        require(i not in seen and i.startswith(family+'.') and item['review_reference'])
        seen.add(i);families.add(family);_refs(item['review_reference'])
        schedule.append([i,family,definition])
        attr=item['attribute_fingerprints'];require(type(attr) is dict)
        if item['outcome']=='not_applicable':
            require(not attr and _refs(item['non_applicability_reason']))
            results.append(RequirementResult(i,'not_applicable',independently_reviewed=True,
                 non_applicability_reason=item['non_applicability_reason'],non_applicability_accepted=True))
        else:
            require(item['outcome']=='complete' and attr and not item['non_applicability_reason']
                    and set(attr)<=set(rows) and all(attr[k]==_fingerprint(rows[k]) for k in attr))
            results.append(RequirementResult(i,'complete',tuple(attr.values()),True,True,True,True,True,True,True))
    expected={f'E{i:02}' for i in range(1,13)} if kind=='enterprise' else {f'I{i:02}' for i in range(1,9)}
    require(families==expected and c['inventory_sha256']==att.digest(schedule)
            and c['assessment_sha256']==att.digest(req)
            and not completion_blockers([i[0] for i in schedule],results)
            and c['journeys']==_journeys(target['path'],kind))
    return True

def certified(path):
    if not armed() or not path or SUPPRESS.get():return False
    try:
        return _assessment(*_target(path))
    except DENIED:return False

def aggregate():
    """Only signed operator handshake calls this. No private ids/fingerprints."""
    if not armed():return []
    try:
        plan,_,_=settings()
        out=[]
        for t in plan['targets']:
            try:
                target,model,obs,evidence,rows,complete_scope,facts=_target(t['path'])
                out.append(dict(public_subject_id=t['public_subject_id'],scoped_evidence=len(evidence),
                   scoped_observations=len(obs),scoped_attributes=len(model.attributes) if model else 0,
                   current_attributes=len(rows),published_facts=len(facts),certificate=certified(t['path']),
                   canonical_mutations=0))
            except DENIED:out.append(dict(public_subject_id=t['public_subject_id'],state='hold',canonical_mutations=0))
        return out
    except DENIED:return []
