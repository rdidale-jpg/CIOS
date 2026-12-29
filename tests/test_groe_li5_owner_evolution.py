from hashlib import sha256
from pathlib import Path
import subprocess
import pytest
from tests.flora_f2_owner_contract import assert_owner_compatible
from tools.research.groe_li5_owner_evolution import PATH,BEFORE,AFTER,COMPANIONS

ROOT=Path(__file__).resolve().parents[1]
BASE='63edd9e9efbd774aec7d80e8d0930b3ee3d41e89'

def test_exact_only_owner_evolution(tmp_path):
    previous=subprocess.check_output(['git','show',BASE+':'+PATH],cwd=ROOT)
    assert sha256(previous).hexdigest()==BEFORE
    for path,expected in {PATH:AFTER,**COMPANIONS}.items():
        content=(ROOT/path).read_bytes()
        assert sha256(content).hexdigest()==expected
        target=tmp_path/path;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(content)
    assert_owner_compatible(tmp_path,PATH,previous)
    with pytest.raises(AssertionError,match='historical Blueprint'):
        assert_owner_compatible(tmp_path,PATH,previous+b'\n# unreviewed')
    target=tmp_path/PATH;original=target.read_bytes();target.write_bytes(original+b'\n# unreviewed')
    with pytest.raises(AssertionError,match='Blueprint promotion successor'):
        assert_owner_compatible(tmp_path,PATH,previous)
    target.write_bytes(original)
    for path in COMPANIONS:
        target=tmp_path/path;prior=target.read_bytes();target.write_bytes(prior+b'\n# unreviewed')
        with pytest.raises(AssertionError,match='Unreviewed LI-5 companion'):
            assert_owner_compatible(tmp_path,PATH,previous)
        target.write_bytes(prior)
