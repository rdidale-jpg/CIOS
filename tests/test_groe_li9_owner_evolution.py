"""The new exact owner is accepted; all predecessor and tamper guarantees remain."""
from hashlib import sha256
from pathlib import Path
import subprocess
import pytest
from tests.flora_f2_owner_contract import assert_owner_compatible
from tools.research import groe_joint_owner_evolution as joint
from tools.research import groe_industry_owner_evolution as industry
from tools.research import groe_portfolio_owner_evolution as portfolio
from tools.research import groe_li8_owner_evolution as li8
from tools.research import groe_li5_owner_evolution as promotion
from tools.research import groe_workload_handshake_evolution as handshake

ROOT=Path(__file__).resolve().parents[1]
OLD='63edd9e9efbd774aec7d80e8d0930b3ee3d41e89'

def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT)


def test_exact_joint_review_and_current_owner(exact):
    assert git('rev-parse',joint.APPROVED_HEAD+'^{tree}').decode().strip()==joint.APPROVED_TREE
    headers=git('cat-file','-p',joint.APPROVED_HEAD).split(b'\n\n',1)[0].splitlines()
    assert [line for line in headers if line.startswith(b'parent ')]==[b'parent '+joint.PARENT.encode()]
    assert git('rev-parse',joint.PARENT+'^{commit}').decode().strip()==joint.PARENT
    changed=set(git('diff','--name-only',joint.BASE,joint.APPROVED_HEAD,'--','cios','tools/research','.github/workflows').decode().splitlines())
    assert changed==set(joint.RUNTIME)
    for path,expected in joint.PINS.items():
        reviewed=git('show',joint.APPROVED_HEAD+':'+path)
        if path==joint.DISPATCH:
            assert sha256(reviewed).hexdigest()==portfolio.PINS[path]
            assert reviewed.count(portfolio.REVIEWER.encode())==2
            reviewed=reviewed.replace(portfolio.REVIEWER.encode(),joint.REVIEWER.encode())
        assert sha256(reviewed).hexdigest()==expected
        assert (exact/path).read_bytes()==reviewed
    assert joint.present(exact) and li8.active_pins(exact)==joint.PINS
    li8.assert_exact_successor(exact)
    assert_owner_compatible(ROOT,promotion.PATH,git('show',OLD+':'+promotion.PATH))
    prior={p:git('show',OLD+':'+p) for p in promotion.DIRECTORY_BEFORE}
    promotion._verify_directory_successor(ROOT,promotion.DIRECTORY_CHANGES,prior.__getitem__)
    app=(ROOT/portfolio.APP_PATH).read_bytes()
    from tools.research import groe_operator_commission_owner_evolution as operator
    assert operator.native_predecessor(portfolio.APP_PATH,app)==git('show',joint.BASE+':'+portfolio.APP_PATH)
    assert sha256(handshake.predecessor(portfolio.APP_PATH,app)).hexdigest()==handshake.PREDECESSOR


@pytest.fixture
def exact(tmp_path):
    for path in joint.PINS:
        target=tmp_path/path; target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes(git('show',industry.BASE+':'+path))
    return tmp_path


@pytest.mark.parametrize('path',joint.PINS)
def test_unreviewed_or_missing_companion_holds(exact,path):
    li8.assert_exact_successor(exact)
    target=exact/path
    target.write_bytes(target.read_bytes()+b'\n# unreviewed')
    with pytest.raises(AssertionError,match='Unreviewed joint promotion companion'):
        li8.assert_exact_successor(exact)
    target.unlink()
    with pytest.raises(AssertionError,match='Unreviewed joint promotion file type/mode'):
        li8.assert_exact_successor(exact)


@pytest.mark.parametrize('path',joint.CHANGES)
def test_single_new_companion_cannot_select_previous_owner(tmp_path,path):
    for p in portfolio.PINS:
        target=tmp_path/p; target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes(git('show',joint.BASE+':'+p))
    target=tmp_path/path;target.parent.mkdir(parents=True,exist_ok=True)
    target.write_bytes(git('show',industry.BASE+':'+path))
    assert joint.present(tmp_path)
    with pytest.raises(AssertionError,match='Unreviewed joint promotion'):
        li8.assert_exact_successor(tmp_path)


def test_symlink_executable_and_parent_alias_hold(exact):
    target=exact/joint.NEW_MARKERS[0]; raw=target.read_bytes()
    target.chmod(0o755)
    with pytest.raises(AssertionError,match='file type/mode'):li8.assert_exact_successor(exact)
    target.unlink();alt=exact/'alt.py';alt.write_bytes(raw);target.symlink_to(alt)
    with pytest.raises(AssertionError,match='file type/mode'):li8.assert_exact_successor(exact)
    target.unlink();target.write_bytes(raw)
    parent=target.parent;moved=parent.with_name('moved');parent.rename(moved);parent.symlink_to(moved,target_is_directory=True)
    with pytest.raises(AssertionError,match='file type/mode'):li8.assert_exact_successor(exact)
