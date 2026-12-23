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
