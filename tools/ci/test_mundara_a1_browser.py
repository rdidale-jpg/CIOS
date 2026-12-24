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
                    assert page.evaluate('document.body.scrollWidth <= innerWidth + 1'), path

                def capture(name):
                    # Public-only fixture captures for visual acceptance, never private pages.
                    if width in (834, 1194) and (target := os.getenv('MUNDARA_PUBLIC_CAPTURE_DIR')):
                        directory = Path(target) / engine / str(width)
                        directory.mkdir(parents=True, exist_ok=True)
                        page.locator('.mast').wait_for()
                        page.evaluate('() => Promise.all(Array.from(document.images, image => image.decode().catch(() => {})))')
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
                assert page.locator('main summary', has_text='Source and reporting basis').count()
                assert nav.locator('a').all_text_contents() == ['News', 'Explore', 'Sign in']
                capture('news')
                visit('/mundara/uk')
                assert page.locator('.eng-industry-tile:not(.is-planned) a').count() == 6
                if width == 1194:
                    last = page.locator('.eng-industry-tile:not(.is-planned)').last.bounding_box()
                    assert last['y'] + last['height'] <= height
                capture('gallery')
                assert not page.locator('.eng-anchor').count()
                assert not page.locator('.country-secondary').count()
                country_nav = page.get_by_role('navigation', name='United Kingdom navigation')
                assert country_nav.locator('a').all_text_contents() == ['Economy', 'Industries', 'What’s changing']
                country_nav.get_by_role('link', name='Economy').click()
                assert page.get_by_role('heading', name='How output, income and demand connect').is_visible()
                assert not page.get_by_role('heading', name='Explore the industries').count()
                assert not page.locator('.public-context').count()
                no_repeated_links()
                capture('economy')
                country_nav.get_by_role('link', name='What’s changing').click()
                assert page.get_by_role('region', name='Strategic shifts').is_visible()
                assert page.locator('.p41-force').count() == 6
                assert page.locator('.p43-evidence').count() == 1
                assert page.locator('main a:visible').count() == 0
                capture('uk-forces')
                for industry, enterprise, opening in (
                    ('banking', 'lloyds', 'Different banking models'),
                    ('aviation', 'easyjet', 'What makes a route profitable?'),
                    ('energy', 'national-grid', None),
                    ('technology', 'arm', 'UK Digital Sector economics'),
                    ('central-government', 'defra', None),
                    ('telecommunications', 'bt', 'Connectivity underpins other industries'),
                ):
                    path = f'/mundara/uk/{industry}'
                    visit(path)
                    if opening:
                        assert page.get_by_role('heading', name=opening, exact=True).first.is_visible()
                    tabs = page.get_by_role('navigation', name='Perspectives')
                    assert tabs.locator('a').all_text_contents() == ['Overview', 'How it works', 'Enterprises', 'What’s changing']
                    assert page.locator('.p41-context').count() == 1
                    assert not page.locator('.public-context, .place-switcher, .p41-crumbs').count()
                    assert page.locator('.p41-context').bounding_box()['height'] < (195 if width < 520 else 165)
                    assert page.locator('header.mast nav').count() == 1
                    subject = page.locator('.p41-subject').bounding_box()
                    art = page.locator('.p41-subject img').bounding_box()
                    assert art['width'] >= subject['width'] - 2 and art['height'] >= 80
                    assert page.locator('.p41-subject img').evaluate('(image) => image.decode().then(() => image.naturalWidth > 0)')
                    no_repeated_links()
                    assert not page.locator('main .district-map').count()
                    capture(industry + '-overview')
                    tabs.get_by_role('link', name='How it works').click()
                    assert tabs.get_by_role('link', name='How it works').get_attribute('aria-current') == 'page'
                    assert not page.get_by_role('heading', name='Intelligence Desk').count()
                    assert not page.locator('.public-context, .place-switcher, .p41-example').count()
                    no_repeated_links()
                    capture(industry + '-how-it-works')
                    assert page.evaluate('document.body.scrollWidth <= innerWidth + 1'), path
                    tabs.get_by_role('link', name='Enterprises').click()
                    assert tabs.get_by_role('link', name='Enterprises').get_attribute('aria-current') == 'page'
                    assert page.get_by_role('heading', name='Enterprises and participants').is_visible()
                    assert not page.locator('.public-context, .place-switcher').count()
                    anchor = page.locator(f'main a[href="{path}/{enterprise}"]').first
                    assert anchor.is_visible()
                    capture(industry + '-enterprises')
                    anchor.click()
                    assert page.url.split('?')[0].endswith(path + '/' + enterprise)
                    assert page.get_by_role('navigation', name='Parent industry').is_visible()
                    page.go_back(wait_until='domcontentloaded')
                    assert page.get_by_role('heading', name='Enterprises and participants').is_visible()
                    assert page.evaluate('document.body.scrollWidth <= innerWidth + 1'), path
                    tabs.get_by_role('link', name='What’s changing').click()
                    assert page.get_by_role('region', name='PESTLE analysis').is_visible()
                    assert page.get_by_role('region', name='SWOT analysis').is_visible()
                    assert page.locator('.p41-force').count() == 6
                    assert page.locator('.p43-shifts > article').count() == 3
                    assert page.locator('.p41-swot > article').count() == 4
                    brief = page.locator('.p43-brief').bounding_box()
                    if width >= 768:
                        assert brief['y'] < height * .55
                    else:
                        assert page.get_by_role('link', name='Back a screen', exact=True).is_visible()
                    assert page.locator('.p43-shifts').is_visible()
                    if width == 1194:
                        pestle = page.get_by_role('region', name='PESTLE analysis').bounding_box()
                        swot = page.get_by_role('region', name='SWOT analysis').bounding_box()
                        assert abs(pestle['y'] - swot['y']) <= 2 and swot['y'] < height
                    if industry in ('aviation','banking'):
                        assert page.locator('main .p41-force a[href*="view=forces&topic="]').count() == 6
                    else:
                        assert page.locator('main a:visible').count() == 0
                    assert page.get_by_role('link', name='Back a screen', exact=True).is_visible()
                    assert page.get_by_role('link', name='UK home', exact=True).is_visible()
                    disclosure = page.locator('.p43-evidence > summary')
                    assert disclosure.count() == 1
                    capture(industry + '-forces')
                    disclosure.click()
                    assert page.locator('.p43-evidence > section').count() == 6
                    assert page.get_by_text('Watch:', exact=True).count() == 6
                    assert page.locator('.p43-evidence').get_attribute('open') is not None
                    disclosure.click()
                    assert not page.locator('.public-context, .place-switcher').count()
                    assert not page.get_by_role('heading', name='Published developments').count()
                    assert page.evaluate('document.body.scrollWidth <= innerWidth + 1'), path
                    page.evaluate('window.scrollTo(0, Math.min(600, document.documentElement.scrollHeight - innerHeight))')
                    assert abs(page.locator('header.mast').bounding_box()['y']) <= 2
                    assert nav.locator('a').all_text_contents() == ['News', 'Explore', 'Sign in']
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
                assert nav.locator('a').all_text_contents() == ['News', 'Explore', 'Sign in']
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
                    'News',
                    'Explore',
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
                    assert nav.locator('a').all_text_contents() == ['News', 'Explore', 'Sign in']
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
