"""Build a standalone local design review; no live writes or credentials.
Only original public Groe art and explicitly labelled historical examples.
"""
import argparse
import base64
from html import escape
from pathlib import Path

from cios.applications.flora import mundara_views
from tools.research.groe_factory_calibration import design_inventory

EXAMPLES = {
    "lloyds": dict(title="Interest income is a major driver of Lloyds earnings",
                   scope="Consolidated Group underlying net interest income · nine months ended 30 September 2026 and 2025",
                   values=[dict(value="£11,084m", label="2026"), dict(value="£10,106m", label="2025")],
                   note="Net interest income is interest earned less interest paid on the underlying reporting basis. Not statutory profit or technology investment.",
                   revision="ed140d8f092e26ee85895f5dd8ccd4176501188148984d3374edd43fffed3562"),
    "easyjet": dict(title="Passenger fares and additional services drive airline revenue",
                    scope="easyJet airline reporting segment · six months ended 31 March 2026",
                    values=[dict(value="£2,361m", label="Passenger revenue"), dict(value="£1,075m", label="Ancillary revenue")],
                    note="These are revenue streams from flying and additional services, not profit, UK-only activity or holidays revenue.",
                    revision="dfb0e779f299c031c2b69d543083ada43f1861a324e714c572e266c9e1975dc4"),
    "natwest": dict(title="How reported income becomes profit",
                    scope="NatWest consolidated Group · IFRS statutory · six months ended 30 June 2026",
                    values=[dict(value="£8,862m", label="Total income"), dict(value="£4,318m", label="Profit before tax")],
                    note="Fixed isolated proof over the existing public statement owner. Not a live eligibility or certification assertion.",
                    revision="NWG-EDGAR-2026-H1 and NWG-EDGAR-2026-H1-POSITION; exact retained revisions recorded by the comparison proof.")
}


def _example(slug):
    item = EXAMPLES.get(slug)
    if not item:
        return '<h2>What this enterprise does</h2><p>Role-specific design for evidence-backed economic and operating insight.</p><p class="callout">No comparable factual figures are bound to this prototype selection.</p>'
    cards = ''.join('<div class="metric"><strong>'+escape(v["value"])+'</strong><span>'+escape(v["label"])+'</span></div>' for v in item["values"])
    return ('<h2>'+escape(item["title"])+'</h2><p class="note">'+escape(item["scope"])+'</p><div class="metrics">'+cards+'</div><p>'+escape(item["note"])+'</p>'
            '<details class="source"><summary>Source and reporting scope</summary><p>'+escape(item["revision"])+'</p><p>'+escape(item["scope"])+'</p></details>')


def build(output: Path):
    rows = design_inventory()
    nav, sections = [], []
    current_industry = None
    for row in rows:
        if not row.get("artwork_registered"):
            raise ValueError("Missing reviewed art binding")
        image = "data:image/webp;base64," + base64.b64encode(mundara_views.artwork(row["art"])).decode()
        industry, slug = row["industry"], row["slug"]
        if industry != current_industry:
            current_industry = industry
            nav.append('<a href="#'+escape(industry)+'">'+escape(row["family"])+'</a>')
            group = [r for r in rows if r["industry"] == industry]
            links = ' · '.join('<a href="#'+escape(r["slug"])+'">'+escape(r["title"])+'</a>' for r in group)
            sections.append('<section class="industry-heading" id="'+escape(industry)+'"><h2>'+escape(row["family"])+'</h2><p>'+links+'</p></section>')
        stages = ''.join('<div class="stage"><span>'+escape(stage)+'</span><small>Evidence and accountability</small></div>' for stage in row["conceptual_stages"])
        questions = '<ul>'+''.join('<li>'+escape(q)+'</li>' for q in row["questions"])+'</ul>'
        base = "https://flora-current.onrender.com" + row["path"]
        holds = ""
        if row["disposition"].startswith("HOLD"):
            holds += '<p class="callout">Native family mapping needs review; existing route unchanged.</p>'
        if not row["economics_detail"]:
            holds += '<p class="note">Native dedicated economics detail not available; general Inside view is available.</p>'
        sections.append(f"""
<article class="preview" id="{escape(slug)}">
<div class="titlebar"><div><div class="smallcap">{escape(row['family'])}</div><h1>{escape(row['title'])}</h1></div><a class="back" href="#top">All industries</a></div>
<figure class="hero"><img src="{image}" alt="Conceptual {escape(row['family'])} illustration" loading="lazy">
<figcaption class="caption">Conceptual original Groe artwork · not a factual map of facilities</figcaption></figure>
<nav class="tabs" aria-label="{escape(row['title'])} views"><a href="#{escape(slug)}-landscape">Landscape</a><a href="#{escape(slug)}-inside">Inside</a><a href="#{escape(slug)}-forces">What’s changing</a></nav>
<div class="body"><section class="main" id="{escape(slug)}-landscape">
{_example(slug)}
<section class="section" id="{escape(slug)}-inside"><h2>Inside · how value is created</h2><p class="note">Conceptual operating mechanism — not an assertion of the actual enterprise estate.</p><div class="stages">{stages}</div></section>
<section class="section" id="{escape(slug)}-forces"><h2>What’s changing</h2><p>Questions to investigate — not established enterprise impacts or purchasing intentions.</p>{questions}</section>
</section><aside class="side"><h3>Owner design review</h3><p>Artwork, evidence scope and comprehension are reviewed independently of certification.</p>{holds}
<a class="link" href="{escape(base)}" target="_blank" rel="noopener">Native Landscape</a><br>
<a class="link" href="{escape(base)}?view=inside" target="_blank" rel="noopener">Native Inside</a><br>
<a class="link" href="{escape(base)}?view=forces" target="_blank" rel="noopener">Native Forces</a>
</aside></div></article>""")
    template = Path(__file__).resolve().parents[2] / "docs/flora-runtime/groe-factory-calibration/design-preview.html"
    body = template.read_text().replace("__NAV__", "".join(nav)).replace("__SECTIONS__", "".join(sections))
    output.write_text(body)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    build(parser.parse_args().output)
