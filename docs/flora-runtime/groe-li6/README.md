# LI-6 — bounded intelligence integration delivery

29 December 2026. Engineering candidate; **production activation HOLD**.
The LI-5 standing append-only lane is live at
`28984894914c89dbdaa54def3035f57546093b80` (Flora - Current). That release
does not establish actual private canonical promotion, Source permission, or
machine operator access. Rob approved the narrow end-to-end engineering
boundary, not live credentials, rights, configuration or writes.

## One sprint, one integration path

1. Existing hourly research pilot continues to publish candidate research
   in draft #809. Pin the exact commit, original Git blob and whole group
   digest; never merge #809 or infer rights from its manifest.
2. The unsigned preparation module can assemble complete new reported-in-
   millions financial groups from the pinned Wave 20/21 schema. An
   independent reviewer must establish original facts, complete group,
   canonical binding, exact semantic axes and actual novelty; candidate
   preparation itself grants nothing and does not inspect private data.
3. The trusted reviewed handoff and independent Source-use interface now
   consume signed, short-lived receipts rather than unconditional HOLD
   placeholders. Separate existing Source decisions for candidate staging
   and canonical factual retention are mandatory, including each exact
   original revision, permitted operations, audience, retained form,
   applicable category/decision revision, lawful acquisition and cumulative
   assessment. No exceptions or inferred permission. Source lifecycle
   and current exact revision checks remain with the existing owner.
4. Existing LI-5 offline machine policy provision/revoke and exact ACL
   checks remain authoritative. Existing Blueprint receive, validation,
   staging, protected promotion, evidence/observation/model and transactional
   audit/receipt owners are reused. No alternate importer or public API.
5. The bounded server runner validates a signed queue (up to ten complete
   groups per invocation), then processes priority 1 certification **gaps**
   (not certification), 2 industry breadth, 3 freshness, retaining stable
   order within priorities. Tokens and subjects are independently matched
   through the existing authority store. Replays are no-ops; incomplete,
   duplicate, unsupported or disputed groups hold. Source/authority changes
   during admission compensate the entire canonical transaction.
6. A successful actual live first admission and replay, non-target invariance
   and private audit/readback must precede any separate cadence approval.
   Do not enable a schedule as part of code release.

## Transport contract for an authorised private operator

The transport is an **interface**, not a deployed issuing service. The existing
independent review and Source authorities must actually establish decisions
and issue the receipts. No signer, trust roots, production secrets or actual
rights decision are delivered in this PR. It is not sufficient to make up a
decision reference, generate keys in a research job, or infer an owner from
ChatGPT sign-in, GitHub ownership, or public enterprise identifiers.

- Use a private operator-owned directory (0700), separate from the repository
  and the canonical data root, configured via `FLORA_LI6_OPERATOR_INBOX`.
  A different private directory `FLORA_LI6_CREDENTIAL_DIR` carries only the
  existing operation-specific credential files from the LI-5 operator.
  Never put them in GitHub, research manifests, a public URL or logs.
- Independently pinned 32-byte Ed25519 public keys `review.pub` and
  `source.pub` have distinct SHA-256 pins in
  `FLORA_LI6_REVIEW_KEY_SHA256` and `FLORA_LI6_SOURCE_KEY_SHA256`.
  All files must be regular, non-symlink, owner-only and bounded.
  Envelope: JSON object containing only `payload` and base64 `signature`;
  sign the UTF-8 sorted-key compact JSON of the payload with no NaN.
  Every payload has exact schema, issuer role, kind, issued/expires UTC
  timestamps; no future issue date or validity above 24 hours.
- Names bind checkpoint, whole-group ID and SHA-256 of canonical JSON scope
  (owner, workspace, enterprise). `review-<binding>.json` binds the exact
  approved #809 Git object/group, archive hash, scope, policy, dependencies
  and evidence fingerprints; `archive-<sha256>.zip` contains the exact
  bounded paired financial candidate archive. The review signer attests
  whole-group completeness; the compiler cannot self-attest it.
- `source-staging-<binding>.json` and `source-canonical-<binding>.json`
  independently bind the same complete archive, dependencies and claims
  with the specific effective Source operation and per-revision decisions.
  The Source owner, not the research Dot, must decide and issue these
  based on actual current lawful permission. They do not create a shadow
  rights registry. Receipt deletion/replacement/expiry blocks admission;
  Source owner must promptly withdraw stale decisions, and the runtime
  also independently checks exact owned revision lifecycle.
- `queue.json`, signed by the review authority, lists exact checkpoints,
  group IDs, scopes, policies and priorities; maximum ten. The separate
  credential file `<policy_id>.json` has only policy_id and credential.
  All schema details are defined in
  `cios/applications/flora/integration_delivery.py`; isolated signed fixture
  contract in `tests/test_groe_li6_delivery.py`.
- An authorised existing private operator may execute
  `python -m cios.applications.flora.integration_delivery` only after
  separately approved activation. It prints aggregate results without
  token or private subject disclosure. Without independently provisioned
  inputs it returns HOLD. No scheduler, HTTP endpoint or external network
  call inside the canonical transaction is introduced.

## Real public candidate assessment (no owner-scoped promotion)

Research checkpoint `71826956570d62ba979adc574ade2cb13b968aad`.
All 40 groups were classified without slicing out convenient atoms.
This is a structural check against public pinned candidate metadata,
not independent original-report, rights, lifecycle or live novelty proof.

| Twin | Groups | Structurally preparable | Held |
|---|---:|---:|---:|
| Lloyds | 23 | 3 | 20 |
| easyJet | 17 | 0 | 17 |

Lloyds groups D20-LBG-02 (9 claims), D20-LBG-03 (12), D20-LBG-04 (12)
each have two exact original revisions and require full independent review.
D20-LBG-02 deterministically builds and passes existing Blueprint typed
packet validation using only a synthetic authorised scope in isolation.
The previously calibrated easyJet D21-EZJ-02 group contains 18 metrics:
6 candidate-new and 12 retained; it also has a source dependency not
covered by the typed atoms. It holds as a whole. Request independently
reviewed, complete new easyJet groups rather than artificially splitting
this existing group. Later research-pointer schema, other fact types and
industries are not universal imports in this release.

## Acceptance and outstanding live proof

The signed end-to-end path is exercised against real isolated existing
authority, staging and canonical services for both calibration enterprises.
Synthetic keys, Source decisions, approved axes and owner identities never
constitute production authorisation. Tests cover exact append, replay,
signature failures, separate staging/canonical permission, revocation,
complete-group and subject binding, fail-closed queue, and protected rollback.

Actual production prerequisites remain unresolved: existing Source-owner
decisions for both operations (see the LI-5 activation worklist), current
owned exact source lifecycle, independently verified real owner/workspace/
twin/axes, private operator path, effective reviewer/Source key enrollment,
machine-policy activation and a fully eligible easyJet group. No approved
public path here can resolve these private prerequisites. A signed synthetic
fixture cannot bootstrap them. Do not seed sources, grant identity/rights,
alter existing access/configuration, or call a live proof successful.
The hourly research pilot stays unchanged; no Pipeline, certification,
financial runs or canonical production mutations are performed.

The exact LI-5 historical protected-owner comparator now also recognises
only the exact LI-6 automatic resolver and handoff successor plus exact
delivery module. Historical cuts, prior exact hashes, unchanged canonical
promotion, planning, lifecycle and comparator scope remain. Mixed or
unreviewed byte changes fail. Existing R1 gates and fresh hosted checks
are mandatory before merge/deploy; code approval is not activation approval.

## Native owner activation and machine submission (LI-6 extension)

Owner-requested bounded extension: Profile → Intelligence Integration opens
`/mundara/integration-control` for an existing verified owner only. A managed
owner's recent authentication, CSRF, exact existing resource grant and
displayed proposal digest are mandatory for activation. The proposal shows
the enterprise, measurement axes, exact Source decision revision prefixes,
expiry and atom cap. A pending signed proposal alone confers no promotion
authority. The owner can pause, resume or revoke; recurring mode becomes
available only after first append and exact no-change replay. Cadence is a
minimum per-policy delivery interval, not a scheduler. The console reports
aggregate outcomes and never exposes machine credentials.

`POST /operations/integration/deliver` is the only new machine route, with
one bounded JSON body and one complete group, no browser credentials or
ambient session, and independent pinned Ed25519 review and Source signatures.
An independently reviewed finite standing-policy offer can be submitted
within the same packet; future submissions need exact active policy and
owner/twin/axis binding plus independently current staging and canonical
Source decisions. A request-local private temporary inbox reuses existing
handoff and Source validation. The canonical promotion owner, existing
approval path and protected Blueprint promotion/planning/lifecycle are
unchanged. No generic command execution, public private-data read, new ACL,
Source registry writes or credential export. The transport refuses mixed,
unapproved or expired inputs and returns aggregate outcomes only. Existing
browser routes still use their original gates. The compatibility verifier
accepts only the exact new route and transport byte cuts; earlier pins remain
unchanged.

Production must independently establish the two issuer identities and trust
pins, real current Source approval, exact target identity and existing
rights, and complete eligible groups. No signing keys are created for live
use by this extension, no production activation is performed, and no
research/integration automation schedule is changed. An independent trusted
submitter must deliver actual batches. Cross-group priority belongs to the
upstream reviewed queue; native requests accept one signed group, not an
arbitrary unreviewed queue. Local tests use synthetic isolated authorities
for Lloyds and easyJet, not production admission or Source-rights evidence.
