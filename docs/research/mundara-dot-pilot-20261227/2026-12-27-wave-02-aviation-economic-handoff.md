# Commercial Aviation · economic mosaic research handoff · 27 Dec 2026

**Research only.** Direct originals of nine clean ONS WGDP series now confirm the 15 October 2026 release and 2024 annual rows. Earlier web-rendered 16 October 2025 vintage is retained separately in the machine-readable ledger, not combined. Exact original response digests, timestamps, publisher, year and locator are in [economic candidate ledger](2026-12-27-wave-02-aviation-economic-candidates.json). No Source decision inferred. The query-bearing ONS workbook hold is unchanged.

| Statistical scope | 2024 weight (parts per thousand UK output) | Series |
|---|---:|---|
| H — Transport and storage | 36.1 | [L4ON](https://www.ons.gov.uk/economy/grossvalueaddedgva/timeseries/l4on/wgdp) |
| H49 — Land transport and transport via pipelines | 13.8 | [KZX8](https://www.ons.gov.uk/economy/grossvalueaddedgva/timeseries/kzx8/wgdp) |
| H49.1–2 — Rail transport | 1.5 | [KZX9](https://www.ons.gov.uk/economy/grossvalueaddedgva/timeseries/kzx9/wgdp) |
| H49.3–5 — Other land transport and pipelines | 12.2 | [KZY2](https://www.ons.gov.uk/economy/grossvalueaddedgva/timeseries/kzy2/wgdp) |
| H50 — Water transport | 2.8 | [KZY3](https://www.ons.gov.uk/economy/grossvalueaddedgva/timeseries/kzy3/wgdp) |
| H51 — Air transport | 1.8 | [KZY4](https://www.ons.gov.uk/economy/grossvalueaddedgva/timeseries/kzy4/wgdp) |
| H52 — Warehousing and support activities for transportation | 12.4 | [KZY5](https://www.ons.gov.uk/economy/grossvalueaddedgva/timeseries/kzy5/wgdp) |
| H53 — Postal and courier activities | 5.3 | [KZY6](https://www.ons.gov.uk/economy/grossvalueaddedgva/timeseries/kzy6/wgdp) |
| Total — Total GDP output weight | 1000.0 | [L4PP](https://www.ons.gov.uk/economy/grossvalueaddedgva/timeseries/l4pp/wgdp) |

H divisions 49–53 sum exactly 36.1 at published rounding; H49 subparts rail 1.5 and other 12.2 sum 13.7 vs H49 13.8; do not add H49 and its children. H51/H = 4.986% using rounded weights, H51/total = 0.18%; not monetary GVA, turnover, nominal capacity, or all aviation activity. H52 is multi-modal warehousing/support, not a measure of airports alone. Weights use chained-volume GDP output approach; generic dataset description still mentions an earlier Blue Book, so methodology/vintage statement requires independent review. No inferred monetary conversion.

**P6.1 handoff:** seven originals (parent H, five direct divisions and economy denominator) match the exact draft #810 candidate's named batch digests; rail/other-land are separate not-batch candidates. PR #810 is unmerged in the observed repo; do not insert into the implementation, approve, or admit. The candidate batch has an independent exact merge-commit owner approval gate. This research is direct re-capture of the same official series, not independent corroboration. Current main P6 Aviation remains unweighted where required; preserve safe fallback.

## Ecosystem rather than one SIC division
- **Passenger/freight air operator** — statistical host H51; examples easyJet airline, BA, Ryanair, Virgin Atlantic, Jet2 airline (not holidays).
- **Airport, air navigation, ground handling, cargo support** — statistical host H52.23 can include airport/ATC and related services; H52 across all transport modes; no H52 allocation; examples Heathrow, Gatwick, Stansted, Luton, MAG, NATS, Menzies service roles; enterprise legal entity SIC not asserted.
- **Aircraft/engine design, manufacture and repair** — statistical host C30.3 manufacture; C33.16 repair and maintenance, with activity-specific handling; examples Rolls-Royce Civil Aero; Airbus/Boeing role; Lufthansa Technik UK and STS repair.
- **Tour operation, travel and brokerage** — statistical host N79 where applicable; brokerage classification verify separately; examples easyJet holidays, Jet2 holidays, Virgin Holidays; Air Charter Service brokerage/courier distinct; not assigned a SIC without evidence.
- **Fuel, utilities, leasing, finance and technology** — statistical host G/D/K/N/J and other hosts depending on actual activity; examples Fuel provider, aircraft lessor, travel distribution, data and digital suppliers; do not add full entity revenue or GVA.
- **Regulation and policy** — statistical host Regulatory remit; confirm institutional/official classification separately; examples CAA, DfT and Planning Inspectorate; no GVA assignment solely from role.
- Cargo airlines and cargo sales/orchestration (including IAG Cargo) must be reconciled to airline/group and handling activity; no additive corporate revenue or assumed legal classification.
- CAA regulator and NATS regulated/other activities require separate activity/geography classification. Regulated airport price/capex and RR global revenues are not industry GVA.
- **Recommendation:** retain Commercial Aviation as an ecosystem label; distinguish H51 statistical host, adjacent H52.23 air transport incidental services, aerospace production/MRO and enabling roles. Obtain comparable eligible official detailed partitions before weighting ancillary activity. No guessed split or double count.

GO independent economist/Source review; NO-GO runtime use, Source admission or deployment.
