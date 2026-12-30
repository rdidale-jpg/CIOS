from hashlib import sha256
from pathlib import Path
import subprocess
import pytest
from tests.flora_f2_owner_contract import assert_owner_compatible
from tools.research.groe_li5_owner_evolution import PATH,BEFORE,AFTER,COMPANIONS,CURRENT_COMPANIONS,LI6_DELIVERY_COMPANIONS,KEYLESS_DELIVERY_COMPANIONS

ROOT=Path(__file__).resolve().parents[1]
BASE='63edd9e9efbd774aec7d80e8d0930b3ee3d41e89'
LI7_CUT='32b1a385d4ff0006b000ab7bb22c35e9e203e0bf'

def historical_li7(path):
    # Exact historical evidence, not an evolving baseline.
    return subprocess.check_output(['git','show',LI7_CUT+':'+path],cwd=ROOT)


def test_exact_only_owner_evolution(tmp_path):
    previous=subprocess.check_output(['git','show',BASE+':'+PATH],cwd=ROOT)
    assert sha256(previous).hexdigest()==BEFORE
    for path,expected in {PATH:AFTER,**CURRENT_COMPANIONS,**KEYLESS_DELIVERY_COMPANIONS}.items():
        content=historical_li7(path)
        assert sha256(content).hexdigest()==expected
        target=tmp_path/path;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(content)
    assert_owner_compatible(tmp_path,PATH,previous)
    with pytest.raises(AssertionError,match='historical Blueprint'):
        assert_owner_compatible(tmp_path,PATH,previous+b'\n# unreviewed')
    target=tmp_path/PATH;original=target.read_bytes();target.write_bytes(original+b'\n# unreviewed')
    with pytest.raises(AssertionError,match='Blueprint promotion successor'):
        assert_owner_compatible(tmp_path,PATH,previous)
    target.write_bytes(original)
    for path in {**CURRENT_COMPANIONS,**KEYLESS_DELIVERY_COMPANIONS}:
        target=tmp_path/path;prior=target.read_bytes();target.write_bytes(prior+b'\n# unreviewed')
        with pytest.raises(AssertionError,match='Unreviewed LI-5 companion'):
            assert_owner_compatible(tmp_path,PATH,previous)
        target.write_bytes(prior)


from tools.research.groe_li5_owner_evolution import (
    DIRECTORY_BEFORE,DIRECTORY_AFTER,DIRECTORY_CHANGES,HANDOFF,HISTORICAL_SCOPES,
    _verify_directory_successor,_protected_changes,assert_protected_paths_compatible,
)


@pytest.fixture
def directory_proof(tmp_path):
    previous={path:subprocess.check_output(['git','show',BASE+':'+path],cwd=ROOT) for path in DIRECTORY_BEFORE}
    for path in {*DIRECTORY_AFTER,*KEYLESS_DELIVERY_COMPANIONS}:
        target=tmp_path/path
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes(historical_li7(path))
    return tmp_path,previous


def test_directory_successor_exact(directory_proof):
    root,previous=directory_proof
    _verify_directory_successor(root,DIRECTORY_CHANGES,previous.__getitem__)


@pytest.mark.parametrize('path',DIRECTORY_BEFORE)
def test_directory_rejects_altered_predecessor(directory_proof,path):
    root,previous=directory_proof
    previous[path]+=b'\n# altered'
    with pytest.raises(AssertionError,match='Unreviewed historical directory owner'):
        _verify_directory_successor(root,DIRECTORY_CHANGES,previous.__getitem__)


@pytest.mark.parametrize('path',DIRECTORY_AFTER)
def test_directory_rejects_altered_successor(directory_proof,path):
    root,previous=directory_proof
    target=root/path
    target.write_bytes(target.read_bytes()+b'\n# altered')
    with pytest.raises(AssertionError,match='Unreviewed LI-5 directory successor'):
        _verify_directory_successor(root,DIRECTORY_CHANGES,previous.__getitem__)


@pytest.mark.parametrize('mutation',('partial','added','unrelated','deleted','mode','type'))
def test_directory_rejects_unreviewed_change_sets(directory_proof,mutation):
    root,previous=directory_proof
    changes=dict(DIRECTORY_CHANGES)
    if mutation=='partial':del changes[HANDOFF]
    elif mutation=='added':changes[HANDOFF+'.extra']=('000000','100644','A')
    elif mutation=='unrelated':changes['tools/ci/flora_ci.py']=('100644','100644','M')
    elif mutation=='deleted':changes[PATH]=('100644','000000','D')
    elif mutation=='mode':changes[PATH]=('100644','100755','M')
    elif mutation=='type':changes[PATH]=('100644','120000','T')
    with pytest.raises(AssertionError,match='Unexpected protected directory change set'):
        _verify_directory_successor(root,changes,previous.__getitem__)


def test_directory_rejects_actual_executable_and_symlink(directory_proof):
    root,previous=directory_proof
    target=root/HANDOFF
    target.chmod(0o755)
    with pytest.raises(AssertionError,match='file type/mode'):
        _verify_directory_successor(root,DIRECTORY_CHANGES,previous.__getitem__)
    target.chmod(0o644)
    original=root/'other.py'
    original.write_bytes(target.read_bytes())
    target.unlink()
    target.symlink_to(original)
    with pytest.raises(AssertionError,match='file type/mode'):
        _verify_directory_successor(root,DIRECTORY_CHANGES,previous.__getitem__)


def test_directory_rejects_unknown_cut_or_scope():
    base,paths=next(iter(HISTORICAL_SCOPES.items()))
    with pytest.raises(AssertionError,match='Unknown historical protected cut'):
        assert_protected_paths_compatible(ROOT,'0'*40,paths)
    with pytest.raises(AssertionError,match='Changed historical protected scope'):
        assert_protected_paths_compatible(ROOT,base,paths-{'architecture/decisions'})


def test_directory_raw_records_preserve_mode_and_status():
    raw=b':100644 100755 abc def M\0path with spaces\0:000000 100644 000 abc A\0new\0'
    assert _protected_changes(raw)=={
        'path with spaces':('100644','100755','M'),'new':('000000','100644','A'),
    }
    assert _protected_changes(b'')=={}
    with pytest.raises(AssertionError,match='Duplicate'):
        _protected_changes(raw+raw)


def test_unchanged_historical_li5_and_mixed_rejected(directory_proof):
    from tools.research.groe_li5_owner_evolution import AUTOMATIC, DELIVERY
    root,previous=directory_proof
    before='28984894914c89dbdaa54def3035f57546093b80'
    from tools.research.groe_li5_owner_evolution import ATTESTATION, SOURCE_AUTHORITY
    for path in (ATTESTATION,SOURCE_AUTHORITY):
        (root/path).unlink()
    for path in (AUTOMATIC,HANDOFF):
        (root/path).write_bytes(subprocess.check_output(['git','show',before+':'+path],cwd=ROOT))
        assert sha256((root/path).read_bytes()).hexdigest()==DIRECTORY_AFTER[path]
    _verify_directory_successor(root,DIRECTORY_CHANGES,previous.__getitem__)
    (root/HANDOFF).write_bytes(historical_li7(HANDOFF))
    with pytest.raises(AssertionError,match='Unreviewed LI-5 directory successor'):
        _verify_directory_successor(root,DIRECTORY_CHANGES,previous.__getitem__)
    (root/AUTOMATIC).write_bytes(historical_li7(AUTOMATIC))
    (root/DELIVERY).write_bytes(b'changed')
    with pytest.raises(AssertionError,match='Unreviewed LI-5 companion'):
        _verify_directory_successor(root,DIRECTORY_CHANGES,previous.__getitem__)


def test_li6_changes_only_approved_adapter_functions():
    import ast
    from tools.research.groe_li5_owner_evolution import AUTOMATIC, DELIVERY
    previous='28984894914c89dbdaa54def3035f57546093b80'
    permitted={AUTOMATIC:{'_resolve_existing_source_admission'},HANDOFF:{
        'ReviewedCandidateArchive','_resolve_existing_reviewed_handoff','_resolve','stage_reviewed_group','run_reviewed_group'}}
    for path,names in permitted.items():
        a=ast.parse(subprocess.check_output(['git','show',previous+':'+path],cwd=ROOT))
        b=ast.parse(historical_li7(path))
        filtered=lambda tree:[ast.dump(n,include_attributes=False) for n in tree.body
                              if not (isinstance(n,ast.Expr) and isinstance(n.value,ast.Constant) and isinstance(n.value.value,str)) and getattr(n,'name',None) not in names]
        assert filtered(a)==filtered(b)
