"""Run immutable historical audit programs with a current, reviewed evidence input."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import shutil

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from tools.research.historical_browser_review import CEO, GOLD, LIVING, GOLD_BEFORE, compare_layout

ECONOMICS = '088275e75365f1f251537d21e2601f10aa8e861a'
PROGRAMS = {
    'gold-inventory': (GOLD, 'docs/flora-runtime/lloyds-gold-standard/audit.py', '--check'),
    'gold-validation': (GOLD, 'docs/flora-runtime/lloyds-gold-standard/validate.py'),
    'ceo-validation': (CEO, 'docs/product/flora-experience/lloyds-ceo/validate.py'),
    'economics': (ECONOMICS, 'tools/research/enterprise_economics_quality.py'),
}


def financial_audit(source, scratch, program):
    """Give the old adapter the same separately pinned release as the current one.

    Reproduce original denial first. The old code, git index, corpus and
    history checker stay in place. Only the input snapshot is disposable.
    """
    from cios.applications.flora.financial_intelligence import candidate_analytics as financial
    from cios.applications.flora.research_intelligence import historical_review

    folder = Path('enterprise-knowledge/banking/research-model/source-snapshots')
    release = ROOT / folder / financial.SOURCE_FILE
    assert not release.is_symlink()
    package = json.loads(release.read_bytes())
    assert financial.stable_hash(package) == financial.SOURCE_PIN
    assert package['revalidation'] == json.loads(historical_review.REVIEW.read_bytes())['financial']
    shutil.copytree(source / 'enterprise-knowledge', scratch / 'enterprise-knowledge')
    shutil.copyfile(release, scratch / folder / release.name)
    # Use a clean process so the archived module imports, functions and all
    # historical comparisons are those of the pinned Economics checkout.
    script = """
import json, runpy, sys
from pathlib import Path
from cios.applications.flora.financial_intelligence import candidate_analytics as adapter
from cios.applications.flora.research_intelligence import model
root, file, pin, program = sys.argv[1:]
assert model.REPO == Path.cwd()
try:
    adapter._current_inputs('boe-household-deposit-stocks')
except PermissionError as error:
    assert str(error) == 'Source unavailable'
else:
    raise AssertionError('Expected the archived F1 release to have expired')
folder=Path('enterprise-knowledge/banking/research-model/source-snapshots')
prior=json.loads((model.REPO/folder/adapter.SOURCE_FILE).read_bytes())
current=json.loads((Path(root)/folder/file).read_bytes())
review=current['revalidation']
assert adapter.stable_hash(prior) == adapter.SOURCE_PIN == review['dependency']
assert prior['review_until'] == review['previous_until']
assert current == dict(prior,revalidation=review,review_until=review['through'])
assert adapter.stable_hash(current) == pin
model.REPO=Path(root)
adapter.SOURCE_FILE, adapter.SOURCE_PIN = file, pin
print('Archived F1 denial verified. Economics input:',file,pin,file=sys.stderr)
sys.argv=[program]
runpy.run_path(program,run_name='__main__')
"""
    subprocess.run(
        [sys.executable, '-B', '-c', script, str(scratch), release.name, financial.SOURCE_PIN, program],
        cwd=source,
        env=dict(os.environ, PYTHONPATH=str(source)),
        check=True,
    )


BROWSERS = {
    'living': (LIVING, 'docs/flora-runtime/living-enterprise-preview/browser.py'),
    'gold': (GOLD_BEFORE, 'docs/flora-runtime/lloyds-gold-standard/browser.py'),
    'ceo': (GOLD, 'docs/product/flora-experience/lloyds-ceo/browser.py'),
}


def browser_before(action, output):
    # Use the same verified evidence window on both sides of the exact
    # text and HTML comparisons. Keep the original comparison script intact.
    revision, program = BROWSERS[action]
    source = Path.cwd()
    output.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        copy = compare_layout(source, Path(tmp), output, revision)
        # Start in the actual archived checkout for Git provenance, loading
        # its temporary re-reviewed owner before the browser imports Flora.
        script = """
import sys,runpy
from pathlib import Path
sys.path.insert(0,sys.argv[1])
from cios.applications.flora import leadership_agenda
assert Path(leadership_agenda.__file__).is_relative_to(Path(sys.argv[1]))
sys.argv=sys.argv[2:]
runpy.run_path(sys.argv[0],run_name='__main__')
"""
        args = ['before', str(output)] if action == 'ceo' else [str(output), 'before']
        subprocess.run(
            [sys.executable, '-B', '-c', script, str(copy), str(ROOT / program), *args],
            cwd=source,
            env=dict(os.environ, PYTHONPATH=str(copy)),
            check=True,
        )


def main(action):
    if action in BROWSERS:
        return browser_before(action, Path(sys.argv[2]).resolve())
    revision, *command = PROGRAMS[action]
    source = Path.cwd()
    assert subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip() == revision
    assert not subprocess.check_output(['git', 'status', '--porcelain'])
    with tempfile.TemporaryDirectory() as tmp:
        scratch = Path(tmp)
        if revision == ECONOMICS:
            financial_audit(source, scratch, command[0])
        else:
            copy = compare_layout(source, scratch, scratch, revision)
            assert (copy / command[0]).read_bytes() == (source / command[0]).read_bytes()
            # The immutable screenshot hashes and rollback describe the original
            # checkout. The inventory is independently recomputed by the
            # re-reviewed owner and must equal the historical JSON exactly.
            program = """
import runpy,sys
from pathlib import Path
from cios.applications.flora import leadership_agenda
assert Path(leadership_agenda.__file__).is_relative_to(Path.cwd())
sys.argv = sys.argv[1:]
runpy.run_path(sys.argv[0],run_name='__main__')
"""
            subprocess.run(
                [sys.executable, '-B', '-c', program, str(source / command[0]), *command[1:]],
                cwd=copy,
                env=dict(os.environ, PYTHONPATH=str(copy)),
                check=True,
            )
    assert not subprocess.check_output(['git', 'status', '--porcelain'])


if __name__ == '__main__':
    main(sys.argv[1])
