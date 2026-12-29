"""Real isolated handoff to staging and promotion, with independent synthetic adapters."""
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from hashlib import sha256
import json
import pytest
from cios.applications.flora.blueprint_import import automatic_promotion as auto
from cios.applications.flora.blueprint_import import integration_handoff as handoff
from cios.applications.flora.blueprint_import import BlueprintPackageRegistry, CanonicalPromotionService
from cios.applications.flora.blueprint_import.candidates import CandidateStagingRepository
from cios.applications.flora.research_intelligence.source_lifecycle import lifecycle_path
from cios.applications.flora.storage import atomic_write_json
from tools.research.tpc002_fixture import archive
from tests.test_groe_li5_automatic_promotion import (isolated,synthetic_source,OWNER,WORKSPACE,ENTERPRISE,
    authority,provider,snapshot)
from tests.test_groe_li5_policy_operator import activation

pytestmark=pytest.mark.real_security_boundary

@pytest.fixture
def reviewed_handoff(isolated,monkeypatch):
    _,old_pkg,e,o,*_=isolated
    # Unstaged archive using same independently synthetic calibration pair,
    # distinct bytes/identity; never infer production mapping from its route.
    content=archive(ENTERPRISE,[{'external_id':e['evidence_id'],'record_class':'evidence',
       'truth_class':'evidence_backed','payload':e},{'external_id':o['observation_id'],
       'record_class':'observation','truth_class':'observed','payload':o}],'1.0.9')
    lineage=e['dot_lineage']
    packet=handoff.ReviewedCandidateArchive(lineage['dot_checkpoint'],lineage['dot_group_id'],
        lineage['dot_group_sha256'],sha256(content).hexdigest(),content,OWNER,WORKSPACE,ENTERPRISE,
        frozenset({(e['source_url'],lineage['source_revision'])}),frozenset({auto._hash(e)}),'c'*64,
        handoff.STAGING_PURPOSE,True,datetime.now(timezone.utc)+timedelta(minutes=5),'isolated-policy','d'*64)
    monkeypatch.setattr(handoff,'_resolve_existing_reviewed_handoff',lambda *a:packet)
    assert not BlueprintPackageRegistry().get('bpi-pkg-'+packet.archive_sha256[:16])
    return packet


def test_machine_handoff_stages_and_promotes_without_human_review(isolated,synthetic_source,reviewed_handoff,tmp_path):
    store,_,e,*_=isolated;batch=reviewed_handoff
    _,_,_,token=activation(isolated,tmp_path)
    assert handoff.run_reviewed_group(token,batch.checkpoint,batch.group_id)=={'status':'promoted_factual_increment','canonical_mutations':2}
    pkg=BlueprintPackageRegistry().get('bpi-pkg-'+batch.archive_sha256[:16])
    assert pkg.received_by=='isolated-worker'
    assert len(CandidateStagingRepository().list_candidates(pkg.import_run_id))==2
    assert {d['reviewer_identity'] for d in CanonicalPromotionService().reviews.latest_by_candidate(pkg.import_run_id).values()}=={'isolated-worker'}
    before=snapshot()
    assert handoff.run_reviewed_group(token,batch.checkpoint,batch.group_id)=={'status':'repeat_no_change','canonical_mutations':0}
    assert before==snapshot()
    with store.transaction() as db:
        assert db.execute("SELECT count(*) FROM audit WHERE event='integration_candidate_staged'").fetchone()[0]==1


def test_missing_distinct_source_canonical_operation_retains_staged_exception(isolated,reviewed_handoff,tmp_path):
    batch=reviewed_handoff
    _,_,_,token=activation(isolated,tmp_path);before=snapshot()
    result=handoff.run_reviewed_group(token,batch.checkpoint,batch.group_id)
    assert result['status']=='hold_source_canonical_operation_or_complete_group' and before==snapshot()
    pkg=BlueprintPackageRegistry().get('bpi-pkg-'+batch.archive_sha256[:16])
    assert len(CandidateStagingRepository().list_candidates(pkg.import_run_id))==2
    assert not CanonicalPromotionService().reviews.latest_by_candidate(pkg.import_run_id)


@pytest.mark.parametrize('bad',[{'owner_id':'other'},{'group_sha256':'a'*64},{'complete_group':False},
    {'purpose':'public_views'},{'archive_sha256':'a'*64},{'claim_fingerprints':frozenset({'a'*64})}])
def test_invalid_or_incomplete_handoff_never_commits_staging(isolated,reviewed_handoff,tmp_path,monkeypatch,bad):
    batch=reviewed_handoff;altered=replace(batch,**bad)
    _,_,_,token=activation(isolated,tmp_path);before=snapshot()
    monkeypatch.setattr(handoff,'_resolve_existing_reviewed_handoff',lambda *a:altered)
    assert handoff.run_reviewed_group(token,batch.checkpoint,batch.group_id)['status'].startswith('hold_')
    assert not BlueprintPackageRegistry().get('bpi-pkg-'+batch.archive_sha256[:16])
    assert before==snapshot()


def test_missing_handoff_and_withdrawn_revision_fail_before_stage(isolated,reviewed_handoff,tmp_path,monkeypatch):
    batch=reviewed_handoff;_,_,_,token=activation(isolated,tmp_path)
    monkeypatch.setattr(handoff,'_resolve_existing_reviewed_handoff',lambda *a:None)
    assert handoff.stage_reviewed_group(token,batch.checkpoint,batch.group_id)['status']=='hold_verified_research_handoff_or_source_staging_use'
    monkeypatch.setattr(handoff,'_resolve_existing_reviewed_handoff',lambda *a:batch)
    data=json.loads(lifecycle_path().read_text())
    for row in data['revisions']:
        if (row['url'],row['sha256']) in batch.dependencies:row['lifecycle']='withdrawn'
    atomic_write_json(lifecycle_path(),data)
    assert handoff.stage_reviewed_group(token,batch.checkpoint,batch.group_id)['status']=='hold_exact_owned_source_revision'
    assert not BlueprintPackageRegistry().get('bpi-pkg-'+batch.archive_sha256[:16])


def test_handoff_revoked_during_staging_rolls_back(isolated,reviewed_handoff,tmp_path,monkeypatch):
    batch=reviewed_handoff
    store=isolated[0];_,_,_,token=activation(isolated,tmp_path);before=snapshot()
    calls=0
    def resolve(*args):
        nonlocal calls
        calls+=1
        return batch if calls==1 else None
    monkeypatch.setattr(handoff,'_resolve_existing_reviewed_handoff',resolve)
    assert handoff.run_reviewed_group(token,batch.checkpoint,batch.group_id)['status'].startswith('hold_')
    assert not BlueprintPackageRegistry().get('bpi-pkg-'+batch.archive_sha256[:16])
    assert before==snapshot()
    with store.transaction() as db:
        assert db.execute("SELECT count(*) FROM audit WHERE event='integration_candidate_staged'").fetchone()[0]==0


def test_existing_archive_tampering_holds_replay(isolated,synthetic_source,reviewed_handoff,tmp_path):
    from cios.applications.flora.storage import data_path
    batch=reviewed_handoff;_,_,_,token=activation(isolated,tmp_path)
    assert handoff.run_reviewed_group(token,batch.checkpoint,batch.group_id)['canonical_mutations']==2
    pkg=BlueprintPackageRegistry().get('bpi-pkg-'+batch.archive_sha256[:16])
    path=data_path(pkg.archive_path);path.chmod(0o600);path.write_bytes(b'changed isolated archive')
    before=snapshot()
    assert handoff.run_reviewed_group(token,batch.checkpoint,batch.group_id)['status']=='hold_archive_checksum'
    assert before==snapshot()
