# Run 36 — 29 December 2026 · 16:00 Europe/London · Technology

**GO for independent researcher/architect review of bounded candidates only; NO-GO for Source admission, canonical/model/served acceptance, certification, integration, release or deployment.**

Exact main `c923c66a189fbdb10fa7086c517afc3c17339210` · expected parent `f66d6e9d4d3c91e4a965e8983015ee7e0ab0655a` · proposed #829 `04b4a1768890c6d960af77c7a19c9c919ec271ce`. Prior 15:00 scheduler completed; current 16:00 execution in progress; exact lease and complete changed-path proof required. LI3 review preparation separate; TPC-004 gate open.

## Measurable delivery

- 46 candidate group records: 46 materially new/revised/mixed (45 new/revised without mixed label; 1 mixed), 0 revalidation-only, 0 held-only. Arm 15, Microsoft 17, separate industry 14. 45 reported-fact/publisher-plan groups including two scope-only groups for an unattributed site proposal (MS-16/17) and two groups with held Haringey date conflicts (MS-06/07); one Arm scope inference only (ARM-15). Not an accepted atomic denominator.

- 45 distinct exact original URL/digest pairs, 41 evidence-linked, 0 prior exact pair matches; 45 not in reconciled prior index, not all new claims. 0 held claim aliases plus 29 explicit holds, 5 failed capture attempts and 0 exact retained capture-only revision revalidation(s); no assertion of Source eligibility.

- Reverified 330 exact path/ref/blob checks incl all 50 prior Technology artifact paths; 674 clean retained exact pairs (2566 traces), 411 historical groups, 195 held locators, 30 prior failed-response traces, 154 incomplete traces; 243 current bundled pairs not proof of purpose/audience eligibility; 249 intervening groups and 212 source pairs screened, 16 related context groups and 23 pairs separately, no transferred claims.

- 223 distinct typed metric pointers: 223 for candidate review, 0 reference/revalidation, 0 held/incomplete. No accepted metric denominator.

- Two existing deep partial profiles revisited; 2 strengthened, no new names/routes, no new role-level-only profiles. Cumulative 104 researched and 68 deep partial candidates unchanged. 14 before/after fields; 136 core/assurance/industry planning anchors plus 14 role obligations (150 rows, not atomic denominator); no Source admission, no accepted claims, no served change.

## Findings and exact gap dispositions

### Arm

- **R36-ARM-01 — Component identity, M33 assessment boundary and currentness gap**: The exida certificate Arm 1711153 C007, revision 1.1 issued 23 January 2021, identifies Arm Ltd Cambridge and Cortex-M33 IP revisions r1p0/r0p4. It assesses systematic capability at ASIL D and SC3/SIL3-capable against stated ISO 26262:2011 and IEC 61508:2010 requirements. The component is safety element out of context; random hardware fault prevention/mitigation is outside its certificate. The integrator/user must validate SoC/system safety. Registry listing still captures the product, but the certificate records a surveillance date of 1 May 2023, not demonstrated completion. [Disposition: new_candidate_vs_retained_inventory.]

- **R36-ARM-02 — M85 hardware integrity distinct from M33 systematic-only scope**: A separate TÜV SÜD certificate Z10 088540 0036 Rev.00, issued 2 November 2023 to Arm Ltd, records Cortex-M85 safety IP hardware integrity up to ASIL D and SIL3 and systematic capability ASIL D/SIL3 against ISO 26262:2018 and IEC 61508:2010 listed sections. It prints validity to 1 November 2028 subject to earlier cancellation. This cannot be used to fill M33 random-hardware scope or claim final system assurance. [Disposition: new_candidate_vs_retained_inventory.]

- **R36-ARM-03 — Downstream STM32U3 product and software responsibility**: STMicroelectronics November 2026 UM3737 Rev 1 explicitly covers its Cortex-M33-based STM32U3 MCU family and X-CUBE-STL software within IEC 61508-related safety installation and operation. The manual assigns user responsibilities and considers device configurations, memory/peripherals and package variation. This is a named downstream design use; arm supplies processor architecture/IP, ST supplies its MCU and related optional application software, and final system integration remains distinct. [Disposition: new_candidate_vs_retained_inventory.]

- **R36-ARM-04 — Downstream safety-control allocation and accountable owner**: The ST safety manual §3.6.1 Table 3 assigns periodic Cortex-M33 core self-test ownership to the end user or ST via X-CUBE-STL. Detection/reporting depends on the implementation; system-level conditions and user design obligations are documented separately. This concretely illustrates the allocation of integration obligations identified by exida, rather than claiming safety architecture eliminates random hardware faults. No actual test result, deployment incident rate or completion of a user safety case is reported. [Disposition: new_candidate_vs_retained_inventory.]

- **R36-ARM-05 — Security scheme governance moved to GlobalPlatform in September 2025**: The official scheme operator states Arm donated PSA Certified to GlobalPlatform in September 2025. The scheme separates security-by-design Level 1, which may apply at device/software scope, from higher-level chip assessments that use SESIP methodology. It supports OEM and cloud-service procurement specification of root-of-trust capabilities. This is a dated ecosystem-governance change, not a transfer of specific product certifications or proof of changed royalties. [Disposition: new_candidate_vs_retained_inventory.]

- **R36-ARM-06 — Corstone-1000 readiness is reference-architecture status, not Level 2 chip certification**: PSA product register reports Arm Limited Corstone-1000, hardware AN550_v1 and trusted firmware TF-M 1.5.0-332-gf8c7e5361b, Riscure lab and 2 March 2022 Level 2 Ready record. It is a pre-verified architecture combining Cortex-A/M and secure enclave for downstream system development. Ready designation is not Level 2 certification of a finished chip or actual customer deployment. [Disposition: new_candidate_vs_retained_inventory.]

- **R36-ARM-07 — Musca-B1 and trusted firmware reference-board boundary**: PSA registry record 0604565272829-10010, issued 14 February 2019, identifies Arm Limited, Musca test board B1, Cortex-M33, TF-M v1.0 Beta software and SGS Brightsight assessment under Level 1 vBeta002. Board and trusted firmware offer a development platform for RTOS and IoT developers, not application-specific certified chips. [Disposition: new_candidate_vs_retained_inventory.]

- **R36-ARM-08 — Named Winbond secure-flash reference implementation (third-party holder)**: PSA registry certificate 0716053549648-10010, issued 3 October 2019 to Winbond Electronics Corporation, records ARM SSE-200 with Winbond Secure Flash, MCU SSE-200 AN524 A1 and Secure Flash rev D, software v1.0-beta, assessed by SGS Brightsight at PSA Level 1. The 4 Mbyte secured-flash component is integrated into Cortex-M33-based platform. Winbond is certificate holder and component provider in this reference design; Arm is architecture/IP role, not declared contracting buyer. [Disposition: new_candidate_vs_retained_inventory.]

- **R36-ARM-09 — FuSa RTS software assurance: issuer claim and exact-report gap**: Arm product page describes FuSa RTS as reusable safety software building blocks and claims TÜV SÜD certification at ASIL D, SIL3, medical Class C and railway SIL4 under different standards. Safety software and compiler-support offerings address part of embedded assurance process; application-level final certification remains separate. [Disposition: new_candidate_vs_retained_inventory.]

- **R36-ARM-10 — Grace CPU product architecture and software ecosystem standards**: NVIDIA technical disclosure describes its Grace CPU design as 72 Arm Neoverse V2 cores with NVIDIA coherency fabric, standards-based SBSA and Arm SystemReady BBR compatibility. NVIDIA identifies standard Linux distributions and GCC/LLVM as software ecosystem dependencies. This is vendor product architecture, not internal Arm application inventory or licence economics. [Disposition: new_candidate_vs_retained_inventory.]

- **R36-ARM-11 — Isambard-AI UK topology, physical system and named storage dependencies**: Bristol technical report identifies HPE delivery and NVIDIA GH200, with four GH200 per compute node, 1,362 nodes and 864 GB unified address space per node; CPU memory 120 GB and GPU memory 96 GB per superchip. HPE Slingshot links and Cray ClusterStor/VAST storage define additional system dependencies. Launch separately confirms BriCS operator and 17 July 2025 facility opening. Previously counted 5,448-device fleet is context only and not re-emitted as new. [Disposition: new_candidate_vs_retained_inventory.]

- **R36-ARM-12 — Actual early service use vs first-year project and user cohorts**: Bristol reported almost 60 projects using around 100,000 GPU hours on phase 1 since the start of 2025 by 10 June. After the July 2025 formal opening, the first-anniversary 27 July 2026 publication reported around 1,000 projects and over 4,000 users in its first year. A second operator interview on 29 July describes close to 4,000 users, so only separately scoped rounded reports should be shown. Oxford researchers named as users are applying capacity to personalized cancer vaccine research; Bristol Veterinary School reports dairy-cattle research. These are actual system service usage examples, not proof of Arm direct customers, sales or completed clinical outcomes. [Disposition: new_candidate_vs_retained_inventory.]

- **R36-ARM-13 — System-level measured benchmark populations—not an Arm product score**: TOP500 University of Bristol listing reports distinct Isambard-AI phase 1 (2024) and phase 2 (2025) HPE configurations. Reported HPL Rmax and Rpeak are separate measured/theoretical system values, not Arm CPU product performance. June 2025 Bristol publication reported historical ranking not a current ranking. Both populations have different total resources and cannot be treated as a like-for-like annual trend or proof of Arm efficiency. [Disposition: new_candidate_vs_retained_inventory.]

- **R36-ARM-14 — Service-flow operation, named operator accountability and future work boundaries**: BriCS technical report describes self-service software deployment via containers, Conda/PIP and Spack. The first-year operator interview names HPE as builder and NVIDIA as GPU provider, identifies a team around 35 and describes preparations for an inference service plus BRAID high-speed storage under construction. Doubleword is named as performing underlying token-generation research on the facility; this is a named research-use participant, not a purchased contract or already operating inference service. Software and operator resource dependencies are for BriCS, not Arm internal estate or headcount. [Disposition: new_candidate_vs_retained_inventory.]

- **R36-ARM-15 — UK downstream compute deployment cannot bridge Arm group economics**: The exact Bristol operating evidence establishes a UK downstream facility using HPE/NVIDIA products containing Arm architecture, and the facility launch records UK public funding/operation context. It does not establish the UK-resident Arm entity production, direct Arm sales, royalties per device, project-level income or economic contribution. Neither facility investment, HPL benchmark nor GPU hours can be assigned to Arm UK turnover or GVA. This is an accounting/perimeter inference from the original evidence, not a new numeric economic measure. [Disposition: new_candidate_vs_retained_inventory.]



### Microsoft

- **R36-MS-01 — Shared council Azure consumption perimeter with prospective partial novation**: Brent leads shared ICT for three boroughs; current Azure contract expires 31 May 2026. In the proposed next award, Southwark is due to exit the shared service on 31 March 2028 and a contractual variation mechanism would enable partial novation of its contract element and end its consumption charges under the main contract. Distinct customer populations and future accounting boundaries; avoid double count of the same shared provision in all three councils. [Disposition: new_candidate.]

- **R36-MS-02 — Azure usage pricing, reseller recommendation and control economics**: Officers recommend Bytes Software Services Limited via further competition in KCS Y23065. Two valid bids; no fixed price evaluated because expenditure is consumption-based; 90% weighting quality/added value and 10% social value. Forecast aggregate maximum £4.5m excluding VAT over three years, no fixed annual consumption commitment; budgeted usage recharged to boroughs. Voluntary ten-day standstill stated, award subject to call-in. Recommendation not proof of executed award. [Disposition: new_candidate.]

- **R36-MS-03 — NAO named licensed product, awarded reseller and value basis**: NAO identifies award to Phoenix Software Ltd (Companies House 02548628) via Healthtrust Europe ICT Solutions framework, to continue Microsoft enterprise subscription licences and Azure services. OCDS award status active in that release, start/end dates as stated; £6.6m estimated upper value inclusive VAT. This is a named reseller and Microsoft product dependency, not direct award to Microsoft or actual cash payment. [Disposition: new_candidate.]

- **R36-MS-04 — Kent distinct fixed licence and variable Azure cost forecasts**: Kent reports E5 use since 2020, a three-year 2023 contract with Bytes Software Services Ltd expiring June 2026, and recommendation for a direct award renewal through KCS Y23065 with existing partner. Based on current use the estimate is £12.3m licensing plus £3m Azure consumption over three years; standard term without extensions. These two distinct budget lines clarify subscription and consumption roles and are not actual realised spend or direct Microsoft revenue. [Disposition: new_candidate.]

- **R36-MS-05 — Kent licensed service stack and operational dependencies**: Kent describes E5 usage for Teams communications, Power BI analytics, external data sharing, enhanced identity/access management, email/files threat controls and auto-classification/governance. Azure supports the council’s cloud-first move from on-premises storage. Bytes also provides licence/estate optimisation support. Proposed delegated authority is Director of Technology with Deputy Leader consultation. This is customer-side service dependency and procurement accountability, not Microsoft internal hierarchy or control-efficacy measurement. [Disposition: new_candidate.]

- **R36-MS-06 — Haringey public tender evidence, anonymous bidder and contradictory revision dates**: The report describes 41 framework suppliers, 16 tender views and four final bids, with evaluation weighting 70% price, 20% quality and 10% social value. Bidder A is recommended with stated bid £4,510,098.65 and published maximum award value £5,445,000. Historic 2021 Bytes award for licensing distinguished from the anonymised new winner; no name inferred. The printed March 2025 meeting date conflicts with 2026 tender chronology and §6.2 contains an impossible 31 April date; retain unresolved conflict and verify exact revision before use. [Disposition: new_candidate_with_held_revision_conflict.]

- **R36-MS-07 — Haringey existing E5 migration, annual licence adjustment and alternatives**: Buyer reports prior Bytes licensing, 2023 E3-to-E5 contract variation and use of E5 native applications/security partly replacing older systems. Enterprise licensing permits annual volume/product adjustment; future consideration of role-based E3/E5 mix is planned. Buyer cites Gartner and 31ten Consulting reviews supporting procurement approach; the underlying reviews are not supplied. Buyer states non-Microsoft alternatives would disrupt existing processes; contextual procurement assessment, not universal switching-cost evidence or objective competitive score. [Disposition: new_candidate_with_held_revision_conflict.]

- **R36-MS-08 — MFT existing clinical and corporate licence populations, separate future licence expansion**: Trust reports ambient voice Dragon Copilot deployed to hundreds of clinicians and around 1,500 Microsoft 365 Copilot licences provided across a range of roles. Under an announced three-year Enterprise Agreement, the trust says it will receive an additional 6,500 Microsoft 365 Copilot licences annually, enabling access for corporate staff and approx.1,600 frontline colleagues. Keep existing provided licence stock, future annual licence entitlement and expected access distinct; not unique users or national NHS total. [Disposition: new_candidate.]

- **R36-MS-09 — MFT HR, finance and recruitment agents; announced factory and human review**: MFT reports AI agents already supporting forecasting in finance, routine HR queries and recruitment-process elements. Planned Agent Factory would enable teams to design automation across administration, finance and information governance with human review protections; training and development investment planned but amount not stated. Source identifies Mark Cubbon as MFT CEO and Darren Hardman as Microsoft UK & Ireland CEO at publication (the latter prior retained role revalidation only, not new appointment or date). Early HR pilots suggest up to half reduction in time on some admin tasks; methodology, population, actual rollout/recovery and cash effect absent, so keep as possible result only. [Disposition: new_candidate.]

- **R36-MS-10 — CHFT site-specific clinical pilot and AI governance responsibility**: Board paper reports TIME three-year digital innovation programme launched March 2026, training in Copilot and new guidance. AI governance and ethics committee provides separate oversight; Board will prioritise five initial ideas to pilot. Current Dragon Copilot trial covers Huddersfield Royal Infirmary Emergency Department and Calderdale Royal Hospital Cardiology Outpatients. Trust reports less administration and more patient interaction qualitatively, not quantitative clinical effect. [Disposition: new_candidate.]

- **R36-MS-11 — Hertfordshire local free licence access and pending governance board**: Previous minutes report the Trust received 1,000 Microsoft Copilot licences free of charge until March 2027 under NHS Copilot programme; AI Governance Board being established for future adoption. A nominal free access period to this trust is not proof of zero national programme cost or vendor revenue; this is local received entitlement and governance status, not number of active users. [Disposition: new_candidate.]

- **R36-MS-12 — RUH Bath distinct prospective clinical-administration licences and usage monitoring**: Board action log identifies Chief Digital and Information Officer responsibility for clinical administration update. A limited, unquantified number of Copilot Premium licences will be made available to administrators alongside clinicians using Dragon Copilot ambient voice; Care Organisation will identify return on investment and NHS England usage monitoring is planned. This is a documented prospective rollout/control arrangement, not realised returns or entitlement count. [Disposition: new_candidate.]

- **R36-MS-13 — Ambulance service operational information workflow and human decision responsibility**: YAS reports two years participating in NHS England programme with access, training and governance. Staff use Copilot to summarise reports and meetings, structure operational briefings and draft/organise documents; staff retain final output responsibility. Customer reports access benefits for neurodivergent colleagues, including dyslexic staff, and national case study. Narrative only, no clinical decision-making or direct patient outcome measurements. [Disposition: new_candidate.]

- **R36-MS-14 — Newham complaints drafting, qualitative outcome and local human approval**: Trust reports Microsoft Copilot used in complaints response drafting, with staff review/approval and human-led patient contact, investigations and clinical decisions. It reports drafting time reduced by more than half over six months, more/faster responses and fewer reopened cases; exact counts, time sample, baselines and evaluation design not disclosed. Further guidance across hospitals being developed. Reported outcome for a local workflow only, not improved clinical outcome or cash saving. [Disposition: new_candidate.]

- **R36-MS-15 — Named Dragon product on AVT self-certified registry, local assurance still required**: Registry lists Microsoft Dragon among 31 suppliers after supplier-provided evidence against inclusion criteria. NHS England describes it as self-certified information to support procurement/assurance; assurance and decisions remain with each local NHS organisation. Membership is not a contract, regulator certification, market share or assertion every NHS deployment passes controls. Registry indicates broader AVT role population and distinguishes admission-list state from local clinical approval. [Disposition: new_candidate.]

- **R36-MS-16 — Microsoft Campus redevelopment: location association is not Microsoft delivery or property ownership**: Earley Town Council identifies proposed development on site of Microsoft Campus; July consultation brochure explicitly presents an emerging data centre proposal and independent project team, and October council notice links application 262274. Brochure identifies BCS Consultancy as project manager, Arup planning consultant, Twelve Architects as project architects and Hilson Moran engineering consultancy (project-side roles only). Neither source establishes Microsoft owner, developer, tenant, construction party or operating capacity; application content/decision could not be validated from public adjacent authority shell. Distinguish site name from provider infrastructure. [Disposition: new_candidate.]

- **R36-MS-17 — Thames Valley proposal grid and onsite supply dependency, forecast scale stay outside MS estate**: Consultation proposal specifies approx.72MW IT data centre over approx.5.3 hectares; project proposes natural-gas fuel cells pending additional grid capacity and progressively more grid power when capacity becomes available. Brochure forecasts up to 245 construction jobs, at least 115 FTE operational roles and over £200m construction investment. These are developer-project projections, not Microsoft capacity, emissions, workforce/SIC, capex or actual UK GVA; material dependency context only. Explicitly separate grid capacity constraint from quantified realised performance. [Disposition: new_candidate.]



### Separate industry obligations

- **R36-UKT-01 — Telecommunications Services cross-border product series**: October Pink Book annual product series records 2025 exports £8,513m, imports £4,661m and net balance £3,852m. Three annual periods are retained separately; not an industry revenue or value-added total. [Disposition: new_candidate.]

- **R36-UKT-02 — Computer Services cross-border product series**: October Pink Book annual product series records 2025 exports £33,081m, imports £11,007m and net balance £22,074m. Three annual periods are retained separately; not an industry revenue or value-added total. [Disposition: new_candidate.]

- **R36-UKT-03 — Information Services cross-border product series**: October Pink Book annual product series records 2025 exports £12,032m, imports £2,532m and net balance £9,500m. Three annual periods are retained separately; not an industry revenue or value-added total. [Disposition: new_candidate.]

- **R36-UKT-04 — October-to-December annual revision bridge**: October 2025 aggregate export/import/balance £53,626m/£18,200m/£35,426m becomes £53,726m/£18,400m/£35,326m in December. Revision +£100m/+£200m/−£100m respectively; exact old and new vintage both preserved. [Disposition: mixed_revised_candidate.]

- **R36-UKT-05 — Latest quarterly cross-border activity**: Q3 2026 exports £14,242m, imports £5,050m, balance £9,192m; three 2026 quarters are partial year. Nine quarters retained, no annualisation. [Disposition: new_candidate.]

- **R36-UKT-06 — IP-rights flows distinct from software sales and R&D services**: CY2025 distribution-of-software IP charges show £4,842m exports and £5,095m imports; R&D outcomes £9,143m exports and £10,214m imports. IP total includes other categories. R&D outcomes and provision of R&D services are different products. [Disposition: new_candidate.]

- **R36-UKT-07 — IP charges latest interim**: Total IP charge flows in Q3 2026 are £8,773m exports, £6,970m imports and £1,803m balance. CY2025 aggregate remains £30,638m/£25,391m/£5,247m in December; detailed product split not updated in this table. [Disposition: new_candidate.]

- **R36-UKT-08 — Digital-sector industry and traded-product bases are not interchangeable**: The 2021 report uses commodity border movement for goods and industry of the business for services. £38.1bn imported and £13.8bn exported goods are distinct from business service imports £34.1bn and exports £59.3bn. Telecom services are a subset of Digital; 2023 DCMS report excludes Digital. [Disposition: new_candidate.]

- **R36-UKT-09 — Measurement of order mode versus delivery mode**: ONS reports website sales outside UK £77.8bn for 2021; DES paused in 2023 for quality redevelopment. 2023 Mode 1 import £166bn and export £315bn are remote-delivery proxies, not strictly digitally delivered; ordering and delivery can overlap. [Disposition: new_candidate.]

- **R36-UKT-10 — Household digital imports coverage gap**: ONS experimental card proxy estimates £50.5bn household digitally ordered imports in 2025, using settlement values and a Visa ratio. 2019–25 series reflects the method, not an observed flow of UK-produced technology. [Disposition: new_candidate.]

- **R36-UKT-11 — Platform intermediary vs underlying service**: ONS revised streaming import estimation in September 2025 (historical revisions £0.7–2bn in EBOP 11.1). Separately estimated fees to foreign short-let intermediation platforms for UK-host stays and UK users £118m in April 2026; development method not yet implemented in accounts. [Disposition: new_candidate.]

- **R36-UKT-12 — Security governance and smaller enabling roles**: Plan proposes active Cyber Essentials or equivalent for public suppliers, NCSC guidance and assured response support, Defence Cyber Certification adoption, board accountability and possible reporting requirement. Over 40 commitments to 2028 with 2027 implementation update. Distinguish actual enacted obligations from proposals. [Disposition: new_candidate.]

- **R36-UKT-13 — Defensive technology programmes and funding boundaries**: Plan announces memory-safe technology adoption, agentic incident response, public sector AI defence, vulnerability response centre, Cyber Shield, and research commercialisation. £25m Challenge Fund is within £60m Cyber Shield phase one. Repeated announcements and possible wider funding overlap not summed. [Disposition: new_candidate.]

- **R36-UKT-14 — Skills and transition milestones**: Plan seeks TechFirst reach of one million children by 2029 and up to 1,000 undergraduate scholarships annually. NCSC post-quantum migration milestones include higher-priority service target 1 January 2031 and wider milestones to 2035. These are future plans, not enterprise migration status. [Disposition: new_candidate.]



## Independent P6.1/P6.2 handoff

- P6.1: group versus legal and geographic business scope; IP rights, operating services, traded goods/service products, SIC and digital order/delivery distinct. No UK GVA allocation or cross-sector double count.

- P6.2: proposed native views on actual existing routes; legal/perimeter labels, dates, comparative basis and candidate Source state. Named roles and service transitions require independent binding, contract/scope review and Source permission.

- TPC-004 gate remains open. No integration, certification, Source, schedule, permissions, runtime or deployment change.

- 17:00 Telecommunications: re-read head/register/scheduler, prioritise VodafoneThree and CityFibre gap closure or next highest-value evidence-rich existing candidate after dedupe. Technology returns 22:00: independently bind Arm/Microsoft legal/reporting scopes, verify latest applicable periods and remaining material peers/dependencies, Source review and exact technology/telecom overlap.

- 00–15 scheduler completed; 16 candidate delivery only upon exact verified commit. 119 planned accelerated opportunities; 17 due, Banking, Aviation, Central Government, Energy & Utilities and Technology three each; Telecommunications two, no blocked slots exposed so far. Stop 2 Jan 22:00 London unchanged; no reliable usage measure.

## Review artefacts

- [2026-12-29-run-36-technology-certification-arm-observations.json](2026-12-29-run-36-technology-certification-arm-observations.json)

- [2026-12-29-run-36-technology-certification-microsoft-observations.json](2026-12-29-run-36-technology-certification-microsoft-observations.json)

- [2026-12-29-run-36-technology-certification-industry-observations.json](2026-12-29-run-36-technology-certification-industry-observations.json)

- [2026-12-29-run-36-technology-certification-retained-exact-revision-pairs-01.json](2026-12-29-run-36-technology-certification-retained-exact-revision-pairs-01.json)

- [2026-12-29-run-36-technology-certification-retained-exact-revision-pairs-02.json](2026-12-29-run-36-technology-certification-retained-exact-revision-pairs-02.json)

- [2026-12-29-run-36-technology-certification-retained-exact-revision-pairs-03.json](2026-12-29-run-36-technology-certification-retained-exact-revision-pairs-03.json)

- [2026-12-29-run-36-technology-certification-retained-prior-group-index-01.json](2026-12-29-run-36-technology-certification-retained-prior-group-index-01.json)

- [2026-12-29-run-36-technology-certification-retained-prior-group-index-02.json](2026-12-29-run-36-technology-certification-retained-prior-group-index-02.json)

- [2026-12-29-run-36-technology-certification-retained-prior-claim-relationship-pointer-index-01.json](2026-12-29-run-36-technology-certification-retained-prior-claim-relationship-pointer-index-01.json)

- [2026-12-29-run-36-technology-certification-retained-prior-Run30-requirement-pointers-01.json](2026-12-29-run-36-technology-certification-retained-prior-Run30-requirement-pointers-01.json)

- [2026-12-29-run-36-technology-certification-retained-prior-Run30-requirement-pointers-02.json](2026-12-29-run-36-technology-certification-retained-prior-Run30-requirement-pointers-02.json)

- [2026-12-29-run-36-technology-certification-retained-inventory.json](2026-12-29-run-36-technology-certification-retained-inventory.json)

- [2026-12-29-run-36-technology-certification-authority-manifest.json](2026-12-29-run-36-technology-certification-authority-manifest.json)

- [2026-12-29-run-36-technology-certification-source-manifest.json](2026-12-29-run-36-technology-certification-source-manifest.json)

- [2026-12-29-run-36-technology-certification-deduplicated-delta.json](2026-12-29-run-36-technology-certification-deduplicated-delta.json)

- [2026-12-29-run-36-technology-certification-requirements-and-field-gap-matrix.json](2026-12-29-run-36-technology-certification-requirements-and-field-gap-matrix.json)

- [2026-12-29-run-36-technology-certification-economic-experience-handoff.json](2026-12-29-run-36-technology-certification-economic-experience-handoff.json)

- [2026-12-29-run-36-technology-certification-candidate-QA.json](2026-12-29-run-36-technology-certification-candidate-QA.json)
