# Mundara P5.3 — illustrated discovery and research activation

Owner iPad feedback following P5.2 (#793). Draft for owner review; no automatic merge/deployment.

## Connected journeys
- News `/` → interactive illustrated UK coverage map → one of six industry selections → dated eligible developments, the native industry and its connected reference enterprise. Banking/Aviation also link to eligible scoped profiles and the enterprise directory.
- Industry gallery `/mundara/uk` → two larger illustrated tiles per row → existing industry overview / Inside / What's changing / Enterprises. No visible search or filter controls; previously valid filtered URLs still work.
- Banking `/mundara/uk/banking?view=landscape&topic=enterprises` → NatWest, Barclays and Nationwide where their current evidence is eligible.
- Aviation `/mundara/uk/aviation?view=landscape&topic=enterprises` → British Airways and Heathrow where their current evidence is eligible.
- Each scoped profile has Overview, Inside and What's changing, current source disclosure, distinct analytical questions and native operating-mechanism links. It is not claimed to be a calibrated full Twin.

## Evidence and design decisions
- Reuse the approved UK map and existing illustrations. Map banners represent thematic industry coverage, not verified geographic locations. The approved geographic art is not edited. Scoped profiles explicitly use industry illustration, not company-specific facility imagery.
- Five additional connected profiles are eligible in the isolated release fixture: NatWest (three relationship disclosures and 11 typed financial lines), Barclays (one relationship disclosure), Nationwide (44 typed financial lines), British Airways (one relationship disclosure), Heathrow (two relationship disclosures). Typed financial lines are displayed with exact reporting basis, scope and period; no synthetic comparison or score.
- Five R3/R3.1 profiles (HSBC UK, Santander UK, Skipton, Allica, OakNorth) activate only when their current Source revision is available. They are not promoted into canonical Enterprise Models. Withdrawing a Source suppresses its factual view/eligible directory link.
- Monzo, Starling, Coventry Building Society, Ryanair, Jet2, Virgin Atlantic and Wizz Air remain named research candidates, not public profiles. No new research, source admission, canonical binding, pipeline qualification or new AI capability.
- No changes to six original reference paths, hot spots, source lifecycle implementation, protected sales tools or native commercial controls. Scoped profiles are not inserted into the private commercial selectors. Existing dated archive, story links, news preferences and private briefing remain available.

## Acceptance
- Native P5 route register remains 79 screens; new scoped routes are tested separately.
- `tests/test_mundara_p5_exploration.py`: includes News filter/invalid selector, illustrated gallery/legacy deep links, eligible profile views, protection and current/withdrawn Source regression.
- `tools/ci/test_mundara_p5_browser.py`: added Chromium and WebKit iPad portrait / landscape and desktop tests, covering the map filter → profile → Inside → Back, and the enlarged two-column gallery.
- Local environment could not download Playwright browser executables (CDN returned 403); hosted browser checks and physical iPad visual acceptance remain required.
- Historical `test_flora_mundara_explore.py` fails the same obsolete News assertion on unchanged P5.2; do not waive any new failures.
