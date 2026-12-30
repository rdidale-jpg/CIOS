"""Static review for the standalone TD-3 studio; not native browser acceptance."""
import base64
from html.parser import HTMLParser
import re
from tools.research.groe_td3_studio import build, DATA, VIEWS


class Inventory(HTMLParser):
    def __init__(self, text):
        super().__init__(convert_charrefs=True)
        self.tags=[]
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))

    def select(self, tag=None, **attrs):
        return [a for t,a in self.tags if (tag is None or t==tag) and all(a.get(k)==v for k,v in attrs.items())]


def test_studio_core_and_assets(tmp_path):
    output=tmp_path/"studio.html"
    build(output)
    page=output.read_text()
    doc=Inventory(page)
    panels=[a for a in doc.select("article") if "panel" in a.get("class","").split()]
    assert len(panels)==len(DATA)*len(VIEWS)==16
    assert not doc.select("iframe")
    assert not any("src" in a for a in doc.select("script")+doc.select("img"))
    assert not doc.select("link",rel="stylesheet")
    ids=[a["id"] for a in doc.select() if "id" in a]
    assert len(ids)==len(set(ids))
    for a in doc.select("a"):
        if a.get("href","").startswith("#"):
            assert a["href"][1:] in ids
    assert all(a["for"] in ids for a in doc.select("label") if "for" in a)
    assert {a["id"] for a in doc.select("input") if "checked" in a}=={"lloyds","view-inside","design","panorama","show-provenance"}
    for s in DATA:
        for v in VIEWS:
            assert f'#{s}:checked~#view-{v}:checked~.shell .{s}-{v}{{display:grid}}' in page
    assets=re.findall(r'data:image/webp;base64,([^"]+)"',page)
    assert len(assets)==6
    for data in assets:
        decoded=base64.b64decode(data,validate=True)
        assert decoded[:4]==b"RIFF" and decoded[8:12]==b"WEBP"
    assert output.stat().st_size<3_500_000
    assert "__PANELS__" not in page
    assert len(doc.select("button",**{"class":"primary apply-title"}))==16
    assert len(doc.select("button",**{"class":"secondary export"}))==16


def test_scope_and_artwork_hold(tmp_path):
    output=tmp_path/"studio.html"
    build(output)
    page=output.read_text()
    def panel(s,v):
        return page.split(f'data-enterprise="{s}" data-view="{v}">',1)[1].split("</aside></article>",1)[0]
    assert panel("lloyds","inside").count('class="hotspot"')==3
    assert panel("easyjet","inside").count('class="hotspot"')==3
    for slug in ("natwest","british-airways"):
        assert 'class="hotspot"' not in panel(slug,"inside")
        assert "dedicated cutaway" in panel(slug,"inside")
    assert "£11,084m" in panel("lloyds","economics")
    assert "£2,361m" in panel("easyjet","economics")
    assert "£1,075m" in panel("easyjet","economics")
    assert "£8,862m" in panel("natwest","economics")
    assert "£4,318m" in panel("natwest","economics")
    ba=panel("british-airways","economics")
    assert "held" in ba and "£2,361m" not in ba and "£1,075m" not in ba
    assert "nine months ended 30 September 2026" in panel("lloyds","economics")
    assert "six months ended 31 March 2026" in panel("easyjet","economics")
    assert "six months ended 30 June 2026" in panel("natwest","economics")
