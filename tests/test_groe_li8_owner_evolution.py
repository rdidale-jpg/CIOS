"""The exact approved successor is additive to the historical assurance gates."""
from hashlib import sha256
from pathlib import Path
import subprocess

import pytest

from tests.flora_f2_owner_contract import assert_owner_compatible
from tools.research import groe_li2_owner_evolution as memory
from tools.research import groe_li5_owner_evolution as promotion
from tools.research import groe_li8_owner_evolution as li8

ROOT=Path(__file__).resolve().parents[1]
BASE='63edd9e9efbd774aec7d80e8d0930b3ee3d41e89'


def git(*args):
    return subprocess.check_output(['git',*args],cwd=ROOT)


def test_historical_exact_approved_candidate_and_predecessor(exact):
    # A reviewed commit, not a moving branch or regenerated baseline.
    assert git('rev-parse',li8.APPROVED_HEAD+'^{tree}').decode().strip()==li8.APPROVED_TREE
    for path,expected in li8.PINS.items():
        reviewed=git('show',li8.APPROVED_HEAD+':'+path)
        assert sha256(reviewed).hexdigest()==expected
        assert (exact/path).read_bytes()==reviewed
    li8.assert_exact_successor(exact)
    assert li8.memory_predecessor((exact/li8.MEMORY).read_bytes())==git('show',li8.PREDECESSOR+':'+li8.MEMORY)
    prior=git('show',BASE+':'+promotion.PATH)
    assert_owner_compatible(exact,promotion.PATH,prior)


@pytest.fixture
def exact(tmp_path):
    for path in li8.PINS:
        target=tmp_path/path;target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes(git('show',li8.APPROVED_HEAD+':'+path))
    return tmp_path


@pytest.mark.parametrize('path',li8.PINS)
def test_unknown_byte_or_missing_companion_rejected(exact,path):
    target=exact/path;original=target.read_bytes()
    li8.assert_exact_successor(exact)
    target.write_bytes(original+b'\n# Unreviewed change')
    with pytest.raises(AssertionError,match='Unreviewed LI-8 owner companion'):
        li8.assert_exact_successor(exact)
    target.unlink()
    with pytest.raises(AssertionError,match='Unreviewed LI-8 owner file type/mode'):
        li8.assert_exact_successor(exact)


@pytest.mark.parametrize('path',(
    li8.MEMORY,li8.AUTOMATIC,li8.FLORA+'blueprint_import/integration_handoff.py',
    li8.FLORA+'integration_delivery.py',li8.FLORA+'integration_control.py',
    li8.FLORA+'integration_policy_operator.py',li8.FLORA+'research_intelligence/integration_source_authority.py',
))
def test_replacing_new_companion_with_exact_old_version_is_not_a_valid_mix(exact,path):
    (exact/path).write_bytes(git('show',li8.PREDECESSOR+':'+path))
    with pytest.raises(AssertionError,match='Unreviewed LI-8 owner companion'):
        li8.assert_exact_successor(exact)
    assert li8.present(exact)
    previous=git('show',BASE+':'+promotion.PATH)
    with pytest.raises(AssertionError,match='Unreviewed LI-8 owner companion'):
        assert_owner_compatible(exact,promotion.PATH,previous)


def test_missing_marker_and_altered_memory_cannot_fall_back(exact):
    (exact/li8.FACTS).unlink()
    assert li8.present(exact)
    with pytest.raises(AssertionError,match='Unreviewed LI-8 owner file type/mode'):
        assert_owner_compatible(exact,promotion.PATH,git('show',BASE+':'+promotion.PATH))


def test_symlink_executable_and_parent_directory_alias_rejected(exact):
    target=exact/li8.FACTS
    content=target.read_bytes()
    target.chmod(0o755)
    with pytest.raises(AssertionError,match='file type/mode'):
        li8.assert_exact_successor(exact)
    target.unlink()
    alternate=exact/'alternate.py';alternate.write_bytes(content)
    target.symlink_to(alternate)
    with pytest.raises(AssertionError,match='file type/mode'):
        li8.assert_exact_successor(exact)
    target.unlink();target.write_bytes(content)
    folder=target.parent
    moved=exact/'moved'
    folder.rename(moved)
    folder.symlink_to(moved,target_is_directory=True)
    with pytest.raises(AssertionError,match='file type/mode'):
        li8.assert_exact_successor(exact)


def test_historical_directory_contract_accepts_only_complete_approved_successor(exact):
    previous={path:git('show',BASE+':'+path) for path in promotion.DIRECTORY_BEFORE}
    promotion._verify_directory_successor(exact,promotion.DIRECTORY_CHANGES,previous.__getitem__)
    (exact/li8.FACTS).unlink()
    with pytest.raises(AssertionError,match='Unreviewed LI-8 owner file type/mode'):
        promotion._verify_directory_successor(exact,promotion.DIRECTORY_CHANGES,previous.__getitem__)


@pytest.mark.parametrize('path',(
    li8.MEMORY,li8.AUTOMATIC,li8.FLORA+'blueprint_import/integration_handoff.py',
    li8.FLORA+'integration_delivery.py',li8.FLORA+'integration_control.py',
    li8.FLORA+'integration_policy_operator.py',li8.FLORA+'research_intelligence/integration_source_authority.py',
))
def test_single_new_companion_cannot_be_mixed_into_li7_without_marker(exact,path):
    for old in li8.PINS:
        target=exact/old
        if old==li8.FACTS: target.unlink()
        elif old!=path: target.write_bytes(git('show',li8.PREDECESSOR+':'+old))
    assert li8.present(exact)
    with pytest.raises(AssertionError,match='Unreviewed LI-8 owner'):
        assert_owner_compatible(exact,promotion.PATH,git('show',BASE+':'+promotion.PATH))
