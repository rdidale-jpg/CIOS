"""Candidate contract for an existing Source owner's effective review decision.

No lifecycle writes, policy registry, approval, network, or new rights. The
existing owner operation authority is not yet machine-resolvable in CIOS:
the resolver intentionally returns no decision until that approved adapter
exists. Unit tests may supply synthetic resolved data, never production grants.
"""
from dataclasses import dataclass
from datetime import datetime, timezone
import re

# This worker compares already-retained, eligible factual candidates; it
# does not fetch, link, copy, retain new measurements, publish, or export.
# The Source owner's effective eligibility must independently cover lawful
# acquisition and existing retained form; don't demand irrelevant new uses.
REVIEW_USES = frozenset({'processing', 'numerical_reuse'})
PURPOSE = 'scoped_twin_reconciliation_review'
AUDIENCE = 'owner_review'
RETAINED_FORM = 'minimal_measurements_and_provenance'
HEX = re.compile(r'[a-f0-9]{64}')


@dataclass(frozen=True)
class EffectiveSourceReview:
    # A trusted server-side resolver must derive this exact effective decision
    # from the existing Source owner's actual accepted category, verified
    # document eligibility and applicable operation limitations. Never accept
    # this dataclass or a serialized decision from the Dot or remote caller.
    url: str
    sha256: str
    batch_sha256: str
    decision_revision: str
    category_id: str
    operations: frozenset[str]
    purpose: str
    audience: str
    retained_form: str
    eligible: bool
    current: bool
    review_until: datetime
    exceptions: tuple[str, ...]


def _resolve_existing_source_owner_reviews(batch_sha256, dependencies):
    """No executable existing Source-operation authority found; fail closed.

    Replace only after the existing Source owner approves an actual adapter to
    established category/operation decisions. The bundled and owned lifecycle
    registers, origin checks, research manifests and proposed use contracts are
    NOT such a resolver. Do not create a shadow rights registry.
    """
    return ()


def resolve_complete_group(batch_sha256, dependencies, *, now=None):
    """Return immutable effective proof tuple, or None on any missing/held use.

    The resolver is an internal seam, not a callable argument. No untrusted
    worker input can assert Source approval. Exact owner decision and batch
    binding is checked again after comparison; nothing here grants publication
    or canonical mutation.
    """
    now = now or datetime.now(timezone.utc)
    if not isinstance(batch_sha256,str) or not HEX.fullmatch(batch_sha256) or not dependencies:
        return None
    try:
        rows = _resolve_existing_source_owner_reviews(batch_sha256, frozenset(dependencies))
        if not isinstance(rows,tuple) or len(rows)!=len(dependencies):
            return None
        by_key = {}
        for row in rows:
            if not isinstance(row,EffectiveSourceReview):
                return None
            key = (row.url,row.sha256)
            if (key not in dependencies or key in by_key or row.batch_sha256!=batch_sha256 or
                not isinstance(row.decision_revision,str) or not HEX.fullmatch(row.decision_revision) or
                not isinstance(row.category_id,str) or not row.category_id.strip() or
                row.eligible is not True or row.current is not True or row.exceptions!=() or
                row.purpose!=PURPOSE or row.audience!=AUDIENCE or row.retained_form!=RETAINED_FORM or
                not isinstance(row.operations,frozenset) or not REVIEW_USES<=row.operations or
                not isinstance(row.review_until,datetime) or row.review_until.tzinfo is None or
                row.review_until<=now):
                return None
            by_key[key]=row
        return tuple(by_key[key] for key in sorted(dependencies))
    except (TypeError,ValueError,KeyError,AttributeError,OSError,PermissionError):
        return None
