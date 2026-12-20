"""Manual paired browser benchmark.

Run with pytest -s on both checkouts. For the old checkout, copy this file there
or set PYTHONPATH to that checkout. A fixed delay models provider transport;
the fixture never contacts Supabase or a production workspace.
"""
import json
from http.server import ThreadingHTTPServer
from shutil import which
import ssl
import subprocess
from threading import Thread
from time import perf_counter, sleep
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright

from cios.applications.flora import supabase_identity
from cios.applications.flora.mundara_growth import url
from cios.applications.flora.web.app import FloraWebHandler
from tests.test_mundara_colleague_alpha import actor, authority, provider


def test_click_to_usable_content(actor, provider, monkeypatch, tmp_path):
    with actor[0].transaction() as store:
        store.execute('UPDATE memberships SET enterprises=?', ('["workspace:all"]',))
    original = supabase_identity.Provider.request
    provider_samples = []

    def delayed(self, method, path, **kwargs):
        if (method, path) != ('GET', '/user'):
            return original(self, method, path, **kwargs)
        start = perf_counter()
        sleep(.05)
        try:
            return original(self, method, path, **kwargs)
        finally:
            provider_samples.append(1000 * (perf_counter() - start))

    monkeypatch.setattr(supabase_identity.Provider, 'request', delayed)
    key, certificate = tmp_path / 'key', tmp_path / 'cert'
    subprocess.run(
        ['openssl', 'req', '-x509', '-newkey', 'rsa:2048', '-nodes', '-subj', '/CN=localhost',
         '-keyout', str(key), '-out', str(certificate), '-days', '1'],
        check=True, capture_output=True,
    )
    tls = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    tls.load_cert_chain(certificate, key)
    with ThreadingHTTPServer(('127.0.0.1', 0), FloraWebHandler) as server:
        server.socket = tls.wrap_socket(server.socket, server_side=True)
        Thread(target=server.serve_forever, daemon=True).start()
        origin = f'https://localhost:{server.server_port}'
        monkeypatch.setenv('FLORA_PUBLIC_ORIGIN', origin)
        try:
            with sync_playwright() as playwright:
                browser = playwright.chromium.launch(
                    **({'executable_path': which('chromium')} if which('chromium') else {})
                )
                page = browser.new_page(viewport={'width': 834, 'height': 1194},
                                        has_touch=True, ignore_https_errors=True)
                cases = [
                    ('UK → Banking', '/mundara/uk', 'a[href="/mundara/uk/banking"]', 'main h1'),
                    ('Banking → Lloyds', '/mundara/uk/banking', 'a[href*="/banking/lloyds"]', 'main h1'),
                    ('Defra evidence', '/mundara/uk/central-government/defra?view=inside',
                     'role=link[name="Set policy and spend limits"]', 'role=heading[name="Reported evidence"]'),
                ]
                for name, start, control, usable in cases:
                    _measure(page, origin, name, start, control, usable, provider_samples)

                page.context.add_cookies([
                    dict(name=k, value=v, url=origin + '/', secure=True)
                    for k, v in (item.split('=', 1) for item in actor[3]['Cookie'].split('; '))
                ])
                cases = [
                    ('Home → Foresight', url(), 'role=link[name="Open Foresight"]', 'role=heading[name="Choose an Enterprise Twin"]'),
                    ('Foresight → Lloyds', url('foresight'), 'a[href*="enterprise=lloyds"][href*="view=foresight"]',
                     'role=heading[name="Future enterprise blueprint"]'),
                    ('Lloyds → quantum', url('foresight', enterprise='lloyds'),
                     'role=link[name="Quantum readiness and use cases"]', 'role=heading[name="Lloyds Banking Group · Quantum portfolio"]'),
                    ('Quantum → blueprint', url('foresight', enterprise='lloyds', lens='quantum'),
                     'role=link[name="Future blueprints"]', 'role=heading[name="Future enterprise blueprint"]'),
                    ('Home → Discover', url(), 'role=link[name="Open Discover"]', 'role=heading[name="Signal radar"]'),
                    ('Home → Shape', url(), 'role=link[name="Open Shape"]', 'main h1'),
                    ('Home → Pipeline', url(), 'role=link[name="Open Close"]', 'role=link[name="My Pipeline"]'),
                ]
                for name, start, control, usable in cases:
                    _measure(page, origin, name, start, control, usable, provider_samples)
                _measure(page, origin, 'Switch Lloyds → easyJet',
                         url('foresight', enterprise='lloyds'),
                         'role=button[name="Open enterprise"]',
                         'role=heading[name="Future enterprise blueprint"]', provider_samples,
                         enterprise='easyjet')
                browser.close()
        finally:
            server.shutdown()


def _measure(page, origin, name, start, control, usable, provider_samples, *, enterprise=None):
    # The first sample warms this journey; it is reported separately.
    for sample in range(7):
        assert page.goto(origin + start, wait_until='load').ok
        if enterprise:
            page.locator('select[name=enterprise]').select_option(enterprise)
        control_element = page.locator(control).first
        control_element.wait_for()
        provider_samples.clear()
        control_element.evaluate('element => element.addEventListener("click", '
                                 '() => sessionStorage.setItem("e1-click", String(performance.timeOrigin + performance.now())), '
                                 '{capture: true, once: true})')
        with page.expect_navigation(wait_until='domcontentloaded') as navigation:
            control_element.click()
        assert navigation.value.ok
        if enterprise:
            assert f'enterprise={enterprise}' in page.url
        page.locator(usable).first.wait_for()
        elapsed = page.evaluate('''() => new Promise(done => requestAnimationFrame(() => requestAnimationFrame(() => {
          const started = Number(sessionStorage.getItem('e1-click'));
          sessionStorage.removeItem('e1-click');
          done(started ? Math.round(performance.timeOrigin + performance.now() - started) : null);
        })))''')
        assert elapsed is not None
        assert urlsplit(page.url).netloc == urlsplit(origin).netloc
        timing = page.evaluate('''() => {
          const n = performance.getEntriesByType('navigation')[0];
          const assets = performance.getEntriesByType('resource').filter(r => r.initiatorType === 'img');
          return {ttfb_ms: Math.round(n.responseStart), html_bytes: n.encodedBodySize,
                  assets_loaded: assets.length, asset_transfer_bytes: assets.reduce((n, r) => n + r.transferSize, 0)};
        }''')
        print(json.dumps(dict(journey=name, sample=sample, usable_ms=elapsed,
                              provider_calls=len(provider_samples), provider_ms=round(sum(provider_samples)),
                              **timing)), flush=True)
