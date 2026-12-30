"""Offline Groe Living Twin Factory proof. No live submission or model writes.

The caller must use an isolated data root. Existing public read owners supply
all numbers; this module creates review candidates and deterministic dependency
receipts, never an industry or certification record. Do not invoke on production.
"""
from __future__ import annotations

from decimal import Decimal
from hashlib import sha256
import json

from cios.applications.flora import (
    lloyds_financials as banks, mundara_experience as native,
    mundara_li1_evidence as li1, mundara_p61_economics as sector,
    mundara_twin_evidence as evidence, mundara_views as views,
)

# Proposed view roles, not canonical identity mappings. Art is the existing
# approved visual vocabulary; generic sector scenes are explicitly conceptual.
FAMILIES = (
    ("banking", "Banking", ("Funding", "Lending and payments", "Risk and control", "Returns"),
     ("lloyds", "natwest"), ("bank-cutaway", "p54-natwest"),
     ("What changed in funding mix and cost?", "Which income and credit measures reconcile?", "What is the measured effect of technology on service and costs?")),
    ("aviation", "Aviation", ("Demand and booking", "Fleet and crew", "Airport and passenger service", "Airline economics"),
     ("easyjet", "british-airways"), ("airport-cutaway", "p54-british-airways"),
     ("How do fares and capacity affect returns?", "Which costs and reliability measures changed?", "What is delivered rather than proposed?")),
    ("central-government", "Central Government", ("Remit and policy", "Funding and spend", "Service delivery", "Accountability"),
     ("defra", "hmrc"), ("p55-ref-defra", "warm-government"),
     ("Which body owns the outcome?", "How does outturn compare with the authorised budget?", "Which service outcomes are evidenced?")),
    ("energy", "Energy and Utilities", ("Energy production", "Transmission and distribution", "Service and reliability", "Investment and regulation"),
     ("national-grid", "sse"), ("p55-ref-grid", "energy"),
     ("Which network or activity is regulated?", "How does actual investment compare with allowed spend?", "Which reliability outcomes were delivered?")),
    ("technology", "Technology", ("Design and development", "Platform and services", "Routes to market", "Revenue and reinvestment"),
     ("arm", "microsoft"), ("p55-ref-arm", "warm-technology"),
     ("What is sold and on what commercial basis?", "Which deployments and customer relationships are evidenced?", "How do licence and service economics differ?")),
    ("telecommunications", "Telecommunications", ("Network investment", "Wholesale and access", "Retail and enterprise service", "Performance and returns"),
     ("bt", "vodafonethree"), ("p55-ref-bt", "warm-telecom"),
     ("What is the current legal and reporting perimeter?", "Which network capacity and adoption measures are comparable?", "Which service and investment outcomes are evidenced?")),
)


def design_inventory():
    """Resolve proposed visual subjects to native presentation only."""
    result = []
    for industry, title, stages, slugs, art, questions in FAMILIES:
        for slug, scene in zip(slugs, art, strict=True):
            matches = [(p, place) for p, place in native.PLACES.items()
                       if p.endswith('/' + slug) and place.enterprise]
            if len(matches) != 1:
                result.append(dict(industry=industry, slug=slug, disposition="HOLD: ambiguous or missing native route"))
                continue
            path, place = matches[0]
            route = '/mundara/art/' + scene
            # Do not create a cross-industry native alias or infer ownership.
            parent_matches = place.parent.endswith('/' + industry)
            valid = tuple(view for view in ('landscape', 'inside', 'forces')
                          if native.valid_topic(path, view, None))
            result.append(dict(industry=industry, family=title, slug=slug, title=place.title,
                               path=path, native_parent=place.parent, art=route,
                               artwork_registered=route in views.ART_ROUTES, views=valid,
                               economics_detail=native.valid_topic(path, 'inside', 'economics'),
                               conceptual_stages=stages, questions=questions,
                               disposition="review" if parent_matches else "HOLD: proposed family differs from native parent"))
    return result


def receipt(key, inputs, result, *, status="candidate", reason=None):
    """Hash a bounded result with its exact inputs; no persistent ledger."""
    payload = dict(recipe=key, status=status, reason=reason, inputs=inputs, result=result)
    encoded = json.dumps(payload, sort_keys=True, separators=(',', ':'), allow_nan=False)
    return payload | dict(digest=sha256(encoded.encode()).hexdigest())


def bank_comparison():
    """Reuse the existing compatible statutory financial comparison owner."""
    key = "banking-h1-statutory-cohort-v1"
    cohort = banks.comparable_position_periods(banks.current(include_position=True))
    if set(cohort) != {"Lloyds", "NatWest"}:
        return receipt(key, [], None, status="hold", reason="Complete, comparable current H1 source data unavailable")
    output, inputs = [], []
    for name in ("Lloyds", "NatWest"):
        history, capital, _ = cohort[name]
        for rows, amounts in history:
            first = rows[0][0]
            output.append(dict(enterprise=name, start=str(first.period.start), end=str(first.period.end),
                               reporting_scope=first.perimeter, basis="IFRS statutory",
                               income_gbp_m=str(amounts[0]), expense_gbp_m=str(amounts[1]),
                               impairment_gbp_m=str(amounts[2]), pbt_gbp_m=str(amounts[3]),
                               expense_to_income_pct=str(round(-amounts[1] / amounts[0] * 100, 1))))
            for line, _ in rows:
                inputs.append(_line_input(line))
        # Capital is a prerequisite to the owner-approved comparison.
        # Include its revision dependency, but do not treat stocks as flows.
        inputs.extend(_line_input(line) for line, _ in capital)
    return receipt(key, inputs, dict(cohort=["Lloyds", "NatWest"], population="two separately consolidated groups; not UK banking totals",
                                     observations=output))


def _line_input(line):
    return dict(subject=line.subject_id, measurement=line.measurement_id,
                source=line.source.source_id, source_revision=line.source.source_revision,
                line_revision=line.source.revision, period=line.period.label)


def airline_comparison():
    """Do not turn easyJet's segment facts into a BA or sector comparison."""
    rows = evidence.published_evidence_many(("easyjet", "british-airways"))
    return airline_from_owner_rows(rows["easyjet"])


def airline_from_owner_rows(rows):
    """Use the same exact, already selected public rows as the twin view proof."""
    key = "aviation-airline-revenue-cohort-v1"
    own = [r for r in rows if r["id"] == "li1-ezj-airline-revenue-mix"]
    if len(own) != 1:
        return receipt(key, [], None, status="hold", reason="Eligible exact easyJet source revision unavailable")
    row = own[0]
    metric_labels = ("Passenger revenue H1 FY26", "Passenger revenue H1 FY25",
                     "Airline ancillary revenue H1 FY26", "Airline ancillary revenue H1 FY25")
    metrics = {m["label"]: m for m in row["metrics"]}
    if set(metrics) != set(metric_labels) or len(row["metrics"]) != len(metrics) or any(
        m["unit"] != "GBP million" for m in metrics.values()
    ):
        return receipt(key, [], None, status="hold", reason="Unexpected airline metric contract")
    amounts = [Decimal(str(metrics[m]["value"])) for m in metric_labels]
    if any(not a.is_finite() or a < 0 for a in amounts) or not amounts[1] or not amounts[3]:
        return receipt(key, [], None, status="hold", reason="Invalid comparable segment measures")
    detail = dict(scope=row["perimeter"], reporting_period=row["period"],
                  passenger_growth_pct=str(round((amounts[0] / amounts[1] - 1) * 100, 1)),
                  ancillary_growth_pct=str(round((amounts[2] / amounts[3] - 1) * 100, 1)))
    # BA needs a separately reviewed compatible airline-perimeter recipe. The
    # existence of a supplier disclosure or IAG consolidated data is not that.
    return receipt(key, [dict(id=row["id"], revision=row["revision"], period=row["period"])],
                   dict(easyjet_only=detail, comparison=None), status="hold",
                   reason="British Airways like-for-like airline reporting scope not established by this recipe")


def sector_context(slug):
    """Independent existing ONS scope; no aggregation of enterprise revenue."""
    result = sector.composition(slug)
    key = slug + "-ons-output-weight-v1"
    if not result:
        return receipt(key, [], None, status="hold", reason="Exact eligible independent sector inputs unavailable")
    inputs = [dict(locator=p["original_locator"], revision=p["revision"], period=p["period"])
              for p in result["sources"]]
    components = [dict(label=c["label"], value=str(c["value"])) for c in result["components"]]
    return receipt(key, inputs, dict(scope=result["perimeter"], period=result["period"],
                                     unit=result["unit"], note=result["scope_note"], components=components))


def snapshot():
    """Read candidate results once. Inputs and output audience remain public analytical."""
    return {r["recipe"]: r for r in (bank_comparison(), airline_comparison(),
                                     sector_context("banking"), sector_context("aviation"))}


def affected(before, after):
    """No-op replay and targeted change report; not a production work queue."""
    return sorted(key for key in before.keys() | after.keys()
                  if before.get(key, {}).get("digest") != after.get(key, {}).get("digest"))
