"""Proof of public owner-read composition, targeted invalidation and recovery."""
from copy import deepcopy

import pytest
from cios.applications.flora import mundara_li1_evidence as li1, mundara_p61_economic_evidence as ons
from cios.applications.flora.research_intelligence import statement_sources
from tools.research import groe_factory_view_binding as binding
from tools.research.groe_factory_refresh_proof import Stimulus
from tests.test_groe_factory_calibration import isolated


def test_complete_view_review_uses_existing_read_owners(isolated):
    before = binding.initial()
    r = before.receipts
    assert set(r) == binding.SLOTS
    assert r[binding.LBG]["result"]["measures"][0]["value"] == 11084
    assert [m["value"] for m in r[binding.EZJ]["result"]["measures"]] == [2361,2156,1075,978]
    assert [m["value"] for m in r[binding.NWG]["result"]["measures"]] == ["8862","-4121","-423","4318"]
    assert r[binding.BA]["result"] is None
    assert r[binding.AIR]["result"]["comparison"] is None
    assert r[binding.AIR]["inputs"][0]["revision"] == r[binding.EZJ]["inputs"][0]["revision"]
    assert before == binding.initial()


@pytest.mark.parametrize("key,slots", [
    ("li1-lbg-q326", {binding.LBG}),
    ("li1-ezj-h126", {binding.EZJ,binding.AIR}),
])
def test_source_withdrawal_and_recovery(key,slots,isolated):
    pins, set_pins = isolated
    before = binding.initial()
    doc = li1.DOCUMENTS[key]
    s = Stimulus("owned-source-lifecycle",doc[1])
    set_pins(pins - {(doc[1],doc[6])})
    outcome = binding.refresh(before,[s,s])
    assert set(outcome["nominated"]) == set(outcome["changed"]) == slots
    after = outcome["snapshot"]
    for slot in slots:
        assert after.receipts[slot]["status"] == "hold" and after.receipts[slot]["result"] is None
    for slot in binding.SLOTS-slots:
        assert after.receipts[slot] is before.receipts[slot]
    assert binding.refresh(after,[s])["changed"] == ()
    set_pins(pins)
    recovered = binding.refresh(after,[s])
    assert recovered["snapshot"] == before


def test_natwest_standalone_and_industry_react_to_correct_granularity(isolated,monkeypatch):
    before=binding.initial()
    real=statement_sources._read
    def withdrawn(path):
        record=real(path)
        if path.name=="NWG-EDGAR-2026-H1.json":
            record=deepcopy(record);record["withdrawn"]=True
        return record
    monkeypatch.setattr(statement_sources,"_read",withdrawn)
    s=Stimulus("public-statement-owner","NWG-EDGAR-2026-H1")
    after=binding.refresh(before,[s])
    assert set(after["changed"])=={binding.NWG,binding.BANK}
    assert after["snapshot"].receipts[binding.NWG]["result"] is None
    assert after["snapshot"].receipts[binding.BANK]["result"] is None
    monkeypatch.setattr(statement_sources,"_read",real)
    assert binding.refresh(after["snapshot"],[s])["snapshot"]==before


def test_lloyds_and_independent_sector_do_not_invalidate_natwest_card(isolated,monkeypatch):
    before=binding.initial()
    real=statement_sources._read
    def withdrawn(path):
        record=real(path)
        if path.name=="LBG-EDGAR-2026-H1-POSITION.json":
            record=deepcopy(record);record["withdrawn"]=True
        return record
    monkeypatch.setattr(statement_sources,"_read",withdrawn)
    after=binding.refresh(before,[Stimulus("public-statement-owner","LBG-EDGAR-2026-H1-POSITION")])
    assert after["nominated"]==after["changed"]==(binding.BANK,)
    assert after["snapshot"].receipts[binding.NWG] is before.receipts[binding.NWG]
    pins,set_pins=isolated
    doc=ons.DOCUMENTS["KZY4"]
    set_pins(pins-{(doc[1],doc[6])})
    after=binding.refresh(after["snapshot"],[Stimulus("owned-source-lifecycle",doc[1])])
    assert after["nominated"]==after["changed"]==(binding.AIR_SECTOR,)


def test_shared_airline_read_and_instability_holds_entire_nominated_set(isolated,monkeypatch):
    before=binding.initial()
    real=binding.evidence.published_evidence_many
    calls=[]
    def changed(names):
        calls.append(names)
        result=real(names)
        if len(calls)==2:
            result["easyjet"]=tuple(r for r in result["easyjet"] if r["id"]!="li1-ezj-airline-revenue-mix")
        return result
    monkeypatch.setattr(binding.evidence,"published_evidence_many",changed)
    s=Stimulus("owned-source-lifecycle",li1.DOCUMENTS["li1-ezj-h126"][1])
    after=binding.refresh(before,[s])
    assert calls==[("easyjet",),("easyjet",)]
    for slot in (binding.EZJ,binding.AIR):
        assert after["snapshot"].receipts[slot]["result"] is None
        assert "changed during review" in after["snapshot"].receipts[slot]["reason"]
    assert after["snapshot"].receipts[binding.LBG] is before.receipts[binding.LBG]


def test_no_candidate_payload_or_forged_prior_snapshot(isolated):
    prior=binding.initial()
    with pytest.raises(ValueError):
        binding.refresh(prior,[Stimulus("research-dot","candidate")])
    with pytest.raises(ValueError):
        binding.refresh(prior,[{"owner":"owned-source-lifecycle","key":"x","value":42}])
    with pytest.raises(ValueError):
        binding.refresh(prior,[Stimulus("owned-source-lifecycle","x")]*65)
    forged=deepcopy(prior)
    forged.receipts[binding.BA]["result"]={"value":42}
    with pytest.raises(ValueError):
        binding.refresh(forged,[])
    result=binding.refresh(prior,[Stimulus("owned-source-lifecycle","unrelated")])
    assert result["snapshot"] is prior and result["changed"]==()

def test_position_revision_owns_both_bank_context_and_natwest_bridge(isolated,monkeypatch):
    before=binding.initial()
    real=statement_sources._read
    def withdrawn(path):
        record=real(path)
        if path.name=="NWG-EDGAR-2026-H1-POSITION.json":
            record=deepcopy(record);record["withdrawn"]=True
        return record
    monkeypatch.setattr(statement_sources,"_read",withdrawn)
    after=binding.refresh(before,[Stimulus("public-statement-owner","NWG-EDGAR-2026-H1-POSITION")])
    assert set(after["nominated"])==set(after["changed"])=={binding.NWG,binding.BANK}
    assert after["snapshot"].receipts[binding.NWG]["result"] is None


def test_owner_assurance_demo_has_real_scenario_receipts_and_no_live_dependency(tmp_path):
    import json
    from tools.research.groe_factory_binding_demo import build
    html=tmp_path/"assurance.html"
    receipt=tmp_path/"receipt.json"
    build(html,receipt)
    text=html.read_text()
    assert "<iframe" not in text and "<script" not in text
    assert text.count('data-scenario=')==5
    assert text.count('data-slot=')==40
    assert all(token not in text for token in ("__INPUTS__","__OPTIONS__","__SECTIONS__","__SELECTORS__"))
    r=json.loads(receipt.read_text())
    assert r["checks"]==dict(repeated_withdrawal_changed=[],restored_exact_baseline=True)
    scenarios=r["scenarios"]
    assert scenarios["baseline"]["digest"]==scenarios["restored"]["digest"]
    for scenario,expected in [("airline",{binding.EZJ,binding.AIR}),("bank",{binding.NWG,binding.BANK}),("sector",{binding.AIR_SECTOR})]:
        assert set(scenarios[scenario]["changed"])==expected
        for slot in expected:
            assert scenarios[scenario]["receipts"][slot]["result"] is None
    assert scenarios["baseline"]["receipts"][binding.BA]["result"] is None
