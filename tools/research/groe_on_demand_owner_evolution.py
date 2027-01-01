"""Exact on-demand runtime and immutable reviewer pins; no live authority.
Owner authorised narrow implementation scope in issue #841 comment 8289413481.
Prior inventory and operator contracts remain independently pinned.
"""
from hashlib import sha256
from pathlib import Path
from . import groe_inventory_receipt_evolution as inventory

BASE='652b5470c7cd117a928e24c27e1ea4dc527e1292'
BASE_TREE='a03f418a2948db98de6f42bfcef487e2fe93b01e'
REVIEWER='ea3791315ae26f5f5cdeda8423c205a233e58bcb'
REVIEWER_TREE='07c8e211bf8cd0b62571fb373b8f3b3cc39b4ce4'
CANDIDATE='8ce15c9fa1ea512812bcd92f3f4beac1819aebf4'
TREE='6536e859291c498c96cb92076dad390f4e0a64e5'
NEW_MARKER='tests/test_groe_li9_on_demand.py'
DOC='docs/flora-runtime/groe-autonomous-factory/on-demand-operator-cycle.md'
CHANGES={'.github/workflows/groe-li7-dispatch.yml': '90237ce4c58e57a7e451b4ffa138929e998d863d305491152969ef3fa195df4d',
 '.github/workflows/groe-li7-review.yml': 'e4acedfda121d4c4f4e1d5a45707ad7ea41b0e49bc96f987f072cc091371571a',
 'cios/applications/flora/integration_attestation.py': '015109d0c4b684390488390795e0fb4db3c6a9dad69021244be4ac0b6feb54e1',
 'cios/applications/flora/integration_inventory_receipt.py': '8ff949b9f02dbaa7a509bed9f2578f005df07dbd00dc907b38d8de2785c10d6b',
 'cios/applications/flora/integration_operator_commission.py': '0f82dbe9a67254594f1c80f4ad0e7b6e4884289f526ed75355c350442ad50368',
 'cios/applications/flora/integration_workload_handshake.py': 'ce0e33b7a289ce88d82b5fcb1ef349e5d4278246c3a73ee32a9becff467971f5',
 'cios/applications/flora/integration_workload_identity.py': '6c675f7b4a47ce2a5a1011924a2574fd5d45a90717408724d68aef5d2525f04a',
 'tools/research/groe_factory_reviewer.py': 'a81bc2a64f88fc117bd43d6f3a538f8468462720f25d6d2ea05150a4acac5493'}
PINS={**inventory.PINS,**CHANGES}
# Exact reverse edits: independent of checkout depth; historical real Git
# objects and both complete tree hashes are also verified by hosted tests.
REVERSE_EDITS={'.github/workflows/groe-li7-dispatch.yml': [(12, 14, []),
                                             (69,
                                              70,
                                              [b'    uses: rdidale-jpg/CIOS/.github/workflows/groe-li7-review.yml@bcd2955'
                                               b'cebcd50e3203a76c9b5ab9e2dd4dc780b\n']),
                                             (74, 85, [])],
 '.github/workflows/groe-li7-review.yml': [(29,
                                            30,
                                            [b"    if: github.repository_id == '1283098632' && github.repository == 'rdidal"
                                             b"e-jpg/CIOS' && github.ref == 'refs/heads/main' && (github.event_name == 'wor"
                                             b"kflow_dispatch' || (github.event_name == 'schedule' && inputs.portfolio && !"
                                             b'inputs.deliver && !inputs.proposal)) && !inputs.identity_proof\n']),
                                           (61,
                                            65,
                                            [b"          assert claims['event_name']==os.environ['GITHUB_EVENT_NAME'] and c"
                                             b"laims['event_name'] in ('workflow_dispatch','schedule') and claims['runner_e"
                                             b"nvironment']=='github-hosted'\n"]),
                                           (124, 128, [])],
 'cios/applications/flora/integration_attestation.py': [(29, 35, []),
                                                        (79, 90, []),
                                                        (192,
                                                         194,
                                                         [b"        if self.event=='schedule':\n",
                                                          b'            require(scheduled_mode()==self.scheduled_authority a'
                                                          b"nd self.scheduled_authority!='disabled'\n"]),
                                                        (223, 233, [b"    if event=='schedule':\n"])],
 'cios/applications/flora/integration_inventory_receipt.py': [(38,
                                                               39,
                                                               [b"REVIEWER='bcd2955cebcd50e3203a76c9b5ab9e2dd4dc780b'\n"]),
                                                              (185,
                                                               186,
                                                               [b'    require(ctx.reviewer_sha==REVIEWER and ctx.main_sha='
                                                                b'=deployed_sha)\n'])],
 'cios/applications/flora/integration_operator_commission.py': [(284,
                                                                 285,
                                                                 [b"    require(state['mode'] in ('proposal','deliver') and "
                                                                  b"verified.event=='schedule'\n"]),
                                                                (310,
                                                                 311,
                                                                 [b"    require(verified is not None and verified.event=='sc"
                                                                  b"hedule'\n"]),
                                                                (349,
                                                                 350,
                                                                 [b"            and b['verified'] is not None and b['verifie"
                                                                  b"d'].event=='schedule'\n"])],
 'cios/applications/flora/integration_workload_handshake.py': [(22, 24, [])],
 'cios/applications/flora/integration_workload_identity.py': [(57,
                                                               58,
                                                               [b'    """A distinct read-only configuration audience for t'
                                                                b'he scheduled workload."""\n']),
                                                              (61,
                                                               62,
                                                               [b'        att.require(self.event=="schedule" and att.hex_v'
                                                                b'alue(self.reviewer_sha,40)\n']),
                                                              (92, 94, [])],
 'tools/research/groe_factory_reviewer.py': [(533, 558, []),
                                             (567,
                                              569,
                                              [b'    check(os.environ.get("GITHUB_EVENT_NAME")=="schedule"\n',
                                               b'          and os.environ.get("GITHUB_REPOSITORY_ID")==att.REPO_ID\n']),
                                             (574,
                                              575,
                                              [b'                       os.environ["GITHUB_RUN_ID"],os.environ["GITHUB_RU'
                                               b'N_ATTEMPT"])\n']),
                                             (630,
                                              631,
                                              [b'        check(mode in ("dry","proposal","deliver","scheduled"))\n']),
                                             (644, 645, [b'            if mode!="scheduled":\n']),
                                             (648,
                                              652,
                                              [b'        if mode=="scheduled":\n',
                                               b'            check(os.environ.get("GITHUB_EVENT_NAME")=="schedule"\n']),
                                             (655, 662, []),
                                             (692,
                                              693,
                                              [b'            check(os.environ.get("GITHUB_EVENT_NAME")==("schedule" if ro'
                                               b'tation is not None else "workflow_dispatch")\n'])]}

def present(root):
    root=Path(root)
    marker=root/NEW_MARKER
    return marker.exists() or marker.is_symlink() or any(
        (root/p).is_file() and sha256((root/p).read_bytes()).hexdigest()==h
        for p,h in CHANGES.items())

def predecessor(path, raw):
    from . import groe_on_demand_syntax_evolution as syntax
    raw=syntax.predecessor(path,raw)
    if path not in CHANGES or sha256(raw).hexdigest()!=CHANGES[path]:
        return raw
    # Reverse only the exact reviewed bytes; an unreviewed input is never
    # accepted, and the output must match the historical independent pin.
    lines=raw.splitlines(keepends=True)
    for start,end,old in reversed(REVERSE_EDITS[path]):
        lines[start:end]=old
    prior=b''.join(lines)
    assert sha256(prior).hexdigest()==inventory.PINS[path]
    return prior

def assert_exact_successor(root):
    from . import groe_managed_activation_owner_evolution as managed
    managed._assert_pins(root,PINS)
    for path,hash in inventory.PINS.items():
        assert sha256(predecessor(path,(Path(root)/path).read_bytes())).hexdigest()==hash
