"""Exercise the anonymous journey through the actual HTTP dispatcher."""
from contextlib import closing
from http.client import HTTPConnection
from html.parser import HTMLParser
from http.server import ThreadingHTTPServer
from threading import Thread

from cios.applications.flora import mundara_experience as experience, mundara_investment, mundara_views
from cios.applications.flora.research_intelligence.source_lifecycle import lifecycle_path
from cios.applications.flora.storage import atomic_write_json
from cios.applications.flora.web.app import FloraWebHandler


class Links(HTMLParser):
    def __init__(self, body):
        super().__init__()
        self.hrefs = []
        self.feed(body.decode())

    def handle_starttag(self, tag, attributes):
        if tag == 'a' and (href := dict(attributes).get('href')):
            self.hrefs.append(href)


def test_anonymous_explore_and_protected_routes(monkeypatch, tmp_path):
    monkeypatch.setenv('FLORA_DATA_DIR', str(tmp_path))
    monkeypatch.setenv('FLORA_AUTH_PROVIDER', 'local')
    lifecycle = mundara_investment.revision_snapshot()

    with ThreadingHTTPServer(('127.0.0.1', 0), FloraWebHandler) as server:
        thread = Thread(target=server.serve_forever)
        thread.start()

        def request(path, method='GET', headers=None):
            with closing(HTTPConnection('127.0.0.1', server.server_port, timeout=20)) as connection:
                connection.request(method, path, headers=headers or {})
                response = connection.getresponse()
                return response.status, response.getheaders(), response.read()

        try:
            assert request('/health')[0] == 200
            art_status, art_headers, artwork = request('/mundara/art/uk')
            assert art_status == 200 and artwork
            art_headers = dict(art_headers)
            assert art_headers['Cache-Control'] == 'public, no-cache'
            status, headers, body = request('/mundara/art/uk', headers={'If-None-Match': art_headers['ETag']})
            assert status == 304 and body == b'' and dict(headers)['ETag'] == art_headers['ETag']

            status, _, home = request('/')
            assert status == 200 and b'<h1>Insight Atlas</h1>' in home
            assert 'Explore the industries shaping the UK'.encode() in home
            navigation = home.split(b'<nav aria-label="Primary">',1)[1].split(b'</nav>',1)[0]
            import re
            assert re.findall(rb'>([^<>]+)</a>', navigation) == [b'Insight Atlas', b'Explore', b'Explained', b'Sign in']
            for route in ('/mundara/uk', '/mundara/opportunities', '/mundara/profile', '/mundara/growth', '/flora'):
                assert request(route)[0] == 200
            for route in ('/', '/mundara/editions?period=monthly', '/mundara/editions?period=weekly&story=gdp',
                          '/mundara/uk?topic=fiscal'):
                assert all(experience.visitor_link(href) for href in Links(request(route)[2]).hrefs), route
            assert b'Sign in to personalise News' not in home
            assert b'Explore connected intelligence' not in home
            assert b'Explore the enterprise and its evidence' not in home
            assert b'Source and reporting basis' in home
            assert Links(home).hrefs.count('/auth/sign-in') == 1
            assert b'ed-news-heading' in home and b'Intelligence editions' in home
            economy = request(experience.ROOT + '?topic=economy')[2]
            assert b'class="p41-context"' in economy and b'class="p41-subject"' in economy
            assert b'<h2>Explore the industries</h2>' not in economy
            assert b'How output, income and demand connect' in economy
            assert b'>Fiscal history</a>' in economy
            assert experience.ROOT + '?topic=coverage' in Links(economy).hrefs
            forces = request(experience.ROOT + '?view=forces')[2]
            assert b'Forces shaping the UK' in forces and b'Policy timetable' in forces
            assert b'Evidence and limits' in forces
            assert b'The strategic shifts' in forces
            assert b'class="p43-evidence"' in forces
            assert b'Trace infrastructure dependencies' not in economy
            assert experience.ROOT + '?view=forces&topic=environmental' in Links(forces).hrefs
            assert request('/mundara/opportunities?tab=pipeline')[0] == 403
            assert b'invitation only' in request('/auth/register')[2]
            assert request('/mundara/manage-users')[0] == 403
            denied, _, recovery = request('/mundara/workspace/growth')
            assert denied == 403 and b'Workspace unavailable' in recovery and b'Explore Groe' in recovery
            assert b'My Opportunities' not in recovery
            assert b'The shape of the UK economy' in request('/flora')[2]
            assert b'Public commercial evidence' in request('/mundara/opportunities')[2]
            guest_profile = request('/mundara/profile')[2]
            assert b'Sign in to manage your preferences' in guest_profile
            assert b'My saved pursuits' not in guest_profile
            assert b'Industry landscape' in request(experience.ROOT)[2]
            facets = {'': b'Industries', '?topic=economy': b'Economy', '?view=forces': 'What’s changing'.encode(),
                      '?view=inside': b'Economy', '?topic=fiscal': b'Economy', '?topic=coverage': None}
            for query, selected in facets.items():
                status, _, country = request(experience.ROOT + query)
                assert status == 200
                assert country.count(b'aria-label="United Kingdom navigation"') == 1
                country_nav = country.split(b'aria-label="United Kingdom navigation">', 1)[1].split(b'</nav>', 1)[0]
                assert re.findall(rb'>([^<>]+)</a>', country_nav) == [b'Economy', b'Industries', 'What’s changing'.encode()]
                assert re.findall(rb'aria-current="page"[^>]*>([^<>]+)</a>', country_nav) == ([selected] if selected else [])
                assert b'aria-label="Coverage and methodology"' not in country
                assert b'<details class="public-context"' not in country
            assert request(experience.ROOT)[2].count(b'Planned coverage (19)') == 1
            filtered = request(experience.ROOT+'?find=Banking&domain=&coverage=developed')[2]
            assert experience.BANKING in Links(filtered).hrefs and experience.AVIATION not in Links(filtered).hrefs
            assert experience.BANKING + '/lloyds' not in Links(filtered).hrefs
            enterprise_search = request(experience.ROOT+'?find=Lloyds&coverage=developed')[2]
            assert experience.BANKING in Links(enterprise_search).hrefs
            assert experience.AVIATION not in Links(enterprise_search).hrefs
            assert b'class="eng-anchor"' not in request(experience.ROOT)[2]
            assert b'Fiscal history' in request(experience.ROOT+'?topic=fiscal')[2]
            assert b'Monthly archive' in request('/mundara/editions?period=monthly')[2]
            story = request('/mundara/editions?period=weekly&story=gdp')[2]
            assert b'Services led UK growth' in story and b'Return to the edition' in story
            assert b'Explore connected intelligence' not in story and b'Follow the story' not in story
            for method in ('GET', 'HEAD'):
                assert request(experience.GRID+'?view=tools&back=inside', method=method)[0] == 403
            assert request(experience.ROOT+'?view=tools&back=landscape.production')[0] == 403
            assert request(experience.GRID+'?view=tools&back=landscape.production')[0] == 403
            assert b'Contribution by SIC section' in request(experience.ROOT + '?topic=production')[2]
            assert request('/mundara/scenarios?cost=1.5')[0] == 403
            assert b'Investment reconciliation' in request(experience.GRID + '?topic=investment')[2]
            assert request(experience.ROOT + '?view=forces&topic=production')[0] == 403
            assert request('/mundara/scenarios?cost=99')[0] == 403
            status, _, catalogue = request('/industries')
            assert status == 200
            assert b'href="/mundara/uk"' in catalogue
            visitor_views = ('landscape', 'forces', 'inside')
            for path in experience.PLACES:
                for view in visitor_views:
                    status, headers, body = request(path + '?view=' + view)
                    assert status == 200
                    assert ('Cache-Control', 'no-store') in headers
                    assert not any(key == 'Set-Cookie' for key, _ in headers)
                    assert b'Intelligence Desk' not in body
                    assert b'<details class="public-context"' not in body
                    assert b'Explore another industry' not in body
                    assert b'Explore related strategic evidence' not in body
                    assert b'Topics and related places' not in body
                    assert b'class="p41-example"' not in body
                    if path != experience.ROOT:
                        tabs = body.split(b'aria-label="Perspectives">', 1)[1].split(b'</nav>', 1)[0]
                        expected = [b'Overview', b'How it works']
                        if experience.PLACES[path].parent == experience.ROOT:
                            expected += [b'Enterprises']
                        expected += ['What’s changing'.encode()]
                        assert re.findall(rb'>([^<>]+)</a>', tabs) == expected
                        assert b'class="p41-context"' in body
                    assert b'NRG-001' not in body
                    assert all(experience.visitor_link(href) for href in Links(body).hrefs), (path, view)
                assert request(path + '?view=opportunities')[0] == 403
            for view in visitor_views:
                body = request(experience.ROOT + '?view=' + view)[2]
                assert '£3.722bn'.encode() not in body
                assert '£28.1bn'.encode() not in body
            assert '£2.62tn'.encode() in request(experience.ROOT+'?topic=economy')[2]
            assert '£3.722bn'.encode() in request(experience.GRID)[2]
            assert '£28.1bn'.encode() in request(experience.GRID + '?view=forces')[2]
            assert b'Different businesses, different returns' in request(experience.BANKING + '/lloyds')[2]
            assert b'356 aircraft' in request(experience.AVIATION + '/easyjet')[2]
            assert not lifecycle_path().exists()
            from cios.applications.flora import mundara_connections as connections
            reference_pairs = (
                (experience.BANKING, experience.BANKING + '/lloyds'),
                (experience.AVIATION, experience.AVIATION + '/easyjet'),
                (experience.ENERGY, experience.GRID),
                (connections.TECH, connections.ARM),
                (connections.GOV, connections.DEFRA),
                (experience.TELECOM, connections.BT),
            )
            for industry, enterprise in reference_pairs:
                industry_html = request(industry + '?view=inside')[2]
                assert b'class="p41-example"' not in industry_html
                assert request(enterprise + '?view=inside')[0] == 200
                directory_url = industry + '?view=landscape&topic=enterprises'
                status, _, directory_body = request(directory_url)
                assert status == 200
                assert enterprise in Links(directory_body).hrefs
                tabs = directory_body.split(b'aria-label="Perspectives">', 1)[1].split(b'</nav>', 1)[0]
                assert re.findall(rb'aria-current="page"[^>]*>([^<>]+)</a>', tabs) == [b'Enterprises']
                assert all(experience.visitor_link(href) for href in Links(directory_body).hrefs)
                assert b'aria-label="PESTLE analysis"' not in directory_body
                assert b'Explore another industry' not in directory_body
                strategic = request(industry + '?view=forces')[2]
                assert b'aria-label="PESTLE analysis"' in strategic and b'aria-label="SWOT analysis"' in strategic
                assert b'<h2>Published developments</h2>' not in strategic
                assert b'<h2>Future outlook</h2>' in strategic
                assert strategic.count(b'class="p41-force"') == 6
                assert b'class="p43-shifts"' in strategic and b'class="p43-evidence"' in strategic
                assert b'Evidence and limitations' in strategic
                assert strategic.count(b'<strong>Watch:</strong>') == 6
                opening = request(industry)[2]
                for label in (b'Explore UK Digital Sector economics', b'Compare providers in detail',
                              b'Trace infrastructure dependencies', b'>Inspect evidence</a>'):
                    assert label not in opening

                assert request(industry + '?view=inside&topic=enterprises')[0] == 403
                status, _, detail = request(enterprise + '?view=opportunities&topic=qualification')
                assert status == 403 and b'Buyer, budget and award remain unconfirmed' not in detail
                assert request(enterprise + '?view=tools&back=opportunities.qualification')[0] == 403
            assert request(connections.TECH + '?topic=economics')[0] == 200
            assert request('/industries/technology/experience/participants')[0] == 200
            assert b'class="p43-districts"' in request(connections.TECH)[2]
            directory = request(connections.TECH + '?topic=frontier')[2]
            assert f'href="{connections.ARM}"'.encode() in directory
            legacy = '/industries/technology/experience/operating-model'
            for reading in ('facts', 'insight'):
                status, _, arm = request(legacy + '?enterprise=arm&reading=' + reading)
                assert status == 200 and b'Inside Arm' in arm and b'Equinix' not in arm
            assert b'Inside Equinix' in request(legacy + '?enterprise=equinix')[2]
            assert request(legacy + '?enterprise=nvidia')[0] == 404
            for suffix in ('pipeline', 'opportunity'):
                assert request('/industries/technology/experience/' + suffix)[0] == 403
            for suffix in ('participants', 'enterprise?enterprise=nvidia', 'enterprise?enterprise=equinix'):
                html = request('/industries/technology/experience/' + suffix)[2]
                assert b'href="/flora/sales/pipeline"' not in html
                assert not any('/experience/pipeline' in href for href in Links(html).hrefs)
            assert request('/digital-twins/bt-group-plc')[0] == 403
            assert request('/enterprises/defra')[0] == 403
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
            blocked = request('/mundara/editions?period=previous&story=grid')[2]
            assert b'Story unavailable' in blocked and '£3.722bn'.encode() not in blocked
            lifecycle_path().write_text('invalid lifecycle')
            assert '£28.1bn'.encode() not in request(experience.GRID + '?view=forces')[2]
            withdrawn = request(experience.ENERGY + '?view=forces')[2]
            assert '£28.1bn'.encode() not in withdrawn and b'class="p43-reported"' not in withdrawn.split(b'<main', 1)[1]
            assert b'Evidence gap' in withdrawn
        finally:
            server.shutdown()
            thread.join()

