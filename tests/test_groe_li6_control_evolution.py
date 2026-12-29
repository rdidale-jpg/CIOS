from pathlib import Path
import subprocess
import hashlib
from tools.research.groe_li6_control_evolution import BASE,CUTS,predecessor
from tools.research.groe_li5_owner_evolution import CONTROL,DELIVERY,LI6_DELIVERY_COMPANIONS,NATIVE_DELIVERY_COMPANIONS,PATH,BEFORE
from tests.flora_f2_owner_contract import assert_owner_compatible
import pytest
ROOT=Path(__file__).resolve().parents[1]

@pytest.mark.parametrize('path',CUTS)
def test_exact_native_route_evolution(path):
    actual=(ROOT/path).read_bytes()
    old=subprocess.check_output(['git','show',BASE+':'+path],cwd=ROOT)
    assert predecessor(path,actual)==old
    modified=actual+b'\n# Unreviewed edit'
    assert predecessor(path,modified)==modified
    assert predecessor(path,old)==old

def test_prior_signed_delivery_and_new_control_cannot_mix(tmp_path):
    from tools.research.groe_li5_owner_evolution import CURRENT_COMPANIONS
    previous=subprocess.check_output(['git','show','63edd9e9efbd774aec7d80e8d0930b3ee3d41e89:'+PATH],cwd=ROOT)
    assert hashlib.sha256(previous).hexdigest()==BEFORE
    for path in {PATH,*CURRENT_COMPANIONS,*NATIVE_DELIVERY_COMPANIONS}:
        f=tmp_path/path; f.parent.mkdir(parents=True,exist_ok=True); f.write_bytes((ROOT/path).read_bytes())
    assert_owner_compatible(tmp_path,PATH,previous)
    (tmp_path/DELIVERY).write_bytes(subprocess.check_output(['git','show',BASE+':'+DELIVERY],cwd=ROOT))
    with pytest.raises(AssertionError,match='Unreviewed LI-5 companion'):
        assert_owner_compatible(tmp_path,PATH,previous)
    (tmp_path/CONTROL).unlink()
    assert_owner_compatible(tmp_path,PATH,previous)
    (tmp_path/DELIVERY).write_bytes((ROOT/DELIVERY).read_bytes())
    with pytest.raises(AssertionError,match='Unreviewed LI-5 companion'):
        assert_owner_compatible(tmp_path,PATH,previous)
