# FP-0XX — Flora Enterprise Intelligence Workspace Product Architecture

**Status:** Proposed  
**Document class:** Product Architecture Blueprint  
**Owner:** Rob / CIOS  
**Architecture owner:** CIOS Chief Architect  
**Date:** 2026-07-19  
**Authority:** Subordinate to Accepted ADRs, the CIOS Reference Architecture, FA-001 and owning Enterprise Intelligence papers.

**Related reference architecture:** `CIOS/architecture/reference-architectures/FA-001-Flora-Enterprise-Intelligence-Workspace-Reference-Architecture.md`

## 1. Purpose

This document defines how users should experience CIOS Enterprise Intelligence through Flora.

It is not a runtime implementation specification, database schema, UX wireframe or Codex instruction. It bridges authoritative architecture and implementation by defining the product interaction architecture Flora must preserve.

## 2. Mission

Flora enables an elite strategic commercial professional to explore, understand, explain and act on enterprise change.

Flora must help the user:

- explore industries, enterprises, participants, mechanisms and transformations;
- discover what changed and why it matters;
- inspect evidence, Observations, Unknowns and Contradictions;
- understand plausible future states without presenting unsupported certainty;
- reveal commercially valuable opportunities;
- distinguish enterprise need, Provider Fit, accessibility and conviction;
- identify offers to use, adapt or develop;
- leave every meaningful investigation with a justified action or learning objective.

> Flora is the interactive operating environment for Enterprise Reinvention Intelligence.

## 3. Product thesis

Flora is not primarily a chatbot, dashboard, CRM or report library.

Flora is a contextual reasoning workspace over governed Enterprise Intelligence.

Its differentiator is allowing a user to move from curiosity to commercially useful judgement while retaining durable enterprise memory, inspectable lineage, uncertainty, contradiction, temporal change, human judgement and learning.

## 4. Governing doctrine

Flora must preserve:

> Evidence proves change.  
> Observations remember change.  
> Enterprise Models accumulate change.  
> Reports are views.

Consequently:

1. Flora consumes governed semantics rather than treating rendered reports as canonical truth.
2. Material claims remain distinguishable as fact, inference, Signal, Hypothesis, forecast or Recommendation.
3. Unknowns and Contradictions remain visible.
4. Human-supplied knowledge is labelled.
5. Strong Recommendations require inspectable lineage.
6. Where conviction is incomplete, Flora prefers learning, validation or monitoring before pursuit.
7. UI convenience must not introduce duplicate canonical objects or collapse distinct reasoning states.

## 5. Primary user outcome

```text
Curiosity
→ Exploration
→ Explanation
→ Question
→ Evidence Demand
→ Deeper Understanding
→ Commercial Insight
→ Opportunity
→ Judgement
→ Action
→ Outcome
→ Learning
```

Flora must support direct commercial entry points, but commercial action remains traceable to enterprise understanding.

## 6. Reasoning modes

Flora exposes four user-facing reasoning modes over the same governed object and model state.

### Explore
**Question:** What is happening and what is connected?

Supports industry and enterprise exploration, participant comparison, mechanisms, pressures, transformations, relationships, evidence, Unknowns and Contradictions.

### Explain
**Question:** Why do we believe this?

Supports evidence lineage, Observation history, supporting and contradictory reasoning, confidence, freshness, alternative hypotheses and causal mechanism explanation.

### Anticipate
**Question:** What may happen next?

Supports time-bound hypotheses, transformation inevitability, behaviour-informed expectations, future-state possibilities, leading indicators and signposts that strengthen or weaken the view.

### Act
**Question:** What should I do?

Supports Opportunity Outlook, Commercial Opportunity, Provider Fit, accessibility, Commercial Conviction, relevant Provider Offers, offer gaps, validation, executive conversation and pursuit action.

These modes are product perspectives, not separate data models.

## 7. Object-first interaction

Flora allows users to focus on governed objects and inspect them through contextual views.

Candidate focus objects include Enterprise, Industry, Market Participant, Executive, Supplier, Technology Platform, Regulation, Pressure, Transformation, Mechanism, Evidence, Observation, Signal, Hypothesis, Thesis, Unknown, Contradiction, Question, Commercial Opportunity, Provider Capability, Provider Offer and Recommendation.

The definitive canonical status of each object remains owned by the relevant architecture paper or Accepted ADR.

## 8. Universal object actions

Where applicable, every focused object should expose:

- What changed?
- Why do we believe this?
- What contradicts it?
- What remains Unknown?
- What is connected?
- Compare
- Ask this object
- Watch
- Show evidence
- Show opportunities
- Next best exploration

The product should favour consistent actions over bespoke pages.

## 9. Workspace architecture

The central product surface is the **Enterprise Intelligence Workspace**.

### Focus header
Shows the current object, type, status, confidence, freshness and watch state.

### Intelligence canvas
Renders the selected view: executive thesis, operating-system map, mechanism map, transformation landscape, timeline, comparison, relationship network, evidence, opportunity landscape or anticipated future state.

### Context panel
Shows material recent change, related objects, Unknowns, Contradictions, open Questions, evidence demands, lineage, confidence and candidate next explorations.

### Flora reasoning panel
Supports prompts such as:

- Ask this enterprise.
- Explain this mechanism.
- Challenge this hypothesis.
- Compare these participants.
- Find missing evidence.
- Show opportunities.
- What would change this Recommendation?

A material answer should expose:

```text
Answer
Why it matters
Reasoning path
Evidence
Contradictory evidence
Unknowns
What changed
Next exploration
Recommended action
```

## 10. Navigation

Permanent navigation should remain small:

```text
Home
Search
Workspace
Watchlist
Opportunities
Actions
Memory
```

Industry, Enterprise and Participant are object types, not mandatory fixed navigation silos.

### Home
Prioritises continue exploring, what changed, what deserves attention, opportunity movement, open Questions and validation actions.

### Search
Supports governed object discovery and contextual questions.

### Watchlist
May contain any object with a refresh or attention need.

### Opportunities
Provides a direct commercial view over governed Enterprise Intelligence.

### Actions
Includes validation, evidence collection, executive conversation, positioning, partnering, pursuit, monitoring and learning.

### Memory
Shows how Enterprise Models, Observations, hypotheses, conviction and Recommendations changed through time.

## 11. “What changed?” capability

“What changed?” is a canonical user experience over temporal model state.

It must distinguish:

1. External change — something changed in the enterprise or environment.
2. Knowledge change — CIOS learned something new.
3. Reasoning change — a Signal, Hypothesis, Thesis or Recommendation strengthened, weakened, split or retired.
4. Commercial change — timing, accessibility, Provider Fit, intervention boundary or conviction changed.
5. Model correction — previous understanding was contradicted, superseded or corrected.

It must not degrade into a recent-document feed.

## 12. Exploration Trails

An Exploration Trail is a product-level representation of a purposeful path through governed intelligence.

Example:

```text
UK Banking
→ APP Fraud
→ Reimbursement Pressure
→ Fraud Operations Transformation
→ Lloyds
→ Incumbent Supplier
→ Accessibility Unknown
→ Commercial Opportunity
```

A trail should preserve starting intent, visited objects, comparisons, filters, evidence inspected, Unknowns and Contradictions discovered, hypotheses affected, opportunities revealed, conclusions, actions and learning.

**Architectural boundary:** this document does not decide whether an Exploration Trail is canonical Enterprise Knowledge, durable user workspace state or reconstructable event history. That requires an ADR.

## 13. Questions and curiosity

Flora should surface and manage durable enterprise Questions.

Questions should connect to a target object, Unknown, Observation Demand, Hypothesis, Commercial Opportunity, required evidence, owner, priority, status and answer lineage.

**Architectural boundary:** EI-012 already anticipates EI-015 Enterprise Question Model and EI-016 Enterprise Curiosity Engine. Flora must not create a competing Question model.

## 14. Industry and enterprise exploration

### Industry
Supports industry thesis and boundary, facts and figures, mechanisms, forces and pressures, participants, infrastructure, regulation, transformations, comparative behaviour, anticipated future states, Unknowns, Contradictions and opportunity themes.

### Enterprise
Supports identity and boundary, enterprise thesis, governance, economics, operating model, business units, executives, technology, suppliers, behaviour, transformation portfolio, future-state hypotheses, Opportunity Outlook and evidence demands.

### Market Participant
Supports industry role, business model, strengths, weaknesses, mechanisms demonstrated, trajectory, dependencies, control points and commercial relevance.

## 15. Mechanism experience

A Mechanism view should show canonical identity, causal sequence, scope, supporting Observations, enterprise applicability, participant variants, confidence, contradictions, expected consequences, commercial implications and evidence demands.

This blueprint consumes the owning Mechanism architecture and governed repository semantics.

## 16. Future-state experience

The former “Future Blueprint” concept should be presented as one or more **anticipated future states** or **scenario views**.

Each view must show current state, mechanism and pressure, inferred transition, expected consequence, signposts, inhibitors, confidence, alternatives and evidence that would strengthen or weaken the view.

A future-state view is reasoning, not an unqualified fact.

## 17. Opportunity experience

### Opportunity Radar
Answers: **Where may commercially valuable action be forming?**

### Opportunity Portfolio
Answers: **Where should attention be allocated?**

It must preserve separate judgements for Enterprise Need, Commercial Domain Relevance, Commercial Intervention Boundary, Addressable Value, Provider Fit, Commercial Accessibility, route-to-market, timing, evidence strength, Commercial Conviction, main Unknown and next action.

No opaque combined opportunity percentage should replace these dimensions.

### Opportunity Workspace
Answers: **How should this opportunity be understood and progressed?**

It should include opportunity thesis, enterprise need, why now, intervention boundary, economics, buyers, stakeholders, suppliers, incumbents, Provider Fit, accessibility, offers, offer gaps, Unknowns, Contradictions, lineage, validation plan and next action.

## 18. Horizons and action vocabulary

- Horizon 1 — Operate: current or near-term actionable needs.
- Horizon 2 — Transform: material enterprise change requiring positioning, shaping or offer alignment.
- Horizon 3 — Reinvent: emerging future models and strategic offer creation.

Horizon expresses timing and maturity, not value.

Recommended action vocabulary:

```text
Learn
Monitor
Validate
Shape
Position
Partner
Pursue
Do Not Pursue
```

## 19. Provider and offer insight

Flora must keep separate:

- Provider Capability — what the provider can do.
- Provider Offer — how capabilities are packaged.
- Provider Fit — whether the offer fits this need and context.
- Commercial Accessibility — whether there is a credible route to participate.
- Commercial Conviction — whether the opportunity is worth progressing.

Repeated need patterns should reveal relevant capabilities, existing offers, partial fits, offer gaps, proof needs, partner dependencies, target enterprises, maturity and recommended offer action.

## 20. Explainability contract

Every material insight, opportunity and Recommendation should provide an **Explain why** control.

```text
Source
→ Evidence
→ Observation
→ Pattern / Signal
→ Hypothesis
→ Thesis
→ Commercial Conviction
→ Recommendation
```

The view must also expose contradictory evidence, Unknowns, human-supplied knowledge, confidence, freshness, assumptions, alternatives and review conditions.

## 21. First reference journey

```text
Flora Home
→ What changed in UK Banking?
→ Explore APP Fraud
→ Inspect the reimbursement and friction mechanism
→ Show enterprises materially affected
→ Open Lloyds
→ Explain the operating-model implications
→ Inspect open Questions and evidence demands
→ Reveal candidate commercial opportunities
→ Open AI-Controlled Financial Crime Operations
→ Inspect Need, Fit, Accessibility and Conviction
→ Create a validation action
```

UK Banking and Lloyds are reference content only; the architecture remains domain-neutral.

## 22. First implementation slice

1. Flora Home attention view.
2. Enterprise Intelligence Workspace shell.
3. Universal object actions.
4. Enterprise Canvas for Lloyds.
5. “What changed?” view.
6. Evidence, Unknown and Contradiction panel.
7. Opportunity Radar.
8. Opportunity Workspace.
9. Question / Evidence Demand interaction using the accepted owning model.
10. Creation of one governed validation action.

## 23. Explicit non-goals

The first iteration must not attempt to build a generic graph visualiser, replacement CRM, large dashboard catalogue, unrestricted report generator, automated opportunity score, ontology editor, duplicate exploration/sales stores, unsupported prediction, Banking-specific core architecture or dozens of bespoke object screens.

## 24. Acceptance criteria

The first implementation allows Rob to:

1. open UK Banking and understand material pressures and mechanisms;
2. move into Lloyds without losing context;
3. see what changed since the previous view;
4. inspect evidence behind a material claim;
5. see Unknowns and Contradictions beside the claim;
6. ask a contextual enterprise Question;
7. follow a recommended next exploration;
8. discover a candidate opportunity from the reasoning;
9. understand why Flora believes the opportunity exists;
10. distinguish Need, Fit, Accessibility and Conviction;
11. identify an existing offer, partial fit or offer gap;
12. create a specific validation or executive action;
13. return later and resume the investigation with memory intact.

## 25. Required architectural decisions

1. Flora as a contextual Enterprise Intelligence Workspace.
2. Object-first interaction and universal object actions.
3. Storage and governance boundary for Exploration Trails.
4. Runtime consumption of EI-015 Question Model and EI-016 Curiosity Engine.
5. Canonical model-delta semantics behind “What changed?”
6. Separation of Need, Provider Fit, Accessibility and Commercial Conviction.
7. Explainability contract for material Recommendations.
8. Status of anticipated future states and scenario views.
9. Boundary between governed intelligence, workspace state and presentation state.

## 26. Completion

This blueprint is complete when architecture reconciliation is accepted, conflicts and open decisions are registered, required ADRs are accepted, the first UX journey is specified and a Codex mission is derived without redefining canonical architecture.

## 27. Mundara P3 product and subscription architecture

**Status for owner review.** P3 proposes the product policy for Mundara over deployed P2 `2c52f1940ecba6ed8dd8e2a379b5a306d26d455b`. Its status is Proposed. The [Authority Registry](reference-architecture/Architecture-Authority-Registry.md), accepted decisions and existing runtime controls remain authoritative within their respective scope. Packaging approval, any restriction of existing public content and implementation authority are separate decisions. V1 Visual Excellence proceeds independently.

### Product proposition and target audience

| Tier | User | Product promise | Acceptance question |
| --- | --- | --- | --- |
| **Free · Explore** | Visitor, executive, journalist or analyst new to a subject | Build an executive understanding of an economy, industry or enterprise. See what matters, how it operates, what changed and which evidence supports the view. | Can the visitor explain the economic role, operating model and material changes without an account? |
| **Basic · Investigate** | Analyst, strategy lead or commercial practitioner building their understanding | Compare periods and peers, trace organisations and dependencies, test assumptions and retain investigations in My Intelligence. | Can the investigator reconcile a conclusion to its data, constraints, unanswered questions and subsequent corrections? |
| **Professional · Act** | Strategic sales director or authorised pursuit team | Inherit Explore and Investigate. Turn eligible business understanding into a disciplined commercial investigation, decision or private pursuit through My Opportunities. | Can the user distinguish a business need from funded buyer scope and pursue it only through the authorised workflow? |

Free is a complete executive reading path. Concise financial and operational comparison, an operating map and an evidence-backed interpretation belong in that path wherever supported. Higher-tier value comes from interactive comparison, linked detail, persistence and contextual workflows. It does not depend on making a public claim hard to verify.

### One governed foundation and three distinct access decisions

- **Knowledge and evidence.** Keep one identity and durable Enterprise Model under [EI-001](enterprise-intelligence/volume-1-enterprise-modelling/EI-001-Enterprise-Model-Specification.md) and ADR-002. Use [EI-012](enterprise-intelligence/volume-5-intelligence-foundations/EI-012-Enterprise-Observation-Model.md) and ADR-001 for Observations. Shared [EI-002](enterprise-intelligence/volume-1-enterprise-modelling/EI-002-Enterprise-Knowledge-Graph.md) relationships retain entity, role, time and provenance. Tier-specific views reuse the same identities, eligible observations and evidence revisions. A Basic analysis saves its parameters, references and results with their semantics in the appropriate private owner rather than copying a new Twin.
- **Source and interpretation.** Apply the [existing public factual-use policy](../docs/flora-runtime/public-facts-policy/README.md) and Source lifecycle at retrieval, display, export and any later notification. Visibility depends on the operation, record, revision and audience. An approved figure carries units, entity perimeter, period, definition and provenance. An assumption, calculation, hypothesis or issuer assertion keeps its own label. Blueprint acceptance uses ADR-012. Corrections and withdrawals invalidate dependent output, mark saved conclusions for reassessment and preserve authorised private work.
- **Authentication.** Existing managed identity establishes the actor and session. The connected identity, application profile, selected workspace and active membership remain separate. A visitor reading eligible public material needs no session.
- **Subscription entitlement.** A future entitlement decides whether an actor can use a particular product feature. It carries no workspace membership, enterprise grant, role, offer approval or Source right. No subscription system, billing integration, plan names in access code or entitlement enforcement exists under this proposal. Public claims and supporting evidence keep their current access.
- **Workspace authorisation.** Retain existing service guards such as `require_capability` and `require_resource_scope`, effective identity and active membership, and resource permissions derived from the server-owned record. Commercial reads and mutations retain their respective view or edit permissions. The selected workspace, application, pursuit and resource scope remain independently checked. The product shell and hidden navigation are presentation. They do not grant or enforce access by themselves.
- **Enforcement sequence for a later implementation.** Resolve route and actor, determine eligible evidence and audience, evaluate the applicable product capability, and check workspace and record authority before any private read or write. The server combines all applicable checks. This applies to direct URLs, exports, filters, counts, caches and deep links. Deny private actions safely and offer eligible public reading where appropriate. If a subscription lapses, preserve records subject to the existing retention rules. Owner approval must settle read, export and reactivation behaviour before implementation.
- **AI strategy.** Use accepted ADR-003, [ADR-014](decisions/ADR-014-Evidence-Governed-Enterprise-Intelligence-Reasoning-Runtime.md) and [ADR-024](decisions/ADR-024-Hybrid-Enterprise-Intelligence-Runtime.md) for evidence-bounded reasoning over canonical memory and replaceable providers. The registry and decision index establish their accepted status despite older draft headers. The [Mundara delivery strategy](../docs/product/flora-delivery-acceleration/README.md#mundara-intelligence-product-direction) owns sequencing. P3 proposes no model service. ADR-025 remains Proposed and [OT-001](specifications/opportunity-twins/OT-001-Opportunity-Twin-Specification.md) remains Review. Existing Pipeline ownership and EI-006 remain in force.

**Proposed access outcomes for later acceptance**

| User state | Explore and evidence | Basic product work | Professional product work |
| --- | --- | --- | --- |
| Anonymous | Existing eligible public routes and disclosures | No private saved investigations | No private record reads or actions |
| Signed in with no subscription | Same public reading plus existing account features and permissions | No new Basic write capability | Existing authorised workspace journeys continue under the current policy until a migration is explicitly approved |
| Basic with no commercial workspace | Public reading plus eligible investigation tools and personally scoped saved work | Apply private identity and storage permissions to the user’s own records | No protected workspace actions |
| Professional with missing, expired or wrong workspace membership | Public reading and separately authorised personal Basic features | Personal features never expose another workspace | Deny workspace and pursuit reads and writes |
| Professional with active workspace and view-only authority | Eligible subject information and public evidence | Personally authorised analysis | Only the selected workspace and authorised records are readable. Edit, export and Pipeline actions retain their specific guards |
| Professional with edit authority for a selected pursuit | Eligible public and individually authorised shared evidence | Preserve the user’s analytical scope | Apply existing resource-level read, edit, workflow and export policy. A valid session and subscription alone cannot transfer authority to a second pursuit |

When provenance becomes ineligible, any tier can lose the claim or derived result while its other eligible content remains available. When the product entitlement is unavailable, record access should fail safely according to the final approved policy. Workspace and audit state must survive subscription changes.

### Information architecture and label decisions

| Level | Recommended Free navigation | Content behind each destination | Label trade-off |
| --- | --- | --- | --- |
| Public shell | News · Explore · Sign in | Retained dated editions, world or country entry, account access | A public link can explain the signed-in products without exposing private tools. |
| Country | Economy · Industries · What’s changing | Economy includes output, economic flows, government structure, fiscal policy, public spending and infrastructure. Industries is a researched gallery with planned coverage. What’s changing gives dated macro, policy and programme implications. | Economy can sound narrow. Put **How the country works** and **Government and public finances** prominently inside it so an operating question needs no fourth top-level destination. |
| Industry | Overview · Enterprises · What’s changing | Overview covers purpose, economics, business models, major participants, the operating ecosystem, policy and pressures. Enterprises opens a comparative landscape, with market roles and native enterprise links. What’s changing covers policy, regulation, transformation and sector-specific developments. | **Enterprises** works for Banking, Aviation and Technology. For government use contextual **Organisations** as the visible label for the same destination, which spans departments, agencies, arm’s-length bodies and delivery partners. Retain each subject’s actual identity. |
| Enterprise | Overview · Strategy & performance · What’s changing | Overview covers identity, divisions, market position, leadership context and how value is created. Strategy & performance presents headline ratios, operational outcomes, major priorities, dependencies and programmes. What’s changing shows dated developments, impact and uncertainty. | A user looking for the operating model will still scan Overview. Keep a named **How it works** anchor and an illustrated map on that page. Inside provides deeper investigation for the same selected subject. |

**Compatibility.** P2 currently exposes **Overview · How it works · What’s changing** with legacy selectors `view=landscape`, `view=inside` and `view=forces`. P3 proposes jobs and navigation labels, not a reinterpretation of those URLs. Preserve `view=inside`, topic-specific evidence, country fiscal routes, historical Fleet/Network and energy deep links, and back/history/bookmark behaviour. Start by adding proposed destination links in a future authorised increment while keeping old URLs at their original subject, section and permissions. An exact old topic opens equivalent public content, including a supporting disclosure where needed. Do not reinterpret a formerly public deep link as an upgrade gate. Keep breadcrumb and perspective retention across valid subject switches. Where an exact topic does not exist in the target Twin, retain the perspective and show the target’s available topics.

Inside is a contextual **Investigate this subject** entry for Basic, not a mandatory extra public tab or a replacement for P2’s public `inside` route. My Intelligence and My Opportunities are separate signed-in task destinations. Shared News and Explore keep the same navigation for a subscriber. Account settings and any future specialist-app preference remain separate from entitlements and workspaces.

### Content and entitlement matrix

**How to read the matrix.** Public means reachable under P2 public rules with source eligibility. Workspace means current authentication and the relevant existing permission; a private page does not become a subscription feature until an approved policy defines it. **Basic extension** means additional tools, new eligible depth or saved analytical work over the same data. Every existing eligible public record and its supporting evidence remains reachable during P3 and subsequent migration pending explicit owner approval.

| Existing content or capability | Current access and surface | Proposed placement and rationale | Evidence requirements | Gap and migration |
| --- | --- | --- | --- | --- |
| News, archived editions, individual stories | Public `/`, `/mundara/editions` | Free. Dated editorial context is a main entry point. | Report date, observation period, applicable rights, source and Twin lineage. | No continuous monitoring or assurance of current coverage. Preserve archive selectors and anchor links. Basic can add preference-led briefings. |
| Country output, growth, SIC weights and national income flows | Public UK Economy and macro/visual views | Free headline scale, economic structure, flow and measured change. Basic extension for cross-period and cross-region investigation. | Explicit volume/current price basis, calendar period, statistical geography and comparable series. | No supported output-to-buyer causal forecast. Keep data table and existing query bookmarks. |
| Fiscal history, receipts, expenditure, debt, borrowing and interest | Public UK fiscal topics | Free series and charts, with Basic cross-series saved comparisons. Fiscal consequences belong in executive understanding. | Stock/flow basis, calendar or fiscal year, units, dataset version and revision caveats. | Do not mix debt stocks with flows or infer departmental allocations. Keep selectors and source tables. |
| Country government, policy and infrastructure | Public Forces and Inside flows/infrastructure, government and Energy views | Free governing institutions, policy direction, major programmes and evidenced infrastructure dependencies. Basic extension for named programme or delivery analysis. | Accountability by level, legal status, funding perimeter and named dependencies with dates. | Coverage uneven. Keep current topic destinations and avoid a second UK economy store. |
| Industry gallery, districts and provider index | Public industry gallery, Technology districts and participant paths | Free researched and planned coverage, market structure, major participants and navigation. | Provider/enterprise identity, reference coverage, sector definition and classification. | A registered profile is not full Twin coverage. Preserve filters, planned records and participant deep links. |
| Industry business models, ecosystem, policy and implications | Public Overview, Inside and Forces across six reference industries | Free explain the mechanism and measured implications. Basic extension for detailed comparisons, workshare and dependency tracing. | Industry scope, original dated regulatory policy and entity-level evidence for specific claims. | V1 defines presentation. Market structure and comparable depth vary. Preserve all existing public source paths. |
| Industry and enterprise financial and market comparisons | Public `finance`, `market`, divisional and provider views, and selected Flora Banking analyst pages | Free headline figures, significant comparables and current public deep links. Basic extension for reconciliation, deeper peer analysis, sensitivity and saved cohorts. | Accounting basis, units, exact periods, business perimeter, compatible denominators and derived-calculation lineage. | Broader peer cohorts and sector denominators require evidence. No automatic mixed-perimeter league tables. |
| Enterprise identity, divisions, leadership, strategy and timeline | Public reference Twins and source-qualified `strategy`, `timeline` and `decision` panels | Free executive overview and major transformation programmes. Basic extension for decision rights, programme ownership and workstreams. | Legal identity, dated accountable role, reported strategy versus proposed future model. | Preserve IE1 and IE2 context. Separate executive title at publication from current programme authority. |
| Inside operating maps and activity chains | Public `view=inside`, `topic=operations`, country `flows`, infrastructure and Energy value-system | Free operating model, value chain, major controls and measured operating outcomes. Basic extension for handoffs, exceptions, capacities and bottlenecks under investigation. | Model labelled as synthesis, measured operating baseline and stated dependencies. | No automatic claims of root cause. Keep operating-map links and original topic routes. |
| Inside organisation, workforce and leadership | Public `topic=people` where eligible | Free executive roles, material workforce measures and named public delivery accountability. Basic extension for team responsibilities, spans, governance interfaces and reconciled workforce measures. | Period, entity, headcount basis, source-stated responsibility and privacy limits. | Missing granular authority and comparable workforce data. Existing public details retain current access. |
| Inside technology and estates | Public `topic=technology`; sector-specific technology and capability views | Free material platforms, resilience dependencies and delivery changes. Basic extension for estate comparisons, service criticality, dependency maps and rollout detail. | Distinguish deployed capability, plan and trial. Require sourced system, perimeter and measurement. | Avoid inference from announced relationships to deployed estates or spend. |
| Inside suppliers, partners and customers | Public `topic=partners`, Energy suppliers, Technology relationships and public evidence cards | Free strategically significant, already-public relationships and context. Basic extension for role-specific supplier and customer investigation and relationship history. | Buyer and supplier roles, dated programme, contract scope and corroboration when available. | Workshare and current scope often unknown. Keep existing relation links and no new Pipeline capture. |
| Inside Banking payments and peer operating evidence | Public Banking `payments` and existing peer disclosures | Free funding-to-credit, payments and regulated controls, selected peer evidence. Basic extension for settlement exceptions, assessed recovery and matched peer comparisons. | Match control and service scope, distinguish rules and actual implementation. | Service resilience, current supplier scope and recovery outcomes remain gaps. |
| Inside Aviation capabilities | Public easyJet `fleet-operations`, `network-planning`, `customer-service`, and Fleet/Network topics | Free illustrate capacity, scheduling and disruption recovery with market and reporting context. Basic extension for route or service cohorts, cost baselines and measured outcomes. | Keep Airline, Holidays, airport throughput and global outlook populations distinct. | Supplier renewal, causal outcomes and detailed channel conversion remain open. |
| Inside government delivery programmes | Public Defra and RPA findings, department/agency relationships and eligible awards | Free policy, funding, delivery organisations, major programmes and published outcomes. Basic extension for roles, workstreams, spend reconciliation and contract dependencies. | Keep funding, limits and outturn distinct; record award and scope as disclosed. | No allocation inference across Defra group, Agencies and ALBs. |
| Inside National Grid connections and Telecoms or Technology context | Public Energy `value-system`, `suppliers`, `connected`; public network and technology dependencies | Free operating chain and published dependency context. Basic extension for project-level timings, regulated allowances and individual contract or estate relationships. | Separate issuer capex, regulatory allowance, network coverage, deployment and use; qualify dependency hypothesis. | Preserve the investment reconciliation and connected topics. Missing project accountability and cross-industry outcome evidence stays labelled. |
| Contract registers, expiry horizon and public investigation evidence | Public `/mundara/opportunities` and eligible register views, including expiry selectors | Free public awards, dates, existing registers and source evidence. Basic extension for comparison, saved filter/watch and analysis of terms. Professional adds buyer investigation. | Contracting authority, supplier, award and optional extension versus confirmed exercise. Retain the three-year default and supported filters. | Missing contract dates stay unknown. Allocated work and expiry do not constitute available buying scope. |
| Analytical tools and deterministic scenarios | Mixed. Public comparisons and inline examples; `view=tools` and `/mundara/scenarios` currently require commercial workspace access | Free retains public calculations and examples. Basic proposes richer neutral comparisons and saved scenarios. Professional retains sales tools under their existing guard. | Inputs, model version, assumption owner, range, uncertainty and evidence on each use. | Extract neutral capabilities only after review. Do not open the current protected Tools Library to Basic through a label change. |
| Public evidence, explainability and legacy Flora analytics | Public only where existing routes and sources allow; includes evidence, macro, Banking, Aviation and Technology variants | Free evidence for every displayed Free claim, and existing eligible evidence links. Basic can expand source comparison and analytical tooling. | Source rights, lifecycle and presentation scope, claim-to-evidence reference, unknowns and conflicting findings. | Preserve direct access and disclose limitations. Retained previews and diagnostics keep their exact current access and do not become consumer capabilities. |
| Profile, sign-in, registration, recovery and preferences | Public account-entry pages, authenticated profile with existing permissions. Current preferences prioritise industries, enterprises, offers and display. | Account layer shared across entitled products. Preferences personalise reading. | Existing identity, invitation and session rules; consent for personal information. | No subscription role from preference or onboarding. Keep managed auth and redirect compatibility. |
| My Intelligence follows, watchlists and saved investigations | Proposed. Existing profile preferences and protected research intake cover narrower tasks. | Basic. Preserve a reading and investigation trail over governed public knowledge. | Subject identity, referenced revisions, dimension, timeframe and user-owned note provenance. | No today-equivalent personal saved analysis list or follow-driven watch service. Use existing identity and profile boundaries; see specification below. |
| Personal briefings, material changes and alerts | Editorial views exist. Follow-driven briefings and alerts are proposed. | Basic. Let a user revisit material updates for selected subjects. | Versioned change comparison, materiality, dated provenance, current eligibility and user consent. | Start with on-demand briefings. Delivery, opt-in and scheduling require later approval. |
| My Opportunities and Foresight | Protected `/mundara/workspace/growth`; IE2 enterprise decision briefs and related tools available to authorised users | Professional. Executive commercial scenarios, decision drivers and research questions are a strategic workflow. Free and Basic may contain the same supported facts and neutral scenarios. | Explicit assumption ranges, evidence for current conditions and buyer unknowns. | No autonomous forecasting, new supplier value or standing model access implied. Preserve Foresight links and the current private research handoff. |
| Discover, signals and offer fit | Protected Growth Discover; public register is separate | Professional. Rank and inspect genuine commercial investigations, separately from public context. | Current independent evidence, affected entity, buying stage, allocation, relevance and missing checks. | Review watches and offers before drawing an addressability conclusion. Keep withdrawal before capture and matched-record identity protections. |
| Shape and private research question | Protected Growth Shape and `/mundara/workspace/research` | Professional. Define a user-owned hypothesis, stakeholder questions and next evidence task. | Attributed user contributions, private scope and current evidence references. | Basic’s proposed personal question is a private note. It does not submit to the protected research queue without the applicable authority. |
| Pursue, qualification, win tools and Pipeline | Protected Growth Pursue, `/flora/sales/pipeline` and authorised pursuit tools | Professional. Preserve explicit record capture and human judgement in the existing Pipeline. | Existing policy, workspace/edit access, persisted pursuit scope, references and outcome audit. | No parallel register. Retain legacy entry points and genuinely authorised private hypotheses with reassessment status. |
| Close, proposal storyboard and export | Protected Growth Close and `/mundara/pursuits/{id}/storyboard` and export | Professional. Continue the same pursuit through proposal, review and closure. | Existing owner, membership, record scope and export permission, with Source eligibility applied to referenced output. | Keep protected persistence and prior authorised work. Pricing and contract value require actual approved evidence or explicit user assumptions. |
| Offers, company setup, matching, shortlists and reviews | Protected Growth subviews and retained `/flora/offers` variants | Professional where existing workspace allows. Public researched offer facts retain their original public use. | Employer and offer authority, documented customer need, confidence and source reuse limits. | Commercial matching remains explainable. A public supplier capability grants no employer or offer approval. |
| Admin, Twin Dashboard, Blueprint, Source and Finance operations | Existing purpose-specific protected or operator routes | Outside the tiers. Capability, workspace and resource owners govern each operation. | Independent review and authority checks, source/financial policy, audit and lineage. | No purchase or profile choice grants admin, publishing, canonical acceptance or financial authority. |

**Exact Inside boundary.** Every current public generic and specialised Inside projection above stays Free-compatible, including People, Technology, Partners, Payments, easyJet fleet/network/customer service, country flows/infrastructure, Energy value-system/suppliers/connected and related public evidence cards. The proposal relocates **new deep investigation experiences**, not these routes or their currently public material. Basic may surface the same records alongside deeper compatible comparisons, named programme maps, contract views, saved analyses and private questions. Any future reassignment of an existing publicly accessible field requires the owner to approve the named surface, rationale, compatibility route and preserved evidence path. There is no blanket tier move for `view=inside`.

### Inside and My Intelligence specification

**Inside** opens from the selected economy, industry, enterprise or participant. Carry the canonical subject, comparable period and current analytical context into five investigation families.

1. **Performance.** View reconciliations, compatible prior periods and benchmarks, together with calculation basis, reporting perimeter and uncertainty.
2. **Operations and organisation.** Connect accountable roles, business units, activities, handoffs and outcomes. Show which responsibilities are evidenced and when. Keep a narrative about how decisions travel through the organisation.
3. **Technology and relationships.** Trace platforms, deployment boundaries, controls, suppliers, customers and relevant contracts. Separate an agency’s supplier from its wider department and relationships from programme allocations.
4. **Programmes and terms.** Link public funding, ownership, workstreams and milestones to the actual delivery entity. Show award, original contract end and any confirmed extension as distinct statuses.
5. **Scenarios and comparison.** Provide explicit assumptions, units, comparable peers, deterministic calculations and sensitivity. Save the scope with the user’s question. Show gaps or an unavailable result when the evidence cannot support a comparison.

The first accepted increment should support one real investigation per reference family by assembling currently eligible material. Cite earned insight beside the primary analysis. Detailed citations can be expanded. Preserve sector-specific measures and an accessible chart data alternative. Avoid implying that every category has equivalent coverage.

**My Intelligence** is the subscriber’s reading and analysis starting point. Use existing common identity, profile and preference owners. Subject follows address the canonical IDs behind current routes. A private watchlist records a subject, topic, comparison date and purpose. Questions carry author, status and optional evidence references. A saved investigation keeps its assumptions, selectors, explicit reporting basis, evidence revisions and last evaluated date. The display compares the current eligible projection with the saved basis and highlights changed, withdrawn or missing inputs. A private note is separate from an authorised research request and from a shared Observation. Future storage details need design validation against existing profile and protected persistence, with no assumption that pressing Follow can grant access.

Begin with **on-demand briefings** using reviewed, material changes on followed subjects. A follow changes relevance and presentation. It leaves access authority unchanged. Use a named materiality rule and eligible underlying record rather than a raw source count or inferred buying intent. Corrections, deduplication and withdrawal propagate to any derived item. When evidence is unavailable, show the reassessment state and allow the authorised user to reopen the investigation without presenting an obsolete finding as current. Alerts, delivery preference, cadence, pausing and unsubscribe are future capabilities requiring operational and privacy approval. There is no promise of real-time coverage, paid reasoning, email delivery or automated search.

### Professional lifecycle

| Working state | What the user can conclude | Allowed transition |
| --- | --- | --- |
| **Strategic opportunity** | There is a strategic issue or value lever worth considering. This is broader than a sale. | Explore in Foresight. Record the question and potential outcome. |
| **Enterprise transformation hypothesis** | A possible operating change has assumptions, evidence for and against and a test. | Use Foresight or a private Shape note. Test feasibility and economic sensitivity. |
| **Commercial investigation** | A buyer or programme has a bounded question. Scope, funding, authority or incumbent allocation may be unresolved. | Discover and Shape establish current evidence, role, budget and buyer route. Keep expiry and allocated work explicitly classified. |
| **Qualified pursuit** | The authorised seller has checked buyer need, timing, feasible access and scope under existing policy. | Explicit user action under current workspace controls can create or move a Pipeline record. Pursue and Close operate on that existing record. |

A personally sourced or referred hypothesis may be recorded privately in the existing authorised workflow even where independent verification is incomplete. It must remain attributed, distinct from evidence-backed discovery and flagged when it relies on withdrawn or superseded material. Neither profile preferences nor any proposed subscription will qualify it automatically.

### Reference journeys using the same governed knowledge

The Free route and fact examples below come from P2 public paths or its eligible-source validation. Basic is a proposed journey over retained intelligence. Professional actions describe current authorised workflow primitives with example decisions, with no claim of a live account, qualified opportunity or complete dataset.

| Subject | Anonymous · Explore | Basic · Investigate | Professional · Act |
| --- | --- | --- | --- |
| **United Kingdom** | Open the [Economy](https://flora-current.onrender.com/mundara/uk?topic=economy). Compare £2.62tn 2024 GVA at current basic prices with the separately defined 0.7% real GDP increase in the three months to September 2026. Follow the fiscal series and industry links to see what the measures cover. | Save a public-finance investigation using annual ONS series. Keep borrowing as a flow, debt as a stock and fiscal policy attribution distinct from sector weights. Follow public delivery and network context. | Start from demand or infrastructure context and choose a named enterprise before opening Foresight. Use Discover to confirm an actual buyer event and scope. The national aggregates establish no specific buyer or addressable work. |
| **Banking and Lloyds** | Follow [Banking](https://flora-current.onrender.com/mundara/uk/banking) into [Lloyds](https://flora-current.onrender.com/mundara/uk/banking/lloyds). See the funding-to-returns model and the reported 9M Group costs-to-income inputs. Inspect the calculation and keep it separate from the H1 divisional comparison. | Compare funding, operating costs and divisional returns on like bases. Trace payments, critical service controls, technology and confirmed supplier roles. Save the question of which service cohort can measure cost to serve and recovery. | Open the existing Lloyds Foresight brief. Use its assisted-banking hypothesis to draft a private test of service ownership, override and recovery. Discover requires buyer and workshare evidence before a Shape investigation becomes a pursuit. Held fraud evidence stays held. |
| **Commercial Aviation and easyJet** | Follow [Aviation](https://flora-current.onrender.com/mundara/uk/aviation) into [easyJet](https://flora-current.onrender.com/mundara/uk/aviation/easyjet). Read airport throughput and the separate global forecast, then inspect matched H1 Holidays economics with the Airline scope separate. | Compare fleet utilisation, channel mix and disruption handling, then follow the open question about repeat contacts and elapsed recovery time. Save a scenario with distinct carrier and Holidays inputs. | Use easyJet Foresight or the recovery watch in Discover. Ask who owns the recovery decision and which incumbent already covers the work. Candidate addressability remains conditional on evidence of funded, unallocated scope. |
| **Central Government and Defra** | Open [Central Government](https://flora-current.onrender.com/mundara/uk/central-government) then [Defra Inside](https://flora-current.onrender.com/mundara/uk/central-government/defra?view=inside). Explain the separate policy, agency and scheme-delivery responsibilities and inspect the RPA closure and payment measure. | Reconcile funding, outcomes and programme accountabilities. Follow the RPA issue and save a question about closure messaging, service outcomes and delivery ownership. Record which supplier responsibilities are actually evidenced. | Open the RPA watch and create a private Shape research record under the existing workspace guard. Look for a valid buyer instruction and scope beyond allocated work. The RPA portal award and SFI26 evidence remain withheld under the recorded P2 release state. |

### Open gaps and acceptance boundaries

| Workstream | Reuse today | Next evidence or capability | Boundary |
| --- | --- | --- | --- |
| V1 Visual Excellence | Original watercolours, compact navigation, existing charts, country and enterprise evidence | Test the selected design on physical iPad and prototype P3 labels with a realistic industry directory and enterprise strategy/performance journey | Design approval is separate. P3 changes neither the public shell nor the four V1 calibration screens. |
| Intelligence Excellence | IE2 decision briefs, native operating maps, Source-bound comparisons and public evidence | Make comparative financial and operating measures reusable. Add precise estimates only when comparable. Preserve failure, conflict, withdrawal and uncertainty | No new data store, speculative peer scores or outcome attribution. |
| Research Excellence | Governed Researcher and Source pathway, 31-family contract and existing coverage reviews | Prioritise compatible banking funding and capital, aviation utilisation/cost and recovery cohorts, government programme funding and decision rights, and contract workshare | Preserve retained research, missing evidence and Santander/other Source holds. No autonomous commissioning or publication. |
| Analytical capabilities | Deterministic models, validated calculations, structured views and existing protected tools | Build neutral reusable investigation controls, scope-aware saved runs, comparisons and what-if sensitivity | Distinguish present function from proposed Basic tools. Avoid duplicate model and evidence stores. |
| AI and Intelligence Strategy | Governed memory and deterministic validation, Researcher/Codex-authored hypotheses, accepted provider-neutral direction | Later assess independent cross-source reasoning, contradiction handling, hypothesis challenge and explainable enquiry across policies | No live AI inference is implied by a brief. Confirm measurable value and obtain separate cost and runtime approval before any provider integration. |

### Prioritised implementation sequence

1. **Approve product labels and public floor.** Test whether visitors find operating explanations through Overview and whether enterprise Strategy & performance helps them find the latest decision. Validate the contextual government Organisations label. Inventory every currently public Inside/evidence deep link and its target before any migration.
2. **Complete a Basic investigation slice.** Reuse eligible finance, operations and relationship material. Connect one saved investigation per reference family through published public and private boundaries. Demonstrate a withdrawn input, a direct reload, and no cross-workspace leakage.
3. **Introduce My Intelligence on demand.** Reuse profile choices and add evidence-aware follows, private watchlists, questions and saved analysis only after storage ownership is settled. Keep current preferences. Validate evidence revision handling, export and recovery. Leave alerts and subscriptions outside this slice.
4. **Connect Professional through the existing Growth lifecycle.** Keep authorised My Opportunities and all five stage journeys accessible. Validate Discover-to-Shape, personal hypotheses, explicit scoped capture, authorised pursuit export and revocation behaviour. Reuse the existing Pipeline and commercial matching owners.
5. **Design subscription enforcement and operational policy.** Obtain separate approval for capability mapping, access migration, existing-user continuity, tier changes and any billing. Only then plan server-side entitlement integration and a backward-compatible release. Owner-visible tests must exercise public evidence links, paid feature denial, workspace isolation independently of tier, and device journeys.
6. **Evaluate later alerts and reasoning.** Start with on-demand briefings and deterministic change detection. Approve audience, permission, budget and operational design before delivery automation or model integration.

### Owner decisions before implementation

- Choose Industry **Enterprises** with the **Organisations** variant for government, and decide whether **Strategy & performance** is the right enterprise label after observing the operating-model and performance journeys.
- Approve the proposed public floor, contextual Inside entry and no blanket migration of existing public content. Exclude any named existing publication from Free only through a separate explicit decision.
- Decide how to scope personal Basic data across workplaces and future specialist applications, and approve lapsed-account read, export and retention behaviour for private investigations. Preserve existing commercial records through any later entitlement change.
- Decide whether initial Basic briefings stay on demand. Delivery permissions, cadence, opt-in, billing, prices, seat models and entitlement ownership remain open.
- Confirm whether the first Professional acceptance centres on Lloyds Foresight, a Defra/RPA watch, or easyJet recovery. The reference cases show alternative pathways without inferring buyer intent.
- Accept any later live model and research-service capability independently based on evidence, governance and expenditure. P3 provides a capability specification only.

### Validation basis and release limit

Current access is established from route policy, protected service guards, deployed anonymous smoke responses and the existing isolated/hosted commercial tests. Existing protected production records were not inspected. Public route reachability does not establish complete intelligence or authority to publish a record. The P2 [release and regression evidence](https://github.com/rdidale-jpg/CIOS/pull/783) remains the baseline for preserved capabilities. P3 requires architecture and documentation checks, verifies that programme proposals remain out of accepted release profiles and makes no runtime, subscription, Source, model, permission or production change.

The read-only P2 audit returned public HTTP 200 for the sampled News, Economy, fiscal, sector, enterprise and legacy analytics routes, including the Lloyds People and easyJet Fleet Operations deep links. Anonymous requests to Growth Foresight, Pipeline, the Twin Dashboard, Manage Users, scenarios and workspace research returned 403. The profile route presented a sign-in page. These observations support the compatibility baseline. Private access and mutation rules are assessed from existing code and the P2 test results.
