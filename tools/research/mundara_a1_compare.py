"""Generate an inspectable read-only check for the deployed Source owner.

Run locally on the candidate checkout. Only the displayed command is for the
authorised operator on Flora Current. Never ship a lifecycle file off-host.
"""

from hashlib import sha256
import inspect
import json
from pathlib import Path
import subprocess

from cios.applications.flora.research_intelligence.source_lifecycle import parse_revisions

BASE = '274d4f43b35feda77a75d7bca37983926d7e5bb7'
RELEASE = 'cios/applications/flora/research_intelligence/mundara_public_revisions.json'


def compare(path, expected):
    from collections import Counter
    from hashlib import sha256
    import json
    from cios.applications.flora.research_intelligence.source_lifecycle import parse_revisions

    if path.is_symlink() or path.parent.is_symlink() or not path.is_file():
        raise ValueError('Missing or linked owner file')
    raw = path.read_bytes()
    owned = parse_revisions(json.loads(raw))
    by_url = {}
    for (url, digest), state in owned.items():
        if state == 'current':
            by_url.setdefault(url, set()).add(digest)
    counts = Counter()
    gaps = {}
    for (url, digest), required in expected.items():
        state = owned.get((url, digest))
        currents = by_url.get(url, set())
        if required == 'superseded':
            if state != 'current':
                continue
            finding = 'previous revision still current'
        elif state == 'current' and currents == {digest}:
            counts['matched'] += 1
            continue
        elif state == 'current':
            finding = 'multiple current'
        elif state in ('withdrawn', 'superseded', 'restricted', 'corrected'):
            finding = state
        elif (url, digest) in owned:
            finding = 'other hold'
        else:
            finding = 'different current' if currents else 'absent'
        counts[finding] += 1
        # Only fingerprints of public candidate rows, never operator or private identifiers.
        gaps[sha256((url + '\n' + digest).encode()).hexdigest()] = finding
    if raw != path.read_bytes():
        raise ValueError('Owner file changed during comparison')
    return {'compatible': not gaps, 'counts': dict(counts), 'gaps': gaps}


def operator_command():
    prior = subprocess.check_output(['git', 'show', BASE + ':' + RELEASE])
    base = parse_revisions(json.loads(prior))
    candidate = parse_revisions(json.loads(Path(RELEASE).read_bytes()))
    changes = [
        (url, digest, state) for (url, digest), state in candidate.items() if base.get((url, digest)) != state
    ]
    if not base.keys() <= candidate.keys() or set(candidate.values()) - {'current', 'superseded'}:
        raise ValueError('Unexpected release change')
    return f"""python -B - <<'PYTHON'
import json
from hashlib import sha256
from pathlib import Path
from cios.applications.flora.research_intelligence.source_lifecycle import lifecycle_path, parse_revisions
{inspect.getsource(compare)}
try:
    release = Path({RELEASE!r}).read_bytes()
    if sha256(release).hexdigest() != {sha256(prior).hexdigest()!r}:
        raise ValueError('Unexpected deployed release')
    expected = parse_revisions(json.loads(release))
    for url, digest, state in {changes!r}:
        expected[url, digest] = state
    result = compare(lifecycle_path(), expected)
except Exception:
    result = {{'compatible': False, 'error': 'Check deployment and persistent owner file locally'}}
print(json.dumps(result, sort_keys=True))
raise SystemExit(0 if result['compatible'] else 1)
PYTHON"""


if __name__ == '__main__':
    print(operator_command())
