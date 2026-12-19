# Mundara A2 — Opportunity development and conversion

**Opened:** 19 December 2026  
**Status:** Product and implementation brief; no A2 runtime implementation, tests, merge or deployment yet.  
**Starting point:** R3/R3.1-integrated main `2d157524f9f28dc4b9e34c1b2447e1952270d64c`. A1.2 candidate [PR #770](https://github.com/rdidale-jpg/CIOS/pull/770), exact SHA `5ca219f296d498e4b85ab9e7209d847dd13d5191`, is the required commercial-assurance dependency but is still on release hold. This documentation-only branch does not integrate or approve A1. Implementation must use a fresh, validated A1+current-main candidate ancestry and remain independent of #769/R2.2 and R4. Never deploy the draft.

## 1. Outcome

Mundara Growth is a Sales Director's operating workspace: **find an opportunity, decide whether it is worth pursuing, make progress towards winning it.** The user should not need to know which architectural service owns the next step. The seller's next action is the organising principle.

Keep the established warm artwork and visual design authority. Make the workspace compact, clear and useful on desktop, iPad portrait/landscape and phone. Home is **My Opportunities**, with News and Explore available as separate experiences. No new standalone dashboard or duplicated research store. Build on existing routes, not a replacement UI.

Two reference journeys:

- **Discovery:** public Banking and government research, including positive, allocated, historical, contradictory and expired evidence. Demonstrate both account-led and offer-led journeys through the same matcher.
- **Conversion:** owner-controlled private Defra CSDP pursuit, used to test the stage-aware Tools workspace. Do not copy an owner's pursuit, competitive details, deadline, commercial terms, names, partner strategy or proposal into public code, fixtures, screenshots or PR. Use a clearly fictional public-delivery pursuit in isolated tests and owner-entered records in signed-in acceptance. Public market intelligence and private seller strategy never share a publication boundary.

## 2. Existing implementation: extend, don't duplicate

Observed from current main and A1 candidate; verify at implementation baseline:

| Concern | Existing owner or surface | A2 gap |
|---|---|---|
| Market dispositions | [A1 review](https://github.com/rdidale-jpg/CIOS/blob/5ca219f296d498e4b85ab9e7209d847dd13d5191/docs/flora-runtime/mundara-a1/README.md), commercial-assurance projection, `mundara_commercial.py` | A1 partitions 52 fallback records (7 signals, 2 potential, 2 tenders, 13 watch, 8 context, 8 allocated, 12 history); those are test expectations for the pinned fallback only, not production counts. Preserve independent Source lifecycle and disposition. |
| Personal landing | `mundara_growth.py` `render`, `_phase_data`, `_dashboard`, A1 `_context`; `/mundara/workspace/growth` | Cards currently represent separate measures. A1 chooser separates public options and private pursuits, but a single action-oriented discovery list plus stage-specific actions are missing. Existing offer selector applies to match/setup, not private/public record filtering. |
| Profile and matching | `mundara_profile.py` `relevance`, `offers.assess_fit`, `offers.discover` | Profile text relevance is not validated buyer fit or authority. Keep approved seller-version semantics. Use existing qualitative matcher results/next tests; improve context and consumption, not a second matcher or score system. |
| Private candidate | `offers.save_shortlist`, `seller_development.py` `create`, `qualification`, `reassess`, `handoff` | Reuse reviewed shortlist → protected development → explicit handoff; avoid creating a second path or duplicate records for existing IDs. |
| Capture and access | `mundara_growth_capture.py`, `_available`, `inspect`, `submit`, `needs_reassessment` | Keep source and permission rechecks at time of explicit acceptance. A public tender/discovery read is not a write or a private pursuit. |
| Pipeline authority | `sales_pipeline.py` `create_opportunity`, `qualification`, `evidence_maturity`, `update_opportunity`, `totals` | Qualification percent counts ten notes/references, not evidence verification, likelihood or win probability. Do not invent progress or silently advance stage. |
| Tools and proposal | `mundara_storyboard.py` `tools`, `page`, `export`, `validate_sections` | Existing qualification, Blue Sheet, storyboard/export and research are accessible, but recommendation is generic. Link real tools and surface missing evidence/decision; do not imply an unimplemented tool works. |
| Security and persistence | Existing verified service read/write, capabilities, per-workspace/enterprise access, protected journal/version/audit and Source owner | No expanded grants, no new persistence engine, no direct writes to store files, no new canonical authority. Any owner change needs explicit compatibility and rollback review. |

This is a delivery sprint, not another research sprint. Do not make R4 complete a prerequisite. Research gaps become specific questions or existing intelligence requests; no autonomous paid collection.

## 3. Home: My Opportunities

Keep the **Shape / Pursue / Close** cards. No exposed H1/H2/H3 labels. Use existing stages (Discovered/Researching → Shape; Validating/Qualified/Pursuit → Pursue; Proposal/Negotiation → Close; Won/Lost reported separately). Never translate a public maturity label directly into a seller stage.

Each card shows the number and supported value of my own in-scope opportunities. Preserve existing personal totals, current currency/basis conventions and explicit unknown value counts. Do not mix public ceilings, buyer expenditure, WLC, contract revenue, user-estimated value, signed contract value, booked pipeline or currencies. Do not count expired, allocated, watch or public records as private revenue. If not valued, say Unknown rather than £0. Personal count and underlying drill-down must reconcile.

Place a full-width **prioritised opportunities** list below cards. Clear, distinct groups (can use tabs or accessible sections without doubling identities):
- actionable public signals, potential opportunities, tender verification;
- my saved pursuits requiring action;
- watch/renewals and research-only cases accessible but visually secondary.

Each row contains industry, customer **as evidenced** (or "buyer not resolved"), opportunity/decision, timing (type/date + currentness), value (kind, amount, currency or Unknown), and priority/recommended next action. Keep one dominant action. On selection, open evidence/assessment for public items without creating a pursuit; open Tools for private pursuits. A stage filter and continuation to My Pipeline preserve existing routes/actions. Do not expose private names/counts/titles to guests or unauthorised users.

Filters: Industry and Offer default All. Industry follows buyer attribution (not a supplier sector); show related industry without duplicating it. Offer selection uses eligible, authorised versioned Offers only, with exact existing assessed-fit links or explicit user-linked offers. Unassessed items are not silently represented as a match or filtered in by generic category/name; separate "not yet assessed" with a test-first action. Existing legacy private records lacking an explicit offer association remain visible under All; when filtered, explain the separate unlinked count rather than infer employer/offer. Both filter lists and metric counts reconcile to displayed row populations. Private/public filters have independent scope and precise labels. No cross-tenant caching. Initial screen and explicit refresh reread existing Source/assessment projections; show verified cutoff and stale state. No new web collection jobs.

## 4. Opportunity development

Use the existing A1 record disposition and `offers.assess_fit` output as distinct dimensions:
1. **Buyer demand:** signal / potential / active tender / watch / context / allocated / history / absent; provenance + date and review time. Expired/withdrawn/held never pass eligibility even with an attractive offer.
2. **Seller fit:** eligible reviewed offer/version, bounded explanation, limitations and disconfirming question. Show where no eligible offer exists. Offer-led/account-led same assessment identity and decision on the same authorised scope/cutoff.
3. **Qualification:** existing ten criteria, seller notes with references and evidence owner/record match. Show gaps, not a fake confidence number; distinguish internally reviewed, customer-confirmed, and unestablished.
4. **Priority:** qualitative actionability and existing approved matcher tier, verified upcoming response milestones within same category, explicit private next action and age; clear reason and stable tie-break. No independent numeric commercial score or inferred probability. If existing stored owner priority is available, honour it for personal views and label owner-set. Do not equate nearer dates with higher expected financial value.
5. **Next action:** evidence-specific first conversation, next validation step, deciding question, incumbent/alternative constraints, actionable route and timing. If stale, unsupported or withdrawn, recommend reassessment; not outreach or bid.

Preserve public assessment provenance against exact Source revision, cutoff, buyer/scope, reviewed interpretation and offer version. Do not bypass title/date changes or historic digests. Procurement notices use latest eligible review and actual lifecycle. New-contract/watch and existing contract-expiry signals may be surfaced **only** when current records provide a scoped authority, signature/current lifecycle and date semantics. Existing signed end within configurable default 3-year horizon is a renewal watch, not active opportunity; an option end, planned end or programme end is not an actual contractual expiry. If current runtime has no suitable contract records use isolated acceptance fixtures, explicitly mark live coverage gap; do not consume R4 JSON candidates as admitted originals. No independent procurement registry.

## 5. Tools: contextual Help me

Saved pursuit opens Tools by default, Explore links to the relevant Enterprise Twin/evidence. Keep **customer goals and pain points distinct**. Use current stage plus unresolved qualifying criteria and saved draft progress to recommend a small number of actions. Each recommendation identifies the missing information, why it matters and next artefact; preserve existing research-request and content access boundaries. Use concise, stage-aware wording; no invented facts or auto-generated private content masquerading as customer evidence.

| Stage | Primary decisions | Tool mapping convention |
|---|---|---|
| Shape | Learn about customer, test demand, qualify fit, plan first engagement | P01 Qualification, P03 stakeholder strategy, research request; design event/provocation/letter as clearly labelled planned actions unless a functioning protected tool exists |
| Pursue | Build preference, establish decision process and competitors, differentiate and choose a win strategy | P01, P03, P06 Competitive intelligence, P02 Win strategy/Blue Sheet, P07 Win themes, A03 Case studies/proof |
| Close | Meet exact buyer requirement, evaluation criteria, solution/price, proof and proposal governance | X01 Proposal storyboard/export, A03, C06 Proposal review, C02 Pricing strategy |

Mapping uses existing implementation where present (e.g. qualification, Blue Sheet, storyboard/export). For each tool below, inventory implementation and authority, then deliver stage-specific navigation or a **bounded private drafting workflow** through the existing approved record owner; never add inert buttons or pretend an unavailable tool is working. The highest-value completion target is P01→P02/Blue Sheet→X01 storyboard/export; other tools may initially use an honest next-action/dependency link if a safe workflow is absent, report coverage item by item. If an authorised owner change is necessary for added private fields, document schema compatibility, allowlist, versioning, failure atomicity, audit and rollback. No arbitrary data copied from a prototype.

All drafting uses supported private context, clearly labels customer evidence vs seller hypothesis, saves only on explicit action, uses existing record versions and scope, handles stale and replay, and exports only authorised saved content. Preserve current storyboard sections/fields (goal/pain, requirement, evaluation criteria, theme, proof, visual brief, word limit, review state), exact requirements and ownership. An exported proposal draft is not a submitted bid; no email/outbound actions, no generated price/funding/ROI. User can revise or discard drafts without deleting history.

## 6. Acceptance scenarios

See [acceptance scenarios](acceptance-scenarios.md). Establish one isolated fixture matrix with deterministic source and contract revisions, explicit allowed/denied users, offer versions and source dates under existing policy. Use original publisher/source-owner references in the actual A1 read journey; synthetic fixture identity cannot become real market knowledge.

## 7. Delivery and release gate

1. Reconcile A1 ancestry with validated current main, no stale A1 source shortcuts; coordinate with A1 integration work. Do not cherry-pick R4 or #769. Capture before state and exact file inventory. Keep A2 independently reviewable and rollback-safe.
2. Deliver integrated working landing, filter consistency, action-oriented list, evidence inspection, explicit acceptance, stage-aware tools and saved/exports journey. Reuse existing UI design and functions; no standalone preview app or preview pack in place of runtime.
3. Validate with exact-head existing strict security (388 baseline), Factory where impacted, full baseline regression comparator (1,432, inherited 36 failures / 10 skips at A1; no unexplained changes), applicable workflow/browser suite and new scenario coverage. Preserve prior failure baseline rather than refresh. Chromium and WebKit on desktop, tablet both orientations and mobile; accessibility, no overflow, keyboard, print/export, browser sign-in/out; physical owner acceptance remains separate. Demonstrate negative permission, source withdrawal, idempotency, stale writes, rollback including no loss of previously saved private work. Test real authorised workflow only in isolated storage.
4. Submit one substantive draft PR, exact head and full test/run links, inventory of functionality and unresolved gaps. Report coverage and actual outcome for each scenario, not merely test count. No owner gate between internal build steps. No deployment, merge, canonical production mutation, paid/agent research, Auto-Deploy activation or pilot resume. Production Source compatibility, live acceptance and explicit release approval stay separate.

**Success for owner acceptance:** open My Opportunities, select an industry/offer, find a defensible next action and inspect the underlying evidence; choose an existing private pursuit, complete or revise qualification, develop strategy and export useful proposal draft without changing research or another user's work. R4 and broader supplier research can improve the input population later without changing the commercial engine.
