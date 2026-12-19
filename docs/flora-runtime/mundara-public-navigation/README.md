# Mundara public navigation and access

Baseline: deployed PR #776, `689376b22df518c2f81569f5984697bdddcfc04b`.

## Product model

| Tier | Intended experience | Present implementation |
| --- | --- | --- |
| Visitor — Discover | Read News and explore public intelligence and evidence without an account. | Guest navigation is News, Explore and Sign in. Landscape, Forces & Future and Inside remain available. |
| Member — Understand | Sign in to personalise exploration and inspect richer context where granted. | Verified sign-in can display Sign out. The existing profile and preference services still require commercial workspace membership. This change creates no Member entitlement or role. |
| Professional — Act | Open tools and act within an authorised commercial workspace. | Uses existing verified membership and `commercial_context.view` for entry, with edit, resource, workspace, ownership, Blueprint and owner checks continuing at their respective destinations. |

These are product tiers for review. Future decisions include any separate Member preference entitlement, which analytical tools belong to Member or Professional, and how application entitlements combine with current workspace grants. No subscription, role, entitlement or identity store is introduced by this change.

## Navigation and capability matrix

| Surface and route family | Visitor | Existing authorised workspace | Existing permission and evidence owners |
| --- | --- | --- | --- |
| Native primary navigation, `/` and `/mundara/*` | News, Explore, Sign in. | Profile and My Opportunities with commercial authority. Verified sessions can sign out. | SecurityStore verified session and Access capability evaluator. |
| News landing, weekly/monthly/archive, story links `/mundara/editions` | Dated editorial, linked disclosures, evidence and sign-in invitation to personalise News. No private briefing or story tools links. | Private briefing, preferences, and eligible story tools. | Editorial Source eligibility and Commercial Mission preferences. |
| World/UK gallery, fiscal and coverage `/mundara/uk` and country lenses | Landscape, Forces & Future, Inside, industry filters, public comparative evidence and coverage. Inside includes eligible public commercial evidence. | Also Opportunities and contextual Tools Library. | Public request target syntax, Source and fiscal presentation owners. |
| Six industry Twins and reference enterprises `/mundara/uk/{industry}[/{enterprise}]` | Public perspectives, artwork, operating maps, industry switching, related evidence, comparisons and Intelligence Desk. | Also Opportunities, AI Blueprint, Tools Library and existing research intake links. | Native renderer and commercial capability for restricted selections. Blueprint destination separately enforces its own access policy. |
| Other Market Participants and Technology providers | Public profiles, roles, supplier programmes in Inside, researched propositions, Facts/Insight, comparisons and sources. | Existing commercial navigation for eligible workspace users. | Native Technology evidence, provider identity and actual Source lifecycle. |
| Technology compatibility routes `/industries/technology/experience[/district|/participants|/enterprise|/operating-model]` | Public diagrams, directory and comparative evidence. Illustrative Pipeline and opportunity links/data are omitted. | Existing interactive Pipeline demo and deep links. | Technology experience and existing commercial capability. The demo remains illustrative and separate from the Pipeline store. |
| Legacy Flora industry and enterprise research `/flora`, `/industries/*`, `/enterprises/*` | Visitor header and contextual evidence. Previously public analytical disclosures retain their original researched status. | Existing signed-in Flora navigation. | Shared design system presentation, specialist route allowlists and independent resource checks. |
| Public commercial evidence `/mundara/opportunities`, `/mundara/growth`, `/opportunities` | Read-only public programme records, award and contract-end registers. Neutral public label. No personal Pipeline navigation or qualification actions. | Public evidence plus existing commercial links. Unsuffixed native My Opportunities continues to redirect through its existing authority check. | Commercial evidence owners and existing verified commercial workspace access. |
| Historical public scenarios, `/focus`, `/shape`, and Banking commercial research | Existing read-only public scenario and evidence URLs remain, with visitor navigation. They grant no access to qualification writes or a personal workspace. | Historical material remains available alongside the native Growth workflow. | Public route allowlist and service-specific authority. |
| Manually constructed action URLs | Native `view=tools`, `view=opportunities`, Scenario Lab, commercial `tab=pipeline`, and Technology Pipeline/opportunity demo deny unsigned GET and HEAD. Profile URL shows a sign-in invitation. | Existing deep links and return context retained. | Existing commercial capability check at the renderer boundary. Public target matching still validates syntax and never grants action authority. |
| Actual private Growth, Pipeline, offers and pursuits `/mundara/workspace/*`, `/mundara/pursuits/*`, `/flora/sales/*`, `/flora/offers/*` | Access denied. | Existing per-service view/edit, workspace, resource scope and ownership checks. | Growth, Pipeline, Offer, Evidence and Blueprint services. No record permissions inferred from the navigation. |
| Owner dashboard and account administration `/mundara/twins`, `/mundara/manage-users` | Access denied. | Existing owner check. | SecurityStore and the Mundara owner guard. |
| Sign-in, sign-out and registration `/auth/*` | Existing sign-in and invitation routes. | Existing session and workspace lifecycle. | Existing provider and SecurityStore. |

Tests distinguish a syntactically recognised URL from an authorised GET. Informational legacy materials may still discuss commercial hypotheses as published research. The original Owner Alpha content and operating assets are preserved. The static historical Banking landing has no account context and uses the visitor header. Physical iPad acceptance and live identity-provider continuity follow deployment approval.

## Before and after

Matched local Chromium captures use the exact deployed #776 baseline and the candidate, with isolated storage. Tablet dimensions are emulated.

| Surface | Before | After |
| --- | --- | --- |
| News · desktop | [Before](screenshots/news-before.jpg) | [After](screenshots/news-after.jpg) |
| UK Explore · iPad portrait | [Before](screenshots/explore-before.jpg) | [After](screenshots/explore-after.jpg) |
| Defra Inside · iPad landscape | [Before](screenshots/defra-before.jpg) | [After](screenshots/defra-after.jpg) |
