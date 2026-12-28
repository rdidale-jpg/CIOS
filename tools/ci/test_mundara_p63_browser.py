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
                for width,height in ((820,1180),(1194,834),(1440,900)):
                    page=browser.new_page(viewport={'width':width,'height':height},has_touch=True)
                    page.set_default_timeout(20000)
                    capture=os.environ.get('MUNDARA_PUBLIC_CAPTURE_DIR')
                    for name,route in (('world','/'),('banking','/mundara/editions?period=weekly&industry=banking'),('method','/mundara/how-mundara-knows'),('comparison','/mundara/compare'),('banking-metrics','/mundara/uk/banking')):
                        assert page.goto(base+route,wait_until='domcontentloaded').status==200
                        assert page.locator('main').count()==1
                        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(name,width)
                        if name in {'world','banking'}:
                            assert page.locator('.p54-atlas-art img').first.evaluate('(i)=>i.decode().then(()=>i.naturalWidth>0)')
                            assert page.locator('[data-atlas-industry]').count()==(6 if name=='world' else 1)
                            assert page.locator('.p8-utility-shell').count()==0
                            assert page.get_by_role('heading',name='Insight Atlas',level=1).count()==1
                            if width>=1050:
                                box=page.locator('.p54-atlas-art img').bounding_box()
                                layout=page.locator('.p64-atlas-layout').bounding_box()
                                assert box['width']>=layout['width']*.63,(width,box,layout)
                            assert page.get_by_text('Browse the dated editions',exact=True).count()==1
                            assert page.locator('.atlas-overview-strip').get_by_text('evidence-backed profiles',exact=False).count()==1
                            assert page.locator('.atlas-overview-strip').get_by_text('detailed profiles',exact=False).count()==1
                            status=page.locator('.atlas-intro #twin-certification')
                            assert status.count()==1 and status.is_visible()
                            assert status.get_by_text('No certificates published yet',exact=True).is_visible()
                            seal=status.locator('[data-twin-certification-legend="true"]')
                            box=seal.bounding_box()
                            assert box and box['width']>=20 and box['height']>=20
                            assert status.locator('a').bounding_box()['height']>=44
                            assert page.get_by_text('Certification not assessed',exact=True).count()==0
                            assert page.locator('[data-twin-certification="certified"]').count()==0
                            if name=='world':
                                status.locator('a').click()
                                assert page.url.endswith('/mundara/how-mundara-knows#twin-certification')
                                assert page.get_by_role('heading',name='Twin certification',exact=True).is_visible()
                                page.go_back()
                                assert page.url==base+'/'

                            region=page.locator('#atlas-banking')
                            assert region.count()==1
                            region.get_by_text('Explore profiles and topics',exact=True).click()
                            assert region.locator('.atlas-depth-list a').count()>0
                            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
                            region.get_by_text('Explore profiles and topics',exact=True).click()
                            if name=='world':
                                page.get_by_role('navigation',name='Primary',exact=True).get_by_role('link',name='Explained',exact=True).click()
                                assert page.url.endswith('/mundara/how-mundara-knows')
                                assert page.get_by_role('heading',name='Explained',level=1).count()==1
                                page.go_back()
                                assert page.url==base+'/'
                                page.get_by_role('link',name='Explore membership',exact=True).click()
                                assert page.url==base+'/mundara/how-mundara-knows#membership'
                                assert page.get_by_role('heading',name='Explore membership',level=2).is_visible()
                                assert page.locator('main').count()==1
                                assert not page.locator('.p8-utility').is_visible()
                                assert not page.get_by_role('heading',name='Explained',level=1,include_hidden=True).is_visible()
                                cards=page.locator('[data-membership-plan]')
                                assert cards.count()==3
                                assert cards.locator('h3').all_text_contents()==['Free','Standard','Premium']
                                assert cards.locator('.p8-plan-price strong').all_text_contents()==['£0','£60','£120']
                                assert page.get_by_text('Not yet available for purchase',exact=True).count()==2
                                assert page.locator('main form').count()==0
                                boxes=[c.bounding_box() for c in cards.all()]
                                if width>880:
                                    assert all(abs(b['y']-boxes[0]['y'])<2 for b in boxes)
                                    assert boxes[0]['x']+boxes[0]['width']<=boxes[1]['x']+1
                                else:
                                    assert boxes[0]['y']+boxes[0]['height']<=boxes[1]['y']+1
                                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
                                if capture:
                                    path=Path(capture);path.mkdir(parents=True,exist_ok=True)
                                    page.screenshot(path=str(path/f'p63-{engine}-{width}x{height}-membership.png'),full_page=True)
                                page.get_by_role('link',name='Explore free',exact=True).click()
                                assert page.url==base+'/mundara/uk'
                                page.go_back()
                                assert page.url==base+'/mundara/how-mundara-knows#membership'
                                page.go_back()
                                assert page.url==base+'/'
                        brand=page.get_by_role('link',name='groe',exact=True)
                        assert brand.locator('.p8-mark').count()==1
                        assert brand.evaluate('(a)=>a.firstChild.textContent==="gr" && a.lastChild.textContent==="e"')
                        assert brand.evaluate('(a)=>getComputedStyle(a).color===getComputedStyle(a.closest(".mast")).color')
                        assert page.locator('.p8-account a').evaluate('(a)=>getComputedStyle(a).color===getComputedStyle(a.closest(".mast")).color')
                        nav=page.get_by_role('navigation',name='Primary',exact=True)
                        assert nav.locator('a').all_text_contents()==['Insight Atlas','Explore','Explained','Sign in']
                        assert nav.get_by_role('link',name='Explained',exact=True).count()==1
                        if name=='method':
                            assert nav.get_by_role('link',name='Explained',exact=True).get_attribute('aria-current')=='page'
                            assert page.get_by_role('heading',name='Explained',level=1).count()==1
                            art=page.locator('[data-p8-model] img')
                            assert art.count()==6
                            for img in art.all():
                                img.scroll_into_view_if_needed()
                                assert img.evaluate('i=>i.decode().then(()=>i.naturalWidth>0)')
                            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
                            page.get_by_role('link',name='The living Digital Twin',exact=True).click()
                            assert page.url.endswith('#twin')
                        if name=='banking-metrics':
                            cells=page.locator('.p57-executive .p6-metric-reading')
                            assert cells.count()==3
                            for meaning in ('Ability to absorb losses','Ability to meet short-term cash needs','Profitability for shareholders'):
                                assert cells.get_by_text(meaning,exact=False).count()==1
                            page.get_by_role('link',name='How this works',exact=True).click()
                            assert page.url.endswith('/mundara/how-mundara-knows#twin')
                            page.go_back()
                            assert page.url.endswith('/mundara/uk/banking')
                        if name=='comparison':
                            paths=page.locator('select[name="left"] option').evaluate_all('(opts)=>opts.map(o=>o.value).filter(Boolean)')
                            assert len(paths)>=2
                            # Choose the real registered eligible Banking readings if present.
                            banking=[v for v in paths if '/banking/' in v or 'lloyds' in v or 'barclays' in v]
                            pair=banking[:2] if len(banking)>=2 else paths[:2]
                            page.locator('select[name="left"]').select_option(pair[0])
                            page.locator('select[name="right"]').select_option(pair[1])
                            page.get_by_role('button',name='Compare',exact=True).click()
                            page.wait_for_url('**/mundara/compare?*')
                            assert page.locator('.atlas-owner-table .atlas-region').count()==2
                            assert page.get_by_text('No synthetic values fill gaps.',exact=False).count()==1
                        if capture:
                            path=Path(capture);path.mkdir(parents=True,exist_ok=True)
                            from tools.ci.test_mundara_a1_browser import prepare_public_capture
                            prepare_public_capture(page)
                            page.screenshot(path=str(path/f'p63-{engine}-{width}x{height}-{name}.png'),full_page=True)
                    page.close()
                browser.close()
        finally:
            server.shutdown()
            thread.join()


from tests.test_flora_security_repair_01b import authority
from tests.test_flora_auth2_655 import provider
from tests.test_mundara_colleague_alpha import actor


@pytest.mark.parametrize('engine',['chromium','webkit'])
@pytest.mark.real_security_boundary
def test_private_atlas_tablets(engine,actor,monkeypatch,tmp_path):
    """Isolated real authority plus existing provider contract; no live personal data."""
    from cios.applications.flora import mundara_atlas_private as private, mundara_experience as x
    import ssl
    import subprocess
    from cios.applications.flora.security_store import COOKIE
    from cios.applications.flora.security_web import CSRF_COOKIE
    with ThreadingHTTPServer(('127.0.0.1',0),FloraWebHandler) as server:
        key,crt=tmp_path/'atlas-key',tmp_path/'atlas-cert'
        subprocess.run(['openssl','req','-x509','-newkey','rsa:2048','-nodes',
                        '-subj','/CN=localhost','-keyout',str(key),'-out',str(crt),'-days','1'],
                       capture_output=True,check=True)
        tls=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        tls.load_cert_chain(crt,key)
        server.socket=tls.wrap_socket(server.socket,server_side=True)
        thread=Thread(target=server.serve_forever,daemon=True)
        thread.start()
        base=f'https://localhost:{server.server_port}'
        # Real same-origin POSTs from the test server; not a production origin change.
        monkeypatch.setenv('FLORA_PUBLIC_ORIGIN',base)
        try:
            with sync_playwright() as w:
                options={'executable_path':which('chromium')} if engine=='chromium' and which('chromium') else {}
                browser=getattr(w,engine).launch(**options)
                for width,height in ((820,1180),(1194,834)):
                    context=browser.new_context(viewport={'width':width,'height':height},has_touch=True,ignore_https_errors=True)
                    context.add_cookies([{'name':COOKIE,'value':actor[1],'url':base,'secure':True},
                                         {'name':CSRF_COOKIE,'value':actor[2],'url':base,'secure':True}])
                    page=context.new_page()
                    page.set_default_timeout(20000)
                    assert page.goto(base+private.PERSONAL,wait_until='domcontentloaded').status==200
                    if page.get_by_role('button',name='Enable private exploration tracking').count():
                        page.get_by_role('button',name='Enable private exploration tracking').click()
                        page.wait_for_url(base+private.PERSONAL)
                    assert page.goto(base+x.BANKING,wait_until='domcontentloaded').status==200
                    if page.get_by_role('button',name='Mark explored').count():
                        page.get_by_role('button',name='Mark explored').click()
                        page.wait_for_url(base+x.BANKING+'?view=landscape')
                    assert page.goto(base+'/',wait_until='domcontentloaded').status==200
                    assert page.locator('.atlas-explored').count()==1
                    for name,route in (('my-atlas',private.PERSONAL),('owner-atlas','/mundara/twins')):
                        assert page.goto(base+route,wait_until='domcontentloaded').status==200
                        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(name,width)
                        assert page.get_by_text('Research readiness and applicable schedules' if name=='owner-atlas' else 'My Intelligence Atlas',exact=True).count()
                        capture=os.environ.get('MUNDARA_PUBLIC_CAPTURE_DIR')
                        if capture:
                            path=Path(capture);path.mkdir(parents=True,exist_ok=True)
                            from tools.ci.test_mundara_a1_browser import prepare_public_capture
                            prepare_public_capture(page)
                            page.screenshot(path=str(path/f'p64-{engine}-{width}x{height}-{name}.png'),full_page=True)
                    context.close()
                browser.close()
        finally:
            server.shutdown()
            thread.join()
