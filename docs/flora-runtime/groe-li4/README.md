# LI-4 — Living Intelligence Factory (engineering candidate; live activation HOLD)

Status: isolated engineering candidate only, 29 December 2026. No code deployed,
no owner-scoped live twin inspected, no authority granted, no admission or
certification. Existing hourly research pilot remains separate and unchanged.
Research PR #809 must remain unmerged. Exact deployed baseline:
`c923c66a189fbdb10fa7086c517afc3c17339210` (LI-3 #835).

## Evidence and prioritisation

This checkpoint covers waves 22–35, exact research commit
`f66d6e9d4d3c91e4a965e8983015ee7e0ab0655a`. The offline script reconstructs
the deployed LI-2/3 candidate snapshots from pinned blobs before preparing
297 additional groups (753 total). A group is a research work item, not a fact, accepted
certification atom, canonical owner or evidence of novelty. Profiles are
research strands, not necessarily legal entities or verified canonical record IDs.

The queue preserves prior groups, prioritises exceptions, Lloyds/easyJet,
other enterprise gaps with explicit proposed material links, industry
gaps, then maintenance. Rotate across industries within each lane. Proposed
requirements are not accepted certification denominators. Unknown links
remain unknown. The latest seven-field research matrices cover 18 profiles;
126 field tracks are **not** a completion percentage. Held references omitted
by older matrix schemas remain unknown (null). No group can be promoted
partially simply because some of its sources look ready.

Repository-reference Source comparison (waves 25–35 only): 564 groups,
565 distinct exact original URL+SHA pairs, 564 absent and one current in
the pinned reference file. Two groups mix current and non-current references,
three have unresolved references and 559 have no current reference. No group
is fully current; 189 earlier groups were not assessed by this comparison.
This is not a query to the live, owner-scoped Source lifecycle store, not a
rights decision, and not an assertion that a missing revision is invalid.
A source-authorised reviewer must separately resolve current revision and
permitted operation for the complete group. No registry seeding or overrides.

Reproduce with exact research objects available locally:
`PYTHONPATH=. python tools/research/groe_li4_intake.py`.
It emits JSON only and uses no network or live stores.

## Proposed integration authority design — not yet approved to activate

Keep the external research Dot candidate-only. A future server-side
integration worker would pull a reviewed immutable candidate batch, not
receive broad access from an external Dot. Reuse CIOS's authority and
resource-binding architecture; do not introduce a separate permission/ACL
store or a human session surrogate.

Current `security_store.py` is an operational human-session authority.
`memory/twin_inventory.py` requires an authorised human owner and resource
inspect scope; `memory/integration_review.py` uses those guards. Do not pass a
machine context through the human session resolver or loosen those guards.
A machine-specific actor and resolver, if approved, must explicitly fail
human-only authorization and must never create/impersonate an owner session.

Proposed operation: bounded `integration.reconcile` (working name, no
capability granted). A separately reviewed security evolution would bind a
non-human actor to only an exact owner, workspace, resource IDs, reviewed
candidate checkpoint, purpose, expiry, and revocation. It would deny
wildcards, cross-owner/workspace access, stale or revoked grants, replayed
or changed batches, public endpoints, and all mutation/promotion rights.
Use existing scoped resource enforcement under a separate machine path,
not synthetic human cookies, an unconditional global package.inspect
grant, data copied to GitHub, or a credential in source code. No live
identity exists under this proposal.

The worker can prepare reconciliation/duplicate/conflict and source-gap
results, never silently decide canonical acceptance or certify a twin.
Keep exact lifecycle and source-operation checks independent from evidence,
model acceptance, independent review and served readback. Unresolved
identity, rights, lifecycle, conflicts or scope are explicit HOLDs. The
accepted Blueprint process retains its human approval and atomic
promotion boundary; no direct write path from a Dot or from this preparation
tool. Owner is not expected to log in for routine release operations;
this design is not a claim that machine access is already available.

## Proposed single substantive LI-4 release readiness (future)

- All six industries and eighteen research strands; stable new-wave
  replay and conflicts; prioritize by actual accepted canonical gap
  assessment once appropriate access exists, not research volume.
- Source-owned review and exact operation checks with held groups visible;
  scope mapping by canonical owner/resource rather than product route.
- Security design review and explicit owner decision on exact least-
  privilege actor/capabilities before granting real rights. Separate
  verified non-human context, revocation/expiry tests; cross-tenant,
  wildcard, stale batch, unknown scope, tampering and human-only-route
  denial tests; deny all mutations, public exposure and authority grants.
- Isolated end-to-end genuine security and Source gate tests, canonical
  read-only reconciliation tests with synthetic fixtures and no production
  private data; prove no regression to human/private routes.
- Live owner-scoped reconciliation only if authority separately exists and
  is established; otherwise explicit HOLD. Do not call a public rendering
  proof canonical integration. Release gates, exact reviewed SHA and
  anonymous regression readback remain mandatory; no micro-release for
  this offline tool. No new integration schedule or financial run,
  certification, Pipeline changes or private canonical writes.

## Source-owner review worklist (offline companion)

`source-review-requests.json` groups review requests by the exact URL and SHA-256
pair and retains their full dependent group IDs in existing review priority.
It is generated from pinned manifests, not from a guessed source category.
The 565 exact pairs become 565 revision requests, not 565 discretionary rights
approvals. Of the 564 exact pairs absent from the reference registry, seven
have a **different** current revision at the same URL; 557 have no current
revision listed at that URL. Only one exact pair is current in the reference.
Never substitute a different revision. The actual owner lifecycle is not read.

6,963 typed metric pointers from waves 25–35 were checked for exact group,
strand, manifest key, source alias and locator. 6,958 structurally link to
the group's declared dependencies; five (R32-BUK-16) have unresolved revision
keys and are retained as holds. Structural linkage is not validation of values,
scope, source rights, reporting period or canonical semantics. Group review
holds remain in full even when some individual pointers resolve. Explicitly
retain the 189 earlier-wave groups as unassessed by this comparison.

The queue separates Source-use operations (access, processing, numerical
reuse, measurement retention and source linking for the intended review)
from future seller display, export and protected expression redistribution.
Reuse established compatible factual-use categories when supported by the
existing Source owner; unknown eligibility or restrictions remain held.
The file contains requests and public candidate-source metadata, not rights
or lifecycle decisions. Even reference-current groups have unconditional
live-source, operation, exact owner binding and independent acceptance holds.
No original document content is copied. Reproduce locally:
`PYTHONPATH=. python tools/research/groe_li4_source_worklist.py`.

Wave 33 incremental review: Heathrow and NATS add 36 enterprise and 16
industry groups, 52 total. Reproduced the previous 602-group Wave 32
candidate and Source request snapshot from its exact head
`78d819ac24423f5f12a8a9d3938acc21226c634c`; verified all 602 prior group
records, Source group requests and retained original blob pins unchanged
against the new checkpoint. Previous frozen artefact SHA-256s:
intake `c095901bb044575deb062bad1f565fa8b0d01104027dc06d66159ade01e31bd5`,
Source requests `dfc1f2a07114bd9370ee549898533c710b5b01e8f0eb93ac3403eede3ba739ee`.
No version of #809 is merged, and exact reviewed candidate transport
metadata is still neither Source nor private authority.

## Waves 34–35 and engineering proof boundary

The exact frozen wave 35 checkpoint adds 51 Government groups (Defra 18,
HMRC 19, UK government 14) and 48 Energy groups (National Grid 15, SSE 20,
UK energy 13). All 654 previous group records and Source group worklist
entries reproduce unchanged from the exact wave 33 head. Prior artefact
SHA-256s: intake `555fc2043f6c68b10f44bd83e8affd23e5df67a7ae5ff36d3ad0709ef558681b`;
Source requests `036e741e22bc4e85581973a8fde4cf36f5ce2be19dac9ace1c87413c4d52a246`.
The hourly research pilot may advance after this deliberately frozen point.

The internal worker, Source-gate contract, handoff preflight and prospective
delegation plan are bounded engineering prototypes. The worker checks a
single-use exact batch ticket, existing owner and membership versions,
exact resource record digest, explicit owner ACL, lifecycle and an independent
effective Source review before reading the scoped inventory. It rechecks
authority and Source state and records only a private advisory disposition
and counts. The trusted helper extraction preserves the human authorization
entry points. The fixture schema and credentials exist only in isolated
tests; no installer, standing-delegation issuer, application endpoint,
scheduler, provider credential or runtime migration is supplied. The
Source-operation resolver deliberately returns no decisions pending an
accepted adapter to the existing Source owner.

**Activation HOLD:** No existing production machine authority or effective
Source-operation resolver proved; no live owner-scoped inventory read or
actual canonical admission. A private plan is not authority, and the
repository reference comparison is not a live Source query. Independent
architectural review of the proposed machine delegation and Source adapter,
authorised exact resource mapping, provisioning/revocation and activation
proof remain necessary. Do not deploy this as an autonomous integration
worker or approve any private admission on the strength of fixture results.
Candidate release requires R1.2 exact-head/base validation and separate
owner decision. No new integration schedule, research merge or changes to
source lifecycle, rights, financial runs, certification or Pipeline.
