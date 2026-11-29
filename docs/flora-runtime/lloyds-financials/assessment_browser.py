from argparse import ArgumentParser
from http.server import ThreadingHTTPServer
from threading import Thread
from pathlib import Path
from tempfile import TemporaryDirectory
import os, shutil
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
