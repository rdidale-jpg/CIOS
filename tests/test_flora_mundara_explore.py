"""Exercise the anonymous journey through the actual HTTP dispatcher."""
from contextlib import closing
from http.client import HTTPConnection
from http.server import ThreadingHTTPServer
from threading import Thread

from cios.applications.flora import mundara_investment, mundara_views
from cios.applications.flora.research_intelligence.source_lifecycle import lifecycle_path
from cios.applications.flora.storage import atomic_write_json
from cios.applications.flora.web.app import FloraWebHandler


def test_anonymous_explore_and_protected_routes(monkeypatch, tmp_path):
    monkeypatch.setenv('FLORA_DATA_DIR', str(tmp_path))
    monkeypatch.setenv('FLORA_AUTH_PROVIDER', 'local')
    lifecycle = mundara_investment.revision_snapshot()

    with ThreadingHTTPServer(('127.0.0.1', 0), FloraWebHandler) as server:
        thread = Thread(target=server.serve_forever)
        thread.start()

        def request(path, method='GET'):
            with closing(HTTPConnection('127.0.0.1', server.server_port, timeout=20)) as connection:
                connection.request(method, path)
                response = connection.getresponse()
                return response.status, response.getheaders(), response.read()

        try:
            assert request('/health')[0] == 200
            status, _, catalogue = request('/industries')
            assert status == 200
            assert b'href="/mundara/uk"' in catalogue
            for path in mundara_views.LEVELS:
                status, headers, body = request(path)
                assert status == 200
                assert ('Cache-Control', 'no-store') in headers
                assert not any(key == 'Set-Cookie' for key, _ in headers)
                assert '£3.722bn'.encode() in body
                assert b'Evidence and calculation basis' in body
                assert b'NRG-001' not in body
                assert '£28.1bn'.encode() in request(path + '?view=forces')[2]
            assert not lifecycle_path().exists()
            assert request('/mundara/uk', method='HEAD')[0] == 200
            for path in mundara_views.ART_ROUTES:
                status, headers, body = request(path)
                assert status == 200 and ('Content-Type', 'image/webp') in headers
                assert body.startswith(b'RIFF')
            for path in ('/mundara/uk?workspace_id=other', '/mundara/uk?view=inside&view=forces',
                         '/mundara/uk/private', '/blueprint-import/history', '/flora/sales/pipeline'):
                assert request(path)[0] == 403, path
            assert request('/mundara/uk', method='POST')[0] == 403
            assert request('/blueprint-import', method='POST')[0] == 403

            lifecycle['revisions'][0]['lifecycle'] = 'withdrawn'
            atomic_write_json(lifecycle_path(), lifecycle)
            for path in mundara_views.LEVELS:
                status, _, body = request(path)
                assert status == 200
                assert '£3.722bn'.encode() not in body
                assert b'Revision unavailable for calculation' in body
                assert mundara_investment.DOCUMENTS['nrg-ng-h127']['revision'].encode() not in body
                assert '£28.1bn'.encode() in request(path + '?view=forces')[2]
            lifecycle_path().write_text('invalid lifecycle')
            assert '£28.1bn'.encode() not in request('/mundara/uk?view=forces')[2]
        finally:
            server.shutdown()
            thread.join()
