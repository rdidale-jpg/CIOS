"""Gap-led build and change-led maintenance, using the existing certification owner.

This is a scheduler-facing planner, not an issuer or scheduler. Supply
authoritatively assessed requirements and current certificate readback from
the existing owners; research candidates never mark a twin certified. The
current certification implementation has no accepted issuer connected.
"""
from calendar import monthrange
from datetime import date
from dataclasses import dataclass
from cios.applications.flora.mundara_twin_certification import completion_blockers

@dataclass(frozen=True)
class TwinAssessment:
    subject_id: str
    sector: str
    requirement_ids: tuple
    results: tuple
    # Only from the certification owner. False for absent/unknown authority.
    current_certificate: bool = False
    last_change_review: date | None = None
    next_reporting_event: date | None = None
    material_change_requirements: tuple = ()
    # Configurable per twin/sector: one or three calendar months.
    change_review_months: int = 1


def add_months(day, months):
    n=day.year*12+day.month-1+months
    year, m=divmod(n,12)
    month=m+1
    return date(year,month,min(day.day,monthrange(year,month)[1]))


def plan(assessment, *, today):
    """Produce missions only for open requirements or changes due.

    All fields must come from a trusted owner snapshot, independent of a
    research manifest. Missing/invalid inventory commissions assessment,
    never a completeness score or a wholesale rebuild.
    """
    if type(assessment) is not TwinAssessment or type(today) is not date:
        raise ValueError("Existing owner assessment required")
    if (not assessment.subject_id or not assessment.sector
            or type(assessment.current_certificate) is not bool
            or type(assessment.change_review_months) is not int
            or assessment.change_review_months not in (1,3)):
        raise ValueError("Invalid research planning scope")
    if any(v is not None and type(v) is not date
           for v in (assessment.last_change_review,assessment.next_reporting_event)):
        raise ValueError("Invalid review dates")
    if assessment.last_change_review and assessment.last_change_review>today:
        raise ValueError("Future last review")
    blockers=completion_blockers(assessment.requirement_ids,assessment.results)
    disposition={"subject_id":assessment.subject_id,"sector":assessment.sector,
                 "automatic_certification":False,"missions":[]}
    inventory_error=any(":" not in b and b!="no_applicable_complete_requirement" for b in blockers)
    if inventory_error:
        return disposition|{"mode":"gap_assessment","missions":[{"kind":"assess_requirement_inventory"}]}
    known=set(assessment.requirement_ids)
    if (not isinstance(assessment.material_change_requirements,tuple)
            or any(not isinstance(k,str) or k not in known for k in assessment.material_change_requirements)):
        raise ValueError("Event targets unknown requirement")
    gaps=sorted({b.rsplit(":",1)[0] for b in blockers if ":" in b}
                | set(assessment.material_change_requirements))
    if gaps:
        return disposition|{"mode":"gap_closure","missions":[{"kind":"close_requirement_gaps","requirements":gaps}]}
    if blockers:
        return disposition|{"mode":"gap_assessment","missions":[{"kind":"assess_requirement_inventory"}]}
    if not assessment.current_certificate:
        # No further broad research merely to accumulate volume. Existing
        # certification authority may assess the complete current inventory.
        return disposition|{"mode":"certification_review","missions":[{"kind":"request_independent_certification_review"}]}
    missions=[]
    if not assessment.last_change_review or add_months(assessment.last_change_review,assessment.change_review_months)<=today:
        missions.append({"kind":"material_change_scan","since":assessment.last_change_review.isoformat() if assessment.last_change_review else None})
    if assessment.next_reporting_event and assessment.next_reporting_event<=today:
        missions.append({"kind":"financial_reporting_update","reporting_event":assessment.next_reporting_event.isoformat()})
    return disposition|{"mode":"maintenance","missions":missions}
