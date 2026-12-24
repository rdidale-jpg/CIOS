"""Finite native P5 journey acceptance over the existing HTTP authority boundary."""
import csv
from contextlib import closing
from http.client import HTTPConnection
from http.server import ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from urllib.parse import urlsplit

import pytest
from cios.applications.flora import mundara_p5 as p5, mundara_experience as experience
from cios.applications.flora.web.app import FloraWebHandler
from tests.test_flora_mundara_explore import Links

REGISTER = Path(__file__).parents[1] / 'docs/flora-runtime/mundara-p5/route-parity.csv'

@pytest.fixture
def native_server(monkeypatch,tmp_path):
    monkeypatch.setenv('FLORA_DATA_DIR',str(tmp_path))
    monkeypatch.setenv('FLORA_AUTH_PROVIDER','local')
    with ThreadingHTTPServer(('127.0.0.1',0),FloraWebHandler) as server:
        thread=Thread(target=server.serve_forever,daemon=True)
        thread.start()
        def request(path,method='GET'):
            with closing(HTTPConnection('127.0.0.1',server.server_port,timeout=30)) as conn:
                conn.request(method,path)
                result=conn.getresponse()
                return result.status,result.read()
        yield request
        server.shutdown()
        thread.join()

def test_registered_native_routes_and_public_boundaries(native_server):
    records=list(csv.DictReader(REGISTER.open()))
    assert len(records)==79
    assert len({r['Reference'] for r in records})==79
    for row in records:
        route=row['Native route/state'].split('#')[0]
        status,body=native_server(route)
        assert status==200,(route,status)
        assert b'<main' in body
        if route.startswith(p5.ROOT):
            assert b'Back a screen' in body and b'UK home' in body
            assert b'Sources &amp; evidence' in body
        if row['Reference']=='investigate.html':
            assert b'Contextual investigation preview' in body
        assert all(experience.visitor_link(href) for href in Links(body).hrefs),route
    for path in p5.CALIBRATED:
        for method in ('GET','HEAD'):
            assert native_server(path+'?view=opportunities',method)[0]==403
            assert native_server(path+'?view=inside&topic=invalid',method)[0]==403
        assert native_server(path+'?view=inside&topic='+next(iter(p5.DETAILS[path])),'POST')[0]==403

def test_map_hotspots_and_distinct_reading(native_server):
    for path in p5.CALIBRATED:
        status,body=native_server(p5.url(path,'inside'))
        assert status==200 and b'p5-panorama' in body
        art,pins=p5.MAPS[path]
        assert native_server('/mundara/art/'+art)[1].startswith(b'RIFF')
        links=Links(body).hrefs
        for topic,_,_ in pins:
            route=p5.url(path,'landscape' if topic=='enterprises' else 'inside',topic)
            assert route in links
            result,detail=native_server(route)
            assert result==200 and b'Back a screen' in detail
        for topic,(title,*_) in p5.DETAILS[path].items():
            route=p5.url(path,'inside',topic)
            assert route in links
            result,detail=native_server(route)
            assert result==200 and __import__("html").escape(title).encode() in detail
            assert b'Reported context' in detail and b'Analytical mechanism' in detail
    for path in (*p5.CALIBRATED,p5.ROOT):
        for key in p5.FACTORS:
            status,body=native_server(p5.url(path,'forces',key))
            assert status==200 and b'p5-topic-art' in body
            assert b'Watch conditions' in body
    for path,title in ((p5.EASYJET,'turnaround'),(p5.LLOYDS,'ai-value'),(p5.LLOYDS,'origination'),(p5.AVIATION,'capacity-mechanism')):
        status,body=native_server(p5.url(path,'inside',title))
        assert status==200 and b'Illustrative sensitivity' in body
        assert b'aria-live="polite"' in body
    status,body=native_server(p5.url(p5.EASYJET,'inside','dhl'))
    assert status==200 and b'Liverpool' in body and b'Gatwick' not in body
    status,body=native_server('/mundara/editions?period=october&story=lloyds-investment')
    assert status==200 and b'Group investment spend fell quarter on quarter' in body


def test_new_supplier_detail_is_withheld_on_source_withdrawal(native_server):
    from cios.applications.flora.mundara_growth_evidence import RECORDS
    from tests.test_mundara_intelligence_delivery import owned
    record=RECORDS['ej-dhl']
    route=p5.url(p5.EASYJET,'inside','dhl')
    owned([{'url':record.source_url,'sha256':record.original_sha256,'lifecycle':'current'}])
    status,body=native_server(route)
    assert status==200 and b'Liverpool' in body
    owned([{'url':record.source_url,'sha256':record.original_sha256,'lifecycle':'withdrawn'}])
    status,body=native_server(route)
    assert status==200 and b'Liverpool' not in body and b'No eligible measurement' in body
