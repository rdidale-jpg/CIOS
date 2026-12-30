"""Trusted workflow reviewer for one whole independently rechecked first group.

No general signer. Only the pinned public group/manifest, exact originals and
document locators below; config holds separately verified private scope and
semantic approval, never a permission inferred from the research record.
Dry verification prints only aggregate status. No PDFs, tokens, scope, private
archive or request body are written to disk or workflow logs.
"""
from __future__ import annotations

import base64
from datetime import datetime, timedelta, timezone
from hashlib import sha256
import json
import os
import re
from urllib.parse import urlencode,urlsplit
from urllib.request import Request,build_opener
from urllib.error import HTTPError
import fitz

from cios.applications.flora import integration_attestation as att, integration_delivery as delivery
from . import groe_li6_candidate_preparation as prep

ROOT=prep.DIR
CHECKPOINT='71826956570d62ba979adc574ade2cb13b968aad'
PATH=ROOT+'2026-12-29-run-20-banking-certification-lbg-observations.json'
MANIFEST=ROOT+'2026-12-29-run-20-banking-certification-source-manifest.json'
BLOB='52cdad489045544921021dc9ef544adf22750b1f'
MANIFEST_BLOB='64e235ba0bc1c3be27de06598d292439d022f48a'
GROUP='D20-LBG-02'
GROUP_SHA='74d5e2f3642514893ec4b414d36faaa23c28ab791f4c59ed892aa57bf069743c'
ORIGINALS=(
    ('https://www.lloydsbankinggroup.com/assets/pdfs/investors/financial-performance/lloyds-banking-group-plc/2025/q4/2025-lbg-annual-report.pdf',
     '9c7eeb9f6877c6be1fe991f2f776ede30c65043fab5a3f32475e9bc59a7a9ace',53,2025,2024),
    ('https://www.lloydsbankinggroup.com/assets/pdfs/investors/financial-performance/lloyds-banking-group-plc/2024/q4/2024-lbg-annual-report.pdf',
     'c39a7befff281d349c5ccfe8a29db6cc6adb42ad29e335e72d282e0eaad2b602',66,2024,2023),
)
LABELS={'net_operating_income':'Net income','other_income':'Underlying other income',
        'lease_depreciation':'Operating lease depreciation'}
NII='Underlying net interest income'
SUBMIT='https://flora-current.onrender.com/operations/integration/deliver'
PDF_LIMIT=16*1024*1024


def require(ok):
    if not ok:
        raise ValueError('Independent group review held')


def read_original(url,digest,page):
    require(any((url,digest,page)==o[:3] for o in ORIGINALS))
    with build_opener(att._NoRedirect()).open(Request(url,headers={'User-Agent':'Groe independent factual review'}),timeout=25) as r:
        require(r.status==200 and r.geturl()==url)
        raw=r.read(PDF_LIMIT+1)
    require(0<len(raw)<=PDF_LIMIT and sha256(raw).hexdigest()==digest and raw.startswith(b'%PDF'))
    with fitz.open(stream=raw,filetype='pdf') as doc:
        require(0<page<=doc.page_count)
        return doc[page-1].get_text(sort=True)


def report_value(text,label):
    # Exact row label and two issuer-reported comparable figures, not text
    # interpreted by an LLM or numbers supplied by the researcher.
    number=r'(?:\([0-9,]+\)|[0-9,]+)'
    pattern=r'^\s*'+re.escape(label)+r'\s{2,}('+number+r')\s{2,}('+number+r')\s{2,}\(?[0-9,]+\)?\s*$'
    matches=re.findall(pattern,text,re.M)
    require(len(matches)==1)
    def integer(v):return -int(v[1:-1].replace(',','')) if v.startswith('(') else int(v.replace(',',''))
    return tuple(integer(v) for v in matches[0])


def verify_group(reader=read_original):
    row,manifest=prep.load_group(CHECKPOINT,PATH,BLOB,MANIFEST,MANIFEST_BLOB,GROUP,GROUP_SHA)
    assessed=prep.assess_group(row,manifest)
    require(assessed['status']=='structurally_prepared_unsigned' and assessed['metric_count']==9)
    require({(r['url'],r['sha256']) for r in assessed['dependencies']}=={o[:2] for o in ORIGINALS})
    actual={}
    for url,digest,page,current,prior in ORIGINALS:
        text=reader(url,digest,page)
        observations={metric:report_value(text,label) for metric,label in LABELS.items()}
        observations['nii']=report_value(text,NII)
        for pos,year in enumerate((current,prior)):
            values={k:v[pos] for k,v in observations.items()}
            require(values['net_operating_income']==values['nii']+values['other_income']+values['lease_depreciation'])
            require(year not in actual or actual[year]==values)
            actual[year]=values
    require(set(actual)=={2023,2024,2025})
    for atom in assessed['atoms']:
        year=int(atom['period'][:4])
        require(atom['period']==f'{year}-01-01/{year}-12-31' and atom['currency']=='GBP'
                and atom['basis']=='issuer underlying APM (not statutory IFRS)'
                and atom['scope']=='Lloyds Banking Group plc consolidated Group; not Lloyds Bank plc standalone, UK GVA, UK-only geography or product contribution'
                and int(atom['amount'])==actual[year][atom['metric']])
    return row,manifest,assessed


def packet_for_review(config,proposal,*,reader=read_original):
    row,manifest,assessed=verify_group(reader)
    # Private operator config is independently established; never printed.
    # Labels and axes must be explicitly reviewed by the existing semantic owner.
    delivery._keys(config,('scope','policy_id','allowed_axes','semantic_labels','semantic_review_reference',
                          'review_confidence','valid_until','max_atoms'))
    require(config['semantic_labels']==LABELS and delivery._id(config['semantic_review_reference'])
            and delivery._id(config['policy_id']) and type(config['max_atoms']) is int and 9<=config['max_atoms']<=20)
    scope=config['scope']
    exact_axes={ (a['scope'],a['metric'],a['basis'],'actual',a['currency']) for a in assessed['atoms'] }
    require(len(config['allowed_axes'])==len(exact_axes)
            and set(map(tuple,config['allowed_axes']))==exact_axes)
    result,archive=prep.build_unsigned(row,manifest,scope=scope,checkpoint=CHECKPOINT,path=PATH,blob=BLOB,
        policy_id=config['policy_id'],allowed_axes=config['allowed_axes'],review_confidence=config['review_confidence'],
        source_labels=LABELS)
    require(archive is not None and result['metric_count']==9)
    now=datetime.now(timezone.utc);end=delivery._time(config['valid_until'])
    require(now<end<=now+timedelta(days=30))
    valid_until=min(end,now+timedelta(minutes=10))
    base=dict(schema=delivery.SCHEMA,issuer_role='review',
              issued_at=now.isoformat().replace('+00:00','Z'),
              expires_at=valid_until.isoformat().replace('+00:00','Z'))
    review=base|{k:result[k] for k in delivery._BIND_FIELDS}|dict(kind='reviewed_group',repository=delivery.REPO,
        repository_id=delivery.REPO_ID,research_pr=delivery.RESEARCH_PR,research_blob=BLOB,research_path=PATH,
        complete_group=True,review_reference=config['semantic_review_reference'],policy_id=config['policy_id'])
    queue=base|dict(kind='bounded_cycle',groups=[dict(checkpoint=CHECKPOINT,group_id=GROUP,scope=scope,
                  policy_id=config['policy_id'],priority=1)])
    offer=base|dict(kind='standing_policy_offer',policy_id=config['policy_id'],scope=scope,allowed_axes=config['allowed_axes'],
        max_atoms=config['max_atoms'],valid_until=config['valid_until'],complete_group_sha256=GROUP_SHA,
        archive_sha256=review['archive_sha256'],review_reference=review['review_reference'],
        repository=delivery.REPO,repository_id=delivery.REPO_ID,research_pr=delivery.RESEARCH_PR) if proposal else None
    return dict(review=review,queue=queue,offer=offer,archive=base64.b64encode(archive).decode())


def request_token(audience):
    u=os.environ['ACTIONS_ID_TOKEN_REQUEST_URL'];location=urlsplit(u)
    require(location.scheme=='https' and location.hostname.endswith('.actions.githubusercontent.com')
            and not location.username and not location.password and location.port in (None,443))
    endpoint=u+('&' if location.query else '?')+urlencode({'audience':audience})
    with build_opener(att._NoRedirect()).open(Request(endpoint,headers={
        'Authorization':'Bearer '+os.environ['ACTIONS_ID_TOKEN_REQUEST_TOKEN'],'Accept':'application/json'}),timeout=10) as r:
        data=r.read(att.MAX_TOKEN*2)
    token=json.loads(data)['value']
    require(isinstance(token,str) and len(token)<=att.MAX_TOKEN)
    return token


def deliver(packet):
    # Only the explicitly requested reusable workflow job may reach this;
    # no re-tries or automatic schedule. Server still requires all its gates.
    packet['attestation']=request_token(att.audience(packet['review'],packet['queue'],packet['offer']))
    try:
        with build_opener(att._NoRedirect()).open(Request(SUBMIT,data=delivery.canonical_bytes(packet),
                headers={'Content-Type':'application/json'},method='POST'),timeout=60) as r:
            result=json.loads(r.read(4096))
    except HTTPError as e:
        if e.code==403:
            raise ValueError('Held by existing trust, Source or owner gate') from None
        raise
    delivery._keys(result,('status','promoted_groups','canonical_mutations'))
    require(result['status'] in ('awaiting_owner_activation','promoted','replayed','held')
            and type(result['promoted_groups']) is int and type(result['canonical_mutations']) is int
            and 0<=result['promoted_groups']<=1 and 0<=result['canonical_mutations']<=40)
    print(json.dumps(result))
    require(result['status']!='held')


def main():
    # No tokens or private payloads appear even in exception messages.
    try:
        if os.environ.get('LI7_DELIVER')!='true':
            verify_group()
            print('Verified complete public factual group: 9/9, no delivery or owner lookup')
        else:
            require(os.environ.get('GITHUB_EVENT_NAME')=='workflow_dispatch'
                    and os.environ.get('GITHUB_REPOSITORY_ID')==att.REPO_ID
                    and os.environ.get('GITHUB_REF')=='refs/heads/main')
            config=json.loads(os.environ['LI7_OPERATOR_SCOPE'])
            packet=packet_for_review(config,os.environ.get('LI7_PROPOSAL')=='true')
            deliver(packet)
    except Exception:
        raise SystemExit('Independent review or delivery held; no automatic retry') from None


if __name__=='__main__':main()
