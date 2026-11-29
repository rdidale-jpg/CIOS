from argparse import ArgumentParser
from http.server import ThreadingHTTPServer
from threading import Thread
from pathlib import Path
from tempfile import TemporaryDirectory
import os, re, shutil
from playwright.sync_api import expect, sync_playwright
from cios.applications.flora.web.app import FloraWebHandler

parser = ArgumentParser(description='Run the Lloyds assessment browser journeys in an isolated app')
parser.add_argument('output', type=Path)
out = parser.parse_args().output
out.mkdir(parents=True, exist_ok=True)
main_view = {
    'landscape': ('.ll-market-view', '£500.859bn', 'Profit recovered faster than the cost base'),
    'inside': ('.ll-flow-map', 'Google Cloud collaborated on Envoy', 'One mortgage check sped up.'),
    'forces': ('.ll-change-map', '18 Mar 2027', 'Renewal and AI depend on running a reliable service'),
}

LANDSCAPE = (
    ('Overview', 'Helping Britain Prosper'),
    ('Purpose & Strategy', 'integrated financial services provider'),
    ('Businesses & Brands', 'Corporate & Institutional Banking'),
    ('Customers & Markets', '18.9%'),
    ('Financial Performance', 'remediation comparator'),
    ('Competitive Position', '£448.605bn'),
)


def check_landscape(page, device):
    assert page.goto('/enterprises/lloyds').status == 200
    nav = page.locator('#left').get_by_role('navigation', name='Landscape destinations')
    compact = page.locator('#left .le-compact')

    def select(name):
        if compact.is_visible() and not nav.is_visible():
            compact.click()
        return nav.get_by_role('link', name=name, exact=True)

    select('Overview')
    expect(nav.get_by_role('link')).to_have_count(6)
    assert nav.get_by_role('link').all_text_contents() == [label for label, _ in LANDSCAPE]
    main = page.locator('main')
    expect(main.get_by_role('navigation', name='Landscape destinations')).to_have_count(0)
    for label, reading in LANDSCAPE:
        selection = select(label)
        target = selection.get_attribute('href')
        if device == 'desktop':
            selection.focus()
            selection.press('Enter')
        else:
            selection.tap()
        expect(page).to_have_url(re.compile(re.escape(target) + '$'))
        expect(main.get_by_role('heading', name=label, exact=True, level=1)).to_be_visible()
        page.reload(wait_until='load')
        if compact.is_visible():
            expect(compact).to_contain_text(label)
            expect(compact).to_have_attribute('aria-expanded', 'false')
        expect(select(label)).to_have_attribute('aria-current', 'page')
        expect(main).to_contain_text(reading)
        expect(main.get_by_role('heading', name=label, exact=True, level=1)).to_be_visible()
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 2')
        page.screenshot(path=out / f'{device}-landscape-{label.lower().replace(" & ", "-").replace(" ", "-")}.jpg', quality=82)
    expect(main.locator('.ll-measured-position')).to_contain_text('13.6% CET1')
    expect(main.locator('.ll-measured-position')).to_contain_text('46.5% expense share')
    main.locator('.ll-measured-position a').click()
    expect(main.locator('#financial-evidence')).to_contain_text('NatWest Group plc')
    page.go_back()
    expect(main.get_by_role('heading', name='Competitive Position', level=1)).to_be_visible()
    select('Businesses & Brands').click()
    main.get_by_role('navigation', name='Explore brands').get_by_role('link', name='Scottish Widows').click()
    expect(main.get_by_role('heading', name='Scottish Widows', level=1)).to_be_visible()
    expect(main).to_contain_text('policy obligations')
    select('Customers & Markets').click()
    main.locator('.ll-landscape-reading').click()
    finding = main.locator('#landscape-interpretation')
    expect(finding).to_contain_text('higher share than in 2023')
    finding.locator('summary').click()
    expect(finding).to_contain_text('Counter-evidence')
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 2')
    select('Purpose & Strategy').click()
    main.get_by_role('link', name='How management is executing').click()
    assert 'stream=forces' in page.url
    expect(page.get_by_role('navigation', name='Landscape destinations')).to_have_count(0)
    page.go_back()
    expect(main.get_by_role('heading', name='Purpose & Strategy', level=1)).to_be_visible()


with TemporaryDirectory() as runtime, sync_playwright() as pw:
    os.environ.update(FLORA_DATA_DIR=runtime,FLORA_ENVIRONMENT='development',FLORA_AUTH_PROVIDER='local',FLORA_TRUST_PROXY_HEADERS='0')
    os.environ.pop('OPENAI_API_KEY',None)
    with ThreadingHTTPServer(('127.0.0.1',0),FloraWebHandler) as server:
        worker=Thread(target=server.serve_forever,daemon=True)
        worker.start()
        browser=pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox'])
        try:
            for name,w,h in [('desktop',1440,1000),('ipad-landscape',1366,1024),('ipad-portrait',1024,1366),('mobile',390,844)]:
                page=browser.new_page(base_url=f'http://127.0.0.1:{server.server_port}',viewport={'width':w,'height':h},has_touch=name!='desktop')
                check_landscape(page, name)
                for stream,focus in [('landscape','group'),('inside','operations'),('forces','markets')]:
                    route=f'/enterprises/lloyds?stream={stream}&focus={focus}'
                    assert page.goto(route).status==200
                    expect(page.locator('main > article').get_by_role('link',name='Inspect the executive assessment',exact=True)).to_be_visible()
                    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 2')
                    page.screenshot(path=out/f'{name}-{stream}-opening.jpg',quality=82)
                    selector, checked_copy, finding = main_view[stream]
                    expect(page.locator(selector)).to_contain_text(checked_copy)
                    card = page.locator('.ll-opening-read').get_by_role('link',name=finding)
                    expect(card).to_be_visible()
                    card.focus()
                    card.press('Enter')
                    assert '#finding-' in page.url
                    page.reload()
                    expect(page.locator(':target')).to_contain_text('Ask next')
                    page.go_back()
                    expect(page.locator(selector)).to_be_visible()
                    page.get_by_role('link',name='Inspect the executive assessment',exact=True).click()
                    expect(page.get_by_role('heading',name='Executive Intelligence Assessment')).to_be_visible()
                    page.locator('.ll-assessment summary').first.click()
                    expect(page.get_by_text('Ownership and history',exact=True)).to_be_visible()
                    first=page.locator('.ll-finding').first
                    first.locator('summary').click()
                    expect(first.get_by_text('Alternative explanation',exact=True)).to_be_visible()
                    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 2')
                    page.screenshot(path=out/f'{name}-{stream}-assessment.jpg',quality=82)
                    first.get_by_role('link').last.click()
                    assert 'detail=assessment' not in page.url
                    page.go_back()
                    expect(page.get_by_role('heading',name='Executive Intelligence Assessment')).to_be_visible()
                peer = '/enterprises/lloyds?stream=forces&focus=competition'
                assert page.goto(peer).status == 200
                expect(page.locator('.ll-peer-position')).to_contain_text('£500.859bn')
                expect(page.locator('.ll-peer-position')).to_contain_text('£448.605bn')
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 2')
                page.locator('.ll-peer-position').scroll_into_view_if_needed()
                page.screenshot(path=out/f'{name}-peer-position.jpg',quality=82)
                assert page.goto('/enterprises/lloyds?stream=forces&focus=analysis').status == 200
                swot = page.locator('.ll-assessed-swot')
                expect(swot.get_by_role('link')).to_have_count(4)
                swot.scroll_into_view_if_needed()
                page.screenshot(path=out/f'{name}-swot.jpg',quality=82)
                swot.get_by_role('link').first.click()
                expect(page.locator('#finding-commercial')).to_be_visible()
                assert page.goto('/enterprises/lloyds?stream=inside&focus=operations').status == 200
                lane = page.locator('.ll-flow-map').get_by_role('link', name='Transaction Banking')
                lane.tap() if name != 'desktop' else lane.click()
                reporting = page.locator('.v3-verified-line')
                expect(reporting).to_contain_text('Reports to')
                expect(reporting.get_by_role('link', name='Natasha Condon')).to_be_visible()
                boxes = [entry.bounding_box() for entry in reporting.locator(':scope > *').all()]
                assert all(boxes)
                for a, b in zip(boxes, boxes[1:]):
                    assert a['x'] + a['width'] <= b['x'] + 1 or a['y'] + a['height'] <= b['y'] + 1, boxes
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 2')
                reporting.scroll_into_view_if_needed()
                page.screenshot(path=out/f'{name}-transaction-banking.jpg',quality=82)
                if name == 'desktop':
                    page.emulate_media(media='print')
                    boxes = [entry.bounding_box() for entry in reporting.locator(':scope > *').all()]
                    assert all(a['y'] + a['height'] <= b['y'] + 1 for a, b in zip(boxes, boxes[1:]))
                    page.pdf(path=out/'desktop-transaction-banking-print.pdf', format='A4')
                page.close()
                print(name,'passed',flush=True)
        finally:
            browser.close()
            server.shutdown()
            worker.join(2)
