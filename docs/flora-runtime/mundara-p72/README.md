# P7.2 — Atlas design, Mundara screen branding and completeness audit

Baseline: deployed P7.1, commit `8b3ea34ced3470b8512db6619acb03ab3331261a`, tree `dd97e45eb8cb94176527e6e2133b3488c935d0e4`. Observation: 27 December 2026 UTC. Owner feedback: move breadth/depth over the map, leave right desk for insight, replace “readings”, audit every industry and missing graphics against Lloyds/easyJet, change **on-screen** product name only. No new domain, DNS, service identity, authentication origin, route migration, Source admission, or daily integration.

## Audit results: breadth is not completeness

The public running Atlas exposed **166 distinct native enterprise/ecosystem profiles**, 30 Detailed, 122 Focused, 14 unassessed. Each of the 166 registered routes was present in the eligible live profile list at observation. These are selected profiles with evidence, not 166 completed digital twins, not the full universe of organisations or the retained research corpus. The existing P7.1 Detailed threshold is three supported topics including Economics or Operations; the calibrated journey standard is much more demanding.

| Industry | Available | Detailed | Focused | Unassessed | Landscape main-content image present (isolated baseline) | Reference comparison |
|---|---:|---:|---:|---:|---:|---|
| Banking | 26 | 2 | 24 | 0 | 7 | Lloyds calibrated; Starling detailed evidence only; others focused |
| Commercial Aviation | 13 | 1 | 12 | 0 | 7 | easyJet calibrated; peers and ecosystem roles focused |
| Energy & Utilities | 17 | 1 | 16 | 0 | 6 | National Grid has evidence and linkable operating steps, not calibrated panoramic journey |
| Technology | 79 | 22 | 43 | 14 | 0 | Arm reference; many supplier profiles, header art rather than substantive landscape image |
| Central Government | 25 | 3 | 22 | 0 | 12 | Defra reference; NHS England programme and MoJ detailed evidence, not benchmark-equivalent |
| Telecommunications | 6 | 1 | 5 | 0 | 0 | BT reference; other profiles focused |
| **Total** | **166** | **30** | **122** | **14** | **32** | **Two calibrated comparators, 28 other Detailed profiles; no Gold assertion** |

### Evidence and visuals are separate

- [Profile-level register](profile-audit.csv): every native route, attributed name, scoped role, actual live public depth class and topics, isolated structural Landscape/Inside/Forces HTTP/presence, main versus chrome images, detected visual-component/flow/table markers and linked topics. All 498 enterprise route/view combinations and 18 industry combinations returned HTTP 200 in the isolated baseline; 66 selectively sampled live route/view combinations also returned 200.
- [Baseline snapshot](audit-snapshot.json): pinned live runtime confirmation and local structural/asset results. All **72** allowlisted local artwork endpoints returned decodable images. The diagnosis is not a missing file on the server: a great deal of artwork is generic, only in the page header, not connected to a substantive content canvas, or not requested at all. 134 of 166 landscape main canvases had no image element. This is not 134 broken images or a requirement to decorate 134 pages.
- [Live visual sample](live-visual-sample.json): 66 anonymous, read-only HTML responses from the exact deployed commit. The four other reference anchors had no main-content images on Landscape/Inside in this sample; their existing approved artwork was a header crop. They do have legacy conceptual operating flows and four linked operating-topic routes each; the richer Lloyds/easyJet calibrated experiences have 10 and 8 detected Inside topic links respectively. The structured-visual selector is a conservative DOM diagnostic, separate from flow markers; it does not measure aesthetics, rendered CSS charts or correctness.
- No owner-only data or full-source corpus was inspected. A successful route, a generic illustration, a topic count, or a disclosed supplier relationship is not research/experience completion. Local asset/route tests use an empty isolated data directory and existing release fallback; no live authority simulation or source admission. Specific live image omissions are corroborated by the targeted sample, not inferred from a local absence.

## The actual benchmark gap

| Subject | Live topics | Journey disposition | Next gap |
|---|---|---|---|
| Lloyds | Economics, suppliers/relationships, strategy/forces, market/customers | Calibrated reference | Continue evidence and operating-depth review; not Gold-certified |
| easyJet | Economics, operations, suppliers/relationships, strategy/forces, market/customers | Calibrated reference | Continue outcome and operational evidence review; not Gold-certified |
| NatWest | Economics, suppliers/relationships | Focused; bespoke illustration and a scoped visual | Operating model, function mechanisms, people, strategy, matched financials |
| Barclays | Suppliers/relationships | Focused; bespoke illustration and scoped visual | Economics, operating scope, actual technology outcomes, forces |
| Nationwide | Economics | Focused; bespoke illustration and scoped visual | Member-owned economics, operating model, functions, suppliers/forces on correct scope |
| Starling | Economics, operations, suppliers/relationships | Detailed evidence, not calibrated journey | Map, functions, competition/forces and drill-through; no claim of Lloyds parity |
| Goldman Sachs (UK operations) | Operations | Focused; generic sector art | Separate legal-entity GSI reporting from the broader UK operating scope; claim-level source approval first |
| British Airways | Suppliers/relationships | Focused; bespoke illustration and scoped visual | Network airline economics, operations, leadership, forces |
| Heathrow | Suppliers/relationships | Focused; bespoke illustration and scoped visual | Airport operator economics, passenger/airside lifecycle, technology and forces |
| NATS | Operations | Focused; generic aviation illustration | Air-navigation services, capacity/safety scope, regulated economics and operating model |

The remaining Banking routes (HSBC UK, Santander, mutuals/specialist lenders, fintech, regulators and payment/market/insurance/credit infrastructure) and Aviation routes (airlines, airport operators, aircraft/engine, ground handling, regulator) each appear in the CSV. An ecosystem actor is not a failed bank or airline: its model must reflect its own role. It must not inherit bank profitability or airline capacity metrics merely to fill a template.

## Closure plan — six industry release matrix

Use **two independent assessments** before calling an organisation benchmark-equivalent:

1. **Evidence coverage** by applicable role: market/customer position; economics and scope; operating model and functions; leadership/accountability; technology and capabilities; suppliers/contracts/relationships; forces, scenarios and alternatives. Mark each dimension *supported*, *partial*, *unassessed*, or *not applicable with reason*. Require exact eligible source/period/perimeter/locator and claim match. Audit applicability rather than forcing every role into the same financial model.
2. **Experience completeness**: consistent Landscape, Inside, Forces/Future, contextual topic detail and return navigation; visible primary illustration where helpful, operating map, meaningful evidence-linked metrics/chart, forces/SWOT and useful mechanisms. Graphics can be conceptual but labelled as such; where a figure cannot be supported, withhold it rather than invent it. Check actual image load, geometry, tap targets, print and privacy. Separate linked/available content from validated outcomes and Gold review.

| Priority | Industry | Expansion target / needed graphics |
|---|---|---|
| 1 | Banking | NatWest, Barclays, Nationwide, Starling and properly scoped Goldman Sachs; peer financial views, banking/mutual/market infrastructure maps, mechanism and relationship views. Complete Lloyds comparison by dimension. |
| 1 | Aviation | BA, Heathrow, NATS, then remaining airlines and major airports; different carrier, airport, navigation, supplier and regulator economics/operating maps; complete easyJet comparison. |
| 2 | Energy | National Grid reference first, then operator/generator/retailer/system-operator roles; capacity-to-connection and regulated economics graphics. |
| 2 | Technology | Arm reference first, then priority providers across each district; chip-to-cloud/platform/services value chains, verified comparison scopes; explicitly resolve 14 unassessed classifications. |
| 2 | Government | Defra reference first; NHS programme and MoJ next; departmental/agency/ALB relationships, spending and service delivery maps; not a shareholder-return template. |
| 2 | Telecoms | BT reference first; other networks/providers; access-to-service maps with footprint, subscriptions and economics distinguished. |

P7.0's frozen Dot route reconciliation mapped 93 of 110 Dot profile records to existing routes; 17 were non-route/role/held. No duplicate route or new canonical identity is created from this audit. P7.2 does not admit those claims or use documentation as runtime evidence. Queue known retained research against the missing dimensions, then certify exact claims through Source. Only subsequently extend the live experience. An eventual daily integrator should rerun these coverage and visual checks against authorised material and queue exceptions, not auto-publish.

## This draft

- Atlas map now carries breadth/depth totals and per-industry evidence-backed profile/detail counts inside map hotspots. The right-hand desk contains dated insight rather than repeated inventory metrics. Detail lists remain accessible below the map; “profiles” replaces the ambiguous “readings”, with a definition of the existing heuristic. Signed-in progress and comparison/method links sit below the map; no read/permission changes.
- Mundara customer-facing metadata and visible native/retained shared wordmarks are used; unchanged service URL, source IDs, route names, internal Flora/CIOS package names, environment variables and workflows. Historical artifacts/technical diagnostics may retain original names.
- Existing approved Arm, BT, Defra and National Grid art promoted from header crop into the Landscape/Inside content canvas, using the same registered artwork (no new factual assertions). This addresses a specific visual regression, not full calibration.
- Full hosted/browser verification and physical iPad owner review remain required. No merge or deployment in this draft.


## Local validation at draft creation

- 44 local focused HTTP/exploration tests passed (Atlas, reference-art regression, scoped P6 experience and full P5 journey tests); an additional shared-header/Atlas pass ran 34 tests successfully, overlapping the Atlas tests.
- An older anonymous-explore test still asserts the historical `Intelligence editions` home label. It fails identically on unchanged P7.1 at the same assertion. It is not suppressed or rewritten.
- Chromium and WebKit browser launches were attempted. Local Chromium launcher lacks the executable and WebKit is not installed; no layout result can be claimed locally. Updated hosted browser assertions require map-contained coverage, visible map counts, independent desk, no coverage/hotspot overlap, retained geometry/navigation and no loss of existing tests. Hosted R1.2 validation is required before merge.
- The audit snapshot is documentation, not runtime input, and was generated from exact baseline live public profile lists plus isolated baseline route and artwork checks. The candidate's four reference-art improvements have separate HTTP regressions.

## Owner-approved release-gate reconciliation (27 December 2026)

The original candidate `05156cccd1967d1895a7503e2f63c562b20430a7` failed BIE-2/3, AUTH-1/2, UX-R1, FIG-1 and EAI-2 historical owner assertions on the changed shared design-system wordmark; its exact candidate gate refused release. G1 commercial browser tests independently failed on the stale first-line-only hotspot assertion in both engines. The owner approved repair and explicitly accepted the bounded current-main deployment exception for P7.2 only, conditional on fresh R1.2 evidence.

The compatibility change recognises exactly six presentation-only legacy module cuts, matching complete SHA-256 digests, reversing only the finite renamed labels and verifying the complete reconstructed bytes against P7.1 main. Unknown mutations remain visible to the original historical checks. No permission, route, data, baseline, comparator, trusted policy, workflow, deployed runtime or release-gate verification change has been added by this repair. The browser test now requires the original exact industry names/links, independently reconciled eligible counts and accessible label associations, touch size and bounded chip geometry; the map coverage and non-overlap assertions remain. Fresh hosted browser, security, comparator and exact-candidate gate receipts are required; failed original observations are not valid release evidence. Local browser execution remains unavailable (missing executables).

## Final customer-facing name — Groe (27 December 2026)

The owner selected **Groe** (lowercase **groe** wordmark) and the strapline **Insight. Investment. Sales.** This supersedes the draft's earlier customer-facing Mundara naming. The Insight Atlas remains the opening experience; the public Today title, product metadata, help/Ask, shared screen wordmarks, account entry/error text and visible private Sales banner use the new name. This is a screen-brand change, not a new product capability or an investment feature release. Preserve the Flora/CIOS technical system identifiers, legacy `/mundara/` and `/flora/` routes, headers, configuration, provenance/history and existing Render hostname. Historical evidence records, archived artifacts and technical owner surfaces may retain their original naming.

The exact failed predecessor `44c5b8f6a24e4fc5fb46f1553b77fb3862bf341f` reached 13 successful workflows before the commercial workflow and gate failed: the new compatibility test required historical Git objects not present in the deliberately shallow commercial checkout. The final cut separates the complete pinned-byte/finite-label reversal from the additional historical Git-object assertion. The shallow test verifies exact before/after SHA-256 digests and mutation rejection; full-history checks retain the original independent Git predecessor comparison, with a further negative test proving missing or mismatched historical bytes still fail closed. Nine exact protected presentation file cuts are checked against P7.1 base (including only visible auth, HTTP error, legacy question and title labels in the three additionally protected modules). P6.4's exact dispatch test first reverses this new visible-label cut and still checks its original hashes and unknown-mutation rejection. No change to permissions, routes, model, Source or original comparator/security baseline or trusted release policy. Fresh hosted assurance is mandatory before merge and one authorised manual deployment from verified new main. The existing inactive R1.1 production probe still uses the historical Today label; this deliberately does not alter that trusted release executor. The owner's separately accepted current-main exception uses independent live Groe probes after deployment.

Managed sign-in and public brand checks require the existing authority boundary, not a new auth mechanism. Existing local Chromium/WebKit executable limitations remain; hosted browser checks and physical iPad review are required.

## Historical browser proof — exact Groe title equivalence (owner-approved)

The hosted candidate `36809f5761d5563ee91f1dc4878eadd30b4f15ee` passed the commercial shallow-checkout non-browser validation but failed the historical Living Enterprise browser comparison outside its already-excluded masthead: the three legacy Lloyds stream titles changed from `FLORA` to `Groe`. Isolated exact P7.1-versus-candidate rendering found that this was the only byte difference after the reviewed masthead exclusion for Landscape, Inside and Forces. The owner rejected keeping old customer-visible branding solely to satisfy the historical test. The repair explicitly requires the original full title on the archived browser and the exact full Groe title on the actual candidate browser, then reverses that single complete expected title in the HTML checksum input only. The existing before/after content and remaining byte equality, interaction, withdrawal, responsive and accessibility checks all remain; unknown/duplicate/wrong-stream titles and non-title mutations are covered by regression tests. No runtime change, historical evidence rewrite, source/permission change, baseline change, or workflow/gate change is made by this repair. Existing compatibility experiences will be audited for retirement separately, not deleted in P7.2.

Local independent check: downloaded failed job artifact `18002435266` (SHA-256 `0315242eb3afaa5280311aa4d9d94a72feab09bbdb2d32c694c7701a19688aea`), verified it against the hosted upload digest, and compared the three archived `Browser-before.json` HTML hashes from `97d316c640c96d99c2301819f8aac00b3b9c1398` with the candidate render after **only** the exact-title reconciliation and the previously approved exclusions. All three matched. Actual browser execution remains mandatory in fresh hosted validation; local browser executables remain unavailable.

Two additional unchanged historic file-cut tests (Living Enterprise and Gold Standard) had called the public-alpha predecessor directly, before the now-required exact P7.2 whole-file title-cut verification. Both now reverse the already-pinned P7.2 cut first, prove unreviewed mutations remain unreversed, and retain their original Git byte/AST comparisons and archive pins. No original assertion is suppressed.

## 28 December — compact count-bearing Atlas chips

The previous exact candidate `e2c38941dccc40f119c74cff265cfcad080f40a8` completed 16 of 18 hosted workflows successfully, including all Enterprise Economics, security and FLORA validation. The G1 composition assertion failed in Chromium (50.15625px) and WebKit (50.140625px) against the retained 44px **visible** label height limit. The separate minimum 44px touch target is unchanged. The prior gate correctly failed.

Keep exact industry names, full Source-derived profile/detail counts and their accessible description. Limit the compact padding and line-height change to chips containing the count, leaving the original single-line styling, font sizes, anchor geometry, map placement, links and evidence rules unchanged. Counts may wrap naturally without clipped text. Preserve all existing browser assertions and add diagnostics and actual text rectangle containment for each label at the existing three viewports, plus vertical containment in its link. Fresh hosted checks in both engines remain required; local browser executable/checkout availability prevents claiming local browser success. No Source, identity, access, gate, workflow, policy, permission, comparator-baseline or infrastructure changes. No merge or deployment until exact fresh validation and independent release receipt verification succeed.
