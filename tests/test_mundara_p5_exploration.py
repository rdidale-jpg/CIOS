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


def test_p53_atlas_gallery_and_eligible_profiles(native_server):
    from cios.applications.flora import mundara_p53 as p53, mundara_warm as warm
    status, body = native_server('/')
    assert status == 200 and b'p54-atlas-art' in body
    for key, (_, route, anchor, anchor_route, _) in warm.GALLERY_TARGETS.items():
        selected = '/mundara/editions?period=weekly&industry='+key
        assert selected in Links(body).hrefs
        status, selected_body = native_server(selected)
        assert status == 200
        assert route in Links(selected_body).hrefs and anchor_route in Links(selected_body).hrefs
        assert all(experience.visitor_link(link) for link in Links(selected_body).hrefs)
    assert native_server('/mundara/editions?industry=invalid')[0] == 403
    assert native_server('/mundara/editions?period=monthly&industry=aviation')[0] == 403
    assert native_server('/mundara/editions?story=gdp&industry=aviation')[0] == 403
    status, gallery = native_server(p53.ROOT)
    assert status == 200 and b'Find an industry' not in gallery and b'Apply filters' not in gallery
    assert gallery.count(b'class="industry-art"') == 6
    assert b'Planned coverage (19)' in gallery
    _, filtered = native_server(p53.ROOT+'?find=Banking&coverage=developed')
    assert p53.B in Links(filtered).hrefs and p53.A not in Links(filtered).hrefs
    assert b'Clear filters' in filtered
    for parent, slugs in ((p53.A,('british-airways','heathrow')),
                          (p53.B,('natwest','barclays','nationwide'))):
        _, directory = native_server(p5.url(parent,'landscape','enterprises'))
        for slug in slugs:
            path=parent+'/'+slug
            assert path in Links(directory).hrefs
            for view in ('landscape','inside','forces'):
                status, profile = native_server(p5.url(path,view))
                assert status == 200 and b'Scoped research profile' in profile
                assert all(experience.visitor_link(link) for link in Links(profile).hrefs)
            for query in ('?view=tools','?view=opportunities','?view=inside&topic=invalid'):
                assert native_server(path+query)[0] == 403
    _, profile = native_server(p53.B+'/natwest')
    assert b'2026-01-01 to 2026-06-30' in profile and b'p53-financial-line' in profile
    _, directory = native_server(p5.url(p53.B,'landscape','enterprises'))
    assert p53.B+'/skipton' not in Links(directory).hrefs
    assert b'Research candidates' in directory


def test_p53_profiles_follow_current_source_lifecycle(native_server):
    from cios.applications.flora import mundara_p53 as p53, mundara_banking_research as banking
    from tests.test_mundara_intelligence_delivery import owned
    path=p53.B+'/skipton'
    _, url, _, _, _, _, revision, *_ = banking.DOCUMENTS['skipton']
    owned([{'url':url,'sha256':revision,'lifecycle':'current'}])
    _, directory = native_server(p5.url(p53.B,'landscape','enterprises'))
    assert path in Links(directory).hrefs
    _, profile = native_server(path)
    assert b'275.2' in profile and b'Microsoft Azure' in profile
    owned([{'url':url,'sha256':revision,'lifecycle':'withdrawn'}])
    _, directory = native_server(p5.url(p53.B,'landscape','enterprises'))
    assert path not in Links(directory).hrefs
    _, profile = native_server(path)
    assert b'275.2' not in profile and b'Microsoft Azure' not in profile
    assert b'No eligible scoped evidence' in profile


def test_p54_disclosure_lens_tracks_current_source(native_server):
    from cios.applications.flora.mundara_r2_customers import DOCUMENTS
    from tests.test_mundara_intelligence_delivery import owned
    _,url,_,_,_,_,revision,*_=DOCUMENTS['r2-customer-natwest-openai']
    path=p5.BANKING+'/natwest?view=inside'
    owned([{'url':url,'sha256':revision,'lifecycle':'current'}])
    status,body=native_server(path)
    assert status==200
    assert b'AI collaboration' in body and revision.encode() in body
    owned([{'url':url,'sha256':revision,'lifecycle':'withdrawn'}])
    status,body=native_server(path)
    assert status==200
    # The profile can remain accessible if financial or other evidence is
    # eligible, but the withdrawn qualitative lens and its source must not.
    assert b'AI collaboration' not in body and revision.encode() not in body


def test_p55_illustrated_operating_roles_and_gva(native_server):
    """Every public industry overview has four artwork-backed equal-area roles."""
    from cios.applications.flora import mundara_p54 as p54
    from cios.applications.flora.mundara_views import ART_ROUTES
    for path in p54.ROLE_MOSAICS:
        status, body = native_server(path)
        assert status == 200 and body.count(b'<button class="p54-role-tile"') == 4
        assert b'Operating roles \xc2\xb7 equal-sized tiles, not market shares.' in body
        assert body.count(b'class="p54-role-detail" data-p54-panel="role-') == 4
        assert all(experience.visitor_link(href) for href in Links(body).hrefs), path
        slug = path.rsplit('/',1)[-1]
        for index in range(4):
            route = f'/mundara/art/p55-role-{slug}-{index}'
            assert route in ART_ROUTES and route.encode() in body
            status, art = native_server(route)
            assert status == 200 and art.startswith(b'RIFF')
    _, economy = native_server(p5.url(p5.ROOT,'landscape','economy'))
    if b'class="p52-output p54-mosaic"' in economy:
        assert b'class="p55-gva-art"' in economy
        assert b'/mundara/art/p55-economy-panorama' in economy
        for sic in 'CFGHIJKLMNPQ':
            route = '/mundara/art/p55-gva-'+sic
            assert route in ART_ROUTES
            status, art = native_server(route)
            assert status == 200 and art.startswith(b'RIFF')

def test_p55_intelligence_fold_and_admission():
    from dataclasses import replace
    from cios.applications.flora import mundara_p55_intelligence as b
    row = dict(id='disclosure', revision='a'*64, title='Reported change', summary='Reported fact',
               topic='operations', period='Year to 31 March 2026', perimeter='UK entity',
               date='2026-06-01', retrieved='2026-06-02', publisher='Issuer',
               source_title='Results', url='https://example.com/results', locator='Page 1')
    technology = (b.TECH, 'Technology')
    telecom = (b.TELECOM, 'Telecoms')
    participant = (b.TECH+'/example', 'Example')
    first = b.observation(row, participant, technology)
    second = b.observation(row, participant, telecom)
    combined = b.fold((first, second))
    assert len(combined) == 1
    assert len(combined[0].industries) == 2 and combined[0].contributors == (participant,)
    assert not b.fold((first, replace(first, summary='Different claim'), first))
    assert b.observation(dict(row, revision='bad'), participant, telecom) is None
    assert b.observation(dict(row, private=True), participant, telecom) is None
    assert b.observation(dict(row, url='https://user:pass@example.com'), participant, telecom) is None
    assert b.observation(dict(row, locator=''), participant, telecom) is None
    new = b.observation(dict(row, id='second'), participant, technology)
    assert len(b.fold((first, second, new))) == 2
    assert 'Reviewed observations' in b.render(combined)
    assert 'No eligible public observations' in b.render(())
    assert 'market size' in b.render(combined)


def test_p55_public_briefs_and_canonical_directory(native_server):
    from cios.applications.flora import mundara_p55_intelligence as b
    for path in (p5.ROOT, p5.url(p5.ROOT,'landscape','economy'),
                 p5.BANKING, p5.AVIATION, b.TELECOM, b.TECH,
                 p5.ROOT+'/energy', p5.ROOT+'/central-government',
                 p5.BANKING+'/lloyds', p5.AVIATION+'/easyjet'):
        status, body = native_server(path)
        assert status == 200 and body.count(b'id="intelligence-brief"') == 1, path
        assert b'href="#intelligence-brief"' in body
        assert all(experience.visitor_link(link) for link in Links(body).hrefs)
    _, banking = native_server(p5.BANKING)
    assert b'The funding-to-returns model' in banking
    for slug, art in (('central-government','defra'), ('technology','arm'),
                      ('telecommunications','bt'), ('energy','grid')):
        _, body = native_server(p5.ROOT+'/'+slug+'?topic=enterprises')
        assert ('/mundara/art/p55-ref-'+art).encode() in body
        assert b'p54-enterprise-card' in body
        status, image = native_server('/mundara/art/p55-ref-'+art)
        assert status == 200 and image.startswith(b'RIFF')


def test_p55_brief_withdraws_exact_source(native_server):
    from cios.applications.flora import mundara_banking_research as banking
    from tests.test_mundara_intelligence_delivery import owned
    from cios.applications.flora import mundara_p55_intelligence as b
    _, url, _, _, _, _, revision, *_ = banking.DOCUMENTS['skipton']
    path = p5.BANKING+'/skipton'
    owned([{'url':url,'sha256':revision,'lifecycle':'current'}])
    _, body = native_server(path)
    assert revision.encode() in body.split(b'id="intelligence-brief"',1)[1]
    owned([{'url':url,'sha256':revision,'lifecycle':'withdrawn'}])
    _, body = native_server(path)
    assert revision.encode() not in body.split(b'id="intelligence-brief"',1)[1]


def test_p56_signal_requires_both_exact_current_observations():
    from dataclasses import replace
    from cios.applications.flora import mundara_p55_intelligence as b

    row = dict(id='ie1-bank-cost', revision='a'*64, title='Reported banking change',
               summary='Reported banking evidence', topic='finance', period='Q3',
               perimeter='Bank group', date='2026-11-01', retrieved='2026-11-02',
               publisher='Issuer', source_title='Results', url='https://example.com/results',
               locator='Page 1')
    banking = b.observation(row, (b.BANK+'/lloyds','Lloyds'), (b.BANK,'Banking'))
    airline = b.observation(dict(row, id='ie1-air-full-year', revision='b'*64,
                                 title='Reported airline change', summary='Reported airline evidence',
                                 period='FY26', perimeter='Airline group'),
                            (b.AIR+'/easyjet','easyJet'), (b.AIR,'Aviation'))
    rendered = b.render((banking, airline, banking), b.ROOT)
    assert rendered.count('Growth versus returns') == 1
    assert 'Bank group · Q3' in rendered and 'Airline group · FY26' in rendered
    assert 'a'*64 in rendered and 'b'*64 in rendered
    assert 'Different reporting scopes; no common denominator' in rendered
    assert 'Why it matters:' in rendered and 'Explore the operating mechanism' in rendered
    assert b.BANK+'/lloyds?view=inside&amp;topic=economics' in rendered
    assert 'Latest dated publication' in rendered
    # The canonical industry catalogue must not bypass the industry's
    # operating-role directory, even when the brief names a contributor.
    gallery = b.render((banking, airline), b.ROOT, gallery=True)
    assert 'Growth versus returns' in gallery and 'Lloyds' in gallery and 'easyJet' in gallery
    assert 'a'*64 in gallery and 'b'*64 in gallery
    assert b.BANK+'/lloyds' not in gallery and b.AIR+'/easyjet' not in gallery
    assert b.BANK+'?view=landscape&amp;topic=enterprises' in gallery
    assert b.ROOT+'?topic=economy#intelligence-brief' in gallery
    assert 'Growth versus returns' not in b.render((banking,), b.ROOT)
    assert 'Growth versus returns' not in b.render(
        (banking, replace(airline, contributors=((b.TECH+'/other','Other'),))), b.ROOT)
    assert 'Growth versus returns' not in b.render(
        (banking, airline, replace(airline, revision='c'*64)), b.ROOT)
    assert 'Growth versus returns' not in b.render(
        (banking, airline, replace(airline, summary='Conflicting payload')), b.ROOT)
    assert b.observation(dict(row, withdrawn=True),(b.BANK+'/lloyds','Lloyds'),(b.BANK,'Banking')) is None


def test_p56_role_journeys_and_profile_maturity(native_server):
    from cios.applications.flora import mundara_p41 as p41
    from cios.applications.flora import mundara_p54 as p54
    for parent in p54.ROLE_MOSAICS:
        _, overview = native_server(parent)
        assert b'Explore enterprises' in overview
        assert overview.count(b'id="intelligence-brief"') == 1
        directory = p5.url(parent, 'landscape', 'enterprises')
        status, body = native_server(directory)
        assert status == 200 and b'p54-role-group' in body
        assert b'Reference enterprise' in body and b'Research candidates' in body
        if parent not in (p5.BANKING, p5.AVIATION):
            assert b'<h2>Enterprises and participants</h2>' in body
        anchor = parent+'/'+p41.ANCHORS[parent.rsplit('/',1)[-1]][0]
        assert anchor in Links(body).hrefs
        for view in ('landscape','inside','forces'):
            status, reading = native_server(p5.url(anchor, view))
            assert status == 200 and b'Back a screen' in reading and b'UK home' in reading
            assert all(experience.visitor_link(link) for link in Links(reading).hrefs)
    _, banking = native_server(p5.url(p5.BANKING,'landscape','enterprises'))
    assert b'Partial profile' in banking and b'Building societies' in banking
    assert b'Payments and settlement infrastructure' in banking


def test_p57_executive_overviews_and_reporting_basis(native_server):
    values = {
        p5.url(p5.ROOT,'landscape','economy'): ('Output grew. Borrowing persists.', ('£2.62tn', '0.7%', '£151.6bn')),
        p5.BANKING: ('Major banks remain resilient. Returns eased.', ('14.1%', '143%', '15.9%')),
        p5.AVIATION: ('High revenue. Thin margins.', ('$1.165tn', '$23bn', '2.0%')),
        p5.ROOT+'/central-government': ('Departmental spending rises. Health leads.', ('£639.9bn', '+7.4%', '£12.7bn')),
        p5.ROOT+'/technology': ('Digital output outpaces the wider economy.', ('£177.2bn', '3.3%', '1.1%')),
        p5.ROOT+'/energy': ('Gas leads RIIO-3 network funding.', ('£28.1bn', '£10.3bn', '£17.8bn')),
        p5.ROOT+'/telecommunications': ('Fibre is widespread. Take-up is the test.', ('84%', '51%', '13.9m')),
    }
    for path, (headline, nums) in values.items():
        status, raw = native_server(path)
        body = raw.decode()
        assert status == 200, path
        assert body.count('class="p57-executive"') == 1, path
        strip = body.split('class="p57-executive"',1)[1].split('</section>',1)[0]
        assert headline in body.split('class="p57-executive"',1)[0], path
        assert all(v in strip for v in nums), (path,strip)
        assert strip.count('<strong>') >= 3 and 'Sources, periods and reporting basis' in strip
        assert 'Back a screen' in body and 'UK home' in body
        assert body.count('id="intelligence-brief"') == 1
        mosaic = 'class="p54-treemap"' if path.startswith(p5.ROOT+'?') else 'class="p54-role-patchwork"'
        assert body.index('class="p57-executive"') < body.index(mosaic)
        if path.startswith(p5.ROOT+'?'):
            assert body.count('class="p55-economy-panorama"') == 1
            header = body.split('class="p54-econ-head p57-country-head p51-lead"',1)[1].split('</header>',1)[0]
            assert 'class="p55-economy-panorama"' in header
            assert body.index('class="p55-economy-panorama"') < body.index('class="p57-executive"')
        assert all(experience.visitor_link(link) for link in Links(raw).hrefs)
    _, raw = native_server(p5.ROOT+'/telecommunications')
    assert b'not a common denominator or total telecom market' in raw.lower()
    _, raw = native_server(p5.ROOT+'/technology')
    assert b'includes telecoms and media' in raw
    _, raw = native_server(p5.ROOT+'/energy')
    assert b'Not all UK energy activity' in raw


def test_p57_exact_primary_sources_withdraw_and_ambiguity(native_server):
    from cios.applications.flora import mundara_overview_evidence as source
    from cios.applications.flora import mundara_p57 as p57, mundara_twin_evidence as evidence
    from tests.test_mundara_intelligence_delivery import owned
    for sector, keys in source.INDUSTRY_SOURCES.items():
        assert len(keys) == 1
        doc = source.DOCUMENTS[keys[0]]
        record = {'url':doc[1], 'sha256':doc[6], 'lifecycle':'current'}
        owned([record])
        result = p57.industry(sector)
        assert len(result.stats) == 3 and doc[6] in result.proof
        rows = evidence.industry_overview_evidence(sector)
        assert len(rows)==1 and rows[0]['revision']==doc[6]
        assert not p57._industry_record(sector, rows+rows).stats
        path = p5.ROOT+'/'+sector
        _, raw = native_server(path)
        assert result.headline.encode() in raw and doc[6].encode() in raw
        for state in ('withdrawn', 'superseded'):
            owned([{**record, 'lifecycle':state}])
            assert not p57.industry(sector).stats
            status, body = native_server(path)
            assert status==200 and result.headline.encode() not in body and doc[6].encode() not in body
            assert b'The selected evidence is currently unavailable' in body
            assert b'class="p54-role-patchwork"' in body
        owned([record, {**record, 'sha256':'a'*64}])
        assert not p57.industry(sector).stats
        owned([])
        assert not p57.industry(sector).stats


def test_p57_no_unverified_aviation_headline():
    from cios.applications.flora import mundara_p57 as p57
    from types import SimpleNamespace
    assert not p57.aviation(()).stats
    assert 'Thin margins' not in p57.aviation(()).headline
    assert not p57.aviation((SimpleNamespace(text='USD1.165trn, net profit USD23bn and 2.0% net margin'),)).stats


def test_p571_owned_register_delivery_recovers_three_native_overviews(native_server):
    from cios.applications.flora.research_intelligence import source_delivery as delivery
    from cios.applications.flora.research_intelligence.source_lifecycle import lifecycle_path
    from cios.applications.flora import mundara_p57
    from tests.test_mundara_intelligence_delivery import owned
    import time

    owned([])
    for sector in ('banking', 'central-government', 'telecommunications'):
        _, body = native_server(p5.ROOT+'/'+sector)
        assert b'The selected evidence is currently unavailable' in body
    assert delivery._apply(lifecycle_path(), dict(commit='a'*40, approval='P571-owner-test',
                                                   expires=int(time.time())+600))['state'] == 'complete'
    for sector in ('banking', 'central-government', 'telecommunications'):
        result = mundara_p57.industry(sector)
        assert len(result.stats) == 3
        status, raw = native_server(p5.ROOT+'/'+sector)
        body = raw.decode()
        assert status == 200
        strip = body.split('class="p57-executive"',1)[1].split('</section>',1)[0]
        assert result.headline in body and all(value in strip for value, *_ in result.stats)
        assert 'Sources, periods and reporting basis' in strip
        assert 'The selected evidence is currently unavailable' not in body
        assert all(experience.visitor_link(link) for link in Links(raw).hrefs)
    assert native_server(p5.BANKING+'?view=opportunities')[0] == 403


def test_p58_industry_ecosystems_and_partial_profiles(native_server):
    from cios.applications.flora import mundara_p53 as p53, mundara_p54 as p54
    from cios.applications.flora import mundara_p58 as p58, mundara_p41 as p41
    for parent in p54.ROLE_MOSAICS:
        status, body = native_server(p5.url(parent, 'inside'))
        assert status == 200 and body.count(b'aria-label="Industry ecosystem"') == 1, parent
        assert body.count(b'class="p58-role"') == 4
        assert p5.url(parent, 'landscape', 'enterprises') in Links(body).hrefs
        assert all(experience.visitor_link(link) for link in Links(body).hrefs)
        anchor = parent+'/'+p41.ANCHORS[parent.rsplit('/',1)[-1]][0]
        assert anchor in Links(body).hrefs
    # All exact retained claims must resolve through the actual owner projection
    # in the clean release-snapshot environment, not fabricated fixtures.
    for path, (_, parent, _, relationships) in p58.NEW_PROFILES.items():
        rows, lines = p53.evidence(p53.PROFILES[path])
        assert {row['id'] for row in rows} == {identifier for _, identifier in relationships}, path
        assert not lines
        _, directory = native_server(p5.url(parent,'landscape','enterprises'))
        assert path in Links(directory).hrefs
        for view in ('landscape','inside','forces'):
            status, body = native_server(p5.url(path,view))
            assert status == 200 and b'Scoped research profile' in body
            assert rows[0]['revision'].encode() in body
            assert all(experience.visitor_link(link) for link in Links(body).hrefs)
        assert native_server(path+'?view=opportunities')[0] == 403
    _, telecom = native_server(p5.url(p58.C,'landscape','enterprises'))
    for key in p58.TELECOM_SUPPORT:
        assert p58.T+'/'+key in Links(telecom).hrefs
        assert p58.C+'/'+key not in Links(telecom).hrefs


def test_p58_scoped_disclosure_withdrawal(native_server):
    from cios.applications.flora import mundara_p58 as p58, mundara_r2_services as services
    from tests.test_mundara_intelligence_delivery import owned
    document = services.DOCUMENTS['r2-service-equal-hmrc']
    path = p58.G+'/hmrc'
    directory = p5.url(p58.G,'landscape','enterprises')
    inside = p5.url(p58.G,'inside')
    owned([{'url':document[1],'sha256':document[6],'lifecycle':'current'}])
    assert path in Links(native_server(directory)[1]).hrefs
    assert path in Links(native_server(inside)[1]).hrefs
    assert document[6].encode() in native_server(path)[1]
    owned([{'url':document[1],'sha256':document[6],'lifecycle':'withdrawn'}])
    assert path not in Links(native_server(directory)[1]).hrefs
    assert path not in Links(native_server(inside)[1]).hrefs
    body = native_server(path)[1]
    assert b'No eligible scoped evidence' in body and document[6].encode() not in body


def test_p59_expanded_scoped_profiles_and_evidence_lifecycle(native_server):
    from cios.applications.flora import mundara_p59 as p59, mundara_p53 as p53
    from cios.applications.flora import mundara_p59_evidence as evidence, mundara_p55_intelligence as brief
    from cios.applications.flora.mundara_growth_evidence import published_records
    from tests.test_mundara_intelligence_delivery import owned

    # Existing clean snapshot may expose only already-eligible Growth profiles.
    clean_rows = published_records()
    clean_directories = {parent: Links(native_server(p5.url(parent,'landscape','enterprises'))[1]).hrefs
                         for parent in {item[1] for item in p59.NEW_PROFILES.values()}}
    for path, (_, parent, _, direct, growth) in p59.NEW_PROFILES.items():
        rows, lines = p53.evidence(p53.PROFILES[path])
        assert not lines
        assert {r['id'] for r in rows} == {'p59-growth-'+k for k in growth if k in clean_rows}
        if not rows:
            assert path not in clean_directories[parent]

    # Simulate owner admission, using the exact retained document revisions
    # alongside the release snapshot. No test changes an actual production register.
    from cios.applications.flora.mundara_twin_evidence import _RELEASE_REVISIONS
    import json
    base = json.loads(_RELEASE_REVISIONS.read_text())['revisions']
    pins = [{'url':doc[1],'sha256':doc[6],'lifecycle':'current'} for doc in evidence.DOCUMENTS.values()]
    assert len({r['url'] for r in pins}) == len(pins)
    known = {r['url'] for r in base}
    assert not any(r['url'] in known for r in pins)
    owned(base+pins)
    directories = {parent: Links(native_server(p5.url(parent,'landscape','enterprises'))[1]).hrefs
                   for _,parent,_,_,_ in p59.NEW_PROFILES.values()}
    contributors = {parent: {route for item in brief.collect(parent) for route,_ in item.contributors}
                    for parent in directories}
    checked = set()
    for path, (_, parent, _, direct, growth) in p59.NEW_PROFILES.items():
        rows, lines = p53.evidence(p53.PROFILES[path])
        assert rows and not lines, path
        assert path in directories[parent], path
        assert path in contributors[parent]
        views = ('landscape','inside','forces') if parent not in checked else ('landscape',)
        checked.add(parent)
        for view in views:
            status, body = native_server(p5.url(path,view))
            assert status == 200 and b'Scoped research profile' in body
            assert rows[0]['revision'].encode() in body
            assert all(experience.visitor_link(link) for link in Links(body).hrefs)
        assert native_server(path+'?view=opportunities')[0] == 403
    for slug in ('hmrc','department-for-transport','nhs-england'):
        path = p5.ROOT+'/central-government/'+slug
        rows, _ = p53.evidence(p53.PROFILES[path])
        assert any(row['id'].startswith('p59-r4-') for row in rows)

    bank = p5.ROOT+'/banking'
    target = bank+'/monzo'
    doc = evidence.DOCUMENTS['p59-monzo']
    directory = p5.url(bank,'landscape','enterprises')
    # Ambiguous current, withdrawn, or absent strict source: no fallback and
    # no stale contributor. Other routes and existing evidence remain eligible.
    original = {'url':doc[1],'sha256':doc[6],'lifecycle':'current'}
    others = [r for r in base+pins if r['url'] != doc[1]]
    for change in ([dict(original,lifecycle='withdrawn')], [],
                   [original,dict(original,sha256='a'*64)]):
        owned(others+change)
        assert not p53.evidence(p53.PROFILES[target])[0]
        assert target not in Links(native_server(directory)[1]).hrefs
        assert not any(target == route for item in brief.collect(bank) for route,_ in item.contributors)
        status, body = native_server(target)
        assert status == 200 and b'No eligible scoped evidence' in body and doc[6].encode() not in body
        assert bank+'/starling' in Links(native_server(directory)[1]).hrefs


def test_p510_role_crosswalk_and_current_source_journeys(native_server):
    import json
    from cios.applications.flora import mundara_p510 as taxonomy, mundara_p510_evidence as evidence
    from cios.applications.flora import mundara_p53 as p53, mundara_p55_intelligence as brief
    from cios.applications.flora.mundara_twin_evidence import _RELEASE_REVISIONS
    from tests.test_mundara_intelligence_delivery import owned

    assert len(taxonomy.SCOPES) == 6
    assert len(taxonomy.NEW_PROFILES) == len(evidence.DOCUMENTS) == 18
    parents = {p5.ROOT+'/'+slug for slug in taxonomy.SCOPES}
    dirs = {parent: p5.url(parent,'landscape','enterprises') for parent in parents}
    for parent, directory in dirs.items():
        status, body = native_server(directory)
        assert status == 200 and body.count(b'id="ecosystem-coverage"') == 1
        assert b'Coverage to investigate' in body and b'not official industry classifications' in body
        for path, (_, scoped_parent, _, _) in taxonomy.NEW_PROFILES.items():
            if scoped_parent == parent:
                assert path not in Links(body).hrefs
    # All new projections are absent until the exact owned source is current.
    base = json.loads(_RELEASE_REVISIONS.read_text())['revisions']
    pins = [dict(url=doc[1],sha256=doc[6],lifecycle='current') for doc in evidence.DOCUMENTS.values()]
    assert len({r['url'] for r in pins}) == len(pins)
    assert not {r['url'] for r in pins}.intersection(r['url'] for r in base)
    owned(base+pins)
    directories = {p: native_server(d)[1] for p,d in dirs.items()}
    contributors = {p: {path for item in brief.collect(p) for path,_ in item.contributors} for p in dirs}
    checked = set()
    for path, (_, parent, _, direct) in taxonomy.NEW_PROFILES.items():
        rows, lines = p53.evidence(p53.PROFILES[path])
        assert len(rows) == 1 and not lines and not rows[0]['metrics']
        assert rows[0]['id'] == 'p510-'+direct+'-role'
        assert rows[0]['original_url'] and rows[0]['retrieved']
        assert path in Links(directories[parent]).hrefs
        assert directories[parent].count(('data-enterprise="'+path+'"').encode()) == 1
        assert path in contributors[parent]
        for view in (('landscape','inside','forces') if parent not in checked else ('landscape',)):
            status, body = native_server(p5.url(path,view))
            assert status == 200 and b'Scoped research profile' in body
            assert rows[0]['revision'].encode() in body
            assert b'Back a screen' in body and b'UK home' in body
            assert all(experience.visitor_link(link) for link in Links(body).hrefs)
        checked.add(parent)
        assert native_server(path+'?view=opportunities')[0] == 403
    bank = p5.BANKING
    assert b'Banking and wider financial services' in directories[bank]
    assert b'Investment banking and advisory' in directories[bank]
    assert b'Debt purchasing and collection' in directories[bank]
    target = bank+'/lowell'
    doc = evidence.DOCUMENTS['p510-lowell']
    original = dict(url=doc[1],sha256=doc[6],lifecycle='current')
    other = [r for r in base+pins if r['url'] != doc[1]]
    for replacement in ([], [dict(original,lifecycle='withdrawn')], [original,dict(original,sha256='a'*64)]):
        owned(other+replacement)
        assert not p53.evidence(p53.PROFILES[target])[0]
        _, directory = native_server(dirs[bank])
        assert target not in Links(directory).hrefs
        assert bank+'/3i' in Links(directory).hrefs
        assert target not in {path for item in brief.collect(bank) for path,_ in item.contributors}
        status, body = native_server(target)
        assert status == 200 and b'No eligible scoped evidence' in body and doc[6].encode() not in body


# Keep the G1 workflow's explicit entrypoints fixed. These P6 modules can also
# be run independently; the imports are local to avoid a fixture import cycle.
def test_p6_native_experience_readings_and_mosaic():
    from tests import test_mundara_p6_experience as p6
    p6.test_p6_metric_readings_are_bound_to_displayed_metrics()
    p6.test_p6_mosaic_area_guard_and_published_labels()


def test_p6_native_experience_industry_and_country_journeys(native_server):
    from tests.test_mundara_p6_experience import test_p6_all_industry_roles_and_native_journeys
    test_p6_all_industry_roles_and_native_journeys(native_server)


def test_p6_native_enterprise_exact_retained_projections():
    from tests import test_mundara_p6_enterprises as p6
    p6.test_p6_retained_balance_sheet_matches_original_review()
    p6.test_p6_measure_uses_only_eligible_exact_reported_value()


def test_p6_native_enterprise_all_twelve_journeys(native_server):
    from tests.test_mundara_p6_enterprises import test_p6_enterprise_depth_native_journeys
    test_p6_enterprise_depth_native_journeys(native_server)


def test_p6_native_enterprise_source_withdrawals(native_server):
    from tests import test_mundara_p6_enterprises as p6
    p6.test_p6_withdrawal_removes_new_balance_sheet_headline_and_lenses(native_server)
    p6.test_p6_provider_context_withdrawal_is_not_reconstructed(native_server)


def test_p62_native_enterprise_journeys(native_server):
    from tests.test_mundara_p62_enterprises import test_p62_exact_readings_and_existing_routes
    test_p62_exact_readings_and_existing_routes(native_server)


def test_p62_native_enterprise_withdrawals(native_server):
    from tests.test_mundara_p62_enterprises import test_p62_source_loss_hides_selected_readings
    test_p62_source_loss_hides_selected_readings(native_server)


def test_p62_existing_release_batch_identity():
    from tests.test_mundara_p62_enterprises import test_p62_no_source_delivery_or_protected_scope_change
    test_p62_no_source_delivery_or_protected_scope_change()


# LI-1 public-only: register both existing focused suites with this already
# hosted journey suite; no workflow, test baseline or owner guard is changed.
from tests.test_groe_li1_native_journey import LI1NativeJourneyTests
from tests.test_groe_li1_public_projection import LI1PublicProjectionTests


def test_li1_anonymous_http_public_projection(native_server):
    from cios.applications.flora import mundara_li1_evidence as li1
    from cios.applications.flora.research_intelligence.source_lifecycle import lifecycle_path
    from cios.applications.flora.storage import atomic_write_json

    # native_server provides an isolated temporary FLORA_DATA_DIR. These are
    # fixture-only lifecycle records, never a live Source grant or seed.
    docs = [li1.DOCUMENTS[k] for k in ('li1-lbg-q326', 'li1-ezj-h126')]
    rows = [{'url': d[1], 'sha256': d[6], 'lifecycle': 'current'} for d in docs]
    targets = (
        (p5.LLOYDS, 'Interest income is a major driver of Lloyds earnings',
         (11084, 10106), 'nine months ended 30 September 2026 and 2025'),
        (p5.EASYJET, 'Passenger fares and additional services drive airline revenue',
         (2361, 2156, 1075, 978), 'six months ended 31 March 2026 and 2025'),
    )

    def write():
        atomic_write_json(lifecycle_path(), {'schema_version': '1.0', 'revisions': rows})

    def pages(path):
        for route in (path, p5.url(path, 'inside', 'economics')):
            status, body = native_server(route)
            assert status == 200, (route, status)
            yield body.decode('utf-8')

    # Missing owned lifecycle: do not fall back to bundled Source metadata.
    for path, title, _, _ in targets:
        assert all(title not in body for body in pages(path))
    write()
    for index, (path, title, values, scope) in enumerate(targets):
        other = targets[1-index][1]
        for body in pages(path):
            assert title in body and other not in body
            assert all(f'{value} GBP million' in body for value in values)
            assert scope in body and docs[index][6] in body
            assert docs[index][3] in body
            assert 'li1-fixture-' not in body and 'EVID-LI1-' not in body
    # No cross-enterprise selection in otherwise unrelated public profiles.
    for unrelated in (experience.GRID, experience.connected.BT):
        status, body = native_server(unrelated)
        assert status == 200, (unrelated, status)
        assert all(title.encode('utf-8') not in body for _, title, _, _ in targets)
    rows[0]['lifecycle'] = 'withdrawn'
    write()
    assert all(targets[0][1] not in body for body in pages(targets[0][0]))
    assert all(targets[1][1] in body for body in pages(targets[1][0]))
    rows.append({**rows[1], 'sha256': 'a' * 64})
    write()
    assert all(targets[1][1] not in body for body in pages(targets[1][0]))


# LI-2 uses the existing G1 validation path; no workflow or baseline changes.
from tests.test_groe_li1_calibration import GroeLI1CalibrationTests
from tests.test_groe_li1_typed_projection import TypedFinancialProjectionTests
from tests.test_groe_li2_review import (
    test_snapshot_is_bounded_and_conservative,
    test_hold_beats_reference_and_industry_priority,
    test_wrong_pinned_blob_rejected,
    test_exact_proposed_memory_owner_digest,
)

# LI-3 uses the existing G1 validation path; no workflow changes.
from tests.test_groe_li3_review import (
    test_li3_frozen_intake, test_li3_replay_and_crosswalk_fail_closed,
    test_li3_real_owner_preflight, authority, provider,
)
