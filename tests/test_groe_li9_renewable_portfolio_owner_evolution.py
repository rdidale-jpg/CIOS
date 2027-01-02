"""Exact successor history, companion pins and no mixed-cut acceptance."""
from hashlib import sha256
from pathlib import Path
import subprocess
import pytest
from tools.research import groe_renewable_portfolio_owner_evolution as renewable
from tools.research import groe_operator_commission_owner_evolution as operator
from tools.research import groe_inventory_receipt_evolution as inventory
from tools.research import groe_on_demand_owner_evolution as on_demand
from tools.research import groe_on_demand_syntax_evolution as syntax
from tools.research import groe_reviewer_isolation_owner_evolution as isolation
from tools.research import groe_li8_owner_evolution as li8

ROOT=Path(__file__).resolve().parents[1]

def git(*args):
    return subprocess.check_output(["git",*args],cwd=ROOT)

def reviewed(path):
    data=git("show",renewable.APPROVED_HEAD+":"+path)
    if path==renewable.DISPATCH:
        assert sha256(data).hexdigest()==isolation.PINS[path]
        assert data.count(isolation.REVIEWER.encode())==2
        data=data.replace(isolation.REVIEWER.encode(),renewable.REVIEWER.encode())
    return data

def test_exact_renewable_owner_and_current_cut():
    assert git("rev-parse",renewable.APPROVED_HEAD+"^{tree}").decode().strip()==renewable.APPROVED_TREE
    parents=git("cat-file","-p",renewable.APPROVED_HEAD).split(b"\n\n",1)[0].splitlines()
    assert [p for p in parents if p.startswith(b"parent ")]==[b"parent "+renewable.BASE.encode()]
    assert set(git("diff","--name-only",renewable.BASE,renewable.APPROVED_HEAD).decode().splitlines())==set(renewable.RUNTIME)|{renewable.REGRESSION,renewable.DOC}
    for path,expected in renewable.PINS.items():
        data=reviewed(path)
        assert sha256(data).hexdigest()==expected
        assert git('show',operator.BASE+':'+path)==data
        if path not in operator.CHANGES: assert inventory.predecessor(path,on_demand.predecessor(path,(ROOT/path).read_bytes()))==data
        if path in isolation.PINS:
            assert sha256(git("show",renewable.BASE+":"+path)).hexdigest()==isolation.PINS[path]
        if path not in renewable.CHANGES:
            assert expected==isolation.PINS[path]
    for path in (renewable.REGRESSION,renewable.DOC):
        assert inventory.predecessor(path,on_demand.predecessor(path,(ROOT/path).read_bytes()))==reviewed(path)
    assert renewable.present(ROOT)
    from tools.research import groe_twin_commissioner_evolution as tc
    from tools.research import groe_certification_factory_evolution as certification
    assert li8.active_pins(ROOT)==certification.PINS
    li8.assert_exact_successor(ROOT)
    # Preserve the absence of a live catalogue in the historical reviewed cut;
    # the consolidated successor introduces only the separately pinned catalogue.
    catalogue="tools/research/groe_public_review_catalogue.json"
    assert git("ls-tree",renewable.APPROVED_HEAD,"--",catalogue)==b""
    assert sha256((ROOT/catalogue).read_bytes()).hexdigest()==certification.PINS[catalogue]
    assert (ROOT/catalogue).read_bytes()==git("show",certification.LANE_BARE+":"+catalogue)

@pytest.fixture
def exact(tmp_path):
    for path in renewable.PINS:
        t=tmp_path/path;t.parent.mkdir(parents=True,exist_ok=True)
        t.write_bytes(reviewed(path))
    return tmp_path

@pytest.mark.parametrize("path",renewable.PINS)
def test_each_companion_tamper_and_missing_holds(exact,path):
    li8.assert_exact_successor(exact)
    t=exact/path;t.write_bytes(t.read_bytes()+b"\n# unreviewed")
    with pytest.raises(AssertionError,match="Unreviewed managed activation reviewer companion"):
        li8.assert_exact_successor(exact)
    t.unlink()
    with pytest.raises(AssertionError,match="Unreviewed managed activation reviewer file type/mode"):
        li8.assert_exact_successor(exact)

@pytest.mark.parametrize("path",renewable.CHANGES)
def test_one_new_companion_cannot_mix_with_historical_owner(tmp_path,path):
    for p in isolation.PINS:
        t=tmp_path/p;t.parent.mkdir(parents=True,exist_ok=True)
        t.write_bytes(git("show",renewable.BASE+":"+p))
    t=tmp_path/path;t.parent.mkdir(parents=True,exist_ok=True);t.write_bytes(reviewed(path))
    assert renewable.present(tmp_path)
    with pytest.raises(AssertionError,match="Unreviewed managed activation reviewer"):
        li8.assert_exact_successor(tmp_path)
