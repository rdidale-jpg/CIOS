"""Exact on-demand candidate and prior receipt remain independently pinned."""
from hashlib import sha256
from pathlib import Path
import subprocess
import pytest
from tools.research import groe_on_demand_owner_evolution as od
from tools.research import groe_on_demand_syntax_evolution as syntax
from tools.research import groe_inventory_receipt_evolution as inventory
from tools.research import groe_li8_owner_evolution as li8
ROOT=Path(__file__).resolve().parents[1]
def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT)
def parents(sha):
    return [line[7:].decode() for line in git('cat-file','-p',sha).split(b'\n\n',1)[0].splitlines() if line.startswith(b'parent ')]

def test_exact_runtime_reviewer_and_base_history():
    for sha,tree in ((od.BASE,od.BASE_TREE),(od.REVIEWER,od.REVIEWER_TREE),(od.CANDIDATE,od.TREE)):
        assert git('rev-parse',sha+'^{tree}').decode().strip()==tree
    assert parents(od.REVIEWER)==[od.BASE]
    assert parents(od.CANDIDATE)==[od.REVIEWER]
    assert set(git('diff','--name-only',od.BASE,od.CANDIDATE).decode().splitlines())==set(od.CHANGES)|{od.NEW_MARKER,od.DOC}
    for path,h in od.PINS.items():
        raw=syntax.predecessor(path,(ROOT/path).read_bytes())
        assert sha256(raw).hexdigest()==h
        assert raw==git('show',od.CANDIDATE+':'+path)
        assert sha256(git('show',od.BASE+':'+path)).hexdigest()==inventory.PINS[path]
        assert od.predecessor(path,raw)==git('show',od.BASE+':'+path)
    from tools.research import groe_twin_commissioner_evolution as tc
    from tools.research import groe_certification_factory_evolution as certification
    assert li8.active_pins(ROOT)==certification.PINS
    li8.assert_exact_successor(ROOT)

@pytest.fixture
def exact(tmp_path):
    for path in od.PINS:
        target=tmp_path/path;target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes(syntax.predecessor(path,(ROOT/path).read_bytes()))
    return tmp_path

@pytest.mark.parametrize('path',od.PINS)
def test_tampered_missing_companion_holds(exact,path):
    li8.assert_exact_successor(exact)
    target=exact/path;target.write_bytes(target.read_bytes()+b'\n# unreviewed')
    with pytest.raises(AssertionError,match='Unreviewed managed activation reviewer companion'):
        li8.assert_exact_successor(exact)
    target.unlink()
    with pytest.raises(AssertionError,match='Unreviewed managed activation reviewer file type/mode'):
        li8.assert_exact_successor(exact)

@pytest.mark.parametrize('path',od.CHANGES)
def test_mixed_predecessor_holds(exact,path):
    target=exact/path;target.write_bytes(od.predecessor(path,target.read_bytes()))
    with pytest.raises(AssertionError,match='Unreviewed managed activation reviewer companion'):
        li8.assert_exact_successor(exact)
