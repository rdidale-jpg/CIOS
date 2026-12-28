"""Read owner-maintained document revision state for reviewed commercial evidence."""

import json

from ..storage import data_path


def lifecycle_path():
    """Existing Flora data boundary. No runtime writer or publication grant."""
    return data_path('research_intelligence', 'document-lifecycle.json')


def parse_revisions(document):
    """Validate the owner lifecycle envelope."""
    if not isinstance(document, dict) or document.get('schema_version') != '1.0':
        raise ValueError('Invalid or ambiguous Source lifecycle state')
    rows = document.get('revisions')
    if not isinstance(rows, list):
        raise ValueError('Invalid or ambiguous Source lifecycle state')
    states = {}
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError('Invalid or ambiguous Source lifecycle state')
        locator, digest = row.get('url'), row.get('sha256')
        if not isinstance(locator, str) or not isinstance(digest, str) or len(digest) != 64:
            raise ValueError('Invalid or ambiguous Source lifecycle state')
        key = locator, digest
        if key in states:
            raise ValueError('Invalid or ambiguous Source lifecycle state')
        states[key] = row.get('lifecycle')
    return states



def current_revisions(*, published=None):
    """Read the owner's state afresh, with an optional approved release snapshot."""
    path = lifecycle_path()
    try:
        raw = path.read_text(encoding='utf-8')
    except FileNotFoundError:
        # The repository publication applies on an uninitialised lifecycle.
        # A broken owned link, unreadable file or invalid state fails closed.
        if published is None or path.is_symlink() or path.parent.is_symlink():
            return set()
        try:
            raw = published.read_text(encoding='utf-8')
        except (OSError, UnicodeError):
            return set()
    except (OSError, UnicodeError):
        return set()
    try:
        states = parse_revisions(json.loads(raw))
    except ValueError:
        return set()
    return {key for key, state in states.items() if state == 'current'}


def revision_dependencies(row):
    """Exact document dependencies supplied by the existing Evidence owner.

    Dot lineage is a provenance pointer, not a Source-use grant. Require its
    exact URL and revision in the owned lifecycle, without release fallback.
    An explicit dependency set is conjunctive; do not guess alternatives.
    """
    if 'dot_lineage' in row:
        lineage = row['dot_lineage']
        if not isinstance(lineage, dict):
            return []
        url, digest = lineage.get('source_url'), lineage.get('source_revision')
        if row.get('source_url') != url:
            return []
        deps = [{'url': url, 'sha256': digest}]
        if 'document_revisions' in row:
            extra = row['document_revisions']
            if not isinstance(extra, list) or not extra:
                return []
            deps += extra
        return deps
    if 'commercial_change' in row or 'document_revisions' in row:
        return row.get('document_revisions') or []
    return None  # legacy Evidence with no revision contract; not a new grant


def apply_source_lifecycle(rows):
    """Project owner withdrawal into Evidence reads without rewriting facts."""
    dependencies = [revision_dependencies(row) for row in rows]
    current = current_revisions() if any(deps is not None for deps in dependencies) else set()
    by_url = {}
    for url, digest in current:
        by_url.setdefault(url, set()).add(digest)
    result = []
    for row, deps in zip(rows, dependencies):
        if deps is not None and (
                not isinstance(deps, list) or not deps
                or not all(isinstance(dep, dict)
                           and isinstance(dep.get('url'), str)
                           and isinstance(dep.get('sha256'), str)
                           and len(dep['sha256']) == 64
                           and all(c in '0123456789abcdef' for c in dep['sha256'])
                           and by_url.get(dep['url']) == {dep['sha256']}
                           for dep in deps)):
            row = {**row, 'status': 'withdrawn', 'source_lifecycle': 'unavailable', 'lifecycle_state': 'retired'}
        elif explicitly_inactive(row):
            row = {**row, 'lifecycle_state': 'retired'}
        result.append(row)
    return result


def explicitly_inactive(row):
    """Recognise explicit owner negatives without reinterpreting legacy silence."""
    negatives = {'withdrawn', 'restricted', 'unavailable', 'retired', 'superseded', 'retracted'}
    return bool(row.get('withdrawn') is True or row.get('retired_at')
                or any(str(row.get(key, '')).strip().casefold() in negatives
                       for key in ('status', 'lifecycle_state', 'source_lifecycle')))


def current_support(row):
    """Read-only Source preflight; existing Blueprint lifecycle contract is unchanged.

    A positive result is not a Source-use, identity, review or promotion grant.
    """
    from ..blueprint_import.mapping import evidence_is_current
    return row is not None and evidence_is_current(apply_source_lifecycle([row])[0])
