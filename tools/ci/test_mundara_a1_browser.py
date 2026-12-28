from http.server import ThreadingHTTPServer
from threading import Thread
from shutil import which
import ssl
import os
from pathlib import Path
import subprocess

import pytest
from playwright.sync_api import sync_playwright
from cios.applications.flora.web.app import FloraWebHandler
from tests.test_mundara_colleague_alpha import actor, authority, provider
from tests.test_flora_auth2_655 import EMAIL, PASSWORD


def prepare_public_capture(page):
    """Decode capture artwork without depending on lazy-load viewport heuristics.

    WebKit can leave an off-screen lazy image's decode promise pending forever.
    This is only the public screenshot fixture: keep the product's lazy loading
    and all journey assertions unchanged. Bound the capture wait so a real image
    regression fails with a useful diagnostic rather than cancelling the job.
    """
    page.evaluate("""async () => {
        const images = Array.from(document.images);
        const loading = images.map(image => image.getAttribute('loading'));
        const pending = new Set(images);
        let timer;
        try {
            for (const image of images) image.loading = 'eager';
            const deadline = new Promise((_, reject) => {
                timer = setTimeout(() => reject(new Error(
                    'Public capture image decoding timed out: ' +
                    Array.from(pending, image => new URL(image.src, location.href).pathname).join(', ')
                )), 20000);
            });
            // Allow the engine to schedule formerly lazy requests before decode.
            const decode = (async () => {
                await new Promise(done => requestAnimationFrame(done));
                await Promise.all(images.map(async image => {
                    try {
                        await image.decode();
                    } catch (_) {
                        // The existing capture policy tolerates unavailable images;
                        // dedicated artwork assertions still enforce required assets.
                    } finally {
                        pending.delete(image);
                    }
                }));
            })();
            await Promise.race([decode, deadline]);
        } finally {
            clearTimeout(timer);
            images.forEach((image, i) => {
                if (loading[i] === null) image.removeAttribute('loading');
                else image.setAttribute('loading', loading[i]);
            });
        }
    }""")


@pytest.mark.parametrize('engine', ['chromium', 'webkit'])
def test_commercial_journey(actor, provider, monkeypatch, tmp_path, engine):
    from cios.applications.flora import sales_pipeline

    record = sales_pipeline.create_opportunity(
        'lloyds',
        values={'title': 'Local selection', 'problem': 'Unverified local test only'},
        headers=actor[3],
    )
    server = ThreadingHTTPServer(('127.0.0.1', 0), FloraWebHandler)
    key, crt = tmp_path / 'key', tmp_path / 'cert'
    subprocess.run(
        [
            'openssl',
            'req',
            '-x509',
            '-newkey',
            'rsa:2048',
            '-nodes',
            '-subj',
            '/CN=localhost',
            '-keyout',
            str(key),
            '-out',
            str(crt),
            '-days',
            '1',
        ],
        capture_output=True,
        check=True,
    )
    tls = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    tls.load_cert_chain(crt, key)
    server.socket = tls.wrap_socket(server.socket, server_side=True)
    Thread(target=server.serve_forever, daemon=True).start()
    base = f'https://localhost:{server.server_port}'
    monkeypatch.setenv('FLORA_PUBLIC_ORIGIN', base)
    try:
        with sync_playwright() as p:
            browser = getattr(p, engine).launch(
                **({'executable_path': which('chromium')} if engine == 'chromium' and which('chromium') else {})
            )

            def session(width, height):
                return browser.new_page(
                    viewport={'width': width, 'height': height},
                    has_touch=width < 1200,
                    ignore_https_errors=True,
                )

            for width, height in ((1440, 900), (834, 1194), (1194, 834), (390, 844)):
                page = session(width, height)
                page.set_default_timeout(20000)
                nav = page.get_by_role('navigation', name='Primary', exact=True)

                def visit(path):
                    assert page.goto(base + path, wait_until='domcontentloaded', timeout=30000).status == 200
                    page.evaluate('() => document.fonts.ready.then(() => new Promise(done => requestAnimationFrame(done)))')
                    # Wait for intrinsic image sizing as Safari can relayout after fonts load.
                    if path == '/':
                        atlas = page.locator('.p54-atlas-art')
                        if atlas.count():
                            assert atlas.locator('img').evaluate('image=>image.decode().then(()=>image.naturalWidth>0)')
                            page.evaluate('() => new Promise(done => requestAnimationFrame(done))')
                            edges = atlas.evaluate("""node => {
                                const bounds = node.getBoundingClientRect();
                                return Array.from(node.querySelectorAll('.p54-map-labels a'), a => {
                                    const r = a.getBoundingClientRect();
                                    return {name:a.innerText, left:r.left, right:r.right,
                                            atlasLeft:bounds.left, atlasRight:bounds.right};
                                });
                            }""")
                            assert len(edges) == 6
                            assert all(item['left'] >= item['atlasLeft']-1 and
                                       item['right'] <= item['atlasRight']+1 for item in edges), (width,height,edges)
                            assert page.locator('.p54-desk').is_visible()
                    extent = page.evaluate("""() => ({
                        viewport:innerWidth, body:document.body.scrollWidth,
                        root:document.documentElement.scrollWidth,
                        overflowing:Array.from(document.querySelectorAll('body *')).filter(
                            el=>el.getBoundingClientRect().right > innerWidth+1
                        ).slice(0,12).map(el=>({tag:el.tagName, className:el.getAttribute('class'),
                                               right:el.getBoundingClientRect().right}))
                    })""")
                    assert max(extent['body'],extent['root']) <= extent['viewport']+1, (path,width,height,extent)

                def capture(name):
                    # Public-only fixture captures for visual acceptance, never private pages.
                    if width in (834, 1194) and (target := os.getenv('MUNDARA_PUBLIC_CAPTURE_DIR')):
                        directory = Path(target) / engine / str(width)
                        directory.mkdir(parents=True, exist_ok=True)
                        page.locator('.mast').wait_for()
                        prepare_public_capture(page)
                        page.screenshot(path=str(directory / (name + '.png')), full_page=False)

                def no_repeated_links():
                    for label in ('Explore UK Digital Sector economics', 'Compare providers in detail',
                                  'Trace infrastructure dependencies', 'Inspect evidence', 'Explore another industry'):
                        assert not page.get_by_role('link', name=label, exact=True).count(), label

                technology = '/industries/technology/experience'
                tech_pipeline = technology + '/pipeline?scope=industry'
                if width == 1440:
                    visit(technology)
                    assert not page.locator(f'a[href="{tech_pipeline}"]').count()
                    assert page.goto(base + tech_pipeline).status == 403

                visit('/')
                assert page.get_by_role('link', name='Sign in', exact=True).count() == 1
                assert not page.get_by_role('link', name='Sign in to personalise News').count()
                assert not page.get_by_role('link', name='Explore connected intelligence').count()
                assert not page.get_by_role('link', name='Explore the enterprise and its evidence').count()
                assert page.locator('main .p51-news-lead time').count() == 1
                assert nav.locator('a').all_text_contents() == ['Insight Atlas', 'Explore', 'Explained', 'Sign in']
                assert page.get_by_role('link', name='Insight Atlas', exact=True).get_attribute('href') == '/'
                assert page.locator('[data-atlas-industry]').count() == 6
                capture('news')
                visit('/mundara/editions?period=october&story=lloyds-investment')
                disclosure = page.locator('main summary', has_text='Source and reporting basis')
                assert disclosure.count() == 1
                disclosure.click()
                assert page.get_by_text('Reviewed revision', exact=False).is_visible()
                visit('/mundara/uk')
                assert page.locator('.eng-industry-tile:not(.is-planned) a').count() == 6
                capture('gallery')
                assert not page.locator('.eng-anchor, .country-secondary').count()
                country_nav = page.get_by_role('navigation', name='Perspectives')
                assert country_nav.locator('a').all_text_contents() == ['Economy', 'Industries', "What's changing"]
                country_nav.get_by_role('link', name='Economy').click()
                assert page.get_by_role('heading', name='The UK economy').is_visible()
                assert page.get_by_role('heading', name='Public finances over time', exact=True).is_visible()
                # P5.4 replaces the static borrowing card with a selectable native series.
                fiscal = page.locator('.p52-fiscal-first')
                borrowing = fiscal.locator('button[data-p54-choice="deficit"]')
                assert borrowing.is_visible()
                assert borrowing.get_attribute('aria-pressed') == 'true'
                assert fiscal.locator('[data-p54-panel="deficit"] .p54-chart-area').is_visible()
                assert fiscal.locator('[data-p54-panel="deficit"] .p54-column[aria-pressed="true"]').is_visible()
                no_repeated_links()
                capture('economy')
                country_nav.get_by_role('link', name="What's changing").click()
                assert page.locator('.p5-forces > article').count() == 6
                page.locator('.p5-forces > article a').first.click()
                assert 'topic=' in page.url
                page.get_by_role('link', name='Back a screen', exact=True).click()
                page.wait_for_url('**/mundara/uk?view=forces')
                capture('uk-forces')
                for industry, enterprise, opening in (
                    ('banking', 'lloyds', 'The funding-to-returns model'),
                    ('aviation', 'easyjet', 'What makes a route profitable?'),
                    ('energy', 'national-grid', None),
                    ('technology', 'arm', 'UK Digital Sector economics'),
                    ('central-government', 'defra', None),
                    ('telecommunications', 'bt', 'Connectivity underpins other industries'),
                ):
                    calibrated = industry in ('aviation', 'banking')
                    path = f'/mundara/uk/{industry}'
                    visit(path)
                    if opening:
                        assert page.get_by_role('heading', name=opening, exact=True).first.is_visible()
                    tabs = page.get_by_role('navigation', name='Perspectives')
                    assert tabs.locator('a').all_text_contents() == ['Overview', 'Inside', "What's changing", 'Enterprises']
                    assert page.locator('header.mast nav').count() == 1
                    assert page.get_by_role('link', name='Back a screen', exact=True).is_visible()
                    assert page.get_by_role('link', name='UK home', exact=True).is_visible()
                    # P5.7 uses one native lead across all six industry overviews.
                    # Keep the decoded-artwork obligation and assert uniqueness.
                    lead = page.locator('header.p51-lead[data-composition="industry"]')
                    assert lead.count() == 1, path
                    assert lead.locator('img').count() == 1, path
                    assert lead.locator('img').evaluate('(image) => image.decode().then(() => image.naturalWidth > 0)')
                    if not calibrated:
                        no_repeated_links()
                    capture(industry + '-overview')
                    tabs.get_by_role('link', name='Inside').click()
                    assert tabs.get_by_role('link', name='Inside').get_attribute('aria-current') == 'page'
                    if calibrated:
                        assert page.locator('.p5-panorama img').evaluate('(image) => image.decode().then(() => image.naturalWidth > 0)')
                        assert page.locator('main .p51-cards a').count() > 0
                    else:
                        assert not page.locator('.public-context, .place-switcher, .p41-example').count()
                        no_repeated_links()
                    capture(industry + '-how-it-works')
                    assert page.evaluate('document.body.scrollWidth <= innerWidth + 1'), path
                    tabs.get_by_role('link', name='Enterprises').click()
                    assert tabs.get_by_role('link', name='Enterprises').get_attribute('aria-current') == 'page'
                    if not calibrated:
                        assert page.get_by_role('heading', name='Enterprises and participants').is_visible()
                    anchor = page.locator(f'main a[href="{path}/{enterprise}"]').first
                    assert anchor.is_visible()
                    capture(industry + '-enterprises')
                    anchor.click()
                    assert page.url.split('?')[0].endswith(path + '/' + enterprise)
                    assert page.locator(f'.p5-rail a[href="{path}"]').count() > 0
                    page.get_by_role('link', name='Back a screen', exact=True).click()
                    page.wait_for_url('**topic=enterprises')
                    assert page.evaluate('document.body.scrollWidth <= innerWidth + 1'), path
                    tabs.get_by_role('link', name="What's changing").click()
                    if calibrated:
                        assert page.locator('.p5-forces > article').count() == 6
                        assert page.locator('.p5-swot > article').count() == 4
                        page.locator('.p5-forces > article a').first.click()
                        assert 'topic=' in page.url
                        page.get_by_role('link', name='Back a screen', exact=True).click()
                        page.wait_for_url('**?view=forces')
                        disclosure = page.locator('.p5-source > summary')
                    else:
                        assert page.get_by_role('region', name='PESTLE analysis').is_visible()
                        assert page.get_by_role('region', name='SWOT analysis').is_visible()
                        assert page.locator('.p41-force').count() == 6
                        assert page.locator('.p43-shifts > article').count() == 3
                        assert page.locator('.p41-swot > article').count() == 4
                        disclosure = page.locator('.p43-evidence > summary')
                    assert page.get_by_role('link', name='Back a screen', exact=True).is_visible()
                    assert page.get_by_role('link', name='UK home', exact=True).is_visible()
                    assert disclosure.count() == 1
                    capture(industry + '-forces')
                    disclosure.click()
                    assert disclosure.locator('..').get_attribute('open') is not None
                    if not calibrated:
                        assert page.locator('.p43-evidence > section').count() == 6
                        assert page.get_by_text('Watch:', exact=True).count() == 6
                    disclosure.click()
                    assert not page.get_by_role('heading', name='Published developments').count()
                    assert page.evaluate('document.body.scrollWidth <= innerWidth + 1'), path
                    assert nav.locator('a').all_text_contents() == ['Insight Atlas', 'Explore', 'Explained', 'Sign in']
                visit('/mundara/uk')
                assert not page.get_by_role('link', name='Tools Library', exact=True).count()
                assert not page.get_by_role('link', name='Opportunities', exact=True).count()
                assert page.goto(base + '/mundara/uk?view=tools').status == 403
                visit('/mundara/opportunities?tab=expiring')
                page.get_by_label('Years ahead').select_option('expiring-5')
                page.get_by_role('button', name='Apply filter').click()
                page.wait_for_url('**tab=expiring-5')
                assert page.get_by_label('Years ahead').input_value() == 'expiring-5'
                assert page.evaluate('document.body.scrollWidth <= innerWidth + 1')
                visit('/mundara/uk/central-government/defra?view=inside')
                assert page.get_by_role('heading', name='How the business works').is_visible()
                page.get_by_role('link', name='Set policy and spend limits').click()
                page.wait_for_url('**topic=finance')
                assert page.get_by_role('heading', name='Reported evidence').is_visible()
                visit('/mundara/uk')
                assert nav.locator('a').all_text_contents() == ['Insight Atlas', 'Explore', 'Explained', 'Sign in']
                assert page.goto(base + '/mundara/twins').status == 403
                page.context.add_cookies(
                    [
                        dict(name=k, value=v, url=base + '/', secure=True)
                        for k, v in (pair.split('=', 1) for pair in actor[3]['Cookie'].split('; '))
                    ]
                )
                if width == 1440:
                    visit(technology)
                    page.locator('.product-menu > summary').click(timeout=20000)
                    page.get_by_role('link', name='Illustrative Technology Pipeline', exact=True).click()
                    page.wait_for_url('**/pipeline?scope=industry')
                    assert page.get_by_role('heading', name='Sales pipeline').is_visible()
                    page.get_by_role('link', name='Cooling optimisation', exact=True).click()
                    assert page.get_by_role('region', name='Selected opportunity').is_visible()
                    page.get_by_role('link', name='Open full opportunity', exact=False).click()
                    page.get_by_role('heading', name='Cooling optimisation', level=1).wait_for(state='visible')

                visit('/mundara/uk/banking/lloyds?view=inside')
                assert page.get_by_role('link', name='AI Blueprint').is_visible()
                visit('/mundara/uk/banking/lloyds?view=tools&back=inside')
                assert page.get_by_role('heading', name='Tools Library').is_visible()
                visit('/mundara/uk/banking/lloyds?view=opportunities&topic=qualification')
                assert page.get_by_role('heading', name='Commercial investigation', exact=True).is_visible()
                visit('/mundara/twins')
                assert nav.locator('a').all_text_contents() == [
                    'Insight Atlas',
                    'Explore',
                    'Explained',
                    'My Atlas',
                    'My Profile',
                    'My Opportunities',
                    'Sign out',
                ]
                sector = page.locator('#commercial-quality > details', has_text='Energy & Utilities').first
                sector.locator('summary').first.click()
                sector.locator('summary', has_text='Market evidence').first.click()
                sector.locator('summary', has_text='Watch for a decision').first.click()
                assert sector.locator('[data-review="grid-h127-projects"]').is_visible()
                assert page.evaluate('document.body.scrollWidth <= innerWidth + 1')
                nav.get_by_text('My Opportunities', exact=True).click()
                page.wait_for_url('**/workspace/growth*')
                assert page.locator('h1').first.inner_text() == 'My Opportunities'
                for stage in ('Foresight', 'Discover', 'Shape', 'Pursue', 'Close'):
                    assert page.get_by_role('link', name=f'Open {stage}', exact=True).first.is_visible()
                page.get_by_role('link', name='Open Foresight', exact=True).click()
                page.locator('a[href*="enterprise=lloyds"][href*="view=foresight"]').first.click()
                assert page.get_by_text('Can Lloyds modernise platforms', exact=False).first.is_visible()
                assert page.get_by_role('region', name='Enterprise reinvention').is_visible()
                service_tests = page.locator('summary', has_text='Supporting service tests and enterprise context')
                service_tests.click()
                assert page.get_by_role('heading', name='Enterprise capability map').is_visible()
                page.get_by_role('link', name='Quantum readiness and use cases').click()
                assert page.get_by_role('heading', name='Lloyds Banking Group · Quantum portfolio').is_visible()
                assert page.evaluate('document.body.scrollWidth <= innerWidth + 1')
                page.get_by_role('link', name='Future blueprints').click()

                assert page.evaluate('document.body.scrollWidth <= innerWidth + 1')
                page.get_by_role('link', name='Review signals and offer fit').click()
                assert page.get_by_role('heading', name='Signal radar').is_visible()
                assert page.evaluate('document.body.scrollWidth <= innerWidth + 1')
                visit('/mundara/workspace/growth')

                chooser = page.locator('#choose-opportunity')
                chooser.get_by_text('My saved pursuits', exact=False).first.click()
                chooser.get_by_role('link', name='Local selection', exact=False).click()
                page.wait_for_url('**/pursuits/' + record['id'] + '/storyboard?view=tools')
                visit('/mundara/workspace/growth')
                chooser.locator('summary').nth(1).click()
                if chooser.locator('details').nth(1).locator('a').count():
                    chooser.locator('details').nth(1).locator('a').first.click()
                    page.locator('summary', has_text='Sources and scope').first.click()
                    assert 'ocds-h6vhtk-' in page.locator('main').inner_text()
                for view in ('shape', 'pursue', 'close'):
                    for index in range(3):
                        visit(f'/mundara/workspace/growth?view={view}&focus={index}')
                        metric = page.locator('.phase-metric[aria-current="true"] strong')
                        assert metric.count() == 1
                        if (view, index) in {('shape', 0), ('shape', 1), ('close', 0)}:
                            assert page.locator('article[data-review]').count() == int(metric.inner_text())
                visit('/mundara/workspace/growth?view=shape&focus=0')
                page.locator('select[name="industry"]').select_option('Energy & Utilities')
                page.get_by_role('button', name='Apply filters').click()
                page.get_by_text('No qualifying records', exact=False).first.wait_for()
                assert page.locator('article[data-review]').count() == 0
                assert page.locator('.phase-metric[aria-current="true"] strong').inner_text() == '0'
                assert len(sales_pipeline.list_opportunities(headers=actor[3])) == 1
                if width == 390:
                    nav.get_by_text('Sign out', exact=True).click()
                    page.get_by_role('button', name='Sign out').click()
                    page.wait_for_url(base + '/mundara/uk')
                    assert nav.locator('a').all_text_contents() == ['Insight Atlas', 'Explore', 'Explained', 'Sign in']
                    assert not any(cookie['name'] in {'__Host-flora_session', '__Host-flora_csrf'}
                                   for cookie in page.context.cookies())
                    page.go_back(wait_until='domcontentloaded')
                    page.go_back(wait_until='domcontentloaded')
                    assert not page.get_by_role('heading', name='My Opportunities').count()
                    assert page.goto(base + '/mundara/workspace/growth').status == 403
                    # The isolated provider can issue a new session after revoking the old one.
                    provider['revoked'] = False
                    visit('/auth/sign-in')
                    page.get_by_label('Email', exact=True).fill(EMAIL)
                    page.get_by_label('Password', exact=True).fill(PASSWORD)
                    page.get_by_role('button', name='Sign in').click()
                    page.wait_for_url(base + '/auth/workspace')
                    page.get_by_role('button', name='Select workspace').click()
                    page.wait_for_url('**/mundara/profile*')
                    assert page.get_by_role('heading', name='My Profile').count()
                page.close()
            browser.close()
    finally:
        server.shutdown()
        server.server_close()
