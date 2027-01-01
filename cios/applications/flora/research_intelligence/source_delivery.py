"""Explicit one-shot Source delivery for bounded reviewed batches before listening.

No public writer, no periodic reconciliation, no reactivation of existing decisions.
"""
from collections import Counter
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import stat
import time

from .source_lifecycle import lifecycle_path, parse_revisions
from ..storage import data_root

ARM = 'FLORA_MUNDARA_SOURCE_DELIVERY'
BATCH = 'p571-overview-sources-v1'
P59_BATCH = 'p59-enterprise-sources-v1'
P510_BATCH = 'p510-ecosystem-sources-v1'
P61_BATCH = 'p61-economic-mosaic-sources-v1'
SERVICE = 'srv-d97unhbtqb8s739huf1g'
ORIGIN = 'https://flora-current.onrender.com'
DATA_ROOT = Path('/var/data/flora')
PINS = {
    'p57-boe-fsr': ('https://www.bankofengland.co.uk/financial-stability-report/2026/november-2026',
                    'a58e0e0ecd722795a2d2a9f156595ac594168a5b56544f4c15dcc56a7e5ced8a'),
    'p57-hmt-spending': ('https://www.gov.uk/government/statistics/public-spending-statistics-release-november-2026/public-spending-statistics-november-2026',
                         'bf504985bc238b1a8032e9c26c7622f10f85f8cce38eb8a73ecb46d556429479'),
    'p57-ofcom-connected': ('https://www.ofcom.org.uk/siteassets/resources/documents/research-and-data/multi-sector/infrastructure-research/connected-nations-2026/connected-nations-uk-report-2026.pdf',
                            'b636e25c42c0ebbfd24e969c18dbcb92b1746cf0283a31cf2288edaf17180519'),
}
STATES = {'current', 'superseded', 'withdrawn', 'corrected', 'restricted'}


def proposal(raw, additions):
    """Preserve historical rows and hold every previously decided locator conflict."""
    document = json.loads(raw)
    states = parse_revisions(document)
    known = {url for url, _ in states}
    current = Counter(url for (url, _), state in states.items() if state == 'current')
    if any(state not in STATES for state in states.values()):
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


def _encode(document):
    return (json.dumps(document, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()


def _digest(raw):
    return sha256(raw).hexdigest()


def _unique_pairs(items):
    result = {}
    for key, value in items:
        if key in result:
            raise ValueError('Ambiguous JSON object')
        result[key] = value
    return result


def _decode(raw):
    return json.loads(raw, object_pairs_hook=_unique_pairs)


def batch_pins(batch):
    """Only named immutable review batches are supported."""
    if batch == BATCH:
        return PINS
    if batch == P59_BATCH:
        from .. import mundara_banking_research as banking, mundara_p59_evidence as p59
        return {**{'banking-'+key: (doc[1], doc[6]) for key, doc in banking.DOCUMENTS.items()},
                **{key: (doc[1], doc[6]) for key, doc in p59.DOCUMENTS.items()}}
    if batch == P510_BATCH:
        from .. import mundara_p510_evidence as p510
        return {**batch_pins(P59_BATCH), **{key: (doc[1], doc[6]) for key, doc in p510.DOCUMENTS.items()}}
    if batch == P61_BATCH:
        from .. import mundara_p61_economic_evidence as p61
        return {key: (doc[1], doc[6]) for key, doc in p61.DOCUMENTS.items()}
    raise ValueError('Unknown reviewed Source batch')


def batch_digest(batch=BATCH):
    return _digest(_encode({'batch': batch, 'pins': batch_pins(batch)}))


def _reviewed_pins(batch=BATCH):
    if batch == P61_BATCH:
        from .. import mundara_p61_economics as p61, mundara_p61_economic_evidence as records
        from .. import mundara_twin_evidence as evidence
        pins = batch_pins(batch)
        proposed = set(pins.values())
        if len(proposed) != len(pins) or len({url for url, _ in proposed}) != len(pins):
            raise ValueError('Ambiguous reviewed P6.1 locator')
        if any(not re.fullmatch(r'[a-f0-9]{64}', pin[1]) for pin in proposed):
            raise ValueError('Malformed exact source revision')
        if any(not evidence._published_source(key, proposed, records) for key in pins):
            raise ValueError('Reviewed P6.1 factual projection is not eligible')
        if any(not p61._composition_from_current(slug, proposed) for slug in p61.PARTITIONS):
            raise ValueError('Reviewed P6.1 weights do not reconcile')
        return proposed
    if batch in (P59_BATCH, P510_BATCH):
        from .. import mundara_banking_research as banking, mundara_p59_evidence as p59, mundara_p510_evidence as p510
        from .. import mundara_twin_evidence as evidence
        pins = batch_pins(batch)
        proposed = set(pins.values())
        if len(proposed) != len(pins) or len({url for url, _ in proposed}) != len(pins):
            raise ValueError('Ambiguous reviewed P5.9 locator')
        if any(not re.fullmatch(r'[a-f0-9]{64}', pin[1]) for pin in proposed):
            raise ValueError('Malformed exact source revision')
        # Evaluate the existing public-use method against the exact proposed
        # revision set; this is not lifecycle admission or an original re-fetch.
        for module in ((banking, p59, p510) if batch == P510_BATCH else (banking, p59)):
            for key in module.DOCUMENTS:
                if not evidence._published_source(key, proposed, module):
                    raise ValueError('Reviewed P5.9 factual projection is not eligible')
        return proposed
    if batch != BATCH:
        raise ValueError('Unknown reviewed Source batch')
    from .. import mundara_overview_evidence as overview, mundara_twin_evidence as evidence

    states = parse_revisions(_decode(evidence._RELEASE_REVISIONS.read_bytes()))
    current = {pin for pin, status in states.items() if status == 'current'}
    if set(PINS) != set(overview.DOCUMENTS):
        raise ValueError('Reviewed source batch differs')
    for key, pin in PINS.items():
        doc = overview.DOCUMENTS[key]
        if ((doc[1], doc[6]) != pin or pin not in current
                or sum(url == pin[0] for url, _ in current) != 1
                or not evidence._published_source(key, current, overview)):
            raise ValueError('Reviewed source revision is not eligible')
    return set(PINS.values())


def _approval(raw, commit, *, now):
    plan = _decode(raw)
    if (not isinstance(plan, dict)
            or set(plan) != {'commit', 'batch', 'batch_sha256', 'approval', 'expires'}
            or not re.fullmatch(r'[a-f0-9]{40}', commit)
            or plan['commit'] != commit or plan['batch'] not in (BATCH, P59_BATCH, P510_BATCH, P61_BATCH)
            or plan['batch_sha256'] != batch_digest(plan['batch'])
            or not isinstance(plan['approval'], str)
            or not re.fullmatch(r'[A-Za-z0-9._-]{1,100}', plan['approval'])
            or type(plan['expires']) is not int
            or not now < plan['expires'] <= now + 7200):
        raise PermissionError('Exact bounded Source release approval required')
    return plan


def _fsync_dir(directory):
    fd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def _signature(info):
    return (info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns,
            info.st_ctime_ns, info.st_uid, info.st_gid, info.st_mode, info.st_nlink)


def _read_regular(path):
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, 'rb') as stream:
        before = os.fstat(stream.fileno())
        if not stat.S_ISREG(before.st_mode) or before.st_nlink != 1:
            raise PermissionError('Source register must be a regular owned file')
        raw = stream.read()
        if _signature(before) != _signature(os.fstat(stream.fileno())):
            raise PermissionError('Source register changed while reading')
    if _signature(before) != _signature(path.lstat()):
        raise PermissionError('Source register changed while reading')
    return raw, before


def _write_new(path, content, *, mode=0o600, owner=None):
    fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, 'wb') as stream:
        if owner is not None:
            info = os.fstat(stream.fileno())
            if (info.st_uid, info.st_gid) != owner:
                os.fchown(stream.fileno(), *owner)
        os.fchmod(stream.fileno(), mode)
        stream.write(content)
        stream.flush()
        os.fsync(stream.fileno())


def _apply(path, plan):
    """Append only previously unseen approved locators; no retry after an intent.

    Must run with the approved service's single mounted disk, before listening.
    No concurrent external Source owner edits are permitted during the attempt.
    """
    if path.parent.is_symlink() or path.parent.resolve() != path.parent:
        raise PermissionError('Linked Source register directory')
    batch = plan.get('batch', BATCH)
    pins = batch_pins(batch)
    attempt = path.parent / batch
    if os.path.lexists(attempt):
        return {'state': 'already_attempted'}
    if not os.path.lexists(path):
        return {'state': 'uninitialised_no_write'}
    original, info = _read_regular(path)
    prior = _decode(original)
    additions = _reviewed_pins(batch)
    prepared, counts = proposal(original, additions)
    # Prove the append-only contract again at the write boundary.
    old_rows = prior['revisions']
    new_rows = prepared['revisions']
    appended = new_rows[len(old_rows):]
    if (new_rows[:len(old_rows)] != old_rows
            or {k: v for k, v in prepared.items() if k != 'revisions'}
            != {k: v for k, v in prior.items() if k != 'revisions'}
            or any((row['url'], row['sha256']) not in additions
                   or row['url'] in {r['url'] for r in old_rows}
                   or row['lifecycle'] != 'current' for row in appended)
            or len(appended) != counts.get('proposed_additions', 0)):
        raise ValueError('Source append equivalence failed')
    before_states = parse_revisions(prior)
    after_states = parse_revisions(prepared)
    outcomes = {
        key: ('added' if pin not in before_states and after_states.get(pin) == 'current'
              else 'already_current' if before_states.get(pin) == 'current'
              and sum(url == pin[0] and state == 'current'
                      for (url, _), state in before_states.items()) == 1
              else 'existing_decision_held')
        for key, pin in pins.items()
    }
    after = _encode(prepared) if appended else original
    result = {'state': 'held_existing_decision' if 'existing_decision_held' in outcomes.values() else 'complete',
              'batch': batch, 'batch_sha256': batch_digest(batch), 'commit': plan['commit'],
              'approval': plan['approval'], 'before_sha256': _digest(original),
              'after_sha256': _digest(after), 'counts': counts, 'outcomes': outcomes}
    if time.time() >= plan['expires']:
        raise PermissionError('Source release approval expired')
    # Exclusive private directory is the durable one-attempt marker; incomplete
    # intents are never replayed, even if a new process starts after a crash.
    attempt.mkdir(mode=0o700)
    _fsync_dir(path.parent)
    _write_new(attempt / 'before.json', original)
    _write_new(attempt / 'intent.json', _encode(result))
    _fsync_dir(attempt)
    if appended:
        candidate = attempt / 'candidate.json'
        _write_new(candidate, after, mode=stat.S_IMODE(info.st_mode),
                   owner=(info.st_uid, info.st_gid))
        if _read_regular(attempt / 'before.json')[0] != original:
            raise OSError('Source backup could not be verified')
        actual, current_info = _read_regular(path)
        if (actual != original or _signature(current_info) != _signature(info)
                or time.time() >= plan['expires']):
            raise PermissionError('Source register or approval changed before delivery')
        os.replace(candidate, path)
        _fsync_dir(path.parent)
        _fsync_dir(attempt)
    actual, _ = _read_regular(path)
    if actual != after:
        raise OSError('Source delivery could not be verified')
    _write_new(attempt / 'receipt.json', _encode(result))
    _fsync_dir(attempt)
    return result


def _environment_ok(storage, pilot_requested, commit):
    if (not storage.get('ready') or not storage.get('durable') or pilot_requested
            or os.getenv('RENDER_SERVICE_ID') != SERVICE
            or os.getenv('FLORA_PUBLIC_ORIGIN') != ORIGIN
            or os.getenv('RENDER_GIT_COMMIT') != commit
            or os.getenv('RENDER_GIT_BRANCH', 'main') != 'main'
            or data_root() != DATA_ROOT or DATA_ROOT.resolve() != DATA_ROOT
            or any(os.getenv(key) not in (None, '', 'disabled') for key in
                   ('FLORA_MUNDARA_OWNER_COMMISSION', 'FLORA_MUNDARA_COMMISSION_PREFLIGHT'))):
        return False
    return any(line.split()[4:5] == [str(DATA_ROOT)]
               for line in Path('/proc/self/mountinfo').read_text().splitlines())


def run_if_armed(storage, *, pilot_requested):
    # Same existing startup/Source-owner boundary; never arm two commands.
    from . import standing_source_commission, standing_source_transition
    if standing_source_transition.run_if_armed(storage, pilot_requested=pilot_requested):
        return
    if standing_source_commission.run_if_armed(storage, pilot_requested=pilot_requested):
        return
    raw = os.getenv(ARM)
    if raw in (None, 'disabled'):
        return
    try:
        from ..blueprint_import.runtime_proof import _repository_commit

        commit = _repository_commit()
        if len(raw) > 2048 or not _environment_ok(storage, pilot_requested, commit):
            raise PermissionError('Source release environment differs')
        plan = _approval(raw, commit, now=time.time())
        result = _apply(lifecycle_path(), plan)
    except (OSError, ValueError, PermissionError, KeyError, TypeError):
        result = {'state': 'held_or_incomplete'}
    # Log only public source keys, status and reconciliation hashes; never rows.
    print(json.dumps({'event': 'mundara_source_delivery', **result}, sort_keys=True), flush=True)
