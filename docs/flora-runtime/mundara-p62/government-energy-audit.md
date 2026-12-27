# P6.2 Government and Energy — retained-evidence review

Eight additional existing canonical P5.9 routes, five Government and three Energy. Nineteen selected numeric/literal cards and nineteen evidence-bound operating lenses. This is scoped native presentation enrichment, not a full Twin, new enterprise identity, or Source admission. The P6 baseline plans, current Source policies and release receipt boundaries remain untouched. The initial P6 Government and Energy plans for MOD, RPA, SSE, EDF are excluded. Existing National Grid, HMRC and other reference routes are not replaced.

Verification against staged P6.1 (repository HEAD plus current staging): each path is present in both mundara_p59.NEW_PROFILES and mundara_p53.PROFILES and absent from mundara_p6_enterprises.PLANS. Each evidence ID resolves to the route’s own P5.9 ORGANISATION_SOURCES/ROWS. All 19 display values pass the existing _metric exact-literal or exact-metric gate, and all disappear when required rows are absent. Five R4 source records additionally match the exact original resolved URL, SHA-256 and retrieval UTC in source-captures.json. No live lifecycle state re-read: projection still requires the exact current approved single Source revision. Source withdrawals/ambiguity are governed by existing owner code. No new captures, no app changes or PR.

## /mundara/uk/central-government/dwp

**Headline:** Commercial savings and channel modernisation are distinct.

- Existing Source key: p59-dwp — Department for Work and Pensions annual report and accounts 2025 to 2026
  - Exact URL: https://assets.publishing.service.gov.uk/media/6a4e3a53895317eadc35459e/dwp_annual_report_and_accounts_2025_to_2026.pdf
  - Revision SHA-256: 129acf333db1a90022d1b6528e89dc61b4d8402a0f5c8c4dbec35593b48fd817
  - Reporting period: 2025–26 annual reporting
- p59-r4-priority-02 — Department-wide Commercial function; reported programme scope; PDF page 27, Commercial savings; Contact Centre Modernisation Programme
- p59-r4-priority-02-context — Department efficiency and shared-services telephony delivery.; PDF pages 27 and 139
  - Card: Cashable Commercial team savings = £340 million — Reported for the Commercial function, not the return from contact-centre modernisation.
  - Card: Reported programme efficiency savings = £186m — A separately reported measure; do not add the two savings figures without reconciling overlap.

Gap: Department-wide funding and benefits-service performance, complete delivery accountability, technology architecture, current supplier contracts and independently validated programme outcomes remain to be reconciled.

## /mundara/uk/central-government/dhsc

**Headline:** Elective target exceeded. Referral inflow rose.

- Existing Source key: p59-dhsc — Department of Health and Social Care annual report and accounts 2025 to 2026
  - Exact URL: https://assets.publishing.service.gov.uk/media/6b055dcdaa643aef2ee3b575/dhsc-annual-report-and-accounts-2025-2026-print-ready-corrected-23-november.pdf
  - Revision SHA-256: a2a6459adc66628bb2d5504f3fc78715183936331a92bbbe60b4fe957bfc3978
  - Reporting period: 2025–26 annual reporting
- p59-r4-priority-08 — England elective referral-to-treatment activity; sponsor reporting; Corrected PDF, elective care and Figure 4
- p59-r4-priority-08-context — Reported service activity and communication channel changes.; Corrected PDF pages 97–98, digital transformation
  - Card: March 2026 within 18 weeks = 65.3% — An England referral-to-treatment performance measure reported by the sponsor department, not an individual trust result.
  - Card: Waiting-list additions versus 2024–25 = 2.6% higher — A change in inflow, not a change in total list size or a measure of cancellations.
  - Card: Digital GP registrations = over 7.8 million — Reported transactions through the digital registration service; not unique patients, trust-level adoption or demonstrated savings.

Gap: Sponsor, NHS England and provider funding and delivery responsibilities, trust-level evidence, leaders, independently verified platform scopes and supplier roles remain distinct and incomplete.

## /mundara/uk/central-government/cabinet-office

**Headline:** Central capabilities support savings across government.

- Existing Source key: p59-cabinet-office — Cabinet Office annual report and accounts 2025 to 2026
  - Exact URL: https://assets.publishing.service.gov.uk/media/6ad23dfae5db84746b47975c/46.36_CO_ARA_25-26_00-Book_v10_ELAY.pdf
  - Revision SHA-256: f9c6fc2bf92b488cb81832eb68ae707fa12581d08e7fda01b4c9a70746365f03
  - Reporting period: 2025–26 annual reporting
- p59-r4-priority-10 — Cross-government savings reported by Cabinet Office; PDF pages 14 and 22, performance overview
- p59-r4-priority-10-context — Property transformation performance, 2025–26.; PDF page 22, Government Property
  - Card: Cross-government savings = £7.53 billion — Reported through Cabinet Office functions; not a reduction in the department’s own operating budget.
  - Card: Building closures delivered = four of 11 — A stated Government Property programme completion count; not the whole government estates footprint.
  - Card: Reported property programme savings = £17.5m — A narrower reported figure; not demonstrably additional to the cross-government aggregate.

Gap: Detailed function-level expenditure, delivery body and contracting responsibilities, operating control measures, leaders, property dependencies, technology and supplier relationships remain to be evidenced.

## /mundara/uk/central-government/dvla

**Headline:** Digital entry is not end-to-end automation.

- Existing Source key: p59-dvla — Driver and Vehicle Licensing Agency annual report and accounts 2025 to 2026
  - Exact URL: https://assets.publishing.service.gov.uk/media/6a54c7872467584757371df3/DVLA_annual_report_and_accounts_2025_to_2026.pdf
  - Revision SHA-256: abe20f7f5987819c396800777e294e34dc175daa34781054c0de7873f9b338d4
  - Reporting period: 2025–26 annual reporting
- p59-r4-priority-17 — DVLA transactions, initial touchpoint, 2025–26; PDF page 20 and business plan measure 2.4
- p59-r4-priority-17-context — 2025–26 DVLA business plan result versus target.; PDF page 11, measure 2.4 and footnote
  - Card: Customer transactions = over 100 million — Annual transaction count, not unique customers or completely automated cases.
  - Card: Digital transactions = 85.8% — The business-plan measure describes initial channel; manual downstream fulfilment can remain.
  - Card: Digital transaction target = 84% — The reported plan target uses the same initial-channel definition; it is not a target for complete automation.

Gap: Fee and operating-cost reconciliation, service-specific performance, accountable leadership, technology estate, suppliers and controls over exception handling remain incomplete.

## /mundara/uk/central-government/companies-house

**Headline:** Registry economics and verification obligations are distinct.

- Existing Source key: p59-companies-house — Companies House annual report and accounts 2025 to 2026
  - Exact URL: https://www.gov.uk/api/content/government/publications/companies-house-annual-report-and-accounts-2025-to-2026/companies-house-annual-report-and-accounts-2025-to-2026
  - Revision SHA-256: d4df49b67bc6fced05d4b2221aa269ba2536539fb61644728e3bff82eba004fe
  - Reporting period: 2025–26 annual reporting
- p59-r4-priority-20 — Companies House trading-fund cash flow and registry reform milestones; Online annual report, cash flow narrative and identity verification
- p59-r4-priority-20-context — Transfer of receipts, separate from net cash inflow from revenue activities.; Online annual report, Consolidated Fund cash flow and Trust Statement
  - Card: Net cash inflow from revenue activities = £107.5 million — Trading-fund cash flow, not statutory revenue, profit or a verification programme saving.
  - Card: Prior-year net cash inflow = £72.5 million — The 2024–25 comparator concerns the same reported cash-flow activity, not the number of registry filings.
  - Card: Transfer to the Consolidated Fund from the Trust = £96.3m — A separate receipts transfer, not additional independent revenue or a cost of verification.

Gap: Verification provider roles, completed reform outcomes, fees and financial statements, registry service quality, technology architecture and accountable leadership remain to be reconciled.

## /mundara/uk/energy/scottish-power-transmission

**Headline:** Core allowance is below the submission.

- Existing Source key: p59-scottish-power-transmission — RIIO-3 Final Determinations – Scottish Power Transmission (SPT)
  - Exact URL: https://www.ofgem.gov.uk/sites/default/files/2025-12/RIIO-3-Final-Determinations-SPT.pdf
  - Revision SHA-256: f03e2a5e3abd73e0bebee385bf792a4241b11a6c52f9d6b663853f62e2b76020
  - Reporting period: RIIO-ET3, April 2026–March 2031
- p59-scottish-power-transmission-allowance — Scottish Power Transmission · RIIO-ET3 final determination; Table 1, printed p. 5
  - Card: Core baseline totex allowance = £1,999.4m — Ofgem-determined core allowance in 2023/24 prices, not actual network expenditure.
  - Card: Submitted core baseline totex = £2,224.2m — SPT’s submitted comparator is on the same stated price basis; not an approved funding amount.
  - Card: Ex ante allowances = £3,548.3m — This broader regulatory allowance includes other categories; never add it to the core baseline allowance.

Gap: Regulatory obligation details, realised cost and asset-base performance, investment milestones, operating and leadership accountabilities, network technology and named contractor scopes remain incomplete.

## /mundara/uk/energy/octopus-energy

**Headline:** Energy retail and platform licensing are distinct.

- Existing Source key: p59-octopus-energy — Kraken spin-off announcement
  - Exact URL: https://octopus.energy/press/octopus-energy-group-to-spin-off-kraken/
  - Revision SHA-256: 79d8b02737d413b7f0e60af77d89ed75926ae8f4f3ef4f4e5922f2dc51c92cfc
  - Reporting period: September 2025 announcement
- p59-octopus-energy-platform — Octopus Energy Group / Kraken · global contracted platform accounts; Opening announcement
  - Card: Kraken contracted household and business accounts = more than 70m — Global contracted platform accounts at the 2025 announcement; not active accounts, Octopus retail customers, UK market share or recognised revenue.

Gap: This is a narrow September 2025 strategy disclosure, not a current capital structure or complete energy retailer model. Financials, UK retail supply, operational adoption, leadership, technology estate and partner terms remain incomplete.

## /mundara/uk/energy/eon-next

**Headline:** A flexibility launch is not proof of adoption.

- Existing Source key: p59-eon-next — Residential Flex launch with E.ON Next
  - Exact URL: https://www.kraken.tech/press-releases/e-on-next-to-unleash-the-kraken-for-cheaper-cleaner-energy
  - Revision SHA-256: 202db3c11970b916b53651a86f87e7ae61716c8b0d7db46f292c6d8f10d6c0b5
  - Reporting period: 28 May 2025 launch announcement
- p59-eon-next-flex — E.ON Next / Kraken · UK supplier-reported launch; Residential Flex announcement
  - Card: Stated UK addressable energy customers = more than five million — Kraken’s May 2025 launch announcement describes the addressable E.ON energy customer population, not Flex registrations, active users, savings or wider E.ON group customers.

Gap: This is a supplier-reported May 2025 launch only. UK supply economics, actual active customer numbers, service and smart-device adoption, accountable leadership, current supplier terms and broader technology estate remain unverified.

## Deliberately not claimed as deeper profiles

NESO, National Gas, Cadent, United Utilities, Ofgem and Met Office currently expose bounded remit/operating-role evidence only in the P5.9/P5.10 selected factual rows. No measurement is manufactured to fill a grid. Energy’s Octopus and E.ON Next entries are deliberately narrow one-source, one-measure platform/launch disclosures; neither implies an independently complete retailer profile, realised adoption, a commercial contract, present ownership, or active user count. Kraken’s globally contracted accounts and UK launch addressable population are separate denominators and must never be aggregated. SPT’s ex ante allowance encompasses other categories and is not actual expenditure. No enterprise-level GVA share inferred.

Government uses annual report facts and scoped sponsor/performance/cash-flow measures, not central-government-wide aggregate procurement or addressable spend. DWP and Cabinet Office savings must not be combined with narrower measures without reconciliation. No commercial opportunity asserted.

Next steps: reuse owner-current projections of these IDs; conduct native route and lifecycle tests in integrated P6.2, preserve partial-maturity and existing privacy/permission boundaries; seek genuinely incremental approved source coverage later for financial segments, services, leaders, technology and suppliers.
