"""Exact managed activation assurance; no production authority."""
from hashlib import sha256
from pathlib import Path
import subprocess

import pytest
from tools.research import groe_managed_activation_owner_evolution as managed
from tools.research import groe_reviewer_isolation_owner_evolution as isolation
from tools.research import groe_renewable_portfolio_owner_evolution as renewable
from tools.research import groe_operator_commission_owner_evolution as operator
from tools.research import groe_inventory_receipt_evolution as inventory
from tools.research import groe_on_demand_owner_evolution as on_demand
from tools.research import groe_on_demand_syntax_evolution as syntax
from tools.research import groe_industry_owner_evolution as industry
from tools.research import groe_li8_owner_evolution as li8

ROOT=Path(__file__).resolve().parents[1]


def git(*args):
    return subprocess.check_output(["git",*args],cwd=ROOT)


def approved_bytes(path):
    data=git("show",managed.APPROVED_HEAD+":"+path)
    if path==managed.DISPATCH:
        assert sha256(data).hexdigest()==industry.PINS[path]
        assert data.count(industry.REVIEWER.encode())==2
        data=data.replace(industry.REVIEWER.encode(),managed.REVIEWER.encode())
    return data


def test_exact_managed_owner_and_current_cut():
    assert git("rev-parse",managed.APPROVED_HEAD+"^{tree}").decode().strip()==managed.APPROVED_TREE
    parents=git("cat-file","-p",managed.APPROVED_HEAD).split(b"\n\n",1)[0].splitlines()
    assert [p for p in parents if p.startswith(b"parent ")]==[b"parent "+managed.BASE.encode()]
    changed=set(git("diff","--name-only",managed.BASE,managed.APPROVED_HEAD).decode().splitlines())
    assert changed==set(managed.RUNTIME)|{managed.NEW_MARKER,"docs/flora-runtime/groe-autonomous-factory/managed-activation-configuration.md"}
    for path,expected in managed.PINS.items():
        data=approved_bytes(path)
        assert sha256(data).hexdigest()==expected
        assert git("show",isolation.BASE+":"+path)==data
        if path not in isolation.CHANGES:
            assert git("show",renewable.BASE+":"+path)==data
            if path not in renewable.CHANGES:
                assert git('show',operator.BASE+':'+path)==data
                if path not in operator.CHANGES: assert inventory.predecessor(path,on_demand.predecessor(path,(ROOT/path).read_bytes()))==data
        assert sha256(git("show",managed.BASE+":"+path)).hexdigest()==industry.PINS[path]
        if path not in managed.CHANGES:
            assert expected==industry.PINS[path]
    assert managed.present(ROOT)
    from tools.research import groe_twin_commissioner_evolution as tc
    from tools.research import groe_certification_factory_evolution as certification
    assert li8.active_pins(ROOT)==certification.PINS
    li8.assert_exact_successor(ROOT)
    # Preserve the absence of a live catalogue in the historical reviewed cut;
    # the consolidated successor introduces only the separately pinned catalogue.
    catalogue="tools/research/groe_public_review_catalogue.json"
    assert git("ls-tree",managed.APPROVED_HEAD,"--",catalogue)==b""
    assert sha256((ROOT/catalogue).read_bytes()).hexdigest()==certification.PINS[catalogue]
    assert (ROOT/catalogue).read_bytes()==git("show",certification.LANE_BARE+":"+catalogue)


@pytest.fixture
def exact(tmp_path):
    for path in managed.PINS:
        t=tmp_path/path;t.parent.mkdir(parents=True,exist_ok=True)
        t.write_bytes(approved_bytes(path))
    return tmp_path


@pytest.mark.parametrize("path",managed.PINS)
def test_each_approved_companion_tamper_and_missing_holds(exact,path):
    li8.assert_exact_successor(exact)
    target=exact/path
    target.write_bytes(target.read_bytes()+b"\n# unreviewed")
    with pytest.raises(AssertionError,match="Unreviewed managed activation reviewer companion"):
        li8.assert_exact_successor(exact)
    target.unlink()
    with pytest.raises(AssertionError,match="Unreviewed managed activation reviewer file type/mode"):
        li8.assert_exact_successor(exact)


@pytest.mark.parametrize("path",managed.CHANGES)
def test_one_new_companion_cannot_mix_with_historical_owner(tmp_path,path):
    for p in industry.PINS:
        t=tmp_path/p;t.parent.mkdir(parents=True,exist_ok=True)
        t.write_bytes(git("show",managed.BASE+":"+p))
    t=tmp_path/path;t.write_bytes(approved_bytes(path))
    assert managed.present(tmp_path)
    with pytest.raises(AssertionError,match="Unreviewed managed activation reviewer"):
        li8.assert_exact_successor(tmp_path)


def test_executable_symlink_aliased_parent_hold(exact):
    t=exact/managed.RUNTIME[0];raw=t.read_bytes()
    t.chmod(0o755)
    with pytest.raises(AssertionError,match="file type/mode"):li8.assert_exact_successor(exact)
    t.unlink();alt=exact/"alternate.py";alt.write_bytes(raw);t.symlink_to(alt)
    with pytest.raises(AssertionError,match="file type/mode"):li8.assert_exact_successor(exact)
    t.unlink();t.write_bytes(raw)
    parent=t.parent;moved=parent.with_name("moved");parent.rename(moved);parent.symlink_to(moved)
    with pytest.raises(AssertionError,match="file type/mode"):li8.assert_exact_successor(exact)
