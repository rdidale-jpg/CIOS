# Run 87 — first Aviation gap-oriented factual handoff
Status: **independent read-only review evidence; production promotion HOLD**.

31 December 2026. Research PR #809 checkpoint `2ce0a803875bc8b45abbe7b05c2cc45625e30981`, parent `5f9ff76dd6fa29188804b480da48fcdcded7de8c`. Runtime reference `f444defb0bfdf2f47245342ea8f60cf764bcccb2`. The research PR is not a release input to merge.

## Measured results
| Mission | Exact groups | Measure positions | Linked contextual items | Complete original + coverage checks | Held |
|---|---:|---:|---:|---:|---:|
| easyJet | 10 | 122 | 13 | 5 groups / 69 measures | 5 |
| British Airways and scoped operators | 9 | 9 | 18 | 9 groups / 9 measures | 0 |
| UK commercial aviation | 13 | 13 | 10 | 0 | 13 |
| Total | 32 | 144 | 41 | 14 groups / 78 measures | 18 |

The independent pinned authoring linter and existing feed reader accepted the original closed-schema handoff; 30 groups routed to independent review and two to revalidation only. All 30 independent-review origins are stable; no earlier run was amended. Nine factual source originals independently retrieved; all nine exact SHA-256 digests matched. Four additional contextual sources were not independently reviewed in this pass. Across all 144 positions, 141 matched published numeric cells; three easyJet UK tax entries were displayed as dashes rather than numbers. No conversion of a dash to zero is permitted. The 14 complete groups passed the existing immutable exact original verifier and whole-row coverage validator, using source positions, explicit operators or reporting entities, period, unit and scope. Their proposed bindings are not an effective catalogue; publication evidence, independent effective Source operations, standing scope, trusted reviewer acceptance and canonical novelty must still be established. The 41 contextual items remain distinct candidate analysis, not admitted facts.

## Exceptions by reusable capability
- Two easyJet Airline Company FY2025 groups: exact original is 27,934,935 bytes (over existing 16 MiB cap) and uses a currently unsupported exact unit spelling. Do not split or substitute the original.
- Three easyJet UK groups: unsupported source unit spelling and a nonnumeric tax dash in each group. Do not silently transform missing values.
- Thirteen HMRC APD industry groups: ODS format not supported by the existing immutable verifier; independently checked displayed numeric cells as read-only screening, including two refresh-only groups. These checks are not existing-verifier passes.
- Combine the format/unit/size and missing-value issues in a portfolio-level review capability increment, preserving exact source revisions, resource bounds and whole-group atomicity. No protected verifier changes were made.

## Evidence and operational limits
- feed-qa.json: independently evaluated authoring and trusted feed routing.
- retrieval.json: original source retrieval and exact digest results; no raw publisher originals committed.
- ba-coverage-proposals.json and ezj-*coverage-proposal.json: exact group identities, original numerical/context selectors, immutable semantic verifier results and schema-validated whole-row coverage **proposals**.
- held-groups.json: 18 groups' screening results and specific blockers.
- The earlier exact-main scheduled execution [53007627936](https://github.com/rdidale-jpg/CIOS/actions/runs/53007627936), job 164129194012, succeeded as a workflow but reported `catalogue_not_provisioned` and zero promoted groups at 17:23:52 UTC. It predates R87 and is not evidence of R87 delivery.
- Next operational acceptance: establish the existing trusted reviewer catalogue and current effective Source and authenticated routing decisions, then observe the genuine recurring event, positive canonical admission, replay/no-op and readback. No owner-per-item approval design, no fabricated live policy/rights/identity and no routine owner review of intelligence. Industry QA, coverage against the full mission, design assurance, and certification remain separate acceptance gates.

No production configuration, schedule, standing-policy activation, Source rights, identity, private/canonical data, financial runs, Pipeline or certification changes. No release or integration success is asserted.
