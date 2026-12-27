# Dot pilot — Wave 1 | Financial-services enablers
Research review, 27 December 2026 • exact repository baseline `e89114b9fd070b0e9c2da1db265705203b56ea67`. Four bounded entity dossiers: three existing Mundara P5.10 role-level records (Pay.UK, Experian, Lowell) and one R3 retained candidate (LINK). This is **research, not Source admission, production evidence delivery, a full enterprise model, or a new live profile**. Each N-key below identifies a prospective evidence revision, not a Source ID or decision. Existing P5.10 observations are retained under their current Source lifecycle; production lifecycle has not been re-read. R3 material remains candidate material. The staged P6 work is outside this baseline.

## Position in the ecosystem

| Participant | Operating role | Economic relationship | Entity boundary |
|---|---|---|---|
| Pay.UK | Interbank retail scheme operator | Governs and operates infrastructure for transfers; retail-payment flow is not its revenue | Pay.UK operator, not Bank of England settlement or Vocalink infrastructure provider |
| LINK | Cash-access network and scheme operator | Connects issuers/ATM deployers; members fund network services and cash-access support | Link Scheme Holdings Ltd consolidated with Link Scheme Ltd, not ATM owners, retailers or Cash Access UK |
| Experian | Credit information, decisioning, fraud/identity and verification | Data, analytical and technology services support decisions of lenders and other clients, not direct consumer credit provision | Experian plc global; UK & Ireland (UKI) reporting segment is not UK-only or the consumer credit bureau |
| Lowell | Debt purchase and outsourced servicing/collections | Purchases receivables or collects for third parties; cash recovery and funding economics differ | UK consumer-facing Lowell record; Garfunkelux Holdco 2 S.A. consolidated issuer reporting group includes other geographies |

Do not sum transaction throughput, cash withdrawals, credit-reference service revenues, purchased debt, debt collections or GVA. These intermediaries can participate in the same economic activity. Classify by function; statutory SIC allocation and economic contribution require separate evidence. The Bank of England and regulators are public institutions, not commercial competitors.

## 1. Pay.UK — payment rails, not transaction value as turnover

**Retained:** `p510-pay-uk-role` / `p510-pay-uk` support operation of Bacs, Faster Payments and Image Clearing. Retained R3 operator views and supervision sources (R1–R4 below) add separation of scheme governance, technical infrastructure and central-bank settlement. No use of Pay.UK's held annual report/accounts, tariffs, participant or guarantor information; no custody figures, inferred financial flows, participant maps, funding commitments or commercial claims. This extends existing financial services capabilities rather than replacing the canonical role.

**Scale candidate [N1, same regulator table as R1]:** calendar 2025 Bacs daily averages of 27,132,109 transactions, £23,910m value versus 26,816,177 and £22,986m respectively in 2024; Faster Payments 15,671,346 transactions and £13,396m value daily versus 14,379,612 and £11,741m. Both reported 99.97% availability in 2025 under their own definitions; the regulator warns availability is not comparable between entities. No combined total, market share, business turnover or cost inference. Image Clearing is part of the operational perimeter but no quantitative measure is supplied here. Retain payment-scheme-level denominators and original units.

**Operating model:** rules and scheme operation → banks/service providers initiate and process transfers → core messaging/processing → settlement via the appropriate mechanism → returns/exceptions and resilience. This is an explanatory functional sequence, not a technical architecture trace. BoE identifies Vocalink as a supervised specified service provider for Bacs and Faster Payments (and LINK) [R1, N1 annex 1]. This is a *regulatory relationship*, not proof of current contract value, procurement stage, renewal schedule or full supplier estate. No direct participant claims.

**What is changing:** R3 PSR IIR page records prior NPA cancellation and transition [R2]. On 11 November 2026 the Bank of England set out the newer delivery model: RPIB high-level design, proposed DeliveryCo receipt of the design blueprint in spring 2027 then detailed design/procurement/build; Pay.UK remains operator of existing systems [N2, N3]. November consultation responses concern prospective design; distinguish governance responsibility and planned dates from implemented infrastructure. David Pitt (Pay.UK chief executive) is listed on RPIB [N3], which establishes public governance representation, not complete executive leadership. Historical supervisory fine against Vocalink in July 2025 [R4] is a documented past remediation-governance event, not evidence of a current deficient system.

**Executive implication (inference):** material throughput and parallel operation during infrastructure change make continuity, migration readiness and resilience central to this ecosystem; procurement ownership cannot be inferred from operator role. No commercial opportunity asserted.

**Remaining gaps:** direct evidence of Pay.UK accounts, charging/pricing, funding structure, participant and guarantor data remains explicitly withheld; do not substitute another source to reconstruct those held facts. Independent current performance of Image Clearing, operator-specific service management/resilience, governance terms and named current contracts not established. Maturity: existing role-level native view; strong independent operational context; structurally incomplete economics until Source owner action.

## 2. LINK — cash access infrastructure with a distinct funding model

**Retained:** R3 `r3-pay-link` and `r3-eco-vocalink-incumbent` candidate views describe scheme operation. No P5.10 LINK enterprise page located at baseline. Candidate identity Link Scheme Holdings Ltd ("LSHL") (parent, company limited by guarantee) with Link Scheme Ltd subsidiary, governed through network members; entity resolution and independent regulatory confirmation precede any native profile.

**Scale and economics [N1, N4]:** BoE 2025 daily average 3,486,128 transactions and £210m value (2024: 3,791,690; £219m). LINK's annual report independently records calendar-year 2025 total transactions 1,272m and notes cash dispensed of £76.7bn; different reporting measures, do not add or derive annual totals from rounded daily averages. Consolidated FY ended 31 December 2025 turnover £16,279,527 (2024 £14,518,949); 2025 membership fees £12,902,131, project funding calls £3,371,950, other £5,446 reconcile exactly to total turnover. Operating loss £405,890; after tax surplus £381,815 (2024 deficit £492,441), influenced by interest income £917,211. These are network operator economics, not ATM withdrawals, bank income or an industry-wide profitability measure. Annual report is a direct candidate evidence revision; it does not lift any Pay.UK hold.

**Operating model [N4, N5]:** issuers and ATM deployers interconnect via scheme; issuer funding supports free-to-use access; targeted subsidies/commission arrangements support locations otherwise uneconomic. Paid ATM services can exist. HM Treasury designated LINK as cash-access coordination body on 24 May 2024 according to its annual report; it assesses gaps linked to closures, recommends cash services, and relevant banks implement. Cash Access UK is one implementation route, not a LINK subsidiary. The Bank of England identifies Vocalink's infrastructure role [R1, N1] — the same provider as above, distinct operator relationship. Member groups identified, but no commercial terms or firm-by-firm contractual claims. CEO John Howells identified in 2025/26 report [N4].

**What matters (inference):** falling transaction volumes and ongoing geographic access obligations are a different economic challenge from high-growth digital payments: network costs and inclusion obligations cannot be understood by cash value alone.

**Gaps:** legal identity crosswalk and regulatory designation source review; current member/ATM-owner contracts, operational resilience measures, current distribution/access outcomes, supplier contract, technology-stack/modernisation and funding sensitivity not established. Maturity: retained research candidate, enriched draft, not eligible native profile yet.

## 3. Experian — data and decisioning behind financial-services outcomes

**Retained:** `p510-experian-role` / `p510-experian` establish consumer credit-reference function and distinguish information agencies from lenders. Candidate deepening connects native record to Experian plc and the broader UK&I business while preserving exact scopes.

**Reported economics [N6]:** H1 FY27 (six months ended 30 September 2026; issue 18 November): global ongoing revenue US$4,448m, global ongoing Benchmark EBIT US$1,279m; statutory global revenue US$4,450m and operating profit US$1,155m on the separately stated IFRS basis. UK&I ongoing revenue US$470m (+4% organic at constant FX; +7% total constant FX including acquisitions), ongoing Benchmark EBIT US$91m, margin 19.4%. UK&I is not UK-only, banking-only or credit-reference-only; benchmark is adjusted, not statutory, and H1 period is not annualised. UK&I B2B organic growth 3%, including financial services 4%; consumer organic growth 7%. Do not aggregate growth rates or compare regional adjusted EBIT to statutory global operating profit.

**Operating model [N6–N9]:** data/identity signals and verification → interpretation/decisioning tools → client workflow and regulated decision (the lender retains decision responsibility). UK&I growth commentary refers to identity/fraud, decisioning and business information. KYC360 acquisition announced 27 October 2025 broadens onboarding, screening and lifecycle compliance; Konfir addition announced 8 April 2026 extends digital income/employment verification via consented data routes (including open banking/payroll). H1 says integrations are progressing; do not infer completed end-to-end integration. Ascend/PowerCurve are confirmed product families, not an entire technology estate. Global Ascend AI-native agent operating-system release and first Operations Agent deployments in Brazil were group disclosures; not evidence of a UK deployment or UK client commitment.

**Named customer [N9]:** an Experian-published Leeds Building Society case portrays PowerCurve integrated into decision-in-principle automation, combining credit risk, affordability, identity/fraud and analytics. Issuer case reports eligible decisions shortened from 24 hours to 11 seconds and an 80% automation rate on the journey. It separately refers to a January 2025 open-banking pilot: around half of sole applicants selected consent, and around 95% of those completed it. Distinct denominators, vendor case study not audited outcomes, no current contract duration/spend, forecast or whole-lender claim. Do not name the unspecified broker. Brian Cassin identified as PLC chief executive in results release [N6], not UK&I leader.

**What matters (inference):** automated decisioning, risk assessment and verification are converging, with measurable examples of shorter lending journeys; economic opportunity or causal forecast not established. Business complexity comes from the service mix and regional reporting boundary, not merely size.

**Gaps:** UK-only legal entity and regulated permissions, segment credit bureau/decisioning mix, UK leadership, consumer consent/GDPR/evidence of data rights, concentration, sources and hosting suppliers, product cost/margin split, customer independent confirmation. Maturity: existing role-level native view, deepened candidate economics and operations; not a finished enterprise model.

## 4. Lowell — the downstream economics of receivables

**Retained:** `p510-lowell-role` / `p510-lowell` establish UK customer-facing debt purchase and repayment collections. Retain identity boundary; Garfunkelux Holdco 2 S.A. (GH2) consolidated issuer evidence requires explicit entity mapping (do not equate with UK Lowell legal entity).

**Operating model [N10, N12]:** acquired portfolios of obligations generate collections over time; third-party collections earn fee-based service revenues without purchasing the associated receivable. Group material also describes transfer of performing portfolios and continuing servicing for fees, and UK group Overdales legal collections function (issuer's description, not independent licence verification). UK lender and insurer sectors are client categories, not named customer contracts. Collection cash, portfolio cost, service income, yield income, finance costs and statutory income are different. Financing mix and affordability/workout dynamics matter; never infer individual debtor behaviour.

**Reported economics [N10]:** GH2 quarter ended 30 September 2026 compared with same 2025 quarter (GBP m): portfolios acquired 176.4 vs 56.6; purchased-debt gross collections 160.2 vs 183.3; third-party gross collections 338.7 vs 337.1 (not service revenue); cash EBITDA 101.2 vs 121.0; UK cash EBITDA 73.3 vs 93.9 (regional, not UK legal entity EBITDA). Non-IFRS metrics include DACH; IFRS continuing operations exclude DACH under held-for-sale treatment. IFRS service revenue 26.1 vs 20.4; operating profit 20.8 versus operating loss 33.9; continuing-operations loss 64.8 vs 147.7. The company attributes reduced purchased-debt collections and higher UK servicing income partly to Wolf IV portfolio deconsolidation, making simple growth interpretation misleading. At 30 September 2026 120-month estimated remaining collections £3,213.9m vs £3,521.9m a year prior (modelled future gross cash collections, not guaranteed, revenue or net asset value). Non-IFRS definition pp. 3–4, results pp. 5–6. Do not reconcile IFRS and management KPIs across different perimeters.

**Capital/strategy [N11]:** Binding recapitalisation agreement announced 28 August 2026 with proposed debt reduction over £1bn, prospective majority transfer to participating creditors including Arini; two-phase plan for Q4 2026/Q1 2027 subject to conditions. The release identifies Colin Storrar as Lowell CEO at announcement, not necessarily the current UK legal-entity accountable officer. GH2 Q3 report confirms agreement, not completion. Ownership change, realised reduction, financing or procurement decisions not established.

**Technology [N13]:** undated group technology explainer names Fujitsu for core infrastructure and managed services, Microsoft Office 365, Workday, and internally developed agent CRM Caseflow. This provides leads about operating capabilities, not a verified current contract, deployment coverage, spend, provider obligations or opportunity. No dated named UK customer proof located. Group practices and staffing are not inferred for every subsidiary.

**What matters (inference):** affordable repayment and servicing execution depend on the portfolio mix, funding and reporting boundaries; recapitalisation and deconsolidation are separate pressures. No collection failure or transformation procurement claim can be inferred.

**Gaps:** confirm UK regulated legal entities and parent/beneficial ownership, post-agreement capital status, UK-specific income and balance sheet, digital collection outcomes and client contracts, dated supplier evidence and current technology estate, responsible executive roles; preserve DACH discontinued-operations boundary. Maturity: existing native role-level view, management/IFRS economics and operating/technology candidate deepening, no full profile.

## Retained-source register (read-only audit)

Existing governed P5.10 records (publication dates not stated on these pages; no new pins):

| Source ID / observation | Exact URL and locator | Original inspection UTC | SHA-256 |
|---|---|---|---|
| p510-pay-uk / p510-pay-uk-role | https://www.bankofengland.co.uk/payments/payment-settlement — Bacs, Faster Payments Service, Image Clearing | 2026-12-26T20:22:48.175309+00:00 | b46794d4498d5bcc596009e1e1e62acfd5d985556c60280c21eca26d1b57d1d2 |
| p510-experian / p510-experian-role | https://www.experian.co.uk/consumer/guides/credit-agencies-and-lenders-explained.html — credit reference agencies and lenders | 2026-12-26T20:19:16.799442+00:00 | 9074a568aee43a7a19e069de62d74293acd6b0b92febe55a599f5f70283f689a |
| p510-lowell / p510-lowell-role | https://www.lowell.co.uk/about-us/ — Who are Lowell? | 2026-12-26T20:18:44.817290+00:00 | 230830965fc9e9ccf272e54efc8679f1b6ada0b16b2de1ff603009864111ab90 |

Provenance: `cios/applications/flora/mundara_p510_evidence.py`; review and delivery governed by Source, not this note. Retained R3 candidate citations below originate in `docs/research/mundara-r3/ecosystem-ledger.json` and `docs/research/mundara-r3/ecosystem.md`, **not approved runtime facts**.

| Ref / R3 source ID | Exact URL and locator | Original inspection UTC | SHA-256 |
|---|---|---|---|
| R1 / r3-eco-pay-fmi | https://www.bankofengland.co.uk/financial-stability/financial-market-infrastructure-supervision/report/fmi-annual-report-2025-26 — 25 June 2026 FMI supervision report, annexes 1–2 | 2026-12-19T08:54:40.188431+00:00 | fce4c5abbe22c8a3cc1be3ed6e9b132e8615544098c4605328c52203e8f33a5a |
| R2 / r3-eco-pay-iir | https://www.psr.org.uk/our-work/interbank-infrastructure-renewal-iir/ — last updated 14 Oct 2025, renewal agenda | 2026-12-19T09:00:54.330517+00:00 | 00102b1af2a861884571f0f7b04ce2360c9f89ef44ce84dad42508f3654b51c0 |
| R3 / r3-eco-pay-reg | https://www.psr.org.uk/how-we-regulate/who-we-regulate/ — designated schemes/regulatory perimeter, undated | 2026-12-19T08:54:40.244404+00:00 | 5b918151b98f3605197aaec43cd73aaf817859d7f3aab4184545b5e50428d3f9 |
| R4 / r3-eco-pay-fine | https://www.bankofengland.co.uk/news/2025/july/boe-fines-vocalink-limited — supervisory notice 9 July 2025 | 2026-12-19T08:58:28.097868+00:00 | da87f839dfc955d0439cb040ae5d00f5152243c21a611cb9f4ce59616284d7ef |

Existing Source non-admission boundaries: `docs/flora-runtime/bnk-cohort-691/source-gate.md`. No attempt to admit held Pay.UK material or bypass withdrawal.

## New candidate revision manifest

The original response bodies were fetched directly from the stated HTTPS primary sources on 27 December 2026. SHA-256 hashes below are of the original bytes, not generated text extracts. All resolved URLs equalled the requested URLs. Publisher date is distinct from retrieval date; where not shown, do not infer it from the filename or search indexing. Do not auto-admit any row; review rights, authority, publication date, exact revision, scoped observations, legal entity and lifecycle first. N1 is a PDF counterpart to R1, not independent corroboration of the same BoE dataset; prefer reuse of eligible matching revision if available.

- **N1 — fmi-pdf**. Bank of England FMI supervision annual report 2025–26; 25 Jun 2026; annex 1 specified provider and annex 2 Table A p.56 daily average payment-system data; same publication as retained R1 but distinct original PDF bytes.
  - URL: https://www.bankofengland.co.uk/-/media/boe/files/financial-stability/financial-market-infrastructure-supervision/report/fmi-annual-report-2025-26.pdf
  - Inspection: 2026-12-27T08:45:56.927318+00:00 | PDF | 1,364,046 bytes
  - SHA-256: `5bfb0639be6889f8f1acb15bbae917813d6ea9687818e3582bf9ed5336f14acf`

- **N2 — boe-cleland**. Bank of England Victoria Cleland speech, 11 Nov 2026, role/delivery model and prospective timetable sections; planned not delivered.
  - URL: https://www.bankofengland.co.uk/speech/2026/november/victoria-cleland-panel-at-the-ftt-fintech-festival-2026-london
  - Inspection: 2026-12-27T08:45:56.801905+00:00 | HTML | 90,091 bytes
  - SHA-256: `ee4adbe9c0fe170b18e47ab68e9bb1901652042f73f4e99e2705c0861d98729d`

- **N3 — boe-rpib**. Bank of England Retail Payments Infrastructure Board, page last updated 27 Nov 2026; 4 Nov consultation response, membership/governance and design; prospective.
  - URL: https://www.bankofengland.co.uk/payments/the-national-payments-vision/retail-payments-infrastructure-board
  - Inspection: 2026-12-27T08:45:56.929092+00:00 | HTML | 97,181 bytes
  - SHA-256: `b7e91a78098a98174584dd9fe659cb4ec3bb1156183d551eb7ad5e0a0c285008`

- **N4 — link-ar**. LINK annual report 2025/26, 2026 (exact publication day not shown); CEO and cash access narrative, cash access pp.20–21, FY 2025 directors report/accounts incl. turnover note pp.27–29; consolidated.
  - URL: https://www.link.co.uk/media/tnnarnvx/link_annual_report_2026.pdf
  - Inspection: 2026-12-27T08:45:56.253236+00:00 | PDF | 5,723,888 bytes
  - SHA-256: `4ad5467fc346b9c96e9bdddf47c8066f4aa79ccac6c70774311a5eebf63b0587`

- **N5 — link-members**. LINK, What we do for our members, undated; free-use network funding and operating roles; general not member-by-member proof.
  - URL: https://www.link.co.uk/our-members/what-we-do-for-our-members
  - Inspection: 2026-12-27T08:45:55.611109+00:00 | HTML | 88,566 bytes
  - SHA-256: `2830d8ebf6f638bb68d4d4ed12b4a67e2c75e565d8f3d1a528b0b82589396ce7`

- **N6 — experian-h1**. Experian plc, H1 FY27 financial report published 18 Nov 2026; p.1 global results, UK&I operational review p.7, regional revenue and Benchmark EBIT reconciliations; six months to 30 Sep 2026.
  - URL: https://www.experianplc.com/content/dam/marketing/global/plc/en/assets/documents/results-and-presentations/2026/experian-fy27-h1-results-announcement_final.pdf
  - Inspection: 2026-12-27T08:45:56.877636+00:00 | PDF | 924,982 bytes
  - SHA-256: `f8e6097a37256809fb06a203f4679e8307539a109b6c2d478c13494b93b60833`

- **N7 — experian-kyc**. Experian press release 27 Oct 2025, KYC360 acquisition and announced capability integration; issuer.
  - URL: https://www.experianplc.com/newsroom/press-releases/2025/experian-acquires-kyc360-to-boost-fraud-and-financial-crime-solu
  - Inspection: 2026-12-27T08:45:56.253097+00:00 | HTML | 108,977 bytes
  - SHA-256: `cb3cd80bd0a8090c8a11cd57225d0dae80f749935430a911d75a9f9b54201538`

- **N8 — experian-konfir**. Experian press release 8 Apr 2026, Konfir digital verification capability; issuer UK&I.
  - URL: https://www.experianplc.com/newsroom/press-releases/2026/experian-uk-i-strengthens-its-leading-digital-verification-capab
  - Inspection: 2026-12-27T08:45:56.253622+00:00 | HTML | 109,631 bytes
  - SHA-256: `e5a484ff59596035ac7466438bc954c47f5b58dc0b69b83ca8d09d79a19b0bd9`

- **N9 — experian-leeds**. Experian UK Leeds Building Society customer journey case study, no exact publication day verified, Jan 2025 pilot mentioned; vendor-reported results and case-specific denominators.
  - URL: https://www.experian.co.uk/blogs/latest-thinking/automated-credit-decisions/open-banking-customer-journey-leeds-building-society/
  - Inspection: 2026-12-27T08:45:58.943086+00:00 | HTML | 72,273 bytes
  - SHA-256: `08b1400beb90cd7a5287a6fce44d44808427099c7d95fa63145f0c3ff1e80d6d`

- **N10 — lowell-q3**. GH2 interim report, three months ended 30 Sep 2026, exact publication day not shown; non-IFRS definitions pp.3–4, operating and financial review pp.5–6; IFRS and non-IFRS geography varies.
  - URL: https://www.lowell.com/hubfs/GH2%20Q3%202026%20-%20Financial%20statements%20-%20vf.pdf
  - Inspection: 2026-12-27T08:46:02.169662+00:00 | PDF | 563,568 bytes
  - SHA-256: `49d25875811a730cd5b0f1a9c3a396702076b10671efd522e6d5dd3d2664dda3`

- **N11 — lowell-recap**. Lowell recapitalisation press release 28 Aug 2026, agreement summary and conditional transaction timetable; not post-completion evidence.
  - URL: https://www.lowell.com/hubfs/Awards%20for%20news%20and%20insights%20page/Investor%20documents%202026/Lowell%20Reaches%20Binding%20Agreement%20on%20a%20Holistic%20Recapitalisation%20Transaction-1.pdf
  - Inspection: 2026-12-27T08:46:02.065748+00:00 | PDF | 445,602 bytes
  - SHA-256: `2df2cd042caa552d03256831e4c66ed31f738d62c111a7e320dbf7b076e3c587`

- **N12 — lowell-business**. Lowell Group What we do, undated; debt purchase, third-party collections and securitisation descriptions; issuer capability claims.
  - URL: https://www.lowell.com/what-we-do
  - Inspection: 2026-12-27T08:46:01.838728+00:00 | HTML | 47,486 bytes
  - SHA-256: `0a95387749a0d9825be1cd9dfced6c5e9dd5763b202fa7e6b2cf2d03969ac8c3`

- **N13 — lowell-tech**. Lowell Group technology explainer, undated; named systems/supplier roles; historic/undated not verified current.
  - URL: https://www.lowell.com/how-lowell-embraces-technology
  - Inspection: 2026-12-27T08:46:01.842342+00:00 | HTML | 25,869 bytes
  - SHA-256: `77be4835c5b3290babb75cd1c7029768ce2a9310b0546e8a1f986abc412655f4`

## Gap register and proposed review sequence

| Priority | Entity / gap | Required next action | Hold/impact |
|---|---|---|---|
| 1 | Pay.UK Source restrictions | Preserve existing hold; no financial/account/charging, membership or guarantor claims. Owner decision required before any revision. | Incomplete enterprise economics, independent regulator context only |
| 1 | LINK identity and role | Resolve existing R3 candidate against Link Scheme Holdings/LINK Scheme legal perimeter; independently confirm designation and consider N4/N5 evidence for bounded first native profile | No new live shell; identity/governance required |
| 1 | GH2 / Lowell relationship and restructuring | Establish legal ownership/entity graph; independently confirm actual recapitalisation closing and terms before any current ownership assertion | Do not carry forward conditional announcement as fact of completion |
| 1 | Experian financial basis | Keep global statutory, global benchmark and UK&I benchmark in separate observation contexts; establish UK entity/regulatory scope before UK financial claims | No UK-only or credit-bureau-only numbers |
| 2 | Payment/cash operational dependencies | Review existing R3 R1–R4 before proposing fresh evidence; use exact observed scheme metric scopes and role edges; N2/N3 new plan evidence without contracting inference | Avoid source duplication and projected contracts |
| 2 | Lowell UK operating/data scope | Verify UK segment economics and operational trade-offs, responsible leadership and externally confirmed regulated legal roles | No group-to-UK leakage |
| 2 | Customers and suppliers | N9 vendor case needs date/scope and ideally customer corroboration; N13 undated supplier descriptions need dated confirmation; do not infer current terms. LINK/Pay.UK provider edges remain regulatory, not contractual. | No unsupported contract, supplier spending, renewals or sales opportunities |
| 3 | Taxonomy and aggregate contribution | Map each function to exact eligible statistical classification only if scope/entity attribution evidenced. These profiles are ecosystem roles, not a national-accounts partition. | No fabricated contribution %, total or market share |

**Pilot result:** three existing role-level views enriched as reviewable research plus one existing retained candidate deepened; seven retained source records (three P5.10, four R3), thirteen prospective exact primary-source revisions (one same-publication alternative format), and eight explicit gap rows. Three economic models now distinguish scheme/network operation, data service and purchased-debt/servicing, with two separate payments roles. No claim that any full profile was delivered, source admitted, source lifecycle modified or application changed. Any implementation must independently trace each eligible observation to retained canonical evidence or an approved new revision, preserve scope/date/unit and withdrawal behavior, and never publish a candidate claim merely because primary material was inspectable.
