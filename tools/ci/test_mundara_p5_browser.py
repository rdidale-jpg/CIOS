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
                        if route==p5.url(p5.ROOT,'landscape','economy'):
                            assert page.locator('.p54-econ-head').count()==1
                            assert page.locator('.p54-treemap').count()==1
                            executive=page.locator('.p57-executive')
                            assert executive.count()==1 and executive.locator('.p51-measures>div').count()==3
                            assert executive.bounding_box()['y'] < page.locator('.p54-treemap').bounding_box()['y']
                        elif 'topic=enterprises' in route:
                            assert page.locator('.p54-heading').count()==1
                            assert page.locator('.p54-gallery img').first.evaluate('(i)=>i.decode().then(()=>i.naturalWidth>0)')
                        else:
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
                        rail.get_by_role('link',name='Ask Groe',exact=True).click()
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
                    new MutationObserver(report).observe(
                        status,{attributes:true,subtree:true,childList:true,characterData:true});
                    report();
                }""")
                try:
                    with page.expect_console_message(predicate=lambda m:m.text.startswith('p5-recovery '),timeout=15000) as notice:
                        page.mouse.click(link['x']+link['width']/2,link['y']+link['height']/2)
                except Exception as error:
                    raise AssertionError(f'Navigation recovery not observed; browser states: {states}') from error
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
                    atlas=page.locator('.p54-atlas-art img')
                    assert atlas.evaluate('i=>i.decode().then(()=>i.naturalWidth>0)')
                    assert atlas.bounding_box()['height']>350
                    page.locator('.p54-map-labels').get_by_role('link',name='Banking',exact=True).click()
                    assert 'industry=banking' in page.url
                    page.locator('.p53-profile-links').get_by_role('link',name='NatWest Group',exact=True).click()
                    assert page.locator('.p54-profile h1').is_visible()
                    page.get_by_role('navigation',name='Perspectives').get_by_role('link',name='Inside',exact=True).click()
                    assert page.locator('.p54-art-lenses').is_visible()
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


@pytest.mark.parametrize('engine',['chromium','webkit'])
def test_p54_compositions_and_connected_controls(engine, monkeypatch, tmp_path):
    """Native editorial, financial and scoped operating interactions, not URL parity."""
    from cios.applications.flora import mundara_p53 as p53, mundara_p54 as p54, mundara_warm as warm
    from cios.applications.flora.mundara_fiscal import observations
    from cios.applications.flora import visual_v2
    monkeypatch.setenv('FLORA_DATA_DIR', str(tmp_path))
    monkeypatch.setenv('FLORA_AUTH_PROVIDER', 'local')
    fiscal=observations()
    expected_weights={r['sic']:r['weight_per_thousand'] for r in visual_v2.basis()['districts']}
    with ThreadingHTTPServer(('127.0.0.1',0),FloraWebHandler) as server:
        thread=Thread(target=server.serve_forever,daemon=True)
        thread.start()
        base=f'http://127.0.0.1:{server.server_port}'
        try:
            with sync_playwright() as w:
                browser=getattr(w,engine).launch(**({'executable_path':which('chromium')} if engine=='chromium' and which('chromium') else {}))
                for width,height in ((820,1180),(1194,834),(1440,900)):
                    page=browser.new_page(viewport={'width':width,'height':height},has_touch=True)
                    page.set_default_timeout(20000)
                    errors=[]
                    page.on('pageerror',lambda error:errors.append(str(error)))
                    def go(path):
                        assert page.goto(base+path,wait_until='domcontentloaded').status==200
                        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(path,width)
                    def follow(link,path):
                        link.click()
                        page.wait_for_url(base+path,wait_until='domcontentloaded')
                    go('/')
                    assert page.locator('.p54-desk img').count()==0
                    assert page.locator('.p54-featured h2').is_visible()
                    atlas=page.locator('.p54-atlas-art img')
                    assert atlas.evaluate('i=>i.decode().then(()=>i.naturalWidth>0)')
                    coverage=page.locator('.atlas-intro')
                    assert coverage.count()==1
                    assert page.get_by_role('navigation',name='Primary',exact=True).get_by_role('link',name='Explained',exact=True).is_visible()
                    assert page.locator('.p8-utility').count()==0
                    assert page.get_by_role('heading',name='Insight Atlas',level=1).count()==1
                    assert page.locator('.atlas-map-links').get_by_role('link',name='Compare enterprises').is_visible()
                    box=atlas.bounding_box()
                    coverage_box=coverage.bounding_box()
                    assert coverage_box['y']+coverage_box['height']<=box['y']+1,(width,box,coverage_box)
                    assert page.locator('.p54-map-labels .atlas-map-count').count()==6
                    assert box['width']>=min(470,width*.50),(width,box)
                    ratio=atlas.evaluate('i=>i.naturalWidth/i.naturalHeight')
                    assert abs(box['width']/box['height']-ratio)<.01
                    if width>=1050:
                        desk=page.locator('.p54-desk').bounding_box()
                        assert box['width']>desk['width']>=260,(width,box,desk)
                        layout=page.locator('.p64-atlas-layout').bounding_box()
                        assert box['width']>=layout['width']*.63,(width,box,layout)
                        assert box['x']+box['width']<desk['x']
                    hotspots=[h.bounding_box() for h in page.locator('.p54-map-labels a').all()]
                    for i,hot in enumerate(hotspots):
                        assert hot['x']>=box['x']-1 and hot['x']+hot['width']<=box['x']+box['width']+1
                        assert hot['y']>=box['y']-1 and hot['y']+hot['height']<=box['y']+box['height']+1
                        for other in hotspots[i+1:]:
                            assert (hot['x']+hot['width']<=other['x']+1 or other['x']+other['width']<=hot['x']+1
                                    or hot['y']+hot['height']<=other['y']+1 or other['y']+other['height']<=hot['y']+1), (width,hot,other)
                    taller=page.add_style_tag(content='.atlas-map-links{padding-bottom:80px!important}')
                    grown=atlas.bounding_box()
                    assert abs(grown['y']-box['y'])<=1 and abs(grown['height']-box['height'])<=1,(width,box,grown)
                    taller.evaluate('el=>el.remove()')
                    # Owner's Safari PDF showed the eligible values pushing these headlines
                    # into a one-character column. Require both readable blocks and links.
                    stories=page.locator('.p54-news-item.p54-compact:has(.p54-compact-stat)')
                    assert stories.count()>=2
                    assert stories.filter(has_text='Services led UK growth').count()==1
                    assert stories.filter(has_text='National Grid increased investment').count()==1
                    def readable_stories(*, printing=False):
                        for article in stories.all():
                            headline=article.locator(':scope > div').first
                            stat=article.locator('.p54-compact-stat')
                            outer, text_box, metric_box=(el.bounding_box() for el in (article,headline,stat))
                            assert text_box['width']>=min(196,outer['width']-24), (width,outer,text_box)
                            assert metric_box['x']+metric_box['width']<=outer['x']+outer['width']+1
                            stacked=metric_box['y']>=text_box['y']+text_box['height']-1
                            adjacent=metric_box['x']>=text_box['x']+text_box['width']-1
                            assert stacked or adjacent, (width,text_box,metric_box)
                            assert not printing or stacked, (width,text_box,metric_box)
                            assert headline.locator('h3 a').is_visible()
                            assert headline.locator('.p54-story-links a').is_visible()
                            assert stat.locator('.p54-headline-stat').is_visible()
                            assert stat.locator('small').is_visible()
                    readable_stories()
                    page.emulate_media(media='print')
                    readable_stories(printing=True)
                    page.emulate_media(media='screen')
                    labels=page.locator('.p54-map-labels a')
                    assert labels.count()==len(warm.GALLERY_TARGETS)
                    # P7.2 intentionally gives each hotspot a second visible line.
                    # Keep exact industry labels, targets and 44px touch areas;
                    # independently reconcile each count to the current eligible projection.
                    from cios.applications.flora import mundara_atlas as atlas_owner
                    names={key:title for key,title,*_ in warm._gallery_rows() if key in warm.GALLERY_TARGETS}
                    counts=atlas_owner.world(names,warm.GALLERY_TARGETS).map_counts
                    assert set(counts)==set(warm.GALLERY_TARGETS)
                    for key in warm.GALLERY_TARGETS:
                        route='/mundara/editions?period=weekly&industry='+key
                        label=labels.filter(has=page.locator('#atlas-map-count-'+key))
                        assert label.count()==1 and label.get_attribute('href')==route
                        chip=label.locator('.p55-map-chip')
                        name=chip.evaluate("el=>Array.from(el.childNodes).filter(n=>n.nodeType===Node.TEXT_NODE).map(n=>n.textContent).join('').trim()")
                        assert name==p54.ATLAS_LABELS[key]
                        count=chip.locator('small.atlas-map-count')
                        assert count.count()==1 and count.is_visible()
                        assert count.inner_text()==f'{counts[key][0]} profiles · {counts[key][1]} detailed'
                        assert label.get_attribute('aria-describedby')==count.get_attribute('id')
                        touch, visible=label.bounding_box(),chip.bounding_box()
                        assert touch['height']>=44 and touch['width']>=44,(engine,width,key,touch)
                        assert visible['height']<=100,(engine,width,key,touch,visible)
                        assert chip.locator('.p8-map-date').count()==1
                        assert visible['x']>=touch['x']-1 and visible['x']+visible['width']<=touch['x']+touch['width']+1
                        assert visible['y']>=touch['y']-1 and visible['y']+visible['height']<=touch['y']+touch['height']+1
                        # Check actual text line rectangles, not just the containing block.
                        # A compact chip must not cut off either label or count.
                        text_bounds=chip.evaluate("""el=>{
                            const outer=el.getBoundingClientRect();
                            const walker=document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
                            const rects=[];
                            while(walker.nextNode()){
                                if(!walker.currentNode.textContent.trim()) continue;
                                const range=document.createRange();
                                range.selectNodeContents(walker.currentNode);
                                for(const r of range.getClientRects()){
                                    if(r.width && r.height) rects.push({
                                        left:r.left-outer.left,top:r.top-outer.top,
                                        right:r.right-outer.right,bottom:r.bottom-outer.bottom
                                    });
                                }
                            }
                            return rects;
                        }""")
                        assert text_bounds and all(
                            r['left']>=-1 and r['top']>=-1 and
                            r['right']<=1 and r['bottom']<=1 for r in text_bounds
                        ),(engine,width,key,visible,text_bounds)
                    for key,(_,industry,_,enterprise,_) in warm.GALLERY_TARGETS.items():
                        route='/mundara/editions?period=weekly&industry='+key
                        anchor=page.locator('.p54-map-labels a[href="'+route+'"]')
                        follow(anchor,route)
                        assert page.locator('.p54-map-labels a[aria-current=page]').get_attribute('href')==route
                        assert page.locator('.p54-filter-context a[href="'+industry+'"]').count()
                        assert page.locator('.p54-filter-context a[href="'+enterprise+'"]').count()
                        assert page.locator('.p54-desk img').count()==0
                        if page.locator('.p54-news-item').count():
                            story=page.locator('.p54-news-item h2 a')
                            target=story.get_attribute('href')
                            assert target.startswith('/')
                            follow(story,target)
                            assert page.locator('main').is_visible()
                            page.go_back(wait_until='domcontentloaded')
                            assert page.url==base+route
                        else:
                            assert page.get_by_text('No eligible reviewed developments for this industry',exact=False).is_visible()
                        follow(page.locator('.p54-desk-head a[href="/"]'),'/')
                    for period,story in (('16-november','fiscal'),('weekly','gdp'),('previous','grid'),('october','lloyds-investment'),('october','airline')):
                        go('/mundara/editions?period='+period+'&story='+story)
                        assert page.locator('.p54-story h1').is_visible()
                        source=page.locator('.p54-story details').first
                        source.locator(':scope > summary').click()
                        assert source.get_attribute('open') is not None and source.locator('a').count()
                    go(p5.url(p5.ROOT,'landscape','economy'))
                    mosaic=page.locator('.p54-treemap')
                    assert mosaic.count()==1
                    national_head=page.locator('.p57-country-head')
                    national_art=national_head.locator('.p55-economy-panorama img')
                    assert national_art.count()==1
                    assert national_art.evaluate('i=>i.decode().then(()=>i.naturalWidth>0)')
                    headline=national_head.locator('h2').bounding_box()
                    artwork=national_art.bounding_box()
                    assert artwork['x']>headline['x'] and artwork['y']<headline['y']+headline['height']
                    readings=page.locator('.p57-executive .p6-metric-reading')
                    assert readings.count()==3 and all(r.is_visible() and r.inner_text().strip() for r in readings.all())
                    strip=page.locator('.p57-executive').bounding_box()
                    mosaic_box=mosaic.bounding_box()
                    assert strip['y']>=artwork['y']+artwork['height']-1
                    assert mosaic_box['y']>strip['y']+strip['height']-1
                    if width>850:
                        assert mosaic_box['y']<height, (width,height,mosaic_box)
                    data=mosaic.locator('button').evaluate_all("""bs=>bs.map(b=>({sic:b.dataset.p54Choice,weight:+b.dataset.weight,area:parseFloat(b.style.width)*parseFloat(b.style.height)/10000,bg:getComputedStyle(b).backgroundColor}))""")
                    assert {b['sic']:b['weight'] for b in data}==expected_weights
                    assert len({b['bg'] for b in data})>4
                    for tile in data:
                        assert abs(tile['area']-tile['weight']/sum(expected_weights.values()))<1e-6
                    accounts=page.locator('#national-accounts')
                    assert accounts.count()==1
                    accounts.locator('summary').click()
                    assert accounts.locator('tbody tr').count()==20
                    assert accounts.locator('tbody tr').evaluate_all("rows=>Object.fromEntries(rows.map(r=>[r.dataset.sic,Number(r.dataset.weight)]))")==expected_weights
                    for sector,target in (('H',p5.AVIATION),('K',p5.BANKING),('J',p5.ROOT+'/technology')):
                        assert accounts.locator('tr[data-sic="'+sector+'"] a[href="'+target+'"]').is_visible()
                    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
                    accounts.locator('summary').click()
                    for group in ('production','construction','agriculture','services'):
                        page.locator('.p54-group-key [data-p54-choice="'+group+'"]').click()
                        assert page.locator('.p54-detail[data-p54-panel="'+group+'"]').is_visible()
                    page.locator('.p54-treemap [data-p54-choice="K"]').click()
                    detail=page.locator('.p54-detail[data-p54-panel="K"]')
                    assert detail.is_visible() and detail.locator('a[href="'+p5.BANKING+'"]').count()
                    for key,(values,_) in fiscal.items():
                        page.locator('.p54-choice-bar [data-p54-choice="'+key+'"]').click()
                        chart=page.locator('[data-p54-panel="'+key+'"] .p54-chart-area')
                        assert chart.is_visible()
                        bars=chart.locator('button')
                        assert [float(v) for v in bars.evaluate_all("bs=>bs.map(b=>b.dataset.value)")]==[float(v) for v in values]
                        for index in (0,len(values)-1):
                            bar=bars.nth(index)
                            bar.click()
                            assert bar.get_attribute('aria-pressed')=='true'
                            year=bar.get_attribute('data-p54-choice')
                            assert page.locator('[data-p54-panel="'+key+'"] [data-p54-panel="'+year+'"]').is_visible()
                    follow(detail.locator('a[href="'+p5.BANKING+'"]'),p5.BANKING)
                    for parent,slugs,reference,role in ((p5.BANKING,('natwest','barclays','nationwide'),p5.LLOYDS,'Banks'),(p5.AVIATION,('british-airways','heathrow'),p5.EASYJET,'Airlines')):
                        go(parent)
                        directory=p5.url(parent,'landscape','enterprises')
                        follow(page.locator('nav[aria-label="Perspectives"] a[href="'+directory+'"]'),directory)
                        group=page.locator('.p54-role-group').filter(has=page.get_by_role('heading',name=role,exact=True))
                        assert group.locator('a[href="'+reference+'"]').count()==1
                        assert group.locator('a[href="'+parent+'/'+slugs[0]+'"]').count()==1
                        first=group.locator('a[href="'+reference+'"]').bounding_box()
                        second=group.locator('a[href="'+parent+'/'+slugs[0]+'"]').bounding_box()
                        assert abs(first['y']-second['y'])<2 and abs(first['width']-second['width'])<2,(width,first,second)
                        for slug in slugs:
                            path=parent+'/'+slug
                            go(directory)
                            follow(page.locator('.p54-gallery a[href="'+path+'"]'),path)
                            follow(page.get_by_role('link',name='Back a screen',exact=True),directory)
                            follow(page.locator('.p54-gallery a[href="'+path+'"]'),path)
                            assert page.locator('.p54-picture img').evaluate('i=>i.decode().then(()=>i.naturalWidth>0)')
                            assert page.locator('.p54-picture img').get_attribute('src').endswith('p54-'+slug)
                            assert page.locator('.p54-profile h1').is_visible()
                            perspectives=page.get_by_role('navigation',name='Perspectives')
                            follow(perspectives.get_by_role('link',name='Inside',exact=True),path+'?view=inside')
                            overlays=page.locator('.p54-art-lenses button')
                            assert overlays.count()==len(p54.LENSES[slug])
                            for i in range(overlays.count()):
                                overlay=overlays.nth(i)
                                overlay.click()
                                assert overlay.get_attribute('aria-pressed')=='true'
                                selected=page.locator('.p54-detail[data-p54-panel="lens-'+str(i)+'"]')
                                assert selected.is_visible() and selected.locator('a').count()
                                assert page.locator('.p54-model-node[aria-pressed=true]').count()==1
                            # Proposed lenses must be distinguishable from delivered scopes.
                            if slug in ('barclays','british-airways'):
                                assert page.locator('.p54-model-node.p54-proposed').count()==1
                            page.locator('#p5-source > summary').click()
                            assert page.locator('#p5-source').get_attribute('open') is not None
                            follow(perspectives.get_by_role('link',name="What's changing",exact=True),path+'?view=forces')
                            assert page.get_by_role('heading',name='External forces · PESTLE').is_visible()
                            assert page.get_by_role('heading',name='SWOT · analytical hypotheses').is_visible()
                            mechanism=page.get_by_role('link',name='Explore operating mechanism',exact=True).first
                            target=mechanism.get_attribute('href')
                            follow(mechanism,target)
                            assert target.startswith(parent+'?view=inside')
                            page.go_back(wait_until='domcontentloaded')
                            assert page.url==base+path+'?view=forces'
                            follow(perspectives.get_by_role('link',name='Overview',exact=True),path)
                            assert page.get_by_role('link',name='Back a screen',exact=True).get_attribute('href')==directory
                            follow(page.locator('.p54-native-row a[href="'+directory+'"]').first,directory)
                    assert not errors,errors
                    page.close()
                browser.close()
        finally:
            server.shutdown()
            thread.join()


@pytest.mark.parametrize('engine',['chromium','webkit'])
def test_p55_industry_watercolour_patchwork(engine, monkeypatch, tmp_path):
    """Actual tile selection, decoded artwork, equal areas and native routes."""
    from cios.applications.flora import mundara_p54 as p54
    monkeypatch.setenv('FLORA_DATA_DIR', str(tmp_path))
    monkeypatch.setenv('FLORA_AUTH_PROVIDER', 'local')
    with ThreadingHTTPServer(('127.0.0.1',0),FloraWebHandler) as server:
        thread=Thread(target=server.serve_forever,daemon=True)
        thread.start()
        base=f'http://127.0.0.1:{server.server_port}'
        try:
            with sync_playwright() as w:
                browser=getattr(w,engine).launch(**({'executable_path':which('chromium')} if engine=='chromium' and which('chromium') else {}))
                for width,height in ((820,1180),(1194,834),(1440,900),(390,844)):
                    page=browser.new_page(viewport={'width':width,'height':height},has_touch=True)
                    page.set_default_timeout(20000)
                    errors=[]
                    page.on('pageerror',lambda error:errors.append(str(error)))
                    for path,roles in p54.ROLE_MOSAICS.items():
                        assert page.goto(base+path,wait_until='domcontentloaded').status==200
                        executive=page.locator('.p57-executive')
                        assert executive.count()==1 and executive.locator('.p51-measures>div').count()==3,(path,width)
                        readings=executive.locator('.p6-metric-reading')
                        assert readings.count()==3 and all(r.is_visible() and r.inner_text().strip() for r in readings.all()),(path,width)
                        structure=page.locator('#industry-structure.p6-structure')
                        assert structure.count()==1,(path,width)
                        partition=structure.locator('.p6-composition[data-p6-composition="proportional"]')
                        fallback=structure.locator('.p6-no-composition')
                        assert partition.count()+fallback.count()==1,(path,width)
                        if partition.count():
                            tiles=partition.locator('.p6-component-tile[data-value][data-share]')
                            shares=tiles.evaluate_all('nodes=>nodes.map(n=>Number(n.dataset.share))')
                            assert len(shares)>=2 and min(shares)>0 and abs(sum(shares)-100)<0.2,(path,shares)
                        assert structure.locator('.p6-structure-role').count()>0,(path,width)
                        assert page.locator('.p51-lead').count()==1
                        assert page.locator('.p51-lead img').evaluate('i=>i.decode().then(()=>i.naturalWidth>0)')
                        if width >= 820:
                            assert executive.bounding_box()['y'] < height,(path,width)
                        if width in (820,1194):
                            proof=executive.locator('.p57-proof')
                            # Aviation retains the existing nested source/reasoning
                            # disclosure; target the outer control, not its descendants.
                            summary=proof.locator(':scope > summary')
                            assert summary.count()==1
                            assert summary.inner_text()=='Sources, periods and reporting basis'
                            summary.click()
                            assert proof.get_attribute('open') is not None
                            for nested in proof.locator('details > summary').all():
                                if nested.is_visible() and nested.locator('..').get_attribute('open') is None:
                                    nested.click()
                            assert proof.locator('a:visible').count() >= 1
                            summary.click()
                            assert proof.get_attribute('open') is None
                        patch=page.locator('.p54-role-patchwork')
                        assert executive.bounding_box()['y'] < patch.bounding_box()['y']
                        tiles=patch.locator('button.p54-role-tile')
                        assert patch.count()==1 and tiles.count()==4,(path,width)
                        assert patch.get_by_text('Operating roles · equal-sized tiles, not market shares.',exact=True).count()==1
                        boxes=[tile.bounding_box() for tile in tiles.all()]
                        assert all(box and abs(box['width']-boxes[0]['width'])<=1 and abs(box['height']-boxes[0]['height'])<=1 for box in boxes)
                        for index,(label,_,topic) in enumerate(roles):
                            tile=tiles.nth(index)
                            tile.click()
                            assert tile.locator('img').evaluate('i=>i.decode().then(()=>i.naturalWidth===439)')
                            assert tile.get_attribute('aria-pressed')=='true'
                            assert patch.locator('button[aria-pressed=true]').count()==1
                            detail=patch.locator(f'[data-p54-panel="role-{index}"]')
                            assert detail.is_visible() and detail.get_by_role('heading',name=label,exact=True).count()==1
                            assert detail.get_by_role('link',name='Explore inside').get_attribute('href')==p5.url(path,'inside',topic)
                        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(path,width)
                        assert page.locator('main').count()==1 and not errors
                        if width in (820,1194):
                            # Actual end-to-end path from the selected operating role
                            # into its directory, reference profile and perspectives.
                            from cios.applications.flora import mundara_p41 as p41
                            directory=p5.url(path,'landscape','enterprises')
                            assert detail.get_by_role('link',name='Explore enterprises').get_attribute('href')==directory
                            detail.get_by_role('link',name='Explore enterprises').click()
                            page.wait_for_url(base+directory)
                            anchor=path+'/'+p41.ANCHORS[path.rsplit('/',1)[-1]][0]
                            page.locator('.p54-gallery a[href="'+anchor+'"]').click()
                            page.wait_for_url(base+anchor)
                            brief=page.locator('#intelligence-brief')
                            assert brief.count()==1
                            coverage=brief.locator('.p56-brief-coverage summary')
                            if coverage.count():
                                coverage.click()
                                assert brief.locator('.p56-brief-coverage').get_attribute('open') is not None
                            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(anchor,width)
                            for view in ('inside','forces'):
                                route=p5.url(anchor,view)
                                page.locator('nav[aria-label="Perspectives"] a[href="'+route+'"]').click()
                                page.wait_for_url(base+route)
                                assert page.get_by_role('link',name='Back a screen',exact=True).is_visible()
                                assert page.get_by_role('link',name='UK home',exact=True).is_visible()
                                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(route,width)
                            page.get_by_role('link',name='UK home',exact=True).click()
                            page.wait_for_url(base+p5.url(p5.ROOT,'landscape','economy'))
                            assert not errors
                            inside=p5.url(path,'inside')
                            assert page.goto(base+inside,wait_until='domcontentloaded').status==200
                            ecosystem=page.locator('.p54-p58-ecosystem')
                            assert ecosystem.count()==1 and ecosystem.locator('.p58-role').count()==4
                            activities=page.locator('#p6-activities')
                            assert activities.count()==1 and activities.locator('.p6-activity-group').count()>0,(path,width)
                            if path==p5.BANKING:
                                assert 'Investment banking' in activities.inner_text()
                            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(inside,width)
                            contributor=ecosystem.locator('.p58-contributors a').first
                            assert contributor.is_visible()
                            route=contributor.get_attribute('href')
                            contributor.click()
                            page.wait_for_url(base+route)
                            assert page.get_by_role('link',name='Back a screen',exact=True).is_visible()
                            assert not errors
                    page.close()
                browser.close()
        finally:
            server.shutdown()
            thread.join()


@pytest.mark.parametrize('engine',['chromium','webkit'])
def test_p59_admitted_coverage_tablet_journey(engine, monkeypatch, tmp_path):
    """Exercise the admitted scoped route in both owner iPad orientations."""
    import json
    from cios.applications.flora import mundara_p59_evidence as evidence
    from cios.applications.flora.mundara_twin_evidence import _RELEASE_REVISIONS
    from tests.test_mundara_intelligence_delivery import owned
    monkeypatch.setenv('FLORA_DATA_DIR', str(tmp_path))
    monkeypatch.setenv('FLORA_AUTH_PROVIDER', 'local')
    rows = json.loads(_RELEASE_REVISIONS.read_text())['revisions']
    rows += [{'url': doc[1], 'sha256': doc[6], 'lifecycle':'current'}
             for doc in evidence.DOCUMENTS.values()]
    owned(rows)
    with ThreadingHTTPServer(('127.0.0.1',0),FloraWebHandler) as server:
        thread = Thread(target=server.serve_forever,daemon=True)
        thread.start()
        base = f'http://127.0.0.1:{server.server_port}'
        try:
            with sync_playwright() as w:
                browser = getattr(w,engine).launch(**({'executable_path':which('chromium')} if engine=='chromium' and which('chromium') else {}))
                for width,height in ((820,1180),(1194,834)):
                    page = browser.new_page(viewport={'width':width,'height':height},has_touch=True)
                    page.set_default_timeout(20000)
                    errors = []
                    page.on('pageerror',lambda error:errors.append(str(error)))
                    for industry,slug in (('banking','monzo'),('aviation','ryanair'),
                            ('central-government','dvla'),('energy','sse'),('telecommunications','pxc')):
                        parent = p5.ROOT+'/'+industry
                        route = parent+'/'+slug
                        directory = p5.url(parent,'landscape','enterprises')
                        assert page.goto(base+directory,wait_until='domcontentloaded').status == 200
                        card = page.locator('.p54-gallery a[href="'+route+'"]')
                        assert card.count()==1 and card.is_visible()
                        card.click()
                        page.wait_for_url(base+route)
                        proof = page.locator('details.p53-source-line').first
                        proof.locator('summary').click()
                        assert proof.get_by_text('Reviewed revision',exact=False).is_visible()
                        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(route,width)
                        for view in ('inside','forces'):
                            target = p5.url(route,view)
                            page.locator('nav[aria-label="Perspectives"] a[href="'+target+'"]').click()
                            page.wait_for_url(base+target)
                            assert page.get_by_role('link',name='Back a screen',exact=True).is_visible()
                            assert page.get_by_role('link',name='UK home',exact=True).is_visible()
                            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(target,width)
                        assert not errors,errors
                    page.close()
                browser.close()
        finally:
            server.shutdown()
            thread.join()


@pytest.mark.parametrize('engine',['chromium','webkit'])
def test_p510_ecosystem_roles_tablet_journey(engine, monkeypatch, tmp_path):
    """Exercise the admitted scoped route in both owner iPad orientations."""
    import json
    from cios.applications.flora import mundara_p510_evidence as evidence
    from cios.applications.flora.mundara_twin_evidence import _RELEASE_REVISIONS
    from tests.test_mundara_intelligence_delivery import owned
    monkeypatch.setenv('FLORA_DATA_DIR', str(tmp_path))
    monkeypatch.setenv('FLORA_AUTH_PROVIDER', 'local')
    rows = json.loads(_RELEASE_REVISIONS.read_text())['revisions']
    rows += [{'url': doc[1], 'sha256': doc[6], 'lifecycle':'current'}
             for doc in evidence.DOCUMENTS.values()]
    owned(rows)
    with ThreadingHTTPServer(('127.0.0.1',0),FloraWebHandler) as server:
        thread = Thread(target=server.serve_forever,daemon=True)
        thread.start()
        base = f'http://127.0.0.1:{server.server_port}'
        try:
            with sync_playwright() as w:
                browser = getattr(w,engine).launch(**({'executable_path':which('chromium')} if engine=='chromium' and which('chromium') else {}))
                for width,height in ((820,1180),(1194,834)):
                    page = browser.new_page(viewport={'width':width,'height':height},has_touch=True)
                    page.set_default_timeout(20000)
                    errors = []
                    page.on('pageerror',lambda error:errors.append(str(error)))
                    for industry,slug in (('banking','lowell'),('aviation','menzies'),
                            ('central-government','met-office'),('energy','national-gas'),('telecommunications','giffgaff')):
                        parent = p5.ROOT+'/'+industry
                        route = parent+'/'+slug
                        directory = p5.url(parent,'landscape','enterprises')
                        assert page.goto(base+directory,wait_until='domcontentloaded').status == 200
                        roles=page.locator('#ecosystem-coverage details')
                        roles.locator('summary').click()
                        assert roles.get_by_text('Connected evidence below',exact=True).first.is_visible()
                        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(directory,width)
                        card = page.locator('.p54-gallery a[href="'+route+'"]')
                        assert card.count()==1 and card.is_visible()
                        card.click()
                        page.wait_for_url(base+route)
                        proof = page.locator('details.p53-source-line').first
                        proof.locator('summary').click()
                        assert proof.get_by_text('Reviewed revision',exact=False).is_visible()
                        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(route,width)
                        for view in ('inside','forces'):
                            target = p5.url(route,view)
                            page.locator('nav[aria-label="Perspectives"] a[href="'+target+'"]').click()
                            page.wait_for_url(base+target)
                            assert page.get_by_role('link',name='Back a screen',exact=True).is_visible()
                            assert page.get_by_role('link',name='UK home',exact=True).is_visible()
                            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(target,width)
                        assert not errors,errors
                    technology=p5.url(p5.ROOT+"/technology","landscape","enterprises")
                    assert page.goto(base+technology,wait_until="domcontentloaded").status==200
                    page.locator("#ecosystem-coverage details summary").click()
                    assert page.get_by_text("Retained provider districts",exact=True).is_visible()
                    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+1")
                    assert not errors, errors
                    page.close()
                browser.close()
        finally:
            server.shutdown()
            thread.join()


@pytest.mark.parametrize('engine',['chromium','webkit'])
def test_p6_enterprise_depth_tablet_journeys(engine, monkeypatch, tmp_path):
    """Twelve existing routes, two per landscape, in both owner orientations."""
    from cios.applications.flora import mundara_p6_enterprises as depth
    from tests.test_mundara_intelligence_delivery import owned
    from tests.test_mundara_p6_enterprises import exact_pins
    monkeypatch.setenv('FLORA_DATA_DIR', str(tmp_path))
    monkeypatch.setenv('FLORA_AUTH_PROVIDER','local')
    owned(exact_pins())
    with ThreadingHTTPServer(('127.0.0.1',0), FloraWebHandler) as server:
        thread=Thread(target=server.serve_forever,daemon=True)
        thread.start()
        base=f'http://127.0.0.1:{server.server_port}'
        try:
            with sync_playwright() as w:
                browser=getattr(w,engine).launch(**({'executable_path':which('chromium')} if engine=='chromium' and which('chromium') else {}))
                for width,height in ((820,1180),(1194,834)):
                    page=browser.new_page(viewport={'width':width,'height':height},has_touch=True)
                    page.set_default_timeout(20000)
                    errors=[]
                    page.on('pageerror',lambda error:errors.append(str(error)))
                    economy=p5.url(p5.ROOT,'landscape','economy')
                    assert page.goto(base+economy,wait_until='domcontentloaded').status==200
                    country_heading=page.get_by_role('heading',name='The UK economy')
                    assert country_heading.count()==1 and country_heading.is_visible()
                    flow_heading=page.get_by_role('heading',name='How Britain creates and circulates value',exact=True)
                    assert flow_heading.count()==1 and flow_heading.is_visible()
                    technology_districts={depth.T+'/microsoft':'Software and applications',
                                          depth.T+'/kainos':'Technology services'}
                    for path,plan in depth.P6_PLANS.items():
                        directory=p5.url(plan.industry,'landscape','enterprises')
                        assert page.goto(base+directory,wait_until='domcontentloaded').status==200
                        selector='a[href="'+path+'"]'
                        route=page.locator('.p54-directory .p54-gallery '+selector)
                        assert route.count()==1,(path,directory,width)
                        if plan.industry==depth.T:
                            # These providers are inside the existing collapsed primary-district
                            # cards. Exercise the same visible disclosure a visitor uses, not a
                            # synthetic DOM open state or a deep link that bypasses the directory.
                            district=page.locator('.p56-districts > details').filter(has=page.locator(selector))
                            assert district.count()==1 and district.get_attribute('open') is None
                            summary=district.locator('summary')
                            assert summary.count()==1 and summary.is_visible()
                            assert summary.inner_text().startswith(technology_districts[path]+' · ')
                            assert not route.is_visible()
                            summary.click()
                            assert district.get_attribute('open') is not None
                        assert route.is_visible(),(path,directory,width)
                        route.click()
                        page.wait_for_url(base+path,wait_until='domcontentloaded')
                        for view in ('landscape','inside','forces'):
                            if view!='landscape':
                                target=p5.url(path,view)
                                page.locator('nav[aria-label="Perspectives"] a[href="'+target+'"]').click()
                                page.wait_for_url(base+target,wait_until='domcontentloaded')
                            region=page.locator('[data-p6-enterprise="'+path+'"]')
                            assert region.count()==1 and region.is_visible(),(path,view,width)
                            assert region.get_by_text('not a completed enterprise twin',exact=False).first.is_visible()
                            if view=='landscape':
                                assert region.locator('[data-p6-measure]').count()==len(plan.measures)
                            elif view=='inside':
                                assert region.locator('[data-p6-lens]').count()>0
                            else:
                                assert region.get_by_text('Question to investigate',exact=True).first.is_visible()
                            assert region.locator('details.p53-source-line').count()>0
                            assert page.get_by_role('link',name='Back a screen',exact=True).is_visible()
                            assert page.get_by_role('link',name='UK home',exact=True).is_visible()
                            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(path,view,width)
                        assert not errors,errors
                    page.close()
                browser.close()
        finally:
            server.shutdown()
            thread.join()


@pytest.mark.parametrize('engine',['chromium','webkit'])
def test_p61_exact_economic_mosaics_on_ipad(engine,monkeypatch,tmp_path):
    """Six native overviews, with an isolated owned-register fixture."""
    import json
    from cios.applications.flora import mundara_p61_economics as p61
    from cios.applications.flora import mundara_p61_economic_evidence as records
    from cios.applications.flora import mundara_twin_evidence as evidence
    from cios.applications.flora.research_intelligence.source_lifecycle import lifecycle_path
    monkeypatch.setenv('FLORA_DATA_DIR',str(tmp_path))
    monkeypatch.setenv('FLORA_AUTH_PROVIDER','local')
    registry=lifecycle_path()
    registry.parent.mkdir(parents=True,exist_ok=True)
    state=json.loads(evidence._RELEASE_REVISIONS.read_text())
    state['revisions'].extend({'url': doc[1], 'sha256': doc[6], 'lifecycle':'current'} for doc in records.DOCUMENTS.values())
    registry.write_text(json.dumps(state))
    with ThreadingHTTPServer(('127.0.0.1',0),FloraWebHandler) as server:
        thread=Thread(target=server.serve_forever,daemon=True)
        thread.start()
        base=f'http://127.0.0.1:{server.server_port}'
        try:
            with sync_playwright() as w:
                browser=getattr(w,engine).launch(**({'executable_path':which('chromium')} if engine=='chromium' and which('chromium') else {}))
                for width,height in ((820,1180),(1194,834)):
                    page=browser.new_page(viewport={'width':width,'height':height},has_touch=True)
                    page.set_default_timeout(20000)
                    errors=[]
                    page.on('pageerror',lambda error:errors.append(str(error)))
                    for slug,(_,_,members,checks,_) in p61.PARTITIONS.items():
                        path=p5.ROOT+'/'+slug
                        assert page.goto(base+path,wait_until='domcontentloaded').status==200
                        mosaic=page.locator('#industry-structure .p6-composition')
                        assert mosaic.is_visible(),(path,width)
                        tiles=mosaic.locator('.p6-component-tile[data-value][data-share]')
                        assert tiles.count()==len(members),(path,width)
                        mosaic.scroll_into_view_if_needed()
                        images=tiles.locator('img')
                        assert images.count()==len(members),(path,width)
                        assert images.evaluate_all("imgs=>Promise.all(imgs.map(i=>i.decode().then(()=>i.naturalWidth>0&&i.naturalHeight>0))).then(values=>values.every(Boolean))"),(path,width)
                        areas=tiles.evaluate_all("nodes=>nodes.map(n=>parseFloat(n.style.width)*parseFloat(n.style.height)/10000)")
                        assert abs(sum(areas)-1)<1e-6,(path,width,areas)
                        shares=tiles.evaluate_all('nodes=>nodes.map(n=>Number(n.dataset.share))')
                        assert min(shares)>0 and abs(sum(shares)-100)<0.01,(path,shares)
                        assert mosaic.locator('.p6-component-key li').count()==len(members)
                        assert page.locator('.p57-executive .p51-measures>div').count()==3
                        proof=mosaic.locator('details')
                        proof.locator('summary').click()
                        assert proof.get_attribute('open') is not None
                        assert proof.locator('p').count()==len(set(members)|{p for p,_,_ in checks}|{'L4PP'})
                        assert all(p.is_visible() for p in proof.locator('p').all())
                        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(path,width)
                        proof.locator('summary').click()
                    assert not errors,errors
                    page.close()
                browser.close()
        finally:
            server.shutdown()
            thread.join()


@pytest.mark.parametrize('engine',['chromium','webkit'])
def test_p62_representative_enterprise_tablet_journeys(engine, monkeypatch, tmp_path):
    """All six ecosystems, quantifiable and scoped enabling examples; no duplicate routes.

    The complete set of P6.2 native journeys and withdrawals is covered in the
    native G1 tests. Representative browser checks retain both iPad orientations.
    """
    from cios.applications.flora import mundara_p6_enterprises as depth
    from tests.test_mundara_p62_enterprises import exact_pins
    from tests.test_mundara_intelligence_delivery import owned
    monkeypatch.setenv('FLORA_DATA_DIR', str(tmp_path))
    monkeypatch.setenv('FLORA_AUTH_PROVIDER','local')
    owned(exact_pins())
    paths=(depth.B+'/monzo',depth.B+'/bank-of-england',depth.A+'/virgin-atlantic',
           depth.G+'/dwp',depth.N+'/scottish-power-transmission',depth.T+'/aws',
           depth.C+'/bt',depth.T+'/equinix')
    with ThreadingHTTPServer(('127.0.0.1',0), FloraWebHandler) as server:
        thread=Thread(target=server.serve_forever,daemon=True)
        thread.start()
        base=f'http://127.0.0.1:{server.server_port}'
        try:
            with sync_playwright() as w:
                browser=getattr(w,engine).launch(**({'executable_path':which('chromium')} if engine=='chromium' and which('chromium') else {}))
                for width,height in ((820,1180),(1194,834)):
                    page=browser.new_page(viewport={'width':width,'height':height},has_touch=True)
                    page.set_default_timeout(20000)
                    errors=[]
                    page.on('pageerror',lambda error:errors.append(str(error)))
                    for path in paths:
                        plan=depth.P62_PLANS[path]
                        directory=p5.url(plan.industry,'landscape','enterprises')
                        assert page.goto(base+directory,wait_until='domcontentloaded').status==200
                        selector='a[href="'+path+'"]'
                        route=page.locator('.p54-directory .p54-gallery '+selector)
                        assert route.count()==1,(path,directory,width)
                        if not route.is_visible():
                            district=page.locator('.p56-districts > details').filter(has=page.locator(selector))
                            assert district.count()==1 and district.get_attribute('open') is None
                            summary=district.locator('summary')
                            assert summary.count()==1 and summary.is_visible()
                            summary.click()
                            assert district.get_attribute('open') is not None
                        assert route.is_visible(),(path,directory,width)
                        route.click()
                        page.wait_for_url(base+path,wait_until='domcontentloaded')
                        for view in ('landscape','inside','forces'):
                            if view!='landscape':
                                target=p5.url(path,view)
                                page.locator('nav[aria-label="Perspectives"] a[href="'+target+'"]').click()
                                page.wait_for_url(base+target,wait_until='domcontentloaded')
                            region=page.locator('[data-p6-enterprise="'+path+'"]')
                            assert region.count()==1 and region.is_visible(),(path,view,width)
                            assert region.get_by_text('not a completed enterprise twin',exact=False).first.is_visible()
                            if view=='landscape':
                                assert region.locator('[data-p6-measure]').count()==len(plan.measures)
                            elif view=='inside':
                                assert region.locator('[data-p6-lens]').count()==len(plan.lenses)
                            else:
                                assert region.get_by_text('Question to investigate',exact=True).first.is_visible()
                            assert region.locator('details.p53-source-line').count()>0
                            assert page.get_by_role('link',name='Back a screen',exact=True).is_visible()
                            assert page.get_by_role('link',name='UK home',exact=True).is_visible()
                            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(path,view,width)
                        assert not errors,errors
                    page.close()
                browser.close()
        finally:
            server.shutdown()
            thread.join()


@pytest.mark.parametrize('engine',['chromium','webkit'])
def test_p73_banking_aviation_role_specific_tablet_depth(engine, monkeypatch, tmp_path):
    from cios.applications.flora import mundara_p73_depth as depth
    from tests.test_mundara_p6_enterprises import exact_pins
    from tests.test_mundara_intelligence_delivery import owned
    monkeypatch.setenv('FLORA_DATA_DIR', str(tmp_path))
    monkeypatch.setenv('FLORA_AUTH_PROVIDER','local')
    owned(exact_pins())
    with ThreadingHTTPServer(('127.0.0.1',0), FloraWebHandler) as server:
        thread=Thread(target=server.serve_forever,daemon=True)
        thread.start()
        base=f'http://127.0.0.1:{server.server_port}'
        try:
            with sync_playwright() as w:
                browser=getattr(w,engine).launch(**({'executable_path':which('chromium')} if engine=='chromium' and which('chromium') else {}))
                for width,height in ((820,1180),(1194,834)):
                    page=browser.new_page(viewport={'width':width,'height':height},has_touch=True)
                    page.set_default_timeout(20000)
                    errors=[]
                    page.on('pageerror',lambda error:errors.append(str(error)))
                    for path,journey in depth.JOURNEYS.items():
                        for view in ('landscape','inside','forces'):
                            assert page.goto(base+p5.url(path,view),wait_until='domcontentloaded').status==200
                            region=page.locator('section.p73-journey')
                            assert region.count()==1 and region.is_visible(),(path,view,width)
                            if view=='landscape':
                                if path in (depth.B+'/natwest', depth.B+'/nationwide'):
                                    visual=page.locator('section.p73-financial')
                                    assert visual.is_visible()
                                    visual.locator('details > summary').first.click()
                                    assert visual.locator('details').first.get_attribute('open') is not None
                            else:
                                stages=region.locator('article.p73-stage')
                                assert stages.count()==len(journey.stages)
                                proof=stages.filter(has=page.locator('details')).first
                                proof.locator('details > summary').first.click()
                                assert proof.locator('details').first.get_attribute('open') is not None
                                assert region.locator('article[data-p73-status="gap"]').first.is_visible()
                            assert page.get_by_role('link',name='Back a screen',exact=True).is_visible()
                            assert page.get_by_role('link',name='UK home',exact=True).is_visible()
                            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(path,view,width)
                    assert not errors,errors
                    page.close()
                browser.close()
        finally:
            server.shutdown()
            thread.join()


@pytest.mark.parametrize('engine',['chromium','webkit'])
def test_hu_calibrated_reading_and_evidence_tablets(engine, monkeypatch, tmp_path):
    """Content, link/access and layout assertions; not a human comprehension test."""
    monkeypatch.setenv('FLORA_DATA_DIR',str(tmp_path))
    monkeypatch.setenv('FLORA_AUTH_PROVIDER','local')
    with ThreadingHTTPServer(('127.0.0.1',0),FloraWebHandler) as server:
        thread=Thread(target=server.serve_forever,daemon=True)
        thread.start()
        base=f'http://127.0.0.1:{server.server_port}'
        try:
            with sync_playwright() as w:
                browser=getattr(w,engine).launch(**({'executable_path':which('chromium')} if engine=='chromium' and which('chromium') else {}))
                for width,height in ((820,1180),(1194,834)):
                    page=browser.new_page(viewport={'width':width,'height':height},has_touch=True)
                    page.set_default_timeout(20000)
                    errors=[]
                    page.on('pageerror',lambda error:errors.append(str(error)))
                    for path,reading in ((p5.BANKING,'1.2 percentage points'),
                                         (p5.AVIATION,'forecast net profit per $100 of revenue'),
                                         (p5.LLOYDS,'not cash or statutory profit'),
                                         (p5.EASYJET,'earnings before interest and tax')):
                        assert page.goto(base+path,wait_until='domcontentloaded').status==200
                        assert reading in page.locator('#content').inner_text(),(path,width)
                        assert page.get_by_role('link',name='Back a screen',exact=True).is_visible()
                        assert page.get_by_role('link',name='UK home',exact=True).is_visible()
                        assert page.locator('#p5-context a[href*="view=opportunities"]').count()==0
                        if path in (p5.LLOYDS,p5.EASYJET):
                            source=page.locator('#content a[data-p5-open-source]').filter(has_text='Check').first
                            assert source.is_visible()
                            source.click()
                            assert page.locator('#p5-source').get_attribute('open') is not None
                            assert page.locator('#p5-source a[href]').count()>0
                        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(path,width)
                        page.locator('.p5-perspectives').get_by_role('link',name='Inside',exact=True).click()
                        assert page.locator('#content .p8-hu-stage').first.is_visible()
                        assert page.locator('#content .p8-hu-stage').first.inner_text()
                        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(path,width)
                        page.locator('.p5-perspectives').get_by_role('link',name="What's changing",exact=True).click()
                        assert 'not measured impacts or buying signals' in page.locator('#content').inner_text()
                        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(path,width)
                        page.locator('.p5-perspectives').get_by_role('link',name='Overview',exact=True).click()
                        assert reading in page.locator('#content').inner_text()
                    assert not errors,errors
                    page.close()
                browser.close()
        finally:
            server.shutdown()
            thread.join()


@pytest.mark.parametrize('engine',['chromium','webkit'])
def test_groe_quality_benchmark_ipad(engine,monkeypatch,tmp_path):
    """Actual native browser checks for approved design plus eligible public data.

    Capture PNGs for engineering visual inspection without a fragile whole-page
    pixel baseline (text and data are permitted to change). Check fixed artwork,
    critical geometry, hidden/overflow regressions, and the complete native set.
    """
    import os
    from pathlib import Path
    from cios.applications.flora import mundara_li1_evidence as li1
    from cios.applications.flora.research_intelligence.source_lifecycle import lifecycle_path
    from cios.applications.flora.storage import atomic_write_json
    from tools.research import groe_native_quality as quality
    monkeypatch.setenv('FLORA_DATA_DIR',str(tmp_path))
    monkeypatch.setenv('FLORA_AUTH_PROVIDER','local')
    atomic_write_json(lifecycle_path(),{'schema_version':'1.0','revisions':[
        {'url':d[1],'sha256':d[6],'lifecycle':'current'} for d in li1.DOCUMENTS.values()]})
    with ThreadingHTTPServer(('127.0.0.1',0),FloraWebHandler) as server:
        Thread(target=server.serve_forever,daemon=True).start()
        base=f'http://127.0.0.1:{server.server_port}'
        try:
            with sync_playwright() as w:
                browser=getattr(w,engine).launch(**({'executable_path':which('chromium')} if engine=='chromium' and which('chromium') else {}))
                for width,height in ((820,1180),(1194,834)):
                    context=browser.new_context(viewport={'width':width,'height':height},has_touch=True)
                    page=context.new_page()
                    page.set_default_timeout(20000)
                    assets={}
                    def art_read(path):
                        if path not in assets:
                            response=context.request.get(base+path)
                            assert response.ok,path
                            assets[path]=response.body()
                        return assets[path]
                    for route,(path,view,topic) in quality.ROUTES.items():
                        response=page.goto(base+route,wait_until='domcontentloaded')
                        assert response.status==200,route
                        receipt=quality.evaluate(route,response.text(),art_read=art_read)
                        assert receipt['disposition']=='DESIGN_PASS',receipt
                        assert page.locator('main#content').is_visible(),route
                        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(width,route)
                        assert page.get_by_role('link',name='Back a screen',exact=True).is_visible(),route
                        assert page.get_by_role('link',name='UK home',exact=True).is_visible(),route
                        assert page.locator('nav[aria-label="Perspectives"]').is_visible(),route
                        assert page.locator('main h1').first.is_visible(),route
                        # A genuine decoded image with a meaningful on-page area;
                        # check each route's main illustration, not just its URL.
                        image=page.locator('main img').first
                        image.scroll_into_view_if_needed()
                        assert image.is_visible() and image.evaluate('(i)=>i.decode().then(()=>i.naturalWidth>0)'),route
                        box=image.bounding_box()
                        assert box and box['width']>50 and box['height']>40,(width,route,box)
                        if view=='inside' and topic is None:
                            panorama=page.locator('.p5-panorama')
                            assert panorama.is_visible()
                            bounds=panorama.bounding_box()
                            assert bounds and box['width']>=bounds['width']*.9,(width,route)
                            # Preserve visible, in-panorama click targets.
                            for hotspot in panorama.locator('a').all():
                                assert hotspot.is_visible(),route
                                hit=hotspot.bounding_box()
                                assert hit and hit['width']>0 and hit['height']>0,route
                                assert bounds['x']<=hit['x']+hit['width']/2<=bounds['x']+bounds['width'],route
                                assert bounds['y']<=hit['y']+hit['height']/2<=bounds['y']+bounds['height'],route
                        if capture:=os.environ.get('MUNDARA_PUBLIC_CAPTURE_DIR'):
                            target=Path(capture);target.mkdir(parents=True,exist_ok=True)
                            slug=path.rsplit('/',1)[-1]
                            page.evaluate('window.scrollTo(0,0)')
                            page.screenshot(path=str(target/f'quality-{engine}-{width}x{height}-{slug}-{view}-{topic or "overview"}.png'))
                    context.close()
                browser.close()
        finally:
            server.shutdown()


@pytest.mark.parametrize('engine',['chromium','webkit'])
def test_groe_quality_sector_owner_refresh_ipad(engine,monkeypatch,tmp_path):
    """Exact native eligible/partial/restored variant from the same public owner.

    Browser gets the very page bytes reviewed against exact owner values and
    Source revisions; no caller-supplied 'browser passed' flag.
    """
    from hashlib import sha256
    from cios.applications.flora import mundara_li1_evidence as li1,mundara_p61_economic_evidence as ons
    from cios.applications.flora.research_intelligence.source_lifecycle import lifecycle_path
    from cios.applications.flora.storage import atomic_write_json
    from tools.research import groe_factory_quality_cycle as cycle
    monkeypatch.setenv('FLORA_DATA_DIR',str(tmp_path))
    monkeypatch.setenv('FLORA_AUTH_PROVIDER','local')
    pins={(d[1],d[6]) for batch in (li1,ons) for d in batch.DOCUMENTS.values()}
    def pin_set(selected):
        atomic_write_json(lifecycle_path(),{"schema_version":"1.0","revisions":[
            dict(url=u,sha256=h,lifecycle="current") for u,h in sorted(selected)]})
    with ThreadingHTTPServer(('127.0.0.1',0),FloraWebHandler) as server:
        Thread(target=server.serve_forever,daemon=True).start()
        base=f'http://127.0.0.1:{server.server_port}'
        try:
            with sync_playwright() as w:
                browser=getattr(w,engine).launch(**({'executable_path':which('chromium')} if engine=='chromium' and which('chromium') else {}))
                for width,height in ((820,1180),(1194,834)):
                    context=browser.new_context(viewport={'width':width,'height':height},has_touch=True)
                    page=context.new_page()
                    assets={}
                    def art_read(path):
                        if path not in assets:
                            response=context.request.get(base+path)
                            assert response.ok,path
                            assets[path]=response.body()
                        return assets[path]
                    for route,source in ((cycle.P5.BANKING,"KZZ8"),(cycle.P5.AVIATION,"KZY4")):
                        doc=ons.DOCUMENTS[source]
                        hashes=[]
                        for state,selected in (("eligible",pins),("partial",pins-{(doc[1],doc[6])}),("restored",pins)):
                            pin_set(selected)
                            owner=cycle.binding.initial()
                            brief_before=cycle._brief_snapshot(route)[2]
                            reply=context.request.get(base+route)
                            assert reply.ok
                            raw=reply.text(); digest=sha256(raw.encode()).hexdigest()
                            design_result=cycle.design.evaluate(route,raw,art_read=art_read)
                            assert design_result['disposition']=='DESIGN_PASS',design_result
                            assert cycle.content(route,raw,owner)==[]
                            loaded=page.goto(base+route,wait_until='domcontentloaded')
                            assert loaded.status==200 and sha256(loaded.text().encode()).hexdigest()==digest
                            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
                            if state=="partial":
                                assert design_result['variant']=="standard_or_partial"
                                assert page.locator('.p6-composition').count()==0
                                assert page.locator('.p6-no-composition').is_visible()
                            else:
                                assert design_result['variant']=="eligible_sector"
                                assert page.locator('.p6-composition').is_visible()
                                assert page.locator('.p6-component-key').is_visible()
                                slot=cycle.SECTOR_ROUTES[route]
                                expected={c['label']:c['value'] for c in owner.receipts[slot]['result']['components']}
                                actual=page.locator('.p6-component-tile').evaluate_all('(tiles)=>Object.fromEntries(tiles.map(t=>[t.dataset.component,t.dataset.value]))')
                                from decimal import Decimal
                                assert {k:Decimal(v) for k,v in actual.items()}=={k:Decimal(v) for k,v in expected.items()}
                            assert cycle.binding.initial()==owner
                            assert cycle._brief_snapshot(route)[2]==brief_before
                            hashes.append(digest)
                        assert hashes[0]==hashes[2] and hashes[0]!=hashes[1]
                    context.close()
                browser.close()
        finally:
            server.shutdown()
