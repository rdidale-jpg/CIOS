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

def test_p51_composition_classes_and_unique_primary_navigation(native_server):
    from cios.applications.flora import mundara_p51 as p51
    for (path,topic),(family,heading,*_) in p51.DEEP.items():
        status,body=native_server(p5.url(path,'inside',topic))
        assert status==200
        assert f'data-view-family="{family}"'.encode() in body,(path,topic)
        assert body.count(b'aria-label="Perspectives"')==1
        assert body.count(b'<main ')==1
        assert b'Connected intelligence' not in body
    for path in p5.CALIBRATED:
        _,body=native_server(p5.url(path,'inside'))
        assert body.count(b'class="p5-panorama"')==1
        assert b'p51-stages' in body and b'p51-cards' in body
        _,body=native_server(path)
        assert b'class="p51-lead"' in body and b'class="p51-system-preview"' in body
    for path in (*p5.CALIBRATED,p5.ROOT):
        _,body=native_server(p5.url(path,'forces'))
        assert body.count(b'class="p5-forces"')==1
        for topic in p5.FACTORS:
            _,body=native_server(p5.url(path,'forces',topic))
            assert b'data-view-family="causal"' in body
            assert b'How the force travels' in body
    _,body=native_server('/')
    assert b'p51-news-lead' in body and b'Latest reviewed publication' in body


def test_p52_intelligence_first_compositions(native_server):
    U,A,B,E,L=p5.ROOT,p5.AVIATION,p5.BANKING,p5.EASYJET,p5.LLOYDS
    for path,kind in ((A,'industry'),(B,'industry'),(E,'enterprise'),(L,'enterprise')):
        _,body=native_server(path)
        assert ('data-composition="'+kind+'"').encode() in body
        assert body.index(b'p51-lead"')<body.index(b'p51-system-preview"')
        assert body.index(b'p51-stages"')<body.index(b'p51-system-preview"')
        assert p5.url(path,'inside') in Links(body).hrefs
    _,body=native_server(p5.url(U,'landscape','economy'))
    assert b'data-composition="country"' in body
    if b'p52-output"' in body:
        assert body.index(b'p52-output"')<body.index(b'p52-fiscal-first"')
    _,body=native_server(p5.url(A,'landscape','enterprises'))
    assert b'p52-enterprise"' in body and b'p52-coverage"' in body
    assert b'<h3>Network carriers</h3>' not in body
    assert E in Links(body).hrefs
    for path in (U,A,B,E,L):
        _,body=native_server(p5.url(path,'forces'))
        assert b'data-composition="forces"' in body
        assert b'p52-force-index"' in body
        for k in p5.FACTORS:
            assert p5.url(path,'forces',k) in Links(body).hrefs


def test_owner_refinement_fresh_batched_force_evidence(monkeypatch, tmp_path):
    from cios.applications.flora.research_intelligence import macro_intelligence, model

    monkeypatch.setenv('FLORA_DATA_DIR', str(tmp_path))
    monkeypatch.setenv('FLORA_AUTH_PROVIDER', 'local')
    counts={'macro':0,'assessment':0}
    original_macro=macro_intelligence.load_context
    original_model=model.load_assessment

    def read_macro():
        counts['macro']+=1
        return original_macro()

    def read_model(*args,**kwargs):
        counts['assessment']+=1
        return original_model(*args,**kwargs)

    monkeypatch.setattr(macro_intelligence,'load_context',read_macro)
    monkeypatch.setattr(model,'load_assessment',read_model)
    # Macro imports its owner loader directly; count those validations as well.
    monkeypatch.setattr(macro_intelligence,'load_assessment',read_model)

    for _ in range(2):
        counts.update(macro=0,assessment=0)
        body=experience.render(p5.ROOT,'forces')
        assert 'Sources &amp; evidence' in body and 'Policy timetable' in body
        assert counts=={'macro':1,'assessment':2},counts
    counts.update(macro=0,assessment=0)
    experience.render(p5.ROOT,'forces','economic')
    assert counts=={'macro':0,'assessment':0}
    for path in (p5.AVIATION,p5.BANKING,p5.LLOYDS):
        counts.update(macro=0,assessment=0)
        experience.render(path,'forces')
        assert counts['assessment']==1,(path,counts)


def test_owner_refinement_context_and_force_edges(native_server):
    from cios.applications.flora import mundara_p51 as p51

    for path in (p5.ROOT,*p5.CALIBRATED):
        status,body=native_server(p5.url(path,'forces'))
        assert status==200
        rail=body.split(b'<aside class="p5-rail"',1)[1].split(b'</aside>',1)[0]
        assert b'data-p5-ask' in rail and b'<details class="p5-ask"' not in rail
        assert b'Contextual investigation preview' not in rail
        assert b'id="p5-investigation"' in body
        assert b'id="p5-source"' in rail
        assert b'data-p5-open-source' in body
        assert b'loading="lazy" decoding="async"' in body
        index_reading=body.split(b'<main ',1)[1].split(b'</main>',1)[0]
        for k in p5.FACTORS:
            # Exactly one editorial link per force, not a redundant footer.
            assert index_reading.count(f'href="{p5.url(path,"forces",k).replace("&","&amp;")}"'.encode())==1
            route=p5.url(path,'forces',k)
            result,detail=native_server(route)
            assert result==200
            reading=detail.split(b'<main ',1)[1].split(b'</main>',1)[0]
            assert b'data-view-family="causal"' in reading
            assert b'What to watch' in reading
            assert b'Supporting evidence' in reading
            assert b'data-path-role=' in reading
            for edge,_ in p51.EDGES[route]:
                assert edge in Links(reading).hrefs,(route,edge)
