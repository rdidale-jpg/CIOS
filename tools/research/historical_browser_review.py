"""Compare historical layouts under the same Source decision as the candidate.

The archived app must deny expired evidence. Test that first, then backport
only the bounded review guard to a disposable copy for the positive comparison.
Never modify the baseline worktree, input evidence, browser assertions or clock.
"""

from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile

from cios.applications.flora import leadership_agenda
from cios.applications.flora.research_intelligence import historical_review
from tools.research.eei2b_compatibility import financial_review_delta

F3 = '45f7e32676769a5829d8a9399c0b8c4f3ddb7b0b'
BIE3 = 'c295e056cbae0f1adebc1070eb272d79b650a45f'
LIVING = '97d316c640c96d99c2301819f8aac00b3b9c1398'
GOLD_BEFORE = 'eaca26f2b31c3c9227bb797d60f7d3492a8313d1'
GOLD = '1c13e6962516dbb071b2133f2c1a3de87647e2ac'
CEO = 'cc8d93fe7183fdd86fd4c4e81907a2a0764227a5'
FLORA = Path('cios/applications/flora')


def compare_layout(source, scratch, output, revision):
    if revision not in {F3, BIE3, GOLD, CEO, LIVING, GOLD_BEFORE}:
        raise ValueError('Unknown comparison')
    assert subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=source, text=True).strip() == revision
    root = scratch / 'reviewed-layout'
    with (scratch / 'layout.tar').open('w+b') as archive:
        subprocess.run(['git', 'archive', revision], cwd=source, stdout=archive, check=True)
        archive.seek(0)
        with tarfile.open(fileobj=archive) as files:
            files.extractall(root, filter='data')

    def check(program):
        subprocess.run(
            [sys.executable, '-B', '-c', program],
            cwd=root,
            env=dict(os.environ, PYTHONPATH=str(root)),
            check=True,
        )

    if revision == F3:
        path = root / FLORA / 'financial_intelligence/candidate_analytics.py'
        probe = """from cios.applications.flora.financial_intelligence.candidate_analytics import _current_inputs
def load():
    return _current_inputs('boe-household-deposit-stocks')
"""
        check(
            probe
            + """
try:
    load()
except PermissionError as error:
    assert str(error) == 'Source unavailable'
else:
    raise AssertionError('Archived review should have expired')
"""
        )
        before = path.read_bytes()
        after = financial_review_delta(before)
        from cios.applications.flora.financial_intelligence import candidate_analytics as financial

        release = Path('enterprise-knowledge/banking/research-model/source-snapshots') / financial.SOURCE_FILE
        shutil.copyfile(Path(__file__).resolve().parents[2] / release, root / release)
        positive = (
            probe + "assert [str(m.value.amount) for m in load().measurements] == ['1884726','1886281']"
        )
    else:
        path = root / FLORA / 'leadership_agenda.py'
        probe = 'from cios.applications.flora.leadership_agenda import agenda\n'
        check(probe + "assert not agenda('banking')")
        # The historical pilot used a strict subset of the same pinned sources,
        # claims and releases. Do not admit any other revision or policy.
        pins = json.loads((root / FLORA / 'visual_stream_assets/agenda-dependencies.json').read_bytes())
        current = leadership_agenda._pins()
        assert pins.keys() == current.keys()
        for key, value in pins.items():
            if isinstance(value, dict):
                assert value.items() <= current[key].items()
            else:
                assert value == current[key]
        before = path.read_bytes()
        original = '    if scope not in KEYS or not date.fromisoformat(CUTOFF)<=date.today()<=date.fromisoformat(REVIEW_UNTIL):return ()'
        guard = f"""    from .research_intelligence.historical_review import reviewed
    if scope not in KEYS or date.today() < date.fromisoformat(CUTOFF): return ()
    if fingerprint(_pins()) != '{leadership_agenda.fingerprint(pins)}': return ()
    if not reviewed('agenda', '{leadership_agenda.fingerprint(current)}', REVIEW_UNTIL, date.today()): return ()"""
        assert before.count(original.encode()) == 1
        after = before.replace(original.encode(), guard.encode())
        positive = probe + "assert 'service-landscape' in [row.key for row in agenda('banking')]"
        if revision in {GOLD, CEO, LIVING, GOLD_BEFORE}:
            assert current == pins
            positive = (
                probe + "assert {'service-recovery','funding-base'} <= {row.key for row in agenda('lloyds')}"
            )
    assert before != after
    path.write_bytes(after)
    target = root / FLORA / 'research_intelligence'
    shutil.copyfile(historical_review.__file__, target / 'historical_review.py')
    shutil.copyfile(historical_review.REVIEW, target / 'historical_review.json')
    check(positive)
    result = dict(
        archive=revision,
        expired_archive_denied=True,
        comparison='historical layout with bounded Source re-review',
        review=historical_review.PIN,
        original_owner=sha256(before).hexdigest(),
        comparison_owner=sha256(after).hexdigest(),
    )
    print(json.dumps(result), file=sys.stderr, flush=True)
    (output / 'Historical-Layout-Review.json').write_text(json.dumps(result, indent=2) + '\n')
    return root
