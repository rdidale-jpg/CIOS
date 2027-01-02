"""Exact separately reviewed native identity commissioner successor."""
from hashlib import sha256
from pathlib import Path
from . import groe_on_demand_syntax_evolution as previous

BASE='75fcae31de3efd3fb205bbe3354f5babb4b358e0'
BASE_TREE='a57f704dbd9c18213c6247fde0ca0eb0559ab68f'
CANDIDATE='fb53a45ec043580852787748b167288f111f2b18'
TREE='2ce518fe67c20ad086a878a2787039a710affd7d'
REVIEWER=previous.REVIEWER
NEW_MARKER='cios/applications/flora/integration_twin_commissioner.py'
REGRESSION='tests/test_groe_li9_twin_commissioner.py'
DOC='docs/flora-runtime/groe-autonomous-factory/native-twin-commissioner.md'
CHANGES={'cios/applications/flora/integration_subject_commission.py': 'b5e7d6bef51c78ac26031908d76ed1a498f48077473c1a1d45d3e08f9f9ca474',
 'cios/applications/flora/integration_twin_commissioner.py': 'c3e0e15cace86d7e97efb1e64eac71e7aab1699323420a3328348e739fd5081b',
 'cios/applications/flora/integration_workload_handshake.py': '159393f8f442d6bd9df954a10b2e1a28a9f013c94a2748590fae502e41364323'}
PINS={**previous.PINS,**CHANGES}
REVERSE_EDITS={'cios/applications/flora/integration_subject_commission.py': [(92, 96, [])],
 'cios/applications/flora/integration_workload_handshake.py': [(35, 38, [])]}

def present(root):
    root=Path(root)
    return any((root/p).exists() or (root/p).is_symlink() for p in (NEW_MARKER,REGRESSION)) or any(
        (root/p).is_file() and sha256((root/p).read_bytes()).hexdigest()==h for p,h in CHANGES.items())

def predecessor(path,raw):
    from . import groe_certification_factory_evolution as certification
    raw=certification.predecessor(path,raw)
    if path not in REVERSE_EDITS or sha256(raw).hexdigest()!=CHANGES[path]:return raw
    lines=raw.splitlines(keepends=True)
    for a,b,old in reversed(REVERSE_EDITS[path]):lines[a:b]=old
    prior=b''.join(lines)
    assert sha256(prior).hexdigest()==previous.PINS[path]
    return prior

def assert_exact_successor(root):
    from . import groe_managed_activation_owner_evolution as managed
    managed._assert_pins(root,PINS)
    for path,h in previous.PINS.items():
        old=predecessor(path,(Path(root)/path).read_bytes())
        assert sha256(old).hexdigest()==h
