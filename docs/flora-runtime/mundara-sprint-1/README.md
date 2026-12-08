# Mundara Sprint 1

Base `55d11b0fba23e590a22f16c9116f3009e9cf069c`. GitHub main and the public Render deployment fingerprint both reported this commit on 7 December 2026. The main FLORA validation run at this commit succeeded. PRs #729, #715 and #702 remain drafts and confer no runtime or architectural authority. [Main CI](https://github.com/rdidale-jpg/CIOS/actions/runs/46314646755)

## Current product design authority

The authoritative reference is `Mundara_Integration_Reference_Warm_Artwork_2026-12-07(1).html`, SHA-256 `1323f731f8d5ade9ed3df3fc740ad71dca888501ca0914d5b330dcd9eda03245`. The copy in the original Sprint 1 archive has the same hash. This reference governs global navigation and the editorial Home, UK industry gallery, My Opportunities and My Profile. Banking v6 and Aviation Silver may supply individual industry components. Prototype assertions, preferences and opportunity records confer no production data authority.

The sections below record the original isolated Sprint 1 review implementation.

## Run the review

From this branch with the existing Flora dependencies installed, run:

```sh
python -m cios.applications.flora.web.mundara_review
```

Visit [Industry Twins](http://127.0.0.1:8765/flora/industries), then select United Kingdom → Energy & Utilities → National Grid. The launcher binds to loopback and initializes the existing Source lifecycle format in disposable Flora storage. The standard server does not expose these routes. The Tools Library links back to existing UK economics and industry journeys. AI Blueprint opens the existing closed or authorised Blueprint entry. The Intelligence Desk is a source inspector, with research operations and authenticated package review remaining in their existing owners.

The two included WebP files are original isolated CSS artwork payloads from the accepted reference. UK SHA-256 `621795a51b8a79ff0a8d1a902fabed7769d4583c7e81f5585669f0fb6091c789`. Energy SHA-256 `45c880ad6ed14201b668d71e48f49e6da5d7c0eff5a68b31289267449ba153fa`. The reference uses the same warm Energy painting for National Grid. Raw prototype HTML, source PDFs, ZIPs and workspace material remain outside the Git tree. All four supplied hashes and lengths matched the manifest.

## Owners and authority

| Concern | Sprint 1 disposition |
| --- | --- |
| Navigation and geography | Existing industry catalogue and UK economic and macro views remain available. New view URLs are isolated review routes. UK and GB retain separate scopes. |
| Source and evidence | Existing ordinary public factual-use eligibility and document lifecycle are consulted on each read. Two checked document versions supply the shared projection. Publisher homepage attribution preserves the existing link boundary. |
| Financial | Source-reported observations retain original scale and basis. Existing typed Financial calculation compares matched segment periods. Fixed arithmetic reconciles known disjoint segments and separately reconciles regulatory funding. |
| Enterprise identity, Evidence, Observation and Enterprise Model | ADR-002 and ADR-011 remain Accepted. The group scope is National Grid plc as identified by the report. The import does not establish a canonical alias, subsidiary mapping or accepted Observation. NRG-001 is the industry package subject. |
| Relationships and research | Existing Blueprint intake, masks, staging and promotion boundaries retain their roles. IT-001 and EI-017 remain Review. The power-capacity question is a dependency hypothesis with unresolved locations and dates. |
| Permissions and Pipeline | Existing permissions, publication owners and Pipeline are retained. The review routes read fixed public factual material. They create no commercial records or runtime research jobs. |

## Candidate package preflight

The unchanged historical archive matched SHA-256 `fc3af5685a6e3fc5cc238a59e482aa8ae4c1c7acbdb39f9eb2aac027d42501bd`. Existing ZIP inspection found 55 files and Blueprint detection identified `NRG-001_UK-Energy-Utilities-Twin_Wave1` version `1.0-research-ready.import.1`. Its declared record sets include 13 dossiers, 100 evidence rows, 100 source rows, 36 unknowns, five contradictions and 1,124 relationship rows. Dossiers and programme associations retain candidate status.

Disposable storage only was used for existing receipt and staging. Repeated receipt returned the same package reference. The validator staged 1,604 candidate records, accepted 1,337 into staging and reported zero canonical mutations. The 16 unexpected NDJSON paths are a compatibility warning against the existing validator. No candidate content is published by the review server.

To reproduce locally with the authorised ZIP located outside the repository:

```sh
FLORA_DATA_DIR="$(mktemp -d)" python - /private/path/to/NRG-001.zip <<'PY'
from pathlib import Path
from sys import argv
from cios.applications.flora.blueprint_import.registry import BlueprintPackageRegistry
from cios.applications.flora.blueprint_import.validator import BlueprintPackageValidator
path = Path(argv[1])
registry = BlueprintPackageRegistry()
package = registry.receive(path.read_bytes(), path.name, 'isolated-mundara-preflight')
assert registry.receive(path.read_bytes(), path.name, 'isolated-mundara-preflight').package_ref == package.package_ref
result = BlueprintPackageValidator(registry=registry).validate_and_stage(package.package_ref, 'isolated-mundara-preflight')
print(result.candidate_records_staged, result.records_accepted_into_staging, result.canonical_mutations)
PY
```

## Shared evidence

National Grid's unaudited six months to 30 September 2026 at actual exchange rates. UK electricity transmission £2.888bn plus UK electricity distribution £0.834bn equals £3.722bn. The other segments sum to £2.985bn, bringing Group investment to £6.707bn. Equivalent prior-period UK segments total £2.440bn. The matched-period increase is £1.282bn, or 52.5% rounded. Each level presents this same company contribution with a scope-specific explanation. [National Grid](https://www.nationalgrid.com/)

Ofgem's GB RIIO-3 upfront funding for 2026–31 reconciles £10.3bn for electricity transmission, £3.2bn for gas transmission and £14.6bn for gas distribution to £28.1bn. ED2 separately governs electricity distribution. The projections keep these figures outside UK national accounts and outside any company investment sum. The figures describe reported spending and a regulatory allowance, with distinct periods and perimeters. [Ofgem](https://www.ofgem.gov.uk/)

## Validation and parity

```sh
python -m pytest -q tests/test_flora_mundara_review.py
python docs/flora-runtime/mundara-sprint-1/browser_check.py --chromium /usr/bin/chromium
python tools/ci/flora_ci.py --output /tmp/flora-mundara-validation
```

A withdrawn, superseded, disputed, expired or unverified document disappears from calculations at all three levels. Its historical locator remains visible and the independent Ofgem projection continues. Restoring the same inspected revision restores the values. A new hash is withheld pending verification and an updated retained-facts revision. Ingestion and numeric adoption of a corrected production report remain outstanding.

This slice exposes three working levels and shared intelligence for the National Grid investment case. It does not migrate the six developed or nineteen planned industries, research operations, full enterprise comparisons, the complete operating and supplier map, or the prototype workspace. Existing CIOS contains support for these owners and paths but no canonical National Grid mapping was established in this sprint. Before expanding the journey, decide whether to stage the historical package in an authorised review workspace, reconcile the NDJSON warning, and accept persistent endpoint bindings through existing owners. The current main route configuration remains suitable for rollback because the review entry never becomes its default.

No merge, deployment or live data write. Incremental expenditure £0.
