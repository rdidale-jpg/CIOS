"""Genuine-event on-demand boundary regression; isolated signatures/storage only."""
from dataclasses import asdict
import json
from pathlib import Path

import pytest

from cios.applications.flora import integration_attestation as att
from cios.applications.flora import integration_workload_identity as wi
from cios.applications.flora import integration_workload_handshake as hs
from cios.applications.flora import integration_inventory_receipt as inv
from cios.applications.flora import integration_operator_commission as op
from tools.research import groe_factory_reviewer as reviewer
from tests.test_groe_li9_operator_commission import (
    setup, start, isolated, bundle, keyless, authority, provider, snapshot,
)
from tests.test_groe_li9_inventory_receipt import configured, identity, decode, snapshot_files

pytestmark=pytest.mark.real_security_boundary


@pytest.fixture
def comment_event(tmp_path,monkeypatch):
    payload=dict(action='created', repository=dict(id=int(att.REPO_ID),full_name=att.REPO,
                    owner=dict(id=int(att.OWNER_ID))), issue=dict(number=att.ON_DEMAND_ISSUE),
                 sender=dict(id=int(att.OWNER_ID)), comment=dict(user=dict(id=int(att.OWNER_ID)),
                    author_association='OWNER',body=att.ON_DEMAND_COMMAND))
    p=tmp_path/'event.json'
    def write(payload=payload):
        p.write_text(json.dumps(payload))
    write()
    for k,v in {'GITHUB_EVENT_NAME':'issue_comment','GITHUB_ACTOR_ID':att.OWNER_ID,
                'GITHUB_EVENT_PATH':str(p),'GITHUB_REPOSITORY':att.REPO,
                'GITHUB_REPOSITORY_ID':att.REPO_ID,'GITHUB_REF':'refs/heads/main'}.items():
        monkeypatch.setenv(k,v)
    return payload,write


def test_exact_operator_command_and_schedule_unchanged(comment_event,monkeypatch):
    assert reviewer.managed_event()==att.ON_DEMAND_EVENT
    monkeypatch.setenv('GITHUB_EVENT_NAME','schedule')
    monkeypatch.delenv('GITHUB_EVENT_PATH')
    assert reviewer.managed_event()=='schedule'


@pytest.mark.parametrize('fault',['edited','wrong_repo','wrong_owner','wrong_issue','pr','wrong_sender',
    'wrong_commenter','association','other_command','arbitrary_command','wrong_runner_actor','manual_dispatch'])
def test_only_created_exact_owner_comment(comment_event,monkeypatch,fault):
    payload,write=comment_event
    if fault=='edited':payload['action']='edited'
    elif fault=='wrong_repo':payload['repository']['id']=1
    elif fault=='wrong_owner':payload['repository']['owner']['id']=1
    elif fault=='wrong_issue':payload['issue']['number']=842
    elif fault=='pr':payload['issue']['pull_request']={'url':'not-authorised'}
    elif fault=='wrong_sender':payload['sender']['id']=1
    elif fault=='wrong_commenter':payload['comment']['user']['id']=1
    elif fault=='association':payload['comment']['author_association']='CONTRIBUTOR'
    elif fault=='other_command':payload['comment']['body']='other command'
    elif fault=='arbitrary_command':payload['comment']['body']+= ' arbitrary text'
    elif fault=='wrong_runner_actor':monkeypatch.setenv('GITHUB_ACTOR_ID','1')
    else:monkeypatch.setenv('GITHUB_EVENT_NAME','workflow_dispatch')
    write()
    with pytest.raises(ValueError):reviewer.managed_event()


def test_on_demand_denial_never_falls_back_to_legacy_catalogue(comment_event,monkeypatch,capsys):
    monkeypatch.setenv('LI8_MODE','on_demand')
    monkeypatch.setenv('LI8_OPERATOR_CATALOGUE','untrusted legacy data')
    monkeypatch.setattr(reviewer,'managed_schedule_configuration',lambda:('dry',None,None))
    monkeypatch.setattr(reviewer.factory,'load_cycle_checkpoint',lambda *a:pytest.fail('research after denial'))
    reviewer.main()
    assert json.loads(capsys.readouterr().out)==dict(status='managed_configuration_unavailable',
        promoted_groups=0,canonical_mutations=0)


def _request(identity,*,ctx,**overrides):
    _,token,keys,now=identity
    claims=dict(aud=ctx.audience(),event_name=ctx.event,actor_id=att.OWNER_ID,
                job_workflow_ref=att.WORKFLOW+'@'+ctx.reviewer_sha,job_workflow_sha=ctx.reviewer_sha)
    packet=att.canonical(dict(purpose='portfolio_configuration',context=asdict(ctx),token=token(**(claims|overrides))))
    return hs.handshake(packet,deployed_sha=ctx.main_sha,keys=keys,now=now)


def test_signed_on_demand_inventory_is_encrypted_read_only(configured,identity,monkeypatch,capsys):
    store,pkg,plan,*_,recipient=configured
    monkeypatch.setenv(att.ON_DEMAND_ENV,'enabled')
    ctx=wi.ScheduledConfigurationContext(inv.REVIEWER,plan['commit'],'12345','1',att.ON_DEMAND_EVENT)
    before=snapshot_files(store)
    assert _request(identity,ctx=ctx)==hs.DENIED
    body=decode(capsys.readouterr().out.splitlines()[-1],recipient)
    assert body['owner_anchor_verified'] and body['matched']==1
    assert body['canonical_mutations']==body['routing_mutations']==0
    assert snapshot_files(store)==before


@pytest.mark.parametrize('fault',['disabled','wrong_actor','missing_actor','wrong_event','wrong_audience','wrong_reviewer','wrong_commit'])
def test_on_demand_inventory_rejects_invalid_or_disabled_before_read(configured,identity,monkeypatch,capsys,fault):
    store,pkg,plan,*_=configured
    monkeypatch.setenv(att.ON_DEMAND_ENV,'enabled')
    ctx=wi.ScheduledConfigurationContext(inv.REVIEWER,plan['commit'],'12345','1',att.ON_DEMAND_EVENT)
    overrides={}
    if fault=='disabled':monkeypatch.setenv(att.ON_DEMAND_ENV,'disabled')
    elif fault=='wrong_actor':overrides['actor_id']='1'
    elif fault=='missing_actor':overrides['actor_id']=None
    elif fault=='wrong_event':overrides['event_name']='schedule'
    elif fault=='wrong_audience':overrides['aud']='wrong'
    elif fault=='wrong_reviewer':overrides['job_workflow_sha']='1'*40
    else:overrides['sha']='1'*40
    monkeypatch.setattr(inv,'read_inventory',lambda *_:pytest.fail('unauthorised read'))
    assert _request(identity,ctx=ctx,**overrides)==hs.DENIED
    assert 'groe_inventory_receipt' not in capsys.readouterr().out


def test_signed_on_demand_uses_exact_existing_operator_proposal_append_replay(setup,monkeypatch):
    store,g,rows,config,args,entry,arm,plan,send=setup
    # Fixture reviewer identity only; production exact immutable SHA is pinned
    # separately in the release assurance and checked by real RSA verification.
    monkeypatch.setattr(att,'ON_DEMAND_REVIEWER',att.configured().workflow_sha)
    def submit(packet,**extra):
        return send(packet,**(dict(event_name=att.ON_DEMAND_EVENT,actor_id=att.OWNER_ID)|extra))
    params=args|{'submit_reviewed':submit}
    start()
    before=snapshot()
    assert reviewer.run([g],rows,config,mode='proposal',**params)['outcomes']=={'hold_or_denied':1}
    monkeypatch.setenv(att.ON_DEMAND_ENV,'enabled')
    for bad in ({'actor_id':'1'},{'event_name':'workflow_dispatch'},{'sha':'1'*40,'workflow_sha':'1'*40}):
        assert reviewer.run([g],rows,config,mode='proposal',**(args|{'submit_reviewed':lambda p:submit(p,**bad)}))['outcomes']=={'hold_or_denied':1}
    assert snapshot()==before
    assert reviewer.run([g],rows,config,mode='proposal',**params)['outcomes']=={'awaiting_owner_activation':1}
    assert snapshot()==before and att.scheduled_mode()=='deliver'
    assert reviewer.run([g],rows,config,mode='deliver',**params)['outcomes']=={'promoted':1}
    after=snapshot();assert after!=before
    monkeypatch.setenv(att.ON_DEMAND_ENV,'disabled')
    assert reviewer.run([g],rows,config,mode='deliver',**params)['outcomes']=={'hold_or_denied':1}
    assert snapshot()==after
    monkeypatch.setenv(att.ON_DEMAND_ENV,'enabled')
    assert reviewer.run([g],rows,config,mode='deliver',**params)['outcomes']=={'replayed':1}
    assert snapshot()==after
    monkeypatch.delenv(op.ARM);monkeypatch.delenv(op.PIN)
    assert reviewer.run([g],rows,config,mode='deliver',**params)['outcomes']=={'hold_or_denied':1}
    assert snapshot()==after


def test_caller_on_demand_no_secrets_or_inputs():
    p=Path('.github/workflows/groe-li7-dispatch.yml').read_text()
    command=p.split('\n  on-demand-portfolio:\n')[1].split('\n  identity-proof:\n')[0]
    assert 'issue_comment' in command and 'github.event.issue.number == 841' in command
    assert "github.actor_id == '297654141'" in command and att.ON_DEMAND_COMMAND in command
    assert 'secrets:' not in command and '${{ inputs.' not in command
    assert 'groe-portfolio-independent-review' in command
    assert att.ON_DEMAND_REVIEWER in command
    assert inv.REVIEWER==att.ON_DEMAND_REVIEWER
