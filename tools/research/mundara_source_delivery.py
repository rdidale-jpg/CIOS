"""Prepare a reviewed Mundara Source addition without changing the live register."""
import argparse
from collections import Counter
from hashlib import sha256
import json
import os
from pathlib import Path

from cios.applications.flora.mundara_banking_research import pins
from cios.applications.flora.mundara_growth_evidence import RECORDS, R4_PROPOSED_TERMS
from cios.applications.flora.research_intelligence.source_lifecycle import parse_revisions


def proposal(raw, additions):
    """Preserve historical rows and hold every previously decided locator conflict."""
    document = json.loads(raw)
    states = parse_revisions(document)
    known = {url for url, _ in states}
    current = Counter(url for (url, _), state in states.items() if state == 'current')
    if any(state not in {'current', 'superseded', 'withdrawn', 'corrected', 'restricted'}
           for state in states.values()):
        raise ValueError('Unknown lifecycle decision requires Source review')
    counts = Counter()
    accepted = []
    for url, revision in sorted(additions):
        if current[url] == 1 and states.get((url, revision)) == 'current':
            counts['already_current'] += 1
        elif url in known:
            counts['existing_decision_held'] += 1
        else:
            accepted.append({'url': url, 'sha256': revision, 'lifecycle': 'current'})
            known.add(url)
            counts['proposed_additions'] += 1
    document['revisions'].extend(accepted)
    return document, dict(counts)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('snapshot', type=Path, help='Authorised read-only lifecycle snapshot')
    parser.add_argument('--ie1', action='store_true', help='Compare the IE1 evidence dependencies only')
    parser.add_argument('--base-digest', help='Expected SHA-256 of the authorised lifecycle snapshot')
    parser.add_argument('--output', type=Path, help='Write a new private review file outside the production data root')
    args = parser.parse_args()
    if args.snapshot.is_symlink() or args.snapshot.parent.is_symlink() or not args.snapshot.is_file():
        raise SystemExit('Source snapshot missing or linked')
    original = args.snapshot.read_bytes()
    base_digest = sha256(original).hexdigest()
    if (args.ie1 or args.base_digest) and args.base_digest != base_digest:
        raise SystemExit('The authorised base digest is required and must match the snapshot')
    if args.ie1:
        from cios.applications.flora.mundara_ie1 import pins as ie1_pins

        additions = ie1_pins()
    else:
        awards = {key: RECORDS[key] for key in R4_PROPOSED_TERMS}
        additions = pins() | {(row.source_url, row.original_sha256) for row in awards.values()}
    prepared, counts = proposal(original, additions)
    if args.snapshot.read_bytes() != original:
        raise SystemExit('Source snapshot changed during comparison')
    raw = (json.dumps(prepared, ensure_ascii=False, sort_keys=True, indent=2) + '\n').encode()
    if args.output:
        from cios.applications.flora.storage import data_root

        target = args.output.resolve()
        if target.is_relative_to(data_root().resolve()) or target.is_relative_to(Path('/var/data').resolve()):
            raise SystemExit('Review output must be outside production storage')
        fd = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
        with os.fdopen(fd, 'wb') as stream:
            stream.write(raw)
    print(json.dumps({'base_sha256': base_digest,
                      'proposal_sha256': sha256(raw).hexdigest(), 'counts': counts,
                      'lifecycle_counts': dict(Counter(parse_revisions(prepared).values()))}, sort_keys=True))


if __name__ == '__main__':
    main()
