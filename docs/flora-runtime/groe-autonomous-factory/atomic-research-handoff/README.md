# Atomic new research handoff — commissioning candidate

## Why this matters

Current live release is PR #850, main `f444defb0bfdf2f47245342ea8f60cf764bcccb2`.
The independently audited research checkpoint
`79d1f4e08a9f2d0296302b14258137a592a7b8ac` contains 2,511 groups routed
for independent review. **All 2,511 are nonclosed/legacy groups** against
the immutable reviewer's exact row keys, not merely missing numerical
bindings. See the full six-sector census in
`actual-checkpoint-shape-census.json`; this is a structural classification,
not a verdict on the value of the research. The prior source-first batch
(append-only evidence commit `18359d0ab822acde2be91b5dc2efb69f0e550875`)
reconciled 45 individual source cells across the six industries but did not
establish complete legacy coverage, Source permission or canonical scope.

The solution is to make **new** research handoffs machine-verifiable at the
point they are authored, while maintaining the intelligence needed to build
beautiful, comprehensible enterprise and industry twins. Do not retrofit
existing rich rows by silently removing their content. Preserve those exact
group digests and independently review all material meaning and caveats.

## One research mission, two linked layers

1. **Reported factual candidates** — closed-schema groups, coherent public
   subject, reporting scope, period, basis and one exact original revision.
   Each metric has its precise canonical unit and reported value. Group
   completeness and source dependency are preserved. Qualitative relationships,
   uncertain measures, targets, forecasts, contradictions and contextual
   comparisons do not become ordinary actual numbers.
2. **Contextual and analytical research** — linked requirement IDs and group
   IDs, qualitative facts requiring another governed route, original analysis,
   explicit uncertainty, recommendations, proposed explanation/visuals, industry
   aggregation and exception records. This is valuable research, not
   automatically an admitted Observation, accepted model, rendered graphic or
   certificate. Separate model and presentation QA remains a real obligation.

Use the existing research strategy: gap closure against planned requirements
for incomplete twins; once a current certificate is independently established,
change-led reviews and reporting events, possibly monthly or quarterly. A
same-period correction or contradiction is `revalidation_candidate`, which the
existing inventory routes to refresh review. Never disguise it as a new append.
New reporting periods may be `new_candidate` but canonical novelty remains a
separate independent check. Industry synthesis and native QA must still be
assessed separately. No research item count is a certification denominator.

## Exact authoring contract

For a new research run only, retain the existing research branch run naming
and complete atomic commit convention. The observations artifact must end
`-observations.json` and the matching exact source manifest
`-source-manifest.json`. Put rich context in a separate file ending
`-context.json`, not in another observations list. Preserve the existing
run register and all earlier artifacts; the existing living-feed reader
does not treat context files as admission rows. Continue delivering the
existing full research provenance manifest (publisher, document title/date,
retrieval date, reporting scope, source status, exact locator, rights/lifecycle
assessment and limitations), before/after evidence matrices, industry and
enterprise obligations, executive handover and prior links. The minimal
three-field machine index below is a separate index, not a replacement
for those artifacts. Use distinct per-mission observation, context, and
atomic-index-source-manifest filenames under the same run/sector, with
unique group IDs and source aliases across that entire run commit. The
original full source manifest may retain its existing schema and filename;
the exact alias-to-revision pair must agree with the machine index. Never
reduce evidence/provenance to only a URL and hash. The authoring tool
operates on local proposed files before the research producer publishes
its complete run. It has no GitHub, signing, network, service or storage writer.

Example: **synthetic test example, not live intelligence, policy, identity
binding, Source permission or research branch entry.**

`mission.json` (local planning input, no owner or certification grant):

```json
{
  "schema": "groe-atomic-research-handoff-v1",
  "mission_id": "example-banking-gap",
  "sector": "banking",
  "enterprise": "Example plc",
  "mode": "gap_closure",
  "requirement_ids": ["economics", "workforce", "operating-model"]
}
```

`2026-12-31-run-999-banking-example-observations.json`:

```json
{
  "records": [
    {
      "id": "example-banking-999-f01",
      "enterprise": "Example plc",
      "classification": "reported fact",
      "novelty": "new_candidate",
      "metrics": [
        {
          "metric": "revenue",
          "scope": "Example Group",
          "period": "2025-01-01/2025-12-31",
          "basis": "statutory",
          "unit": "GBP million",
          "value": "12.125"
        },
        {
          "metric": "employees",
          "scope": "Example Group",
          "period": "2025-01-01/2025-12-31",
          "basis": "reported period average",
          "unit": "people",
          "value": "12"
        }
      ],
      "source_refs": [
        {"source_id": "example-s01", "location": "Page 12, published financial and workforce table"}
      ]
    }
  ]
}
```

Only new originally captured groups use this structure. Do not transform a
legacy record or change its digest, split a multi-claim legacy observation,
drop a qualification, generate an artificial new identity to defeat novelty,
or treat an unsupported contextual amount as an actual. For new groups,
distinct reported scopes or periods belong to distinct coherently sourced
groups; related analytical conclusions link them in the rich layer. The
metrics use exact decimal strings; GBP, USD and EUR monetary amounts use
million units. Source-scale conversions and accounting signs are independently
verified against the source; the researcher does not provide a review rule.
Structured predicates use the existing finite vocabulary and exact denominator
or stated regulatory basis where required. Unknown or unsupported statements
remain in context for independent review.

`2026-12-31-run-999-banking-example-atomic-index-source-manifest.json`
(machine index; the full detailed research Source provenance manifest and
executive handover are separate retained outputs):

```json
{
  "sources": [
    {
      "source_id": "example-s01",
      "url": "https://example.com/illustration.pdf",
      "sha256": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
    }
  ]
}
```

`2026-12-31-run-999-banking-example-context.json`:

```json
{
  "schema": "groe-atomic-research-handoff-v1",
  "mission_id": "example-banking-gap",
  "group_links": [
    {
      "group_id": "example-banking-999-f01",
      "requirement_ids": ["economics", "workforce"]
    }
  ],
  "context_items": [
    {
      "id": "example-banking-999-a01",
      "kind": "analysis",
      "group_ids": ["example-banking-999-f01"],
      "requirement_ids": ["operating-model"],
      "source_refs": [],
      "text": "Example analysis; needs independent model review before presentation."
    }
  ]
}
```

A research run may produce only contextual items; absence of a qualifying
actual fact is not failure or permission to invent one. The contextual
record may carry independent source refs. The group links explicitly identify
research objectives addressed by candidates, not accepted gap closure.

Lint using the local files:

```sh
python -m tools.research.groe_atomic_research_handoff \
  --mission mission.json \
  --observations 2026-12-31-run-999-banking-example-observations.json \
  --source-manifest 2026-12-31-run-999-banking-example-atomic-index-source-manifest.json \
  --context 2026-12-31-run-999-banking-example-context.json \
  --today 2026-12-31
```

It must return shape-valid/not-reviewed before an author proposes a new run.
On HOLD retain all research and fix the draft or place the unsupported claim
in the linked context/exception layer **at original capture**. Do not bypass
the independent reviewer or amend historical runs.

## Reusing the existing immutable review engine

The new optional `groe_atomic_review_compiler.compile_batch` utility takes
a trusted independently provisioned catalogue (including the existing public
only schema), exact inventoried group/row/blob, and independently retrieved
original bytes from the caller. It checks the closed schema, canonical axes,
all dependencies, the existing source selectors/context and exact value
normalization. It builds whole-field coverage for the six closed structural
fields only; it explicitly refuses rich old groups. It uses the existing
immutable `legacy_plan_for` and `verify`, rather than modifying the reviewer
or widening any owner control. It compiles at most ten prospective proofs
per fair batch and reads each exact original once per compilation batch.

What it returns is **review evidence proposals** in the existing
`legacy_reviews` item shape, not an effective catalogue. It never emits an
offer, signs/submits a packet, grants Source operations, resolves private
scope, activates an owner policy, installs an environment value, fetches a
source, or mutates canonical intelligence. A trusted independent reviewer can
combine verified proposed proof entries with independently reviewed existing
policy and binding rules in the existing catalogue schema for a dry review;
do not accept candidate-supplied bindings, permissions or authority. The
server still verifies independent signed submission, actual Source operations,
owner policy, authenticated binding, novelty, contradiction and transactional
append/replay. Existing immutable reviewer, protected pins, build workflow,
native presentation, schedules and source/identity controls are unchanged.

The optional authoring tool is not yet installed in the live reviewer.
Rob explicitly approved applying the new handoff to future research runs
on 31 December, preserving all existing research and permission boundaries.
The proof compiler is not installed or invoked by the existing hourly
reviewer. A reusable independent binding for each newly encountered source
revision/semantic context is still required, followed by actual effective
Source-category commissioning and authenticated scope/policy. Do not interpret
the local tests as live activation. Keep PR #809 research-only and preserve
its existing hourly schedule, rotation and original hard stop; the approved
authoring prompt change applies only to future research after the in-flight
run and confers no new permission. Never alter the schedule as a side effect.

## Acceptance scope

- All six industries in monetary, structured, and mixed factual shapes;
  research mission/context links and no mutation of the candidate input.
- Existing inventory and immutable reviewer accept independently verified
  complete clean-row proofs; missing rule, extra source, changed revision,
  scope, value, raw unit, narrative or candidate authority hold.
- Actual isolated existing Blueprint owner, six industries: combined Source
  authority required (two separate older permissions are not enough);
  explicit standing approval; append and exact no-change replay.
- Fair bounded multi-sector compiler, exact original cache, duplicate and
  legacy hold, immutable existing proof, public-only catalogue.
- No real production credentials, originals, policy, identity, Source or
  canonical mutations. Full release preflight and actual production activation
  remain separate. Existing legacy research and certification status unchanged.
