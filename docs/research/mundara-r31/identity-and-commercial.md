# Banking identity reconciliation and commercial review

## Binding decisions

| Research label | Exact retained or regulator reference | Review disposition |
| --- | --- | --- |
| NatWest Group | Banking manifest `BK-ENT-002`; the legal operating bank in the R3 PRA census is National Westminster Bank plc, FRN 121878, LEI 213800IBT39XQ9C4CP71 | Keep group and legal bank claims separate. Quarantine the legacy portfolio's `BK-ENT-003` join. |
| Nationwide and Virgin Money | Banking manifest `BK-ENT-003`; Nationwide Building Society FRN 106078, LEI 549300XFX12G42QIKN82 | Keep the manifest asset reference. The transfer, regulated entity and customer brand have different effective scopes. |
| Skipton | Skipton Building Society, FRN 153706, LEI 66AGRETLUXS4YO5MUH35 | Distinguish the Society from the consolidated Group, Connells and SIL. Explicit persistent Twin binding required. |
| Allica | Allica Bank Limited, FRN 821851, LEI 8945008WK6DNAUZQ7L32 | Consolidated Group reporting and Kriya ownership do not move historic Kriya claims under a bank licence. Explicit persistent Twin binding required. |
| OakNorth | OakNorth Bank plc, FRN 629564, LEI 213800A7BOPQRC475O81 | Bank consolidated scope versus group operations, US originations and ONCI technology. Explicit persistent Twin binding required. |

The conflicting references are visible in the [governed manifest](../../../enterprise-knowledge/banking/MANIFEST.yaml) and [legacy portfolio](../../../cios/applications/flora/banking_portfolio.py). The manifest is authoritative for the meaning of its own research asset IDs. A numeric token alone cannot identify a persistent Enterprise. Preserve both legacy references as attributed history. Any owner-approved repair must enumerate relying records, establish the subject independently and version the link with audit provenance. All new relationship claims with unresolved persistent endpoints remain in review. [PRA crosswalk captured in R3](../mundara-r3/ecosystem-ledger.json)

## Disposition of retained investigations

| R3 reference | Scope | R3.1 review disposition |
| --- | --- | --- |
| X01 NS&I IBM | Digital integration and digital experience | Allocated. Validate post-reset package acceptance before investigating independent assurance. |
| X02 NS&I Sopra Steria | UK contact operations and remediation | Allocated. Separate completed transition, Package C assets and Project Alpha. No residual lot established. |
| X03 NatWest | Cora escalation | Hypothesis. Retain incumbent and internal capability. Check named owner and residual control work. |
| X04 Lloyds | Responsible AI | Hypothesis. Keep affected Lloyds Source restrictions and distinguish platform use from model governance. |
| X05 Barclays | Colleague productivity | Existing scope and adoption question. Check cohort evidence and any owner-reported gap. |
| X06 Nationwide | Virgin Money transition | Context, legal transfer and operational migration tracked separately. |
| X07 Santander | TSB transfer | Scheduled milestone in R3. Revalidate effective date and the customer transfer sequence before reuse. |
| X08 Coventry | Co-operative Bank | Approved legal milestone with channel and operational workshare open. |
| X09 UK Payments Initiative | Utility and government payments | Live scheme, adoption question. No individual biller procurement verified. |
| X10 Bank of England | Longer CHAPS operating day | Implementation programme. Out-of-hours funding and operations scope still require buyer evidence. |
| X11 Tokenised deposits | Remortgage pilot | Limited completed pilot. Scope after pilot and commercial route unverified. |
| X12 Retail payments | Future infrastructure blueprint | Design and delivery handoff milestone. Watch verified procurement releases. |
| X13 Critical providers | Cloud concentration | Regulatory context. Resolve service-level dependency and tested exit readiness before identifying a buyer need. |
| Scheme fees and reporting | PSR directions to Visa and Mastercard | Regulatory obligation. New external work has no supporting procurement evidence. |

This is a review of the retained evidence and status, with no renewal of procurement deadlines. [Existing investigation files](../mundara-r3/investigations.json) · [Payments challenge](../mundara-r3/payments-challenges.md)

## New commercial investigations

- **Skipton mortgage decisioning.** Azure migration is buyer-reported completed implementation for the named workflow. An investigation can test remaining dependencies around valuation, servicing and older integration interfaces. Check today's internal roadmap and existing delivery allocation before proposing outside work. Microsoft is the named platform provider. Implementation partner, terms and remaining migration scope are unknown.
- **Allica working capital.** Acquisition of Kriya adds a stated distribution and product mechanism. The bank's in-house releases and the current account's existing QuickBooks connection are counterevidence to assuming external build work. Confirm the current operating company, invoice-finance interfaces, control objectives and work already allocated. Commercial fit and access are unconfirmed.
- **OakNorth capital and cross-border growth.** The share of US originations makes UK and group figures materially different. Committed undrawn facilities and falling reported CET1 support a risk-capacity research question. They give no evidence of a UK procurement or a cross-border systems contract. Verify business unit, joint reporting requirements and named decision owner.

Separate sourced platform roles from interoperability. The Skipton Azure claim adds one buyer-confirmed platform role after checking the R3 supplier ledger. The Allica QuickBooks statement is an integration feature with contractual role unverified. Five additional roles describe three programmes. CGI and Komgo share a Barclays trade integration programme. HSBC is a separate rollout with buyer-side corroboration of adoption. Infosys Finacle and Microsoft Azure share the announced Investec selection. The three new offer candidates remain distinct from the actual delivery and procurement states. Oracle FCCM has UK offer evidence with no named buyer in this wave.
