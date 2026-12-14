"""Actual browser navigation and layout over R2's existing public handler."""

from http.server import ThreadingHTTPServer
from threading import Thread

import pytest
from playwright.sync_api import sync_playwright

from cios.applications.flora.web.app import FloraWebHandler
from tests.test_mundara_colleague_alpha import authority, provider


@pytest.mark.parametrize('engine', ['chromium', 'webkit'])
def test_technology_research_navigation(authority, engine):
    server = ThreadingHTTPServer(('127.0.0.1', 0), FloraWebHandler)
    Thread(target=server.serve_forever, daemon=True).start()
    origin = f'http://127.0.0.1:{server.server_port}'
    industry = origin + '/mundara/uk/technology'
    try:
        with sync_playwright() as playwright:
            options = {'executable_path': '/usr/bin/chromium'} if engine == 'chromium' else {}
            browser = getattr(playwright, engine).launch(**options)
            for width, height in [(1440, 900), (1194, 834), (834, 1194), (390, 844)]:
                page = browser.new_page(viewport={'width': width, 'height': height}, has_touch=width < 1200)
                assert page.goto(industry + '?topic=economics').status == 200
                page.get_by_role('heading', name='UK Digital Sector economics', exact=True).first.wait_for()
                page.get_by_text('£177.2 billion', exact=False).first.wait_for()
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')
                assert page.goto(industry + '?topic=enterprises').status == 200
                page.get_by_role('link', name='ServiceNow', exact=True).click()
                assert page.url.endswith('/technology/servicenow')
                page.get_by_role('link', name='Opportunities', exact=True).first.click()
                page.get_by_role('heading', name='BT expands ServiceNow scope').wait_for()
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')
                page.go_back()
                assert page.url.endswith('/technology/servicenow')
                assert page.goto(origin + '/mundara/twins').status == 403
                page.close()
            browser.close()
    finally:
        server.shutdown()
        server.server_close()
