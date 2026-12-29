"""Owner-scoped, read-only inventory and reconciliation over existing memory.

No new authority, storage, public projection, identity mapping or Source grant.
The export contains only scoped counts and typed equality fingerprints. Even
fingerprints are private, do not anonymise facts, and need owner-controlled use.
"""
from collections import Counter
from copy import deepcopy
from datetime import date, datetime, timezone
from decimal import InvalidOperation
from hashlib import sha256
import json
import re

from ..access import require_resource_scope
from ..enterprise_canvas.access import EnterpriseCanvasAccessRepository
from ..mundara_users import owner
from ..security import verified_service_read
from ..research_intelligence.source_lifecycle import current_support, revision_dependencies
from .claim_reconciliation import claim_key, compare, source_key
from .repository import EvidenceRepository, EnterpriseModelRepository, ObservationRepository
from .support import observation_active

ID_PATTERN = r'[A-Za-z0-9][A-Za-z0-9_-]{0,127}'



def _record(enterprise_id, headers):
    actor = owner(headers)
    if not isinstance(enterprise_id, str) or not re.fullmatch(ID_PATTERN, enterprise_id):
        raise PermissionError('Resource unavailable')
    # No alias, fuzzy matching, wildcard, or caller-supplied workspace.
    records = [r for r in EnterpriseCanvasAccessRepository().list()
               if r.enterprise_id == enterprise_id]
    if len(records) != 1 or records[0].workspace_id != actor.workspace:
        raise PermissionError('Resource unavailable')
    record = records[0]
    require_resource_scope(headers, 'package.inspect', record.enterprise_id,
                           record.workspace_id)
    return record


@verified_service_read('package.inspect')
def targets(headers):
    actor = owner(headers)
    out = []
    for record in EnterpriseCanvasAccessRepository().list():
        if record.workspace_id != actor.workspace:
            continue
        try:
            _record(record.enterprise_id, headers)
        except PermissionError:
            continue
        out.append(record.enterprise_id)
    return sorted(set(out))


def _digest(value):
    return sha256(json.dumps(value, ensure_ascii=False, sort_keys=True,
                             separators=(',', ':')).encode()).hexdigest()


def fingerprints(row):
    """Existing typed equality vocabulary, not semantic similarity or permission."""
    key, amount = claim_key(row)
    source = source_key(row)
    # Decimal canonicalisation avoids exponent/trailing-zero variation.
    # Bound size before formatting; reject malformed or excessive numeric input.
    if len(amount.as_tuple().digits) > 100 or abs(amount.adjusted()) > 100:
        raise ValueError('Unbounded amount')
    normal = format(amount, 'f')
    if '.' in normal:
        normal = normal.rstrip('0').rstrip('.')
    if not amount:
        normal = '0'
    return {'claim_identity_sha256': _digest(key),
            'claim_value_sha256': _digest([key, normal]),
            'claim_source_sha256': _digest([key, normal, source]) if source else None}


def _slice(enterprise_id, headers):
    return _slice_for_authorized_record(_record(enterprise_id, headers))


def _slice_for_authorized_record(record):
    """Internal trusted-server data helper; not an authority resolver.

    Callers must first verify an exact persisted resource under an existing
    authority transaction. Not an HTTP or external tool operation.
    """
    # Canonical model path comes from the persisted ACL, never a route slug.
    repo = EnterpriseModelRepository()
    path = repo.path_for(record.enterprise_id)
    if not path.is_file():
        return record, None, [], []
    model = repo.get(record.enterprise_id)
    from ..live.source_registry import canonical_enterprise_id
    if model.enterprise_id != canonical_enterprise_id(record.enterprise_id):
        raise PermissionError('Resource unavailable')
    # A globally keyed model is not a workspace authority. Require explicit
    # matching Evidence workspace/enterprise provenance for every exposed link.
    rows = EvidenceRepository().list()
    counts = Counter(str(e.get('evidence_id')) for e in rows)
    def allowed(e):
        scope = e.get('governed_source_scope')
        return (isinstance(scope, dict) and scope.get('workspace_id') == record.workspace_id
                and scope.get('enterprise_id') == model.enterprise_id
                and e.get('enterprise_id') == model.enterprise_id
                and all(e[k] == model.enterprise_id for k in ('canonical_enterprise_id', 'organisation') if k in e)
                and (not e.get('workspace_id') or e['workspace_id'] == record.workspace_id)
                and isinstance(e.get('evidence_id'), str) and counts[e['evidence_id']] == 1)
    evidence = [e for e in rows if allowed(e)]
    ids = {e['evidence_id'] for e in evidence}
    all_obs = ObservationRepository().list()
    obs_counts = Counter(o.observation_id for o in all_obs)
    observations = [o for o in all_obs if o.enterprise_id == model.enterprise_id
                    and obs_counts[o.observation_id] == 1 and o.supporting_evidence_ids
                    and set(o.supporting_evidence_ids) <= ids]
    obs_ids = {o.observation_id for o in observations}
    # Do not leak even an attribute name or count from mixed/unbound support.
    scoped = deepcopy(model)
    scoped.attributes = {k:a for k,a in model.attributes.items()
                         if a.observation_ids and a.evidence_ids
                         and set(a.observation_ids) <= obs_ids and set(a.evidence_ids) <= ids}
    scoped.unknowns = {}
    scoped.material_pressures = {}
    scoped.pressure_assessments = {}
    from .support import effective_model
    scoped = effective_model(scoped, observations, evidence)
    return record, scoped, observations, evidence


def _current_managed(obs, evidence):
    rows = [evidence[ref] for ref in obs.supporting_evidence_ids]
    return (observation_active(obs, date.today()) and obs.contradiction_state == 'none'
            and all(revision_dependencies(row) is not None and current_support(row) for row in rows))


def _receipt(record, model, observations, evidence):
    receipt = {'schema_version':'twin-inventory-v1','enterprise_id':record.enterprise_id,
               'as_of':datetime.now(timezone.utc).isoformat(timespec='seconds'),
               'scope':'exact authorised workspace and enterprise; explicitly scoped lineage only',
               'complete_inventory':False,'source_approval':False,'canonical_mutation_allowed':False,
               'state':'hold_missing_model' if model is None else 'scoped_model_present',
               'counts':{'scoped_evidence':len(evidence),'scoped_observations':len(observations),
                         'scoped_model_attributes':0 if model is None else len(model.attributes)},
               'domains':{},'typed_claims':[]}
    if model is None:
        return receipt
    rows = {e['evidence_id']:e for e in evidence}
    by_id = {o.observation_id:o for o in observations}
    domains = {}
    typed = {}
    for key, attr in sorted(model.attributes.items()):
        # Domain labels are fixed from the existing attribute schema, not free
        # text. Unrecognised domains are grouped without leaking names.
        domain = attr.domain if attr.domain in {
            'identity','enterprise','structure','organisation','organisational_structure',
            'financial_performance','strategy','leadership','operations','technology',
            'suppliers','relationships','commercial','transformation','governance',
        } else 'other_scoped_domain'
        totals = domains.setdefault(domain, Counter())
        totals['attributes'] += 1
        linked = [by_id[oid] for oid in attr.observation_ids]
        active = [o for o in linked if o.affected_attribute == key
                  and o.observation_date == attr.last_observed_date and _current_managed(o, rows)]
        if attr.trust_state != 'trusted' or attr.contradiction_state != 'none' or not active:
            totals['review_required'] += 1
            continue
        totals['managed_current'] += 1
        for obs in active:
            if obs.observation_type != 'financial_metric_reported':
                continue
            for ref in obs.supporting_evidence_ids:
                row = rows[ref]
                try:
                    digests = fingerprints(row)
                except (KeyError, ValueError, InvalidOperation, TypeError):
                    continue
                # Reuse the existing typed comparator; no duplicate claim engine.
                check = compare(row, enterprise_id=model.enterprise_id, effective_model=model,
                                observations=observations, evidence=evidence)
                if check['disposition'] not in {'exact_claim_and_source_candidate','corroborating_claim_candidate'}:
                    continue
                k = (digests['claim_identity_sha256'],digests['claim_value_sha256'],digests['claim_source_sha256'] or '')
                typed[k] = digests
    receipt['domains'] = {k:dict(v) for k,v in sorted(domains.items())}
    receipt['typed_claims'] = [typed[k] for k in sorted(typed)]
    # Explicitly no claim contents, amounts, source locators, ACLs, raw data,
    # workspace ID, personal data, other-scope counts or stable session details.
    receipt['canonical_model_id'] = model.enterprise_id
    return receipt


@verified_service_read('package.inspect')
def inventory(enterprise_id, headers):
    return _receipt(*_slice(enterprise_id, headers))


@verified_service_read('package.inspect')
def reconcile(enterprise_id, candidates, headers):
    """Internal owner read service, not an unauthenticated API or import."""
    return _compare_scoped(_slice(enterprise_id, headers), candidates)


def _compare_scoped(scoped, candidates):
    # The caller MUST acquire the authorised slice and hold its authority
    # transaction before calling this pure comparison helper.
    record, model, obs, evidence = scoped
    if model is None or not obs or not evidence:
        return [{'disposition':'hold_missing_scoped_inventory','canonical_mutation_allowed':False,
                 'source_approval':False} for _ in candidates]
    # Exclude non-revision-qualified clauses from positive matching. A missing
    # match remains unresolved, never novelty or admission.
    rows = {e['evidence_id']:e for e in evidence}
    current_obs = [o for o in obs if _current_managed(o, rows)
                   and o.affected_attribute in model.attributes]
    results = []
    for candidate in candidates:
        result = compare(candidate, enterprise_id=model.enterprise_id, effective_model=model,
                         observations=obs, evidence=evidence)
        if result['disposition'] in {'exact_claim_and_source_candidate','corroborating_claim_candidate'}:
            matched = set(result['matched_observations'])
            if not matched or not matched <= {o.observation_id for o in current_obs}:
                result = {'disposition':'unresolved','reason':'Missing current revision-qualified support'}
        results.append({'disposition':result['disposition'],
                        'canonical_mutation_allowed':False,'source_approval':False})
    return results


def canvas_link(enterprise_id):
    if not isinstance(enterprise_id, str) or not re.fullmatch(ID_PATTERN, enterprise_id):
        raise ValueError('Invalid canonical binding')
    return '/digital-twins/' + enterprise_id + '/canvas#canonical-inventory'


def receipt_panel(enterprise_id, headers):
    """Owner-only minimal JSON receipt inside the existing private Canvas.

    No new HTTP dispatch, public route, credential, session or permission
    needed. A client may parse the named JSON on an already authorised page;
    the owner may download it. The file is still private workspace data.
    """
    from base64 import b64encode
    from html import escape
    try:
        receipt = inventory(enterprise_id, headers)
    except (PermissionError, ValueError, OSError, TypeError, KeyError):
        return ''
    serial = json.dumps(receipt, ensure_ascii=True, separators=(',', ':'))
    # JSON script element is inert, with HTML delimiter escaping even if the
    # persisted canonical identifier format is extended later.
    inert = serial.replace('<', '\\u003c').replace('>', '\\u003e').replace('&', '\\u0026')
    download = b64encode(serial.encode()).decode()
    counts = receipt['counts']
    return (
        '<section class="card" id="canonical-inventory"><h2>Canonical Twin inventory</h2>'
        '<p>Private, scoped read-only receipt. Not a complete Twin or Source-use approval.</p>'
        f'<p>{counts["scoped_model_attributes"]} model attributes · '
        f'{counts["scoped_observations"]} observations · {counts["scoped_evidence"]} evidence records · '
        f'{len(receipt["typed_claims"])} typed matching entries</p>'
        f'<p>{escape(receipt["state"])}</p>'
        f'<script type="application/json" id="canonical-twin-inventory-json">{inert}</script>'
        f'<details><summary>View private JSON</summary><pre style="white-space:pre-wrap;overflow-wrap:anywhere">{escape(serial)}</pre></details>'
        f'<p><a download="twin-inventory.json" href="data:application/json;base64,{download}">Download private inventory receipt (JSON)</a></p>'
        '</section>')
