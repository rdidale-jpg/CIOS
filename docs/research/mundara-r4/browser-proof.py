"""Exercise Government and Defra against an isolated running application."""
import argparse
from http.server import ThreadingHTTPServer
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread

from playwright.sync_api import sync_playwright

from cios.applications.flora import mundara_government_evidence as evidence
from cios.applications.flora.research_intelligence.source_lifecycle import lifecycle_path
from cios.applications.flora.storage import atomic_write_json
from cios.applications.flora.web.app import FloraWebHandler

UK = '/mundara/uk'
GOVERNMENT = UK + '/central-government'
DEFRA = GOVERNMENT + '/defra'


class QuietHandler(FloraWebHandler):
    def log_message(self, *_):
        pass


def capture(browser, base):
    results = []
    for width, height in ((1440, 900), (1194, 834), (834, 1194), (390, 844)):
        with browser.new_context(viewport={'width': width, 'height': height}, has_touch=width < 1300) as context:
            page = context.new_page()
            assert page.goto(base + UK).ok
            page.locator(f'a[href^="{GOVERNMENT}"]').first.click()
            assert '/central-government' in page.url
            assert page.get_by_text('Defra’s operating and capital budgets').is_visible()
            page.locator(f'a[href^="{DEFRA}"]').first.click()
            assert '/defra' in page.url
            page.get_by_text('Evidence and limits', exact=True).first.click()
            assert page.get_by_text('PDF page 67, audited financial analysis', exact=False).is_visible()
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            for path in (GOVERNMENT, DEFRA):
                for view in ('landscape', 'inside', 'forces', 'opportunities'):
                    assert page.goto(f'{base}{path}?view={view}').ok
                    assert page.get_by_role('heading', name='What the evidence shows').is_visible()
                    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
                assert page.reload().ok
                assert page.get_by_text('Out-of-hours monitoring is allocated').is_visible()
            assert page.goto(base + '/mundara/workspace/growth').status in (401, 403)
            results.append({'browser': browser.browser_type.name, 'viewport': [width, height],
                            'anonymous_growth': 'denied', 'native_views': 8, 'navigation_and_evidence': 'pass'})
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--engine', choices=('chromium', 'webkit'), required=True)
    parser.add_argument('--executable', type=Path)
    args = parser.parse_args()
    with TemporaryDirectory(prefix='r4-browser-') as data:
        os.environ['FLORA_DATA_DIR'] = data
        revisions = [{'url': document[0], 'sha256': document[1], 'lifecycle': 'current'}
                     for document in (evidence._DEFRA, evidence._DRAINAGE, evidence._MONITORING)]
        atomic_write_json(lifecycle_path(), {'schema_version': '1.0', 'revisions': revisions})
        with ThreadingHTTPServer(('127.0.0.1', 0), QuietHandler) as server, sync_playwright() as playwright:
            thread = Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                launcher = getattr(playwright, args.engine)
                kwargs = {'executable_path': args.executable} if args.executable else {}
                with launcher.launch(**kwargs) as browser:
                    results = capture(browser, f'http://127.0.0.1:{server.server_port}')
                print(json.dumps(results, indent=2))
            finally:
                server.shutdown()


if __name__ == '__main__':
    main()
