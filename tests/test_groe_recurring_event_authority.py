"""Real RSA verification fixture, no production event or write."""
from copy import deepcopy
import pytest
from cios.applications.flora import integration_attestation as att
from tests.test_groe_li6_keyless import keyless, bundle, isolated, authority, provider


def payload(keyless):
    p,token,_=keyless
    p=deepcopy(p)
    p["review"]["fact_lane"]="structured"
    return p,token


def verify(p,token,**claims):
    return att.verify(token(p,**claims), p["review"],p["queue"],p["offer"])


def test_schedule_disabled_by_default(keyless,monkeypatch):
    monkeypatch.delenv(att.SCHEDULE_ENV,raising=False)
    p,t=payload(keyless)
    with pytest.raises(att.AttestationHold):
        verify(p,t,event_name="schedule")
    assert verify(p,t,event_name="workflow_dispatch").event=="workflow_dispatch"


def test_exact_scheduled_proposal_and_separate_delivery_mode(keyless,monkeypatch):
    p,t=payload(keyless)
    monkeypatch.setenv(att.SCHEDULE_ENV,"proposal")
    proof=verify(p,t,event_name="schedule")
    assert proof.event=="schedule" and proof.scheduled_authority=="proposal"
    proof.check("review",p["review"])
    p["offer"]=None
    with pytest.raises(att.AttestationHold):
        verify(p,t,event_name="schedule")
    monkeypatch.setenv(att.SCHEDULE_ENV,"deliver")
    with pytest.raises(att.AttestationHold):
        proof.check("review",p["review"])
    assert verify(p,t,event_name="schedule").scheduled_authority=="deliver"
    for event in ("push","pull_request","workflow_call"):
        with pytest.raises(att.AttestationHold):
            verify(p,t,event_name=event)


def test_scheduled_delivery_cannot_offer_or_use_old_lane_or_foreign_reviewer(keyless,monkeypatch):
    p,t=payload(keyless)
    monkeypatch.setenv(att.SCHEDULE_ENV,"deliver")
    with pytest.raises(att.AttestationHold):
        verify(p,t,event_name="schedule")
    p["offer"]=None
    with pytest.raises(att.AttestationHold):
        verify(p,t,event_name="schedule",job_workflow_sha="f"*40)
    p["review"].pop("fact_lane")
    with pytest.raises(att.AttestationHold):
        verify(p,t,event_name="schedule")
