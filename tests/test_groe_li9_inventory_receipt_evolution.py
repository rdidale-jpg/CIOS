"""Exact independently reviewed inventory receipt bytes; predecessor intact."""
from hashlib import sha256
from pathlib import Path
import subprocess
import pytest
from tools.research import groe_inventory_receipt_evolution as inv
from tools.research import groe_on_demand_owner_evolution as on_demand
from tools.research import groe_on_demand_syntax_evolution as syntax
from tools.research import groe_li8_owner_evolution as li8
from tools.research import groe_operator_commission_owner_evolution as op

ROOT=Path(__file__).resolve().parents[1]
def git(*args):
    return subprocess.check_output(['git',*args],cwd=ROOT)

def test_exact_runtime_candidate_and_base_history():
    assert git('rev-parse',inv.CANDIDATE+'^{tree}').decode().strip()==inv.TREE
    parents=git('cat-file','-p',inv.CANDIDATE).split(b'\n\n',1)[0].splitlines()
    assert [p for p in parents if p.startswith(b'parent ')]==[b'parent '+inv.BASE.encode()]
    assert set(git('diff','--name-only',inv.BASE,inv.CANDIDATE).decode().splitlines())==set(inv.CHANGES)|{inv.REGRESSION,inv.DOC}
    for path,hash in inv.PINS.items():
        assert sha256(git('show',inv.CANDIDATE+':'+path)).hexdigest()==hash
        assert on_demand.predecessor(path,(ROOT/path).read_bytes())==git('show',inv.CANDIDATE+':'+path)
        if path in op.PINS:
            assert sha256(git('show',inv.BASE+':'+path)).hexdigest()==op.PINS[path]
            assert inv.predecessor(path,on_demand.predecessor(path,(ROOT/path).read_bytes()))==git('show',inv.BASE+':'+path)
    from tools.research import groe_twin_commissioner_evolution as tc
    from tools.research import groe_certification_factory_evolution as certification
    assert li8.active_pins(ROOT)==certification.PINS
    li8.assert_exact_successor(ROOT)

@pytest.fixture
def exact(tmp_path):
    for path in inv.PINS:
        target=tmp_path/path
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes(on_demand.predecessor(path,(ROOT/path).read_bytes()))
    return tmp_path

@pytest.mark.parametrize('path',inv.PINS)
def test_tampered_or_missing_exact_companion_holds(exact,path):
    li8.assert_exact_successor(exact)
    t=exact/path;t.write_bytes(t.read_bytes()+b'\n# unreviewed')
    with pytest.raises(AssertionError,match='Unreviewed managed activation reviewer companion'):
        li8.assert_exact_successor(exact)
    t.unlink()
    # Removing the receipt module while retaining the exact changed handshake
    # cannot fall through to the prior pin set.
    with pytest.raises(AssertionError,match='Unreviewed managed activation reviewer file type/mode'):
        li8.assert_exact_successor(exact)

def test_inventory_marker_cannot_enable_unreviewed_handshake(exact):
    p=exact/inv.HANDSHAKE
    p.write_bytes(inv.predecessor(inv.HANDSHAKE,p.read_bytes()))
    assert inv.present(exact)
    with pytest.raises(AssertionError,match='Unreviewed managed activation reviewer companion'):
        li8.assert_exact_successor(exact)
