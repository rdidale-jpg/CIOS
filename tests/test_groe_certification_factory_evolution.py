"""Exact reviewer and predecessor proof; no reduced historical gates."""
from hashlib import sha256
from pathlib import Path
import subprocess
import pytest
from tools.research import groe_certification_factory_evolution as cert
from tools.research import groe_li8_owner_evolution as li8
from tools.research import groe_twin_commissioner_evolution as old
ROOT=Path(__file__).resolve().parents[1]

def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT)

def test_exact_reviewed_runtime_tree_and_current_successor():
    assert git('rev-parse',cert.BASE+'^{tree}').decode().strip()==cert.BASE_TREE
    assert git('rev-parse',cert.REVIEWER+'^{tree}').decode().strip()==cert.REVIEWER_TREE
    headers=git('cat-file','-p',cert.REVIEWER).split(b'\n\n',1)[0].splitlines()
    assert [p for p in headers if p.startswith(b'parent ')]==[b'parent '+cert.BASE.encode()]
    assert set(git('diff','--name-only',cert.BASE,cert.REVIEWER).decode().splitlines())==set(cert.RUNTIME_PATHS)
    for path in cert.RUNTIME_PATHS:
        assert (ROOT/path).read_bytes()==git('show',cert.REVIEWER+':'+path)
    assert li8.active_pins(ROOT)==cert.PINS
    li8.assert_exact_successor(ROOT)
    for path,expected in cert.PREVIOUS_HASHES.items():
        prior=cert.predecessor(path,(ROOT/path).read_bytes())
        assert sha256(prior).hexdigest()==expected
        assert prior==git('show',cert.BASE+':'+path)

@pytest.fixture
def exact(tmp_path):
    for path in cert.PINS:
        p=tmp_path/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes((ROOT/path).read_bytes())
    return tmp_path

@pytest.mark.parametrize('path',cert.PINS)
def test_tamper_and_missing_fail(exact,path):
    li8.assert_exact_successor(exact)
    p=exact/path;p.write_bytes(p.read_bytes()+b'\n# tampered')
    with pytest.raises(AssertionError):li8.assert_exact_successor(exact)
    p.unlink()
    with pytest.raises(AssertionError):li8.assert_exact_successor(exact)

@pytest.mark.parametrize('path',cert.PREVIOUS_HASHES)
def test_mixed_predecessor_fails(exact,path):
    p=exact/path;p.write_bytes(cert.predecessor(path,p.read_bytes()))
    with pytest.raises(AssertionError):li8.assert_exact_successor(exact)
