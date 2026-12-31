"""Commission-level production planning over existing authoritative readbacks.

Pure, internal orchestration: no storage, credentials, network, publication,
admission, scheduling, or certification authority. A trusted owner-bound
caller must resolve the approved scope and authenticate exact current
assessment/certificate readbacks before use. Research submissions, public
directories and candidate package counts are NOT readbacks.

Use the existing per-twin planner and certificate preflight rather than
inventing a second completeness or issuance mechanism.
"""
from dataclasses import dataclass
from datetime import date
from hashlib import sha256
import json

from cios.applications.flora.mundara_twin_certification import completion_blockers
from tools.research.groe_twin_research_strategy import TwinAssessment, plan


@dataclass(frozen=True)
class SubjectScope:
    subject_id: str  # reviewed stable identity, never inferred from a route
    kind: str  # industry, enterprise, reference
    role: str
    requirement_ids: tuple
    # Atomic requirements, expanded and approved before commissioning.
    # Each ID must be resolved to the exact applicable schedule by the caller.


@dataclass(frozen=True)
class IndustryCommission:
    sector: str
    scope_version: str
    subjects: tuple
    # Scope version includes geography, role/participant census, materiality,
    # perimeter and atomic requirement definitions in the approved owner record.


@dataclass(frozen=True)
class OwnerReadback:
    scope_digest: str
    observed_on: date
    revision: str  # exact owner assessment/evidence/model/native revision binding
    assessment: TwinAssessment
    # current_certificate in assessment is supplied only by the existing
    # certificate owner, valid for this exact scope/inventory/readback revision.
    # No issuer is connected today. Never accept flags from research.


def _nonblank(value):
    return type(value) is str and bool(value.strip()) and value == value.strip()


def _identifiers(values):
    return (type(values) is tuple and bool(values)
            and all(_nonblank(x) for x in values)
            and len(set(values)) == len(values))


def scope_digest(commission):
    if (type(commission) is not IndustryCommission
            or not _nonblank(commission.sector)
            or not _nonblank(commission.scope_version)
            or type(commission.subjects) is not tuple
            or not commission.subjects):
        raise ValueError("Explicit approved industry scope required")
    ids = set()
    rows = []
    kinds = []
    for subject in commission.subjects:
        if (type(subject) is not SubjectScope
                or not _nonblank(subject.subject_id)
                or subject.subject_id in ids
                or subject.kind not in ("industry", "enterprise", "reference")
                or not _nonblank(subject.role)
                or not _identifiers(subject.requirement_ids)):
            raise ValueError("Invalid or duplicate commissioning subject")
        ids.add(subject.subject_id)
        kinds.append(subject.kind)
        rows.append((subject.subject_id, subject.kind, subject.role,
                     sorted(subject.requirement_ids)))
    if kinds.count("industry") != 1 or "enterprise" not in kinds:
        raise ValueError("One industry and explicit full enterprises required")
    raw = json.dumps([commission.sector, commission.scope_version, sorted(rows)],
                     ensure_ascii=False, separators=(",", ":")).encode()
    return sha256(raw).hexdigest()


def _unassessed(subject, reason):
    return {"subject_id": subject.subject_id, "kind": subject.kind,
            "state": "unassessed", "revision": None, "complete": None,
            "applicable": None, "closed_ids": (), "gap_ids": (),
            "non_applicable_ids": (), "certified": False,
            "missions": [{"kind": "assess_requirement_inventory", "reason": reason}]}


def _subject_progress(subject, readback, digest, sector, today):
    if readback is None:
        return _unassessed(subject, "owner_readback_missing")
    if (type(readback) is not OwnerReadback
            or readback.scope_digest != digest
            or type(readback.observed_on) is not date
            or readback.observed_on != today
            or not _nonblank(readback.revision)
            or type(readback.assessment) is not TwinAssessment):
        return _unassessed(subject, "scope_or_current_readback_unverified")
    state = readback.assessment
    if (state.subject_id != subject.subject_id or state.sector != sector
            or not _identifiers(state.requirement_ids)
            or set(state.requirement_ids) != set(subject.requirement_ids)):
        return _unassessed(subject, "owner_inventory_mismatch")
    try:
        blockers = completion_blockers(state.requirement_ids, state.results)
    except (ValueError, TypeError):
        return _unassessed(subject, "invalid_owner_assessment")
    if any(":" not in item and item != "no_applicable_complete_requirement"
           for item in blockers):
        return _unassessed(subject, "invalid_owner_assessment")
    try:
        next_work = plan(state, today=today)
    except (ValueError, TypeError):
        return _unassessed(subject, "invalid_owner_assessment")
    gaps = {item.rsplit(":", 1)[0] for item in blockers if ":" in item}
    gaps.update(state.material_change_requirements)
    # An approved non-applicable requirement is excluded, never credited as
    # a gap closed. A reopened requirement is applicable again until reviewed.
    na = {r.requirement_id for r in state.results
          if r.outcome == "not_applicable" and r.requirement_id not in gaps}
    closed = {r.requirement_id for r in state.results
              if r.outcome == "complete" and r.requirement_id not in gaps}
    applicable = len(subject.requirement_ids) - len(na)
    if not applicable:
        return _unassessed(subject, "no_applicable_complete_requirement")
    ready = not blockers and not gaps and len(closed) == applicable
    certified = (ready and subject.kind != "reference"
                 and state.current_certificate is True)
    if certified:
        status = "certified"
    elif ready and subject.kind == "reference":
        status = "reference_complete"
    elif ready:
        status = "ready_for_independent_review"
    else:
        status = "gaps"
    missions = next_work["missions"]
    if subject.kind == "reference":
        # A reference meets the approved industry role requirement; it is not
        # a Certified Enterprise Twin. Never request enterprise issuance for it.
        missions = [m for m in missions
                    if m["kind"] != "request_independent_certification_review"]
    return {"subject_id": subject.subject_id, "kind": subject.kind, "state": status,
            "revision": readback.revision, "complete": len(closed),
            "applicable": applicable, "closed_ids": tuple(sorted(closed)),
            "gap_ids": tuple(sorted(gaps)), "non_applicable_ids": tuple(sorted(na)),
            "certified": certified, "missions": missions}


def assess_commission(commission, readbacks, *, today):
    """Reconcile whole-scope current progress, never a research throughput KPI.

    Callable only within an already authorized owner's boundary. Returned
    subject identities, revisions and gap IDs are INTERNAL. The aggregate
    projection is separate. Missing readback is unknown, not 0% or complete.
    """
    digest = scope_digest(commission)
    if type(today) is not date or type(readbacks) is not dict:
        raise ValueError("Exact owner readbacks required")
    if set(readbacks) - {s.subject_id for s in commission.subjects}:
        raise ValueError("Readback outside approved commission")
    rows = [_subject_progress(s, readbacks.get(s.subject_id), digest,
                             commission.sector, today) for s in commission.subjects]
    rows.sort(key=lambda r: ({"enterprise": 0, "reference": 1, "industry": 2}[r["kind"]],
                             r["subject_id"]))
    industry = next(r for r in rows if r["kind"] == "industry")
    enterprises = [r for r in rows if r["kind"] == "enterprise"]
    references = [r for r in rows if r["kind"] == "reference"]
    population_ready = (all(r["certified"] for r in enterprises)
                        and all(r["state"] == "reference_complete" for r in references))
    # The industry has independent requirements. Do not promote enterprise
    # counts into industry certification, or allow a current-looking industry
    # receipt to conceal an incomplete whole-programme participant population.
    issuer_current = industry["certified"]
    if not population_ready and industry["state"] == "ready_for_independent_review":
        industry["state"] = "waiting_for_participant_completion"
        industry["missions"] = [m for m in industry["missions"]
                                if m["kind"] != "request_independent_certification_review"]
    # The production commission is intentionally stronger than the separate
    # industry certificate. Inform the operator of an incomplete participant
    # population without claiming to revoke an independently accepted seal.
    programme_complete = issuer_current and population_ready
    known = all(row["applicable"] is not None for row in rows)
    # Do not round percentages; show exact numerator/denominator; unknown
    # participant scope blocks aggregate assessment.
    aggregate = {
        "enterprises_certified": sum(r["certified"] for r in enterprises),
        "enterprises_in_scope": len(enterprises),
        "references_complete": sum(r["state"] == "reference_complete" for r in references),
        "references_in_scope": len(references),
        "subjects_unassessed": sum(r["state"] == "unassessed" for r in rows),
        "requirements_complete": sum(r["complete"] for r in rows) if known else None,
        "requirements_applicable": sum(r["applicable"] for r in rows) if known else None,
        "industry_certified": issuer_current,
        "industry_state": industry["state"],
        "whole_commission_complete": programme_complete,
        "commission_state": ("complete" if programme_complete else
                             "waiting_for_participant_completion" if issuer_current
                             else industry["state"]),
    }
    # Build one parallel workset across the entire industry; direct industry
    # research does not wait for every enterprise. Existing owner gates still
    # control scheduling, independent review and any output publication.
    missions = [{"subject_id": r["subject_id"], "subject_kind": r["kind"], **m}
                for r in rows for m in r["missions"]]
    return {"scope_digest": digest, "observed_on": today, "subjects": rows,
            "aggregate": aggregate, "parallel_workset": missions,
            "automatic_certification": False}


def reconcile_progress(before, after):
    """Exact closed and reopened gaps from two comparable owner readbacks.

    No number is returned for subjects without both assessed inventories.
    Changes in non-applicability are separate from research closures. A changed
    result with unchanged bound revision is invalid readback, not a gain.
    """
    if (before["scope_digest"] != after["scope_digest"]
            or before["observed_on"] > after["observed_on"]):
        raise ValueError("Cannot compare different scope or reversed observations")
    old = {r["subject_id"]: r for r in before["subjects"]}
    new = {r["subject_id"]: r for r in after["subjects"]}
    if set(old) != set(new):
        raise ValueError("Cannot compare different populations")
    totals = {"gaps_closed": 0, "requirements_reopened": 0,
              "new_non_applicable": 0, "subjects_without_comparable_readback": 0}
    for key in old:
        a, b = old[key], new[key]
        if a["applicable"] is None or b["applicable"] is None:
            totals["subjects_without_comparable_readback"] += 1
            continue
        ac, bc = set(a["closed_ids"]), set(b["closed_ids"])
        ag, bg = set(a["gap_ids"]), set(b["gap_ids"])
        an, bn = set(a["non_applicable_ids"]), set(b["non_applicable_ids"])
        if (ac, ag, an) != (bc, bg, bn) and a["revision"] == b["revision"]:
            raise ValueError("Changed result without changed bound owner revision")
        totals["gaps_closed"] += len(ag & bc)
        totals["requirements_reopened"] += len(ac & bg)
        totals["new_non_applicable"] += len(bn - an)
    return totals
