"""II-2: isolated refresh-planning proof, not a live receiver or scheduler.

Events below are test stimuli representing a change already established by an
existing owner. They are NOT authentication, rights, admission, or an event
schema for production. No research payload becomes an industry fact.
"""
from dataclasses import dataclass
from typing import Literal

from cios.applications.flora import mundara_li1_evidence as li1
from cios.applications.flora import mundara_p61_economics as sector
from tools.research import groe_factory_calibration as calc


@dataclass(frozen=True)
class Stimulus:
    owner: Literal["owned-source-lifecycle", "public-statement-owner"]
    key: str


BANK = "banking-h1-statutory-cohort-v1"
AIR = "aviation-airline-revenue-cohort-v1"
BANK_SECTOR = "banking-ons-output-weight-v1"
AIR_SECTOR = "aviation-ons-output-weight-v1"
BANK_STATEMENTS = frozenset({
    "LBG-EDGAR-2026-H1", "LBG-EDGAR-2026-H1-POSITION",
    "NWG-EDGAR-2026-H1", "NWG-EDGAR-2026-H1-POSITION",
    # Existing issuer reporting-pack prerequisite in lloyds_financials.current.
    "lloyds-h1",
})


def _sector_urls(slug):
    _, _, included, checks, _ = sector.PARTITIONS[slug]
    children = set(included) | {series for parent, parts, _ in checks for series in (parent, *parts)}
    return frozenset(sector.batch.DOCUMENTS[series][1] for series in children)


def dependency_index():
    # Index the finite owner-defined inputs, not a prior successful output.
    # This preserves the recovery path after a candidate is held/withdrawn.
    indexed = {}
    def add(owner, keys, recipe):
        for key in keys:
            indexed.setdefault(Stimulus(owner, key), set()).add(recipe)
    add("owned-source-lifecycle", _sector_urls("banking"), BANK_SECTOR)
    add("owned-source-lifecycle", _sector_urls("aviation"), AIR_SECTOR)
    add("owned-source-lifecycle", (li1.DOCUMENTS["li1-ezj-h126"][1],), AIR)
    add("public-statement-owner", BANK_STATEMENTS, BANK)
    return {key: tuple(sorted(recipes)) for key, recipes in indexed.items()}


def plan(stimuli):
    """Bounded/coalesced invalidation, no scans of all enterprise snapshots."""
    stimuli = tuple(stimuli)
    if len(stimuli) > 64 or any(type(s) is not Stimulus for s in stimuli):
        raise ValueError("Unbounded or unsupported isolated stimulus")
    index = dependency_index()
    nominated, rejected = set(), []
    for s in dict.fromkeys(stimuli):
        if s.owner not in {"owned-source-lifecycle", "public-statement-owner"}:
            raise ValueError("Research/caller events cannot establish owner changes")
        if s not in index:
            rejected.append(s.key)
        nominated.update(index.get(s, ()))
    return tuple(sorted(nominated)), tuple(sorted(rejected))


def refresh(previous, stimuli):
    """Re-read only nominated existing owners. No caller-supplied values."""
    candidates, unmatched = plan(stimuli)
    runners = {
        BANK: calc.bank_comparison,
        AIR: calc.airline_comparison,
        BANK_SECTOR: lambda: calc.sector_context("banking"),
        AIR_SECTOR: lambda: calc.sector_context("aviation"),
    }
    if set(previous) != set(runners):
        raise ValueError("Incomplete candidate review snapshot")
    updated = dict(previous)
    for key in candidates:
        updated[key] = runners[key]()
    return dict(nominated=candidates, unmatched=unmatched,
                affected=tuple(calc.affected(previous, updated)), candidates=updated,
                authority="isolated analytical candidate only")
