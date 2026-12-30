"""LI-7 predecessor-preserving mode: real isolated canonical owner and JWT verification."""
import base64
from copy import deepcopy
from datetime import datetime,timedelta,timezone
import json
import time
from urllib.parse import urlsplit
import pytest
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import rsa,padding

from cios.applications.flora import integration_attestation as att, integration_control as control, integration_delivery as delivery
from cios.applications.flora.research_intelligence import source_import,source_lifecycle
from cios.applications.flora.storage import atomic_write_json
from tests.test_groe_li6_control import bundle,isolated,authority,provider,get,action,raw,snapshot

pytestmark=pytest.mark.real_security_boundary


def b64(raw):
    return base64.urlsafe_b64encode(raw).decode().rstrip('=')


def number(n):
    return b64(n.to_bytes((n.bit_length()+7)//8,'big'))


@pytest.fixture
def keyless(bundle, monkeypatch):
    packet,_,_=bundle
    key=rsa.generate_private_key(public_exponent=65537,key_size=2048)
    numbers=key.public_key().public_numbers()
    jwks={'keys':[dict(kid='fixture-key',kty='RSA',alg='RS256',use='sig',n=number(numbers.n),e=number(numbers.e))]}
    monkeypatch.setattr(att,'fetch_jwks',lambda:jwks)
    monkeypatch.setenv(att.MODE_ENV,att.MODE)
    monkeypatch.setenv(att.WORKFLOW_ENV,'a'*40)
    monkeypatch.setenv(att.SUBJECT_ENV,'repo:rdidale-jpg/CIOS:ref:refs/heads/main')
    monkeypatch.setenv(att.SOURCE_ENV,'d'*64)
    p={k:packet[k]['payload'] for k in ('review','queue','offer')}
    p['archive']=packet['archive']
    trust=att.configured()
    def token(packet, **overrides):
        now=int(time.time())
        claims=dict(iss=att.ISSUER,aud=att.audience(packet['review'],packet['queue'],packet['offer']),
                    sub=trust.subject,repository=att.REPO,repository_id=att.REPO_ID,repository_owner_id=att.OWNER_ID,
                    ref='refs/heads/main',ref_type='branch',event_name='workflow_dispatch',runner_environment='github-hosted',
                    workflow_ref=att.CALLER,job_workflow_ref=att.WORKFLOW+'@'+trust.workflow_sha,job_workflow_sha=trust.workflow_sha,
                    sha='b'*40,workflow_sha='b'*40,run_id='1',run_attempt='1',jti='synthetic-run',iat=now,nbf=now-1,exp=now+300)
        claims.update(overrides)
        h=b64(att.canonical(dict(alg='RS256',typ='JWT',kid='fixture-key')))
        c=b64(att.canonical(claims))
        sig=key.sign((h+'.'+c).encode(),padding.PKCS1v15(),hashes.SHA256())
        return h+'.'+c+'.'+b64(sig)
    # Only test storage: explicit existing Source owner records (with the full
    # existing ordinary-fact check), separate operations and actual lifecycle.
    dep=p['review']['dependencies'][0]
    url=dep['url']
    stamp=lambda d:(datetime.now(timezone.utc)+timedelta(days=d)).isoformat().replace('+00:00','Z')
    def category(purpose,uses):
        return dict(category_id='synthetic-factual-series',authority_reference='synthetic-source-owner',
                    decision_state='approved',purpose=purpose,audience=delivery.AUDIENCE,retained_form=delivery.RETAINED_FORM,
                    permitted_uses=sorted(uses),valid_from=stamp(-1),valid_until=stamp(1),exceptions=[])
    record=dict(id='fixture-source',url=url,retrieval_url=url,title='Fixture document',publisher='Fixture issuer',
                reporting_period='Fixture period',retrieved_at=stamp(-1),reviewed_by='fixture-existing-owner',
                review_notes='fixture only',verification='primary_retrieved',third_party_material=False,
                retained_form='minimal_facts_and_provenance',retention='minimal_facts_and_provenance',
                purpose='attributed_analytical_working_views',audience='flora_research_views',source_category='issuer_results',
                document_identity={'url':url},rights=dict(basis='ordinary_public_factual_analysis',
                    expression_reuse=False,contract_restriction_found=False,
                    attribution_url='https://'+urlsplit(url).netloc+'/'),
                integration_factual_operations=dict(authority_revision=trust.source_pin,original_sha256=dep['sha256'],
                    lawful_acquisition_reference='fixture-acquisition',cumulative_review_reference='fixture-cumulative',
                    exceptions=[],operations={delivery.STAGE_PURPOSE:category(delivery.STAGE_PURPOSE,delivery.STAGE_USES),
                      delivery.CANONICAL_PURPOSE:category(delivery.CANONICAL_PURPOSE,delivery.CANONICAL_USES)}))
    monkeypatch.setattr(source_import,'current_source_records',lambda domain:(record,) if domain=='banking' else ())
    p['attestation']=token(p)
    return p,token,record


def test_keyless_uses_existing_owner_append_and_replay(isolated,bundle,keyless):
    p,token,record=keyless
    before=snapshot()
    assert control.submit(raw(p))['status']=='awaiting_owner_activation'
    assert snapshot()==before
    action(isolated,bundle,'activate')
    assert snapshot()==before
    p['offer']=None;p['attestation']=token(p)
    assert control.submit(raw(p))=={'status':'promoted','promoted_groups':1,'canonical_mutations':2}
    after=snapshot()
    assert control.submit(raw(p))['status']=='replayed'
    assert after==snapshot() and get(isolated,bundle)['state']=='proved'
    action(isolated,bundle,'revoke')
    assert control.submit(raw(p))['status']=='hold_or_denied'
    assert after==snapshot()


@pytest.mark.parametrize('change',[
    {'iss':'https://untrusted.invalid'},{'repository_id':'123'},{'repository_owner_id':'123'},
    {'ref':'refs/heads/untrusted'},{'event_name':'pull_request'},{'runner_environment':'self-hosted'},
    {'job_workflow_ref':'untrusted'},{'job_workflow_sha':'2'*40},{'workflow_ref':'untrusted'},
    {'aud':'wrong'},{'sub':'repo:untrusted'},{'exp':1},
])
def test_wrong_identity_or_content_rejected(isolated,bundle,keyless,change):
    p,token,_=keyless;before=snapshot()
    p['attestation']=token(p,**change)
    assert control.submit(raw(p))['status']=='hold_or_denied'
    assert get(isolated,bundle) is None and snapshot()==before


@pytest.mark.parametrize('fault',['not_owned','exact_revision','wrong_operation','wrong_audience','expired_category',
                                   'restricted','wrong_source_pin','missing_review','tampered_scope','tampered_offer','static_downgrade'])
def test_source_authority_or_review_defect_holds(isolated,bundle,keyless,fault):
    p,token,record=keyless;before=snapshot()
    op=record['integration_factual_operations']
    if fault=='not_owned': del record['integration_factual_operations']
    elif fault=='exact_revision': op['original_sha256']='f'*64
    elif fault=='wrong_operation': op['operations'][delivery.CANONICAL_PURPOSE]['permitted_uses']=sorted(delivery.STAGE_USES)
    elif fault=='wrong_audience': op['operations'][delivery.CANONICAL_PURPOSE]['audience']='public'
    elif fault=='expired_category': op['operations'][delivery.CANONICAL_PURPOSE]['valid_until']='2020-01-01T00:00:00Z'
    elif fault=='restricted': record['restrictions']=['fixture-hold']
    elif fault=='wrong_source_pin': op['authority_revision']='e'*64
    elif fault=='missing_review': del p['attestation']
    elif fault=='tampered_scope': p['review']['scope']['owner_id']='different-owner'
    elif fault=='tampered_offer': p['offer']['max_atoms']+=1
    elif fault=='static_downgrade': p=bundle[0]
    assert control.submit(raw(p))['status']=='hold_or_denied'
    assert get(isolated,bundle) is None and snapshot()==before


def test_source_change_after_offer_blocks_activation(isolated,bundle,keyless):
    p,_,record=keyless
    assert control.submit(raw(p))['status']=='awaiting_owner_activation'
    before=snapshot()
    record['integration_factual_operations']['operations'][delivery.CANONICAL_PURPOSE]['exceptions']=['withdrawn']
    with pytest.raises(PermissionError):
        action(isolated,bundle,'activate')
    assert get(isolated,bundle)['state']=='pending' and snapshot()==before


def test_partial_keyless_config_holds_static(isolated,bundle,keyless,monkeypatch):
    monkeypatch.delenv(att.MODE_ENV)
    assert control.submit(raw(bundle[0]))['status']=='hold_or_denied'
    assert get(isolated,bundle) is None
