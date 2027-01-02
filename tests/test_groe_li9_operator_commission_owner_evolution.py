"""Exact runtime successor plus negative checks; no production authority."""
from hashlib import sha256
from pathlib import Path
import subprocess
import pytest
from tools.research import groe_operator_commission_owner_evolution as operator
from tools.research import groe_inventory_receipt_evolution as inventory
from tools.research import groe_on_demand_owner_evolution as on_demand
from tools.research import groe_on_demand_syntax_evolution as syntax
from tools.research import groe_renewable_portfolio_owner_evolution as renewable
from tools.research import groe_li8_owner_evolution as li8

ROOT=Path(__file__).resolve().parents[1]
def git(*args):
    return subprocess.check_output(['git',*args],cwd=ROOT)
def reviewed(path):
    return git('show',operator.APPROVED_HEAD+':'+path)

def test_exact_operator_successor():
    assert git('rev-parse',operator.APPROVED_HEAD+'^{tree}').decode().strip()==operator.APPROVED_TREE
    parents=git('cat-file','-p',operator.APPROVED_HEAD).split(b'\n\n',1)[0].splitlines()
    assert [p for p in parents if p.startswith(b'parent ')]==[b'parent '+operator.BASE.encode()]
    assert set(git('diff','--name-only',operator.BASE,operator.APPROVED_HEAD).decode().splitlines())==set(operator.CHANGES)|{operator.REGRESSION,operator.DOC}
    for path,digest in operator.PINS.items():
        assert sha256(reviewed(path)).hexdigest()==digest
        assert inventory.predecessor(path,on_demand.predecessor(path,(ROOT/path).read_bytes()))==reviewed(path)
        if path in renewable.PINS:
            assert sha256(git('show',operator.BASE+':'+path)).hexdigest()==renewable.PINS[path]
        if path not in operator.CHANGES: assert digest==renewable.PINS[path]
    assert operator.native_predecessor(operator.APP_PATH,reviewed(operator.APP_PATH))==git('show',operator.BASE+':'+operator.APP_PATH)
    assert operator.REVIEWER==renewable.REVIEWER
    from tools.research import groe_twin_commissioner_evolution as tc
    from tools.research import groe_certification_factory_evolution as certification
    assert li8.active_pins(ROOT)==certification.PINS
    li8.assert_exact_successor(ROOT)

@pytest.fixture
def exact(tmp_path):
    for path in operator.PINS:
        t=tmp_path/path;t.parent.mkdir(parents=True,exist_ok=True);t.write_bytes(reviewed(path))
    return tmp_path

@pytest.mark.parametrize('path',operator.PINS)
def test_tampered_or_missing_companion_holds(exact,path):
    li8.assert_exact_successor(exact)
    t=exact/path;t.write_bytes(t.read_bytes()+b'\n# unreviewed')
    with pytest.raises(AssertionError,match='Unreviewed managed activation reviewer companion'):
        li8.assert_exact_successor(exact)
    t.unlink()
    with pytest.raises(AssertionError,match='Unreviewed managed activation reviewer file type/mode'):
        li8.assert_exact_successor(exact)

@pytest.mark.parametrize('path',operator.CHANGES)
def test_mixed_successor_holds(tmp_path,path):
    for p in renewable.PINS:
        t=tmp_path/p;t.parent.mkdir(parents=True,exist_ok=True);t.write_bytes(git('show',operator.BASE+':'+p))
    t=tmp_path/path;t.parent.mkdir(parents=True,exist_ok=True);t.write_bytes(reviewed(path))
    assert operator.present(tmp_path)
    with pytest.raises(AssertionError,match='Unreviewed managed activation reviewer'):
        li8.assert_exact_successor(tmp_path)
