# LI-4 integration identity — proposed owner decision, not authority

**Recommended:** prepare a dedicated, non-human, server-side reconciliation
operation. Authorise code development and isolated testing without thereby
authorising any deployed principal or actual owner-resource access. A live
grant remains a separate exact-scope decision. This document neither changes
the authority store nor instructs anyone to create a real credential.

## Existing security boundary and required architectural change

At LI-3 deployed commit `c923c66a189fbdb10fa7086c517afc3c17339210`:

- `security_store.SecurityStore.resolve` produces human Context only from an
  opaque server-resolved session. The store is private, audited and revocable.
- `security.require_verified_human` assumes the human-only resolver;
  `access.require_capability` also checks verified-human, active membership
  and existing capabilities. Do not send a non-human context down that path.
- `access.require_resource_scope` intersects required capability, membership
  and persisted resource scope/ACL. `memory.twin_inventory._record` adds
  exact owner/workspace binding. Public route slugs are not ACLs.
- `memory.integration_review.review_batch` first calls owner-restricted
  inventory, separately rechecks reconciliation and lifecycle, and returns
  advisory comparison dispositions, not acceptance.

The next candidate implementation should use the **same authority store**
and a separate, private, explicitly non-human resolver. Security review
must specify the migration and revocation design before implementation;
no separate shadow authorisation database, default permission, human role,
session cookie, Supabase user impersonation or public API. No schema auto-
migration or creation of a principal at runtime. No grant in a source
checkout. No deployment configuration change as a substitute.

## Proposed exact operation and grant envelope

Working name `integration.reconcile`, with no implicit capabilities. For a
future owner-approved grant the persisted authority **must** bind:

- One dedicated actor; exact resource and owning workspace loaded from
  authoritative records. Grant only the reviewed resource IDs; no wildcard,
  workspace-all scope, route inference or tenant-wide enumeration.
- One reviewed immutable batch: exact candidate head, full digest over
  the complete input including scope binding and all group references.
  The server independently resolves these values. A caller's strings or
  caller-supplied digest are never authority.
- Purpose: read-only comparison for certification-gap triage, exact
  source/revision eligibility review and candidate reconciliation only.
- Explicit validity interval, current grant version, revocation, and
  independent audit events bound to the principal, operation, scope,
  batch digest and result disposition. No secrets, private claim content
  or raw private fingerprints in general logs, GitHub or public routes.
- No mutation, promote, approve, grant, amend Source lifecycle, launch
  Financial, certify, edit Pipeline, export or unrelated inspect. Keep
  existing human-only routes/decorators and write boundary unchanged.

Use a bounded closure under the existing authority transaction to load
persisted scope, check grant, complete read-only reconciliation and recheck
before returning results. Reuse the existing filtered Evidence/Observation/
Model extraction and typed comparison, with a separately reviewed internal
scope-loading entry point, not a bypass around `_record`. Untrusted headers,
serialized actor/context objects, fixture credentials and guessed ACLs
never establish authority. Any missing authority store, invalid schema or
ambiguous mapping fails closed; deny without revealing whether a target
exists. Strict owned lifecycle and source operation checks remain independent.
No change to existing human owner flows except a separately reviewed
defensive check if needed to enforce the human-only invariant.

## Proof and release sequence

1. Prepare the exact code delta and migration/recovery design against accepted
   architecture and release doctrine, including adjudication of where the
   machine grant intersects the existing resource ACL. Use isolated stores
   and synthetic records only. No actual private inventory required.
2. Produce independent adversarial checks: malformed/forged actor, unknown
   batch, change under stable batch ID, unlisted resources, cross-owner and
   cross-workspace attempts, wildcard, expiry/revocation before and during
   read, wrong operation, direct method calls, human-cookie paths, failed
   transaction, withdrawn/different/ambiguous sources, no private leakage.
3. Demonstrate exact scoped reconciliation and source-review disposition
   handling on Lloyds and easyJet synthetic fixtures, ensuring every
   group remains held if one dependency or required semantic binding is
   unresolved. Demonstrate heterogeneous fields for all six industries:
   do not invent a canonical financial metric from a narrative group.
4. Require the whole native regression suite and existing release checks.
   Exact live scope grant and activation are **separate** from code release
   and require an owner-reviewed authoritative target mapping and one-time
   operator-controlled provisioning through an established supported
   mechanism. If unavailable, remain inactive and report HOLD; no routine
   owner login, browser session reuse, invented mapping or privileged
   deployment shortcut. Do not access a live private inventory before that
   grant exists and is verified.
5. Keep canonical promotion independent: existing Blueprint review and
   explicitly approved promotion, with revalidation of Source, scope,
   conflict and completeness. No unattended promotion in LI-4 merely
   because the reconciliation actor exists. Only after accepted admission
   can actual certification coverage or served projections be tested.

This decision covers the proposed isolation model, not final implementation
approval, operational provisioning or change to the user's rights.

## 29 December: existing ChatGPT delegation channel investigation

Owner direction: a ChatGPT Dot commissioned from Rob's account should act
under his delegated authority. Avoid recurring sign-ins. Do not mistake
authorization to submit research for authorization to read private Groe
records or promote them.

Read-only connector observations on 29 December 2026:

- Existing hourly Mundara Research Pilot remains active and last completed
  at 13:20 UK time. No automation change; task visibility confirms an
  existing research workflow, not a Groe-verifiable delegated credential.
- Connected GitHub login: `rdidale-jpg`. Repository `rdidale-jpg/CIOS`
  ID `1283098632`; current connector reports administrator/push/pull
  permissions. Repository is **public**. No private canonical information
  or fingerprints can be written to it, even in a draft PR.
- Existing research-only handoff PR #809 is open, draft, unmerged, same-repo
  head, PR author `rdidale-jpg`; observed head
  `60df31fb8b36657e20a1d8a93d355c450b136e46`. This is newer than the
  reviewed LI-4 offline checkpoint
  `78d819ac24423f5f12a8a9d3938acc21226c634c`; **hold that new head for
  incremental exact review**, not merge or silently substitute it.
  Authenticating the GitHub account and seeing PR author metadata does not
  distinguish a specific scheduled Dot from other account activity.
- No Groe/Mundara/CIOS product connector found in the available tools or
  directory search; the similarly named FLORA creative-workflow plugin is
  unrelated. Current Groe auth code has human-local and provider-verified
  Supabase session paths, not a ChatGPT delegation verifier. Existing
  Render control-plane access from releases is not Groe application identity.

**Recommended topology:** do not send a ChatGPT account ID or automation ID
as a credential; do not share a human cookie, password, Render credential,
or general owner token. Use the existing authenticated GitHub connection
as the **candidate transport**, with exact repository, draft PR, immutable
checkpoint and blob validation. Since the repository is public, candidate
transport contains only already permitted public-source research and
non-private metadata. This is a transport/provenance check, not proof of
which Dot created a commit, Source authority or private resource access.

The external Dot submits candidate research only. A separately reviewed
and one-time owner-authorised internal Groe worker would pull the reviewed
batch through a bounded read-only mechanism and perform owner-scoped
reconciliation using the existing authority store. Any private results
stay in Groe; a Dot may receive only permitted non-private status.
The existing protected human approval boundary remains responsible for
promotion. Reuse existing secure deployment and identity operation
channels only if their specific provisioning authority is established;
otherwise report HOLD without requiring routine login or improvising one.
If a supported first-party scoped delegation mechanism for ChatGPT and
Groe is identified later, evaluate it against the same exact scope and
revocation criteria rather than building another user identity system.

The local `groe_li4_handoff.py` is a metadata preflight and deliberately
returns no private access or promotion decision even for an exact match.
Production must get metadata through an authenticated channel, retain source
pins, validate the immutable content and apply independent gates. This
prototype accepts a metadata snapshot for offline testing only—it is not
a trusted resolver. No new worker, identity, ACL, service setting, secret,
external API or schedule has been created.

## Isolated worker implementation candidate

Local code now includes a non-routed `memory.integration_worker` prototype.
It is **not deployable/activatable yet**. No migration or grant creation is
part of the application. The proof creates the proposed grant table solely
inside isolated test stores; existing stores without the table reject calls.
A future security-reviewed operator migration and grant path are still
required; the test DDL and fixture insertion are not operational instructions.

The prototype reads the same private SQLite authority store and serialises the
review under its existing authority transaction. It validates an opaque
random credential against a hashed, single-use exact batch ticket, separate
from the human session namespace. It intersects persisted exact scope,
membership and principal versions, owner role, explicit owner ACL, expiry
and current grant state. The ticket binds the full canonical serialisation
of the batch (checkpoint, resource, group, row digest, dependencies, typed
claims). Repeat use, changed content, wildcard/cross-tenant or different
operation are denied. Tickets are an internal security unit, not a proposal
to request discretionary owner approval for every batch: a reviewed standing
delegation plus independent pinned batch selection would eventually need to
issue them under a supported operator procedure. No such issuer exists yet.

The two existing human read functions still use their original human
decorators and exact owner resolver. Existing filtered inventory loading and
typed comparison were factored into internal helpers shared by human and
machine proof. These trusted in-process helpers are not independent access
guards or public API surfaces, and must not be exposed directly. Independent
review should explicitly assess that refactor and the proposed migration.
The machine entry point checks the grant before calling either helper and
rechecks before returning a private advisory receipt. It consumes its
single-use ticket and records a minimal authority audit only within the
isolated proof. No Evidence, Observation, Model, Source or ACL mutation.

Calibration uses actual pinned LI-1 public claim inputs for Lloyds/easyJet,
mapped into **synthetic** owner/workspace records, with fixture-only Source
lifecycle state. No live inventory examined. Whole-group lifecycle,
typed lineage and scope checks occur before inventory loading; one missing
or ill-formed dependency/claim holds the complete group. Changed Source
state suppresses private comparison counts. Only exact typed claims get
compared, using the existing comparator. Unknown narratives and missing
canonical semantics remain held. All result envelopes are private advisory
and explicitly prohibit admission/certification. An exact comparison is
**not an approved Source operation**.

Before any real worker access, the security/Source architecture must
approve the exact migration, standing delegation, ticket issuance,
revocation/operator recovery, and verified Source-operation resolution
(including whether processing/reconciliation is permitted for the full
group). The prototype deliberately supplies no Source-operation resolver,
no GitHub-fetch job, no canonical-id adapter, no schedule and no route.
The calibration is therefore not proof of live private or canonical
integration; no activation/deployment is justified by local success alone.

### Updated mandatory Source-operation check before private inventory

Current runtime Source-use series contracts are explicitly offline
*proposals*, not authoritative operation decisions. A current document in
the owner's lifecycle store does not itself establish lawful/approved use.
The worker has now been hardened so **no private inventory comparison is
permitted until every exact group dependency has a resolved owner-review
Source-use decision**, even when all lifecycle revisions are current.

The local candidate `memory.integration_source_gate` defines only the
effective decision shape to consume from an approved existing Source owner
adapter: exact original URL/SHA and immutable batch digest, actual existing
category with versioned decision revision, requested operations, purpose,
audience, minimal retained form, expiry and exceptions. It does not create
a registry, grant, approval workflow, category or legal conclusion. It
requires all dependencies to resolve uniquely to a current appropriate
decision with no outstanding exceptions and rechecks after comparison.
A caller-supplied decision/Boolean is never accepted. The internal resolver
currently returns no decisions: this is an explicit **HOLD**, not an
implementation of actual Source owner authority. Isolated calibration
tests use independently constructed synthetic effective decisions solely
to test the positive and negative path. Live data remains untouched.

Recommended next production prerequisites, grouped as one substantive
decision rather than routine logins/approvals:

1. Existing Source owner accepts and establishes a machine-readable
   effective-operation interface for compatible factual-use categories and
   exceptions under existing ownership, with exact revision and purpose.
   No new per-fact discretionary permission or new rights registry. Retain
   the existing material Lloyds contractual/use restrictions until resolved;
   no blanket inference from source URL or a positive public presentation.
2. Existing offline security operator process independently verifies the
   exact canonical Lloyds/easyJet owner, membership and ACL resource IDs
   and establishes one standing private reconciliation-only delegation
   scoped to those verified IDs. Reuse the existing plan/review/exact
   confirmation/receipt doctrine; a separate actual machine schema and
   rotation/revocation/rollback review is mandatory. Do not add a human
   role, create an owner impersonation session or assume that GitHub owner
   login is the Groe owner. A reviewed internal planner would issue
   single-use exact immutable tickets within that delegation; never ask
   the owner to approve each compatible batch. No live standing delegation
   or ticket issuer has been implemented or provisioned.
3. Independently prove Source operation + exact owner binding + full
   native journey. Do not authorise canonical promotion, certification,
   Source writes, private exports or unattended deployment by that ticket.

Wave 33 exact research head `60df31fb8b36657e20a1d8a93d355c450b136e46`
has now passed offline incremental provenance comparison with the earlier
602-group snapshot; the held-new-head metadata issue has been resolved for
candidate preparation only. No new canonical or Source decision follows.
The 654-group queue is still candidate-only.

The read-only reconciliation worker requests only **processing and numerical
reuse** of already-retained eligible factual measurements and provenance.
It performs no new source access, new retention, source-link rendering,
publication or export. Existing Source-owner eligibility must establish
the original acquisition/retained form compatibility; other operations
remain separately assessed for later stages. Do not hold an otherwise
eligible review solely because an unrelated future operation is unresolved.

### Prospective standing delegation plan (isolated prototype)

`tools/research/groe_li4_delegation_plan.py` prepares a **private plan only**
against the existing authority store, matching the exact-plan-and-recheck
concept in the existing offline operator doctrine. The owner and operator
references are prospective review pointers, not verified approvals. The plan
can enumerate both Lloyds and easyJet's individually verified canonical
resource IDs in one standing read-only delegation; no per-batch user login
or discretionary approval is proposed. It records the current authority
generation, owner/member versions and private resource-record digests, and
checks explicit owner ACL, exact workspace and membership. It rejects
wildcards, aliases/canvas routes, unlisted resources and promotion operations.
A changed ACL or membership invalidates the plan. The proposal expiry is
bounded (test default 30 days; future actual expiry is owner/operator
decision, not activated). Private plan contents must remain inside the
authorised operator boundary and must never be written to public GitHub.

There is intentionally no apply/install/credential-mint path. The prototype
has only been exercised with two synthetic resources. It creates no machine
grant or actual ticket and cannot turn caller-provided approval references
into authority. The effective Source-owner resolution and authorised standing
delegation provisioning remain prerequisites before any live use.

### Frozen wave 35 and engineering boundary

On 29 December the candidate checkpoint was advanced through wave 35,
`f66d6e9d4d3c91e4a965e8983015ee7e0ab0655a`, with 753 candidate groups
and 565 exact Source revision requests. All 654 previous wave 33 group
records and Source requests by group reproduce unchanged. These supersede
the earlier checkpoint counts above, without adding any actual authority.
The synthetic ticket additionally binds the exact persisted resource-record
digest, and is consumed with its private audit receipt in the existing
authority transaction. The plan and ticket implementation remain isolated
proofs of a proposed contract; no production standing grant, issuer,
migration or effective Source-owner resolver has been authorised or
implemented. No live use until those mechanisms and their independent
review are established. No fixture credentials, private fingerprints or
live private information appear in this repository.
