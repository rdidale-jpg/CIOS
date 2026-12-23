"""Editorial Desk presentation shared by the four public calibration screens."""

STYLE = """
.ed-country{display:grid;grid-template-columns:1.4fr 1fr;isolation:isolate;background:#f3eee4;
border:1px solid #ded4c2;border-radius:14px;overflow:hidden;margin:0 0 1rem}
.ed-country-copy{padding:clamp(.7rem,1.3vw,1.05rem);align-self:center;min-width:0}
.ed-country h1,.ed-news-heading h1{margin:0;font-size:clamp(1.75rem,4vw,3.1rem);line-height:1.1}
.ed-country .warm-tabs{margin:.65rem 0 .25rem;padding:0;gap:.35rem;flex-wrap:wrap}
.ed-country .country-secondary{margin:0;padding:0}
.ed-country-art{position:relative;min-height:8rem}
.ed-country-art img{position:absolute;width:100%;height:100%;object-fit:cover;display:block}
.ed-news-heading{display:flex;justify-content:space-between;align-items:end;gap:.8rem;
border-bottom:1px solid #d9d0bf;padding-bottom:.75rem;margin-bottom:1rem}
.ed-news-heading p{margin:.35rem 0 0}
.ed-columns{display:grid;grid-template-columns:minmax(0,1.65fr) minmax(0,1fr);gap:clamp(.85rem,2vw,1.55rem);align-items:start}
.ed-columns>*,.ed-gallery #uk-explore .industry-cards>*{min-width:0}
.ed-rail{background:#f4efe5;border-top:3px solid #776849;padding:.8rem 1rem;border-radius:0 0 10px 10px}
.ed-rail h2,.ed-rail h3{margin:.3rem 0 .5rem}
.ed-rail article+article,.ed-ledger article+article{border-top:1px solid #d9d0bf}
.ed-ledger article,.ed-rail article{margin:0;padding:.75rem 0;background:transparent;border:0;border-radius:0}
.ed-ledger h2,.ed-news h2{margin:.35rem 0 .5rem}
.ed-feature{overflow:hidden;border-radius:10px;background:#e9e8dc}
.ed-feature img{display:block;width:100%;height:clamp(8rem,17vw,15rem);object-fit:cover}
.ed-feature-copy{padding:.8rem 1rem}
.ed-feature-copy p{margin:.55rem 0}
.ed-news-lead article{margin-bottom:.65rem}
.ed-news-lead article>details{margin-top:.6rem}
@media(min-width:900px){
.ed-feature{position:relative;isolation:isolate;display:grid;align-items:end;min-height:19rem}
.ed-feature img{position:absolute;height:100%;inset:0;z-index:-2}
.ed-feature::before{content:"";position:absolute;inset:0;z-index:-1;
background:linear-gradient(180deg,transparent 8%,#112d2380 38%,#112d23 93%)}
.ed-feature-copy{padding:3rem 1rem .65rem;color:#fffdf4;background:linear-gradient(transparent,#112d23e8 33%)}
.ed-feature-copy :is(h3,a){color:inherit}
}
.ed-news-lead h2,.ed-news-lead h3{font-size:clamp(1.35rem,2.8vw,2rem);line-height:1.15}
.ed-news .heat-diary{padding:.7rem .9rem;background:#f4efe5;border-top:1px solid #d9d0bf}
.ed-news .eng-edition-tabs{margin-top:.6rem}
.ed-news>details,.ed-gallery .planned-index{margin-top:1rem}
.ed-gallery #uk-explore .eng-gallery-toolbar{padding:.25rem 0;margin:.1rem 0 .4rem;display:flex;align-items:end;gap:.75rem;flex-wrap:wrap}
.ed-gallery #uk-explore .eng-gallery-toolbar h2{margin:0 auto 0 0}
.ed-gallery #uk-explore .eng-gallery-controls{margin:0;align-items:end}
.ed-gallery #uk-explore button{font:inherit;color:inherit;border:1px solid #b9c9b5;border-radius:5px;background:#e9efe4;padding:.3rem .55rem}
.ed-gallery #uk-explore summary{cursor:pointer}
.ed-gallery #uk-explore .gallery-status-heading{margin:.5rem 0;font-size:1rem}
.ed-gallery #uk-explore .industry-cards{grid-template-columns:repeat(3,minmax(0,1fr));gap:.7rem;margin:0}
.ed-gallery #uk-explore .eng-gallery-card{min-height:0;display:block;padding:0 0 .45rem}
.ed-gallery #uk-explore .eng-gallery-card>:not(img){margin:.28rem .65rem}
.ed-gallery #uk-explore .eng-gallery-card img.industry-art{margin:0;aspect-ratio:auto;height:clamp(68px,7.6vw,88px);width:100%;object-fit:cover;display:block}
.ed-gallery #uk-explore .eng-anchor{padding:.35rem .65rem;gap:.25rem}
.ed-gallery #uk-explore .eng-anchor span{font-size:.7rem}
@media(min-width:900px) and (max-height:900px){
.ed-gallery #uk-explore .eng-gallery-card img.industry-art{height:79px}
}
.ed-gallery #uk-explore .eng-gallery-card h3{font-size:clamp(1.05rem,6cqi,1.45rem)}
.ed-economy .metrics{margin-top:0}
.ed-economy .fiscal-chart{margin:.55rem 0}
.ed-economy .fiscal-chart .bars{list-style:none;margin:0;padding:0}
.ed-economy .fiscal-chart li{display:grid;grid-template-columns:2.4rem minmax(0,1fr) auto;align-items:center;gap:.4rem}
.ed-economy meter{width:100%}
.ed-timeline{padding-left:1.1rem}
.ed-timeline li{padding:0 0 .75rem .25rem}
.ed-timeline a{display:inline-block}
@media(max-width:720px){
.ed-columns{grid-template-columns:1fr}
.ed-gallery #uk-explore .industry-cards{grid-template-columns:repeat(2,minmax(0,1fr))}
}
@media(max-width:470px){
.ed-news-heading{align-items:start;flex-direction:column}
.ed-country{grid-template-columns:1fr}
.ed-country-art{order:-1;min-height:65px}
.ed-gallery #uk-explore .industry-cards{grid-template-columns:1fr}
}
"""


# The shared application shell applies to both visitor and authorised Mundara
# compositions. Public detail keeps the same cards and image assets.
P41_STYLE = """
.mast{position:sticky;top:0;z-index:20;max-width:none;min-height:52px;padding:6px clamp(12px,2vw,24px);
  background:#142d23;color:#fffdf5;border:0;box-shadow:0 1px 0 #345546}
.mast .brand{font-size:clamp(18px,2.5vw,25px);color:inherit;white-space:nowrap}
.mast .brand-strap{color:#d5e3d2;max-width:none;font-size:.72rem}
.mast nav{margin-left:auto;gap:4px;flex-wrap:wrap;align-items:center}
.mast nav a{color:inherit;padding:6px 9px;white-space:nowrap;font-size:.88rem}
.mast nav a[aria-current]{background:#dce7d4;color:#183a2a}
.mast a:focus-visible{outline-color:#f1ca87}
.frame{padding-top:10px}
.p41-context{padding:3px 0 7px;border-bottom:1px solid #c9d4c5;margin-bottom:9px}
.p41-subject{display:flex;gap:10px;align-items:center;min-width:0}
.p41-subject>img{width:64px;height:54px;flex:0 0 64px;object-fit:cover;border-radius:5px}
.p41-identity{flex:1;min-width:0}
.p41-context h1{font-size:clamp(1.45rem,3vw,2.2rem);line-height:1.12;margin:2px 0 0;text-wrap:balance}
.p41-crumbs{display:flex;flex-wrap:wrap;gap:2px 5px;font-size:.75rem;line-height:1.3;color:#516657}
.p41-context .country-secondary{margin:0;padding:0;font-size:.78rem;flex-shrink:0}
.p41-context .perspective,.p41-context .warm-tabs{margin:7px 0 0;padding:0;gap:5px;border:0;flex-wrap:wrap}
.p41-context :is(.perspective,.warm-tabs) a{padding:7px 10px;min-height:38px;text-decoration:none;display:inline-flex;
  align-items:center;background:transparent;border:1px solid transparent;border-radius:4px;line-height:1.15}
.p41-context :is(.perspective,.warm-tabs) a[aria-current]{background:#dce7d4;color:#244c3c;border-color:#b8ccb3}
.p41-context :is(.perspective,.warm-tabs) a:hover{border-color:#a9bba6}
.p41-context .p41-crumbs a{padding:0}
.p41-directory,.p41-force-grid,.p41-swot{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;margin:8px 0 18px}
.p41-directory>article,.p41-force-grid>article,.p41-swot>article{min-width:0;margin:0;padding:12px 14px}
.p41-force-grid>article{border-top:3px solid #78937a}
.p41-factor{color:#536b56;font-size:.74rem;font-weight:700;letter-spacing:.05em;margin:0 0 5px}
.p41-swot>article:nth-child(1),.p41-swot>article:nth-child(3){background:#e9efe3}
.p41-swot>article:nth-child(2),.p41-swot>article:nth-child(4){background:#f4ece0}
.p41-force details article{margin:8px 0;padding:10px;background:#f7f6ee}
.p41-metrics{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:8px;margin:10px 0}
.p41-metrics>div{padding:10px;background:#edf1e6;border-radius:4px;min-width:0}
.p41-metrics strong{display:block;font:1.45rem Georgia,serif}
.p41-news-list{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}
.p41-news-list article{background:#fffdf6;padding:12px;border:1px solid #d1dbcc;border-radius:5px;margin:0}
.p41-news-list time{display:block;color:#586e5c;font-size:.8rem;margin-bottom:5px}
.p41-news-list h3{font-size:1.3rem;line-height:1.18}
.p41-news-list p{margin:0 0 .5rem}
.skip:focus{z-index:30}
@media(max-width:760px){
 .mast .brand-strap{display:none}.mast nav{width:auto;order:0;margin-left:auto}
 .p41-context .country-secondary{max-width:130px;text-align:right;flex-shrink:1}
 .p41-subject>img{width:48px;height:48px;flex-basis:48px}
 .p41-context :is(.perspective,.warm-tabs) a{min-height:44px;padding:8px}
}
@media(max-width:520px){
 .mast{gap:4px 8px}.mast nav{width:100%;justify-content:flex-start;margin:0}
 .mast .brand{font-size:20px}.mast nav a{padding:6px 8px}
 .p41-directory,.p41-force-grid,.p41-swot,.p41-news-list{grid-template-columns:1fr}
 .p41-context .country-secondary{font-size:.72rem}
}
@media print{
 .mast{position:static;background:white;color:#172d22;box-shadow:none;min-height:0;padding:0}
 .mast .brand,.mast .brand-strap{color:#172d22}.p41-subject>img{width:42px;height:36px;flex-basis:42px}
 .p41-context h1{font-size:20pt}.p41-context .perspective a:not([aria-current]){display:none!important}
 .p41-force-grid article,.p41-swot article,.p41-directory article,.p41-news-list article{break-inside:avoid}
 .public-main article,.p41-force-grid,.p41-news-list{break-inside:auto}
}
/* P4.2: let intelligence, not repeated chrome or heavy boxes, lead. */
.free-surface .p41-context{padding:2px 0 6px;margin-bottom:5px}
.free-surface .p41-context .perspective,.free-surface .p41-context .warm-tabs{margin-top:5px}
.free-surface .p41-force-grid,.free-surface .p41-swot,.free-surface .p41-directory{gap:8px 18px}
.free-surface :is(.p41-force-grid,.p41-swot,.p41-directory)>article{
 background:transparent;border:0;border-top:1px solid #b6c6b4;border-radius:0;box-shadow:none;padding:12px 0}
.free-surface :is(.p41-force-grid,.p41-swot,.p41-directory)>article h3{
 font-size:clamp(1.13rem,1.7vw,1.45rem);line-height:1.2;margin:0 0 .5rem}
.free-surface .p41-force-grid article>p{margin:0 0 .55rem}
.free-surface .p41-news-list article{
 background:transparent;border:0;border-top:1px solid #b6c6b4;border-radius:0;box-shadow:none;padding:12px 0}
.free-surface .ed-gallery #uk-explore .eng-industry-tile{box-shadow:none}
.free-surface .ed-gallery #uk-explore .eng-gallery-toolbar{margin:0;padding:0}
.free-surface .ed-gallery #uk-explore .gallery-status-heading{margin:.6rem 0 .45rem;font-size:1.2rem}
@media print{
 .free-surface .p41-context{margin-bottom:3mm}
 .free-surface .p41-force-grid>article h3{font-size:14pt}
}
"""
