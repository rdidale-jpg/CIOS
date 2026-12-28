# UK Banking and Commercial Aviation — population-boundary calibration

**28 December 2026. Reference-population audit, not approved market scope, coverage denominator or a certification assessment.** Applies to proposed anchors UKB/UKA-01, -02, -07, -08, -09. No authority granted merely because a public official roster can be read. This review gives the industry owner concrete census sources and identifies scope mismatches before atomic inventories are frozen.

## UK Banking: official population anchor

The [PRA regulated firms list](https://www.bankofengland.co.uk/prudential-regulation/authorisations/which-firms-does-the-pra-regulate) and its December 2026 CSV links were directly retrieved HTTP 200 on 28 December; original digests:

| Source artifact | SHA-256 | Observed reference rows |
|---|---|---:|
| Public page | `592f89b3cb3f05d8e147f5402d3abc7319a8dd06b7ecd900e20c3376a9eb05ac` | HTML category rows below |
| [Banks CSV](https://www.bankofengland.co.uk/-/media/boe/files/prudential-regulation/authorisations/which-firms-does-the-pra-regulate/2026/banks-list-2612.csv) | `8aedd86f235524329431af1c5bfe9ed0a845d49d8520f855cebafbddb56231f7` | 277 rows with numeric FRN; 277 distinct FRNs within this file |
| [Building societies CSV](https://www.bankofengland.co.uk/-/media/boe/files/prudential-regulation/authorisations/which-firms-does-the-pra-regulate/2026/building-societies-list-2612.csv) | `169f5528c6f9f692664c7f563a6a149fcf572b5e40203556e37bb94839460c6f` | 42 rows with numeric FRN; 42 distinct within this file |

HTML bank tables had 145 UK incorporated, 120 UK branches of overseas banks, six Gibraltar banks and six SRO banks (277 total bank rows). Building societies table had 42 rows. The CSV counts independently agree with the HTML table totals. The CSV category parsing combined the final two bank sections, so the 6 + 6 subdivision is reported from HTML only. The official CSV documents identify [Financial Services Register](https://register.fca.org.uk/s/) as the more up-to-date reference; verify exact firm permissions and current status there for approved candidate entities. No name/contact list or copied source file retained here. Cross-file identity deduplication, group consolidation, real UK operating scope and roster eligibility have not yet been accepted. In particular, branch and service permissions do not prove actual scale or material UK operations.

The sampled public Banking directory has 26 displayed profiles, mixing legal banks, groups, building societies, challengers, supervisors, payment roles and adjacent financial services. Its capital/insurance/asset management entries may be valuable adjacent context but must not be treated as banking deposits/lending participants. Prior Dot four-core-bank work is separate: NatWest Group, Nationwide, Barclays Bank UK and HSBC UK; verify the precise Group-versus-legal entity mapping for Barclays before using that research on the broader Barclays route. No 26/277, 26/319 or other implied completion fraction.

Additional roster sources for role-specific reconciliation, **located, not captured/frozen in this increment**:
- [FCA Financial Services Register](https://www.fca.org.uk/firms/financial-services-register) (permission/history distinctions; match exact FRN and current status).
- [Pay.UK Faster Payments participants](https://www.wearepay.uk/what-we-do/payment-systems/faster-payment-system/payment-system-participant-list/) and [Bacs participants](https://www.wearepay.uk/what-we-do/payment-systems/bacs-payment-system/payment-system-participant-list/); verify direct participant versus indirect customer/service role and deduplicate across systems.
- [Bank of England CHAPS](https://www.bankofengland.co.uk/payment-and-settlement/chaps); establish settlement/infrastructure roles, not treating all participants or downstream users as separate banks.
- ONS industry classifications and official statistical series, using distinct period and measurement basis. The retained Dot candidate weights K64/K65/K66 and parent K belong to a larger finance-and-insurance classification and are not a UK banking GVA denominator; retain the observed rounding discrepancy and separate supply-use basis. No generic sector weight or aggregate company revenue presented as banking UK GVA.

## UK Commercial Aviation: independent operating roster and market activity

Directly retrieved the [CAA AOC holder page](https://www.caa.co.uk/data-and-analysis/approved-persons-and-organisations/approved-organisations/holders-of-air-operator-certificates/) and its then-linked [3 December 2026 AOC list](https://www.caa.co.uk/media/mzvmlxgk/20261203-aoc-holders-list.pdf), HTTP 200, on 28 December.

- Page digest `d267989fb4507fb6762fff4352c6d65a2e3be3e519652197e57beb200031f16a`.
- PDF digest `d97f4fd39a51133699e163fa7d1a7ed2f34c96bef9fdbb809954963f4a93f438`, 15 PDF pages. A bounded right-column parser found **106 four-digit candidate certificate-number occurrences, 105 distinct**; one repeated candidate number (2446). This is a parser diagnostic, **not** an accepted certificate-holder count: verify column/layout, aliases and seasonality; current AOC/operating licence status is not UK passenger/cargo activity. The list includes aeroplanes and helicopters and excludes some declared balloon/other roles; foreign carrier permits are a separate population.
- Use [CAA airline licence holders](https://www.caa.co.uk/commercial-industry/airlines/licensing/licence-types/airline-licence-holders/) and foreign-carrier route permissions, [permanent aerodrome licences](https://www.caa.co.uk/data-and-analysis/approved-persons-and-organisations/approved-organisations/aerodrome-licences/), and the [2025 annual airport statistics](https://www.caa.co.uk/data-and-analysis/uk-aviation-market/airports/uk-airport-data/uk-airport-data-2025/annual-2025/) / [latest quarterly statistics](https://www.caa.co.uk/data-and-analysis/uk-aviation-market/airports/uk-airport-data/latest-quarterly-statistics/) for **separate** scoped population, commercial traffic and time-series proofs. These links were located, not all bytes captured or assessed. Airport statistics include reporting airports beyond the major hubs; no aviation census closed from passenger traffic alone. Distinguish air navigation, regulators, handlers, maintenance/repair, OEMs and material fuel/technology roles from airline and airport licence rosters, and identify overlaps.

### Existing route vs Dot candidate crosswalk

The public audit snapshot contains 13 Aviation directory routes. All 13 existing-route Dot Wave 2 profiles have exact path-text matches to those routes, but not verified canonical identity or accepted evidence. Six additional Dot profiles have no sampled existing route; preserve held/role-only distinctions. The retained Dot candidate crosswalk below is **scope text**, not certification or publication status.

| Dot profile | Exact sampled route | Dot scope / status |
|---|---|---|
| easyJet | /mundara/uk/aviation/easyjet | Passenger airline and package holidays; group vs airline/holiday and UK operation not established; deep partial; priority full-standard review |
| British Airways | /mundara/uk/aviation/british-airways | IAG FY25 operating-company vs BA plc FY24 consolidated group; worldwide, BA Holidays change in perimeter; deep partial |
| Ryanair | /mundara/uk/aviation/ryanair | Global low-cost holding group vs regulated operating airlines and UK affiliate; deep partial |
| Virgin Atlantic | /mundara/uk/aviation/virgin-atlantic | Long-haul airline and holiday business, distinct group interests; deep partial |
| Heathrow | /mundara/uk/aviation/heathrow | HAL legal operator vs SP and Heathrow Finance; CAA H8; UK operator revenue; deep partial; priority full-standard review |
| Gatwick | /mundara/uk/aviation/gatwick | Airport operator vs Ivy Holdco debt perimeter; northern runway permission; deep partial |
| MAG | /mundara/uk/aviation/mag | Multi-airport parent, CAVU international, distinct Stansted component; deep partial |
| Stansted | /mundara/uk/aviation/london-stansted | MAG component, separately bounded airport; partial |
| Luton | /mundara/uk/aviation/london-luton | Aena/InfraBridge concession operator vs Luton Rising local authority owner; partial |
| NATS | /mundara/uk/aviation/nats | Consolidated Holdings; regulated NERL and separate Services; deep partial; additional full-standard review candidate |
| Rolls-Royce Civil Aerospace | /mundara/uk/aviation/rolls-royce-civil-aerospace | Civil Aerospace segment within Holdings; global MRO, OE and LTSAs; deep partial |
| Menzies | /mundara/uk/aviation/menzies | Global handler/fueller/cargo enabler, UK sites vs USA G2 integration; deep partial |
| CAA | /mundara/uk/aviation/caa | UK statutory Authority vs wider group and regulatory sector; charged functions, including space and En Route; deep partial regulator |
| Jet2 | No sampled route | Integrated UK-based airline and holiday model, global/operating scope; partial non-route; existing issuer hold |
| Lufthansa Technik UK | No sampled route | UK Hayes landing gear engineering facility vs parent global MRO, Milan separately; partial non-route candidate |
| Air Charter Service | No sampled route | Broker/courier, not airline or airport; global legal group; partial non-route candidate |
| STS Aviation | No sampled route | Independent MRO base maintenance; role-level non-route candidate |
| Wizz Air | No sampled route | Low-cost airline with existing issuer source hold; held; relationship reference only |
| IAG Cargo | No sampled route | Global commercial cargo business, overlaps IAG and carrier economics; UK Heathrow handling role; partial non-route candidate |

No claim that a candidate without sampled route lacks all content, or that a sampled route establishes complete material-market understanding. Keep UK operators, foreign carriers with UK activity, airports vs airport groups (e.g. MAG and Stansted), global MRO vs UK facility, and commercial cargo scope separate.

## Proposed materiality and depth rule for owner/architecture calibration

- **Universe and eligibility before tiering.** Freeze a dated roster for each core/enabling/oversight role, verified identity, jurisdiction/operating scope, inclusion/exclusion and overlap. Reconcile each qualifying roster record, including inactive/alias/branches and relevant adjacent roles, against current explicit scope. Independent owner reviews closure and exclusions before certification.
- **Tier A – decision-critical roles/participants.** Full role-appropriate intelligence: systemic/critical control point, material share of approved like-for-like UK activity or economic flows, significant service dependency, or a decision-critical specialist/oversight role. Define thresholds and comparator measures in advance using defensible official data and separate industry-specific measures.
- **Tier B – remaining in-scope participants.** Complete the approved role-specific minimum: dated identity, actual activity/operating or permission scope, role, relevant peer class, material interfaces/dependencies where evidenced and reviewable provenance. Tier B is not a whole-enterprise certificate. Unavailable required evidence blocks the obligation; excluded entities require an independently reviewed reason.
- **Tier C – adjacent ecosystem references.** Only when a material typed link genuinely matters to this industry, with direction, scope and original evidence. Adjacent entities are not falsely classified as core participants and can never count as role-level full enterprise certificates.
- **No retrofitting.** An industry Twin can pass its approved role/tier requirements even when individual enterprise Twins are not whole-scope certified. It cannot pass by lowering a tier or omitting a material participant after assessment, or by a decorative route count. No threshold percentage, materiality cut, scope or comparative-history floor has been adopted here; that explicit product/architecture decision is next.

The existing [calibration inventory](Calibration-inventories-v0.1.md), [live pointer snapshot](Live-evidence-pointer-snapshot-20261228.json) and independent Dot #809 pinned `945053d8e8af152e990a0024d0d6294241b8446b` remain unchanged in authority. No source admission, canonical writes, directory expansion, product changes, certification or release.
