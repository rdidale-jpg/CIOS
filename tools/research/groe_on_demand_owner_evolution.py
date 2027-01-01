"""Exact on-demand runtime and immutable reviewer pins; no live authority.
Owner authorised narrow implementation scope in issue #841 comment 8289413481.
Prior inventory and operator contracts remain independently pinned.
"""
from hashlib import sha256
from pathlib import Path
import subprocess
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

def present(root):
    root=Path(root)
    marker=root/NEW_MARKER
    return marker.exists() or marker.is_symlink() or any(
        (root/p).is_file() and sha256((root/p).read_bytes()).hexdigest()==h
        for p,h in CHANGES.items())

def predecessor(path, raw):
    if path not in CHANGES or sha256(raw).hexdigest()!=CHANGES[path]:
        return raw
    # Use the exact immutable predecessor tree (independently verified in CI).
    # No current branch/ref or unpinned file can provide predecessor bytes.
    prior=subprocess.check_output(['git','show',BASE_TREE+':'+path],
                                  cwd=Path(__file__).resolve().parents[2])
    assert sha256(prior).hexdigest()==inventory.PINS[path]
    return prior

def assert_exact_successor(root):
    from . import groe_managed_activation_owner_evolution as managed
    managed._assert_pins(root,PINS)
    for path,hash in inventory.PINS.items():
        assert sha256(predecessor(path,(Path(root)/path).read_bytes())).hexdigest()==hash
