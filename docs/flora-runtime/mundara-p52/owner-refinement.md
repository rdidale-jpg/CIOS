# P5.2 — owner acceptance refinement (follow-up to #792)

Base: live main `b1d520eec2e3dc56ef6ae63dc4a5dc01b11b461d` (P5.2 intelligence-first, already deployed). This follow-up implements the owner commission against that version and the frozen P5.4 design. No new research, source releases, authority changes, AI services, or production deploy.

## Navigation diagnosis and correction

The hosted baseline is not a screenshot or synthetic HTTP-only claim. On 24 December 2026, a real desktop cloud Chromium click from UK Economy into What's changing took **10.48 s** to reach the new document/visible PESTLE heading. Browser Back restored Economy; the repeated click took **10.20 s**. Physical iPad/Safari intermittency is reported by the owner, not reproduced on a physical device here.

45 sequential hosted requests (15 root requests across three passes, 30 factor URLs) all returned 200; recorded first-byte elapsed includes connection and hosting overhead. See [all measurements](hosted-navigation-baseline.csv). No restart was induced: first-observed and subsequent requests are distinguished, not claimed as a true cold boot.

| What's changing | First observed TTFB | Repeat 1 | Repeat 2 | Local baseline → candidate render (cProfile, seconds) |
|---|---:|---:|---:|---:|
| UK | 13.924 | 13.061 | 15.150 | 10.352 → 0.407 |
| Aviation | 3.896 | 3.940 | 2.875 | 0.297 → 0.055 |
| Banking | 5.434 | 5.396 | 4.652 | 1.701 → 0.298 |
| easyJet | 2.186 | 2.721 | 2.090 | 0.025 → 0.014 |
| Lloyds | 7.706 | 5.525 | 6.040 | 2.688 → 0.446 |

Factor first bytes: 2.482–9.837 s, median 4.168 s. Health check: 3.058 s. Separate artwork requests: Aviation topics 491,556 bytes / 3.170 s total; Banking topics 511,472 bytes / 3.394 s; UK art 251,396 bytes / 3.556 s. These isolated transfer times include network overhead and do not establish image decode time on iPad. The delay precedes the HTML response, so artwork is not the principal cause; browser timing and first-byte timing are independent observations rather than an additive breakdown.

**Confirmed synchronous cause:** P5.2 built the unused legacy force composition while constructing the current one. UK index called `visual_v2.insight` 30 times and loaded and revalidated the macro context 25 times, including 50 validated assessment loads (16.4m profiled calls). UK factor pages also read all six lenses. Industry index did five separate assessment loads; Lloyds did six full owner-projection loads. Grouping only the required topics in a single fresh validated projection reduces the UK index to one macro validation/two assessment validations, and calibrated industry/Lloyds roots to one assessment load each. Economic UK detail reads only the existing economic basis. No cross-request cache or lifecycle bypass. Local timings are controlled comparative renderer samples, not promises for hosting. The candidate is not deployed: repeat hosted click measurements after owner authorises deployment.

Artwork uses the existing WebP assets with lazy/async decoding for non-critical illustrations and reserved tile geometry; replace eager CSS sprite backgrounds with the same lazily loaded cropped sheets. Native links remain native. A short-lived opening message transitions after eight seconds to Retry/Cancel on a still-visible previous page; native error pages and JavaScript-disabled links retain browser recovery. Back and page restoration reset stale status. No polling, full-page caching, or new service.

## Experience changes and affected screens

- Shared context rail on UK, six industries and enterprise route families: a consistent width and text origin, active indicator without indent shift, quieter dividers, separate Detail and Source disclosures, returning links retained. Public Ask Mundara opens an honest contextual panel in the reading area, not the rail; authorised requests retain their existing protected destination. No live answers or fake saving.
- UK, Aviation, Banking overviews: emphasise relevant approved illustration within a wider editorial lead; retain the GVA structure, scoped forecast figures/periods, borrowing chart, operating economics and links. Remove duplicate aviation forecast prose only where the eligible metric strip represents it, duplicate Inside and industry links. Economic diagram styling differs from operating maps. Existing easyJet and Lloyds large Inside maps and reporting comparisons remain.
- All 35 calibrated force routes (UK, Aviation/easyJet, Banking/Lloyds): one pressure index, evidence-qualified analytical SWOT where applicable, force → causal pathway → operating mechanism links and enterprise impact → scoped Sources & evidence → watch condition. Preserve every native edge; no redundant footer link to the same six factors. Distinguish reviewed UK public context from hypotheses and actual measurements. No unsupported capabilities or metrics.
- All other industries/enterprises inherit shared rail alignment, Ask and recovery; their data/compositions, News, permissions and commercial workspace are preserved.

## Review checks

Local tests: 7 P5 exploration tests including 79 registered states, 35 force states, all previously mapped edges, source withdrawal, direct anonymous/protected request controls, and fresh batching counts. 8 verified Factory tests cover authorised evidence and withdrawal. The older `test_flora_mundara_explore.py` still expects a News landing-page source summary (the deployed baseline already moved it into the story detail); it fails before this sprint's routes. No News design edit to satisfy that inherited assertion.

Hosted Chromium/WebKit tests include actual repeated perspective clicks, semantic/browser Back, missing artwork, scope links, rail text origins, panel opening/closing, and iPad portrait/landscape. The local Chromium wrapper lacks its executable and local WebKit binaries are unavailable; hosted tests are required. No physical iPad or candidate hosted timing is claimed. Owner design acceptance and deployment remain separate.
