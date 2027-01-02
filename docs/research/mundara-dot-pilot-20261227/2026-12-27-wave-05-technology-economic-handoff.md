# Technology — economic boundary handoff (27 December 2026)

For the independent P6.1 and P6.2 teams. Research only on verified main `c8d4d65f2eb019dcda2a61a0d98295c695c4c923`. **No changes to the economic mosaic or runtime.**

## Three scopes, never one combined denominator

1. P6.1 already has an exact seven-series ONS batch. Independently recaptured 7 exact matching raw HTML hashes and 2024 weights: UK 1,000; J 65.8; J58 5.2; J59–60 9.0; J61 13.7; J62 31.6; J63 6.3. The children sum exactly to J. These are chained-volume GDP output aggregation weights per thousand, not £GVA. Technology and Telecom share J context; do not sum J twice. The original query-bearing ONS workbook remains held.
2. **New separately reproducible candidate:** DSIT's [regional Digital Sector GVA publication](https://www.gov.uk/government/statistics/economic-estimates-digital-sector-regional-gross-value-added-2010-to-2024), released 26 November 2026, [exact ODS](https://assets.publishing.service.gov.uk/media/6b05f97c1467fac8f01bd60f/Economic-Estimates-Digital-Sector-Regional-GVA-2024.ods) SHA256 `fe013e5d0b85d642d6e87380b07afa36c17d22e8a2b88255decc54718334bfc2`. XML cell values from Table 3a UK rows 115–123, 2024 column S: nine disjoint published subsectors sum £175,101m, identical to Table 2a's sum of 12 ITL1 regions (rows 20–31, 2024 column R, UK row 32). The exact shares are computed in the reconciliation JSON from those integers. These are provisional 2024 regional current-price estimates; annual Digital Sector estimate £177.2bn is a separate publication and is explicitly not superseded. This ODS is a different clean locator; importer format and owner rights review required. Do not convert or relabel to circumvent controls.

| Subsector | GBP m | Share of this publication only |
|---|---:|---:|
| Manufacture electronics/computers | 6,349 | 3.63% |
| Wholesale computers/electronics | 6,580 | 3.76% |
| Publishing excluding translation | 10,594 | 6.05% |
| Software publishing | 3,121 | 1.78% |
| Film, TV, video, radio and music | 24,033 | 13.73% |
| Telecommunications | 34,017 | 19.43% |
| Computer programming, consultancy and related | 74,878 | 42.76% |
| Information services | 13,323 | 7.61% |
| Repair of equipment | 2,206 | 1.26% |
| Total | 175,101 | 100% before display rounding |

3. **Separate company-list D&T scope** ([definition](https://www.gov.uk/government/publications/digital-and-technologies-sector-statistics-volume-1-definitions/digital-and-technologies-sector-statistics-sector-definition), [economic statistics](https://www.gov.uk/government/publications/digital-and-technologies-sector-statistics-volume-1-economic-statistics/digital-and-technologies-sector-economic-statistics)): 107,082 companies in the disjoint digital/frontier list, £158bn 2024 GVA, published frontier GVA share 44.6%. Company-based, six frontier domains overlapping and deduplicated by company reference; distinct from the SIC proxy and annual/regional Digital Sector. Individual AI (£18.6bn), cyber (£9.131bn) and semiconductor (£7.5bn wider population) studies overlap and differ in period, sample and method. Never add these to the D&T total. Cyber component revenue discrepancy £12m and semiconductor reported headline growth discrepancy held; see observations. Jobs, people, and FTE differ.

## Nomenclature, roles and display

Recommend **Technology (digital, compute and enabling providers)** as a conceptual ecosystem label or subtitle only; no reclassification or rename authorised. Eight retained primary districts (including physical infrastructure and semiconductor/quantum) are an editorial provider grouping; multi-membership is deliberate. Company reporting segments, customer industries, value-chain functions and SIC industries cannot be mixed. Principal vs agent channel flows (Softcat/Computacenter), cloud credits, bookings, GPU orders, planned campus capex, service contracts and global group revenue are NOT UK GVA. Keep Telecom J61 overlap explicit; carry the separate two verified candidate partitions to analyst review for a new optional view only, not replacement of current P6.1.

Macro/force candidate analysis: AI adoption, hardware/power constraints, cloud competition and regulatory sovereignty are research themes. Observations carry reported dates and exact scope; no news event is automatically a PESTLE or SWOT force. No inferred buying intention, commercial opportunity or score.

