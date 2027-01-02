"""Certification presentation and strict review preflight; no issuer or registry.

Existing public coverage, private inventory and research receipts cannot issue
certificates. No accepted certificate authority is connected in this increment.
The review helper is deliberately not an authorization or publication gate.
"""
from dataclasses import dataclass

METHOD = '/mundara/how-mundara-knows#twin-certification'


@dataclass(frozen=True)
class RequirementResult:
    requirement_id: str
    outcome: str
    evidence_revisions: tuple = ()
    verified: bool = False
    source_eligible: bool = False
    no_unresolved_material_contradiction: bool = False
    connected: bool = False
    operational: bool = False
    current: bool = False
    independently_reviewed: bool = False
    non_applicability_reason: str = ''
    non_applicability_accepted: bool = False


def completion_blockers(requirement_ids, results):
    """Preflight ONLY over an externally governed atomic requirement inventory.

    Calling code must establish the applicable schedule, identity, exact scope,
    current Source / model revisions, review authority and operational evidence.
    This function does not verify supplied references or issue a certificate.
    No count, evidence exhaustion, partial result or omitted requirement passes.
    """
    ids = tuple(requirement_ids)
    rows = tuple(results)
    if not ids or any(not isinstance(key, str) or not key.strip() for key in ids):
        return ('missing_or_invalid_requirement_inventory',)
    if len(ids) != len(set(ids)):
        return ('duplicate_requirement_inventory',)
    if any(not isinstance(row, RequirementResult) or not isinstance(row.requirement_id, str) for row in rows):
        return ('invalid_assessment',)
    by_id = {row.requirement_id: row for row in rows}
    if len(by_id) != len(rows) or set(by_id) != set(ids):
        return ('assessment_inventory_mismatch',)
    blockers = []
    for key in ids:
        row = by_id[key]
        if row.outcome == 'not_applicable':
            if not (isinstance(row.non_applicability_reason, str) and row.non_applicability_reason.strip()
                    and row.non_applicability_accepted is True and row.independently_reviewed is True):
                blockers.append(key + ':non_applicability_unreviewed')
        elif row.outcome != 'complete':
            blockers.append(key + ':incomplete')
        elif not (isinstance(row.evidence_revisions, tuple) and row.evidence_revisions
                  and all(isinstance(ref, str) and ref.strip() for ref in row.evidence_revisions)
                  and all(state is True for state in (row.verified, row.source_eligible,
                                                     row.no_unresolved_material_contradiction, row.connected, row.operational,
                                                     row.current, row.independently_reviewed))):
            blockers.append(key + ':assurance_incomplete')
    if not any(row.outcome == 'complete' for row in rows):
        blockers.append('no_applicable_complete_requirement')
    return tuple(blockers)


def directory_status(path=None):
    """Only the current separately accepted public certificate may mark a subject."""
    from .integration_certification import certified
    if not certified(path):
        return ''
    return ('<span class="twin-certification-current"><span class="twin-cert-mark" '
            'aria-hidden="true"></span> Certified Twin</span>')


def subject_status(path=None):
    return directory_status(path)


def mark_key():
    """Decorative legend example, not a certificate or per-subject status."""
    return '<span class="twin-cert-mark twin-cert-mark-key" data-twin-certification-legend="true" aria-hidden="true"></span>'


def discovery():
    """Compact Atlas status by the coverage strip, not an invented count."""
    from .integration_certification import armed, settings, certified, DENIED, SUPPRESS
    total=0
    if armed() and not SUPPRESS.get():
        try:
            plan,_,_=settings()
            total=sum(certified(t['path']) for t in plan['targets'])
        except DENIED:
            pass
    state=f'{total} Certified ' + ('Twin' if total==1 else 'Twins') if total else 'No certificates published yet'
    return ('<div id="twin-certification" class="atlas-certification">'
            f'<a href="{METHOD}">{mark_key()}'
            '<span class="atlas-certification-label">Certified Twins</span>'
            f'<span class="atlas-certification-state">{state}</span>'
            '</a></div>')


def explained():
    return ('<section id="twin-certification" aria-labelledby="twin-certification-heading">'
            '<h2 id="twin-certification-heading">Twin certification</h2>'
            '<p>A Certified Twin must be complete for its declared business or industry scope. Every applicable '
            'requirement must be supported by current, checked evidence, connected to the intelligence model, '
            'available in the relevant journey and independently reviewed. An incomplete area, missing evidence '
            'or unresolved material contradiction prevents certification. A genuine non-applicable requirement must be '
            'explicitly justified and reviewed.</p>'
            f'<dl><dt>{mark_key()} Certified Twin</dt><dd>Complete and independently reviewed. Certification is Groe’s own assurance, '
            'not external accreditation or endorsement by the organisation.</dd>'
            '<dt>Detailed Profile</dt><dd>Selected evidence across several relevant topics; not proof of completeness.</dd>'
            '<dt>Focused Profile</dt><dd>Selected evidence about a smaller set of topics.</dd>'
            '<dt>Ecosystem Reference</dt><dd>A verified identity and ecosystem role; not a complete profile.</dd></dl>'
            '<p>The trust mark beside a profile means a current accepted certification has been published. '
            'No mark simply means no current certificate is published for that profile.</p>'
            '<p>Industry and enterprise certification are separate. A material change or withdrawal requires review. '
            'New certifications will be announced only after an accepted decision; more research alone is not certification.</p></section>')
