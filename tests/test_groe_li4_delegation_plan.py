"""One standing delegation proposal, isolated operator review; no grant creation."""
from dataclasses import replace
import json

import pytest

from cios.applications.flora.enterprise_canvas.access import EnterpriseCanvasAccessRepository
from tests.flora_security_fixtures import existing_resource_acl
from tests.test_flora_security_repair_01b import authority
from tools.research.groe_li4_delegation_plan import prepare_plan,recheck_plan

pytestmark=pytest.mark.real_security_boundary


@pytest.fixture
def proposal(authority):
    store=authority[0]
    # Expand the synthetic fixture membership only to test two expressly
    # enumerated resources; never performed against a live owner store.
    with store.transaction() as db:
        db.execute("UPDATE memberships SET enterprises=? WHERE user_id=?",
                   (json.dumps(['synthetic-enterprise','synthetic-second']),'synthetic-human'))
    for target in ('synthetic-enterprise','synthetic-second'):
        existing_resource_acl(enterprise_id=target,workspace_id='synthetic-workspace',principal_id='synthetic-human')
    return {'actor_id':'synthetic-integration-worker','owner_id':'synthetic-human',
            'workspace_id':'synthetic-workspace','enterprise_ids':['synthetic-second','synthetic-enterprise'],
            'operation':'integration.reconcile','operator_reference':'synthetic-review-operator',
            'independent_review_reference':'synthetic-plan-reference','validity_days':30}


def test_one_exact_plan_can_cover_both_targets_but_confers_no_authority(authority,proposal):
    store=authority[0]
    with store.transaction() as db:
        counts={table:db.execute(f'SELECT count(*) FROM {table}').fetchone()[0]
                for table in ('principals','memberships','tokens','receipts','audit')}
    plan=prepare_plan(proposal)
    assert plan['proposal']['enterprise_ids']==['synthetic-enterprise','synthetic-second']
    assert len(plan['resource_bindings'])==2
    assert not plan['grant_created'] and not plan['operator_approval_verified']
    assert not plan['source_authority_verified'] and not plan['ticket_issuance_authorised']
    assert recheck_plan(plan)=='exact_prospective_plan_still_current'
    assert recheck_plan(dict(plan,grant_created=True))=='hold_modified_plan'
    with store.transaction() as db:
        assert counts=={table:db.execute(f'SELECT count(*) FROM {table}').fetchone()[0] for table in counts}
        assert db.execute("SELECT name FROM sqlite_master WHERE name='integration_worker_grants'").fetchone() is None


@pytest.mark.parametrize('change',[
    {'enterprise_ids':['*']},{'enterprise_ids':['workspace:all']},
    {'enterprise_ids':['synthetic-enterprise','synthetic-enterprise']},
    {'actor_id':'synthetic-human'},{'operation':'candidate.promote'},
    {'validity_days':365},{'operator_reference':''},
])
def test_scope_broadening_or_privileged_operation_refused(proposal,change):
    with pytest.raises(ValueError):
        prepare_plan(proposal|change)


@pytest.mark.parametrize('change',[
    {'enterprise_ids':['unknown-enterprise']},{'enterprise_ids':['canvas-synthetic-enterprise']},
    {'owner_id':'wrong-owner'},{'workspace_id':'wrong-workspace'},
])
def test_exact_resource_or_owner_missing_denied(proposal,change):
    with pytest.raises(PermissionError):
        prepare_plan(proposal|change)


def test_changed_acl_or_membership_holds_whole_standing_plan(authority,proposal):
    plan=prepare_plan(proposal)
    repo=EnterpriseCanvasAccessRepository();record=repo.get('synthetic-second')
    repo.save(replace(record,acl=()))
    assert recheck_plan(plan)=='hold_scope_unavailable'
    repo.save(record)
    assert recheck_plan(plan)=='exact_prospective_plan_still_current'
    with authority[0].transaction() as db:
        db.execute("UPDATE memberships SET version=version+1 WHERE user_id='synthetic-human'")
    assert recheck_plan(plan)=='hold_scope_changed'
