"""Bounded re-review of immutable public dependencies. Grants no new source use."""

from datetime import date
from hashlib import sha256
import json
from pathlib import Path

REVIEW = Path(__file__).with_suffix('.json')
PIN = '3afddfa32510f3eac4d4f62039a6db97ac82fe3485b638cc6d5172ca13d07dc5'


def reviewed(owner, dependency, previous_until, today):
    try:
        if REVIEW.is_symlink():
            return False
        raw = REVIEW.read_bytes()
        if sha256(raw).hexdigest() != PIN:
            return False
        row = json.loads(raw)[owner]
        start = date.fromisoformat(row['reviewed'])
        end = date.fromisoformat(row['through'])
        return (
            row['dependency'] == dependency
            and row['previous_until'] == previous_until
            and date.fromisoformat(previous_until) < start <= today <= end
            and (end - start).days <= 30
        )
    except (KeyError, OSError, ValueError, TypeError):
        return False
