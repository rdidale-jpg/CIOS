"""Exact protected industry reviewer acceptance; no operational authority."""
from hashlib import sha256
from pathlib import Path
import subprocess

import pytest
from tools.research import groe_industry_owner_evolution as industry
from tools.research import groe_managed_activation_owner_evolution as managed
from tools.research import groe_reviewer_isolation_owner_evolution as isolation
from tools.research import groe_renewable_portfolio_owner_evolution as renewable
from tools.research import groe_operator_commission_owner_evolution as operator
from tools.research import groe_inventory_receipt_evolution as inventory
from tools.research import groe_on_demand_owner_evolution as on_demand
from tools.research import groe_on_demand_syntax_evolution as syntax
from tools.research import groe_joint_owner_evolution as joint
from tools.research import groe_li8_owner_evolution as li8

ROOT=Path(__file__).resolve().parents[1]


def git(*args):
    return subprocess.check_output(["git",*args],cwd=ROOT)


def approved_bytes(path):
    data=git("show",industry.APPROVED_HEAD+":"+path)
    if path==industry.DISPATCH:
        assert sha256(data).hexdigest()==joint.PINS[path]
        assert data.count(joint.REVIEWER.encode())==2
        data=data.replace(joint.REVIEWER.encode(),industry.REVIEWER.encode())
    return data


def test_exact_industry_owner_and_current_cut():
    assert git("rev-parse",industry.APPROVED_HEAD+"^{tree}").decode().strip()==industry.APPROVED_TREE
    parents=git("cat-file","-p",industry.APPROVED_HEAD).split(b"\n\n",1)[0].splitlines()
    assert [p for p in parents if p.startswith(b"parent ")]==[b"parent "+industry.BASE.encode()]
    # Only the four reviewed research-format modules change in the
    # approved runtime; no native owner, Source, trust or schedule edit.
    changed=set(git("diff","--name-only",industry.BASE,industry.APPROVED_HEAD,"--","cios","tools/research",".github/workflows").decode().splitlines())
    assert changed==set(industry.RUNTIME)
    for path,expected in industry.PINS.items():
        data=approved_bytes(path)
        assert sha256(data).hexdigest()==expected
        assert git("show",managed.BASE+":"+path)==data
        if path not in managed.CHANGES:
            assert git("show",isolation.BASE+":"+path)==data
            if path not in isolation.CHANGES:
                assert git("show",renewable.BASE+":"+path)==data
                if path not in renewable.CHANGES:
                    assert git('show',operator.BASE+':'+path)==data
                    if path not in operator.CHANGES: assert inventory.predecessor(path,on_demand.predecessor(path,(ROOT/path).read_bytes()))==data
        if path not in industry.CHANGES:
            assert sha256(data).hexdigest()==joint.PINS[path]
    assert industry.present(ROOT) and joint.present(ROOT)
    from tools.research import groe_twin_commissioner_evolution as tc
    from tools.research import groe_certification_factory_evolution as certification
    assert li8.active_pins(ROOT)==certification.PINS
    li8.assert_exact_successor(ROOT)
    # Preserve the absence of a live catalogue in the historical reviewed cut;
    # the consolidated successor introduces only the separately pinned catalogue.
    catalogue="tools/research/groe_public_review_catalogue.json"
    assert git("ls-tree",industry.APPROVED_HEAD,"--",catalogue)==b""
    assert sha256((ROOT/catalogue).read_bytes()).hexdigest()==certification.PINS[catalogue]
    assert (ROOT/catalogue).read_bytes()==git("show",certification.LANE_BARE+":"+catalogue)


@pytest.fixture
def exact(tmp_path):
    # Use actual reviewed bytes, not whatever current candidate contains.
    for path in industry.PINS:
        t=tmp_path/path;t.parent.mkdir(parents=True,exist_ok=True)
        t.write_bytes(approved_bytes(path))
    return tmp_path


@pytest.mark.parametrize("path",industry.PINS)
def test_each_approved_companion_tamper_and_missing_holds(exact,path):
    li8.assert_exact_successor(exact)
    target=exact/path
    target.write_bytes(target.read_bytes()+b"\n# unreviewed")
    with pytest.raises(AssertionError,match="Unreviewed industry reviewer companion"):
        li8.assert_exact_successor(exact)
    target.unlink()
    with pytest.raises(AssertionError,match="Unreviewed industry reviewer file type/mode"):
        li8.assert_exact_successor(exact)


@pytest.mark.parametrize("path",industry.CHANGES)
def test_one_new_companion_cannot_mix_with_historical_owner(tmp_path,path):
    for p in joint.PINS:
        t=tmp_path/p;t.parent.mkdir(parents=True,exist_ok=True)
        t.write_bytes(git("show",industry.BASE+":"+p))
    t=tmp_path/path;t.parent.mkdir(parents=True,exist_ok=True)
    t.write_bytes(approved_bytes(path))
    assert industry.present(tmp_path)
    with pytest.raises(AssertionError,match="Unreviewed industry reviewer"):
        li8.assert_exact_successor(tmp_path)


def test_executable_symlink_aliased_parent_hold(exact):
    t=exact/industry.NEW_MARKER;raw=t.read_bytes()
    t.chmod(0o755)
    with pytest.raises(AssertionError,match="file type/mode"):li8.assert_exact_successor(exact)
    t.unlink();alt=exact/"alternate.py";alt.write_bytes(raw);t.symlink_to(alt)
    with pytest.raises(AssertionError,match="file type/mode"):li8.assert_exact_successor(exact)
    t.unlink();t.write_bytes(raw)
    parent=t.parent;moved=parent.with_name("moved");parent.rename(moved);parent.symlink_to(moved)
    with pytest.raises(AssertionError,match="file type/mode"):li8.assert_exact_successor(exact)
