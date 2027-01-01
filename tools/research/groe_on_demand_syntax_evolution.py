"""Pin exact YAML-only operational repair and unchanged semantics."""
from hashlib import sha256
from pathlib import Path
from . import groe_on_demand_owner_evolution as previous
BASE='55ce534a6ba446610ec5ae4e75a9c810c67a6c96'
BASE_TREE='6e524f99b92992e2572731c22b24bf155ecbfda6'
REVIEWER='00e6231dabba3e5092c90dc44f67c1f645bd6a73'
REVIEWER_TREE='a8ff9999366a688fe60e520c9f474deb6f9ea88f'
CANDIDATE='407f58837edd6cbb8514fa06b7a36c6d564ab183'
TREE='a8f36462d2210eebfe71eeebdfadc35e1c9fc1d1'
NEW_MARKER='tests/test_groe_li9_on_demand_workflow_syntax.py'
CHANGES={'.github/workflows/groe-li7-dispatch.yml': 'eedd09412b709f1dfecd4811f4e0cbc20eff76bc3e0e1b45a89a3e0180ef69da',
 '.github/workflows/groe-li7-review.yml': '4a3337ae0c56a8dc43aa199fc2ebad343fe057ffb53f29cd7c2be712ae1cd874',
 'cios/applications/flora/integration_attestation.py': '5f952657189acd92bd5318885465a140a696f3a51cfd4fbd5a39e6312dd11450',
 'cios/applications/flora/integration_inventory_receipt.py': 'e794db6a3cbe3eabd61a9d0892b760d49286d8ad058e6ce5c720029b10de38e1'}
PINS={**previous.PINS,**CHANGES}
REVERSE_EDITS={'.github/workflows/groe-li7-dispatch.yml': [(69,
                                              70,
                                              [b'    uses: rdidale-jpg/CIOS/.github/workflows/groe-li7-review.yml@ea37913'
                                               b'15ae26f5f5cdeda8423c205a233e58bcb\n']),
                                             (78,
                                              80,
                                              [b"    if: github.repository_id == '1283098632' && github.repository == 'rd"
                                               b"idale-jpg/CIOS' && github.ref == 'refs/heads/main' && github.event_name "
                                               b"== 'issue_comment' && github.event.action == 'created' && github.event.i"
                                               b'ssue.number == 841 && !github.event.issue.pull_request && github.actor_i'
                                               b"d == '297654141' && github.event.comment.user.id == 297654141 && github."
                                               b"event.comment.author_association == 'OWNER' && github.event.comment.body"
                                               b" == 'Groe operator request: execute one bounded governed cycle.'\n"]),
                                             (83,
                                              84,
                                              [b'    uses: rdidale-jpg/CIOS/.github/workflows/groe-li7-review.yml@ea37913'
                                               b'15ae26f5f5cdeda8423c205a233e58bcb\n'])],
 '.github/workflows/groe-li7-review.yml': [(29,
                                            31,
                                            [b"    if: github.repository_id == '1283098632' && github.repository == 'rdidal"
                                             b"e-jpg/CIOS' && github.ref == 'refs/heads/main' && (github.event_name == 'wor"
                                             b"kflow_dispatch' || ((github.event_name == 'schedule' || (github.event_name ="
                                             b"= 'issue_comment' && github.event.action == 'created' && github.event.issue."
                                             b"number == 841 && !github.event.issue.pull_request && github.actor_id == '297"
                                             b"654141' && github.event.comment.user.id == 297654141 && github.event.comment"
                                             b".author_association == 'OWNER' && github.event.comment.body == 'Groe operato"
                                             b"r request: execute one bounded governed cycle.')) && inputs.portfolio && !in"
                                             b'puts.deliver && !inputs.proposal)) && !inputs.identity_proof\n'])],
 'cios/applications/flora/integration_attestation.py': [(31,
                                                         32,
                                                         [b"ON_DEMAND_REVIEWER = 'ea3791315ae26f5f5cdeda8423c205a233e58b"
                                                          b"cb'\n"])],
 'cios/applications/flora/integration_inventory_receipt.py': [(38,
                                                               39,
                                                               [b"REVIEWER='ea3791315ae26f5f5cdeda8423c205a233e58bcb'\n"])]}

def present(root):
    root=Path(root);marker=root/NEW_MARKER
    return marker.exists() or marker.is_symlink() or any(
        (root/p).is_file() and sha256((root/p).read_bytes()).hexdigest()==h
        for p,h in CHANGES.items())

def predecessor(path,raw):
    from . import groe_twin_commissioner_evolution as commissioner
    raw=commissioner.predecessor(path,raw)
    if path not in CHANGES or sha256(raw).hexdigest()!=CHANGES[path]:
        return raw
    lines=raw.splitlines(keepends=True)
    for i,j,old in reversed(REVERSE_EDITS[path]):lines[i:j]=old
    prior=b''.join(lines)
    assert sha256(prior).hexdigest()==previous.PINS[path]
    return prior

def assert_exact_successor(root):
    from . import groe_managed_activation_owner_evolution as managed
    managed._assert_pins(root,PINS)
    for path,h in previous.PINS.items():
        old=predecessor(path,(Path(root)/path).read_bytes())
        assert sha256(old).hexdigest()==h
        assert sha256(previous.predecessor(path,old)).hexdigest()==previous.inventory.PINS[path]
