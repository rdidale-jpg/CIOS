# Groe P7.5 — frozen Dot catch-up and repeatable review bridge

**Disposition: draft for owner and hosted review; not release approval.**

P7.4 was accepted on the owner's physical iPad on 28 December 2026.
Production remains P7.4. This work builds on main
`00fc830375dddd464a96946c6c344573afe9323d`.
The independent ongoing research branch is frozen for this review at PR #809,
Run 12 `d4746d1d09a5a1962182a0efb722261c46e06e1b` (tree
`b8a4abc4794f45e16f40b4eec380bd30bbf0373f`).
Run 11 comparator: `47c65455f9ef900a60eeb0455aa589e34a9cfb4c`.
Do not merge the research branch, change its schedule, or treat its mutable
head as publication authority.

## Catch-up disposition

The research register reports **103 research-enriched existing profiles,
66 deep-partial research candidates, zero newly completed Twins and zero
Source admissions**. These are author research counts, not live Groe
coverage or independently confirmed maturity. The profile-review register
contains 119 initial wave entries, not 119 unique organisations. 102 have
exact historical P7.0 route pointers; 17 do not. Route pointers are not
canonical legal-entity or subject bindings. Wave 7 subruns are handled in the
structured index. Fourteen technology role gaps remain unassessed.

The read-only review tool indexes all 824 structured observation groups
(including four aliases), four ONS series and 24 GSI financial series; no
heterogeneous fact total is implied. Wave 1 narrative dossiers are retained
via immutable file and profile pointers, not fully atomised or independently
re-reviewed. The receipt lists the 41 exact selected Dot input blobs; this
is not an inventory of every file in the original Dot tree. Source identity
index contains 685 unique literal locator/revision pairs. Locator hashes
preserve matching without copying URLs including signed query material.
The comparison uses the main's static Mundara evidence definitions and
bundled register; neither proves live owner lifecycle, permission,
legal-subject identity or claim-level equivalence.

| Disposition | Review objects |
|---|---:|
| Exact retained claim reuse, runtime owner gate required | 2 |
| Existing source, new claim review | 59 |
| Changed literal locator revision | 10 |
| New or mixed source claim review | 632 |
| Unresolved source trace | 16 |
| Retained context, review only | 41 |
| Held | 49 |
| Scope held (GSI financial series) | 24 |
| Capture held | 3 |
| Partial hold | 12 |
| Alias/corroboration | 4 |
| Total | 852 |

No new claim was approved, published, or admitted to Source. Same URL plus
different revision, same issuer or similar slug never grants authority. A
Source match is not a claim match. The remaining research requires explicit
scope, source-owner and claim-level review, with economic basis and
as-of-date; contradictory or absent records stay held. Preserve all prior
maturity, identity, access, private research, workspace, Opportunities and
Pipeline boundaries.

## Native evidence actually reused

Existing route owners return evidence under their existing permission and
revision gates. Each selected disclosure must also match a reviewed exact
row identifier, revision and semantic fingerprint of scope, period,
locator, title, summary and metrics. Duplicate conflicts, withdrawal,
revision or scope changes remove the affected disclosure, not reconstruct
it. No runtime reads of Dot inputs or review artifacts. No separate owner,
route, canonical identity, database migration or external source.

Two exact Dot-to-main claim matches:
- DOT09-HCTX → HSBC UK Bank trade-client migration disclosure, H1 2023;
  historical adoption only, not present-day coverage; identical original
  revision and record fingerprint.
- TEL6-O035 → BT adjusted service revenue H1 FY27 vs FY26, £7,685m vs
  £7,726m; identical original revision and reviewed figures. The existing
  row also reports total revenues. A new readable chart compares each
  reporting basis separately, never substitutes one for another.

21 existing eligible disclosures are selected across 12 role-oriented
native journeys, not 21 new facts or 12 newly completed Twins. Existing
context selections beyond the two exact matches are **not** Dot claim
equivalence or evidence admissions.

| Industry | Routes improved |
|---|---|
| Banking | HSBC UK |
| Aviation | Ryanair, Virgin Atlantic, Gatwick |
| Government | DWP |
| Energy | NESO |
| Technology | Arm |
| Telecommunications | BT, VodafoneThree, CityFibre, giffgaff, PXC |

VodafoneThree and CityFibre retain existing technology-provider URLs also
used in the telecommunications directory. No duplicate routes. Giffgaff
and PXC newer captures remain unadmitted; the views use only previously
retained operating-role context. No implied current leadership, commercial
terms, legal-entity equivalence or causal claim. Overview links to Inside;
Inside and What's changing expose exact reviewed proof with explicit
unanswered operating questions. P7.4 editorial visual system, existing
navigation and all prior disclosures stay intact.

## Repeatable bridge — shadow only

Run the tool against two explicit, verified immutable directory snapshots
(the selected Dot files from the frozen checkpoint and main's
`cios/applications/flora` source definitions/release revision register):

```sh
python tools/ci/dot_integration_review.py \
  --dot /verified/dot/research-directory \
  --main /verified/main \
  --dot-sha EXACT_DOT_SHA --main-sha EXACT_MAIN_SHA \
  --review docs/flora-runtime/groe-p75/reuse-review.json \
  --previous /last-complete-review --output /new-review
```

Omit previous on initial backfill. Verify the input checkout identity
before invocation: the supplied full SHAs are operator attestations, not
independent remote verification by the script. The input file hashes in
the receipt permit independent audit. No overwriting a previously processed
cursor; receipt is written last, previous index and source-index hashes
must match, and any authority fingerprint change forces re-review.
No-op requires unchanged dispositions and unchanged authority. Source
capture failure, absent candidate, ambiguous trace or new revision does not
publish or silently remove a live claim. This tool is a review bridge, not
a Source admission, production job, scheduler or fully independent
change-signal publication mechanism. A separate controlled commission is
needed for unattended daily operation, independently verified source and
identity decisions, approval/write path, rollback and monitored replay.

| Replay | Total | New | Unchanged | Result |
|---|---:|---:|---:|---|
| Run 11 initial | 752 | 752 | 0 | Review required |
| Run 12 delta | 852 | 100 | 752 | Review required |
| Run 12 repeated | 852 | 0 | 852 | No-op |

Here, unchanged refers to review groups, not Source lifecycle or live facts.
The run 11 and replay receipts are supplied; Run 12 full indexes are the
latest shadow cursor. All are non-runtime review artifacts. The exact
prior snapshots and tool can reproduce earlier indexes.

## Verification and release gate

- Exact downloaded inputs checked against Git blob hashes; baseline live
  reads on all 12 target routes returned HTTP 200. Exact historical HSBC
  and BT disclosures were present. No private access.
- Local syntax check; isolated render using exact actual row definitions,
  existing duplicate gate and stubbed source/link presentation: 21 rows,
  36 perspective renders and 12 groups of adversarial cases (withdrawal,
  changed scope/revision, duplicate conflict, wrong entitlement/view);
  BT separate comparisons. This is not a full application/server test.
- Shadow backfill, delta, identical replay and corrupted prior-index
  rejection passed. No output cursor published after corruption.
- Native server and Chromium/WebKit iPad portrait/landscape tests added to
  existing suites. Full hosted suite and physical owner acceptance are
  **pending**, not claimed passed. Source/rights gates and all other
  inherited checks must pass at exact PR head, with failures investigated
  against the accepted baseline.
- Legacy retirement: **hold** remaining bundles until exact current
  native/source/directory/access parity is independently established.
  No legacy route, bundle, image, fallback, permission or commercial
  functionality removed in P7.5.
- No source/admission write, entitlement change, canonical identity
  mutation, commercial opportunity creation or deployment. No daily job
  activated. Owner to assess native enrichment and next integration
  admission path after hosted checks; no automatic merge/deploy.
