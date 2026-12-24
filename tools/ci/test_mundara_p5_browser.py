"""P5 browser acceptance: actual navigation and safe local sensitivity, not screenshot parity."""
from http.server import ThreadingHTTPServer
from threading import Thread
from shutil import which

import pytest
from playwright.sync_api import sync_playwright
from cios.applications.flora.web.app import FloraWebHandler
from cios.applications.flora import mundara_p5 as p5

@pytest.mark.parametrize('engine',['chromium','webkit'])
def test_complete_explore_journey(engine,monkeypatch,tmp_path):
    monkeypatch.setenv('FLORA_DATA_DIR',str(tmp_path))
    monkeypatch.setenv('FLORA_AUTH_PROVIDER','local')
    with ThreadingHTTPServer(('127.0.0.1',0),FloraWebHandler) as server:
        Thread(target=server.serve_forever,daemon=True).start()
        base=f'http://127.0.0.1:{server.server_port}'
        try:
            with sync_playwright() as w:
                browser=getattr(w,engine).launch(**({'executable_path':which('chromium')} if engine=='chromium' and which('chromium') else {}))
                for width,height in ((768,1024),(820,1180),(1024,1366),(1194,834),(1366,1024),(1440,900),(390,844)):
                    context=browser.new_context(viewport={'width':width,'height':height},has_touch=width<1200)
                    page=context.new_page()
                    page.set_default_timeout(20000)
                    for path in p5.CALIBRATED:
                        route=p5.url(path,'inside')
                        assert page.goto(base+route,wait_until='domcontentloaded').status==200
                        assert page.locator('.p5-panorama img').evaluate('(i)=>i.decode().then(()=>i.naturalWidth>0)')
                        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(width,path)
                        assert page.get_by_role('link',name='Back a screen',exact=True).is_visible()
                        assert page.get_by_role('link',name='UK home',exact=True).is_visible()
                        first=next(iter(p5.DETAILS[path]))
                        page.locator('.p5-topics a[href="'+p5.url(path,'inside',first)+'"]').click()
                        assert 'topic='+first in page.url
                        assert page.locator('.p5-reading').is_visible()
                        page.locator('.p5-source > summary').click()
                        assert page.locator('.p5-source').get_attribute('open') is not None
                        page.locator('.p5-source > summary').click()
                        page.get_by_role('link',name='Back a screen',exact=True).click()
                        page.wait_for_url(base+route)
                        assert page.url==base+route
                    page.goto(base+p5.url(p5.LLOYDS,'inside','ai-value'))
                    page.locator('.p5-sensitivity input').first.fill('75')
                    assert page.locator('.p5-sensitivity output').inner_text()=='60'
                    page.locator('.p5-sensitivity input').first.fill('101')
                    assert 'within the stated bounds' in page.locator('.p5-sensitivity output').inner_text()
                    page.get_by_role('link',name='UK home',exact=True).click()
                    assert page.url.endswith('/mundara/uk?topic=economy')
                    # Fresh, direct link must have a deterministic semantic return.
                    direct=context.new_page()
                    direct.goto(base+p5.url(p5.EASYJET,'inside','turnaround'))
                    direct.get_by_role('link',name='Back a screen',exact=True).click()
                    direct.wait_for_url(base+p5.url(p5.EASYJET,'inside'))
                    assert direct.url==base+p5.url(p5.EASYJET,'inside')
                    context.close()
                browser.close()
        finally:
            server.shutdown()
