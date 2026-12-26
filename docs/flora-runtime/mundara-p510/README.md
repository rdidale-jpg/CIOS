# Mundara P5.10 — Ecosystem nomenclature and role completeness

## Decision and boundary

Owner selected a separate, stacked draft on the green P5.9 candidate (PR #806,
`592b554feecf7a2e975311b4500c8f8328d0ad20`). Keep the P5.9 candidate and its
R1.2 evidence unchanged. P5.10 does not authorise merge, deploy, canonical
imports, production Source admission or any change in permission.

The retained BNK-001 Banking and Financial Services Wave 1 research was
explicitly calibrated to retail/commercial banking, selected corporate/investment
banking, mutuals, challengers, payments/open banking and regulators. Broader
insurance and independent asset management were outside its principal scope.
That makes an ecosystem expansion appropriate, not a statistical relabelling.

Mundara has three different questions:

1. **Published economic perimeter:** what the specific overview statistic measures.
2. **Core operating ecosystem:** what businesses and public bodies do to deliver
   the industry activity.
3. **Wider and enabling roles:** what related organisations make the ecosystem
   work. Roles may overlap; they do not partition an economic total.

Continue to call the major-bank overview Banking and keep its canonical route.
The Banking directory visibly covers **banking and wider financial services**.
The other five directories adopt the same explicit perimeter and role-gap
treatment; Technology reuses the existing eligible primary district taxonomy.
Inside retains its four calibrated operating mechanisms, adds scope and selected
eligible contributors, and links to wider roles in the directory.

## Classification challenge

| Ecosystem | Core perimeter | Adjacent and enabling roles | Examples of remaining gap |
| --- | --- | --- | --- |
| Banking and financial services | Banks, mutuals, specialist lending | Investment banking, private capital, insurance, asset/wealth management, credit information, debt recovery, markets, payments, regulators | Credit unions, private credit, hedge funds, insurers/reinsurers and intermediaries, custody and payment-network coverage |
| Commercial aviation | Passenger airlines, airports, navigation | Cargo, ground/fuel services, engineering, aircraft finance and regulation | Dedicated freight carriers, independent MRO, leasing, regional/charter models |
| Central government | Ministerial and non-ministerial departments, delivery bodies | Trading funds, regulators and shared services; local/devolved bodies separate | Additional public bodies, interfaces and delivery responsibilities |
| Energy and utilities | Generation, electricity/gas transmission and distribution, supply | Flexibility, system operation, regulatory assurance, adjacent water | Dedicated storage, metering, network suppliers, water peers |
| Technology | Existing eight primary provider districts and semiconductor IP | Channel, implementation, platform and infrastructure dependencies; telecom overlap | Channel/distribution and role-specific outcomes across districts |
| Telecommunications | Integrated operators, wholesale networks, retail and virtual providers | Towers, data centres, satellite, equipment, regulators | Satellite, network equipment, spectrum/standards and independent network outcomes |

Reference rationale (not new runtime statistical claims or source admission):

- [ONS UK business activity methodology](https://www.ons.gov.uk/businessindustryandtrade/business/activitysizeandlocation/methodologies/ukbusinessactivitysizeandlocationmethodology), SIC 2007 finance and insurance section K, divisions 64–66.
- [ONS SIC 2007 main volume](https://www.ons.gov.uk/methodology/classificationsandstandards/ukstandardindustrialclassificationofeconomicactivities/uksic2007), class 82.91 for collection agencies and credit bureaus, separate from section K. No individual entity SIC code inferred from directory membership.
- [ONS SIC 2026](https://www.ons.gov.uk/methodology/classificationsandstandards/ukstandardindustrialclassificationofeconomicactivities/uksic2026) and [revision process](https://www.ons.gov.uk/methodology/classificationsandstandards/ukstandardindustrialclassificationofeconomicactivities/uksic2026revisionprocess): record the classification vintage of each statistical series; do not automatically reclassify historic data.
- [How government works](https://www.gov.uk/government/how-government-works): different departmental/public-body arrangements; DEL is not all public-sector expenditure.
- [Ofgem energy system](https://www.ofgem.gov.uk/your-energy-supply/sustainable-energy/where-your-energy-comes): generation, transmission and distribution roles.
- [Digital Sector regional GVA methodology](https://www.gov.uk/government/statistics/dcms-and-the-digital-sector-economic-estimates-regional-gva/digital-sector-economic-estimates-regional-gva-technical-and-quality-assurance-report): telecoms are fully included in the Digital Sector statistical definition. No addition of those series or supplier/group totals.

## Targeted research

18 new scoped, role-level routes, not complete Twins. Retain the existing
reference enterprise experiences, P5.9 profiles, and Technology provider
evidence; avoid duplicate research into existing eligible records.

| Industry | Scoped role profiles |
| --- | --- |
| Banking (9) | Goldman Sachs (UK operations), 3i, Lowell, Aviva, Schroders (post-combination business description), London Stock Exchange Group, Experian (UK credit information), FCA, Pay.UK |
| Aviation (2) | Menzies Aviation (global operating services; London registered office), CAA |
| Government (1) | Met Office (DSIT-owned Trading Fund Agency) |
| Energy (4) | National Gas, Cadent, United Utilities (adjacent water), Ofgem |
| Technology (0 new) | Retain and audit existing primary districts and eligible providers |
| Telecoms (2) | giffgaff (service brand), nexfibre (wholesale joint venture) |

Each exact URL, SHA-256 of retrieved original bytes, retrieval time, publisher,
page locator, reported perimeter, factual paraphrase and scope qualification is
recorded in `mundara_p510_evidence.py`. Most descriptions are undated websites;
inspection dates are **not** publication or reporting dates. No original bytes,
numerical metrics, invented buyer relationships, contract assertions or inferred
group revenues are retained. Company sites report their own business
descriptions, not independent verification of outcomes. No full case-study
duplication or generic corporate shells. Pay.UK uses the Bank of England's
payment-system description after the issuer page was inaccessible. Aviation
leasing, maintenance and dedicated cargo roles were not forced into the
directory without eligible evidence.

New observations are conditional on exact, unambiguous owned current Source
revisions and the existing routine factual-use method. No bundled fallback.
Withheld/withdrawn/ambiguous sources remove the directory card and brief
contributor; a previously shared direct route provides the existing no-evidence
response. Role labels remain conceptual and explicitly show coverage to
investigate, rather than empty enterprise cards or invented completeness scores.

## Bounded release plan

P5.9's original 41-pin batch and P5.7.1's 3-pin batch are unchanged. For a
single combined release after approval of both PRs, P5.10 proposes the named
`p510-ecosystem-sources-v1` batch of **59** exact pins (41 earlier plus 18
new), digest
`649811dc3814eaf89b7b45bfa40fcdcc48fe6a85cc5da292684ec0de03e8da5f`.
It can also follow a separately delivered P5.9: existing decisions are held,
not overwritten. The immutable approval remains exact-commit, short expiry,
existing-service and disk bound. No flag is armed or Source register changed.
Actual eligibility is subject to owner decisions and post-deploy reconciliation.

Draft-stack hosted validation is not final main-base release authorisation.
After P5.9 independent owner acceptance and merge, retarget P5.10 to main,
reconcile any base movement, re-run all applicable hosted workflows and exact
R1.2 receipt against the final candidate and obtain explicit owner approval.
No deployment or automated release is enabled.

## Acceptance

- Six directory role/scope maps and clear known-vs-gap labelling; no change to
  overview numbers, existing artwork, links, or statistical scopes.
- 18 conditional partial profiles; eligible evidence in contributor briefs,
  tested absence, withdrawal and ambiguous-current behavior.
- Focused native HTTP tests for all six directories and each admitted route,
  Overview/Inside/What's changing, existing visitor boundaries.
- Chromium and WebKit tests across both iPad dimensions; no horizontal overflow.
- Earlier Source batch digests and one-shot conflict behavior preserved.
- All applicable hosted R1.2 workflows, full security suite, comparator and
  exact-candidate receipt against accepted release base before release.
- Local isolated actual-source and batch harness verified 18 routes, 59 proposed
  pins, previous digest invariants and no-replay behavior. Full runtime and
  browser assertions require hosted execution; no local browser claim.
