# Mundara R4 — Central Government research intake and first Defra reconciliation

**Opened:** 19 December 2026  
**Status:** Work in progress; candidate research intake, not owner review or canonical admission.  
**Baseline:** Main `2d157524f9f28dc4b9e34c1b2447e1952270d64c` (R3 and R3.1 integrated).  
**Purpose:** Establish a reusable central-government intelligence model, with defensible organisational identity, public expenditure, service outcomes, programmes, incumbent commitments, procurement lifecycle and addressable commercial investigations.

This is the first R4 working record, not the completed R4 sprint. It carries forward source references and candidate observations; no new Source revisions, original-byte digests, identity bindings, deployment, public publication, canonical writes or Pipeline records are asserted. The public documents inspected below are original publisher pages or explicitly identified discovery leads; full original-body capture and governed admission still need the existing services.

## 1. Reuse inventory and boundaries

Start with the [committed UKCG manifest](../../industry-twins/uk-central-government/UKCG-CDT-00-Delivery-and-Input-Manifest-v1.0.md) and [authoritative candidate handover](../../industry-twins/uk-central-government/Candidate-UK-Central-Government-Industry-Twin-Handover.md). The materialiser and existing Blueprint ZIP builder named there are the existing implementation path. Preserve its candidate status, IDs, provenance, Unknowns, Contradictions, explicit non-claims and v2.54/v2.55 human validation hold. The HMRC customer stack is not Research-ready: do not treat new source discovery, owner acceptance of R3/R3.1, or permission to research as a named validator response.

Retained assets already available in the baseline:

| Existing asset | R4 use | Boundary |
|---|---|---|
| `cios/applications/flora/mundara_twin_evidence.py` | Defra FY2024/25 accounts, workforce, water and flood outcomes | Use reported metrics with scope and locator; verify original revisions before read projection. |
| `cios/applications/flora/mundara_public_evidence.py` | Defra FY2025/26 DEL, workforce, flood protection and department remit | Do not confuse group outturn with ICT procurement or separate ALB spend. |
| `cios/applications/flora/research_intelligence/mundara_public_revisions.json` | Retained original-body fingerprints for annual accounts and supplier case statements | Reuse/reconcile through Source owner; a retained fingerprint is not a new capture. |
| `cios/applications/flora/mundara_r2_services.py` | Kainos IPAFFS and ADMS Plus; cross-industry supplier reference | Supplier-published scope; resolve authority, contract and workshare from buyer records. |
| `cios/applications/flora/mundara_r2_platforms.py` | ServiceNow enterprise workflows and RiseUp training | Two distinct mechanisms; neither implies deployment to every body or a new tender. |
| `cios/applications/flora/research_intelligence/mundara_growth_facts.json` | MEL, FHAS/migration-scope boundary, RPA controls | Recheck date, stage, buyer, latest notices and A1 dispositions; no fresh Pipeline entry. |
| `cios/applications/flora/mundara_decisions.py` | Defra spending-to-outcome decision brief | Extend from named accountable service rather than assuming group-wide technology need. |
| [R3 controlled handoff](../mundara-r3/integration.md) and [R3.1](../mundara-r31/README.md) | Source-governed review, isolated staging and native admission proof | No expanded access, public eligibility or synthetic canonical identity. |

## 2. Identity reconciliation starting register

The retained handover's 12 candidate scopes are logical research boundaries, **not 12 legal-entity bindings**. Use the [GOV.UK organisation directory](https://www.gov.uk/government/organisations) as the dated census seed; then check each organisation's statutory remit, latest accounts, buyer identifier and programme owner. Explicitly track effective dates and machinery-of-government changes.

| Retained ID | Separate in R4 before assigning a claim | Initial research focus |
|---|---|---|
| ENT-UKCG-CABOFF-GCA | Cabinet Office; Government Commercial Agency; framework buyer vs call-off buyer | Latest commercial governance, routes, supplier participation vs contract award |
| ENT-UKCG-HMT-NISTA | HMT; NISTA; assurance owner vs delivery body | GMPP programme, department, SRO, approved cost/baseline, current delivery status |
| ENT-UKCG-DSIT-GDS | DSIT; GDS; cross-government product, consuming department, service owner | One Login and shared digital services; distinguish adoption from vendor delivery |
| ENT-UKCG-OFDIA | Office for Digital Identities and Attributes; trust register; certified provider and service | Certification, service state, awarded government contracts separately |
| ENT-UKCG-HMRC | HMRC and each customer-management component | CRM, CCaaS, SDEC, identity, records and safeguards; preserve v2.54/v2.55 hold and supplier-evidence isolation |
| ENT-UKCG-DWP | DWP, sponsored body and responsible service owner | Service Modernisation and separate debt, pensions, employment and contact journeys |
| ENT-UKCG-HOME-OFFICE | Home Office, UKVI, Border Force, DBS; platform vs entitlement vs service | eVisa, ETA, EBSA and associated support; buyer and contract separately |
| ENT-UKCG-NHS-ENGLAND | DHSC sponsor, NHS England national delivery, local adopter and controller/processor scopes | FDP consortium, SPR, NHS App and Notify; NHS England organisational transition tracked rather than assumed |
| ENT-UKCG-MOD | MOD and named public-domain Defence Digital programme buyers | Public procurement and delivery evidence only; no inferred classified supply chains |
| ENT-UKCG-MOJ-LAA | MoJ and LAA; policy/agency and contracting authority | Service-continuity and cyber recovery; retain unknown remediation supplier and assurance outcome |
| ENT-UKCG-DFT-DVLA | DfT, DVLA and relevant national delivery bodies; separate procurement authority | Service transformation, transport data and delivery programmes |
| ENT-UKCG-DEFRA-GROUP | Defra core, reporting group, independently accountable and delivery bodies | First reference-enterprise case; see below |

The [April 2026 NISTA portfolio publication](https://www.gov.uk/government/publications/government-major-projects-portfolio) reports 81 projects following a reduction from over 200. The [July 2026 NISTA data pack](https://www.gov.uk/government/publications/nista-major-projects-annual-report-2025-26) is a separate, dated collection to reconcile against that starting list. Neither is a complete census of departmental demand. Use both as programme-discovery sources, retain versions and do not imply a project absent from GMPP is cancelled.

The [HMRC 2026 roadmap annex](https://www.gov.uk/government/publications/hmrc-transformation-roadmap-progress-update-2026/annex-summary-of-hmrcs-planned-activities-listed-in-this-transformation-roadmap-progress-update) describes planned customer-management modernisation and phased CCaaS. Treat it as buyer intent/plan, not confirmation of implementation or CRM/CCaaS supplier identity. No HMRC hold is lifted.

## 3. Defra first reference-enterprise crosswalk

The [official Defra accountability system statement, Annex A](https://www.gov.uk/government/publications/defra-accounting-officer-system-statement-2025/defra-accounting-officer-system-statement-2025) and [GOV.UK organisation directory, Defra section](https://www.gov.uk/government/organisations) distinguish the core department, agencies, arm's-length forms and other bodies. The directory currently lists 36 associated agencies and public bodies. This is an affiliation list, not a single legal buyer count.

| Organisation | Institutional type in directory | Research-level role/relationship | FHAS shared service scope? |
|---|---|---|---|
| Defra core | Ministerial department | Policy, departmental accountability and DDTS service authority | Yes |
| Environment Agency | Executive NDPB | Environment regulation, operational delivery and flood resilience; separate statutory remit | Yes |
| Animal and Plant Health Agency | Executive agency | Animal/plant health delivery; confirm purchasing and programme owner per service | Yes |
| Marine Management Organisation | Executive NDPB | Marine-management and regulatory delivery | Yes |
| Natural England | Executive NDPB | Nature conservation/delivery; cross-body payment relationship with RPA | Yes |
| Rural Payments Agency | Executive agency | Payment administration, scheme controls and customer services | Yes |
| Cefas | Executive agency | Marine/fisheries science delivery | Not identified in FHAS six-body perimeter |
| Veterinary Medicines Directorate | Executive agency | Veterinary medicines regulation | Not identified in FHAS six-body perimeter |
| Ofwat | Non-ministerial department in directory | Economic water regulation; reform/identity lifecycle must be tracked | Not identified in FHAS six-body perimeter |
| Forestry Commission | Non-ministerial department | Forestry-related statutory functions; distinguish entities and account perimeters | Not identified in FHAS six-body perimeter |
| Office for Environmental Protection | Executive NDPB | Separate environmental oversight function | Not identified in FHAS six-body perimeter |

Source for shared service scope: [Defra FHAS UK6 notice (Sell2Wales official republication)](https://www.sell2wales.gov.wales/search/show/search_view.aspx?ID=NOV679723&catID=), procurement description, published 20 November 2026. It names six DDTS-served organisations. It does not establish that every other Defra-associated body is outside all other DDTS services. All rows still require buyer/CAN and legal identity matching before placement.

### Reported economics and outcome context (retained, not newly captured)

| Measure | FY2024/25 retained | FY2025/26 retained | Reading |
|---|---:|---:|---|
| Group net DEL funding/budget (£m) | 7,994.6 | 8,262 | Reported budget and outturn basis; check precise cross-year perimeter before deriving a time series. |
| Group DEL outturn (£m) | 7,843.2 | 7,814 | Not ICT expenditure, contract commitments or supplier revenues. |
| Reported underspend/variance (£m) | 151.4 | 448 | FY26 includes £304m ring-fenced variance; do not infer discretionary spending capacity. |
| Payroll FTE 31 March | 31,616.4 | 30,783.5 | FY26 same-table comparator 31,616.43; retain rounding and exclusion notes. |
| Properties with improved flood/coastal protection (England, annual) | 27,543 | 34,355 | Programme outcome, not number of properties immune from risk or a procurement value. |

Original locators retained in the two baseline modules: FY25 annual accounts pp. 75, 9, 12 and 39; FY26 annual accounts pp. 61, 10, 40 and 5. [FY25 publication](https://www.gov.uk/government/publications/defras-annual-report-and-accounts-2024-to-2025); [FY26 publication](https://www.gov.uk/government/publications/defras-annual-report-and-accounts-2025-to-2026). Preserve existing source digests from the baseline. Flood and water observations require Environment Agency/Defra/Ofwat scope distinction.

### Fresh RPA investigation seed

The [RPA FY2025/26 accounts](https://www.gov.uk/government/publications/rural-payments-agency-annual-report-and-accounts-2025-to-2026/rural-payments-agency-annual-report-and-accounts-2025-to-2026), sections “Complaints”, “Appeals”, financial performance review and irregularity discussion, add a specific operating diagnostic to the retained growth fact. Reported new complaints rose from 391 to 546 while open complaints at year end fell from 49 to 38. Appeals received fell from 77 to 61. Gross running costs fell from £230.2m to £221.1m; the report attributes much of the offset to reduced non-staff expense including the core-department recharge. The report also describes simplified future scheme design informed by error evidence. These are different outcome and cost measures, not proof of service degradation or productivity improvement. **Question:** which scheme journeys, service volumes, causes of complaints/appeals and control failures explain the changes? Confirm an accountable RPA owner, denominator, existing remediation and funded requirement before qualifying any external support. This is a buyer-source research candidate, not an open opportunity.

## 4. Defra contract and commercial investigation starting register

Use stage-specific notices and distinct buyer–programme–contract–role identities. Separate estimated ceiling, contractual commitment, spend and VAT; separate award intention from signed contract and live delivery, framework eligibility and work order. Expiry look-ahead is configurable; for an illustrative three-year view from 19 December 2026 the threshold is 19 December 2029. Do not promote estimated dates as actual contract expiry.

| Programme / retained reference | Evidence and stage on current inspection | Disposition / next question |
|---|---|---|
| FHAS / `defra-migration-gap` | Official UK6 republication, OCID `ocds-h6vhtk-051e88`, named intended supplier IBM United Kingdom Limited, pending contract status in this notice; £156,036,387.43 excl. VAT; estimated 3 Dec 2026–2 Dec 2031, optional extension to 2033. It describes consolidation of six contracts, infrastructure/platform, cost and sustainability optimisation, cloud engineering and data-centre exit support; expressly excludes application transformation and migration. | **Award intent, not open procurement.** Seek direct UK7/latest official record and schedule to establish actual status, scope and dates. The base estimated end is outside the illustrative 3-year renewal horizon. No evidence of separately unallocated migration work merely from exclusion. |
| ADMS Plus / `r2-service-kainos-defra-adms` | Kainos's 26 May 2026 announcement reports up to £150m and 4+1 years, partner ecosystem including TPXimpact and Envitia. Discovery mirrors of Contracts Finder point to three awarded contracts, Kainos Software Limited, Equal Experts UK Limited and i10; each reported at £150m with base end May 2030. Original award notice/schedules could not be opened in this intake. | **Supplier-reported award; other award details provisional.** Reconcile all three official Contracts Finder records and shared procurement, supplier legal identities, concurrent work packages, partner workshare and ceiling convention before publishing. Do not sum ceilings as committed expenditure, treat the programme as still open, or infer unassigned application migration. May 2030 is beyond illustrative renewal horizon. |
| IPAFFS / `r2-service-kainos-defra-ipaffs` | Retained Kainos case with customer quotation; Azure platform and border inspections scope. | **Reported delivery, supplier-attributed.** Seek buyer service outcomes and contract or change boundary. Do not transfer ADMS Plus role into IPAFFS or vice versa. |
| ServiceNow enterprise workflows / `r2-platform-snow-defra-hr-case` | Retained vendor case names multi-body workflows and selected products. | **Reported installed platform.** Resolve individual agency deployments, operating service and commercial terms; no agency-wide adoption assertion. |
| ServiceNow RiseUp / `r2-platform-snow-defra-training-case` | Retained vendor training account describes internal capability development; no verified external work order. | **Workforce enablement, separate from installed platform.** Test residual delivery-capacity need after internal capability. |
| MEL / `defra-mel` | Retained Find a Tender record `112572-2026`, OCID `ocds-h6vhtk-07c5b0` states market engagement deadline 17 Dec 2026. The primary page was not retrievable on this pass. | **Historical engagement; refresh required.** Deadline elapsed, no active tender verified. Follow subsequent notice; no automatic Pipeline insertion. |
| Rural payments control redesign / `defra-rpa-controls` | Existing RPA FY26 report and fresh diagnostic above. | **Discovery only**, buyer-reported improvements and residual questions; no funded or externally contestable work identified. |

FHAS source: [official UK6](https://www.sell2wales.gov.wales/search/show/search_view.aspx?ID=NOV679723&catID=), sections Procurement description and Contract; original tender predecessor [UK4 notice 049843-2025](https://www.find-tender.service.gov.uk/Notice/049843-2025), old version superseded. ADMS supplier source: [Kainos announcement](https://www.kainos.com/insights/news/kainos-and-defras-digital-first-ambitions). Discovery-only leads: [Kainos mirror](https://www.winacontract.co.uk/contracts/615255), [Equal Experts mirror](https://reyda.ai/tenders/2026/W26/application-development-maintenance-and-support-adms-plus-equal-experts-5722798e), [i10 mirror](https://bidsonar.com/contracts/95XenBrgnmEjK7PMi8lX2). Record unresolved buyer original locators rather than accepting mirror dates or legal scope. Existing source URLs and original digests for IPAFFS and ServiceNow are retained in the baseline modules listed above.

## 5. Consolidated R4 research execution

This is **one consolidated research sprint**. Wave outputs are evidence work packages, not separate owner-gating micro-sprints.

1. **Industry census and control plane.** Reconcile all UK ministerial and relevant non-ministerial departments from a dated GOV.UK snapshot; classify agencies, NDPBs, regulatory and delivery bodies, sponsor, effective dates and jurisdiction. Keep out-of-scope bodies declared. Retain GCA/framework, NISTA/GMPP, GDS/digital, cyber assurance, public expenditure and procurement policy separately; establish reporting denominators.
2. **Defra and priority enterprise depth.** Build Defra as the reference, with the full remit, department/group/agency audited accounts, comparable expenditure and workforce, strategy, accountable owners, services/processes, digital/platform estate, delivery partners and dependencies. Repeat across priority HMRC, DWP, Home Office, MOD, MoJ/LAA, DfT/DVLA, DHSC/NHS England and DSIT/GDS scopes, preserving holds. Extend to further material departments once their identities are reconciled.
3. **Programme and procurement spine.** Import dated GMPP lists and departmental plans; map SRO and accountable service owner to programme and buyer. Discover procurement plans, pipeline, notices, awards and contract details using official Find a Tender and Contracts Finder originals. Deduplicate by notice chain, OCID and buyer/contract scope; preserve amendments, options, cancellation and supersession. Record new contracts/partnerships and explicit expiry dates; use configurable renewal horizon and avoid duplicate contract/opportunity counting.
4. **Supplier and offer ecosystem.** Link existing Technology/Banking supplier and offer records where legal entity, exact offering, buyer, project, role and effective interval establish reuse. Record integrator, technology product, hosting, advisory, framework membership, consortium and subcontract workshare separately. Source buyer evidence where possible; supplier accounts remain attributed.
5. **Commercial investigations and independent challenge.** For each prioritised case record a buyer goal or pain, measurable outcome, timing and funded route or explicit unknown, incumbent/scope exclusions, next decision and counterevidence. Distinguish allocated work, expiry watch, emerging requirement, open competition, no case and hold. Test false positives and duplicates against independent A1 and R2.2 candidates without making them prerequisites. The £150m ADMS and FHAS cases above are examples of allocated/intent boundaries, not opportunities to add automatically.
6. **Candidate staging, isolated native proof and quality gate.** Reuse the existing UKCG manifest, materialiser, portable Blueprint producer and Source-governed approval path. Capture/check original bytes, dates, exact claim locators, publisher, scope, attribution, rights and lifecycle, and stable research IDs without inventing canonical IDs. Produce structured candidate ledgers + deterministic/rebuildable package, verify repeat receipt and no canonical mutations, test isolated user/guest/wrong-principal access and Source withdrawal on native Central Government/Defra routes. Validate with relevant existing Factory and browser suites, strict security and regression comparison. Keep public production eligibility, canonical writes, commercial matching, deploy and any paid research separate.

**Completion record** must report coverage against an explicit denominator (organisation census, priorities, programme universe and bounded supplier/offer target), breadth and depth achieved, supporting Source and evidence counts with distinct IDs, cases by disposition, unknowns/quarantines, duplicate exclusions, tests, rollback, and remaining scope. Do not describe a partial report as Gold Standard or 100% coverage. R4 is now initiated, but no candidate package, native route admission proof, or R4 test result exists yet.
