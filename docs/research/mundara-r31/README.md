# Mundara R3.1 | Banking depth and isolated admission

The starting GitHub main and Flora Current both reported `274d4f43b35feda77a75d7bca37983926d7e5bb7`. This draft is based on the unmerged R3 research head `3a5535c09b49e754eefd1a8e3549ac915b83515c`. It leaves R2.2 #769 and A1 #770 independent. A1 had advanced to `51d931a21cac6b960b23aeda65578d0b86af9d38` at the reconciliation check.

## Research and executive decisions

| Measure | R3 | R3.1 |
| --- | ---: | --- |
| Operating identity census | 44 | 44 |
| Payments/infrastructure participant views | 29 | 29 |
| Priority enterprise research | 9 scopes | Six more operating profiles strengthened below. Full 20–25 deep scope is still open. |
| Reviewed research Evidence candidates | 285 | 40 additional staged candidates |
| Source metadata | 219 R3 staged references | 16 delta references, three reused verified R3 captures |
| UK Banking relationship roles | 60 | 66, including the buyer-confirmed Skipton Azure role and five attributed component roles across three other programmes. |
| Distinct scoped offers | 43 | 46, adding CGI Trade360, Finacle Digital Banking Solution Suite on Azure and Oracle FCCM Cloud Service. |
| Commercial investigations | 14 | All 14 dispositioned again against retained evidence, plus three bounded company investigations |

| Scope | What changed and why it matters | Next question |
| --- | --- | --- |
| Skipton Group and Society | Group reported PBT fell from £318.6m to £275.2m despite higher net interest income. Property services and bank economics differ. The Society names Microsoft Azure as the platform used for migrated mortgage decisioning. | Test the performance and dependency boundary at the individual mortgage service. Identify residual work after the named migration. |
| Allica consolidated scope and Kriya | Statutory PBT of £36.9m differs from management’s £43.7m underlying result. Operating expenses increased. The Kriya acquisition and the existing QuickBooks connection show distinct product mechanisms. | Verify the post-acquisition allocation of invoice finance, underwriting and controls. Compare the bank’s internal engineering capacity with any evidenced external work. |
| OakNorth Bank and US originations | 40% of origination flows came from the US. Consolidated CET1 fell from 17.3% to 15.5%. Undrawn commitments rose. | Test capacity and reporting questions using the correct geography, prudential perimeter and flow or stock denominator. |
| Atom Holdco | Net interest income rose to £110m while its NIM fell to 2.0% on the average total loan basis. The report names the Group CFO. | Test funding mix, mortgage repricing, and ownership of returns by lending segment. Keep Atom’s disclosed lending technology relationship scoped to the existing programme. |
| Metro Bank Holdings | H1 2026 underlying revenue rose to £301m and deposit cost fell to 0.98%. Signed store leases are a distinct capacity milestone. | Compare store-led origination and deposits against existing supplier commitments. Lease signing does not establish delivery or procurement for related technology. |
| Aldermore Group | NIM fell to 3.46% while underlying operating costs fell. Motor-finance redress and restructuring materially separate statutory from underlying costs. | Validate whether deposit repricing, servicing efficiency or redress dominates the operating challenge. The reported CEO transition gives group-level accountability, with programme ownership unresolved. |

The supplier extension distinguishes Barclays’ CGI and Komgo roles in a single trade programme, and Infosys Finacle and Microsoft Azure roles in the same multi-market Investec selection. HSBC UK corroborates trade-platform rollout and adoption at its reporting perimeter. CGI remains the source for its own development role. Barclays’ voice appears in a supplier-hosted statement. That is single-document attribution. The Oracle FCCM product page supports a UK-marketed offer, with no verified buyer in this wave.

The [Evidence ledger](banking-evidence.json) preserves original-byte digests, issuer attribution, exact scopes and locators. The R3 captures of Atom, Metro and Aldermore were rehashed before use. A fresh regulator original distinguishes quantum-related resilience effective practices from supervisory expectations. Allica’s developer usage, Skipton’s cloud migration, tokenised-deposit pilots and sector regulatory readiness are different evidence types. Cloud workload unit costs, named approval owners, adoption outcomes and technical supplier workshare remain incomplete. [Identity quarantine and reviewed investigations](identity-and-commercial.md)

## Isolated native consumption

The existing test fixture exercises receipt, staging, authorised review, approval, promotion in a temporary workspace, repeat execution and idempotence. The Banking parent and Lloyds native routes consume the same governed Evidence, Observation and Model data through the existing Canvas-scoped replay. The parent labels it as enterprise evidence. These native paths see the fixture’s Source withdrawal on the next request. Anonymous and wrong-principal requests cannot see the card. No new backing store, public route, lifecycle writer, or role exists. The owner Twin Dashboard can link to the perspectives with current scoped replay evidence.

Two separate work products exist. The [R3.1 package receipt](validation-receipt.json) reports review candidates and zero canonical mutations. The existing Lloyds fixture supplies a previously defined, synthetic approval context for the route demonstration. The R3.1 research data has no experimentally granted identity binding or publication eligibility. The unresolved evidence, candidate enterprises, relationship and commercial cases stay in the review ledgers.

The replay is restricted by the existing explicit development switch and verified Canvas scope. This increment proves isolated route consumption without another code change for the fixture admission. Production release-independent selection still needs an authorised, reviewed public read projection with lifecycle binding and publication audience. Offers and commercial matching have no new dynamic consumer here. Those are remaining integration criteria, alongside broader owner dashboard coverage by dimension and full source-role deduplication. A1's commercial assessment logic remains authoritative in its own draft. R2.2's Technology datasets are independent. Resolve the workspace-specific canonical targets before including any R3.1 claim in those consumers.

## Reproduction and R4

The standalone research ZIP uses the existing portable Blueprint producer and staging validator. The builder stages only Source and Evidence metadata for this batch. Research identities, commercial cases and relationship scope remain separately delineated inputs. The receipt records exact release member hashes and archive checksum. Rebuilding can change the ZIP timestamp while preserving the member digests.

```sh
PYTHONPATH=. python docs/research/mundara-r3/build-review-package.py /tmp/r31-review.zip \
  --input docs/research/mundara-r31/banking-evidence.json
python -m pytest -q tests/test_flora_verified_factory.py tests/test_mundara_technology_r2.py \
  tests/test_flora_blueprint_import_validation.py tests/test_flora_blueprint_import_promotion.py
```

For R4 Central Government, start from the existing Defra and Central Government Twin assets, and crosswalk department, arm’s-length body, buying authority and delivering supplier before merging case evidence. Use departmental accounts for spend and performance, Find a Tender originals for dates and award topology, and buyer programme material for incumbent scope. Use an isolated test actor and existing Blueprint approval path to show what an admitted change adds to a native view. Keep the commercial validation and public eligibility decisions with their existing owners.
