# Mundara Dot — seven-wave research pilot · cumulative register

**Owner-approved research-only pilot.** First wave executed immediately on 27 December 2026; original six daily-wave schedule superseded by owner instruction: up to 79 additional scheduled opportunities every two hours, 27 December 10:00 through 2 January 22:00 Europe/London; original seven-day stop unchanged. Initial pass is sequential by wave; further runs address highest-value gaps, then final reconciliation. Scheduled opportunities are not guaranteed completed runs. This pilot runs independently of product implementation P6.1/P6.2, does not control their branches and makes no claim of Source admission or production release. Research baseline: exact verified main P5.10 `e89114b9fd070b0e9c2da1db265705203b56ea67` (tree `62ab85bb292cd397ee3465c6092bc01cef2e19dc`). P6 draft #808 consulted as separate implementation context at kickoff; Wave 2 verified that P6 has since merged into main at `47dc68823cbd3a90d14d5154158a3e5f21e9ea4a`. No branch rebase or implementation change. The repository's accepted architecture, Source owner decisions, factual-use policy and [proposed Enterprise Intelligence Standard v2](../../architecture/enterprise-twin-production/enterprise-intelligence-standard-v2.md) govern review. Research dossiers do not change canonical identity, eligibility, permissions, applications or Pipeline.

## Pilot ambition and progress

| Metric | Target for six industry waves | Wave 1 result (research-only) |
|---|---:|---:|
| Meaningfully strengthened existing enterprise profiles | 36–60, beyond where supported | 12 |
| Deep-profile research candidates | 24 | Substantive dossiers across the 12, including two explicitly designated deep-Twin candidates (NatWest/Nationwide); exact full-standard review outstanding |
| Full-Twin candidates with all applicable evidence | 12 where support permits | 0 certified full; all remain partial pending material evidence, scope/identity/Source review |
| Existing retained non-route candidate | Separate, not profile count | 1 (LINK) |
| New Source admissions, canonical writes, empty profiles | 0 | 0 |

Wave acceptance here means **a substantive research package has been delivered**, not full-Twin completion. Future waves must build cumulatively rather than repeat Wave 1 or treat incomplete intelligence as missing work to block the next industry. Open evidence gaps remain in the dossier and final reconciliation.

## Cumulative schedule

| Wave | Date | Industry / outcome | State |
|---|---|---|---|
| 1 | 27 Dec | Banking and wider Financial Services | Delivered as research candidates; source/identity review outstanding |
| 2 | 27 Dec | Commercial Aviation | Research delivered in run 2; independent review pending |
| 3 | Next available run | Central Government | Next — substantive research, not deployment |
| 4 | Following run | Energy & Utilities | Pending |
| 5 | Following run | Technology | Pending |
| 6 | Following run | Telecommunications | Pending; VodafoneThree and CityFibre explicitly prioritised |
| 7 | Gap-closure runs then final 2 Jan | Cross-industry reconciliation, assurance, gap closure and executive handoff | Pending; no final completion until last substantive run |

Each run should inspect this register and [structured wave register](wave-register.json), then append its separate dated files and update both. Don't modify previous evidence claims without explicit correction/supersession history. Keep repository writes restricted to this directory on the dedicated draft PR; no merge, deploy, runtime/source import, changed Source policy, protected data or credentials. If a scheduled environment cannot access the PR, retain source-backed deliverables via permitted Library workflow or complete scheduled result, indicate the blocker and use existing wave progress rather than duplicate it.

## Wave 1 deliverables

| Dossier | Profiles / research candidates | Substantive result |
|---|---|---|
| [Core banks](core-banks.md) | NatWest, Nationwide, Barclays UK, HSBC UK | Reused R3/R3.1, live-observed typed financial and programme anchors; precise group/operating-company boundaries, 41 numeric financial metric-series rows, 44 source trace rows (32 retained, 8 live/catalogue anchors, 4 new/refresh), transformation status, external supplier relationship scope; NatWest/Nationwide priority deep-Twin candidates, neither complete |
| [Wider financial services](wider-finance.md) | 3i, Aviva, London Stock Exchange Group, Schroders | Contrast investment-return, risk-pooling, market data/clearing and management-fee economics; 34 traceable candidate financial/identity observation groups, including held metrics; reuse 4 P5.10 and 3 R2 pins, 5 R2 observations and 3 established programmes |
| [Goldman Sachs International](goldman-sachs-international.md) / [machine-readable financial candidate series](gsi-financial-candidates.json) | Goldman Sachs existing UK route — specific GSI legal entity | 24 matched candidate metric series groups (analytical entity scope, not UK-only), own revenue mix, risk and intra-group dependencies, not group-wide industry size |
| [Financial enablers](finance-enablers.md) | Pay.UK, Experian, Lowell; LINK separately retained candidate | 7 retained source records, 13 prospective source revisions, scope-aware payment throughput vs revenue, UK&I and UK cash-EBITDA reporting bases, debt recovery and independent operator role; no held Pay.UK record reuse |
| [Industry composition](banking-economics.md) / [structured ONS candidate ledger](banking-economic-candidates.json) | Finance host K64/K65/K66 and wider ecosystem | 4 exact separate HTML time series, 2 methodology records. Original captures and digests; existing URL syntax check passed. Joint scope/source review and rounding basis outstanding; held query-bearing workbook remains held. |

The 41 core-bank financial series, 34 wider-finance candidate observation groups and 24 GSI matched-metric series are different granularities; the 4 industry weights include the parent total, not four disjoint components. Do not add these into a misleading portfolio-wide verified fact count. Cross-source captures as distinct revisions do not necessarily constitute independent corroboration. Each dossier contains the retained trace IDs, exact candidate references/period/scope, gaps and limitations.

## Executive findings to pass to P6.1/P6.2

1. **A more defensible Banking economic mosaic appears feasible without a Source control exception.** Official 2024 individual WGDP weight series for K64, K65, K66 and K total are clean HTML URLs, separately inspected and hashed. Parent 81.2 versus child sum 81.3 parts per thousand (rounding); normalize geometry alone against the child sum. The existing Source validator accepts syntax; this is not approval. This alternative weight basis is distinct from the held original workbook's exact currency GVA. P6.1 should independently review eligibility and the vintage-label inconsistency; preserve fallback until the exact sources are jointly eligible.
2. **The finance landscape is materially broader than deposit taking.** Preserve distinct investment banking, insurance, private capital, asset management, data/market infrastructure, payment schemes and debt servicing models. K64/K65/K66 are statistical activities, not whole-company financial profiles nor an additive ecosystem classification. Credit information/collections may be section N; no double count.
3. **Enterprise economics and boundaries matter.** Goldman Sachs International is a distinct UK-incorporated international-responsibility entity with a material Equities/markets revenue mix; not UK-only output or Goldman group. 3i valuation returns, Aviva premiums and IFRS/APM measures, Schroders AUM and LSEG income are incomparable measures. Schroders ownership changed, so maintain predecessor chronology instead of inventing combined current group figures.
4. **Operational mechanisms are strengthening.** Existing NatWest, Nationwide, Barclays, HSBC lineage, Aviva/LSEG supplier observations, and independent payment/credit/debt evidence provide more meaningful Inside reading. Named roles and dated outcomes need exact Source/identity review. Don't promote historic supplier case studies or integration plans as current procurement demands.

## Independent review and next wave

- Preserve source withdrawal, ambiguity, owner review and date/perimeter; retain existing exact accepted pins and do not re-admit or overwrite them. Specific gaps include legacy ID conflicts; Schroders combined-group scope; unknown current leadership/technology estate and named buyer/contract evidence; held Pay.UK and query-bearing original locators; and the ONS vintage text anomaly. Do not bypass source restrictions. New exact bytes may still be candidates, not permissions.
- **GO for independent research/architecture review; NO-GO for runtime publication or full-Twin status based on this package alone.** No R1.2 production validation claimed or requested. Dedicated documentation-only candidate PR, no merge.
- At Wave 1 close, next wave was Aviation. Maximise retained evidence reuse from P5.10, P5.9, the approved industry and reference enterprise assets; prioritise additional airports, contrasting airlines, aircraft/MRO and ground/supplier roles; seek exact clean official transport weights where useful and preserve separate industry scope. No reliance on source-cache files from this execution environment; read persisted register and repository.
- Usage/billing: no sufficiently reliable task-level usage measure was exposed during this run; no cost estimate asserted.

## Wave 2 — 27 December 2026 · Commercial Aviation (run 2)

[Executive handover](2026-12-27-wave-02-aviation-handover.md) · [Candidate observations and exact source manifest](2026-12-27-wave-02-aviation-observations.json) · [Capture assurance](2026-12-27-wave-02-aviation-capture-assurance.json) · [Retained inventory](2026-12-27-wave-02-aviation-retained-manifest.json) · [Enterprise gap register](2026-12-27-wave-02-aviation-enterprise-gaps.json) · [Economic handoff](2026-12-27-wave-02-aviation-economic-handoff.md) · [Economic candidate ledger](2026-12-27-wave-02-aviation-economic-candidates.json).

**Cumulative after run 2 (research only):** 25 existing profile enrichments (12 Banking + 13 Aviation); 11 deep partial Aviation plus Wave 1 NatWest, Nationwide, GSI = 14 explicitly deep partial candidates. Zero full Twins, zero Source admissions. Aviation separately four partial non-route candidates (Jet2 held, Lufthansa Technik UK, Air Charter Service, IAG Cargo), one role-only STS, one Wizz held relationship not a profile. Wave 1 retained LINK separately. 17 unique retained bundled-current exact pins (effective lifecycle review required), 7 conditional prior pins, 19 overlay/review source records (16 URLs). 71 observation groups: 66 new-element non-specifically-held candidates and 5 withheld placeholders; 42 enterprise document references, 38 permitted direct original captures. 51 attempted captures overall, 47 nonconfidential successes, with 9 ONS original series verified (7 exact matching P6.1 candidate batch). No admission by digest or counts. CAA original now accessible; BA clean ESEF and FY24 legal-group distinction, confidential prospectus excluded, original query-bearing hold unchanged; Gatwick requires revision review.

The 10:00 opportunity staged an unreferenced tree but did not update the branch; 12:00 run recovered that tree and added 20 original evidence groups, corrected two holds and resolved ONS vintage conflict by exact originals. One completed research run only. Branch expected parent `cfe9a6a0a94396ca4db4addd48f51f09d6c13ee7`; verified main `47dc68823cbd3a90d14d5154158a3e5f21e9ea4a`. Separate P6.1/P6.2 implementation unaffected. **Next Wave 3 Central Government**, then Energy, Technology, Telecom, remaining gap closure and final 2 Jan reconciliation. GO for independent research/architect/Source-owner review; NO-GO runtime use, admission, full Twin certification, merge or deployment. No reliable usage measure exposed.
