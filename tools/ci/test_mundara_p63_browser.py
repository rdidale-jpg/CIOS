"""P6.3 native atlas browser journeys and tablet review captures."""
import os
from http.server import ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from shutil import which

import pytest
from playwright.sync_api import sync_playwright
from cios.applications.flora.web.app import FloraWebHandler


@pytest.mark.parametrize('engine',['chromium','webkit'])
def test_living_atlas_tablets(engine,monkeypatch,tmp_path):
    monkeypatch.setenv('FLORA_DATA_DIR',str(tmp_path))
    monkeypatch.setenv('FLORA_AUTH_PROVIDER','local')
    with ThreadingHTTPServer(('127.0.0.1',0),FloraWebHandler) as server:
        thread=Thread(target=server.serve_forever,daemon=True)
        thread.start()
        base=f'http://127.0.0.1:{server.server_port}'
        try:
            with sync_playwright() as w:
                options={'executable_path':which('chromium')} if engine=='chromium' and which('chromium') else {}
                browser=getattr(w,engine).launch(**options)
                for width,height in ((820,1180),(1194,834)):
                    page=browser.new_page(viewport={'width':width,'height':height},has_touch=True)
                    page.set_default_timeout(20000)
                    capture=os.environ.get('MUNDARA_PUBLIC_CAPTURE_DIR')
                    for name,route in (('world','/'),('banking','/mundara/editions?period=weekly&industry=banking'),('method','/mundara/how-mundara-knows'),('comparison','/mundara/compare')):
                        assert page.goto(base+route,wait_until='domcontentloaded').status==200
                        assert page.locator('main').count()==1
                        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(name,width)
                        if name in {'world','banking'}:
                            assert page.locator('.p54-atlas-art img').first.evaluate('(i)=>i.decode().then(()=>i.naturalWidth>0)')
                            assert page.locator('[data-atlas-industry]').count()==(6 if name=='world' else 1)
                            assert page.get_by_text('Browse the dated editions',exact=True).count()==1
                        if capture:
                            path=Path(capture);path.mkdir(parents=True,exist_ok=True)
                            page.screenshot(path=str(path/f'p63-{engine}-{width}x{height}-{name}.png'),full_page=True)
                    page.close()
                browser.close()
        finally:
            server.shutdown()
            thread.join()
