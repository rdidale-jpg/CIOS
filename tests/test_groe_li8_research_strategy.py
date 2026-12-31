from datetime import date
from dataclasses import replace
from cios.applications.flora.mundara_twin_certification import RequirementResult
from tools.research.groe_twin_research_strategy import TwinAssessment, plan, add_months

TODAY=date(2026,12,30)
COMPLETE=RequirementResult("financial","complete",("rev",),True,True,True,True,True,True,True)
GAP=RequirementResult("operations","incomplete")
ALL=replace(COMPLETE,requirement_id="operations")
STATE=TwinAssessment("existing-twin","banking",("financial","operations"),(COMPLETE,GAP))

def test_uncertified_only_real_gaps_not_completed_fields():
    r=plan(STATE,today=TODAY)
    assert r["mode"]=="gap_closure" and r["missions"]==[{"kind":"close_requirement_gaps","requirements":["operations"]}]
    assert r["automatic_certification"] is False
    assert plan(replace(STATE,results=(COMPLETE,ALL)),today=TODAY)["mode"]=="certification_review"

def test_certified_monthly_or_quarterly_change_and_reporting_event():
    state=replace(STATE,results=(COMPLETE,ALL),current_certificate=True,last_change_review=date(2026,11,30),
                  next_reporting_event=TODAY)
    assert [m["kind"] for m in plan(state,today=TODAY)["missions"]]==["material_change_scan","financial_reporting_update"]
    state=replace(state,next_reporting_event=date(2027,1,30),change_review_months=3)
    assert plan(state,today=TODAY)=={"subject_id":"existing-twin","sector":"banking","automatic_certification":False,"mode":"maintenance","missions":[]}
    assert add_months(date(2026,1,31),1)==date(2026,2,28)

def test_material_change_reopens_only_affected_requirement():
    state=replace(STATE,results=(COMPLETE,ALL),current_certificate=True,
                  material_change_requirements=("operations",))
    assert plan(state,today=TODAY)["missions"]==[{"kind":"close_requirement_gaps","requirements":["operations"]}]
    assert plan(replace(state,requirement_ids=(),results=(),material_change_requirements=()),today=TODAY)["mode"]=="gap_assessment"
