"""Exercise targeted existing-owner reads in a temporary store."""
from copy import deepcopy
import pytest
from cios.applications.flora import mundara_li1_evidence as li1
from cios.applications.flora import mundara_p61_economic_evidence as ons
from cios.applications.flora.research_intelligence import statement_sources
from tools.research import groe_factory_calibration as calc, groe_factory_refresh_proof as refresh
from tests.test_groe_factory_calibration import isolated


def source(doc):
    return refresh.Stimulus("owned-source-lifecycle", doc[1])


def test_withdrawal_and_recovery_are_coalesced_and_targeted(isolated, monkeypatch):
    pins, set_pins = isolated
    before = calc.snapshot()
    doc = ons.DOCUMENTS["KZZ8"]
    s = source(doc)
    original = calc.sector_context
    called = []
    def context(slug):
        called.append(slug)
        return original(slug)
    def unexpected():
        raise AssertionError("Unrelated cohort read")
    monkeypatch.setattr(calc, "sector_context", context)
    monkeypatch.setattr(calc, "airline_comparison", unexpected)
    monkeypatch.setattr(calc, "bank_comparison", unexpected)
    set_pins(pins - {(doc[1], doc[6])})
    out = refresh.refresh(before, [s, s])
    assert called == ["banking"]
    assert out["affected"] == (refresh.BANK_SECTOR,)
    assert out["candidates"][refresh.BANK_SECTOR]["result"] is None
    assert out["candidates"][refresh.AIR] is before[refresh.AIR]
    repeat = refresh.refresh(out["candidates"], [s])
    assert repeat["affected"] == ()
    set_pins(pins)
    recovered = refresh.refresh(repeat["candidates"], [s])
    assert recovered["affected"] == (refresh.BANK_SECTOR,)
    assert recovered["candidates"][refresh.BANK_SECTOR] == before[refresh.BANK_SECTOR]


def test_lifecycle_conflict_withholds_airline_without_cross_sector_read(isolated):
    pins, set_pins = isolated
    before = calc.snapshot()
    doc = li1.DOCUMENTS["li1-ezj-h126"]
    set_pins(pins | {(doc[1], "a"*64)})
    out = refresh.refresh(before, [source(doc)])
    assert out["nominated"] == out["affected"] == (refresh.AIR,)
    assert out["candidates"][refresh.AIR]["result"] is None
    assert out["candidates"][refresh.BANK_SECTOR] == before[refresh.BANK_SECTOR]


def test_existing_statement_withdrawal_and_recovery(isolated, monkeypatch):
    before = calc.snapshot()
    read = statement_sources._read
    def withdrawn(path):
        record = read(path)
        if path.name == "NWG-EDGAR-2026-H1.json":
            record = deepcopy(record)
            record["withdrawn"] = True
        return record
    monkeypatch.setattr(statement_sources, "_read", withdrawn)
    s = refresh.Stimulus("public-statement-owner", "NWG-EDGAR-2026-H1")
    out = refresh.refresh(before, [s])
    assert out["affected"] == (refresh.BANK,)
    assert out["candidates"][refresh.BANK]["status"] == "hold"
    monkeypatch.setattr(statement_sources, "_read", read)
    again = refresh.refresh(out["candidates"], [s])
    assert again["candidates"] == before


def test_research_event_never_nominates_a_live_or_candidate_result(isolated):
    before = calc.snapshot()
    with pytest.raises(ValueError):
        refresh.refresh(before, [refresh.Stimulus("research-dot", "R51-EZJ-01")])
    with pytest.raises(ValueError):
        refresh.refresh(before, [dict(owner="owned-source-lifecycle", key="anything", value=7)])
    with pytest.raises(ValueError):
        refresh.refresh(before, [source(ons.DOCUMENTS["KZZ8"])]*65)
    unmatched = refresh.refresh(before, [refresh.Stimulus("owned-source-lifecycle", "unrelated")])
    assert unmatched["nominated"] == unmatched["affected"] == ()
    assert unmatched["candidates"] == before
