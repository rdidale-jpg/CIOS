"""Exact approved commissioning cut, retaining all earlier protected checks."""
from hashlib import sha256
from pathlib import Path
import subprocess
import pytest

from tests.flora_f2_owner_contract import assert_owner_compatible
from tools.research import groe_commissioning_owner_evolution as commissioning
from tools.research import groe_li8_owner_evolution as li8
from tools.research import groe_li5_owner_evolution as promotion
from tools.research import groe_operational_owner_evolution as operational

ROOT=Path(__file__).resolve().parents[1]
OLD='63edd9e9efbd774aec7d80e8d0930b3ee3d41e89'


def git(*args): return subprocess.check_output(['git',*args],cwd=ROOT)


def test_approved_tree_exact_current_runtime_and_workflows(exact):
    assert git('rev-parse',commissioning.APPROVED_HEAD+'^{tree}').decode().strip()==commissioning.APPROVED_TREE
    assert git('rev-parse',commissioning.REVIEWER+'^{tree}').decode().strip()==commissioning.REVIEWER_TREE
    names=set(git('diff','--name-only',commissioning.PREDECESSOR,commissioning.APPROVED_HEAD,
                  '--','cios','.github/workflows','tools/research').decode().splitlines())
    assert names==set(commissioning.CHANGES)
    for path,expected in commissioning.PINS.items():
        reviewed=git('show',commissioning.APPROVED_HEAD+':'+path)
        assert sha256(reviewed).hexdigest()==expected
        assert (exact/path).read_bytes()==reviewed
        if path!='.github/workflows/groe-li7-dispatch.yml':
            assert git('show',commissioning.REVIEWER+':'+path)==reviewed
    assert commissioning.present(exact)
    commissioning.assert_exact_successor(exact)
    assert li8.active_pins(exact)==commissioning.PINS
    assert_owner_compatible(exact,promotion.PATH,git('show',OLD+':'+promotion.PATH))
    previous={path:git('show',OLD+':'+path) for path in promotion.DIRECTORY_BEFORE}
    promotion._verify_directory_successor(exact,promotion.DIRECTORY_CHANGES,previous.__getitem__)


@pytest.fixture
def exact(tmp_path):
    for path in commissioning.PINS:
        target=tmp_path/path
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes(git('show',commissioning.APPROVED_HEAD+':'+path))
    return tmp_path


@pytest.mark.parametrize('path',commissioning.PINS)
def test_unknown_or_missing_companion_refuses_full_successor(exact,path):
    li8.assert_exact_successor(exact)
    target=exact/path
    target.write_bytes(target.read_bytes()+b'\n# Unreviewed')
    with pytest.raises(AssertionError,match='Unreviewed commissioning owner companion'):
        li8.assert_exact_successor(exact)
    target.unlink()
    with pytest.raises(AssertionError,match='Unreviewed commissioning owner file type/mode'):
        li8.assert_exact_successor(exact)


@pytest.mark.parametrize('path',commissioning.CHANGES)
def test_new_single_companion_cannot_fall_back_to_historical(tmp_path,path):
    for p in operational.PINS:
        target=tmp_path/p
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes(git('show',operational.APPROVED_HEAD+':'+p))
    target=tmp_path/path
    target.parent.mkdir(parents=True,exist_ok=True)
    target.write_bytes(git('show',commissioning.APPROVED_HEAD+':'+path))
    assert commissioning.present(tmp_path)
    with pytest.raises(AssertionError,match='Unreviewed commissioning owner'):
        li8.assert_exact_successor(tmp_path)


def test_symlink_executable_and_parent_alias_rejected(exact):
    target=exact/commissioning.SUBJECT
    original=target.read_bytes()
    target.chmod(0o755)
    with pytest.raises(AssertionError,match='file type/mode'):
        li8.assert_exact_successor(exact)
    target.unlink()
    alternate=exact/'alternate.py'
    alternate.write_bytes(original)
    target.symlink_to(alternate)
    with pytest.raises(AssertionError,match='file type/mode'):
        li8.assert_exact_successor(exact)
    target.unlink();target.write_bytes(original)
    parent=target.parent
    moved=exact/'moved'
    parent.rename(moved);parent.symlink_to(moved,target_is_directory=True)
    with pytest.raises(AssertionError,match='file type/mode'):
        li8.assert_exact_successor(exact)
