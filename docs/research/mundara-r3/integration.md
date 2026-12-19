# R3 controlled integration handoff

R3 research is a review input for the existing Researcher, Source, Blueprint, Enterprise Model and commercial assessment owners. A package receipt or successful Candidate Staging result establishes inspectability. Any durable write still needs the implemented review and promotion path and the relevant approvals.

| Follow-on | Existing owner and required action |
|---|---|
| Resolve identity and scope | Use the Banking manifest’s research IDs and the existing Enterprise and Source owners. Check company number, FRN, group vs operating entity, legal successor and effective dates against the existing record before mapping. `BNK-001` in the package is the retained research receipt subject. The approved workspace and persistent target binding need independent verification. |
| Compare Source originals and operational state | Compare publisher locator, exact response-byte fingerprint, publication/capture date and effective scope. Run the implemented Source rules for corrections, withdrawal and genuine rights exceptions. Make the Source registry the authority for the display projection. Repository captures and hashes are research lineage. Keep Lloyds §2 and §5 restrictions. |
| Review Evidence and promotion | Use the existing Blueprint approval, executor and taint/withdrawal checks. Compare each proposed revision and statement with already admitted Evidence and Observations. Resolve identity, unknowns and contradictions in the governed owner before mapping. Package evidence rows are factual assertions ready for inspection, including attributed statements, rather than admission decisions. |
| Link Banking and Technology | Resolve actual supplier legal entity, customer operating unit, role, project and effective interval. Review programme aliases with R2.1 and R2.2, then add only supported distinct roles. Existing offer identifiers and exact eligibility revisions carry through the Offer Library. Do not infer an offer or addressable need from a supplier identity. |
| Consume commercial analysis in A1 | Map the reviewed case’s existing outcomes, timing, incumbent scope, counterevidence and route unknowns to A1 assessment inputs. Match shared buyer/programme identities before counting. A1’s Banking working census and RTGS work already cover parts of the same territory. The R3 case register includes fully separate attribution and next validation actions. Private capture, active buying classification and Pipeline actions retain their current controls. |
| Read projection | R2.1 and R2.2 use approved release rows over the existing Source lifecycle. Use the existing canonical read services where they support eligible reviewed records. The current public Banking route does not automatically project this isolated Blueprint evidence. Decide the authorised eligibility projection and verify release-independent correction and withdrawal before exposing new research through Mundara. |
| Recheck live candidate | Compare exactly staged and approved evidence against the existing production lifecycle under authorised read-only access. Check granular blocks such as held Lloyds citations, withdrawn originals, moved programme dates, and supplier variants with ambiguous ownership. Report candidate inventory and visible production output independently. |

A1 and R2.2 have no runtime dependency on the R3 branch. Keep their separate checks and approvals. A later tested integration should review supported evidence and the shared Entity/Programme bindings in one controlled release. R3 does not alter a template, access rule, private store, offer matcher or application route.

## Reproduce isolated review

From the repository root, with the usual CIOS dependencies installed:

```sh
PYTHONPATH=. python docs/research/mundara-r3/build-review-package.py /tmp/r3-review.zip
python tools/enterprise_knowledge/validate_banking_research_migration.py
python -m pytest -q tests/test_flora_blueprint_import_validation.py tests/test_flora_blueprint_import_promotion.py tests/test_blueprint_manifest_contract.py tests/knowledge_packs/test_flora_blueprint_portable_contract.py tests/test_mundara_technology_r2.py
python tools/ci/flora_ci.py --output /tmp/mundara-r3-gate
```

The existing portable Blueprint producer generates the ZIP. The build checks full capture hashes and provenance fields, manifest paths, in-package evidence reference closure, row counts, no duplicate finding IDs, repeat receipts and isolated staging. The build supplies a temporary directory to Flora storage. Existing live storage is outside the proof. Archive creation timestamps can differ on rebuild, while member digests identify the content. Original web responses remain in local research capture folders. The repository carries short factual paraphrases and source metadata. A reference to a URL, including an issuer document, is not a grant of production publication authority.
