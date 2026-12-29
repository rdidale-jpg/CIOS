# LI-1 — Lloyds / easyJet integration calibration

**Initial checkpoint (historical).** See [completion candidate](completion.md) for the typed projection repair and bounded native public selections. The original receipt below is preserved unchanged.

**Disposition: conditional isolated transaction proof, HOLD live activation.**
No production changes, Source decisions, identity mappings, certification,
public claim publication or DOT schedule changes are authorised by this work.

## Calibration scope and source checks

Base main: `a9edb3a25fa95bd1afd7779a679ab1d364bfb196`.
Frozen research intake: PR #809, `71826956570d62ba979adc574ade2cb13b968aad`
(run 25 checkpoint; selected rows from runs 20 and 21). Calibration proposal
#829, `04b4a1768890c6d960af77c7a19c9c919ec271ce`. Builds on TPC-002/003
and P8-LI shadow route, not a competing importer. Research continues
independently; never consumes or overwrites the moving research head.

| Enterprise | Retained reference (not proof of canonical identity) | New axis for review |
|---|---|---|
| Lloyds Banking Group plc | £6,625m statutory PBT, nine months to 30 September 2026; PFI snapshot pointer | £6,661m FY25 statutory consolidated Group PBT |
| easyJet plc | £518m external holidays H1 FY26 revenue, existing IE1 pointer | £610m FY24 headline Group PBT (issuer APM, not statutory) |

The two Annual Report PDFs were independently retrieved over HTTPS (200) and
their SHA-256 digests matched the pinned DOT revisions exactly; direct
PDF table inspection corroborated both amounts. Lloyds PDF p53 (printed p51):
FY25 £6,661m versus FY24 £5,971m statutory PBT. easyJet PDF p145 (printed p144)
and p165 (printed p164, note 8): headline FY24 £610m, FY25 £665m; distinct
statutory FY24 £602m and FY25 £658m. Do not conflate accounting bases.
No PDF bytes are committed; locators, hashes, retrieval metadata, typed
scope, basis, period, provenance and original file/group digests reside in
[calibration-input.json](calibration-input.json). Both independently checked
annual-report revisions are **not listed** in the pinned bundled Source
lifecycle register; it contains other digests for the same URLs. This is
not a permission/admission decision. Retained sources are listed current,
but do not infer new use rights or backfill unset retained snapshot hashes.
Only the selected new candidates received independent document recapture.

Read-only live snapshot: both public landscape, finance-topic, Inside and
Forces routes returned HTTP 200 (eight responses). The easyJet landscape
showed H1 FY26 £518m holidays revenue in context, consistent with the retained
reference. The Lloyds retained PBT pointer was inspected in the repo only.
HTTP status is not semantic journey acceptance, exhaustive inventory,
permission, proof of claim novelty or proof of private canonical state.
See [public-baseline.json](public-baseline.json). No live writes were attempted.

## Test design and observed results

Run `python -m tools.research.groe_li1_calibration` from the exact base plus
this change, with normal application dependencies; the CLI checks the pinned
register blob. A changed register requires explicit re-review; regression
tests use the historical input independently. Run
`python -m unittest tests.test_groe_li1_calibration`.
The local environment contained an exact-blob materialised subset of main,
not a full repo or deployed database. The Argon2 dependency was missing;
the temporary local runner supplied a fail-closed stub that throws on any
hash or verify invocation. This is NOT an authentication/security test. The
stub is not included here. Hosted suite with real dependencies required.

Uses existing Blueprint archive/validation, candidate review, explicit
mapping, dry run, approval, canonical promotion and memory model/support
services, scoped reconciliation, Source lifecycle and factual workspace
renderer. Uses the repository's existing synthetic scope context. Fresh
temporary data directory per pair. No real identities/access rights, no
live source registry edits, no production data, no public adapter changes.
The retained side is a deliberately constructed historical fixture seed
(not a mapping to, or proof of, actual owner records). Fixture candidate
clearance is simulated, not supplied as an actual approval.

Both pairs: two retained seed objects (one Evidence + one Observation);
new candidate stages with zero mutation; deferral plans zero writes;
conditional scoped approval plans two objects; unrelated fixture owner
denied; injected projection failure preserves prior state; retry creates
exactly one Evidence and Observation, two trusted typed model attributes
with lineage; same-scope divergent value held; alternate scope not treated
as same claim; same approval and fresh package replay produce zero writes;
workspace shows observation and evidence references; source withdrawal
makes candidate support unavailable without deleting historical or unrelated
retained state. [fixture-receipt.json](fixture-receipt.json) is the observed
receipt, not a production promotion receipt.

## Findings

1. Atomicity falsely treats the exact accounting labels "profit before tax"
   and "profit after tax" as temporal transitions. Narrow correction masks
   only these phrase tokens for the transition diagnostic; also fixes the
   existing from/to boundary so currency-prefixed endpoints remain held.
   All other checks remain unchanged. Regression verifies real transitions,
   speculative claims and multi-claims remain held. This does not change
   financial projection capabilities or authorise the observation.
2. Actual DOT retained baseline £11,084m underlying net interest income
   (LBG nine months to September 2026) has a typed normalised amount in
   Evidence but durable model projection stores statement text. Effective
   trust is support_unavailable; reconciliation unresolved. No false reuse
   or new publication; negative fixture reproduces defect. Correct the
   existing typed Observation/Model projection and support comparison
   together rather than adding more prose regex cases or bypassing trust.
   Held fixture test must be replaced with positive/negative typed tests
   when the repair is implemented.
3. Public rendering is not equivalent to the factual workspace renderer.
   Existing public views remain unchanged. Actual owner-scoped inventory,
   existing identity and evidence IDs, explicit Source/Financial use
   decision, candidate novelty vs retained facts, and native public adapter
   lineage / withdrawal behavior must be independently reconciled.
   No autopromotion from no-scoped-match, no new scope or implied rights.

## Release gate / follow-through

- Do not activate an autonomous integration DOT or promote the two new
  claims merely because they match original reports and fixture checks.
- Resolve finding 2 with a typed-value projection contract across existing
  owners, preserving existing legacy reads and proof of non-regression.
- Complete TPC owner-scoped reconciliation and the Source/Financial
  decision for exact source revisions and use; prefer exact reuse where
  proven, defer conflicts and incomplete lineage.
- Demonstrate real candidate through actual owner-authorised admission,
  native public release review and readback, repeat and withdrawal safety.
  Require hosted checks; owner review before promotion/deployment.
- Keep hourly research running; priority is certification gaps across
  enterprises, then industry completeness, then maintenance (with
  time-sensitive deterioration/withdrawal as an interrupt). Nothing here
  changes schedules or claims a twin is certified.
