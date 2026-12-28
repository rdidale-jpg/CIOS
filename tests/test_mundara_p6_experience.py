"""P6 native hierarchy and presentation-side fail-closed acceptance."""
from decimal import Decimal as D
from html.parser import HTMLParser

import pytest

from cios.applications.flora import mundara_p5 as p5, mundara_p57 as p57
from cios.applications.flora import mundara_p6_experience as p6
from cios.applications.flora.mundara_navigation import visitor_link
from tests.test_mundara_p5_exploration import native_server
from tests.test_flora_mundara_explore import Links


class Regions(HTMLParser):
    def __init__(self, raw):
        super().__init__()
        self.ids = set()
        self.feed(raw.decode())

    def handle_starttag(self, tag, attrs):
        data = dict(attrs)
        if 'id' in data:
            self.ids.add(data['id'])


def test_p6_metric_readings_are_bound_to_displayed_metrics():
    item = p57.Overview('Heading', 'Explanation', (('2.0%', 'Net margin', 'forecast'),), 'Global airlines forecast')
    rendered = p57.strip(item)
    assert 'p6-metric-reading' in rendered
    assert '$2.00 of forecast net profit per $100 of revenue' in rendered
    assert 'CET1' not in rendered
    assert '$3.00 of forecast net profit' in p6.metric_explainer('Net margin','3.0%',scope='Global airlines forecast')
    assert p6.metric_explainer('Unknown metric') == ''
    assert 'p6-metric-reading' not in p57.strip(p57.Overview('No eligible figures','Scope'))


def test_p6_mosaic_area_guard_and_published_labels():
    # Artificial arithmetic fixture; production model must be supplied by
    # the independent projection owner, not assembled by the UI.
    source = {k:'test-only' for k in ('url','title','publisher','revision','locator','period','perimeter')}
    model = dict(title='Fixture',perimeter='Fixture',period='Test',
                 unit='% of test GVA',total=D('100.1'),source=source,
                 scope_note='Rounding test',
                 components=tuple(dict(label=label,value=value,share=value/D('100.1')*100)
                                  for label,value in (('A',D('42.6')),('B',D('19.3')),('C',D('38.2')))))
    rows = p6._component_rows(model)
    assert len(rows) == 3
    rectangles = p6.rectangles(rows)
    for row,x,y,w,h in rectangles:
        assert abs(w*h/D('10000')-row[1]/model['total']) < D('0.00000001')
    assert abs(sum(w*h for _,x,y,w,h in rectangles)-D('10000')) < D('0.00000001')
    output = p6.component_mosaic(model)
    assert '42.6%' in output and '100.1% of test GVA' in output
    assert 'Labels retain the reported percentages' in output
    assert output.count('data-component=') == 3
    assert p6.component_mosaic({**model,'total':D('100')}) == ''
    assert p6.component_mosaic({**model,'source':{}}) == ''
    invalid = tuple({**row,'share':D('0')} for row in model['components'])
    assert p6.component_mosaic({**model,'components':invalid}) == ''


def test_p6_all_industry_roles_and_native_journeys(native_server):
    # Six industry overviews and national economy maintain current numbers
    # and use a different reading composition from the enterprise directory.
    root = p5.ROOT
    for slug in ('banking','aviation','central-government','energy','technology','telecommunications'):
        path=root+'/'+slug
        status,overview=native_server(path)
        assert status==200
        assert overview.count(b'id="industry-structure"')==1
        assert overview.count(b'class="p6-metric-reading"')>=3
        assert b'Relationship to UK economic classifications' in overview
        assert b'data-enterprise=' not in overview
        status,inside=native_server(p5.url(path,'inside'))
        assert status==200
        assert inside.count(b'id="p6-activities"')==1
        assert inside.count(b'class="p58-role"')==4
        assert b'Conceptual' in inside or b'conceptual' in inside
        assert all(visitor_link(href) for href in Links(overview).hrefs+Links(inside).hrefs)
        group_links=[href for href in Links(overview).hrefs if '#p6-role-' in href]
        assert len(group_links)>=2
        assert all(link.split('#')[1] in Regions(inside).ids for link in group_links)
        assert p5.url(path,'landscape','enterprises') in Links(inside).hrefs
        if slug=='banking':
            assert b'Investment banking and advisory' in inside
            assert b'Debt purchasing and collection' in inside
        status,directory=native_server(p5.url(path,'landscape','enterprises'))
        assert status==200 and b'data-enterprise=' in directory
    status,economy=native_server(p5.url(root,'landscape','economy'))
    assert status==200
    assert economy.count(b'class="p6-metric-reading"')>=3
    assert b'class="p6-country-flow"' in economy
    for topic in ('flows','infrastructure'):
        href=p5.url(root,'inside',topic)
        assert href in Links(economy).hrefs
        assert native_server(href)[0]==200


def test_p71_scope_aware_banking_and_generic_explanations(native_server):
    status, body = native_server(p5.BANKING)
    assert status == 200
    for item in (b'14.1%', b'143%', b'15.9%', b'Ability to absorb losses',
                 '£14.10'.encode(), '£143'.encode(), b'Ability to meet short-term cash needs',
                 b'Profitability for shareholders', b'Q2 2026: 17.1%',
                 b'including overseas businesses'):
        assert item in body, item
    assert '£11.25'.encode() in p6.metric_explainer('CET1 capital ratio','11.25%').encode()
    assert '£157'.encode() in p6.metric_explainer('Liquidity coverage','157%').encode()
    assert 'forecast' not in p6.metric_explainer('Revenue',scope='UK bank')
    assert '$' not in p6.metric_explainer('Net margin','5.0%',scope='UK bank')
    assert not p57._industry_record('banking',()).stats
    assert p57._industry_record('banking',()).comparisons == ()


def test_hu_meaning_is_scope_bound_and_layered():
    from cios.applications.flora import mundara_human_understanding as hu
    assert '0.1 percentage points' in hu.mosaic_reading('parts per thousand of UK GDP output weight')
    assert 'cash value' in hu.mosaic_reading('parts per thousand of UK GDP output weight')
    assert '0.1 percentage points' not in hu.mosaic_reading('GBP million')
    assert hu.percentage_point_reading(D('17.1'), D('15.9')) == 'The reported ratio fell by 1.2 percentage points.'
    assert hu.percentage_point_reading(D('2'), D('2')) == 'The reported ratio did not change.'
    assert hu.percentage_point_reading(D('NaN'), D('1')) == ''
    assert '£48.9' in hu.currency_ratio_reading('lloyds', D('52.9'), D('48.9'))
    assert 'not a measure of cash flow or technology savings' in hu.currency_ratio_reading('lloyds', D('52.9'), D('48.9'))
    assert 'not airline profit or cash' in hu.currency_ratio_reading('easyjet', D('8.0'), D('9.0'))
    assert hu.currency_ratio_reading('unrecognised', D('8'), D('9')) == ''
    assert hu.stage_reading('unreviewed diagram', 'Funding') == ''
    assert 'new loans differ from balances' in hu.stage_reading('How the system creates value', 'Assets & origination')


def test_hu_native_calibration_meaning_and_context(native_server):
    # Existing public projection: do not substitute fixture-derived claims for missing evidence.
    for path, fragments in (
        (p5.BANKING, ('1.2 percentage points', 'not the cause of the change', 'Q3 2026', 'Bank of England major UK bank cohort')),
        (p5.AVIATION, ('$2.00 of forecast net profit per $100 of revenue', 'Global airlines; UK airport traffic is a separate population')),
        (p5.LLOYDS, ('six months to 30 June', 'underlying profit before tax (PBT)', 'not cash or statutory profit', 'Check divisional reporting basis and source', 'operating costs were about £48.9')),
        (p5.EASYJET, ('earnings before interest and tax', '£13.09', '£9.77', 'H1 FY26', 'Flight length also differs', 'Check the reported figures and source')),
    ):
        status, page = native_server(path)
        assert status == 200
        for text in fragments:
            assert text.encode() in page, (path,text)
        assert b'id="p5-source"' in page
        assert p5.url(path,'inside') in Links(page).hrefs
        assert all(visitor_link(href) for href in Links(page).hrefs)
        status, inside = native_server(p5.url(path,'inside'))
        assert status == 200 and b'class="p8-hu-stage"' in inside
        assert b'Conceptual operating model' in inside
        status, forces = native_server(p5.url(path,'forces'))
        assert status == 200 and b'not measured impacts or buying signals' in forces
        assert b'possible internal factors' in forces
