# P6.3 — Living Insight Atlas | draft owner review

## Status and authority

Independent of draft P6.2 #811 and Dot research #809. Based on main
`2dc76cccd4a31fdfb2d0e275078da0396328a1df`. Neither existing PR is merged,
modified, or incorporated. Do not release P6.3 before the owner accepts the
integrated UI, outstanding P6.2 feedback, and exact-head R1.2 validation.

This increment uses native HTML and existing, Source-conditioned adapters.
It does not create a separate Twin catalogue, Evidence or commercial store.
No entitlement gates, payment, market feed, model call, Source write, or
Pipeline change. Public readers retain existing permissions and deep links.

## Design comparison and coverage register

| Owner-approved design intent | Native candidate | Review / gap |
|---|---|---|
| Living UK map and News merged | Existing P5.4 illustrated UK map and dated archive, with actual coverage above and industry discoveries below; industry filter carries through | Prototype composition is interpreted, not pixel parity; verify map and news balance on physical iPad |
| Latest insight and news | Latest eligible dated finding in the selected industry/enterprise adapter; original archived news separately labelled | Disclosure dates, not a generated insight freshness signal; no trustworthy changed-since-last-visit feed yet |
| Atlas breadth | Six currently registered industry landscapes; count native enterprise/role readings with eligible selected material | Not a canonical enterprise or participant identity count; no unconnected-state inference |
| My Atlas | Optional explicit Mark explored control, distinct exact registered reading, private self/workspace state; clear and opt-out; touched-industry milestones | Explicit user action rather than passive tracking or proof of comprehension; no automatic events |
| Owner Atlas | Existing protected Twin Dashboard with native reading coverage, eligible finding/revision counts and retrieval-age indicator; links to reading and existing research assessment | No aggregate maturity percentage. Fully versioned schedule-by-requirement assessment, independently reconciled retained/candidate/connected/published inventory and ranked next research gaps not completed |
| Explainability | Public Source → Evidence → Observation → Governed model → Insight engines → Published intelligence; route links and eligible claim provenance | Existing reader-specific uncertainty/contradiction notes retained; not a comprehensive new claim-level provenance or contradiction index |
| Compare prototype | Two scoped enterprise readings, exact eligible source disclosures and financial statement lines shown independently with reporting perimeter and period | No synthetic normalization, league table or false comparable growth rates; richer same-basis comparisons and visual parity require additional calibration |
| Ask Mundara | Contextual form for eligible commercial users and subjects, using approved research-request service; public explanation for other visitors | Not live AI. No new gateway, model, cost or source writes |
| Beta feedback | Signed-in explicitly shared owner note, separate from exploration history | Five notes per actor/workspace; feedback not Evidence; anonymous submission and retention policy review pending |
| Navigation | Existing public native paths, archives and context rails preserved | Existing P6.2 refinements remain independent; review combined head before considering release |

## Privacy and exploration event semantics

The opt-in preference is stored using an actor/workspace-derived key in the
existing verified SecurityStore, not a second authority or research database.
Only finite public route/view/topic identifiers are stored. No anonymous
data, freeform URLs, passive event capture, or exploration owner view.
POST actions require the established same-origin, verified-human and CSRF
boundary, revalidation through the existing mutation transaction. Repeated
marks deduplicate. Clearing keeps consent; opting out deletes the preference.
User-submitted feedback is separate, explicitly shared and owner-only, with
bounded submissions and HTML escaping. A production data-retention review
and explicit approval of this preference namespace are required.

## Owner research/readiness states

Never conflate these: candidate (research proposal), retained (observations
preserved), eligible (exact revision and rights permitted by Source),
connected (native projection consumes this material), published (eligible
reading in the running release). Current new Atlas indicators report the
selected projection and its currently eligible revision pairs; existing
assessment overlays still report gaps and contradictions. Where a versioned
applicable schedule or retained-state register cannot be reconciled, the
answer is unassessed/unknown. A profile is not a completed Twin. The 90-day
retrieval indicator is a review cue rather than a lifecycle policy.

Dot #809 handoff: inspect candidate manifest, identities/scopes, exact source
revision, primary support, rights and contradictions; retain observations
through the existing governed process; Source owner independently admits or
withholds exact revisions; map accepted intelligence to the existing reader
and model; validate withdrawal, missing-data and provenance; independently
verify connected versus published against the release head. No package or
unaccepted Dot Evidence is imported by this PR.

## Ask Mundara feasibility — proposal only

Keep the question/request workflow intact. A future approved model gateway
must receive a bounded question and validated registered context, with
retrieval restricted to the same authorised, current Source projections.
Use scope and period filters, exact claim/revision/locator citations, and
explicit unknown/unsupported responses. Treat retrieved text and prompts as
untrusted data; no tool or Source write authority. Enforce verified session
and workspace ownership on all private retrieval; public retrieval is a
separate allowlist. Do not share user or protected data with a model without
approval. Bound question length, retrieval size and output tokens; per-actor
and workspace rate and cost budgets, global kill switch and audit without
raw private prompt retention by default. Gateway, model pricing, approved
budget, retention and rate limits remain owner decisions. Before live use,
test prompt injection in query and retrieved material, protected-data and
cross-workspace isolation, withdrawn sources, unsupported claims, abuse,
timeout/retry limits and cost exhaustion. No live answers or simulated AI
answers are provided by this increment.

## Assurance and owner journeys

Local partial source checkout: six focused pure tests passed; Python
compilation passed. Complete repository checkout was blocked by TLS trust
validation; no TLS safeguards were disabled. The HTTP and Chromium/WebKit
tests are added to the existing commercial workflow. They exercise exact
Source withdrawal, explicit opt-in, no GET history, de-duplication, clear,
opt-out, feedback consent, cross-workspace field refusal, verified/CSRF
boundary, invalid route, tablet orientation, archive and actual image decode.
These tests and screenshots are **not yet verified**. Review hosted runs;
retain captures; rerun exact R1.2 with the final head; baseline all release
gates without suppression. No performance, browser or accessibility pass is
claimed on the basis of compilation.

Owner walkthrough: public Atlas → map/filter → industry → enterprise and
source; dated archive → deep link → back and UK home; comparison →
reporting scope; How Mundara knows → source; sign in → My Atlas → opt in →
mark a real reading → clear/opt out; owner Twin Dashboard → coverage →
existing assessment and gaps → explicitly shared feedback. On physical iPad
verify no blank/stalled screens and the existing context navigation.
Review P6.2 before integrated sign-off; do not merge or deploy this draft.
