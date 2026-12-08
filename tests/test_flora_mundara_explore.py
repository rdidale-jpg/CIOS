"""Exercise the anonymous journey through the actual HTTP dispatcher."""
from contextlib import closing
from http.client import HTTPConnection
from http.server import ThreadingHTTPServer
from threading import Thread

from cios.applications.flora import mundara_experience as experience, mundara_investment, mundara_views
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
            status, _, home = request('/')
            assert status == 200 and b'A living model of the economic world.' in home
            for route in ('/mundara/uk', '/mundara/scenarios', '/mundara/growth', '/flora'):
                assert f'href="{route}"'.encode() in home
                assert request(route)[0] == 200
            assert b'The shape of the UK economy' in request('/flora')[2]
            for story in (b'Look beyond the headlines', b'What if?', b'Mundara Growth'):
                assert story in home
            assert b'Contribution by SIC section' in request(experience.ROOT + '?topic=production')[2]
            assert b'Illustrative net margin' in request('/mundara/scenarios?cost=1.5')[2]
            assert b'0.5%' in request('/mundara/scenarios?cost=1.5')[2]
            assert b'Investment reconciliation' in request(experience.GRID + '?topic=investment')[2]
            assert request(experience.ROOT + '?view=forces&topic=production')[0] == 403
            assert request('/mundara/scenarios?cost=99')[0] == 403
            status, _, catalogue = request('/industries')
            assert status == 200
            assert b'href="/mundara/uk"' in catalogue
            for path in experience.PLACES:
                for view in mundara_views.VIEWS:
                    status, headers, body = request(path + '?view=' + view)
                    assert status == 200
                    assert ('Cache-Control', 'no-store') in headers
                    assert not any(key == 'Set-Cookie' for key, _ in headers)
                    assert b'Intelligence Desk' in body
                    assert b'NRG-001' not in body
            for view in mundara_views.VIEWS:
                body = request(experience.ROOT + '?view=' + view)[2]
                assert '£3.722bn'.encode() not in body
                assert '£28.1bn'.encode() not in body
            assert '£2.62tn'.encode() in request(experience.ROOT)[2]
            assert '£3.722bn'.encode() in request(experience.GRID)[2]
            assert '£28.1bn'.encode() in request(experience.GRID + '?view=forces')[2]
            assert b'Different businesses, different returns' in request(experience.BANKING + '/lloyds')[2]
            assert b'356 aircraft' in request(experience.AVIATION + '/easyjet')[2]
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
            for path in (experience.GRID, experience.ENERGY):
                status, _, body = request(path)
                assert status == 200
                assert '£3.722bn'.encode() not in body
                assert b'Revision unavailable for calculation' in body
                assert mundara_investment.DOCUMENTS['nrg-ng-h127']['revision'].encode() not in body
                assert '£28.1bn'.encode() in request(path + '?view=forces')[2]
            lifecycle_path().write_text('invalid lifecycle')
            assert '£28.1bn'.encode() not in request(experience.GRID + '?view=forces')[2]
        finally:
            server.shutdown()
            thread.join()
