"""Owner-only route checks with the existing local SecurityStore."""
from http.client import HTTPConnection
from http.server import ThreadingHTTPServer
from threading import Thread

from tests.test_flora_security_repair_01b import authority, signed
from cios.applications.flora import mundara_investment
from cios.applications.flora.research_intelligence.source_lifecycle import lifecycle_path
from cios.applications.flora.storage import atomic_write_json
from cios.applications.flora.web import mundara_owner


def test_owner_route_requires_selected_verified_owner(authority, tmp_path, monkeypatch):
    store, _, _, headers, _ = signed(authority, tmp_path)
    atomic_write_json(lifecycle_path(), mundara_investment.revision_snapshot())
    for key, value in {
        'FLORA_MUNDARA_OWNER_REVIEW': '1',
        'FLORA_MUNDARA_OWNER_USER': 'synthetic-human',
        'FLORA_MUNDARA_OWNER_WORKSPACE': 'synthetic-workspace',
    }.items():
        monkeypatch.setenv(key, value)
    with ThreadingHTTPServer(('127.0.0.1', 0), mundara_owner.MundaraOwnerHandler) as server:
        thread = Thread(target=server.serve_forever)
        thread.start()

        def request(path, request_headers=None, method='GET'):
            connection = HTTPConnection('127.0.0.1', server.server_port, timeout=30)
            try:
                connection.request(method, path, headers=request_headers or {})
                response = connection.getresponse()
                return response.status, response.read()
            finally:
                connection.close()

        try:
            uk = '/mundara/uk'
            grid = uk + '/energy/national-grid'
            art = '/mundara/art/energy'
            assert request('/health')[0] == 200
            assert request(uk, {'X-Flora-User': 'synthetic-human', 'X-Flora-Roles': 'owner'})[0] == 403
            assert request(art)[0] == 403
            assert request(art, headers)[0] == 200
            assert request(grid, headers, method='POST')[0] == 403
            assert request(uk + '?workspace_id=other', headers)[0] == 403
            for path in (uk, uk + '/energy', grid):
                status, body = request(path, headers)
                assert status == 200 and '£3.722bn'.encode() in body
            monkeypatch.setenv('FLORA_MUNDARA_OWNER_WORKSPACE', 'another-workspace')
            assert request(grid, headers)[0] == 403
            monkeypatch.setenv('FLORA_MUNDARA_OWNER_WORKSPACE', 'synthetic-workspace')
            monkeypatch.setenv('FLORA_MUNDARA_OWNER_USER', 'another-user')
            assert request(grid, headers)[0] == 403
            monkeypatch.setenv('FLORA_MUNDARA_OWNER_USER', 'synthetic-human')
            monkeypatch.delenv('FLORA_MUNDARA_OWNER_REVIEW')
            assert request(grid, headers)[0] == 403
            monkeypatch.setenv('FLORA_MUNDARA_OWNER_REVIEW', '1')
            snapshot = mundara_investment.revision_snapshot()
            snapshot['revisions'][0]['lifecycle'] = 'withdrawn'
            atomic_write_json(lifecycle_path(), snapshot)
            for path in (uk, uk + '/energy', grid):
                status, body = request(path, headers)
                assert status == 200 and '£3.722bn'.encode() not in body
            store.revoke_offline('synthetic-human', 'synthetic-workspace')
            assert request(grid, headers)[0] == 403
        finally:
            server.shutdown()
            thread.join()
