"""Exact native Commissioner assurance with every historical pin preserved."""
from hashlib import sha256
from pathlib import Path
import subprocess
import pytest
from tools.research import groe_twin_commissioner_evolution as tc
from tools.research import groe_certification_factory_evolution as certification
from tools.research import groe_on_demand_syntax_evolution as sx
from tools.research import groe_li8_owner_evolution as li8

ROOT=Path(__file__).resolve().parents[1]
def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT)

def test_exact_runtime_head_and_predecessor():
    assert git('rev-parse',tc.BASE+'^{tree}').decode().strip()==tc.BASE_TREE
    assert git('rev-parse',tc.CANDIDATE+'^{tree}').decode().strip()==tc.TREE
    headers=git('cat-file','-p',tc.CANDIDATE).split(b'\n\n',1)[0].splitlines()
    assert [p for p in headers if p.startswith(b'parent ')]==[b'parent '+tc.BASE.encode()]
    assert set(git('diff','--name-only',tc.BASE,tc.CANDIDATE).decode().splitlines())==set(tc.CHANGES)|{tc.REGRESSION,tc.DOC}
    for path,h in tc.PINS.items():
        data=certification.predecessor(path,(ROOT/path).read_bytes())
        assert sha256(data).hexdigest()==h
        assert data==git('show',tc.CANDIDATE+':'+path)
        if path in sx.PINS:
            assert tc.predecessor(path,data)==git('show',tc.BASE+':'+path)
            assert sha256(tc.predecessor(path,data)).hexdigest()==sx.PINS[path]
    from tools.research import groe_certification_factory_evolution as certification
    assert li8.active_pins(ROOT)==certification.PINS
    li8.assert_exact_successor(ROOT)

@pytest.fixture
def exact(tmp_path):
    for path in tc.PINS:
        p=tmp_path/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(certification.predecessor(path,(ROOT/path).read_bytes()))
    return tmp_path

@pytest.mark.parametrize('path',tc.PINS)
def test_tamper_or_missing_holds(exact,path):
    li8.assert_exact_successor(exact)
    p=exact/path;p.write_bytes(p.read_bytes()+b'\n# unreviewed')
    with pytest.raises(AssertionError,match='Unreviewed managed activation reviewer companion'):li8.assert_exact_successor(exact)
    p.unlink()
    with pytest.raises(AssertionError,match='Unreviewed managed activation reviewer file type/mode'):li8.assert_exact_successor(exact)

@pytest.mark.parametrize('path',tc.REVERSE_EDITS)
def test_mixed_predecessor_holds(exact,path):
    p=exact/path;p.write_bytes(tc.predecessor(path,p.read_bytes()))
    with pytest.raises(AssertionError,match='Unreviewed managed activation reviewer companion'):li8.assert_exact_successor(exact)
