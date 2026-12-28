# P8-LI — Living Intelligence architecture and membership proposition

28 December 2026. **Review-only implementation; no live integration or paid membership.** This is the owner's requested P8.0 Living Intelligence sprint, labelled P8-LI because Groe P8 and P8.1 already exist on main. The branch starts from P8.1 merge `c2268dfa16a296f00630242749b4e80440c150ed` (#826), which passed 17 workflows and 30 jobs. P7.1 (#815) passed hosted validation and was deployed; P7.4 owner iPad acceptance is recorded by #821. Do not replay or replace these releases.

## Product decision

Make Groe a connected, living intelligence product, not a news feed or a second research system. The proposition is Explore → Investigate → Act. The product must distinguish an original publication date, the reporting/effective period, when intelligence was assessed, and when it was actually made accessible. A new source is not necessarily a new fact; material information can be revised or withdrawn. No assertion of daily refresh, coverage growth or opportunity promotion until the relevant owner proves it.

### Membership

A focused public membership screen is reached via the existing authorised `/mundara/how-mundara-knows#membership` fragment, from the existing mast and Explained rail. The browser presents only the membership feature when targeted; on browsers without :has, the existing anchor still scrolls to the same pricing section. No new request route or query selector, new permission, auth, server dispatch or security catalogue changes. The earlier candidate's dedicated server URL triggered existing protected route-owner byte guards; the repair restores both existing route and dispatcher bytes exactly rather than changing the historical tests or allowing a new protected-owner hash.

| Tier | Proposed monthly price | Value proposition | Delivery boundary |
|---|---:|---|---|
| Free — Explore | £0 | Insight Atlas, dated public intelligence, industry and enterprise landscapes, accessible public evidence | Existing public access; no mandatory registration |
| Standard — Investigate | £60 | Free plus deeper comparisons, supplier/contract/programme intelligence, saved investigations and watchlists | Proposed packaging, not entitlement or guaranteed feature delivery |
| Premium — Act | £120 | Standard plus commercial Foresight, Discover, Shape, Pursue, Close, My Opportunities, Pipeline and workspace tools | Proposed packaging; workspace/record permissions remain independent |

Reconciles the earlier P3 draft #785 Free/Basic/Professional and #824 proposed Associate/Professional into the owner's now-directed Free/Standard/Premium names. Prices are illustrative monthly values from the owner, not checkout or final VAT terms. Registered/sign-in state must not infer a subscription plan. The signed-in mast still shows actual Signed in, not an invented paid plan. Do not force sign-up to access existing public content, remove public evidence, implement billing, entitlements, registration or customer-data collection. Free CTA reaches existing public Explore; paid plans clearly say not available for purchase. No fake CTA. No plan changes, charges or current access changes.

## Existing architecture and ownership

Do not establish a competing canonical store, scheduler, intelligence parser, role system, admission engine or publication owner. Reuse the existing Product Delivery Doctrine, Source policy, Evidence → Observation → Enterprise Model lineage, Blueprint reviewed mapping/promotion, and typed Financial/public projection controls. See [P7.0 daily integration contract](../mundara-p70/Daily-integration.md) and [TPC-002/003](../tpc002/README.md). TPC-004 and the separate P7.5 review (#821, not merged) must not be implicitly accepted or integrated here.

| Stage | Owner and artifact | Daily review behavior |
|---|---|---|
| Freeze | Independent research Dot #809, exact main, last complete P7.5 cursor | Read pinned refs; no force-update, no schedule change |
| Delta | P7.5 existing checkpoint review producer | Reuse candidate/source indexes and prior dispositions; new, revised, absent, unchanged, hold and replay are distinct |
| Reconcile | Source, canonical identity, TPC/Blueprint, Financial | Exact locator/revision, purpose/audience, legal subject, units/scope/period/basis; compare against verified owner-scoped current inventory, not a route label |
| Review | Existing authorities | Retain conflicts/holds, approved reuse, withdrawal and correction; no new authority implied by a review count |
| Deliver | Existing admitted records, native eligible public projection or private workspace | Never copy a private model into a public feed; check lifecycle and scope at read time; if code deployment needed, existing R1.2 process remains authoritative |
| Verify | Existing exact release and access-context checks | Before/after actual public/authorised native queries; independent scope and withdrawal checks |
| Handoff | Existing review PR/checkpoint | Report exact refs and aggregate status, blocked decisions, evidence of live publication where authorised; no new persistent cursor or database |

The complementary Dot can eventually perform one daily *review* cycle, not autonomous promotion. Cadence/time remain subject to separate owner approval after readiness; no paid model, new infrastructure or recurring automation in this sprint.

## Prototype: daily review handoff, no live action

`tools/research/living_intelligence_handoff.py` is a minimal read-only consumer of existing P7.5 checkpoint artifacts. It verifies the externally pinned Git **receipt blob**, matching candidate/source Git blob identities, complete shadow receipt, unique review IDs, reference integrity, group/source/disposition totals and delta consistency. It produces an aggregate receipt to stdout only. It does not reimplement the P7.5 parser or delta calculation, authenticate the receipt, infer authority from it, acquire sources, inspect private stores, mutate canonical or publicly available data, or initiate deployments. A receipt blob pin must be independently verified from the immutable review PR; SHA consistency alone is not authority.

Matching historical main and Dot checkpoint is required even for a review no-op. A stale head is flagged; no-op means no new **review** delta, not a completed production sync. No input can make the prototype activation-ready. The actual production counterpart must use existing owner paths, real scoped receipts and existing release controls, not switch this off with a flag.

```sh
python tools/research/living_intelligence_handoff.py \
  --checkpoint /controlled-copy/review-checkpoint \
  --receipt-blob <independently-verified-git-blob> \
  --current-main <verified-current-main-sha> \
  --current-dot <verified-current-dot-sha>
python -m unittest discover -s tests -p test_living_intelligence_handoff.py -v
```

### Historical proof (not today's live inventory)

Three receipt pins were independently read from PR #821 at `3dcfb7401c674a6b4af05cd76c3b60f3aff1387f`; local complete artifact files match those exact receipt and index blob identities. `shadow-proof.json` contains the aggregate handoffs.

| Checkpoint | Review objects | Added | Unchanged | Status |
|---|---:|---:|---:|---|
| Run 11 | 752 | 752 (initial cursor) | 0 | pending review |
| Run 12 | 852 | 100 | 752 | pending review |
| Run 12 exact replay | 852 | 0 | 852 | no new review delta |
| Run 12 receipt vs observed current main/Dot | 852 | historical counts only | historical counts only | stale checkpoint |

Every row remains zero new Source admissions and claim publications, activation false, runtime not verified. Latest Dot #809 observed at `6469d9ae428750233bd956c4bfd161b74af45263`, later than Run 12. Actual current owner Source eligibility and canonical subject mapping are unknown. No assertion of 852 accepted atomic facts or complete Twins. Review receipts are not same-day publication receipts.

## Next gate — Banking/Lloyds and Aviation/easyJet calibration

1. Reconcile #821 with current main and latest independent Dot head; preserve open holds and the separate TPC-004 owner receipt process. Use TPC's actual role-scoped inventory mechanism, not a fabricated signed-in human, public route identity or broad disk access.
2. Select one exact previously retained claim and one new independently reviewable claim per calibrated journey, including explanatory context and reporting scope. Existing claims must reuse eligible observation identities only when proven; new candidates require Source operation rights, explicit identity and owning review. No automatic admission, no assumed pipeline impact.
3. Exercise two actual approved cycles in an authorised non-production boundary: same checkpoint replay, new/revised claim, absent record (not deletion), conflicting value, wrong scope, Source withdrawal/revision change, failed run recovery and public/private denial. Verify exact before/after native Landscape/Inside/Forces, counts, date/source navigation and scopes. A private Model update is not proof of public projection.
4. Make the resulting eligible substantive changes visible in the Atlas/enterprise reading views via existing native owners. Separate news/publication dates from material retained knowledge changes; use plain executive explanation, source, scope, dates and limitations. Preserve historical eligible coverage, distinguish correction/withdrawal from new knowledge, do not publish review backlog or private receipts.
5. Prove fresh release/actual projection and physical iPad owner acceptance. Only after those gates and separately authorised cadence/operations, commission a daily Integration Dot with explicit pause, exception, recovery and no-op behavior. No unattended deployment, billing, private-memory export or opportunity creation.

## Acceptance and rollback

- Membership plan order, price, honest proposed/available labels, public GET/HEAD, no unregistered premium access, no query selectors, no new billing/mutation endpoint; retain existing Explained anchor, primary navigation and signed-in authority. Focused fragment hides the ordinary Explained content and rail only in that visual state. Hosted HTTP and Chromium/WebKit tests extended, including guest link journey, price cards, layout, no checkout form, free CTA, backward navigation, and iPad portrait/landscape. Render and owner iPad test remain mandatory.
- Six isolated handoff tests pass: malformed/partial/tampered artifacts, duplicate/dangling reference, claimed admission, inconsistent counts, changed refs, no-op, pending review. Actual historical pinned artifacts pass. Membership HTML and account states checked in isolated presentation harness; local Chromium executable missing (wrapper exists but real binary absent), so no full native/browser or security result claimed.
- Scope limited to presentation within existing exact route, existing acceptance suites, offline handoff/tests and this report. No tests/baselines, owner permissions or workflows weakened; no binary files. No data changes, billing, Dot updates, merge or deployment. Full hosted release gates must pass before separate owner decision. Rollback is revert of this bounded candidate; no production data migration or scheduler cleanup.

### Hosted first-attempt repair (PR #827)

First candidate `8f3ee486d863e7b91d3fd76b729030ba706854b0`: multiple historical owner-preservation workflows rejected the new `public_routes.py` entry; commercial acceptance also rejected that change and the loss of the original paid-tier availability statement. The exact candidate gate correctly blocked on BIE-2. Restore the existing public catalogue and native warm dispatcher byte-for-byte to P8.1; use the already-authorised method fragment with a CSS-only focused membership state. The former availability statement remains and all original historical tests/guards, baseline, policy and workflow bytes are unchanged. Direct requests to the proposed standalone path and arbitrary selectors remain denied.

Local recheck: all three inspected route/dispatcher/Atlas files match exact P8.1 bytes; Python AST/compilation, isolated membership content and account state, exact fragment targets and six handoff tests passed. The existing HTTP and browser journeys now assert the focused membership fragment, three responsive prices, hidden ordinary explanation and rail, correct back/free navigation, unchanged protected paths and no form. Actual hosted rerun and physical iPad review are pending. No previous failed receipt supports release; no merge or deploy.
