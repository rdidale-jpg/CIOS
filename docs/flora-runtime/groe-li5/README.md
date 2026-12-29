# Groe LI-5 — standing factual admission

**Owner design decision, 29 December 2026:** automatically admit new, verified,
non-conflicting factual Evidence and Observations into explicitly authorised
Twins under a narrow standing policy. Everything else remains an exception
for review. No blanket approval to overwrite, reconcile contradictions,
certify, change Source rights, run Financial or edit Pipeline. No live
grant or live canonical promotion is established by this decision.

Baseline: LI-4 deployed main `63edd9e9efbd774aec7d80e8d0930b3ee3d41e89`.
Research #809 remains a separate draft; the hourly Mundara Research Pilot
remains unchanged. The LI-4 wave-35 snapshot had 753 research candidate
groups, 565 exact document revisions, and no fully reference-current group.
Those are candidate counts, not accepted Evidence counts or live Source
state.

## Candidate engine and boundaries

[ADR-012](../../../architecture/decisions/ADR-012-Governed-Blueprint-Package-Import-and-Canonical-Acceptance-Boundary.md)
allows explicit, transactional promotion attributable to a governed automated
policy. LI-5 extends the existing Blueprint planner, review, approval and
promotion owners; no new canonical importer. The private internal function
`run_standing_admission` takes only an opaque machine credential and an already
staged immutable Blueprint import identifier.

1. Resolve an existing exact non-human policy in the same protected authority
   store. Check active owner and membership versions, owning ACL digest,
   enterprise and workspace, operation, term and exact permitted metric axes.
   Never infer an identity from a public route or ChatGPT account. Human
   session tokens and human roles do not become machine privileges.
2. Validate a single complete, bounded group of paired, typed, actual
   financial Evidence and Observations; validate their atomic claims,
   numerical scale, reporting period, stable IDs, exact scope, immutable
   archive and group/revision lineage. Other record and truth classes hold.
3. Require the existing strict owned Source lifecycle for each dependency,
   and an independent effective Source-owner decision covering that exact
   batch, claim fingerprints, complete group, purpose and canonical factual
   retention. Current lifecycle alone is not use authority. Recheck both
   before and after the writes. There is no release-snapshot fallback.
4. Only then compare the actual scoped canonical stores and model. Missing,
   unbound or ambiguous inventory holds; any existing identifier, semantic
   match, same metric and period with different scope, or existing target
   attribute holds. No update, mapping, contradiction or supersession.
5. Record attributable decisions and a fingerprint-bound plan approval in
   the existing Blueprint ledger. The policy executor accepts only its
   active verified context; the human executor rejects policy approvals.
   Use the existing shared compensated promotion and model projection.
6. In the same protected authority-store transaction and recoverable data
   journal, require the expected mutations and projections, preserve all
   old model attributes and current whole-Twin release, then commit the
   exact execution receipt and private audit. Exact replay under the active
   policy is a no-op. Source withdrawal, authority drift or an audit/receipt
   failure must roll back the entire increment. Candidate exceptions remain
   staged for the existing human review; no wider queue or scheduler added.

Prototype bounds are 20 atoms per group, 256 KiB per hashed packet, maximum
30-day standing term, and explicit axes consisting of reporting scope,
metric identity, accounting basis, measurement state and currency. These
are conservative engineering defaults for calibration, not commercial
certification thresholds. The first lane intentionally recognises the
existing reported-in-millions financial claim shape; other factual schemas
will need their own reviewed validation before admission. A complete group
is independently resolved by Source; one self-reported Dot group hash is
not proof of completeness.

## Activation: HOLD, not production autonomy

This candidate is inert on the current live authority store. The test-only
schema defines a prospective operation-specific policy and receipt, but
there is no runtime migration, live policy grant, machine credential
provisioning or public API. The independent Source adapter returns no
decision until existing Source authority can actually resolve
`canonical_factual_retention`. The ordinary factual-use method currently
covers attributed analytical working views, not private canonical retention.
A package, the owner standing policy, ordinary public facts, a public
presentation, an LI-4 advisory result, or the Dot's self-declared scope
cannot confer that operation.

Before activation, complete these together (not separate releases for each):

- Resolve the existing Source owner's effective canonical-use decision
  contract, including independent validation of exact complete claim groups,
  current revisions, source-specific operations and expiry. Do not create a
  shadow Source-rights registry, extend rights implicitly, seed lifecycle,
  or relax any current gate. Where permission cannot be established, hold.
- Review and implement an exact offline, transactional machine-policy
  migration/provision/revoke operation on the existing authority store.
  Resolve the actual owner, workspace and private twin IDs independently;
  bind the policy to those exact IDs and existing ACL/version, exact axes,
  maximum batch size, explicit validity and approver/operator receipt.
  Issue a separate opaque single-purpose credential through the existing
  private operator/secret delivery channel, store only its hash, never
  reuse the owner's sign-in or allow a wildcard. No runtime self-provisioning.
  Validate migration and revocation against an isolated production-shaped
  copy before any separately approved operational activation.
- Connect LI-4's verified immutable candidate handoff to the existing
  Blueprint receive/validate/stage boundary. No unattended invocation until
  this handoff establishes the correct immutable package and independently
  owned Source decision. The existing research cadence stays as-is.
- Demonstrate witnessed owner-scoped live admissions for Lloyds and easyJet
  with exact before/after receipts, non-target invariance, replays, revocation
  and exception handling. Only then can a bounded integration schedule be
  considered. No assertion of live canonical promotion or certification
  until this is proven. Scale by certification gaps, then industry breadth,
  then freshness.

## Isolated evidence and release

The LI-5 test suite uses real isolated SecurityStore authority, ACLs, staging,
canonical repositories, model projection and recovery journal. The machine
policy/receipt schema and independent Source-owner approvals are synthetic
test fixtures only. Lloyds/easyJet examples run against synthetic ownership,
not actual private twins. The tests cover exact creation, repeated standing
admission, replay, wrong authority, absent Source canonical-use permission,
withdrawn Source, conflicts, preservation of existing records/release,
human/machine separation and audit/source failure rollback.

The candidate must pass the existing R1 release controls and full hosted
regression suite before any merge/release. Adding the tests to the existing
commercial workflow does not authorise activation. Do not modify the
research PR, deployed configuration, Source registry/lifecycle, existing
ACLs, private canonical data or baseline expectations.

## 29 December — exact owner evolution and activation engineering

The first hosted candidate `1472a2d4a04693bbdd53d68cb31bdc9383781759`
was blocked by the BIE-2/3 and FIG-1 historical protected-owner contract; R1 correctly
refused. Rob specifically approved the exact bounded Blueprint owner
evolution in that reviewed head, only for fresh testing, not actual Source
rights, identity grants or live release. The original historical manifests,
predecessors and failure/skip comparators remain unchanged. The new exact
compatibility verifier checks the original promotion owner, the reviewed
successor and all three exact companion hashes. Its structural check
reassembles the original human execution sequence, preserving the previous
transaction and all other statements. An unknown predecessor, successor or
companion is rejected. The failed hosted receipt is not reusable.

The subsequent candidate also contains two distinct offline/private
activation components, not live operations:

- `integration_policy_operator`: exact prospective plan against existing
  owner/principal/membership/ACL, expected root and quiesced operational
  attestation; explicit schema migration and grant apply only after the
  independent operator decision and exact plan digest; one-time private
  credential delivery, hash-only authority record, audit and exact
  revocation. No automatic migration or human-role creation. Tests apply
  to isolated temporary stores only. Do not execute on the production
  store without separate activation authority and approved mechanism.
- `blueprint_import.integration_handoff`: internal machine-stage operation
  uses an independently resolved exact immutable reviewed candidate group
  and Source staging-use decision, then calls the existing Blueprint registry
  and validator (no human impersonation). Exact group, claims, revision,
  archive, owner and staging authority are rechecked, with rollback, then
  the separate canonical gate runs. An eligible staged candidate that holds
  at the canonical gate remains available for existing exception review.
  Replay is no-change. No external archive, identity or approval payload is
  trusted. The actual transport/Source adapter has not been connected and
  returns no decision.

The earlier descriptions of test-only schema and manual staging describe
the first candidate, not these newly tested offline/private components.
The two independent live adapters, actual Source decisions, reviewed
target identities, operational provisioning and owner-scoped live proof
remain HOLD. No new schedule is commissioned. See [activation worklist](activation-worklist.md).

### Economics historical directory compatibility

Hosted candidate `129c57686c1f5466515878219e09605cde5ddb7e`:
Economics A1 run 52571941482, economics-living job 162670857024,
878 passed and four historical protected-directory assertions failed.
The BIE/FIG single-owner checks and strict security (388) passed, but R1
run 52571941222 correctly refused the release. No baseline or failure
allowance has changed.

Following Rob's instruction to resolve those failures, the three existing
directory assertions now retain their original historical cuts and complete
protected path sets. They accept unchanged scope or the exact five-file
Blueprint successor already present in that hosted candidate: the three
existing owners (exact previous and successor hashes), the new independent
executor and immutable handoff (exact added hashes). The promotion structural
human-path proof still runs. Any other protected edit, partial successor,
unreviewed bytes, tracked mode/type change or untracked protected file fails.
Gold reconciliation continues to call the same Gold v2 assertion.
No runtime file is changed in this compatibility repair; the historical
research, visual owner, architecture decisions and CI comparators remain
protected. Fresh complete hosted validation is required.
