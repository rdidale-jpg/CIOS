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
    from tools.research.groe_li5_owner_evolution import CURRENT_COMPANIONS, KEYLESS_DELIVERY_COMPANIONS, ATTESTATION, SOURCE_AUTHORITY
    previous=subprocess.check_output(['git','show','63edd9e9efbd774aec7d80e8d0930b3ee3d41e89:'+PATH],cwd=ROOT)
    assert hashlib.sha256(previous).hexdigest()==BEFORE
    for path in {PATH,*CURRENT_COMPANIONS,*KEYLESS_DELIVERY_COMPANIONS}:
        f=tmp_path/path; f.parent.mkdir(parents=True,exist_ok=True); f.write_bytes(subprocess.check_output(['git','show','32b1a385d4ff0006b000ab7bb22c35e9e203e0bf:'+path],cwd=ROOT))
    assert_owner_compatible(tmp_path,PATH,previous)
    # Exact LI-7 cannot be mixed with the older native pair or incomplete modules.
    predecessor_sha='e86fbf2859a70aacd4e883510f0c36b15d5a4292'
    native={path:subprocess.check_output(['git','show',predecessor_sha+':'+path],cwd=ROOT)
            for path in (CONTROL,DELIVERY)}
    for path,content in native.items():
        (tmp_path/path).write_bytes(content)
    with pytest.raises(AssertionError,match='Unreviewed LI-5 companion'):
        assert_owner_compatible(tmp_path,PATH,previous)
    (tmp_path/ATTESTATION).unlink()
    with pytest.raises(AssertionError,match='Unreviewed LI-5 companion'):
        assert_owner_compatible(tmp_path,PATH,previous)
    (tmp_path/SOURCE_AUTHORITY).unlink()
    assert_owner_compatible(tmp_path,PATH,previous)
    (tmp_path/DELIVERY).write_bytes(subprocess.check_output(['git','show',BASE+':'+DELIVERY],cwd=ROOT))
    with pytest.raises(AssertionError,match='Unreviewed LI-5 companion'):
        assert_owner_compatible(tmp_path,PATH,previous)
    (tmp_path/CONTROL).unlink()
    assert_owner_compatible(tmp_path,PATH,previous)
    (tmp_path/DELIVERY).write_bytes(native[DELIVERY])
    with pytest.raises(AssertionError,match='Unreviewed LI-5 companion'):
        assert_owner_compatible(tmp_path,PATH,previous)
