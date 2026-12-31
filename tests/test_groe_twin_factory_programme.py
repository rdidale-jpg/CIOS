from dataclasses import replace
from datetime import date
import pytest

from cios.applications.flora.mundara_twin_certification import RequirementResult
from tools.research.groe_twin_research_strategy import TwinAssessment
from tools.research.groe_twin_factory_programme import (
    IndustryCommission, OwnerReadback, SubjectScope, assess_commission,
    reconcile_progress, scope_digest,
)

TODAY = date(2026, 12, 31)
IDS = ("identity", "economics")
IND = SubjectScope("industry", "industry", "commercial aviation", IDS)
AIR = SubjectScope("airline", "enterprise", "airline", IDS)
AIRPORT = SubjectScope("airport", "enterprise", "airport", IDS)
REF = SubjectScope("regulator", "reference", "regulator", IDS)
SCOPE = IndustryCommission("aviation", "test-reviewed-scope-v1", (IND, AIR, AIRPORT, REF))


def complete(key):
    return RequirementResult(key, "complete", ("test-only-evidence",),
                             True, True, True, True, True, True, True)


def readback(subject, *, closed=IDS, certified=False, revision="test-rev-1",
             changed=(), scope=SCOPE, current=TODAY):
    rows = tuple(complete(k) if k in closed else RequirementResult(k, "incomplete")
                 for k in subject.requirement_ids)
    return OwnerReadback(scope_digest(scope), current, revision, TwinAssessment(
        subject.subject_id, scope.sector, subject.requirement_ids, rows,
        current_certificate=certified, material_change_requirements=changed))


def report(values):
    return assess_commission(SCOPE, values, today=TODAY)


def test_missing_readbacks_are_unknown_not_zero_percent_or_certification():
    r = report({})
    assert r["aggregate"]["requirements_complete"] is None
    assert r["aggregate"]["requirements_applicable"] is None
    assert r["aggregate"]["subjects_unassessed"] == 4
    assert r["aggregate"]["enterprises_in_scope"] == 2
    assert not r["aggregate"]["industry_certified"]
    assert len(r["parallel_workset"]) == 4
    assert {m["kind"] for m in r["parallel_workset"]} == {"assess_requirement_inventory"}


def test_complete_industry_and_enterprises_researched_in_parallel():
    r = report({s.subject_id: readback(s, closed=("identity",)) for s in SCOPE.subjects})
    assert r["aggregate"]["requirements_complete"] == 4
    assert r["aggregate"]["requirements_applicable"] == 8
    assert {m["subject_id"] for m in r["parallel_workset"]} == {
        "industry", "airline", "airport", "regulator"}
    assert all(m["requirements"] == ["economics"] for m in r["parallel_workset"])
    assert not r["aggregate"]["industry_certified"]


def test_industry_waits_for_population_without_stopping_direct_research():
    r = report({IND.subject_id: readback(IND, certified=True),
                AIR.subject_id: readback(AIR, certified=True),
                AIRPORT.subject_id: readback(AIRPORT),
                REF.subject_id: readback(REF)})
    assert r["aggregate"]["enterprises_certified"] == 1
    assert r["aggregate"]["references_complete"] == 1
    assert r["aggregate"]["industry_certified"]  # existing separate issuer decision
    assert not r["aggregate"]["whole_commission_complete"]
    assert r["aggregate"]["commission_state"] == "waiting_for_participant_completion"
    assert any(m["subject_id"] == "airport" and
               m["kind"] == "request_independent_certification_review"
               for m in r["parallel_workset"])
    assert not any(m["subject_id"] == "regulator" for m in r["parallel_workset"])


def test_unissued_industry_review_waits_for_full_participant_scope():
    values = {IND.subject_id: readback(IND), AIR.subject_id: readback(AIR)}
    r = report(values)
    assert r["aggregate"]["industry_state"] == "waiting_for_participant_completion"
    assert not r["aggregate"]["industry_certified"]
    assert not any(m["subject_id"] == "industry" for m in r["parallel_workset"])


def test_all_requirements_pass_but_no_issuer_means_review_not_certification():
    values = {s.subject_id: readback(s, certified=s.kind == "enterprise")
              for s in SCOPE.subjects}
    r = report(values)
    assert r["aggregate"]["requirements_complete"] == 8
    assert r["aggregate"]["enterprises_certified"] == 2
    assert r["aggregate"]["industry_state"] == "ready_for_independent_review"
    assert not r["aggregate"]["industry_certified"]
    assert any(m["subject_id"] == "industry" and
               m["kind"] == "request_independent_certification_review"
               for m in r["parallel_workset"])
    values["industry"] = readback(IND, certified=True)
    assert report(values)["aggregate"]["industry_certified"]
    assert report(values)["aggregate"]["whole_commission_complete"]
    assert not report(values)["automatic_certification"]


@pytest.mark.parametrize("kind", ["wrong_scope", "stale", "wrong_identity", "missing_atom", "unverified"])
def test_invalid_owner_readback_cannot_count_as_complete(kind):
    value = readback(AIR, certified=True)
    if kind == "wrong_scope":
        value = replace(value, scope_digest="other")
    elif kind == "stale":
        value = replace(value, observed_on=date(2026, 12, 30))
    elif kind == "wrong_identity":
        value = replace(value, assessment=replace(value.assessment, subject_id="other"))
    elif kind == "missing_atom":
        value = replace(value, assessment=replace(value.assessment, results=value.assessment.results[:1]))
    else:
        value = replace(value, assessment=replace(value.assessment,
                        results=(replace(complete("identity"), source_eligible=False),
                                 complete("economics"))))
    r = report({"airline": value})
    assert r["aggregate"]["enterprises_certified"] == 0
    assert r["aggregate"]["requirements_complete"] is None


def test_changed_material_requirement_reopens_current_certificate():
    r = report({"airline": readback(AIR, certified=True, changed=("economics",))})
    airline = next(x for x in r["subjects"] if x["subject_id"] == "airline")
    assert airline["complete"] == 1
    assert airline["gap_ids"] == ("economics",)
    assert not airline["certified"]


def test_only_live_comparable_gap_closure_counts_exclusions_separate():
    old = report({"airline": readback(AIR, closed=("identity",)),
                  "airport": readback(AIRPORT, closed=("identity",))})
    na = RequirementResult("economics", "not_applicable", independently_reviewed=True,
                           non_applicability_reason="test justified", non_applicability_accepted=True)
    airport = readback(AIRPORT, revision="test-rev-2")
    airport = replace(airport, assessment=replace(airport.assessment,
                     results=(RequirementResult("identity", "incomplete"), na)))
    new = report({"airline": readback(AIR, revision="test-rev-2"), "airport": airport})
    assert reconcile_progress(old, new) == {
        "gaps_closed": 1, "requirements_reopened": 1,
        "new_non_applicable": 1, "subjects_without_comparable_readback": 2}
    assert reconcile_progress(new, new)["gaps_closed"] == 0


def test_unchanged_revision_and_changed_scope_cannot_generate_progress():
    old = report({"airline": readback(AIR, closed=("identity",))})
    new = report({"airline": readback(AIR)})
    with pytest.raises(ValueError, match="changed bound"):
        reconcile_progress(old, new)
    changed = replace(SCOPE, subjects=(IND, AIR, REF))
    with pytest.raises(ValueError, match="different scope"):
        reconcile_progress(old, assess_commission(changed, {}, today=TODAY))


def test_scope_digest_cannot_silently_remove_or_duplicate_participants():
    assert scope_digest(replace(SCOPE, subjects=tuple(reversed(SCOPE.subjects)))) == scope_digest(SCOPE)
    assert scope_digest(replace(SCOPE, subjects=(IND, AIR, REF))) != scope_digest(SCOPE)
    with pytest.raises(ValueError, match="duplicate"):
        scope_digest(replace(SCOPE, subjects=(IND, AIR, AIR)))
    with pytest.raises(ValueError, match="outside"):
        report({"unknown": readback(AIR)})
    with pytest.raises(ValueError, match="Invalid"):
        scope_digest(replace(SCOPE, subjects=(IND, replace(AIR, requirement_ids=("identity", "identity")))))
