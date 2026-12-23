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


# P4.3: one editorial visual language, scoped to anonymous/public presentation.
# The art belongs to the subject, not a detached thumbnail or a decorative card.
P43_STYLE = """
.free-surface{--ink:#203d37;--muted:#52665e;--bg:#f5f2eb;--panel:#fffdf8;--line:#d4d8ce}
.free-surface .frame{max-width:1198px;padding:10px clamp(12px,2vw,24px) 28px}
.free-surface .p41-context{padding:0;margin:0 0 14px;border-bottom:1px solid #c8d1c8}
.free-surface .p41-subject{position:relative;isolation:isolate;overflow:hidden;display:flex;
 align-items:center;min-height:104px;padding:14px clamp(16px,3vw,34px);
 border-radius:8px;background:#203d37;color:#fffdf4}
.free-surface .p41-subject>img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;
 object-position:center 51%;border-radius:0;z-index:-2}
.free-surface .p41-subject::before{content:"";position:absolute;inset:0;z-index:-1;
 background:linear-gradient(90deg,#17322bf5 0%,#17322bc9 34%,#17322b47 70%,#17322b16 100%)}
.free-surface .p41-identity{position:relative}
.free-surface .p41-context h1{font-size:clamp(1.65rem,3.5vw,2.75rem);line-height:1.1;color:inherit;
 text-shadow:0 1px 5px #17322b;text-wrap:pretty;margin:0}
.free-surface .p41-crumbs,.free-surface .p41-crumbs a{color:#fffdf4;text-decoration-color:#d4e7cd}
.free-surface .p41-crumbs{margin-bottom:5px}
.free-surface .p41-context :is(.perspective,.warm-tabs){margin:0;gap:3px 14px;align-items:stretch}
.free-surface .p41-context :is(.perspective,.warm-tabs) a{border:0;border-bottom:3px solid transparent;
 border-radius:0;padding:9px 9px 7px;font-size:14px;min-height:42px}
.free-surface .p41-context :is(.perspective,.warm-tabs) a[aria-current]{background:transparent;
 color:#1e5142;border-bottom-color:#397862}
.free-surface .p41-context :is(.perspective,.warm-tabs) a:hover{border-bottom-color:#a8b9ad}
.free-surface .public-main>section{margin-bottom:14px}
.free-surface .public-main>section>h2{margin-bottom:7px;font-size:clamp(1.4rem,2.3vw,1.8rem)}
.free-surface .public-main>section>p{margin-bottom:10px;color:#52665e}
.free-surface .public-main article{border-radius:7px;background:#fffdf8;border-color:#d9ded4}
.free-surface .public-main .p43-brief{background:#e6ede6;border-radius:8px;padding:15px 18px 17px;
 border-left:4px solid #397862;margin:0 0 18px}
.free-surface .public-main .p43-brief>h2{font-size:clamp(1.5rem,2.6vw,2rem);margin:0 0 4px}
.free-surface .p43-brief>p{font-size:.85rem;margin:0 0 10px}
.free-surface .p43-shifts{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:15px}
.free-surface .public-main .p43-shifts>article{padding:0 0 0 14px;margin:0;border:0;border-left:1px solid #a9bfae;
 border-radius:0;background:transparent;min-width:0}
.free-surface .public-main .p43-shifts>article:first-child{padding-left:0;border:0}
.free-surface .p43-shifts h3{font-size:clamp(1.15rem,1.8vw,1.45rem);margin:0 0 6px;line-height:1.16}
.free-surface .p43-shifts p{margin:0;line-height:1.43}
.free-surface .public-main .p43-brief>p.p43-reported{margin:11px 0 0;padding-top:8px;
 border-top:1px solid #a9bfae;color:#294b40;font-size:.83rem;line-height:1.4}
.free-surface .p43-pestle .p41-force-grid{grid-template-columns:repeat(3,minmax(0,1fr));gap:9px;margin:0 0 14px}
.free-surface .p43-pestle .p41-force-grid>article{background:#fffdf8;border:1px solid #d9ded4;
 border-top:3px solid #819c8c;border-radius:5px;padding:11px 13px}
.free-surface .p43-pestle .p41-force-grid>article>p{margin:0 0 5px;line-height:1.42}
.free-surface .p43-pestle .p41-force-grid>article h3{font-size:clamp(1.08rem,1.6vw,1.35rem);margin:0 0 6px}
.free-surface .p41-factor{font-size:.74rem;font-weight:750;letter-spacing:.035em;color:#42685a}
.free-surface .p43-gap{display:block;color:#80541f;font-size:.75rem;line-height:1.3}
.free-surface .p43-implications .p41-swot{gap:8px;margin:0 0 14px}
.free-surface .p43-implications .p41-swot>article{border-radius:5px;padding:10px 14px;border:0;
 border-left:4px solid #4d8971;background:#e3eee5}
.free-surface .p43-implications .p41-swot>article:nth-child(2){background:#f5ead5;border-color:#a97c3c}
.free-surface .p43-implications .p41-swot>article:nth-child(4){background:#f3e3df;border-color:#a15b50}
.free-surface .p43-implications .p41-swot>article h3{font-size:1.13rem;margin:0 0 5px}
.free-surface .p43-implications .p41-swot>article p{margin:0;line-height:1.42}
.free-surface .p43-outlook{border-top:1px solid #c5d0c8;padding:13px 0 0}
.free-surface .p43-outlook ul{margin:0;padding-left:19px}
.free-surface .p43-outlook li+li{margin-top:5px}
.free-surface .p43-country-outlook{display:grid;grid-template-columns:1.5fr 1fr;gap:16px;margin-bottom:12px}
.free-surface .p43-evidence{border-top:1px solid #c5d0c8;padding:12px 0;margin-top:14px}
.free-surface .p43-evidence>summary{font-weight:650;line-height:1.5;min-height:36px}
.free-surface .p43-evidence>section{border-top:1px solid #d6ddd2;padding:14px 0 0;margin-top:14px}
.free-surface .p43-evidence>section>h3{font-size:1.2rem}
.free-surface .public-main .model-sequence{gap:8px;margin-bottom:0}
.free-surface .model-sequence li,.free-surface .public-main .flow li{border-top:3px solid #759381;
 background:#e8efe8;border-radius:3px;color:#203d37}
.free-surface .public-main .metrics strong,.free-surface .public-main .p41-metrics strong{
 color:#285f52;font-size:clamp(1.6rem,3vw,2.2rem)}
.free-surface .p43-districts{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px 18px;
 list-style:none;padding:0!important;margin:0}
.free-surface .p43-districts li{padding:9px 0;border-top:1px solid #c6d2c9}
.free-surface .p43-districts p{margin:4px 0 0;font-size:.88rem}
.free-surface .ed-gallery #uk-explore .eng-gallery-card{padding-bottom:8px}
.free-surface .ed-gallery #uk-explore .eng-gallery-card img.industry-art{
 height:clamp(92px,11vw,145px);object-position:50% 49%}
.free-surface .ed-gallery #uk-explore .eng-gallery-card h3{font-size:clamp(1.12rem,2vw,1.45rem);line-height:1.12}
.free-surface .ed-gallery #uk-explore .eng-gallery-card p{font-size:.83rem;line-height:1.36}
.free-surface .ed-gallery #uk-explore .eng-domain-label{letter-spacing:.045em}
.free-surface .ed-gallery #uk-explore .eng-industry-tile{border-color:#d2d8cc;background:#fffdf8}
.free-surface .ed-news-heading{border-bottom:2px solid #729082;padding:10px 0 13px}
.free-surface .p41-news-list{gap:14px}
.free-surface .p41-news-list article{background:#fffdf8;border:1px solid #d9ded4;
 border-top:3px solid #819c8c;border-radius:6px;padding:14px 16px}
.free-surface .p41-news-list time{color:#536e63}
/* Keep implications beside external forces when the tablet is wide enough. */
.free-surface .p43-analysis>section>h2,.free-surface .p43-strategy>section>h2{
 font-size:clamp(1.4rem,2.3vw,1.8rem);margin-bottom:7px}
.free-surface .p43-analysis>section>p,.free-surface .p43-strategy>section>p{color:#52665e;margin-bottom:10px}
@media(min-width:1000px){
 .free-surface .p43-analysis{display:grid;grid-template-columns:minmax(0,1.6fr) minmax(0,1fr);gap:20px;align-items:start}
 .free-surface .p43-analysis .p41-force-grid{grid-template-columns:repeat(2,minmax(0,1fr))}
 .free-surface .p43-analysis .p41-swot>article{padding:10px 11px}
 .free-surface .p43-analysis .p41-swot>article h3{font-size:1.1rem}
}
@media(min-width:721px) and (max-height:900px){
 .free-surface .ed-gallery #uk-explore .eng-gallery-card img.industry-art{height:105px}
}
@media(max-width:720px){
 .free-surface .p41-subject{min-height:87px}
 .free-surface .p41-context :is(.perspective,.warm-tabs){gap:0 2px}
 .free-surface .p41-context :is(.perspective,.warm-tabs) a{min-height:44px;padding:7px 6px}
 .free-surface .p43-shifts,.free-surface .p43-country-outlook{grid-template-columns:1fr;gap:10px}
 .free-surface .public-main .p43-shifts>article{padding:10px 0 0;border-left:0;border-top:1px solid #a9bfae}
 .free-surface .public-main .p43-shifts>article:first-child{padding:0}
 .free-surface .p43-pestle .p41-force-grid{grid-template-columns:repeat(2,minmax(0,1fr))}
}
@media(max-width:480px){
 .free-surface .p41-context :is(.perspective,.warm-tabs) a{font-size:.85rem}
 .free-surface .p41-subject::before{background:linear-gradient(90deg,#17322bf5,#17322baf 68%,#17322b42)}
 .free-surface .p43-pestle .p41-force-grid,.free-surface .p43-districts{grid-template-columns:1fr}
 .free-surface .public-main .p43-brief{padding:13px 14px}
 .free-surface .ed-gallery #uk-explore .eng-gallery-card img.industry-art{height:135px}
}
@media print{
 .free-surface .p41-subject{min-height:0;background:white;color:#203d37;padding:0}
 .free-surface .p41-subject>img,.free-surface .p41-subject::before{display:none}
 .free-surface .p41-context h1{color:#203d37;text-shadow:none}
 .free-surface .p41-crumbs,.free-surface .p41-crumbs a{color:#203d37}
 .free-surface .p43-shifts>article,.free-surface .p41-force-grid>article,.free-surface .p41-swot>article{
 break-inside:avoid;print-color-adjust:exact;-webkit-print-color-adjust:exact}
}
"""
