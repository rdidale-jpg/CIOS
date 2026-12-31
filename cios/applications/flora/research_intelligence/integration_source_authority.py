"""Resolve independently effective LI-7 operations under the existing Source owner.

No new registry or public fallback. Existing Source-owned metadata and
the owner-pinned private registration decision are the only authority inputs. A
positive ordinary factual-use determination alone is NOT canonical retention
authority. The new optional operation fields must be set by the existing
Source owner through a separately approved decision, never by research.
"""
from datetime import datetime, timezone
from . import source_import, source_lifecycle
from .. import integration_attestation as att


def require(ok):
    if not ok:
        raise PermissionError('Existing Source operation unavailable')


def _time(value):
    require(isinstance(value,str) and value.endswith('Z'))
    t=datetime.fromisoformat(value[:-1]+'+00:00')
    require(t.tzinfo is not None)
    return t


def _id(value):
    import re
    return isinstance(value,str) and bool(re.fullmatch('[A-Za-z0-9][A-Za-z0-9_-]{0,127}',value))


def _keys(value,keys):
    require(isinstance(value,dict) and set(value)==set(keys))


def operation_field(lane):
    return {'monetary':'integration_factual_operations',
            'structured':'integration_structured_factual_operations',
            'mixed':'integration_mixed_factual_operations'}[lane]


def _compatible_predecessors(record,revision,now):
    # A joint operation must not supersede an explicit single-lane negative.
    # No combination of existing single-lane positives creates joint consent.
    from .. import integration_delivery as d
    for lane in ('monetary','structured'):
        old=record.get(operation_field(lane))
        if operation_field(lane) not in record:
            continue
        require(isinstance(old,dict) and old.get('original_sha256')==revision and old.get('exceptions')==[])
        for purpose in (d.STAGE_PURPOSE,d.CANONICAL_PURPOSE):
            category=old['operations'][purpose]
            require(category['decision_state']=='approved' and category['exceptions']==[]
                    and category['purpose']==purpose and category['audience']==d.AUDIENCE
                    and category['retained_form']==d.retained_form({'fact_lane':lane})
                    and frozenset(category['permitted_uses'])==d.source_uses({'fact_lane':lane},purpose)
                    and _time(category['valid_from'])<=now<_time(category['valid_until']))


def owned_records(structured_scope):
    # Fixed Source-owner snapshot boundaries. Missing sectors do not become
    # permissions; the helper reads no caller-controlled path or registry.
    from . import model
    from pathlib import Path
    import json
    owned=[(domain,record) for domain in ('banking','aviation') for record in source_import.current_source_records(domain)]
    for domain in (('government','utilities','technology','telecommunications') if structured_scope else ()):
        relative=Path('enterprise-knowledge')/domain/'research-model'/'Assessment-Overlay.json'
        path=model.REPO/relative
        require(not any((model.REPO/Path(*relative.parts[:i])).is_symlink() for i in range(1,len(relative.parts)+1)))
        if not path.exists():
            continue
        require(path.is_file() and path.stat().st_size<=source_import.LIMIT)
        records=json.loads(path.read_text())['sources']
        require(isinstance(records,list) and all(isinstance(x,dict) for x in records))
        owned.extend((domain,x) for x in records)
    return owned


def resolve(review, purpose, required, deps, authority_pin):
    """Current exact Source-owner metadata re-read for each operation.

    The Source decision carries no tenant IDs in repository metadata. The
    existing Blueprint owner enforces the exact active private scope; this
    function binds the effective decision to that particular reviewed payload.
    """
    from .. import integration_delivery as d
    purpose_map={p:d.source_uses(review,p) for p in (d.STAGE_PURPOSE,d.CANONICAL_PURPOSE)}
    require(purpose in purpose_map and frozenset(required)==purpose_map[purpose]
            and deps==d._pairs(review['dependencies']) and authority_pin==att.configured().source_pin)
    now=datetime.now(timezone.utc)
    current=source_lifecycle.integration_current_revisions() if 'fact_lane' in review else source_lifecycle.current_revisions()
    require(all({r for u,r in current if u==url}=={rev} for url,rev in deps))
    owned=owned_records('fact_lane' in review)
    decisions=[]; starts=[]; ends=[]; authority_refs=set()
    for url,revision in sorted(deps):
        found=[(domain,record) for domain,record in owned if record.get('url')==url]
        require(len(found)<=1)
        field=operation_field(d.lane(review))
        if found and field in found[0][1]:
            domain,record=found[0]
            # Preserve existing Source owner gates, including negative metadata
            # and ordinary-use method. No record may expand rights by silence.
            if domain in ('banking','aviation'):
                source_import.document_use_allowed(record,domain)
            else:
                require(not source_import.working_restricted(record) and not record.get('restrictions')
                        and record.get('verification') not in ('unverified','rejected','denied'))
            require(record.get('verification')=='primary_retrieved' and record.get('retrieval_url')==url
                    and record.get('document_identity',{}).get('url')==url
                    and record.get('rights',{}).get('basis')=='ordinary_public_factual_analysis'
                    and source_import.routine_factual_use(record)=='minimal_factual_analysis')
            for exception in record['rights'].get('material_exceptions',[]):
                if 'bulk_collection' in exception['operations']:
                    require(not (exception.get('applicable') is True or exception.get('concrete_restriction') is True
                        or exception.get('status') in {'restricted','prohibited','revoked','denied'}))
            if d.lane(review)=='mixed':
                _compatible_predecessors(record,revision,now)
            operation=record[field]
        else:
            from . import source_registration
            # Positive authority comes only from existing owner-pinned
            # automatic registration; an existing negative still wins.
            require('fact_lane' in review and not source_registration._owned(owned,url,d.lane(review)))
            operation=source_registration.operation(review,url,revision,purpose,authority_pin)
        _keys(operation,('authority_revision','original_sha256','lawful_acquisition_reference',
                         'cumulative_review_reference','operations','exceptions'))
        require(operation['authority_revision']==authority_pin and operation['original_sha256']==revision
                and _id(operation['lawful_acquisition_reference']) and _id(operation['cumulative_review_reference'])
                and operation['exceptions']==[])
        ops=operation['operations']
        _keys(ops,purpose_map)
        category=ops[purpose]
        _keys(category,('category_id','authority_reference','decision_state','purpose','audience',
                        'retained_form','permitted_uses','valid_from','valid_until','exceptions'))
        require(_id(category['category_id']) and _id(category['authority_reference'])
                and category['decision_state']=='approved' and category['purpose']==purpose
                and category['audience']==d.AUDIENCE and category['retained_form']==d.retained_form(review)
                and isinstance(category['permitted_uses'],list)
                and len(category['permitted_uses'])==len(required) and frozenset(category['permitted_uses'])==required
                and category['exceptions']==[])
        start,end=_time(category['valid_from']),_time(category['valid_until'])
        require(start<=now<end)
        starts.append(start);ends.append(end);authority_refs.add(category['authority_reference'])
        decisions.append(dict(url=url,sha256=revision,category_id=category['category_id'],
            category_decision_revision=att.digest(category),permitted_uses=sorted(required),
            lawful_acquisition_reference=operation['lawful_acquisition_reference'],
            cumulative_review_reference=operation['cumulative_review_reference'],exceptions=[]))
    require(len(authority_refs)==1)
    start=max([d._time(review['issued_at']),*starts])
    end=min([d._time(review['expires_at']),*ends])
    require(start<=now<end)
    # Stable per-binding receipt; no newly issued signature or new source
    # permission. Actual category digests and owner decision references bind.
    return dict(schema=d.SCHEMA,issuer_role='source',kind='effective_source_operation',
        issued_at=start.isoformat().replace('+00:00','Z'),expires_at=end.isoformat().replace('+00:00','Z'),
        **{k:review[k] for k in d.binding_fields(review)},purpose=purpose,audience=d.AUDIENCE,
        retained_form=d.retained_form(review),complete_group=True,decisions=decisions,
        authority_reference=next(iter(authority_refs)))
