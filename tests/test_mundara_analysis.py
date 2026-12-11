from html.parser import HTMLParser
from urllib.parse import quote

from cios.applications.flora import mundara_experience as experience, visual_v2


class Document(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.elements = []
        self.feed(html)

    def handle_starttag(self, tag, attributes):
        self.elements.append((tag, dict(attributes)))


def test_scenario_comparison_uses_one_forecast_and_keeps_exact_context(tmp_path, monkeypatch):
    monkeypatch.setenv('FLORA_DATA_DIR', str(tmp_path))
    html = experience.workbench('/mundara/scenarios', '1.5', experience.GRID, 'landscape.investment')
    document = Document(html)
    controls = {attrs['name']: attrs['value'] for tag, attrs in document.elements if tag == 'input'}
    assert controls == {'context': experience.GRID, 'back': 'landscape.investment'}
    assert experience.GRID + '?view=landscape&topic=investment' in [
        attrs.get('href') for tag, attrs in document.elements if tag == 'a'
    ]
    assert [attrs['value'] for tag, attrs in document.elements if tag == 'meter'] == [
        '2.0', '1.5', '1.0', '0.5', '0.0',
    ]
    assert 'Global airlines, 2026 IATA June forecast' in html
    assert 'No selected company or industry forecast is implied' in html


def test_tools_reuse_sources_and_financial_routes(tmp_path, monkeypatch):
    monkeypatch.setenv('FLORA_DATA_DIR', str(tmp_path))
    document = Document(experience.tools(experience.GRID, 'landscape.investment'))
    ids = [attrs.get('id') for tag, attrs in document.elements if tag == 'details' and 'id' in attrs]
    assert ids == ['force-' + key for key in visual_v2.FACTORS]
    urls = [attrs.get('href') for tag, attrs in document.elements if tag == 'a']
    assert '/mundara/scenarios?context=' + quote(experience.GRID, safe='') + '&back=landscape.investment' in urls
    assert '/blueprint-import' in urls
    for item in (visual_v2.insight(key) for key in visual_v2.FACTORS):
        assert all(source['url'] in urls for source in item['sources'])
