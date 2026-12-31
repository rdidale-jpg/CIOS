"""LI-6 private, signed handoff adapter for the existing Blueprint owner.

An operator-controlled transport carries short-lived receipts from independent
review and existing Source authority. These receipts are *not* a rights
registry or a source approval service. No signing key, rights decision, token,
live resource identifier or production configuration is shipped. No HTTP
route, repo write or external network call exists inside a canonical transaction.
"""
from __future__ import annotations

import base64
from contextlib import contextmanager
from contextvars import ContextVar
from datetime import datetime, timezone, timedelta
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import stat
import sqlite3

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

from .storage import data_root

SCHEMA = 'groe-li6-signed-receipt-v1'
INBOX_ENV = 'FLORA_LI6_OPERATOR_INBOX'
REVIEW_PIN_ENV = 'FLORA_LI6_REVIEW_KEY_SHA256'
SOURCE_PIN_ENV = 'FLORA_LI6_SOURCE_KEY_SHA256'
CREDENTIAL_ENV = 'FLORA_LI6_CREDENTIAL_DIR'
MAX_RECEIPT_BYTES = 128 * 1024
MAX_ARCHIVE_BYTES = 262144
MAX_GROUPS = 10
MAX_VALIDITY = timedelta(hours=24)
HEX = re.compile(r'[0-9a-f]{64}')
COMMIT = re.compile(r'[0-9a-f]{40}')
ID = re.compile(r'[A-Za-z0-9][A-Za-z0-9_-]{0,127}')
REPO = 'rdidale-jpg/CIOS'
REPO_ID = '1283098632'
RESEARCH_PR = 809
STAGE_USES = frozenset({'processing', 'numerical_reuse', 'candidate_staging'})
CANONICAL_USES = frozenset({'processing', 'numerical_reuse', 'canonical_factual_retention'})
STAGE_PURPOSE = 'owner_scoped_minimal_factual_candidate_staging'
CANONICAL_PURPOSE = 'owner_scoped_canonical_factual_admission'
RETAINED_FORM = 'minimal_measurements_and_provenance'
AUDIENCE = 'owner_private_twin'
FACT_STAGE_USES = frozenset({'processing', 'structured_factual_reuse', 'candidate_staging'})
FACT_CANONICAL_USES = frozenset({'processing', 'structured_factual_reuse', 'canonical_factual_retention'})
FACT_RETAINED_FORM = 'minimal_structured_facts_and_provenance'
MIXED_RETAINED_FORM = 'minimal_measurements_structured_facts_and_provenance'
MIXED_STAGE_USES = STAGE_USES | FACT_STAGE_USES
MIXED_CANONICAL_USES = CANONICAL_USES | FACT_CANONICAL_USES

def lane(review):
    value=review.get('fact_lane','monetary')
    _require(value in ('monetary','structured','mixed'))
    return value

def binding_fields(review):
    return _BIND_FIELDS | ({'fact_lane'} if 'fact_lane' in review else set())

def source_uses(review, purpose):
    _require(purpose in (STAGE_PURPOSE,CANONICAL_PURPOSE))
    if lane(review)=='mixed':
        return MIXED_STAGE_USES if purpose==STAGE_PURPOSE else MIXED_CANONICAL_USES
    if lane(review)=='structured':
        return FACT_STAGE_USES if purpose==STAGE_PURPOSE else FACT_CANONICAL_USES
    return STAGE_USES if purpose==STAGE_PURPOSE else CANONICAL_USES

def retained_form(review):
    return {'mixed':MIXED_RETAINED_FORM,'structured':FACT_RETAINED_FORM,'monetary':RETAINED_FORM}[lane(review)]

_SCOPE = ContextVar('li6_internal_handoff_scope', default=None)
_NATIVE_INBOX = ContextVar('li6_native_signed_inbox', default=None)
_KEYLESS = ContextVar('li7_verified_keyless_review', default=None)


class DeliveryHold(ValueError):
    """Missing, malformed, stale or independently unauthorised transport."""


def _require(condition):
    if not condition:
        raise DeliveryHold('trusted integration receipt unavailable')


def _id(value):
    return isinstance(value, str) and bool(ID.fullmatch(value)) and value != 'workspace-all'


def _hex(value):
    return isinstance(value, str) and bool(HEX.fullmatch(value))


def _commit(value):
    return isinstance(value, str) and bool(COMMIT.fullmatch(value))


def canonical_bytes(obj):
    return json.dumps(obj, sort_keys=True, separators=(',', ':'), ensure_ascii=False,
                      allow_nan=False).encode('utf-8')


def _digest(obj):
    return sha256(canonical_bytes(obj)).hexdigest()


def _json(raw):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            _require(key not in result)
            result[key] = value
        return result
    return json.loads(raw, object_pairs_hook=unique, parse_constant=lambda _: _require(False))


def _keys(obj, keys):
    _require(isinstance(obj, dict) and set(obj) == set(keys))


def _time(value):
    _require(isinstance(value, str) and value.endswith('Z'))
    result = datetime.fromisoformat(value[:-1] + '+00:00')
    _require(result.tzinfo is not None)
    return result


def _validity(payload):
    start, end = _time(payload['issued_at']), _time(payload['expires_at'])
    _require(start <= datetime.now(timezone.utc) < end and end-start <= MAX_VALIDITY)
    return end


def _directory(env):
    override = _NATIVE_INBOX.get() if env == INBOX_ENV else None
    raw = str(override) if override is not None else os.environ.get(env)
    _require(bool(raw))
    path = Path(raw)
    _require(path.is_absolute() and path.resolve(strict=True) == path)
    info = path.stat()
    _require(stat.S_ISDIR(info.st_mode) and info.st_uid == os.geteuid() and not info.st_mode & 0o077)
    # Never treat files in canonical storage, checkout, or user-facing storage
    # as trust anchors. The deployment operator provides a separate private root.
    root = data_root().resolve()
    _require(not path.is_relative_to(root) and not root.is_relative_to(path))
    checkout = Path(__file__).resolve().parents[3]
    _require(not path.is_relative_to(checkout) and not checkout.is_relative_to(path))
    return path


@contextmanager
def native_inbox(path):
    """Request-local private transport; never an environment-variable mutation.

    Its caller still must provide the exact independent pinned signatures.
    No Source decision, resource identifier, or credential is conferred here.
    """
    token = _NATIVE_INBOX.set(path)
    try:
        _directory(INBOX_ENV)
        yield
    finally:
        _NATIVE_INBOX.reset(token)


def _read(directory, name, limit):
    _require(isinstance(name, str) and '/' not in name and '\\' not in name and name not in {'.', '..'})
    fd = os.open(directory / name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, 'rb') as handle:
        info = os.fstat(handle.fileno())
        _require(stat.S_ISREG(info.st_mode) and info.st_uid == os.geteuid()
                 and not info.st_mode & 0o077 and 0 < info.st_size <= limit)
        raw = handle.read(limit + 1)
        _require(len(raw) == info.st_size <= limit)
        return raw


@contextmanager
def keyless_review(verified):
    # Only the native request verifier sets this request-local authority.
    from .integration_attestation import Verified
    _require(isinstance(verified,Verified) and _KEYLESS.get() is None)
    token=_KEYLESS.set(verified)
    try:
        yield
    finally:
        _KEYLESS.reset(token)


def _signed(directory, name, role):
    verified=_KEYLESS.get()
    if verified is not None:
        _require(role=='review')
        envelope=_json(_read(directory,name,MAX_RECEIPT_BYTES))
        _keys(envelope,('payload',))
        p=envelope['payload']
        _require(isinstance(p,dict) and p.get('schema')==SCHEMA and p.get('issuer_role')==role)
        purpose='queue' if name=='queue.json' else 'offer' if name=='offer.json' else 'review'
        _require(purpose!='review' or name.startswith('review-'))
        return p,min(_validity(p),verified.check(purpose,p))
    from .integration_attestation import keyless_enabled
    _require(not keyless_enabled())
    review_pin, source_pin = os.environ.get(REVIEW_PIN_ENV), os.environ.get(SOURCE_PIN_ENV)
    _require(_hex(review_pin) and _hex(source_pin) and review_pin != source_pin)
    pin = review_pin if role == 'review' else source_pin
    raw_key = _read(directory, role + '.pub', 32)
    _require(len(raw_key) == 32 and sha256(raw_key).hexdigest() == pin)
    envelope = _json(_read(directory, name, MAX_RECEIPT_BYTES))
    _keys(envelope, ('payload', 'signature'))
    p = envelope['payload']
    _require(isinstance(p, dict) and p.get('schema') == SCHEMA and p.get('issuer_role') == role)
    signature = base64.b64decode(envelope['signature'], validate=True)
    _require(len(signature) == 64)
    Ed25519PublicKey.from_public_bytes(raw_key).verify(signature, canonical_bytes(p))
    return p, _validity(p)


def _scope(record):
    values = (record.owner_account, record.workspace_id, record.enterprise_id)
    _require(all(_id(x) for x in values))
    return dict(zip(('owner_id', 'workspace_id', 'enterprise_id'), values))


def _scope_digest(scope):
    return _digest(scope)


def _bindings(checkpoint, group_id, scope):
    _require(_commit(checkpoint) and _id(group_id))
    return checkpoint + '-' + group_id + '-' + _scope_digest(scope)


def _pairs(value):
    _require(isinstance(value, list) and 0 < len(value) <= 40)
    result = set()
    for row in value:
        _keys(row, ('url', 'sha256'))
        _require(isinstance(row['url'], str) and row['url'].startswith('https://')
                 and len(row['url']) <= 2048 and _hex(row['sha256']))
        result.add((row['url'], row['sha256']))
    _require(len(result) == len(value))
    return frozenset(result)


def _claims(value):
    _require(isinstance(value, list) and 0 < len(value) <= 20 and all(_hex(x) for x in value))
    _require(len(set(value)) == len(value))
    return frozenset(value)


_BASE_FIELDS = {'schema','issuer_role','kind','issued_at','expires_at'}
_BIND_FIELDS = {'checkpoint','group_id','group_sha256','archive_sha256','scope','dependencies','claim_fingerprints'}
_REVIEW_FIELDS = _BASE_FIELDS | _BIND_FIELDS | {
    'repository','repository_id','research_pr','research_blob','research_path',
    'complete_group','review_reference','policy_id',
}
_SOURCE_FIELDS = _BASE_FIELDS | _BIND_FIELDS | {
    'purpose','audience','retained_form','complete_group','decisions','authority_reference',
}


def _review(directory, checkpoint, group_id, scope):
    name = _bindings(checkpoint,group_id,scope)
    p, until = _signed(directory, 'review-' + name + '.json', 'review')
    _keys(p, _REVIEW_FIELDS | ({'fact_lane'} if 'fact_lane' in p else set()))
    lane(p)
    _require(p['kind']=='reviewed_group' and p['checkpoint']==checkpoint and p['group_id']==group_id
             and p['scope']==scope and p['complete_group'] is True
             and p['repository']==REPO and p['repository_id']==REPO_ID and p['research_pr']==RESEARCH_PR
             and _commit(p['research_blob']) and isinstance(p['research_path'],str)
             and p['research_path'].startswith('docs/research/mundara-dot-pilot-20261227/')
             and p['research_path'].endswith('.json') and '..' not in p['research_path'].split('/')
             and _hex(p['group_sha256']) and _hex(p['archive_sha256'])
             and _id(p['review_reference']) and _id(p['policy_id']))
    deps, claims = _pairs(p['dependencies']), _claims(p['claim_fingerprints'])
    return p, until, deps, claims, name


def source_receipt(directory, reviewed, name, purpose, required, deps):
    # Independent Source owner, one separate operation at a time.
    # Static transport retains the original exact signed decision.
    verified=_KEYLESS.get()
    _require(required==source_uses(reviewed,purpose))
    if verified is None:
        label = 'staging' if purpose == STAGE_PURPOSE else 'canonical'
        p, until = _signed(directory, 'source-' + label + '-' + name + '.json', 'source')
    else:
        from .research_intelligence.integration_source_authority import resolve
        verified.check('review',reviewed)
        p=resolve(reviewed,purpose,required,deps,verified.trust.source_pin)
        until=min(_validity(p),verified.check('review',reviewed))
    _keys(p, _SOURCE_FIELDS | ({'fact_lane'} if 'fact_lane' in reviewed else set()))
    _require(p['kind']=='effective_source_operation' and p['purpose']==purpose
             and p['audience']==AUDIENCE and p['retained_form']==retained_form(reviewed)
             and p['complete_group'] is True and _id(p['authority_reference'])
             and all(p[k]==reviewed[k] for k in binding_fields(reviewed)))
    decisions = p['decisions']
    _require(isinstance(decisions,list) and len(decisions)==len(deps))
    seen = set()
    for row in decisions:
        _keys(row, ('url','sha256','category_id','category_decision_revision','permitted_uses',
                    'lawful_acquisition_reference','cumulative_review_reference','exceptions'))
        key = (row['url'],row['sha256'])
        _require(key in deps and key not in seen and _id(row['category_id'])
                 and _hex(row['category_decision_revision'])
                 and _id(row['lawful_acquisition_reference']) and _id(row['cumulative_review_reference'])
                 and isinstance(row['permitted_uses'],list) and len(row['permitted_uses'])==len(required)
                 and frozenset(row['permitted_uses'])==required and row['exceptions']==[])
        seen.add(key)
    _require(seen == set(deps))
    return p, _digest(p), until


def _source(directory, reviewed, name, purpose, required, deps):
    _, revision, until=source_receipt(directory,reviewed,name,purpose,required,deps)
    return revision,until


def reviewed_archive(checkpoint, group_id, record):
    """Read exact signed archive + independent staging authority; no writes."""
    try:
        from .blueprint_import.integration_handoff import ReviewedCandidateArchive
        directory = _directory(INBOX_ENV)
        scope = _scope(record)
        reviewed, until, deps, claims, name = _review(directory,checkpoint,group_id,scope)
        stage_revision, stage_until = _source(directory,reviewed,name,STAGE_PURPOSE,source_uses(reviewed,STAGE_PURPOSE),deps)
        content = _read(directory,'archive-'+reviewed['archive_sha256']+'.zip',MAX_ARCHIVE_BYTES)
        _require(sha256(content).hexdigest()==reviewed['archive_sha256'])
        return ReviewedCandidateArchive(checkpoint,group_id,reviewed['group_sha256'],
            reviewed['archive_sha256'],content,scope['owner_id'],scope['workspace_id'],scope['enterprise_id'],
            deps,claims,stage_revision,STAGE_PURPOSE,True,min(until,stage_until),
            reviewed['policy_id'],_digest(reviewed),lane(reviewed))
    except (DeliveryHold, InvalidSignature, OSError, PermissionError, ValueError, TypeError, KeyError, AttributeError, OverflowError):
        return None


@contextmanager
def scoped_delivery(checkpoint,group_id,import_run_id,policy_id):
    """Internal context after existing machine staging, never caller-supplied Source approval."""
    _require(_commit(checkpoint) and _id(group_id) and _id(import_run_id) and _id(policy_id))
    token = _SCOPE.set((checkpoint,group_id,import_run_id,policy_id))
    try:
        yield
    finally:
        _SCOPE.reset(token)


def source_admission(batch_sha, dependencies, claim_fingerprints, record):
    """Bind independent Source operation to the actual staged batch and exact archive.

    The owner's signed decision binds complete archive + claims, not the
    randomly assigned internal import run ID. The actual verified runtime
    packet supplies its batch digest; every call re-reads both signed receipts.
    """
    try:
        from .blueprint_import.automatic_promotion import SourceAdmission
        from .blueprint_import.registry import BlueprintPackageRegistry
        ctx = _SCOPE.get()
        _require(ctx is not None and _hex(batch_sha))
        checkpoint,group_id,run_id,policy_id = ctx
        directory = _directory(INBOX_ENV)
        scope = _scope(record)
        reviewed,until,deps,claims,name = _review(directory,checkpoint,group_id,scope)
        _require(deps==dependencies and claims==claim_fingerprints and reviewed['policy_id']==policy_id)
        stage_rev,stage_until = _source(directory,reviewed,name,STAGE_PURPOSE,source_uses(reviewed,STAGE_PURPOSE),deps)
        revision,source_until = _source(directory,reviewed,name,CANONICAL_PURPOSE,source_uses(reviewed,CANONICAL_PURPOSE),deps)
        pkg = BlueprintPackageRegistry().get('bpi-pkg-'+reviewed['archive_sha256'][:16])
        _require(pkg is not None and pkg.import_run_id==run_id
                 and pkg.package_sha256==reviewed['archive_sha256']
                 and pkg.workspace_id==scope['workspace_id'] and pkg.identity.enterprise_id==scope['enterprise_id'])
        # Preserve the exact combined dependency on reviewer, staging and
        # canonical receipt revisions. A replacement mid-transaction holds.
        decision = _digest([_digest(reviewed),stage_rev,revision])
        return SourceAdmission(batch_sha,deps,claims,scope['owner_id'],scope['workspace_id'],
             scope['enterprise_id'],decision,source_uses(reviewed,CANONICAL_PURPOSE),CANONICAL_PURPOSE,True,
             min(until,stage_until,source_until))
    except (DeliveryHold, InvalidSignature, OSError, PermissionError, ValueError, TypeError, KeyError, AttributeError, OverflowError):
        return None


def run_cycle():
    """One bounded operator-controlled cycle; no scheduler or credential issuance.

    Signed reviewer queue carries priority (certification gaps, industry
    breadth, freshness) and exact target scope. A match never grants access;
    the existing independent machine policy, owner ACL and Source gates do.
    Output contains counts only; private detailed audit remains in Groe.
    """
    from .blueprint_import.integration_handoff import run_reviewed_group
    from .blueprint_import import automatic_promotion as auto
    counts = {'promoted_groups':0,'canonical_mutations':0,'replayed_groups':0,
              'held_groups':0,'denied_groups':0}
    try:
        directory = _directory(INBOX_ENV)
        credential_dir = _directory(CREDENTIAL_ENV)
        _require(directory != credential_dir and not directory.is_relative_to(credential_dir)
                 and not credential_dir.is_relative_to(directory))
        queue, _ = _signed(directory,'queue.json','review')
        _keys(queue,_BASE_FIELDS|{'groups'})
        _require(queue['kind']=='bounded_cycle' and isinstance(queue['groups'],list)
                 and 0 < len(queue['groups']) <= MAX_GROUPS)
        seen = set()
        tasks = []
        for item in queue['groups']:
            _keys(item,('checkpoint','group_id','scope','policy_id','priority'))
            _keys(item['scope'],('owner_id','workspace_id','enterprise_id'))
            _require(all(_id(v) for v in item['scope'].values()) and _id(item['policy_id'])
                     and type(item['priority']) is int and 1<=item['priority']<=3)
            key = _bindings(item['checkpoint'],item['group_id'],item['scope'])
            _require(key not in seen)
            seen.add(key)
            tasks.append(item)
        # Validate the complete queue before executing any one group.
        for i,item in enumerate(sorted(tasks,key=lambda x:x['priority'])):
            try:
                current,_ = _signed(directory,'queue.json','review')
                if current!=queue:
                    counts['held_groups']+=len(tasks)-i
                    break
                reviewed,*_ = _review(directory,item['checkpoint'],item['group_id'],item['scope'])
                _require(reviewed['policy_id']==item['policy_id'])
                secret = _json(_read(credential_dir,item['policy_id']+'.json',1024))
                _keys(secret,('policy_id','credential'))
                _require(secret['policy_id']==item['policy_id'] and isinstance(secret['credential'],str)
                         and auto.TOKEN.fullmatch(secret['credential']))
                from .security_store import SecurityStore
                with SecurityStore().transaction() as db:
                    grant,record,_ = auto._authority(db,secret['credential'])
                    _require(grant['policy_id']==item['policy_id'] and _scope(record)==item['scope'])
                result = run_reviewed_group(secret['credential'],item['checkpoint'],item['group_id'])
                if result['status']=='promoted_factual_increment':
                    counts['promoted_groups']+=1
                    counts['canonical_mutations']+=result['canonical_mutations']
                elif result['status']=='repeat_no_change':
                    counts['replayed_groups']+=1
                else:
                    counts['held_groups']+=1
            except (DeliveryHold, InvalidSignature, OSError, ValueError, TypeError, KeyError, AttributeError, PermissionError, sqlite3.Error, OverflowError):
                counts['denied_groups']+=1
        return {'status':'cycle_complete_with_holds' if counts['held_groups'] or counts['denied_groups'] else 'cycle_complete',**counts}
    except (DeliveryHold, InvalidSignature, OSError, ValueError, TypeError, KeyError, AttributeError, sqlite3.Error, OverflowError):
        return {'status':'hold_private_operator_queue_or_authority',**counts}


if __name__=='__main__':
    print(json.dumps(run_cycle(),sort_keys=True))
