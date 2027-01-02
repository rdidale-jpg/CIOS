"""Pure nonsecret exact deploy-plan builder. Does not call Render or GitHub.
Only run after independently checking exact hosted R1 and merge parent pair.
Never deploy on a different main. Do not replace other service env vars.
"""
import json,hashlib,sys,time
from pathlib import Path
from datetime import datetime
d=json.loads(Path(sys.argv[1]).read_bytes());commit=sys.argv[2]
assert len(commit)==40 and all(c in '0123456789abcdef' for c in commit)
assert commit not in (d['exact_base'],d['exact_candidate'])
assert d['schema']=='groe-independent-lanes-operational-inputs-v1'
assert d['exact_candidate']=='2360cd994b79e56783aa2dbd7c1a013d2e58395e' and d['exact_base']=='d2020ec7555f55a96ffe81861b2c459faafb3988'
assert d['candidate_tree']=='850c71a07e8a1d8756447d2b3d7679eb6ea7246e' and d['authority_approval']=='CIOS-841-8310174927'
assert d['new_source_pin']=='2d1da8f13bab2cc95ef17e449b9d2af1e8c7a4541dcf80df0a8d57c8f5d42ee9'
assert d['source_transition_previous_policy_sha256']==d['prior_source_pin']=='08de27f929fc74c0f1509cd3d9b009cd14d0a3513e5a7bf419fdef1aa836010b'
assert d['new_catalogue']['sha256']=='d843f9b3281bac0f8fe920e5898f46c003d77168bc8599ca14a682243b1e5809'
assert d['new_reviewer']=='65fdc8a173e428d4cc7817e6c80eeb436ab6b7b7'
raw=lambda v:json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False)
hash_raw=lambda v:hashlib.sha256(v.encode()).hexdigest()
source=d['new_source_policy'];source_pin=d['new_source_pin'];assert hash_raw(raw(source))==source_pin
reviewer=d['new_reviewer'];assert reviewer!=d['new_catalogue']['commit'];assert source['reviewer_sha']==reviewer
expires=int(datetime.fromisoformat(source['valid_until'].replace('Z','+00:00')).timestamp())+1
until=min(int(time.time())+7000,expires-1);assert time.time()<until
approval=d['authority_approval'];service='srv-d97unhbtqb8s739huf1g'
subject=dict(schema='groe-public-subject-commission-v1',reviewer_sha=reviewer,source_authority_sha256=source_pin,entries=d['new_subject_entries'])
subject_raw=raw(subject);subject_pin=hash_raw(subject_raw)
operator=dict(schema='groe-release-operator-commission-v1',commit=commit,service=service,approval=approval,expires=expires,
    subject_plan_sha256=subject_pin,reviewer_sha=reviewer,source_authority_sha256=source_pin,catalogue=d['new_catalogue'],rollout='aviation_then_six')
operator_raw=raw(operator);operator_pin=hash_raw(operator_raw)
transition=dict(schema='groe-portfolio-successor-v1',previous_manifest_sha256=d['prior_operator_pin'],previous_subject_plan_sha256=d['prior_subject_pin'],
    previous_source_authority_sha256=d['prior_source_pin'],previous_reviewer_sha=d['previous_reviewer'],previous_catalogue=d['prior_catalogue'],
    successor_manifest_sha256=operator_pin,approval=approval,expires=expires,proof_anchor=d['proof_anchor'],lanes=d['lanes'])
transition_raw=raw(transition)
native=dict(schema='groe-native-twin-commission-v1',commit=commit,service=service,approval=approval,expires=until,
    subject_plan_sha256=subject_pin,operator_manifest_sha256=operator_pin,twins=d['new_native_identities'])
# Check actual schema constant from reviewed runtime before use.
native_raw=raw(native)
source_transition=dict(commit=commit,approval=approval,expires=until,policy=source,policy_sha256=source_pin,
    previous_policy_sha256=d['source_transition_previous_policy_sha256'])
values={
    'FLORA_LI7_REVIEW_WORKFLOW_SHA':reviewer,'FLORA_LI7_SOURCE_AUTHORITY_SHA256':source_pin,
    'FLORA_GROE_PUBLIC_REVIEW_CATALOGUE_COMMIT':d['new_catalogue']['commit'],
    'FLORA_GROE_PUBLIC_REVIEW_CATALOGUE_SHA256':d['new_catalogue']['sha256'],
    'FLORA_GROE_PUBLIC_COMMISSION_PLAN':subject_raw,'FLORA_GROE_PUBLIC_COMMISSION_PLAN_SHA256':subject_pin,
    'FLORA_GROE_OPERATOR_COMMISSION':operator_raw,'FLORA_GROE_OPERATOR_COMMISSION_SHA256':operator_pin,
    'FLORA_GROE_TWIN_COMMISSION':native_raw,'FLORA_GROE_TWIN_COMMISSION_SHA256':hash_raw(native_raw),
    'FLORA_GROE_PORTFOLIO_SUCCESSOR':transition_raw,'FLORA_GROE_PORTFOLIO_SUCCESSOR_SHA256':hash_raw(transition_raw),
    'FLORA_GROE_STANDING_SOURCE_COMMISSION':'disabled','FLORA_GROE_STANDING_SOURCE_TRANSITION':raw(source_transition),
    'FLORA_GROE_PORTFOLIO_ON_DEMAND':'enabled','FLORA_GROE_PORTFOLIO_SCHEDULE_MODE':'proposal',
}
# Explicitly no separate public-use decisions or certificate plan here.
# Use Render MERGE patch only (replace=false, deploy=true) after fresh main
# exact commit verification; that call deploys once, do not trigger twice.
print(json.dumps([dict(key=k,value=v) for k,v in values.items()],ensure_ascii=False))
