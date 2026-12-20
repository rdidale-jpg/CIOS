from http.server import ThreadingHTTPServer
from threading import Thread
import ssl
import sqlite3
from contextlib import closing
import subprocess

import pytest
from playwright.sync_api import expect, sync_playwright
from cios.applications.flora.web.app import FloraWebHandler
from tests.test_mundara_colleague_alpha import actor, authority, provider, EMAIL, PASSWORD

@pytest.mark.parametrize('engine',['chromium','webkit'])
def test_welcome_journey(actor, monkeypatch, tmp_path, engine):
    server = ThreadingHTTPServer(('127.0.0.1',0), FloraWebHandler)
    key, crt = tmp_path/'key', tmp_path/'cert'
    subprocess.run(['openssl','req','-x509','-newkey','rsa:2048','-nodes','-subj','/CN=localhost',
                    '-keyout',str(key),'-out',str(crt),'-days','1'], capture_output=True, check=True)
    tls = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    tls.load_cert_chain(crt,key)
    server.socket = tls.wrap_socket(server.socket, server_side=True)
    Thread(target=server.serve_forever, daemon=True).start()
    base = f'https://localhost:{server.server_port}'
    monkeypatch.setenv('FLORA_PUBLIC_ORIGIN', base)
    try:
        with sync_playwright() as p:
            browser = getattr(p,engine).launch(**({'executable_path':'/usr/bin/chromium'} if engine=='chromium' else {}))
            def session(width,height):
                return browser.new_page(viewport={'width':width,'height':height}, has_touch=width<1200, ignore_https_errors=True)
            def login(page):
                assert page.goto(base+'/auth/sign-in').status == 200
                page.get_by_label('Email').fill(EMAIL)
                page.get_by_label('Password',exact=True).fill(PASSWORD)
                page.get_by_role('button',name='Sign in',exact=True).click()
                page.get_by_role('button',name='Select workspace').click()
            for width,height in [(1440,900),(834,1194),(1194,834),(390,844)]:
                page=session(width,height)
                assert page.goto(base+'/mundara/uk').status == 200
                nav=page.get_by_role('navigation',name='Primary',exact=True)
                assert nav.get_by_role('link',name='Sign in',exact=True).count()==1
                assert not nav.get_by_role('link',name='Register').count()
                nav.get_by_role('link',name='Sign in',exact=True).click()
                page.get_by_role('heading',name='Welcome to Mundara').wait_for()
                password = page.get_by_label('Password', exact=True)
                password.fill(PASSWORD)
                show = page.get_by_role('button', name='Show password', exact=True)
                hide = page.get_by_role('button', name='Hide password', exact=True)
                if width < 1200:
                    show.tap()
                    expect(password).to_have_attribute('type', 'text')
                    expect(password).to_have_value(PASSWORD)
                    hide.tap()
                else:
                    show.click()
                    assert password.get_attribute('type') == 'text' and password.input_value() == PASSWORD
                    hide.click()
                expect(password).to_have_attribute('type', 'password')
                expect(password).to_have_value(PASSWORD)
                page.get_by_role('button', name='Show password', exact=True).focus()
                page.keyboard.press('Space')
                assert password.get_attribute('type') == 'text'
                assert page.get_by_role('button', name='Hide password', exact=True).get_attribute('aria-pressed') == 'true'
                page.get_by_role('link',name='Forgot your password?').click()
                assert page.url.endswith('/auth/forgot-password')
                assert page.locator('input[type=password]').count()==0
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')
                login(page)
                page.get_by_role('heading',name='About me').wait_for()
                assert page.get_by_role('heading', name='My Profile', exact=True).is_visible()
                assert page.get_by_role('navigation', name='Profile sections').get_by_role('heading', name='My commercial focus').is_visible()
                assert page.get_by_role('navigation', name='Profile sections').get_by_role('heading', name='Preferences').is_visible()
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')
                page.wait_for_function("[...document.querySelectorAll('.profile-banner img,.profile-rail img')].every(i => i.complete && i.naturalWidth>0)")
                if width == 834:
                    assert page.locator('.profile-rail').is_visible()
                    page.emulate_media(media='print')
                    assert not page.locator('.profile-rail').is_visible()
                    assert page.locator('.profile-panel').is_visible()
                    page.emulate_media(media='screen')
                    assert page.locator('.profile-rail').is_visible()
                if width==1440:
                    page.get_by_label('Name',exact=True).fill('Test sales user')
                    page.get_by_label('Primary country').select_option('United Kingdom')
                    page.get_by_label('Commercial work profile').select_option('Sales leadership')
                    with closing(sqlite3.connect(actor[0].path)) as writer:
                        writer.execute('BEGIN IMMEDIATE')
                        with page.expect_response(lambda r: r.url.endswith('/profile/save') and r.status == 503):
                            page.get_by_role('button',name='Finish later').click()
                        assert page.get_by_label('Name',exact=True).input_value() == 'Test sales user'
                        writer.rollback()
                    page.get_by_role('link',name='Finish setting up My Profile').click()
                    assert page.get_by_label('Name',exact=True).input_value()=='Test sales user'
                else:
                    assert page.get_by_label('Name',exact=True).input_value()=='Test sales user'
                if width==390:
                    page.get_by_role('button',name='Save and continue').click()
                    page.get_by_label('Organisation',exact=True).fill('easyJet')
                    page.get_by_role('button',name='Save and continue').click()
                    page.get_by_label('Personal propositions').fill('Example private proposition')
                    page.get_by_text('Browse other offers',exact=True).click()
                    page.locator('.profile-choices details summary').first.click()
                    first=page.locator('input[name=selected_offer_ids]:visible').first
                    first.check()
                    chosen=first.get_attribute('value')
                    page.get_by_role('button',name='Save and continue').click()
                    page.get_by_text('Industries · 0 selected',exact=True).click()
                    page.get_by_label('Commercial Aviation',exact=True).check()
                    page.get_by_text('Priority accounts · 0 selected',exact=True).click()
                    page.get_by_label('easyJet',exact=True).last.check()
                    page.get_by_role('button',name='Save and continue').click()
                    page.get_by_label('Commercial objectives').fill('Build account coverage')
                    page.get_by_role('button',name='Save and continue').click()
                    page.wait_for_url('**/mundara/workspace/growth?view=home')
                    page.get_by_role('navigation',name='Your focus').get_by_role('link',name='easyJet').wait_for()
                    page.goto(base+'/mundara/profile?section=offers')
                    assert page.locator('input[value="'+chosen+'"]').is_checked()
                    page.goto(base+'/mundara/profile?section=ambitions')
                    page.get_by_label('After sign-in').select_option('explore')
                    page.get_by_role('button',name='Save and continue').click()
                    page.get_by_role('status').wait_for()
                    page.wait_for_function("!document.querySelector('.profile-form').hasAttribute('aria-busy')")
                    fresh=session(width,height)
                    login(fresh)
                    fresh.wait_for_url('**/mundara/uk')
                    assert fresh.goto(base+'/mundara/uk?topic=industries').status==200
                    assert fresh.locator('a[href="/mundara/uk/banking"]').count()>0
                    fresh.close()
                page.close()
            browser.close()
    finally:
        server.shutdown()
        server.server_close()
