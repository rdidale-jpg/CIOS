# P6.2 · Technology and telecommunications retained-evidence plan audit

Research cut 27 December 2026. Read the **staged P6.1** native implementation and its existing P6 registry on exact repository HEAD e89114b9fd070b0e9c2da1db265705203b56ea67. This is an implementation fragment and audit for parent integration, not a commit or deployment. No new fact store, entity, Source decision, full Twin, or commercial opportunity. Retained Source authority and all withdrawal rules remain unchanged.

## Coverage and integration

Five Technology plans (Arm, AWS, Snowflake, ServiceNow, Accenture), two Telecommunications plans (BT core operator, Equinix enabling interconnection/colocation). Each of the seven canonical routes was checked against `mundara_r2.provider_path(slug)` and `mundara_experience.PLACES`, and verified **not** under `mundara_p53.PROFILES`. The fragment is `technology-telecom.py`, function `build(Plan,Measure,Lens,T,C)`, returning a dict of seven non-overlapping keys for the existing PLANS registry.

Important integration: BT already owns the canonical telecommunications path, not a technology-prefixed provider path. Include `C+'/bt'` in PROVIDER_PATHS before computing SCOPED_PATHS, so the existing `provider_context` hook supplies the reading, and never create a new scoped BT profile. Equinix is already a Technology provider route and linked in Telecom's ecosystem; its Plan(C,...) returns users to Telecom context. Do not create a Telecom duplicate. Keep the original native reference evidence and normal provider detail. Put the added executive reading only on no-topic landscape/inside/forces via existing P6 hook; the extra cards are interpretations, not additional new enterprise facts.

18 typed metric cards (all exact retained metrics, zero literal values), 34 analytical lenses, 35 selection links to exact existing public row identifiers before cross-route deduplication. All IDs obtained from the appropriate local staged runtime `published_evidence(slug,include_r2=True)` in `public_read()` without monkeypatching Source. In local retained-revision environment every required ID and typed metric was present. This does not prove present live database eligibility: predicate and withdrawal semantics must operate unchanged on production. All seven rendered `_section(...,'landscape',...)` locally with exact expected measure and lens counts. No browser or hosted release assurance performed by this fragment.

## Exact eligible observation basis by canonical route

**All reported dates/scope and source locators remain those of the projected row.** Source pin references below follow the existing reviews and are not new admission actions.

### `/mundara/uk/technology/arm`

Industry context: `/mundara/uk/technology` · 9 retained projected rows in local environment · 6 selected · 3 measures · 5 lenses.

Headline requires: arm-revenue, r2-platform-arm-fy26-silicon.

| Observation ID | Source key | Topic / period / perimeter | Selected typed measures |
| --- | --- | --- | --- |
| `arm-revenue` | `arm` | finance · Quarter ended 30 September 2026 · Global group · reported quarterly revenue | Total revenue; Licensing and other revenue; Royalty revenue |
| `r2-platform-arm-fy26-silicon` | `r2-platform-arm-fy26` | strategy · FY ended March 31, 2026 · Arm strategy and risk disclosure, March 2026 milestone | No metric card; bounded interpretation/lens |
| `r2-platform-arm-fy26-finance` | `r2-platform-arm-fy26` | finance · FY ended March 31, 2026 · Arm Holdings group, FY2026 and FY2025 | No metric card; bounded interpretation/lens |
| `arm-demand` | `arm` | market · Quarter ended 30 September 2026 · Global group · issuer-reported year-on-year change | No metric card; bounded interpretation/lens |
| `r2-platform-arm-google-tpu-case` | `r2-platform-arm-google-tpu` | partners · November 2026 architecture announcement · Arm and Google Cloud infrastructure architecture; supplier account citing Google VP | No metric card; bounded interpretation/lens |
| `r2-platform-arm-aws-new-case` | `r2-platform-arm-aws-new` | partners · December 2026 preview announcement · Arm and AWS hardware-platform partnership; vendor product announcement | No metric card; bounded interpretation/lens |

Gap: UK revenue and margins, customer-level licence or royalty terms, realised silicon sales, leadership responsibilities and third-party manufacturing commitments remain incompletely evidenced.

### `/mundara/uk/technology/aws`

Industry context: `/mundara/uk/technology` · 7 retained projected rows in local environment · 5 selected · 3 measures · 5 lenses.

Headline requires: r2-platform-aws-amzn-q3-finance, r2-platform-aws-uk-investment.

| Observation ID | Source key | Topic / period / perimeter | Selected typed measures |
| --- | --- | --- | --- |
| `r2-platform-aws-amzn-q3-finance` | `r2-platform-aws-amzn-q3` | finance · Quarter ended September 30, 2026 · Amazon worldwide AWS reportable segment, Q3 2026 vs Q3 2025 | AWS segment sales; AWS operating income |
| `r2-platform-aws-uk-investment` | `r2-platform-aws-uk` | strategy · Plan for 2024 to 2028 · AWS UK operations; forward plan 2024–28 | Planned build, operate and maintain investment |
| `r2-platform-aws-bedrock-offer` | `r2-platform-aws-bedrock` | technology · Undated product page inspected · AWS product description, named offering only | No metric card; bounded interpretation/lens |
| `r2-platform-aws-astrazeneca-assistant` | `r2-platform-aws-astrazeneca` | partners · Undated production case inspected · AstraZeneca R&D data operations; provider case with customer attribution | No metric card; bounded interpretation/lens |
| `r2-platform-cma-final-competition` | `r2-platform-cma-final` | market · July 2025 final market investigation · UK public cloud infrastructure market; CMA final decision in July 2025 | No metric card; bounded interpretation/lens |

Gap: UK-specific segment financials, project-by-project realised investment, leadership responsibilities and independent customer outcomes or contract boundaries remain unverified.

### `/mundara/uk/technology/snowflake`

Industry context: `/mundara/uk/technology` · 6 retained projected rows in local environment · 5 selected · 3 measures · 5 lenses.

Headline requires: r2-platform-snowflake-fy26-finance, r2-platform-snowflake-aviva-aviva.

| Observation ID | Source key | Topic / period / perimeter | Selected typed measures |
| --- | --- | --- | --- |
| `r2-platform-snowflake-fy26-finance` | `r2-platform-snowflake-fy26` | finance · FY ended January 31, 2026 · Snowflake worldwide FY2026 product revenue | FY2026 product revenue; Year-on-year product revenue growth |
| `r2-platform-snowflake-aviva-aviva` | `r2-platform-snowflake-aviva` | partners · Undated case inspected · Aviva data programme; provider case with customer attribution | Data migrated in the described programme |
| `r2-platform-snowflake-aviva-constraints` | `r2-platform-snowflake-aviva` | operations · Undated case inspected · Aviva scoped migration; reported design criteria | No metric card; bounded interpretation/lens |
| `r2-platform-snowflake-rac-cortex` | `r2-platform-snowflake-rac` | technology · Undated customer case inspected · RAC documented use of Snowflake Cortex | No metric card; bounded interpretation/lens |
| `r2-platform-snowflake-rac-rac` | `r2-platform-snowflake-rac` | partners · Undated customer case inspected · RAC breakdown-service operations; provider case quoting RAC personnel | No metric card; bounded interpretation/lens |

Gap: UK revenue and customer scope, independently verified migration and service outcomes, leadership and current delivery or renewal responsibilities remain unresolved.

### `/mundara/uk/technology/servicenow`

Industry context: `/mundara/uk/technology` · 8 retained projected rows in local environment · 6 selected · 3 measures · 6 lenses.

Headline requires: r2-platform-servicenow-10k-finance, r2-platform-servicenow-10k-ecosystem.

| Observation ID | Source key | Topic / period / perimeter | Selected typed measures |
| --- | --- | --- | --- |
| `r2-platform-servicenow-10k-finance` | `r2-platform-servicenow-10k` | finance · Year ended December 31, 2025 · ServiceNow worldwide consolidated results, calendar 2025 | 2025 total revenue; 2025 subscription revenue; 2025 upfront self-hosted subscription revenue |
| `r2-platform-servicenow-10k-ecosystem` | `r2-platform-servicenow-10k` | operations · Year ended December 31, 2025 · ServiceNow group cost commentary, calendar 2025 | No metric card; bounded interpretation/lens |
| `r2-platform-snow-defra-hr-case` | `r2-platform-snow-defra-hr` | partners · Undated customer case inspected · Defra group functions discussed in supplier case with named customer attribution | No metric card; bounded interpretation/lens |
| `r2-platform-snow-defra-training-case` | `r2-platform-snow-defra-training` | partners · Undated customer training case inspected · Defra ServiceNow teams; workforce case with named customer attribution | No metric card; bounded interpretation/lens |
| `r2-customer-bt-servicenow` | `r2-customer-bt-servicenow` | partners · June 2024 customer announcement · June 2024 customer announcement | No metric card; bounded interpretation/lens |
| `r2-platform-snow-grid-case` | `r2-platform-snow-grid` | partners · Undated customer case inspected · National Grid corporate IT; supplier case with named customer role | No metric card; bounded interpretation/lens |

Gap: UK-specific financials, operating leadership, customer deployment completion, commercial terms and independently evidenced outcomes require further reconciliation.

### `/mundara/uk/technology/accenture`

Industry context: `/mundara/uk/technology` · 4 retained projected rows in local environment · 4 selected · 3 measures · 4 lenses.

Headline requires: r2-service-accenture-fy26-finance.

| Observation ID | Source key | Topic / period / perimeter | Selected typed measures |
| --- | --- | --- | --- |
| `r2-service-accenture-fy26-finance` | `r2-service-accenture-fy26` | finance · Year ended 31 August 2026 · Accenture plc · FY2026 group, by type of work | Group revenue; Managed Services revenue; Consulting revenue |
| `r2-service-accenture-fy26-leadership` | `r2-service-accenture-fy26` | people · Year ended 31 August 2026 · Accenture plc · Group leadership | No metric card; bounded interpretation/lens |
| `r2-service-accenture-rtgs` | `r2-service-accenture-rtgs` | partners · Appointment published 30 July 2020 · Bank of England RTGS programme · UK wholesale payments | No metric card; bounded interpretation/lens |
| `r2-service-accenture-rt2` | `r2-service-accenture-rt2` | operations · Go-live 28 April 2025 · Bank of England RT2 service · UK | No metric card; bounded interpretation/lens |

Gap: UK financials, local leadership and contracting authorities, current client responsibilities, delivery outcomes and commercial terms need further evidence.

### `/mundara/uk/telecommunications/bt`

Industry context: `/mundara/uk/telecommunications` · 13 retained projected rows in local environment · 7 selected · 3 measures · 7 lenses.

Headline requires: bt-openreach, bt-finance.

| Observation ID | Source key | Topic / period / perimeter | Selected typed measures |
| --- | --- | --- | --- |
| `bt-openreach` | `bt` | operations · Year ended 31 March 2026 · Openreach · FY26 footprint and active connections | Premises passed; Premises connected |
| `bt-finance` | `bt` | finance · Year ended 31 March 2026 · BT Group plc consolidated · FY26 reported measures | Capital expenditure |
| `bt-ee` | `bt` | technology · Year ended 31 March 2026 · EE · population coverage | No metric card; bounded interpretation/lens |
| `bt-h127-service-revenue` | `bt-h127` | finance · Six months ended 30 September 2026 · BT Group · six months to September 2026 and 2025 | No metric card; bounded interpretation/lens |
| `bt-transformation` | `bt` | strategy · Year ended 31 March 2026 · BT Group plc consolidated · FY26 actual and FY30 target | No metric card; bounded interpretation/lens |
| `bt-business` | `bt` | partners · Year ended 31 March 2026 · BT Business · issuer-reported relationships | No metric card; bounded interpretation/lens |
| `bt-business-ai-ops` | `bt-business-ai` | partners · Announcement dated 18 May 2026 · BT Business · issuer-attributed multi-year programme | No metric card; bounded interpretation/lens |

Gap: Division-level financial reconciliation, current operating metrics, customer adoption, named contract ownership and realised transformation outcomes still need evidence. Any later perimeter change must not be folded into historical group figures without a reconciled disclosure.

### `/mundara/uk/technology/equinix`

Industry context: `/mundara/uk/telecommunications` · 2 retained projected rows in local environment · 2 selected · 0 measures · 2 lenses.

Headline requires: r2-breadth-equinix, r2-customer-dojo.

| Observation ID | Source key | Topic / period / perimeter | Selected typed measures |
| --- | --- | --- | --- |
| `r2-breadth-equinix` | `r2-breadth-equinix` | operations · Undated page inspected 2026-12-14 · Equinix | No metric card; bounded interpretation/lens |
| `r2-customer-dojo` | `r2-customer-dojo` | partners · September 2022 supplier case · September 2022 supplier case | No metric card; bounded interpretation/lens |

Gap: No eligible quantified measures establish this operator’s current UK capacity, revenue, margins, leadership or utilisation. Historical customer-case scope is not a current supplier contract or the UK telecommunications market.

## Reused Source manifests · 25 existing source keys; 35 unique observation IDs

| Source key | Publisher · original URL · period | Exact retained revision digest |
| --- | --- | --- |
| `arm` | Arm Holdings plc · [Arm Q2 FYE27 results announcement](https://newsroom.arm.com/news/arm-q2-fye27-results) · Quarter ended 30 September 2026 | `a66666e92e58f568fcd9bffcc156243e5d70cb108469d96cbc76c395b0388201` |
| `bt` | BT Group plc · [BT full-year results to 31 March 2026](https://www.bt.com/content/dam/bt-plc/assets/documents/investors/financial-reporting-and-news/quarterly-results/fy26/h2/fy26-release.pdf) · Year ended 31 March 2026 | `3627c4c7f670b4f35dfbcef5d83dca039f48f03bc13458c8db1f0b2b822b077b` |
| `bt-business-ai` | BT Group plc · [BT Business and Accenture operations programme](https://newsroom.bt.com/bt-business-collaborates-with-accenture-to-supercharge-ai-deployment/) · Announcement dated 18 May 2026 | `ab53a91919ca1c2436e54397750b23edd0df0a310f62bc3674730aca70cf7b4d` |
| `bt-h127` | BT Group plc · [BT half-year results to 30 September 2026](https://www.bt.com/content/dam/bt-plc/assets/documents/investors/financial-reporting-and-news/quarterly-results/fy27/h1/h1-fy27-media-release.pdf) · Six months ended 30 September 2026 | `bb1bf3c2d3a921300e0762cab6725bc8d7299cdd88c02c241f9fdfa4c11fbc16` |
| `r2-breadth-equinix` | Equinix · [Equinix · UK colocation footprint spans London and Manchester](https://www.equinix.com/data-centers/europe-colocation/united-kingdom-colocation) · Undated page inspected 2026-12-14 | `7cdbb00db276dc584a0e55c571fe9ca2ae78cea47da272d9dca4509773d3dbe5` |
| `r2-customer-bt-servicenow` | BT Group · [BT expands ServiceNow scope](https://newsroom.bt.com/bt-group-expands-strategic-relationship-with-servicenow-to-improve-customer-and-employee-experiences/) · June 2024 customer announcement | `326c27672c803ffe806beb174a60e1313dc7c2678cb80528fcd2bce2ff5f0b2b` |
| `r2-customer-dojo` | Equinix · [Dojo’s reported payments infrastructure spans several providers](https://blog.equinix.com/blog/2022/09/08/delivering-fast-reliable-and-secure-credit-card-payments/) · September 2022 supplier case | `be6f6c761b9138f9061d9e945cbaca8de23940a552ed0024c297e39cb0bf1dcf` |
| `r2-platform-arm-aws-new` | Arm · [AWS preview of high-frequency Graviton5 instances](https://newsroom.arm.com/news/aws-expands-arm-based-graviton5-with-new-instances) · December 2026 preview announcement | `33c6a2484f40c1da823f60f757f2b2a9c5df5467bb976f01ab1607f3f0a5a658` |
| `r2-platform-arm-fy26` | Arm Holdings plc (SEC filing) · [Arm Holdings FY2026 Form 20-F](https://www.sec.gov/Archives/edgar/data/1973239/000197323926000097/arm-20260331.htm) · FY ended March 31, 2026 | `a0cb93cb13135e3e305ea1bb8ff281fc78f8886cd3f691719b661616ad2684f0` |
| `r2-platform-arm-google-tpu` | Arm · [Google Cloud Axion and TPU 8i Max collaboration](https://newsroom.arm.com/news/google-expands-ai-infrastructure-on-arm-with-tpu-8i-max) · November 2026 architecture announcement | `9d0d0f4604aae6555b38aaf96b54760b7e2de72e6554735f09c26c07e4f6ba93` |
| `r2-platform-aws-amzn-q3` | Amazon.com Inc. · [Amazon Q3 2026 segment results](https://ir.aboutamazon.com/news-release/news-release-details/2026/Amazon-com-Announces-Third-Quarter-Results/default.aspx) · Quarter ended September 30, 2026 | `f555944506cdc33db1ae4d6ab423cac30d7095409a568851f7f6c02bc2c638e0` |
| `r2-platform-aws-astrazeneca` | Amazon Web Services · [AstraZeneca Development Assistant case](https://aws.amazon.com/solutions/case-studies/astrazeneca-case-study/) · Undated production case inspected | `3da783eec41642e53c1284183fc032f4b53012630984a7098f8cbe3788d8932b` |
| `r2-platform-aws-bedrock` | Amazon Web Services · [Amazon Bedrock model access and agent capabilities](https://aws.amazon.com/bedrock/) · Undated product page inspected | `2af1f7472d286512593d03728b410b25a4e6c44b6f063efea7e34335a52d4bbb` |
| `r2-platform-aws-uk` | Amazon UK · [AWS UK data centre investment plan](https://www.aboutamazon.co.uk/news/job-creation-and-investment/aws-plans-to-invest-8-billion-in-the-uk) · Plan for 2024 to 2028 | `228d0fdf6fc1c4b412bdec057e31fc5b73ce97804b9a31c169e8a1b339141287` |
| `r2-platform-cma-final` | Competition and Markets Authority · [UK cloud services market investigation final decision summary](https://assets.publishing.service.gov.uk/media/688b20e6ff8c05468cb7b120/summary_of_final_decision.pdf) · July 2025 final market investigation | `98b48c4874420f6fa8a5066ac79ea626cde0409af7dc08c306a2a0dfa3b59fe0` |
| `r2-platform-servicenow-10k` | ServiceNow Inc. (SEC filing) · [ServiceNow FY2025 Form 10-K](https://www.sec.gov/Archives/edgar/data/1373715/000137371526000007/now-20251231.htm) · Year ended December 31, 2025 | `1685b7f80f8d9f6618e578247b156a47b7e60d5bd7d25f622b1e71a85c9c4789` |
| `r2-platform-snow-defra-hr` | ServiceNow · [Defra service platform case](https://www.servicenow.com/customers/defra-hrsd.html) · Undated customer case inspected | `375a9f7d93211b28aa8fdea76fd1c803afca5a07bdd362c2d84c0d3a054be163` |
| `r2-platform-snow-defra-training` | ServiceNow · [Defra RiseUp workforce programme](https://www.servicenow.com/customers/defra-servicenow-university.html) · Undated customer training case inspected | `ea8e405f949041cb82d8b2de411efeca8630c532e8514771f12dd1461d9ae931` |
| `r2-platform-snow-grid` | ServiceNow · [National Grid sustainability and IT case](https://www.servicenow.com/customers/national-grid-esg.html) · Undated customer case inspected | `9b2e83dc34e3f88e9149fd66e81312c67635321a057370764a1459de7b97fba1` |
| `r2-platform-snowflake-aviva` | Snowflake · [Aviva data migration to Snowflake](https://www.snowflake.com/en/customers/all-customers/case-study/aviva/) · Undated case inspected | `18d94dbd6c89235d0ac779102cf1df81059c81280bee2b7035304a986e7460e9` |
| `r2-platform-snowflake-fy26` | Snowflake Inc. · [Snowflake FY2026 results](https://investors.snowflake.com/news/news-details/2026/Snowflake-Reports-Financial-Results-for-the-Fourth-Quarter-and-Full-Year-of-Fiscal-2026/default.aspx) · FY ended January 31, 2026 | `40173f3e5a0639446b36edb7c38e8db2dcfad5a874b0e7b7102beca04bf286b2` |
| `r2-platform-snowflake-rac` | Snowflake · [RAC call centre knowledge and Cortex AI case](https://www.snowflake.com/en/customers/all-customers/case-study/rac/) · Undated customer case inspected | `7a8a384044b3b6f667ae24f29099e0e832e0a34a7f0ac6c9defc2619f3d01a1d` |
| `r2-service-accenture-fy26` | Accenture plc · [Accenture FY2026 fourth-quarter and full-year results](https://newsroom.accenture.com/content/4q-full-fy26-earnings/accenture-reports-fourth-quarter-and-full-year-fiscal-2026-results.pdf) · Year ended 31 August 2026 | `b621c8dbc47f8b03bc41fec771bbd1a5ae31dc72bc91f74d69de7f5779b26e23` |
| `r2-service-accenture-rt2` | Bank of England · [The Bank’s renewed RTGS service goes live](https://www.bankofengland.co.uk/news/2025/april/renewed-rtgs-service) · Go-live 28 April 2025 | `683dcddf02240da8f4bd971b6987481fe376699bddd7b6cfd630d59198d41567` |
| `r2-service-accenture-rtgs` | Bank of England · [Bank of England appoints Accenture to RTGS renewal](https://www.bankofengland.co.uk/news/2020/july/boe-appoints-accenture-as-the-technology-delivery-partner-for-the-rtgs-service-renewal-programme) · Appointment published 30 July 2020 | `f108fa04fdec5fcc7848e948387c11a7b12615a01445a3c93dc92bdefc9ee6e7` |

## Why coverage is not padded

Technology: Arm contrasts IP licences/royalties and emerging silicon, AWS models a worldwide cloud segment and separate UK infrastructure plan, Snowflake consumption and bounded workloads, ServiceNow hosted versus self-hosted subscription and workflow delivery, Accenture consulting versus managed services with issuer and customer disclosure. NVIDIA, SAP, Databricks also offer strong **retained** follow-on candidates; choose this breadth-first selection to cover distinct mechanisms rather than overfill the first pass.

Telecom: BT has thirteen retained local projected rows including consolidated FY26 reporting, latest H1 FY27 disclosed service revenue, Openreach build/take-up, EE coverage, transformation and named BT Business relationships. This supports genuinely substantive core telecom reading without combining group and unit measures or implying current contract value. Equinix has two retained disclosures: UK site footprint and a historical supplier-reported vivid customer interconnection case. It supports meaningful *qualitative* enabling ecosystem context, not financial or current network-market depth. It has deliberately no metric cards.

CityFibre and VodafoneThree keep their prior two-row/one-row P6 plans and honest gaps. The historical Vodafone Group ServiceNow customer case is not evidence of VodafoneThree deployment or UK successor identity. Virgin Media O2, Telehouse, and Pulsant have one-source descriptive/advertised role summaries; Pulsant's two related rows share one page and overlap. Cellnex, PXC and TalkTalk have one retained P5.9 descriptive/ownership row each; PXC is a BT operating brand, not an independent group to sum. P5.10 nexfibre and giffgaff also describe roles, not new financial/operating evidence. These are valid directory members when eligible but would not gain material insight from a repeated executive tile or invented metric; not artificially relabelled deepened. Research next: dated entity-specific economics, capital/coverage/active connections, lineage and legal operating perimeter, named infrastructure/service roles and contract evidence, separately corroborated operational outcomes. Retain old/partial coverage and no duplication.

**Controls:** every headline has exact dependencies, every lens and typed measure is tied to its own public row, no ungated cross-entity fact in gap prose. Plans do not assign procurement mandate, Pipeline score, opportunity, completeness, or commercial fact. Display the no-measure and coverage gaps on Equinix rather than substituting industry headline values. Test withdrawal of each required row, provider path classification including BT, no new Telecom provider route, and existing visitor/subscription access/boundary regression. The fragment has not changed the staged repository or production.
