"""Exact syntax-only repair; prior gate and event contract remain intact."""
from hashlib import sha256
from pathlib import Path
import subprocess
import pytest
from tools.research import groe_on_demand_syntax_evolution as sx
from tools.research import groe_on_demand_owner_evolution as od
from tools.research import groe_li8_owner_evolution as li8
from tools.research import groe_twin_commissioner_evolution as tc
ROOT=Path(__file__).resolve().parents[1]
def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT)
def parents(sha):return [line[7:].decode() for line in git('cat-file','-p',sha).split(b'\n\n',1)[0].splitlines() if line.startswith(b'parent ')]

def test_exact_syntax_repair_history():
    for sha,tree in ((sx.BASE,sx.BASE_TREE),(sx.REVIEWER,sx.REVIEWER_TREE),(sx.CANDIDATE,sx.TREE)):
        assert git('rev-parse',sha+'^{tree}').decode().strip()==tree
    assert parents(sx.REVIEWER)==[sx.BASE]
    assert parents(sx.CANDIDATE)==[sx.REVIEWER]
    assert set(git('diff','--name-only',sx.BASE,sx.CANDIDATE).decode().splitlines())==set(sx.CHANGES)|{sx.NEW_MARKER}
    for path,h in sx.PINS.items():
        raw=tc.predecessor(path,(ROOT/path).read_bytes())
        assert sha256(raw).hexdigest()==h
        assert raw==git('show',sx.CANDIDATE+':'+path)
        assert sx.predecessor(path,raw)==git('show',sx.BASE+':'+path)
        assert sha256(sx.predecessor(path,raw)).hexdigest()==od.PINS[path]
    from tools.research import groe_certification_factory_evolution as certification
    assert li8.active_pins(ROOT)==certification.PINS
    li8.assert_exact_successor(ROOT)

@pytest.fixture
def exact(tmp_path):
    for path in sx.PINS:
        target=tmp_path/path;target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes(tc.predecessor(path,(ROOT/path).read_bytes()))
    return tmp_path

@pytest.mark.parametrize('path',sx.PINS)
def test_tamper_or_missing_held(exact,path):
    li8.assert_exact_successor(exact)
    target=exact/path; target.write_bytes(target.read_bytes()+b'\n# unreviewed')
    with pytest.raises(AssertionError,match='Unreviewed managed activation reviewer companion'):
        li8.assert_exact_successor(exact)
    target.unlink()
    with pytest.raises(AssertionError,match='Unreviewed managed activation reviewer file type/mode'):
        li8.assert_exact_successor(exact)

@pytest.mark.parametrize('path',sx.CHANGES)
def test_mixed_old_syntax_holds(exact,path):
    target=exact/path;target.write_bytes(sx.predecessor(path,target.read_bytes()))
    with pytest.raises(AssertionError,match='Unreviewed managed activation reviewer companion'):
        li8.assert_exact_successor(exact)

def test_only_yaml_scalar_form_and_immutable_ref_change():
    import yaml
    for path,job in (('.github/workflows/groe-li7-dispatch.yml','on-demand-portfolio'),
                     ('.github/workflows/groe-li7-review.yml','review')):
        raw=tc.predecessor(path,(ROOT/path).read_bytes())
        before=sx.predecessor(path,raw)
        condition=next(line.strip()[4:].decode() for line in before.splitlines()
                       if b'if: ' in line and b'Groe operator request: ' in line)
        parsed=yaml.load(raw,Loader=yaml.BaseLoader)
        assert parsed['jobs'][job]['if']==condition
        expected=before.replace(b'if: '+condition.encode()+b'\n',
                   b'if: >-\n      '+condition.encode()+b'\n')
        if job=='on-demand-portfolio':
            expected=expected.replace(od.REVIEWER.encode(),sx.REVIEWER.encode())
        assert raw==expected
