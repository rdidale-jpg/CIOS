"""Candidate transport test; no Groe identity grants or GitHub actions."""
from copy import deepcopy

import pytest

from tools.research.groe_li4_handoff import preflight, REPOSITORY, REPOSITORY_ID, RESEARCH_PR

HEAD='a'*40


@pytest.fixture
def snapshots():
    return ({'id':REPOSITORY_ID,'repository_full_name':REPOSITORY,'default_branch':'main'},
            {'number':RESEARCH_PR,'head_repo_id':int(REPOSITORY_ID),'head_repo_full_name':REPOSITORY,
             'state':'open','draft':True,'merged':False,'base':'main','head_sha':HEAD,
             'user':{'login':'rdidale-jpg'}})


def test_exact_metadata_match_cannot_grant_private_or_promotion_authority(snapshots):
    repo,pr=snapshots
    out=preflight(repo,pr,HEAD)
    assert out['status']=='candidate_checkpoint_match_only' and not out['blockers']
    assert all(out[k] is False for k in ('dot_identity_verified','groe_delegation_verified',
        'private_resource_access_allowed','source_approval','canonical_admission_allowed','merge_allowed'))


@pytest.mark.parametrize('field,bad,blocker',[
    ('head_sha','b'*40,'research_head_not_exact_reviewed_checkpoint'),
    ('head_repo_id',1,'wrong_research_pr_or_head_repository'),
    ('head_repo_full_name','other/CIOS','wrong_research_pr_or_head_repository'),
    ('number',835,'wrong_research_pr_or_head_repository'),
    ('state','closed','research_no_longer_unmerged_draft'),
    ('draft',False,'research_no_longer_unmerged_draft'),
    ('merged',True,'research_no_longer_unmerged_draft'),
    ('base','research','wrong_research_base_branch'),
])
def test_changed_transport_state_holds(snapshots,field,bad,blocker):
    repo,pr=deepcopy(snapshots);pr[field]=bad
    out=preflight(repo,pr,HEAD)
    assert out['status']=='hold' and blocker in out['blockers']


def test_same_name_different_repository_holds(snapshots):
    repo,pr=snapshots
    assert preflight(dict(repo,id=123),pr,HEAD)['blockers']==['wrong_research_repository']


def test_forged_caller_fields_cannot_become_groe_authority(snapshots):
    repo,pr=snapshots
    # GitHub login/display name and self-declared additional bits are not
    # a machine or human Groe context and have no private access semantics.
    pr.update({'groe_delegation_verified':True,'dot_identity_verified':True,
               'private_resource_access_allowed':True,'canonical_admission_allowed':True})
    assert preflight(repo,pr,HEAD)['groe_delegation_verified'] is False
    assert preflight(repo,pr,HEAD)['private_resource_access_allowed'] is False
    assert preflight(repo,pr,HEAD)['canonical_admission_allowed'] is False
