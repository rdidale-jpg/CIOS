"""Exact approved portfolio boundary; older protected cuts remain enforced."""
from hashlib import sha256
from pathlib import Path
import subprocess

import pytest

from tests.flora_f2_owner_contract import assert_owner_compatible
from tools.research import groe_li8_owner_evolution as li8
from tools.research import groe_li5_owner_evolution as promotion
from tools.research import groe_operational_owner_evolution as operational
from tools.research import groe_workload_handshake_evolution as handshake

ROOT = Path(__file__).resolve().parents[1]
OLD = '63edd9e9efbd774aec7d80e8d0930b3ee3d41e89'

def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT)

def test_historical_candidate_matches_exact_approved_runtime_and_preserves_historical_paths(exact):
    assert git('rev-parse', operational.APPROVED_HEAD+'^{tree}').decode().strip() == operational.APPROVED_TREE
    changes = git('diff','--name-only',operational.PREDECESSOR,operational.APPROVED_HEAD).decode().splitlines()
    assert {p for p in changes if p.startswith('cios/')} == set(operational.REVIEWED_RUNTIME)
    for path, expected in operational.PINS.items():
        reviewed = git('show', operational.APPROVED_HEAD+':'+path)
        assert sha256(reviewed).hexdigest() == expected
        assert (exact/path).read_bytes() == reviewed
    assert operational.present(exact)
    operational.assert_exact_successor(exact)
    assert_owner_compatible(exact,promotion.PATH,git('show',OLD+':'+promotion.PATH))
    prior = {path:git('show',OLD+':'+path) for path in promotion.DIRECTORY_BEFORE}
    promotion._verify_directory_successor(exact,promotion.DIRECTORY_CHANGES,prior.__getitem__)
    current=(exact/operational.APP_PATH).read_bytes()
    assert operational.native_predecessor(operational.APP_PATH,current) == git('show',operational.PREDECESSOR+':'+operational.APP_PATH)
    assert sha256(handshake.predecessor(operational.APP_PATH,current)).hexdigest() == handshake.PREDECESSOR
    assert handshake.predecessor(operational.APP_PATH,current+b'\n# unreviewed') == current+b'\n# unreviewed'

@pytest.fixture
def exact(tmp_path):
    for path in operational.PINS:
        target=tmp_path/path
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes(git('show',operational.APPROVED_HEAD+':'+path))
    return tmp_path

@pytest.mark.parametrize('path',operational.PINS)
def test_every_unreviewed_or_missing_companion_rejected(exact,path):
    operational.assert_exact_successor(exact)
    target=exact/path
    target.write_bytes(target.read_bytes()+b'\n# unreviewed')
    with pytest.raises(AssertionError,match='Unreviewed operational owner companion'):
        li8.assert_exact_successor(exact)
    target.unlink()
    with pytest.raises(AssertionError,match='Unreviewed operational owner file type/mode'):
        li8.assert_exact_successor(exact)

@pytest.mark.parametrize('path',tuple(p for p in operational.REVIEWED_RUNTIME if p!=operational.REGISTRATION))
def test_missing_marker_mixed_with_earlier_owner_is_denied(tmp_path,path):
    for p in li8.PINS:
        target=tmp_path/p
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes(git('show',li8.APPROVED_HEAD+':'+p))
    target=tmp_path/path
    target.parent.mkdir(parents=True,exist_ok=True)
    target.write_bytes(git('show',operational.APPROVED_HEAD+':'+path))
    assert operational.present(tmp_path)
    with pytest.raises(AssertionError,match='Unreviewed operational owner'):
        assert_owner_compatible(tmp_path,promotion.PATH,git('show',OLD+':'+promotion.PATH))

def test_symlink_executable_and_parent_alias_rejected(exact):
    target=exact/operational.REGISTRATION
    original=target.read_bytes()
    target.chmod(0o755)
    with pytest.raises(AssertionError,match='file type/mode'):
        operational.assert_exact_successor(exact)
    target.unlink()
    alt=exact/'alternate.py'
    alt.write_bytes(original)
    target.symlink_to(alt)
    with pytest.raises(AssertionError,match='file type/mode'):
        operational.assert_exact_successor(exact)
    target.unlink()
    target.write_bytes(original)
    directory=target.parent
    moved=exact/'moved'
    directory.rename(moved)
    directory.symlink_to(moved,target_is_directory=True)
    with pytest.raises(AssertionError,match='file type/mode'):
        operational.assert_exact_successor(exact)
