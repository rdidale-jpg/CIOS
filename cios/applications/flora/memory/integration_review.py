"""Bounded internal read-only integration preflight using existing owners.

Not an HTTP route, intake adapter, grant, approval, promotion or scheduler.
Caller must supply the exact scoped target and already-typed candidate claims.
No inference of enterprise identity from a public route or matching label.
"""
from collections import Counter
from hashlib import sha256
import json
import re
from decimal import InvalidOperation

from .claim_reconciliation import claim_key, source_key
from .twin_inventory import fingerprints, inventory, reconcile
from ..research_intelligence.source_lifecycle import (
    current_revisions, explicitly_inactive, revision_dependencies,
)

MAX_ROWS = 100
ID = re.compile(r'[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}')
DIGEST = re.compile(r'[0-9a-f]{64}')
COMMIT = re.compile(r'[0-9a-f]{40}')


def _digest(row):
    raw = json.dumps(row, sort_keys=True, separators=(',', ':'), ensure_ascii=False,
                     allow_nan=False).encode()
    if len(raw) > 32768:
        raise ValueError('Unbounded candidate payload')
    return sha256(raw).hexdigest()


def _source_current(row, current):
    if (not isinstance(row.get('dot_lineage'), dict) or source_key(row) is None
            or explicitly_inactive(row)):
        return False
    deps = revision_dependencies(row)
    if not isinstance(deps, list) or not deps:
        return False
    return all(isinstance(dep, dict) and
               isinstance(dep.get('url'), str) and
               isinstance(dep.get('sha256'), str) and DIGEST.fullmatch(dep['sha256']) and
               {revision for url, revision in current if url == dep['url']} == {dep['sha256']}
               for dep in deps)


def review_batch(enterprise_id, candidates, headers, *, checkpoint):
    """Return advisory dispositions for one exact, authorised owner slice.

    Candidate IDs are caller-supplied staged-record references, not proof of
    identity, provenance or rights. A checkpoint records provenance context,
    not a verified research-to-canonical mapping. Keys and digests bind this
    review input only. No durable receipt or canonical change is produced.
    """
    # Existing protected read boundary must run before any Source lookup or
    # comparison; no cross-workspace counts, fingerprints or private values
    # are returned by this service. Reconciliation independently rechecks ACL.
    scoped = inventory(enterprise_id, headers)
    if not isinstance(checkpoint, str) or not COMMIT.fullmatch(checkpoint):
        raise ValueError('Exact research checkpoint required')
    if not isinstance(candidates, list) or not 1 <= len(candidates) <= MAX_ROWS:
        raise ValueError('Bounded candidate batch required')
    seen = {}
    results = []
    prepared = []
    for item in candidates:
        if not isinstance(item, dict) or set(item) != {'candidate_id','claim'}:
            raise ValueError('Malformed candidate envelope')
        cid, claim = item['candidate_id'], item['claim']
        if not isinstance(cid, str) or not ID.fullmatch(cid) or not isinstance(claim, dict):
            raise ValueError('Malformed candidate reference')
        digest = _digest(claim)
        if cid in seen:
            # Never quietly choose between changed contents under one ID.
            if seen[cid] != digest:
                raise ValueError('Conflicting duplicate candidate ID')
            continue
        seen[cid] = digest
        prepared.append((cid, digest, claim))
    current = current_revisions()
    eligible = []
    typed_sources = {}
    for i, (cid, digest, claim) in enumerate(prepared):
        result = {'candidate_id':cid,'review_input_sha256':digest,
                  'disposition':'hold_untyped_or_unbound'}
        results.append(result)
        try:
            key, _ = claim_key(claim)
            typed = fingerprints(claim)  # existing bounded numeric vocabulary
        except (KeyError, ValueError, InvalidOperation, TypeError, AttributeError):
            continue
        if scoped['state'] == 'hold_missing_model':
            result['disposition'] = 'hold_missing_scoped_inventory'
        elif key[0] != scoped.get('canonical_model_id'):
            continue
        elif (claim.get('contradicts_evidence_id') or
              claim.get('contradiction_state') in ('open','unresolved','conflict')):
            result['disposition'] = 'hold_explicit_contradiction'
        elif not _source_current(claim, current):
            result['disposition'] = 'hold_candidate_source_revision'
        else:
            # Explicit typed equality + exact source occurrence is advisory
            # across different staged IDs; retain both references/dispositions.
            source_fp = typed['claim_source_sha256']
            if source_fp in typed_sources:
                result['same_typed_source_candidate_as'] = typed_sources[source_fp]
            else:
                typed_sources[source_fp] = cid
            eligible.append((i, claim))
    if eligible:
        compared = reconcile(enterprise_id,[claim for _,claim in eligible],headers)
        if len(compared) != len(eligible):
            raise ValueError('Incomplete reconciliation')
        # Lifecycle is not a snapshot lock; if it changed during the review,
        # hold the entire compared subset. Later decisions must still recheck.
        unchanged = current == current_revisions()
        for (i,_), comparison in zip(eligible,compared,strict=True):
            results[i]['disposition'] = (comparison['disposition'] if unchanged
                                         else 'hold_source_state_changed')
    return {'schema':'groe-li3-preflight-v1','checkpoint':checkpoint,
            'enterprise_id':enterprise_id,'input_count':len(candidates),
            'reviewed_count':len(results),'duplicate_inputs':len(candidates)-len(results),
            'repeated_typed_source_candidates':sum('same_typed_source_candidate_as' in r for r in results),
            'counts':dict(Counter(r['disposition'] for r in results)), 'results':results,
            'complete_inventory':False,'source_approval':False,'identity_approval':False,
            'canonical_mutation_allowed':False,'certification_decision':False,
            'authority':'advisory_only_recheck_existing_governed_owners'}
