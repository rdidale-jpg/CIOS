# Energy & Utilities — P6.1 research handoff (27 December 2026)

**Research only.** Main inspected at `2dc76cccd4a31fdfb2d0e275078da0396328a1df` after independently merged P6.1. No modifications to P6.1/P6.2, geometry, taxonomy, runtime or Source admissions. The source-owning operator's effective lifecycle could not be queried from the repository. The existing query-bearing ONS workbook remains held. The nine separate original ONS HTML locators below were re-retrieved and matched the exact already-recorded P6.1 candidate byte revisions; this is not a new admission or permission to use them.

## Statistical support, coverage and arithmetic

Weights are the 2024 UK output-approach GDP CVM weights, parts per thousand (release 15 October 2026). The table deliberately separates D (energy) and E (water/waste utility activities); use exact series and basis, not sterling values or enterprise economics.

| SIC host | Weight | Series | Original locator |
|---|---:|---|---|
| D — Electricity and gas supply | 18.5 | L4OB | [ONS WGDP](https://www.ons.gov.uk/economy/grossvalueaddedgva/timeseries/l4ob/wgdp) |
| E — Water, sewerage and waste | 11.6 | L4OC | [ONS WGDP](https://www.ons.gov.uk/economy/grossvalueaddedgva/timeseries/l4oc/wgdp) |
| E36 — Water supply | 3.6 | KZW4 | [ONS WGDP](https://www.ons.gov.uk/economy/grossvalueaddedgva/timeseries/kzw4/wgdp) |
| E37 — Sewerage | 3.6 | KZW5 | [ONS WGDP](https://www.ons.gov.uk/economy/grossvalueaddedgva/timeseries/kzw5/wgdp) |
| E38 — Waste and materials recovery | 4.2 | KZW7 | [ONS WGDP](https://www.ons.gov.uk/economy/grossvalueaddedgva/timeseries/kzw7/wgdp) |
| E39 — Remediation and other waste services | 0.2 | KZW8 | [ONS WGDP](https://www.ons.gov.uk/economy/grossvalueaddedgva/timeseries/kzw8/wgdp) |
| TOTAL — Total UK GDP output weight | 1000.0 | L4PP | [ONS WGDP](https://www.ons.gov.uk/economy/grossvalueaddedgva/timeseries/l4pp/wgdp) |
| D35.1 — Electricity generation and networks | 14.2 | KZW2 | [ONS WGDP](https://www.ons.gov.uk/economy/grossvalueaddedgva/timeseries/kzw2/wgdp) |
| D35.2-3 — Gas, steam and air conditioning | 4.3 | KZW3 | [ONS WGDP](https://www.ons.gov.uk/economy/grossvalueaddedgva/timeseries/kzw3/wgdp) |

D = 18.5 = 14.2 (D35.1) + 4.3 (D35.2–3). E = 11.6 = 3.6 + 3.6 + 4.2 + 0.2. Total national GDP weight is 1,000. The derived D+E selection is 30.1 / 1,000, not a published parent or current-price GVA value; no geometry changes proposed. For a map or mosaic, preserve explicit D vs E and separate contextual activities. [Machine-readable exact reconciliation](2026-12-27-wave-04-energy-economic-reconciliation.json) provides per-series revision, original metadata and timestamp.

## Industry interpretation and role partition

- **Energy & Utilities** is more truthful than treating the current Energy route as pure oil/gas or electricity; it includes National Grid, EDF, SSE, Octopus/Centrica/E.ON retail, upstream bp/Serica, regional networks, water and wastewater, infrastructure and regulator/system operator. The ecosystem is legitimately broader than the statistical host. Keep economic tessellation (D/E partitions and explicit contextual activities) separate from operational industry lenses.
- D35.1 includes electricity production/transmission/distribution/trading; D35.2–3 gas manufacture/distribution via mains and steam/AC supply. They are not mutually exclusive corporate directories. B06 extraction, C equipment production, engineering/IT/telecom and support from M/J/N may contribute to the same value chain without being D/E output. Group companies and licensees can overlap. The evidence does not justify individual enterprise SIC apportionment.
- E36 water, E37 sewerage, E38 waste and E39 remediation require coverage; United Utilities is one adjacent profile, not sector coverage. Water RCV vs network RAV vs cash capex vs contracted allowances have different bases. Ofgem/NESO institutional economics are not automatically D turnover, and NESO regulated pass-through is especially unsuitable for summing enterprise revenue. DCC communications and Kraken software belong in an enabling context, not automatic D classification.
- DESNZ [DUKES chapter 5, 2026](https://assets.publishing.service.gov.uk/media/6aba96e8997a4b2950ccf02c/DUKES_2026_Chapter_5.pdf) physical balance: 2025 UK generation 293.6 TWh; renewables 153.0, fossil 94.9, nuclear 35.9, calculated residual 9.8 TWh. UK demand 323 TWh separately. Renewable share 52.1%; low-carbon 64.3%. Do not equate demand or imports with generation; Do not assign these quantities to corporate market shares or use as GDP weights. Exact PDF locator and digest in source-manifest; the approved P6.1 sources remain independent.

## Reconciliations material to the economic/experience workstreams

1. Ofgem same-date formal RIIO-3 overview £28.7bn upfront (~£90bn wider) vs already-retained investor transcript £28.1bn (up to £100bn). Components price bases/scope/errata must be reconciled by Source owner, not averaged or silently replaced. Both are price-control funding envelopes, not achieved infrastructure investment. No change to existing display or Source.
2. SSE network capex adjusted for the SHET minority share, group reported capex, licensee allowable cost, RAV and forecast capex must remain five separate measures; National Gas and United Utilities similarly distinguish regulatory stock and cash flows.
3. Field five selected LDES projects total 1,600 MW and calculated 27.058 GWh on rounded final-table inputs; developer's June estimate 26.8 GWh differs. Record exact sources, no realised capacity/energy or new entitlement. 
4. Group figures global vs UK, Serica USD vs SSE/UU GBP vs global Ørsted DKK, conditional assets and ownership dates: do not sum or convert into UK GVA. P6.2 may independently review candidate reading flows; no runtime, buyer, opportunity or procurement assertions.
