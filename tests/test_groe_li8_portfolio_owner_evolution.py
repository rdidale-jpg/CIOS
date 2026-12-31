"""Preserve the immutable previous owners, accept only the exact reviewed successor."""
from hashlib import sha256
from pathlib import Path
import subprocess
import pytest
from tests.flora_f2_owner_contract import assert_owner_compatible
from tools.research import groe_portfolio_owner_evolution as current
from tools.research import groe_commissioning_owner_evolution as previous
from tools.research import groe_li8_owner_evolution as li8
from tools.research import groe_li5_owner_evolution as promotion
from tools.research import groe_workload_handshake_evolution as handshake

ROOT=Path(__file__).resolve().parents[1]
OLD='63edd9e9efbd774aec7d80e8d0930b3ee3d41e89'

def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT)


def test_actual_candidate_is_exact_reviewed_cut_and_preserved_owners(exact):
    assert git('rev-parse',current.APPROVED_HEAD+'^{tree}').decode().strip()==current.APPROVED_TREE
    # The commercial workflow intentionally fetches exact immutable commits at
    # depth one. A shallow boundary hides ancestry from rev-parse HEAD^ even
    # when the exact parent object is fetched separately. Authenticate the
    # immutable commit's raw parent header (exactly one), not shallow traversal.
    headers=git('cat-file','-p',current.APPROVED_HEAD).split(b'\n\n',1)[0].splitlines()
    assert [line for line in headers if line.startswith(b'parent ')]==[b'parent '+current.PREDECESSOR.encode()]
    assert git('rev-parse',current.PREDECESSOR+'^{commit}').decode().strip()==current.PREDECESSOR
    changed=set(git('diff','--name-only',current.PREDECESSOR,current.APPROVED_HEAD,'--','cios','tools/research','.github/workflows').decode().splitlines())
    assert changed==set(current.RUNTIME)
    for path,expected in current.PINS.items():
        reviewed=git('show',current.APPROVED_HEAD+':'+path)
        if path==current.DISPATCH:
            assert sha256(reviewed).hexdigest()==previous.PINS[path]
            assert reviewed.count(previous.REVIEWER.encode())==2
            reviewed=reviewed.replace(previous.REVIEWER.encode(),current.REVIEWER.encode())
        assert sha256(reviewed).hexdigest()==expected
        assert (exact/path).read_bytes()==reviewed
    assert current.present(exact) and li8.active_pins(exact)==current.PINS
    li8.assert_exact_successor(exact)
    assert_owner_compatible(exact,promotion.PATH,git('show',OLD+':'+promotion.PATH))
    prior={p:git('show',OLD+':'+p) for p in promotion.DIRECTORY_BEFORE}
    promotion._verify_directory_successor(exact,promotion.DIRECTORY_CHANGES,prior.__getitem__)
    app=(exact/current.APP_PATH).read_bytes()
    assert current.native_predecessor(current.APP_PATH,app)==git('show',current.PREDECESSOR+':'+current.APP_PATH)
    assert sha256(handshake.predecessor(current.APP_PATH,app)).hexdigest()==handshake.PREDECESSOR
    altered=app+b'\n# not reviewed'
    assert handshake.predecessor(current.APP_PATH,altered)==altered


@pytest.fixture
def exact(tmp_path):
    for path in current.PINS:
        target=tmp_path/path; target.parent.mkdir(parents=True,exist_ok=True)
        reviewed=git('show',current.APPROVED_HEAD+':'+path)
        if path==current.DISPATCH:
            reviewed=reviewed.replace(previous.REVIEWER.encode(),current.REVIEWER.encode())
        target.write_bytes(reviewed)
    return tmp_path


@pytest.mark.parametrize('path',current.PINS)
def test_unknown_or_missing_companion_holds(exact,path):
    li8.assert_exact_successor(exact)
    target=exact/path; target.write_bytes(target.read_bytes()+b'\n# unreviewed')
    with pytest.raises(AssertionError,match='Unreviewed portfolio readiness companion'):
        li8.assert_exact_successor(exact)
    target.unlink()
    with pytest.raises(AssertionError,match='Unreviewed portfolio readiness file type/mode'):
        li8.assert_exact_successor(exact)


@pytest.mark.parametrize('path',current.CHANGES)
def test_mixed_new_owner_with_previous_cut_holds(tmp_path,path):
    for p in previous.PINS:
        target=tmp_path/p;target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes(git('show',previous.APPROVED_HEAD+':'+p))
    target=tmp_path/path;target.parent.mkdir(parents=True,exist_ok=True)
    raw=git('show',current.APPROVED_HEAD+':'+path)
    if path==current.DISPATCH:
        raw=raw.replace(previous.REVIEWER.encode(),current.REVIEWER.encode())
    target.write_bytes(raw)
    assert current.present(tmp_path)
    with pytest.raises(AssertionError,match='Unreviewed portfolio readiness'):
        li8.assert_exact_successor(tmp_path)


def test_symlink_executable_and_parent_alias_hold(exact):
    target=exact/current.NEW_MARKERS[0];raw=target.read_bytes()
    target.chmod(0o755)
    with pytest.raises(AssertionError,match='file type/mode'):li8.assert_exact_successor(exact)
    target.unlink();alternative=exact/'alt.py';alternative.write_bytes(raw);target.symlink_to(alternative)
    with pytest.raises(AssertionError,match='file type/mode'):li8.assert_exact_successor(exact)
    target.unlink();target.write_bytes(raw)
    parent=target.parent; moved=parent.with_name('moved');parent.rename(moved);parent.symlink_to(moved,target_is_directory=True)
    with pytest.raises(AssertionError,match='file type/mode'):li8.assert_exact_successor(exact)
