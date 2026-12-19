# Mundara R4 — Central Government research working index

**Date:** 19 December 2026  
**State:** Work in progress; not owner-review-ready, not a release.  
**Base:** `2d157524f9f28dc4b9e34c1b2447e1952270d64c` (integrated R3/R3.1).  
**Six candidate ledgers verified at:** `ce6ee56842227101233b7729335ae8d88c6ea717`.  
**Reproducible checker commit:** `6f2ecf2fe6a7e417939ccab89c87f08ecb638654`.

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
