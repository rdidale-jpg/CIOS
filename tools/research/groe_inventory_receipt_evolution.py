"""Exact restricted-inventory candidate pin; no production authority.

Owner authorised implementation scope in issue #841 comment 8286476288.
Exact reviewed implementation bytes only. The historical operator successor
is not modified or implicitly authorised for any different runtime.
"""
from hashlib import sha256
from pathlib import Path
from . import groe_operator_commission_owner_evolution as operator

BASE='587da04a984f09dc8cb8da56143728599a1c36d6'
CANDIDATE='369207b0bd953522314dbb35fc47599cc05b90f0'
TREE='dd09662d18852c3818824ae0bfef5724bf492bd0'
HANDSHAKE='cios/applications/flora/integration_workload_handshake.py'
NEW_MARKER='cios/applications/flora/integration_inventory_receipt.py'
REGRESSION='tests/test_groe_li9_inventory_receipt.py'
DOC='docs/flora-runtime/groe-autonomous-factory/restricted-inventory-receipt.md'
CHANGES={HANDSHAKE:'3e4246f7ffe3b4e5ae0aa84e2305b5fe9b5cbdc8205597e2f2e2d3d752546137',
         NEW_MARKER:'1fb8f97ca147df815b90ac001bbe1d859092cfc9116bae108df9c81ded52df03'}
PINS={**operator.PINS,**CHANGES}
INSERTION=(
    b'    # Independently armed inventory-only mode uses this exact signed scheduled\n'
    b'    # caller. It cannot return inventory or enable delivery to GitHub.\n'
    b'    from . import integration_inventory_receipt as inventory\n'
    b'    if inventory.armed():\n'
    b'        inventory.recover(packet,deployed_sha=deployed_sha,keys=keys,now=now)\n'
    b'        return dict(DENIED)\n'
)
def present(root):
    root=Path(root)
    for p in (NEW_MARKER,REGRESSION):
        target=root/p
        if target.exists() or target.is_symlink():return True
    target=root/HANDSHAKE
    return target.is_file() and sha256(target.read_bytes()).hexdigest()==CHANGES[HANDSHAKE]

def predecessor(path,raw):
    if path!=HANDSHAKE or sha256(raw).hexdigest()!=CHANGES[HANDSHAKE]:return raw
    assert raw.count(INSERTION)==1
    prior=raw.replace(INSERTION,b'',1)
    assert sha256(prior).hexdigest()==operator.PINS[HANDSHAKE]
    return prior

def assert_exact_successor(root):
    from . import groe_managed_activation_owner_evolution as managed
    managed._assert_pins(root,PINS)
    raw=(Path(root)/HANDSHAKE).read_bytes()
    assert sha256(predecessor(HANDSHAKE,raw)).hexdigest()==operator.PINS[HANDSHAKE]
