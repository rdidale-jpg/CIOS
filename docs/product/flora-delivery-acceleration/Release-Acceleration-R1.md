# CIOS Release Acceleration R1 — benchmark, assurance and review

**Draft for owner approval. No merge or deployment authorised.** Target: 20–25 minutes from candidate workflow creation to successful release-gate receipt; measure wall time including queue, setup and gate polling, not runner CPU totals. No runtime, intelligence, Source, IAM, commercial or Render changes.

## Measured predecessor

P5.4 [PR #795](https://github.com/rdidale-jpg/CIOS/pull/795), head `1f57c94c6e9ccda82c488fa5ad5c7a77904807cb`. Main at initial inspection: `e3878bc5611353438791f3be240525663a4581d4`. P5.5 PR #796 merged during R1 preparation; definitive R1 candidate is based on `5cd3e02019bad46b501c6f065e1e372e615f506f` and retains P5.5's expanded commercial browser diagnostics (`-vv --durations=20`) and its full runtime/test changes. No runtime files are changed by R1. The original 16 logical workflows and 17 jobs all succeeded. The benchmark includes the initial successful PR cohort (not the later second FLORA validation run on the same head); GitHub Actions jobs endpoints supplied start/end and step timestamps. First cohort A1 job created 14:35:42 UTC, started 14:35:49, completed 15:51:37: **75m 55s elapsed / 75m 48s execution**. Total runner job execution: 194m 17s. Queue for this cohort was generally seconds.

| Workflow | Hosted run | Job execution |
|---|---|---|
| FLORA Enterprise Economics A1 | [51800643187](https://github.com/rdidale-jpg/CIOS/actions/runs/51800643187) | economics: 75m 48s; EDGAR and executive assessment browser: 10m 53s |
| FLORA validation | [51800643178](https://github.com/rdidale-jpg/CIOS/actions/runs/51800643178) | FLORA security and regression gate: 34m 11s |
| FLORA F1 typed financial analytics | [51800643578](https://github.com/rdidale-jpg/CIOS/actions/runs/51800643578) | candidate-analytics: 3m 02s |
| FLORA EAI-2 VP-2 integration browser proof | [51800643158](https://github.com/rdidale-jpg/CIOS/actions/runs/51800643158) | runtime-browser: 3m 22s |
| FLORA F2 financial analyst workspace | [51800643453](https://github.com/rdidale-jpg/CIOS/actions/runs/51800643453) | candidate-analytics: 3m 34s |
| FLORA AUTH-2 public intelligence and managed identity | [51800643260](https://github.com/rdidale-jpg/CIOS/actions/runs/51800643260) | identity-and-public-boundaries: 2m 27s |
| FLORA VP-2 runtime browser proof | [51800643300](https://github.com/rdidale-jpg/CIOS/actions/runs/51800643300) | runtime-browser: 2m 52s |
| FLORA UX-R1 editorial experience and access | [51800643181](https://github.com/rdidale-jpg/CIOS/actions/runs/51800643181) | editorial-and-access: 4m 16s |
| FLORA BIE-2 source-bound banking runtime proof | [51800643262](https://github.com/rdidale-jpg/CIOS/actions/runs/51800643262) | research-and-browser: 4m 14s |
| FLORA AUTH-1 security storage and owner journey | [51800643238](https://github.com/rdidale-jpg/CIOS/actions/runs/51800643238) | storage-and-authentication: 5m 02s |
| FLORA F3 bounded multi-bank candidate and source-use review | [51800643157](https://github.com/rdidale-jpg/CIOS/actions/runs/51800643157) | candidate-analytics: 7m 34s |
| FLORA RUD-1 routine public factual intelligence | [51800643160](https://github.com/rdidale-jpg/CIOS/actions/runs/51800643160) | candidate-analytics: 7m 56s |
| Mundara G1 commercial journeys | [51800643173](https://github.com/rdidale-jpg/CIOS/actions/runs/51800643173) | commercial: 12m 45s |
| FLORA BIE-3 admission trace and selected-bank runtime proof | [51800643220](https://github.com/rdidale-jpg/CIOS/actions/runs/51800643220) | admission-and-browser: 5m 28s |
| FLORA FIG-1 financial architecture challenge | [51800643150](https://github.com/rdidale-jpg/CIOS/actions/runs/51800643150) | design-and-contracts: 8m 51s |
| FLORA verified Factory | [51800643134](https://github.com/rdidale-jpg/CIOS/actions/runs/51800643134) | FLORA verified Factory Source, Blueprint and browser proof: 2m 02s |

Setup totals across jobs (classification from step names; combined install steps cannot be separated precisely): checkout 5m 42s, Python setup 0m 03s, Node setup 0m 15s, observed dependency installation 4m 00s, observed browser setup 9m 00s. These are cumulative runner seconds, not wall-clock savings. Browser installs, pinned historical worktrees, and unique historical before/after proofs are legitimate assurance obligations; no cached historical pass is substituted.

Critical path: Economics A1 current pytest 11m 14s, strict security 2m 32s, living/source pytest 19m 13s, CEO rollback/browser 7m 59s, Gold v3 11m 28s, remaining browser and historical checks serial. The isolated EDGAR browser job was 10m 53s. FLORA validation took 34m 11s, of which the comparator was 25m 43s. The comparator log reports roughly 7m 21s core suites, 2m 25s security, 15m 57s extended suites. Seven further owner, Offer, visual and commercial commands were serial.

## Old-to-new assurance register

All original test commands and arguments remain unchanged in their corresponding groups, except the original complete FLORA comparator invocation now executes its unchanged baseline selections across three partitions and a fail-closed reconciler. No test identities, exception signatures, skip reasons, fixture flags, security discovery or protected integrity checks are removed. Both the original comparator source (`tools/ci/flora_ci.py`) and baseline file are byte-identical to main. The separate `flora_ci_partition.py` orchestrates partitions and imports the original read_junit, compare and integrity functions. The first stale candidate's hosted F1 frozen-byte assertion exposed the need for this separation; the immutable comparator bytes are restored, not exempted. The narrow F2 workflow-owner compatibility helper still reconstructs the exact predecessor and admits only the pinned R1 workflow digest in addition to prior exact versions; all other workflow mutations fail. This explicit succession is subject to owner review, not a blanket bypass.

| Original Economics job obligation | New job | Baseline step duration |
|---|---|---|
| Economics, source withdrawal, financial and existing journey boundaries | economics-current | 11m 14s |
| All strict security tests | economics-security | 2m 32s |
| Optional Living Enterprise preview and fail-closed public source boundaries | economics-living | 19m 13s |
| Lloyds intelligence utilisation and immutable image verification | economics-history | 0m 12s |
| Verify the A1 historical cut and its reverse-tree rollback | economics-history | 0m 06s |
| Gold scope, source inventory, capture hashes and reverse-tree rollback | economics-history | 0m 09s |
| Desktop, iPads, mobile, keyboard, touch, print and history withdrawal | economics-foundation-browser | 1m 45s |
| Optional preview, unchanged default and withdrawal through actual browser history | economics-foundation-browser | 2m 25s |
| Gold Standard actual runtime, preserved previews, touch, history and withdrawal | economics-foundation-browser | 3m 44s |
| CEO current-head default, predecessor, responsive, source and rollback proof | economics-ceo-browser | 7m 59s |
| Lloyds subject exploration, responsive interaction and live withdrawal | economics-ceo-browser | 1m 28s |
| Source-bound Lloyds product knowledge, navigation and withdrawal | economics-ceo-browser | 0m 47s |
| Gold reconciliation, primary homes, contextual navigation and withdrawal | economics-ceo-browser | 1m 02s |
| Gold v2 enterprise knowledge, four responsive sizes and lifecycle | economics-ceo-browser | 1m 43s |
| Integrated enterprise experience, responsive geometry and withdrawal | economics-v3-browser | 2m 22s |
| Connected v3 enterprise topics and original-owner preservation | economics-v3-browser | 11m 28s |
| CEO source-grounded intelligence, responsive journeys and withdrawal | economics-finance-browser | 4m 17s |
| Ordinary factual finance, issuer definitions and withdrawal in current runtime | economics-finance-browser | 2m 16s |
| EDGAR financial values/Source/reassessment and actual browser charts/assessments | EDGAR and executive assessment browser | 10m 53s (whole job) |
| Install isolated Python Playwright 1.62.0 and Node Playwright 1.62.1/Chromium | Every A1 browser shard requiring both | 0m 23s |
| Retain original JSON and JPG scope, quality and browser evidence | Same paths in per-shard SHA-labelled artifacts; EDGAR unchanged | Former upload step retained by shard |
| Whole A1 check | economics (aggregate) | Requires all nine named jobs success, no skip/cancellation accepted |

Historical worktrees are isolated per runner; the CEO shard prepares its own pinned Gold cut. Historical gold inventory and validation retain the same exact cut and distinct commands. Each browser group still sets up its original browser versions; G1 commercial retains Chromium AND WebKit, all device sizes and screenshots. No historical audit reduced to a cached result.

| Original FLORA validation obligation | New job / proof |
|---|---|
| Strict security suite (388 identities in profile 01b), protected-file hash records and SQLite audit chain/digest/cleanup integrity | security (original fixture settings and comparator; original 146 comparisons, 15 chains, 17 record digests, 1 cleanup audit) |
| Original aviation, banking, commercial, domain, financial, legacy, multi-industry, research and sales pipeline obligations | core (same selections, expected identities, fixture policy and exact inherited signatures) |
| Supplemental (explicit verified fixture) and remaining visual, macro, commercial and other suites | extended (same selections and fixture flags) |
| CI failure-behaviour tests and seven owner/Offer/visual/commercial commands | supplementary (unchanged original commands and new failure injection unit tests) |
| Original strict discovery, all suites and identity uniqueness, original baseline-version comparison, summary/JUnit | FLORA security and regression gate: all shard jobs and supplementary must succeed; downloads exact run-and-attempt shard receipts, reconciles every expected identity and outcome against unchanged baseline, checks security integrity counts and exact candidate SHA |
| Other 14 benchmark workflows | All original test/audit/browser commands, artifacts, job names and permission boundaries retained; dependency download cache only. See run list above. |
| Five other existing path-conditioned PR workflows | Existing triggers and checks unchanged; release manifest requires them when changed paths match or an actual run exists; unknown workflow inventory blocks gate. |
| Non-PR pack publishing/export workflows | Existing triggers unchanged; not substituted for PR assurance. |

Overlap candidates: F1 test is also in F2/F3/RUD1/A1; F2 in F3/RUD1/A1; F3 in RUD1/A1. Their repeated VP2 preview commands share a scenario but differ in worktree/context/artifact ownership; VP2 versus EAI2 uses different scenario/baseline. A1 strict glob and FLORA security comparator use different invocation and integrity capture. Retain them all in R1; removing a duplicated-looking invocation requires collection-ID, environment, isolation and artifact equivalence plus owner review. Browser and pip installation are repeated, but retaining isolated interpreters/browsers avoids cross-job contamination. Only pip download cache keyed by requirements is added; still install/check dependencies. No cached test verdict.

## Release gate and target

For main PRs, the 16 baseline workflows are unconditionally triggered (conservative: no accidental path-filter omission; this also expands coverage for prose-only PRs). Existing FLORA push paths and non-main target branches remain; push/post-merge checks are not bypassed. Five domain-specific PR workflows retain their existing path triggers. Manifest inventory is explicit, including non-PR exclusions. New or changed workflow scope requires manifest review. Superseded candidates cancel in-progress workflow groups on subsequent updates; stale runs from the initial pre-concurrency draft may finish and consume runner slots. The gate reads Actions runs and latest attempt-specific jobs, requires exact repo, branch, candidate SHA, current base SHA and PR identity; rejects changed base/head, unknown runs, cancellation, failure, skipped/neutral/missing/duplicate jobs and missing workflow at bounded deadline. A unique open PR protects empty GitHub run-PR association cases. It also checks that the candidate contains current main, and records the candidate Git tree. Read-only job has no merge or deploy permissions. Candidate code is not production authority.

Security and regression execution is not shortened by altering assertions; partition receipt validation re-runs the original comparison logic and cross-suite uniqueness against all original test IDs. Automatic receipt transport is scoped to the same workflow run/attempt; rerun all jobs rather than relying on a partial rerun's prior-attempt artifacts.

**Projected, not measured after:** longest isolated A1 living unit group 19m 13s + setup/queue; FLORA extended shard ~16m + setup. Sub-25m is feasible if runner slots are available. The new job fan-out increases repeated setup and may increase total runner minutes. Public repository hosted runner concurrency and cache behaviour must be measured; do not purchase capacity without approval. Record the post-change exact head SHA, all run/job timestamps, queue times, critical path, total minutes, and pass counts in the PR after hosted completion. Do not claim the target is met from projections.

## Owner-authorised automated release design (not activated)

The GitHub API reports main not protected and repository auto-merge disabled at inspection. A successful candidate gate alone cannot enforce a manual GitHub merge. Before enabling automation, owner must approve branch protection/ruleset requiring the named exact candidate gate and all currently required status checks, strict up-to-date branch, no bypass including administrators, protected release workflow/configuration changes, and explicit release environment approval. Preserve existing access governance. Do not change settings as part of this draft.

1. Owner explicitly approves **PR, candidate SHA, base SHA, candidate tree, Render service and deploy intent**. A read-only gate receipt is evidence, not approval. No automatic release for draft PRs.
2. Trusted workflow defined on protected main (never PR-provided executable code with write secrets) obtains short-lived narrowly scoped merge authority and a separately environment-protected Render credential. It self-serialises releases, re-fetches PR/owner approval and current branch protection, checks no pending changes/approvals invalidated, re-evaluates the full latest exact-SHA check set and receipt, and verifies current main equals approved base. Fail closed if GitHub cannot prove any item.
3. Merge via GitHub's PR merge endpoint with expected head SHA and normal required checks, never direct push or bypass. Prefer an ordinary merge commit: because current base is an ancestor of candidate, its tree must equal approved candidate tree. Check the API-returned merge SHA, main SHA and merge parents/tree. If any mismatch, stop before deployment. Keep required post-merge validation and obtain successful check evidence for actual merge SHA if required by branch/release procedure.
4. Auto-deploy remains OFF. Verify the existing Flora-Current service ID, repo/branch and previous known-good live deploy; do not recreate infrastructure or modify storage. Request the **specific verified merge commit** via the [Render Trigger Deploy API](https://api-docs.render.com/reference/create-deploy), POST /v1/services/{serviceId}/deploys with commitId equal to the full merge SHA, not latest branch HEAD; refuse if exact commit selection/verification is unavailable. Store deploy ID and requested SHA. Poll this deployment to live or terminal failure (bounded timeout), check returned commit against approved merge SHA and runtime deployment/version endpoint, then verify public health and representative read-only journeys. No credentials or private data in artifacts.
5. Emit durable release receipt: approver and approval, PR/head/base/tree, required run IDs/attempts, merge SHA/tree, service/deploy ID, health/version check, previous live SHA and timings. Status explicitly separates candidate passed, merged, deploy started, live verified, failed, or unknown. On timeout, wrong SHA, failed validation/build/health, or permission issue, stop further automation, preserve earlier known-good deployment/storage, notify owner with precise stage and reference; no automatic rollback without separately approved, verified rollback SHA. Retry requires fresh checks/authority; no blind retry.

R1 implements and tests only the read-only candidate gate; production enabling and destructive/real release scenarios remain a separate owner-authorised change. No Render credentials, branch protection changes, merge or deployment performed.

## Review and acceptance

- Local policy validation: original + new unit tests (38) passed, and the pinned F2 workflow succession accepted the exact new bytes and rejected three altered files. with installed pytest in a local isolated environment; YAML parsed and all 16 workflow command sets were compared to original (only comparator invocation replaced); all five conditional path/job inventories match. Local failure-injection tests exercise complete success, workflow failure/cancel/skip, missing check, pending check, changed candidate/base SHA, stale success, missing/duplicated/skipped job, wrong attempt and unknown inventory. Missing checks wait only to a bounded deadline, then block.
- Comparator tests use real baseline identities with synthetic receipts to verify total/disjoint coverage, successful reconciliation and rejection of missing/changed SHA, missing suites/identities, bad security integrity counts and failure receipts. These are policy tests, not hosted product assurance.
- Hosted validation of all workflows and measured after-time still required; attach exact check links, elapsed timings, actual browser/security/commercial results and any failed/queued/cancelled state before requesting acceptance. Physical iPad acceptance and production integration remain distinct.

## Stronger historical mutation proof after first full partitioned hosted cohort

Candidate `b4d336cf06ec937e2c35615b2aca1cdb9cdeb86a` passed 15 of 16 original workflows (including the comparator: identical 1,386 passed, 36 matched inherited failures, 10 skips over all 27 groups; strict security 388; commercial browser 17) but the A1 Living Enterprise shard correctly failed two historic negative-test fixtures. They attempted to replace the retired monolithic `python tools/ci/flora_ci.py` invocation and `timeout-minutes: 60`; neither string exists in the partitioned workflow, so neither mutation changed the bytes. The [gate blocked the candidate](https://github.com/rdidale-jpg/CIOS/actions/runs/51848682788). The corrected fixture keeps every original negative obligation, mutates each of the three new comparator commands and the aggregate independently, mutates the actual 45-minute budget to 46, and explicitly asserts each mutation changed its input. Historical workflow hash and exact compatibility checks remain unchanged. Local exact original/revised mutation proof accepted the approved workflow and rejected all eight mutations. Retest the corrected candidate against the complete hosted inventory; do not use the failed cohort as a pass or claim its elapsed time as successful validation.
