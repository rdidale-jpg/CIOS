"""Isolated proof over actual existing public view and Financial owners."""
from copy import deepcopy
import json

import pytest

from cios.applications.flora import mundara_li1_evidence as li1, mundara_p61_economic_evidence as ons
from cios.applications.flora.research_intelligence import statement_sources
from cios.applications.flora.research_intelligence import source_lifecycle
from cios.applications.flora import mundara_views
from tools.research import groe_factory_calibration as proof


@pytest.fixture
def isolated(monkeypatch, tmp_path):
    monkeypatch.setenv("FLORA_DATA_DIR", str(tmp_path))
    # Explicit synthetic lifecycle pins solely for isolated regression.
    # The underlying numerical observations are existing repository facts.
    rows = { (doc[1], doc[6]) for batch in (li1, ons) for doc in batch.DOCUMENTS.values() }
    path = source_lifecycle.lifecycle_path()
    assert path.is_relative_to(tmp_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    def set_pins(pins):
        path.write_text(json.dumps(dict(schema_version="1.0", revisions=[
            dict(url=url, sha256=digest, lifecycle="current") for url, digest in sorted(pins)])))
    set_pins(rows)
    return rows, set_pins


def test_design_inventory_has_routes_art_and_honest_exceptions():
    rows = proof.design_inventory()
    assert len(rows) == 12 and len({row["industry"] for row in rows}) == 6
    assert all(row["views"] == ("landscape", "inside", "forces") for row in rows)
    for row in rows:
        assert row["artwork_registered"]
        artwork = mundara_views.artwork(row["art"])
        assert artwork[:4] == b"RIFF" and artwork[8:12] == b"WEBP"
    statuses = {r["slug"]: r for r in rows}
    assert statuses["lloyds"]["economics_detail"] and statuses["easyjet"]["economics_detail"]
    assert not statuses["natwest"]["economics_detail"] and not statuses["british-airways"]["economics_detail"]
    assert statuses["vodafonethree"]["disposition"].startswith("HOLD")


def test_reproducible_real_owner_cohort_and_independent_sector(isolated):
    before = proof.snapshot()
    assert proof.affected(before, proof.snapshot()) == []
    cohort = before["banking-h1-statutory-cohort-v1"]
    assert cohort["status"] == "candidate" and len(cohort["inputs"]) == 20
    current = {r["enterprise"]: r for r in cohort["result"]["observations"] if r["end"] == "2026-06-30"}
    assert current["Lloyds"]["pbt_gbp_m"] == "4293"
    assert current["NatWest"]["pbt_gbp_m"] == "4318"
    assert "not UK banking totals" in cohort["result"]["population"]
    airline = before["aviation-airline-revenue-cohort-v1"]
    assert airline["status"] == "hold" and airline["result"]["comparison"] is None
    assert airline["result"]["easyjet_only"]["passenger_growth_pct"] == "9.5"
    assert airline["result"]["easyjet_only"]["ancillary_growth_pct"] == "9.9"
    assert before["banking-ons-output-weight-v1"]["result"]["components"][0]["value"] == "38.8"
    air = before["aviation-ons-output-weight-v1"]["result"]
    assert next(c["value"] for c in air["components"] if c["label"] == "Air transport") == "1.8"
    assert "not the full aviation ecosystem" in air["note"]


@pytest.mark.parametrize("series,expected", [
    ("KZZ8", "banking-ons-output-weight-v1"),
    ("KZY4", "aviation-ons-output-weight-v1"),
])
def test_independent_sector_source_withdrawal_is_targeted(isolated, series, expected):
    pins, set_pins = isolated
    before = proof.snapshot()
    doc = ons.DOCUMENTS[series]
    set_pins(pins - {(doc[1], doc[6])})
    after = proof.snapshot()
    assert proof.affected(before, after) == [expected]
    assert after[expected]["status"] == "hold" and after[expected]["result"] is None


def test_easyjet_conflicting_source_holds_only_airline_candidate(isolated):
    pins, set_pins = isolated
    before = proof.snapshot()
    doc = li1.DOCUMENTS["li1-ezj-h126"]
    set_pins(pins | {(doc[1], "a" * 64)})
    after = proof.snapshot()
    key = "aviation-airline-revenue-cohort-v1"
    assert proof.affected(before, after) == [key]
    assert after[key]["result"] is None


def test_peer_source_withdrawal_suppresses_bank_comparison_only(isolated, monkeypatch):
    before = proof.snapshot()
    read = statement_sources._read
    def withdrawn(path):
        record = read(path)
        if path.name == "NWG-EDGAR-2026-H1.json":
            record = deepcopy(record)
            record["withdrawn"] = True
        return record
    monkeypatch.setattr(statement_sources, "_read", withdrawn)
    after = proof.snapshot()
    key = "banking-h1-statutory-cohort-v1"
    assert proof.affected(before, after) == [key]
    assert after[key]["result"] is None


def test_static_preview_has_all_journeys_and_no_script(tmp_path):
    from base64 import b64decode
    from html.parser import HTMLParser
    from tools.research.groe_factory_preview import build

    class Preview(HTMLParser):
        def __init__(self):
            super().__init__()
            self.ids, self.links, self.images = set(), [], []
        def handle_starttag(self, tag, attrs):
            attrs = dict(attrs)
            assert tag != "script"
            if "id" in attrs:
                assert attrs["id"] not in self.ids
                self.ids.add(attrs["id"])
            if tag == "a":
                self.links.append(attrs["href"])
            if tag == "img":
                self.images.append(attrs["src"])

    path = tmp_path / "preview.html"
    build(path)
    parser = Preview()
    parser.feed(path.read_text())
    assert len(parser.images) == 12
    for image in parser.images:
        assert image.startswith("data:image/webp;base64,")
        raw = b64decode(image.split(",", 1)[1], validate=True)
        assert raw[:4] == b"RIFF" and raw[8:12] == b"WEBP"
    assert all(link[1:] in parser.ids for link in parser.links if link.startswith("#"))
    assert len([link for link in parser.links if link.startswith("https://flora-current.onrender.com/")]) == 36
