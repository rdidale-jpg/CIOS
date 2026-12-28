# easyJet FY26 — candidate atomisation and exact-original reconciliation

**28 December 2026. Review worklist, not admission, publication, an accepted denominator or certification.** This extends the [live evidence reconciliation](Live-evidence-reconciliation-20261228.md) without modifying the calibration seed inventory, runtime or owning authority.

## Exact original

Directly retrieved the original [easyJet FY26 results](https://s203.q4cdn.com/522538739/files/content_files/FY26-RNS-FINAL.pdf) (25 November 2026, 52 PDF pages) from its publisher's CDN during this review. SHA-256 `2327f4937ddabdd21dfce2b3cce20a4075b93194d74b5e86b013ff7622d54b31` matches retained Dot source EJ26 and the existing `ie1-air-fy` definition in [mundara_ie1.py](../../../cios/applications/flora/mundara_ie1.py) on main `181ec8165872ab2c66a1262dd322b0e2d9f4037a`. This corrects the unresolved *repository reference* question, not the effective lifecycle or permission question. Historical [IE1 report](../../research/mundara-ie1/README.md) explicitly conditions full-year usage on lifecycle reconciliation. The anonymous public audit showed H1 and other sources, not this full-year revision in the sampled drawer.

Original PDF was read locally and not committed/copied. Page numbers in the [worklist](easyjet-fy26-review-worklist-20261228.json) are **1-based PDF page indices**, not assumed printed page labels. Original values were checked in the reported FY26 and FY25 columns; 56 table-field checks and eight simple arithmetic reconciliations passed (four each for FY26 and FY25: passenger + ancillary to Airline revenue, Airline + eliminations-adjusted Holidays to Group revenue, ex-fuel operating-cost subtotal, segment headline PBT + non-headline adjustment to statutory Group PBT). Key table layouts on PDF pp. 4, 10 and 12 were visually inspected. Remaining 17 items reviewed against relevant issuer text on pp. 1–3, 16, 41 and 49. Claim/source matching in this worklist is not an authoritative independent review.

## Review slices

| Dot group | Review atoms | Existing seed anchors | Critical scope/basis decision |
| --- | ---: | --- | --- |
| AV02-EJ01 | 10 | EZJ-F-05/F-06 | Distinguish airline, Holidays net of eliminations and Group; do not substitute Holidays gross segment turnover or UK activity. |
| AV02-EJ02 | 10 | EZJ-F-05/F-06 | Segment headline PBT and EBIT/adjustments are APMs, Group statutory PBT separate. |
| AV02-EJ03 | 16 | EZJ-F-06/F-10 | Airline actual full-year volume, total unit measures and denominator; not H1, route or UK-only measures. |
| AV02-EJ04 | 18 | EZJ-F-05/F-06 | Cost magnitude versus signed adjustment; 5,844/5,200 is operating costs and income excluding fuel and ownership costs, **not** total ex-fuel EBIT costs. No named supplier spend inferred. |
| AV02-EJ05 | 6 | EZJ-F-11/F-12 | Separate cohorts and percentage points; cancellation attribution is solely issuer-reported, no NATS liability. |
| AV02-EJ06 | 6 | EZJ-F-08/F-09/F-14 | Exact acquisition subject/event dates (IMT acquisition includes wider legal group; Adria post-period), approximate capability versus actual volumes, limited commercial relationship and future installation. |
| AV02-EJ07 | 7 | EZJ-F-06/F-09 | 54 planned retirements in FY27–28, remaining A319 fleet planned to retire by FY29; projected annual efficiency is not benefit realised. Point-in-time adjusted net cash versus liquidity. Acquisition pending at 25 November, not current ownership. |
| **Total** | **73** | | Local review IDs, not unique new Observations, a certified numerator or the denominator. |

63 are reported actual fields; the remainder are three reported completed events, one reported capability, one reported relationship, three plans, one target and one pending event. The source includes more disclosed information than this bounded slice; do not claim exhaustiveness. All 73 remain unassessed for certification. No existing observations, candidates, lifecycle entries or public records changed.

## Reuse before novelty

Existing `ie1-air-full-year` already specifies FY26 and FY25 Group headline and statutory PBT on the same revision; the two statutory PBT queue items must attempt reuse before any new record. The previously specified headline PBT measures are context only here, not extra proposed atoms. `ie1-air-ownership-watch` already references the dated pending transaction; attempt reuse of the existing pointer after exact scope/revision review. Dot flags previous Group revenue capture, but equivalent accepted identity is not established; compare scoped evidence and not just the value. H1 unit economics and net cash are not duplicates of annual or year-end measures.

## Acceptance handoff (TPC-004 and P8-LI)

1. Existing Source owner: verify original exact URL/digest's **effective current revision and permitted operations**, including original fact extraction, minimal retention and each intended audience. No rights granted by fetch or this document.
2. Obtain owner-scoped TPC-003 inventory receipt, exact accepted canonical subject/segment bindings and relevant typed claim comparison. The existing `tpc002_inventory.py` only handles a bounded subset of GBP-million financial actuals from an authorised isolated copy; it must not be used as a general event/service comparator or with unbound IDs. If the owner receipt is unavailable or incomplete, hold rather than infer novelty. No direct access to production memory, broad export or invented canonical IDs.
3. For eligible duplicate claims, reuse accepted exact Observation IDs with provenance. For genuinely new claims, use existing reviewed Source/Financial, Blueprint mapping and approval path. Retain scope, unit, as-of/period and actual/target status; do not auto-promote, force legacy data, or bind a group observation to a legal operator without evidence.
4. Prove independently that any admitted claim remains current and available in intended native journeys (economics, operations/technology/strategy where applicable), preserves history and is suppressed when ineligible. Test replay, conflict, source withdrawal, privacy, period/scope mismatches. Do not publish candidate or gap status. No certification or count until all applicable requirements in an approved atomic inventory pass independent review.

Next: perform equivalent scoped exact-original review for priority Lloyds and industry sources (but avoid conflating company and national perimeter), and obtain the private minimal receipt required for TPC-004. Three annual periods plus latest interim remains a proposed owner calibration floor; the two annual values in this one release do not satisfy the proposed history requirement alone.
