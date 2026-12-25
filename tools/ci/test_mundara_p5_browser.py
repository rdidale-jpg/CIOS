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
                        page.locator('.p51-cards a[href="'+p5.url(path,'inside',first)+'"]').click()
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

def test_p51_connected_journeys(monkeypatch,tmp_path):
    from cios.applications.flora import mundara_p51 as p51
    import csv
    from pathlib import Path
    monkeypatch.setenv('FLORA_DATA_DIR',str(tmp_path))
    monkeypatch.setenv('FLORA_AUTH_PROVIDER','local')
    U,A,B,E,L=p5.ROOT,p5.AVIATION,p5.BANKING,p5.EASYJET,p5.LLOYDS
    def i(path,topic=None):return p5.url(path,'inside',topic)
    def f(path,topic=None):return p5.url(path,'forces',topic)
    def d(path):return p5.url(path,'landscape','enterprises')
    journeys=[
      [U,A,i(A),i(A,'airports'),i(A,'capacity-mechanism'),i(E,'turnaround'),i(E,'economics')],
      [i(A),i(A,'distribution'),d(A),E,i(E),i(E,'airline'),i(E,'holidays'),i(E,'economics')],
      [f(A,'environmental'),i(A,'fleet-maintenance'),i(A,'fuel-cost'),i(E,'technology-change'),i(E,'suppliers'),i(E,'dhl')],
      [U,B,i(B),i(B,'funding-lending'),i(L,'origination'),i(L,'retail'),i(L,'economics')],
      [i(B),i(B,'payments-settlement'),i(B,'risk-resilience'),i(B,'technology-ecosystem'),i(L,'technology-change'),i(L,'microsoft'),i(L,'ai-value'),i(L,'economics')],
      [i(B,'technology-ecosystem'),d(B),L,i(L),i(L,'commercial'),i(L,'insurance'),i(L,'leadership'),i(L,'technology-change'),i(L,'ai-value'),i(L,'economics'),i(L,'suppliers')],
    ]
    with ThreadingHTTPServer(('127.0.0.1',0),FloraWebHandler) as server:
      Thread(target=server.serve_forever,daemon=True).start()
      base=f'http://127.0.0.1:{server.server_port}'
      try:
       with sync_playwright() as w:
        browser=w.chromium.launch(**({'executable_path':which('chromium')} if which('chromium') else {}))
        page=browser.new_page(viewport={'width':1194,'height':834},has_touch=True)
        for journey in journeys:
          assert page.goto(base+journey[0],wait_until='domcontentloaded').status==200
          for route in journey[1:]:
            link=page.locator('main a[href="'+route+'"]').first
            if not link.count():
                link=page.locator('.p5-rail a[href="'+route+'"]').first
            assert link.count(),(page.url,route)
            link.click();page.wait_for_url(base+route)
            assert page.locator('main h1').count() or page.locator('main h2').count()
            source=page.locator('.p5-source > summary')
            if source.count():
                source.click();assert page.locator('.p5-source').get_attribute('open') is not None
                source.click()
          for route in reversed(journey[:-1]):
            page.get_by_role('link',name='Back a screen',exact=True).click()
            page.wait_for_url(base+route)
        # Verify all route classes at landscape size, including source nav and no clipping.
        records=list(csv.DictReader((Path(__file__).parents[2]/'docs/flora-runtime/mundara-p5/route-parity.csv').open()))
        for row in records:
          route=row['Native route/state'].split('#')[0]
          assert page.goto(base+route,wait_until='domcontentloaded').status==200
          assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),route
          assert page.locator('main').count()==1
          if route.startswith(U):
              assert page.locator('nav[aria-label="Perspectives"]').count()==1
        page.goto(base+'/mundara/editions?period=october&story=lloyds-investment')
        page.locator('main a[href="'+i(L,'economics')+'"]').click()
        page.get_by_role('link',name='Back a screen',exact=True).click()
        page.wait_for_url(base+'/mundara/editions?period=october&story=lloyds-investment')
        page.goto(base+i(L,'ai-value'))
        page.locator('.p5-sensitivity input').first.fill('0')
        assert page.locator('.p5-sensitivity output').inner_text()=='-15'
        browser.close()
      finally:server.shutdown()


@pytest.mark.parametrize('engine',['chromium','webkit'])
def test_p52_opening_viewports(engine,monkeypatch,tmp_path):
    """Native composition checks, not a substitute for physical iPad design review."""
    monkeypatch.setenv('FLORA_DATA_DIR',str(tmp_path))
    monkeypatch.setenv('FLORA_AUTH_PROVIDER','local')
    with ThreadingHTTPServer(('127.0.0.1',0),FloraWebHandler) as server:
        thread=Thread(target=server.serve_forever,daemon=True)
        thread.start()
        base=f'http://127.0.0.1:{server.server_port}'
        try:
            with sync_playwright() as w:
                browser=getattr(w,engine).launch(**({'executable_path':which('chromium')} if engine=='chromium' and which('chromium') else {}))
                for width,height in ((768,1024),(820,1180),(1024,768),(1194,834),(1366,1024)):
                    page=browser.new_page(viewport={'width':width,'height':height},has_touch=True)
                    routes=[p5.url(p5.ROOT,'landscape','economy'), *p5.CALIBRATED,
                            p5.url(p5.AVIATION,'landscape','enterprises'),p5.url(p5.BANKING,'landscape','enterprises'),
                            *[p5.url(path,'forces') for path in (p5.ROOT,*p5.CALIBRATED)]]
                    for route in routes:
                        assert page.goto(base+route,wait_until='domcontentloaded').status==200
                        hero=page.locator('.p51-lead')
                        assert hero.count()==1
                        image=hero.locator('img')
                        assert image.evaluate('(i)=>i.decode().then(()=>i.naturalWidth>0)')
                        assert image.bounding_box()['height']<=181,(width,route,image.bounding_box())
                        assert hero.bounding_box()['height']<300,(width,route,hero.bounding_box())
                        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(width,route)
                        assert page.locator('main').count()==1
                        if route in p5.CALIBRATED:
                            model=page.locator('.p51-stages').first
                            preview=page.locator('.p51-system-preview')
                            assert model.bounding_box()['y']<preview.bounding_box()['y']
                        if route==p5.EASYJET and page.locator('.p52-paired').count():
                            assert page.locator('.p52-paired').bounding_box()['y'] < height
                        if route==p5.url(p5.ROOT,'landscape','economy') and page.locator('.p52-output').count():
                            assert page.locator('.p52-output').bounding_box()['y'] < height
                    page.close()
                browser.close()
        finally:
            server.shutdown()
            thread.join()


@pytest.mark.parametrize('engine',['chromium','webkit'])
def test_owner_refinement_nav_recovery_and_rail(engine,monkeypatch,tmp_path):
    """Actual click and Back navigation at iPad sizes, with missing artwork."""
    monkeypatch.setenv('FLORA_DATA_DIR',str(tmp_path))
    monkeypatch.setenv('FLORA_AUTH_PROVIDER','local')
    with ThreadingHTTPServer(('127.0.0.1',0),FloraWebHandler) as server:
        thread=Thread(target=server.serve_forever,daemon=True)
        thread.start()
        base=f'http://127.0.0.1:{server.server_port}'
        try:
            with sync_playwright() as w:
                browser=getattr(w,engine).launch(**({'executable_path':which('chromium')} if engine=='chromium' and which('chromium') else {}))
                for width,height in ((820,1180),(1194,834),(1440,900)):
                    page=browser.new_page(viewport={'width':width,'height':height},has_touch=width<1200)
                    page.set_default_timeout(20000)
                    for path in (p5.ROOT,*p5.CALIBRATED):
                        origin=p5.url(path,'landscape','economy') if path==p5.ROOT else path
                        page.goto(base+origin,wait_until='domcontentloaded')
                        rail=page.locator('#p5-context')
                        before=rail.bounding_box()['height']
                        rail.get_by_role('link',name='Ask Mundara',exact=True).click()
                        assert page.locator('#p5-investigation').is_visible()
                        assert abs(rail.bounding_box()['height']-before)<=2
                        assert rail.locator('details.p5-ask').count()==0
                        page.locator('[data-p5-close-ask]').click()
                        assert not page.locator('#p5-investigation').is_visible()
                        for attempt in (0,1):
                            if attempt==1:page.route('**/mundara/art/**',lambda request:request.abort())
                            perspectives=rail.get_by_role('navigation',name='Perspectives')
                            positions=perspectives.locator('a').evaluate_all('(links)=>links.map(a=>{const r=a.getBoundingClientRect(),c=getComputedStyle(a);return r.left+parseFloat(c.paddingLeft)+parseFloat(c.borderLeftWidth)})')
                            assert max(positions)-min(positions)<=1,(path,width,positions)
                            perspectives.get_by_role('link',name="What's changing",exact=True).click()
                            page.wait_for_url(base+p5.url(path,'forces'),wait_until='domcontentloaded')
                            assert page.get_by_role('heading',name='External forces · PESTLE').is_visible()
                            assert perspectives.get_by_role('link',name="What's changing",exact=True).get_attribute('aria-current')=='page'
                            assert not page.locator('#p5-navigation-status').is_visible()
                            for factor in ('political','technological'):
                                route=p5.url(path,'forces',factor)
                                page.locator('main .p5-forces a[href="'+route+'"]').click()
                                page.wait_for_url(base+route,wait_until='domcontentloaded')
                                assert page.get_by_role('heading',name='How the force travels').is_visible()
                                page.locator('.p53-evidence-cue a').click()
                                assert page.locator('#p5-source').get_attribute('open') is not None
                                page.get_by_role('link',name='Back a screen',exact=True).click()
                                page.wait_for_url(base+p5.url(path,'forces'),wait_until='domcontentloaded')
                            page.go_back(wait_until='domcontentloaded')
                            # Semantic Back and browser history may restore different
                            # intermediate entries; explicitly verify return to the
                            # opening view by its native Overview/Economy link.
                            page.get_by_role('navigation',name='Perspectives').get_by_role('link',name='Economy' if path==p5.ROOT else 'Overview',exact=True).click()
                            page.wait_for_url(base+origin,wait_until='domcontentloaded')
                            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(path,width)
                            if attempt==1:page.unroute('**/mundara/art/**')
                    page.close()
                browser.close()
        finally:
            server.shutdown()
            thread.join()


@pytest.mark.parametrize('engine',['chromium','webkit'])
def test_owner_refinement_slow_force_navigation_can_cancel(engine,monkeypatch,tmp_path):
    from threading import Event
    monkeypatch.setenv('FLORA_DATA_DIR',str(tmp_path))
    monkeypatch.setenv('FLORA_AUTH_PROVIDER','local')
    slow=Event()
    release=Event()
    target=p5.url(p5.ROOT,'forces')

    class SlowFlora(FloraWebHandler):
        def do_GET(self):
            if self.path==target and slow.is_set():
                release.wait(20)
            try:
                super().do_GET()
            except (BrokenPipeError,ConnectionResetError):
                # Expected only if the user cancels the pending document.
                if not slow.is_set():raise

    with ThreadingHTTPServer(('127.0.0.1',0),SlowFlora) as server:
        thread=Thread(target=server.serve_forever,daemon=True)
        thread.start()
        base=f'http://127.0.0.1:{server.server_port}'
        try:
            with sync_playwright() as w:
                browser=getattr(w,engine).launch(**({'executable_path':which('chromium')} if engine=='chromium' and which('chromium') else {}))
                page=browser.new_page(viewport={'width':1194,'height':834},has_touch=True)
                origin=base+p5.url(p5.ROOT,'landscape','economy')
                page.goto(origin,wait_until='domcontentloaded')
                slow.set()
                # Locator actions auto-wait for pending document navigation in
                # both engines, even with no_wait_after. Observe the visible
                # old-document status via the browser's console and use real
                # pointer input while the server holds the next document.
                import json
                link=page.get_by_role('link',name="What's changing",exact=True).bounding_box()
                states=[]
                page.on('console',lambda message: states.append(message.text))
                page.evaluate("""() => {
                    const status=document.getElementById('p5-navigation-status');
                    const recovery=document.getElementById('p5-navigation-recovery');
                    const cancel=document.getElementById('p5-navigation-cancel');
                    let last='';
                    const report=()=>{
                        let state='hidden';
                        if(!status.hidden && status.getBoundingClientRect().width){
                            state='opening';
                            if(!recovery.hidden && cancel.getBoundingClientRect().width){
                                const r=cancel.getBoundingClientRect();
                                state='recoverable';
                                if(state!==last) console.log('p5-recovery '+JSON.stringify({
                                    x:r.x+r.width/2,y:r.y+r.height/2,
                                    message:document.getElementById('p5-navigation-message').textContent
                                }));
                            }
                        }
                        if(state!==last){console.log('p5-status '+state);last=state;}
                    };
                    new MutationObserver(()=>requestAnimationFrame(report)).observe(
                        status,{attributes:true,subtree:true,childList:true,characterData:true});
                    report();
                }""")
                with page.expect_console_message(predicate=lambda m:m.text.startswith('p5-recovery '),timeout=15000) as notice:
                    page.mouse.click(link['x']+link['width']/2,link['y']+link['height']/2)
                recovery=json.loads(notice.value.text.removeprefix('p5-recovery '))
                assert 'p5-status opening' in states
                assert 'longer than expected' in recovery['message']
                with page.expect_console_message(predicate=lambda m:m.text=='p5-status hidden',timeout=5000):
                    page.mouse.click(recovery['x'],recovery['y'])
                assert page.url==origin
                assert not page.locator('#p5-navigation-status').is_visible()
                slow.clear()
                release.set()
                page.get_by_role('link',name="What's changing",exact=True).click()
                page.wait_for_url(base+target,wait_until='domcontentloaded')
                assert page.get_by_role('heading',name='External forces · PESTLE').is_visible()
                assert not page.locator('#p5-navigation-status').is_visible()
                browser.close()
        finally:
            release.set()
            server.shutdown()
            thread.join()


@pytest.mark.parametrize('engine',['chromium','webkit'])
def test_p53_atlas_and_gallery_journey(engine,monkeypatch,tmp_path):
    monkeypatch.setenv('FLORA_DATA_DIR',str(tmp_path))
    monkeypatch.setenv('FLORA_AUTH_PROVIDER','local')
    with ThreadingHTTPServer(('127.0.0.1',0),FloraWebHandler) as server:
        Thread(target=server.serve_forever,daemon=True).start()
        base=f'http://127.0.0.1:{server.server_port}'
        try:
            with sync_playwright() as w:
                browser=getattr(w,engine).launch(**({'executable_path':which('chromium')} if engine=='chromium' and which('chromium') else {}))
                for width,height in ((820,1180),(1194,834),(1440,900)):
                    page=browser.new_page(viewport={'width':width,'height':height},has_touch=True)
                    assert page.goto(base+'/').status==200
                    atlas=page.locator('.p53-atlas-art img')
                    assert atlas.evaluate('i=>i.decode().then(()=>i.naturalWidth>0)')
                    assert atlas.bounding_box()['height']>350
                    page.locator('.p53-atlas-banners').get_by_role('link',name='Banking',exact=True).click()
                    assert 'industry=banking' in page.url
                    page.locator('.p53-profile-links').get_by_role('link',name='NatWest Group',exact=True).click()
                    assert page.get_by_role('heading',name='NatWest Group',exact=True).is_visible()
                    page.get_by_role('navigation',name='Perspectives').get_by_role('link',name='Inside',exact=True).click()
                    assert page.get_by_text('Conceptual sector model',exact=False).is_visible()
                    page.go_back()
                    assert page.url.endswith('/banking/natwest')
                    assert page.goto(base+p5.ROOT).status==200
                    cards=page.locator('.eng-industry-tile:not(.is-planned) img')
                    assert cards.count()==6
                    first,second=cards.nth(0).bounding_box(),cards.nth(1).bounding_box()
                    assert first['height']>140 and abs(first['y']-second['y'])<2,(width,first,second)
                    assert not page.get_by_label('Find an industry').count()
                    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
                    page.close()
                browser.close()
        finally:
            server.shutdown()
