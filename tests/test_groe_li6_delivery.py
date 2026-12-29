"""Real signed transport, existing authority and canonical services in isolation.

Keys, approved decisions and target identities below are synthetic fixtures.
The adapter itself is not monkeypatched for positive or negative delivery.
"""
import base64
from copy import deepcopy
from datetime import datetime, timedelta, timezone
from hashlib import sha256
import json

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat
import pytest

from cios.applications.flora import integration_delivery as delivery
from cios.applications.flora import integration_policy_operator as operator
from cios.applications.flora.blueprint_import import automatic_promotion as auto, integration_handoff as handoff
from cios.applications.flora.blueprint_import.registry import BlueprintPackageRegistry
from cios.applications.flora.blueprint_import.candidates import CandidateStagingRepository
from cios.applications.flora.memory.repository import EnterpriseModelRepository
from cios.applications.flora.storage import data_root
from tests.test_groe_li5_automatic_promotion import (
    authority,provider,isolated,OWNER,WORKSPACE,ENTERPRISE,snapshot,
)
from tests.test_groe_li5_policy_operator import manifest
from tools.research.tpc002_fixture import archive

pytestmark=pytest.mark.real_security_boundary


def write(path,content):
    path.write_bytes(content)
    path.chmod(0o600)


def sign(path,payload,key):
    signature=base64.b64encode(key.sign(delivery.canonical_bytes(payload))).decode()
    write(path,delivery.canonical_bytes({'payload':payload,'signature':signature}))


def timestamps():
    now=datetime.now(timezone.utc)
    return dict(issued_at=(now-timedelta(seconds=2)).isoformat().replace('+00:00','Z'),
                expires_at=(now+timedelta(minutes=10)).isoformat().replace('+00:00','Z'))


@pytest.fixture
def signed_delivery(isolated,tmp_path,monkeypatch):
    store,_,e,o,*_=isolated
    inbox=tmp_path/'operator-inbox';inbox.mkdir(mode=0o700)
    credentials=tmp_path/'operator-secrets';credentials.mkdir(mode=0o700)
    keys={s:Ed25519PrivateKey.generate() for s in ('review','source')}
    for role,env in [('review',delivery.REVIEW_PIN_ENV),('source',delivery.SOURCE_PIN_ENV)]:
        raw=keys[role].public_key().public_bytes(Encoding.Raw,PublicFormat.Raw)
        write(inbox/(role+'.pub'),raw)
        monkeypatch.setenv(env,sha256(raw).hexdigest())
    monkeypatch.setenv(delivery.INBOX_ENV,str(inbox))
    monkeypatch.setenv(delivery.CREDENTIAL_ENV,str(credentials))
    m=manifest(isolated);p=operator.plan(store,m,expected_root=data_root(),quiesced=True)
    operator.apply(store,p,p['digest'],credentials/(m['policy_id']+'.json'),expected_root=data_root(),quiesced=True)
    token=json.loads((credentials/(m['policy_id']+'.json')).read_text())['credential']
    content=archive(ENTERPRISE,[{'external_id':e['evidence_id'],'record_class':'evidence',
        'truth_class':'evidence_backed','payload':e},{'external_id':o['observation_id'],
        'record_class':'observation','truth_class':'observed','payload':o}],'1.0.10')
    lineage=e['dot_lineage'];scope=dict(owner_id=OWNER,workspace_id=WORKSPACE,enterprise_id=ENTERPRISE)
    binding=dict(checkpoint=lineage['dot_checkpoint'],group_id=lineage['dot_group_id'],
        group_sha256=lineage['dot_group_sha256'],archive_sha256=sha256(content).hexdigest(),scope=scope,
        dependencies=[dict(url=e['source_url'],sha256=lineage['source_revision'])],
        claim_fingerprints=[auto._hash(e)])
    name=delivery._bindings(binding['checkpoint'],binding['group_id'],scope)
    def base(role,kind):
        return dict(schema=delivery.SCHEMA,issuer_role=role,kind=kind,**timestamps())
    review=base('review','reviewed_group')|binding|dict(repository=delivery.REPO,repository_id=delivery.REPO_ID,
        research_pr=delivery.RESEARCH_PR,research_blob='b'*40,
        research_path='docs/research/mundara-dot-pilot-20261227/'+lineage['dot_file'],complete_group=True,
        review_reference='synthetic-independent-review',policy_id=m['policy_id'])
    paths={'review':inbox/('review-'+name+'.json'),'staging':inbox/('source-staging-'+name+'.json'),
           'canonical':inbox/('source-canonical-'+name+'.json'),'queue':inbox/'queue.json',
           'archive':inbox/('archive-'+binding['archive_sha256']+'.zip')}
    def source(purpose,uses):
        return base('source','effective_source_operation')|binding|dict(purpose=purpose,audience=delivery.AUDIENCE,
            retained_form=delivery.RETAINED_FORM,complete_group=True,authority_reference='synthetic-existing-source-owner',
            decisions=[binding['dependencies'][0]|dict(category_id='synthetic-issuer-series',
                category_decision_revision='c'*64,permitted_uses=sorted(uses),
                lawful_acquisition_reference='synthetic-lawful-acquisition',
                cumulative_review_reference='synthetic-cumulative-review',exceptions=[])])
    stage=source(delivery.STAGE_PURPOSE,delivery.STAGE_USES)
    canonical=source(delivery.CANONICAL_PURPOSE,delivery.CANONICAL_USES)
    queue=base('review','bounded_cycle')|{'groups':[dict(checkpoint=binding['checkpoint'],group_id=binding['group_id'],
                            scope=scope,policy_id=m['policy_id'],priority=1)]}
    for name_,payload,role in [('review',review,'review'),('staging',stage,'source'),('canonical',canonical,'source'),('queue',queue,'review')]:
        sign(paths[name_],payload,keys[role])
    write(paths['archive'],content)
    return dict(store=store,token=token,keys=keys,review=review,staging=stage,canonical=canonical,
                queue=queue,paths=paths,binding=binding,inbox=inbox,credentials=credentials,plan=p)


def run(d):
    return handoff.run_reviewed_group(d['token'],d['binding']['checkpoint'],d['binding']['group_id'])


def test_signed_cycle_promotes_real_isolated_pair_replays_and_preserves_existing(isolated,signed_delivery):
    d=signed_delivery;_,_,e,o,old,_=isolated
    assert delivery.run_cycle()=={'status':'cycle_complete','promoted_groups':1,'canonical_mutations':2,
        'replayed_groups':0,'held_groups':0,'denied_groups':0}
    model=EnterpriseModelRepository().get(ENTERPRISE)
    assert model.attributes[e['affected_attribute']].current_value==e['normalised_amount']
    assert old['affected_attribute'] in model.attributes
    before=snapshot()
    result=delivery.run_cycle()
    assert result['replayed_groups']==1 and result['canonical_mutations']==0 and before==snapshot()
    with d['store'].transaction() as db:
        assert db.execute("SELECT count(*) FROM audit WHERE event='standing_factual_admission'").fetchone()[0]==1


@pytest.mark.parametrize('which',['review','staging','archive'])
def test_missing_review_staging_or_archive_never_stages(isolated,signed_delivery,which):
    d=signed_delivery;before=snapshot()
    d['paths'][which].unlink()
    assert run(d)['status']=='hold_verified_research_handoff_or_source_staging_use'
    assert not BlueprintPackageRegistry().get('bpi-pkg-'+d['binding']['archive_sha256'][:16])
    assert before==snapshot()


def test_distinct_canonical_source_hold_without_canonical_write(isolated,signed_delivery):
    d=signed_delivery;before=snapshot();d['paths']['canonical'].unlink()
    assert run(d)['status']=='hold_source_canonical_operation_or_complete_group'
    pkg=BlueprintPackageRegistry().get('bpi-pkg-'+d['binding']['archive_sha256'][:16])
    assert len(CandidateStagingRepository().list_candidates(pkg.import_run_id))==2
    assert before==snapshot()


@pytest.mark.parametrize('mutation',['unsigned','wrong_signer','expired','wrong_subject','wrong_archive',
    'not_complete','exception','wrong_operation','missing_source','wrong_policy'])
def test_signed_receipts_do_not_confer_unresolved_or_wrong_authority(isolated,signed_delivery,mutation):
    d=signed_delivery;before=snapshot()
    target='staging' if mutation in ('exception','wrong_operation','missing_source') else 'review'
    payload=deepcopy(d[target]);role='source' if target=='staging' else 'review'
    if mutation=='unsigned':
        raw=json.loads(d['paths'][target].read_text());raw['payload']['review_reference']='changed'
        write(d['paths'][target],delivery.canonical_bytes(raw))
    else:
        if mutation=='wrong_signer':role='source'
        elif mutation=='expired':payload['expires_at']='2020-01-01T00:00:00Z'
        elif mutation=='wrong_subject':payload['scope']['enterprise_id']='wrong'
        elif mutation=='wrong_archive':payload['archive_sha256']='1'*64
        elif mutation=='not_complete':payload['complete_group']=False
        elif mutation=='exception':payload['decisions'][0]['exceptions']=['awaiting_source_owner']
        elif mutation=='wrong_operation':payload['decisions'][0]['permitted_uses']=sorted(delivery.CANONICAL_USES)
        elif mutation=='missing_source':payload['decisions']=[]
        elif mutation=='wrong_policy':payload['policy_id']='another-policy'
        sign(d['paths'][target],payload,d['keys'][role])
    assert run(d)['status']=='hold_verified_research_handoff_or_source_staging_use'
    assert before==snapshot()
    assert not BlueprintPackageRegistry().get('bpi-pkg-'+d['binding']['archive_sha256'][:16])


def test_source_revoked_during_transaction_compensates(isolated,signed_delivery,monkeypatch):
    d=signed_delivery;before=snapshot();original=auto.require_active_policy_execution
    def checked(*args,**kwargs):
        if kwargs.get('after_write'):d['paths']['canonical'].unlink()
        return original(*args,**kwargs)
    monkeypatch.setattr(auto,'require_active_policy_execution',checked)
    with pytest.raises(PermissionError):run(d)
    assert before==snapshot()
    with d['store'].transaction() as db:
        assert db.execute('SELECT count(*) FROM integration_promotion_receipts').fetchone()[0]==0


@pytest.mark.parametrize('problem',['no_pin','same_key','wrong_pin','file_mode','symlink','queue_oversize','duplicate_queue'])
def test_transport_and_runner_fail_closed(isolated,signed_delivery,monkeypatch,problem):
    d=signed_delivery;before=snapshot()
    if problem=='no_pin':monkeypatch.delenv(delivery.REVIEW_PIN_ENV)
    elif problem=='same_key':monkeypatch.setenv(delivery.REVIEW_PIN_ENV, __import__('os').environ[delivery.SOURCE_PIN_ENV])
    elif problem=='wrong_pin':monkeypatch.setenv(delivery.REVIEW_PIN_ENV,'f'*64)
    elif problem=='file_mode':d['paths']['queue'].chmod(0o644)
    elif problem=='symlink':
        f=d['paths']['queue'];raw=f.read_bytes();f.unlink();other=d['inbox']/'other.json';write(other,raw);f.symlink_to(other)
    else:
        q=deepcopy(d['queue'])
        q['groups']*=11 if problem=='queue_oversize' else 2
        sign(d['paths']['queue'],q,d['keys']['review'])
    assert delivery.run_cycle()['canonical_mutations']==0 and before==snapshot()


def test_real_revocation_prevents_cycle(isolated,signed_delivery):
    d=signed_delivery;before=snapshot();store=d['store']
    plan=operator.plan_revocation(store,d['plan']['manifest']['policy_id'],'synthetic-operator','synthetic-revoke',
        expected_root=data_root(),quiesced=True)
    operator.revoke(store,plan,plan['digest'],expected_root=data_root(),quiesced=True)
    result=delivery.run_cycle()
    assert result['denied_groups']==1 and result['canonical_mutations']==0 and before==snapshot()


def test_default_disabled(isolated,monkeypatch):
    for key in (delivery.INBOX_ENV,delivery.REVIEW_PIN_ENV,delivery.SOURCE_PIN_ENV,delivery.CREDENTIAL_ENV):
        monkeypatch.delenv(key,raising=False)
    assert delivery.run_cycle()['status']=='hold_private_operator_queue_or_authority'
