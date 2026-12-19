# Mundara R4 — Central Government

**Research cut:** 19 December 2026  
**Starting branch commit:** 421d18556d2dac8004a0776770e9b2d31a574958  
**Main baseline:** 2d157524f9f28dc4b9e34c1b2447e1952270d64c  
**Status:** Draft research and integration for governed review.

## Coverage delivered

| Scope | Result | Limit |
|---|---|---|
| [Priority profiles](priority-profiles.json) | 20 profiles, 40 sourced annual-report observations, linked to retained economics, programme and contract records where available | Reporting perimeters are explicit. Profile depth varies. Canonical identities, named outcome ownership, service outcomes and current operating relationships remain incomplete. |
| [Agencies and public bodies](agency-foundations.json) | 93 exact GOV.UK organisation records, 92 sourced remits plus affiliations, one affiliation and type only | College of Policing's remit source was inaccessible. GOV.UK content IDs identify publisher records. Sponsorship and buyer authority require separate verification. |
| [Supplier roles](notice-research.json) | 187 signed contract roles, across 177 buyer–supplier notice-identifier pairs and 39 buyer labels | Read as scoped historical allocations. A buyer–supplier pair may cover several arrangements. 176 roles concern services, 10 goods and one works. 28 are in the IT services or software CPV divisions; the wider population includes health, business services and other public-service delivery. |
| [Commercial investigations](notice-research.json) | 55 buyer-source investigations, with scope, implication and next evidence to inspect. 48 allocated, four emerging, three renewal watches | Contract scopes describe what was bought, with provider-wide advertised portfolios still incomplete. Emerging items need current buyer confirmation. Confirm term and options before acting on a renewal watch. |
| [Sources](source-captures.json) | 297 exact document or notice captures and one directory capture checked byte-for-byte | The ledger records source URL, resolution, time, length and digest. Original bytes are outside the public repository. |

The signed role count excludes framework-only listings, obvious republications and ambiguous supplier routing. Product, reseller and implementation roles are separated where evidenced, for example the Insolvency Service's Quantexa analytics tool and PwC implementation services, Student Loans Company's Salesforce licence and Kainos Workday support, and the Met Office's IBM Watson AIOps licence renewal through Bytes. Procurement search covered bounded July–December 2026 releases and selected buyers. Later status and unsampled contracts remain unresolved. The validator checks buyer, supplier, award, contract and date against raw OCDS releases.

## Where the findings change decisions

- **Defra and drainage.** The 2025–26 accounts show £7,814m group net DEL outturn against £8,262m budget. £304m of the variance sits in ringfenced budgets. The Environment Agency's 277 drainage board projects and Defra's 34,355 better-protected properties measure different activities. Compare geography and delivery ownership before inferring benefit or potential spend.
- **DWP delivery.** Architecture and DevOps contracts address the same technical debt register. Review their respective scopes before treating them as unrelated demand. The annual review distinguishes Commercial's reported savings, wider efficiencies and SSCL's existing shared-services work.
- **Rail integration.** DfT Operator bought digital design support, cost visualisation, prosecutions case management and satellite Wi-Fi programme-management support. Check overlap with operator-level IT and purchasing authority before inferring remaining scope.
- **Health procurement.** DHSC and NHS England report outcomes for the same English health system. The elective metrics should not be counted as independent confirmation. Market-engagement and healthcare award notices have distinct perimeters. Confirm the successor commissioner and actual purchasing scope.
- **Licensing and training.** Licence notices can be historical republications or extensions. MOD Automation Garage, Met Office AIOps and DWP Microsoft have different renewal evidence. Cabinet Office research notices concern evaluation of training and transformation; new platform spending remains unconfirmed.
- **Qualification.** Preserve the HMRC named-human-validation hold. Establish current contract, buyer, later notices, term options and service ownership before relying on a commercial case. Every investigation remains Pipeline-ineligible.

## Governed integration

The [review package builder](build-review-package.py) reuses the existing Researcher ZIP producer and Blueprint registry and validator, with the retained UKCG package subject. It stages 661 records in temporary isolated storage: 286 Source candidates, 374 Evidence candidates and one Unknown. Repeat receipt and staging preserve the package and candidate count. Anonymous inspection was denied. There were zero canonical mutations and no manifest warnings.

Native Central Government and Defra show selected R4 findings where the operational Source lifecycle has the exact current revision for the Defra accounts, Environment Agency accounts or FTS monitoring notice. The routine public factual-use policy runs after the revision check. Withdrawal or supersession withholds its affected cards. Invalid, missing or unreadable operational state withholds the R4 cards, with no fallback for this increment. The signed contract is shown as allocated work. Eligible public evidence has no dependency on private Growth or the commercial engine. The remaining research is in the isolated review package. Replacing a factual projection requires inspecting the revised body and retaining its evidence under the established Source owner.

## Reproduction and remaining work

Run from the repository root in the normal Flora test environment.

    python docs/research/mundara-r4/validate_ledgers.py
    python docs/research/mundara-r4/validate-research.py
    PYTHONPATH=. python docs/research/mundara-r4/build-review-package.py /tmp/mundara-r4-review.zip
    python -m pytest -q -o usefixtures=verified_flora_test_authority tests/test_flora_verified_factory.py
    PYTHONPATH=. python docs/research/mundara-r4/browser-proof.py --engine chromium
    PYTHONPATH=. python docs/research/mundara-r4/browser-proof.py --engine webkit
    python tools/ci/flora_ci.py --output /tmp/mundara-r4-gates

Use the validator's --captures option with a directory of original bodies named by digest for byte and original notice checks. Package member hashes can be compared across builds; archives include ZIP timestamp metadata. Browser proof targets the actual loopback application with isolated operational lifecycle fixtures. It checks navigation, reload, evidence disclosure, protected Growth denial and width across the four perspectives.

Map legal buyer identities, confirm Machinery of Government successors and research named decision ownership, measured operational outcomes, like-for-like economics and independent product offers. Obtain published schedules and subsequent notices for exact terms and options where absent. Production Source admission, production verification and physical iPad acceptance remain pending.

## Retained starting intake

The starting intake and its historical coverage below are kept for auditability. See the results above for this sprint.

## What is now retained

| Working asset | Verified coverage | Qualification |
|---|---:|---|
| [Intake and Defra crosswalk](intake.md) | 12 retained research scopes; 11 Defra body examples; seven initial commercial cases | No legal binding, no lifted HMRC hold |
| [Organisation census](organisation-census.json) | 23/23 ministerial and 20/20 non-ministerial directory entries; 384 affiliation links; 93 selected priority names | Listed affiliation, not canonical legal entity nor researched enterprise count; other directory categories excluded |
| [Programme census](programme-census.json) | 189 March programmes, 81 in April portfolio, 78 exact ID matches | Two March missing published IDs; three April unmatched; absence does not equal cancellation |
| [Departmental economics](departmental-economics.json) | 30 July PESA rows × 8 periods; 24 November outturn comparisons; seven revisions | Same-label comparison; not spend addressable to technology suppliers |
| [Priority profile seeds](priority-profile-seeds.json) | 20 scoped profile skeletons linked to appropriate programme, expenditure and supplier records | Not 20 completed enterprise Twins; includes dated successor crosswalks and parent/child boundaries |
| [Contract and supplier register](contract-supplier-register.json) | 17 separate procurement-chain or programme records; 27 current-register role rows; 15 retained R2 role references | 4 mirror-only role leads excluded and one Kainos/ADMS overlap removed: 37 non-mirror-only scoped roles including retained, not 37 newly verified contractual awards or identity bindings |
| [Commercial programme screen](commercial-programme-screen.json) | 62 distinct programme questions, 51 discovery-only, three allocated watches, one stage conflict, six held, one stage refresh | 0 pipeline-eligible; not 62 qualified opportunities; needs funded scope and buyer proof |

The source capture differs from R3.1: official rendered previews and public URLs were inspected; new original-body bytes/Source revision hashes have not been acquired. R2 references retain their original hashes and attribution. Discovery mirrors are expressly provisional. No actual Source receipt or revision count is claimed for R4.

## Most material commercial findings from this work

- **Synergy:** Parliament's 17 November 2026 debate confirms the four-department shared services cluster, IBM/Deloitte/Oracle technology consortium, Capita signed BPS contract on 2 March 2026, and incumbent SSCL. Do not multiply the cluster allocation by beneficiary department. The hub and transition are separate from awarded scopes.
- **NHS England FDP:** buyer's contract explainer identifies consortium and March 2027 initial term decision; no inference of termination or new competitive scope. The contracting-authority transition needs explicit review.
- **Defra:** the FHAS notice identifies intended IBM award and six-body scope; application transformation/migration exclusion does not prove separately unallocated demand. ADMS Plus buyer records and workshare are still required.
- **DWP:** historic Future Debt Solution and contact steering tenders were verified as original older notices. Later aggregator records suggest an intended Netcompany award and conversational AI cancellation respectively. Direct original notices could not be retrieved; suppress an open-opportunity classification pending primary reconciliation.
- **HMRC:** mirror evidence reports a single Capgemini CCaaS contract with duplicate publication for document upload; do not double-count value. Neither that lead nor historic CRM notice lifts the retained named-human-validation hold.
- **Renewal intelligence:** signed public licence contracts and the MOD enterprise agreement introduce explicit end-date examples; contract value, term, options and updated notices must remain distinct. No automatic addition to Pipeline.

## Verification and next gate

`python docs/research/mundara-r4/validate_ledgers.py` passed all 14 internal consistency checks against JSON records re-fetched from the exact GitHub commit and locally serialized. The checks cover parseability, counts, IDs, relationship integrity, economics references and explicit no-Pipeline/hold rules. They do **not** verify originals, claim truth, legal identity, security, regression, candidate staging or native route admission.

The integrated R3/R3.1 main workflow [50488529243](https://github.com/rdidale-jpg/CIOS/actions/runs/50488529243) completed successfully; this is not R4 validation.

R4 remaining:
1. Deepen 20 profile seeds to substantive operating, strategy, service and commercial evidence; research agency priority population rather than reporting its selected count as complete.
2. Resolve post-MoG department/buyer identities, original account perimeters, open programme alias/ID quarantines and the named HMRC validator hold.
3. Acquire original current notices, contract schedules, buyer/supplier and offer references; broaden commercial and supplier evidence towards the original 150+ relationship ambition, including actual signed terms/expiry. Distinguish product, prime, subcontract, platform dependencies and framework membership.
4. Qualify discovery cases against independent evidence of funded buying need, status, timing, engagement, incumbent coverage and authority. Fifty screened questions are not fifty fully evidenced investigations.
5. Stage through retained UKCG Blueprint/materialiser and existing Source admission services; test deterministic rebuild, repeated admission, access control, withdrawal on native routes and zero unintended mutations. Run existing strict security, Factory, regression comparator, hosted workflows and browser suites on exact candidate.
6. Only then prepare a single substantive owner-review draft. No merge, deployment, public production publication, canonical write or incremental paid expenditure for R4.

This index intentionally reports work completed and unfinished; it is not a request for the owner to approve an intermediate wave.
