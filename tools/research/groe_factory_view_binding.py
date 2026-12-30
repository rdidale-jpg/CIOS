"""TD/II-3 isolated owner-read composition and invalidation proof.

No production interface, cache, canonical admission, rights, credentials or source
writes. Inputs are existing public owner *reads*, never research payloads.
Run in a temporary test data root. The stimuli represent test-only owner changes.
"""
from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha256
import json

from cios.applications.flora import (
    lloyds_financials as banks,
    mundara_li1_evidence as li1,
    mundara_twin_evidence as evidence,
)
from cios.applications.flora.financial_intelligence import public_statements
from tools.research import groe_factory_calibration as calc
from tools.research import groe_factory_refresh_proof as changes

LBG = "lloyds-economic-card-v1"
EZJ = "easyjet-economic-card-v1"
NWG = "natwest-economic-card-v1"
BA = "british-airways-economic-card-v1"
BANK, AIR, BANK_SECTOR, AIR_SECTOR = changes.BANK, changes.AIR, changes.BANK_SECTOR, changes.AIR_SECTOR
SLOTS = frozenset((LBG, EZJ, NWG, BA, BANK, AIR, BANK_SECTOR, AIR_SECTOR))
PUBLIC_ROWS = {
    LBG: ("lloyds", "li1-lbg-interest-income", "li1-lbg-q326",
          ("Underlying net interest income 9M 2026", "Underlying net interest income 9M 2025")),
    EZJ: ("easyjet", "li1-ezj-airline-revenue-mix", "li1-ezj-h126",
          ("Passenger revenue H1 FY26", "Passenger revenue H1 FY25",
           "Airline ancillary revenue H1 FY26", "Airline ancillary revenue H1 FY25")),
}
AUTHORITY = "isolated public owner-read review; not live admission"


def hold(slot, reason):
    return calc.receipt(slot, [], None, status="hold", reason=reason)


def _li1_card(slot, rows):
    slug, row_id, source_id, labels = PUBLIC_ROWS[slot]
    found = [r for r in rows if r["id"] == row_id]
    doc = li1.DOCUMENTS[source_id]
    if len(found) != 1 or found[0]["revision"] != doc[6]:
        return hold(slot, "Exact eligible owned Source revision unavailable")
    row = found[0]
    metrics = row["metrics"]
    if tuple(m["label"] for m in metrics) != labels or any(m["unit"] != "GBP million" for m in metrics):
        return hold(slot, "Selected public measurement contract differs")
    if any(not Decimal(str(m["value"])).is_finite() for m in metrics):
        return hold(slot, "Invalid public measurement")
    deps = [dict(id=row_id, locator=doc[1], revision=row["revision"], scope=row["perimeter"], period=row["period"])]
    return calc.receipt(slot, deps, dict(subject=slug, title=row["title"], explanation=row["summary"],
        scope=row["perimeter"], period=row["period"], measures=metrics, source_title=row["source_title"]))


def _natwest_card():
    # Independent enterprise card: loss of Lloyds must not suppress a valid
    # NatWest bridge. The retained POSITION revision owns income/cost/impairment
    # as well as capital; its withdrawal must suppress this bridge too.
    keys = ("peer_income", "peer_expenses", "peer_impairment", "pbt")
    expected = {key: "NWG-EDGAR-2026-H1" if key == "pbt" else "NWG-EDGAR-2026-H1-POSITION" for key in keys}
    retained = {}
    for line, fact in public_statements.statements(public_statements.statement_series(banks.NATWEST_SUBJECT)):
        if (line.metric in keys and line.source.source_id == expected[line.metric] and line.perimeter == banks.GROUP and str(line.period.start) == "2026-01-01"
            and str(line.period.end) == "2026-06-30"):
            retained.setdefault(line.metric, []).append((line, fact))
    if set(retained) != set(keys) or any(len(v) != 1 for v in retained.values()):
        return hold(NWG, "Exact complete NatWest statutory income bridge unavailable")
    rows = tuple(retained[key][0] for key in keys)
    if any(line.accounting_standard != "IFRS" or line.state != "actual" or line.period != rows[0][0].period for line, _ in rows):
        return hold(NWG, "Nonmatching NatWest actual reporting scope")
    amounts = banks.values(rows, monetary_bridge=True, basis=("Statutory",) * 4)
    if not amounts or amounts[0] <= 0 or sum(amounts[:3]) != amounts[3]:
        return hold(NWG, "Incomplete or unreconciled NatWest bridge")
    deps = [calc._line_input(line) for line, _ in rows]
    return calc.receipt(NWG, deps, dict(subject="natwest", title="How reported income becomes profit",
        explanation="Reported consolidated income less operating expenses and impairment reconciles to statutory profit before tax.",
        scope="NatWest Group · consolidated Group · IFRS statutory · six months ended 30 June 2026",
        period="2026-01-01/2026-06-30",
        measures=[dict(label=label, value=str(amount), unit="GBP million") for label, amount in
            zip(("Total income", "Operating expenses", "Impairment", "Profit before tax"), amounts, strict=True)]))


def dependency_index():
    index = {key: set(slots) for key, slots in changes.dependency_index().items()}
    for slot, (_, _, source_id, _) in PUBLIC_ROWS.items():
        index.setdefault(changes.Stimulus("owned-source-lifecycle", li1.DOCUMENTS[source_id][1]), set()).add(slot)
    for source in ("NWG-EDGAR-2026-H1", "NWG-EDGAR-2026-H1-POSITION"):
        index.setdefault(changes.Stimulus("public-statement-owner", source), set()).add(NWG)
    return {key: tuple(sorted(slots)) for key, slots in index.items()}


def _read(slots):
    results = {}
    # One existing-owner read supplies both the airline's exact card and its
    # analytical interpretation. No second data path or copy from the studio.
    names = tuple(slug for slug, needed in (
        ("lloyds", LBG in slots), ("easyjet", EZJ in slots or AIR in slots)) if needed)
    rows = evidence.published_evidence_many(names) if names else {}
    for slot, (slug, *_rest) in PUBLIC_ROWS.items():
        if slot in slots:
            results[slot] = _li1_card(slot, rows[slug])
    if AIR in slots:
        results[AIR] = calc.airline_from_owner_rows(rows["easyjet"])
    if NWG in slots:
        results[NWG] = _natwest_card()
    if BA in slots:
        results[BA] = hold(BA, "No approved like-for-like airline reporting binding in this proof")
    if BANK in slots:
        results[BANK] = calc.bank_comparison()
    if BANK_SECTOR in slots:
        results[BANK_SECTOR] = calc.sector_context("banking")
    if AIR_SECTOR in slots:
        results[AIR_SECTOR] = calc.sector_context("aviation")
    if set(results) != set(slots):
        raise ValueError("Incomplete slot selection")
    return results


def _stable_read(slots):
    # Adjacent readback detects changed receipts during the bounded review.
    # This is NOT a production atomic snapshot or concurrent transaction.
    first = _read(slots)
    second = _read(slots)
    if first != second:
        return {slot: hold(slot, "Owner read changed during review; retry whole nominated set") for slot in slots}
    return second


@dataclass(frozen=True)
class ReviewSnapshot:
    receipts: dict
    digest: str


def _snapshot(receipts):
    if set(receipts) != SLOTS:
        raise ValueError("Incomplete review snapshot")
    raw = json.dumps(receipts, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return ReviewSnapshot(receipts, sha256(raw.encode()).hexdigest())


def initial():
    return _snapshot(_stable_read(SLOTS))


def refresh(previous, stimuli):
    if type(previous) is not ReviewSnapshot or _snapshot(previous.receipts).digest != previous.digest:
        raise ValueError("Unverified review snapshot")
    stimuli = tuple(stimuli)
    if len(stimuli) > 64 or any(type(s) is not changes.Stimulus for s in stimuli):
        raise ValueError("Invalid isolated owner-change stimulus")
    index = dependency_index()
    selected, unmatched = set(), set()
    for stimulus in set(stimuli):
        if stimulus.owner not in {"owned-source-lifecycle", "public-statement-owner"}:
            raise ValueError("Research candidates cannot drive eligible view refresh")
        if stimulus not in index:
            unmatched.add(stimulus.key)
        selected.update(index.get(stimulus, ()))
    next_snapshot = _snapshot(previous.receipts | _stable_read(selected)) if selected else previous
    changed = tuple(calc.affected(previous.receipts, next_snapshot.receipts))
    return dict(snapshot=next_snapshot, nominated=tuple(sorted(selected)), changed=changed,
                unmatched=tuple(sorted(unmatched)), authority=AUTHORITY)
