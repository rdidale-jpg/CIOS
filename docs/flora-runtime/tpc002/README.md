# TPC-002 — Governed Twin Integration Engineering

28 December 2026. **Repaired bounded engineering proof: local PASS; hosted validation pending; production integration and Research Dot instruction change: NO GO.**

Base main `00fc830375dddd464a96946c6c344573afe9323d`. TPC-001 draft PR #822 at `2657e02c97816010d861ff44013145c1d52e91f1`, P7.5 draft PR #821, frozen Dot PR #809 Run 12 `d4746d1d09a5a1962182a0efb722261c46e06e1b`. This is a separate draft from accepted main so it does not silently merge either research or calibration PR. No production datastore, secrets, Source use grants, identities, financial execution, publication, Dot schedules, or deployment were modified.

## Decision

TPC-001 identified stale trusted model claims after withdrawal, inadequate typed claim reconciliation and separate public read owners. TPC-002 implements bounded controls through existing owners rather than another memory or import engine.

- Source lifecycle: exact current original URL + SHA-256 is required for Dot-linked Evidence and explicit document-revision dependencies; ambiguous current revisions fail closed. No public release fallback, no lifecycle writer, no new Source permission. Legacy Evidence lacking a revision contract retains its established contract, not a new grant. Explicit known withdrawals and unavailable/ambiguous revision-dependent Evidence are normalised to retired on detached Evidence reads; no original records are overwritten.
- The existing protected Blueprint mapping, promotion and material-pressure owners remain byte-identical to main. The Source-owned detached Evidence read and explicit current-support preflight reject unavailable revision-dependent Evidence and explicitly withdrawn/restricted Evidence. The historical raw Blueprint helper is unchanged; the new preflight is required before an authorised Dot mapping/approval, and automatic admission is not enabled. Source lifecycle does not grant use rights or subject approval; the existing reviewer/mapping/plan/promotion roles remain unchanged.
- The historical model snapshot (`EnterpriseModelRepository.get`) is immutable on a read; `get_effective` evaluates accepted Observation lineage and current Evidence through the existing owners. For managed revision-aware or explicitly inactive lineage, current trust cannot be assumed on the basis of stored history. Legacy snapshots with no revision contract and no known negative lifecycle state preserve their established Canvas display (not reverified or newly admitted). The factual/enterprise memory workspace, scoped commercial replay and existing entitled Enterprise Canvas now consume this effective view. Explicitly human-supplied provenance remains governed separately. Coverage excludes non-current and contradicted facts. Unsupported current values are displayed as historical, not silently removed from memory.
- One Observation's supporting Evidence list is **conjunctive**, not an assumed OR. Separately supported accepted Observations for the same current value, reporting scope and period can preserve support; historical and superseded observations cannot. Scope ambiguity holds the value. No automatic correction, history mutation or arbitrary choice of preferred conflicting evidence.
- Read-only typed financial claim reconciliation distinguishes exact claim/source candidates, same claim with different source, conflicting amount, different scope/period/basis/state/currency, unresolved metadata/ownership and no scoped match in supplied inventory. No automatic mapping/admission; an empty/partial inventory is never proof of novelty. This limited comparator is not a general semantic engine or a complete representation of leadership, operations, technology and supplier relationships.
- Existing public financial statement catalogue and publication owner: Dot-derived entries must carry an exact `dot_source_revision_sha256` in BOTH reviewed retained Source record and catalogue entry, matching document identity and strict current Source lifecycle; no private model lookup or copied private data on public routes. Existing typed Source-use, document publisher, source integrity, measurement and audience gates remain unchanged. Legacy published entries retain their existing contract. No real Dot-derived entries added.

## Proof

TPC-001's selected three structured groups were replayed through real Blueprint staging, then real approval/promotion **only with synthetic fixture role and synthetic current Source revision in a fresh temporary directory**. A real candidate disposition of defer remains zero expected mutations; absence of actual Source permission and canonical identity remains a blocker.

| Outcome | NatWest | British Airways | NATS |
|---|---|---|---|
| Structured candidate staging | 4 | 4 | 4 |
| Real candidate plan mutations | 0 | 0 | 0 |
| Conditional fixture Evidence/Observation writes | 4 | 4 | 4 |
| Durable model attributes | 2 | 2 | 2 |
| Source withdrawal prevents re-projection and effective trust | pass | pass | pass |
| Explicit Evidence retirement removes effective trust | pass | pass | pass |
| Original model bytes unchanged by read-time withdrawal | pass | pass | pass |
| Same approval and new package exact replay | pass | pass | pass |
| Scope rejection, fault compensation, contradiction, supersession | pass | pass | pass |
| Typed exact/corroborating/conflict/scope/period/missing/identity distinctions | pass | pass | pass |
| Existing factual digital Twin workspace | HTML pass | HTML pass | HTML pass |
| Conditional existing public typed financial statement projection | held | 2 matching lines | 2 matching lines |
| Public Source withdrawal, identity/revision mismatch and wrong subject | not applicable; hold preserved | pass | pass |
| Native public Groe Landscape/Inside/Forces | not proven | not proven | not proven |

See [fixture-receipt.json](fixture-receipt.json). The positive public fixture constructs a temporary repository-owned Source catalogue and minimal numeric facts from the selected candidate values, with **test-only** provenance, subject bindings, Source rights and publisher catalogue. It exercises the actual `statement_sources.records` → `public_statements.statement_series` → existing presentation renderer. It does not independently verify those disclosures, create actual Source records or admit any public claims. NatWest original URL includes a `~` path segment which the exact existing publisher validator rejects. Do not weaken that gate or silently substitute an original URL; owner must independently verify a permitted publisher binding or retain hold. BA and NATS preserve reporting scope (IAG operating-company reporting, not statutory BA plc; consolidated NATS Holdings, not a regulated subsidiary). The NATS public fixture uses 26 June release date from Dot, not 25 June approval date.

Five additional focused unittest cases passed: independent same-scope same-value corroboration survives one withdrawal, all supports withdrawn removes trust and coverage without changing original model bytes; joint support cannot be interpreted as independent; scope mismatch cannot corroborate; ambiguous Source revision and explicitly withdrawn/restricted Evidence fail closed; legacy Canvas model display survives absent revision/Observation contract, while explicit withdrawal makes it unavailable and original bytes remain unchanged. Python compile checks passed. The partial local checkout used exact accepted source blobs. Argon2-cffi was unavailable locally; the same test-only fail-on-password-operation dependency shim used in TPC-001 was used for domain tests (not committed). The local environment cannot run full pytest/hosted release checks or real browser; no security suite result, full native page, physical iPad or production proof claimed. The initial hosted attempt had 10 successful workflows, six failed and one cancelled, including two new Canvas regressions from over-broad legacy support checking, protected Blueprint owner byte-preservation failures and unreproducible historical FIG-1 output. The repair restores the three protected owners exactly, retains the historical raw helper behaviour, moves revision-dependent handling to existing Source-owned reads, and gates effective-model enforcement to managed or explicitly inactive lineage. No historical tests or baseline fixtures were changed. The repaired local three-target fixture replay and all five focused cases passed; repaired hosted checks must pass and receive owner review before merge.

**Remaining boundary:** raw historical model snapshots retain their original stored trust field. The effective view is a conservative read-time projection, not a rewrite of canonical truth or a complete sweep of every possible model consumer. Legacy data without managed lineage is not reverified; a missing managed Evidence row is detected when its Observation retains a Dot/explicit revision marker, but if both linked records are absent, a legacy snapshot alone cannot establish the missing lineage. The raw historical candidate helper is not a substitute for the new Source preflight. Extend/verify all remaining privileged consumers and historical views before automated integration. Public owner records are independent permissioned snapshots; a private model update alone does not generate or publish one. This PR establishes a strict lifecycle pin for an already owner-reviewed public record, not automatic export/publication.

## Current inventory and the two-match question

The 53 structured groups in TPC-001 remain 46 candidates for reconciliation, six explicit holds, one context-only record. A group is not an atomic claim. Only the six selected financial measurements were atomised and exercised; no actual production canonical inventory was accessible in the available GitHub repository or Render connector. The owner-approved Render service discovery located Flora - Current and its persistent disk, but the connector has no disk-file/shell reader and the dashboard requires an independent sign-in. No actual records were read. We must not infer a production identity from a public route, or describe six fixture matches as six actual existing claims.

Added a bounded owner-operated **read-only** snapshot examiner `tools/research/tpc002_inventory.py`. It requires an authorised *isolated copy* of the current memory Observation/Evidence/Enterprise Model files and owner Source lifecycle; it refuses the configured runtime directory. The owner bindings file is an explicit reviewed map from fixture proposed subject labels to actual canonical enterprise IDs, workspace IDs, exact reporting scopes and review references. This is a procedure for the authorised owner, not a role grant or automatic assertion of an identity. It will not compare across workspace/source scopes or disclose raw retained values/statements in the receipt, and only compares the six selected typed candidates. Missing bindings, model or scoped inventory are separately reported; evidence without a verified workspace binding is deliberately excluded. No novelty may be inferred from a scoped no-match.

Example on a controlled non-production copy (not run on real data in this sprint):

```bash
python tools/research/tpc002_inventory.py \
  --authorised-snapshot /controlled-copy/flora \
  --owner-bindings /controlled-copy/owner-reviewed-bindings.json \
  --candidates /controlled-copy/selected-candidates.json
```

Use an owner-approved secure export/copy with minimal scoped data only; do not upload private full memory into a public PR or disclose other workspace data. Then atomise the remaining groups and explicitly compare the applicable vocabulary, actor/role/relationship, temporal and scope identity; preserve holds and disputed/unknown facts. The script is implemented and help/syntax checked, but has not been executed on actual owner-bound data.

## Reproduction

With project dependencies installed, including real Argon2, checkout this TPC-002 branch, extract the pinned Dot Run 7/8 JSON files from PR #809 to a read-only directory, run:

```bash
python -m unittest -v tests.test_flora_tpc002_support
python tools/research/tpc002_fixture.py \
  --dot /path/to/frozen-dot-files --main /path/to/tpc002-checkout \
  --output /tmp/new-tpc002-fixture-proof --exercise-fixture
```

The fixture test checks the frozen Dot file and bundled baseline Source register Git blob hashes, sets an isolated temporary data root, uses existing repo test authority, refuses existing output, creates ZIPs in memory, and never writes fixture Source/catalogue records outside its temporary directory. The earlier TPC-001 proof is preserved in its own draft; TPC-002 replay script derives from it for separate repeatable testing. No binary artifacts committed.

## Remaining release gate — complete TPC-002, do not start a parallel research programme

1. Owner-authorised read-only identity/inventory receipt for the three targets; independently resolve actual Source/Financial rights and publisher binding (particularly NatWest), using existing reusable Source category rather than unnecessary per-number legal approvals. Atomise and reconcile the rest of the 46 candidate groups against the actual scope; retain pending uncertainties.
2. Use existing Blueprint reviews, mappings and promotion only after approved scoped identity and Source conditions. Run in authorised non-production copy. Test heterogeneous operations, leadership, tech and supplier claims; extend owner vocabulary only with explicit governed semantics. Demonstrate actual before/after baseline, replay, fault and withdrawal. No reconstruction of missing facts.
3. Publish only separately approved, typed Source owner snapshot records through existing catalogue/presentation identity bindings (strict Dot revision pin) to real Groe native views. No public read of private ledgers. Native Landscape/Inside/Forces, real coverage, user experience, entitlement and source lifecycle e2e acceptance required on hosted checks and iPad. Public correction/contradiction must use the existing typed history and Source gate; do not silently switch reporting scope.
4. A second research cycle against genuine retained inventory must show knowledge gaps closed, changed/new/corroborated evidence appropriately reconciled and no duplicate canonical mutations. Only then revise the live Research Dot prompt from TPC-001's proposed atomic candidate contract and schedule the separate governed Integration Dot. Explicitly no scheduled automated production writes, merges or deployments without owner authority.

**GO** for engineering review and an owner-scoped non-production inventory/calibration step. **NO GO** for production admission, declaring completed Twins, automatic public publication, live Research Dot prompt replacement or daily integration schedule.

## TPC-003 — Owner-scoped inventory without Render sign-in

Owner directed us not to request Render sign-in. Use Flora's existing verified
human session, active workspace, package.inspect role, and exact persisted
Enterprise Canvas ACL. No new credential, machine impersonation, public
endpoint, route allowlist, secret, production-store access, Render dashboard
sign-in or logging of private contents was introduced. The web dispatcher is
byte-identical to accepted main. The existing owner dashboard links to the
existing per-enterprise private Canvas; the owner-only Canvas section embeds an
inert machine-readable JSON receipt, plus a private download and copyable JSON.
Only one selected enterprise is inspected. The receipt is explicitly incomplete;
it can be consumed from the existing authorised page or a separately authorised
owner-provided copy. The integrity fingerprints are not anonymity and must not
be treated as public data or automatically shared with a Dot.

The read service uses the existing Evidence, Observation and Enterprise Model
owners and the typed claim comparator. Exact persisted identity and resource
scope are mandatory. Legacy unbound or mixed-workspace model attribute lineage
is not exposed (not even its domain/count). A scoped observation needs all its
Evidence IDs to be in the same authorised workspace and exact canonical owner.
Only unambiguous, currently supported, revision-managed typed financial facts
can contribute an equality index. Counts distinguish scoped observations,
Evidence and model attributes; managed-current versus requiring review are
grouped by existing domains. The receipt exposes no raw statement, amount,
source locator, workspace ID, ACL, identity token, prior values or unknown
content. It is not a portable admission or Source-use receipt. An empty or
partial index does not establish novelty, and the comparison service returns
advisory dispositions only. Human/legacy facts and general nonfinancial
semantics are not reverified by this narrow contract.

### Observed live public profile baseline — 28 December 2026

These are actual live **public** page observations, not private canonical
inventory:

| Target | Overview observed | Candidate measurement baseline |
|---|---|---|
| NatWest | Two evidence topics: economics and suppliers/relationships. H1 2026 total income £8.862bn, operating profit before tax £4.318bn; H1 2025 £3.585bn profit before tax. Relationships with OpenAI, ServiceNow and Cognizant. | The selected 9M 2026 and 9M 2025 operating-profit candidates are different periods; do not deduplicate against the H1 figures. |
| British Airways | One topic: supplier relationship, NTT DATA continuity application and production IT disaster recovery; proposed integration explicitly not delivered. No eligible comparable enterprise financial observations in this profile. | No displayed comparison for the selected IAG operating-company pre-exceptional profit atoms. |
| NATS | One topic: operations/NR28 business plan submission; regulatory determination separate. No eligible quantified enterprise measures for this executive reading. | No displayed comparison for the selected consolidated NATS Holdings revenue atoms. |

All three explicitly label themselves scoped profiles rather than completed
enterprise Twins. Accepted repository research includes NatWest asset
BK-ENT-002 (version 1.0, validated research, cut-off 17 July 2026); its document
is not proof of the runtime identifier, current scope or canonical admission.
The production owner dashboard returned 403 to an unsigned request, exactly as
designed. Thus 0 of the 6 selected atoms were established as exact matches
against the observed public overviews; the actual private canonical claim match
count remains **unknown**. The 53 candidate groups must not be confused with six
typed atoms or three scoped profiles.

### Verification and deployment gate

Replayed the original frozen Dot assets through the isolated Blueprint fixture
with test-only authority for all three targets. Each receipt contains 2 scoped
Evidence records, 2 Observations, 2 model attributes and 2 typed claim index
entries; each candidate was compared using the existing typed comparator. Four
denials per target (anonymous, insufficient role, wrong workspace, different
principal) passed; no export contents on denial. Downloaded and embedded JSON
agree, and withdrawal removes the whole current matching index for each target
without changing the historical model. Original Evidence, Observation, model
and lifecycle bytes were verified unchanged by the read. This is **fixture
proof only** with the documented local Argon2 fail-on-use shim. A new hosted
real-CIOS-authority test uses the existing isolated Supabase-provider fixture
and asserts no cross-workspace attribute/count leakage, no ACL grant on read,
withdrawal, no data mutation and revocation. It has not yet been run in hosted
CI. No production deploy or data changes made.

The previous repaired head passed 14 of 17 hosted workflows at the time of
extension, three in progress (Flora validation, Enterprise Economics and
release gate). The inventory extension requires fresh hosted checks. Do not
merge or deploy on the basis of an isolated replay.

Next, validate the released private receipt against the real canonical
enterprise identities once an existing authorised Flora owner context or
owner-approved scoped receipt is available. Never request Render sign-in,
infer an ACL/identity from a public profile, share a human cookie or create a
public/private bypass. Automated Research and Integration Dot consumption
requires a separately approved scoped service-identity/connector contract or
an owner-approved transfer of a minimal receipt; the human-only CIOS authority
is deliberately not expanded here. No Research Dot instruction changes prior
to actual inventory/reconciliation and a second real research cycle.
