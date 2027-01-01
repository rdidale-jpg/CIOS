"""Parse the complete GitHub YAML; a colon inside an expression is not a YAML quote."""
from pathlib import Path
import yaml
from cios.applications.flora import integration_attestation as att

def test_actual_caller_and_immutable_review_workflow_yaml():
    caller=yaml.load(Path('.github/workflows/groe-li7-dispatch.yml').read_text(),Loader=yaml.BaseLoader)
    review=yaml.load(Path('.github/workflows/groe-li7-review.yml').read_text(),Loader=yaml.BaseLoader)
    assert caller['on']['issue_comment']['types']==['created']
    assert 'schedule' in caller['on'] and 'workflow_dispatch' in caller['on']
    actual=caller['jobs']['on-demand-portfolio']
    assert actual['uses'].endswith('@'+att.ON_DEMAND_REVIEWER)
    assert caller['jobs']['scheduled-portfolio']['uses']==actual['uses']
    for guard in (actual['if'],review['jobs']['review']['if']):
        assert "github.event_name == 'issue_comment'" in guard
        assert "github.event.action == 'created'" in guard
        assert "github.event.issue.number == 841" in guard
        assert "!github.event.issue.pull_request" in guard
        assert "github.actor_id == '297654141'" in guard
        assert "github.event.comment.user.id == 297654141" in guard
        assert "github.event.comment.author_association == 'OWNER'" in guard
        assert "github.event.comment.body == '"+att.ON_DEMAND_COMMAND+"'" in guard
    assert set(actual['with'])=={'portfolio'} and 'secrets' not in actual
    assert actual['concurrency']==caller['jobs']['scheduled-portfolio']['concurrency']
