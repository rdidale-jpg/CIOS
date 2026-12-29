"""Hosted native HTTP acceptance, using the existing real auth producer fixture."""
from contextlib import closing
from http.client import HTTPConnection
from http.server import ThreadingHTTPServer
from threading import Thread
from urllib.parse import urlencode

import pytest

from cios.applications.flora import mundara_atlas as atlas
from cios.applications.flora import mundara_atlas_private as private
from cios.applications.flora import mundara_experience as x
from cios.applications.flora.web.app import FloraWebHandler
from tests.test_flora_security_repair_01b import authority, signed
from tests.test_mundara_p5_exploration import native_server
from tests.test_mundara_intelligence_delivery import owned


def test_public_home_and_explainability(native_server):
    status,body=native_server('/')
    assert status==200 and b'<h1>Insight Atlas</h1>' in body
    assert b'Groe Today' not in body and b'aria-label="Reading navigation"' not in body
    assert b'p54-atlas-art' in body and b'Explore the intelligence world' in body
    assert b'>Explained</a>' in body and b'Compare enterprises' in body
    assert body.count(b'data-atlas-industry=')==6
    assert body.count(b'class="atlas-map-count"')==6
    assert b'evidence-backed profiles' in body and b'detailed profiles' in body
    assert body.count(b'Explore profiles and topics') == 6
    assert b'/mundara/uk/banking?view=landscape&amp;topic=enterprises' in body
    assert b'My Atlas</a>' not in body
    assert native_server('/mundara/my-atlas')[0]==403
    assert native_server('/mundara/my-atlas','HEAD')[0]==403
    status,body=native_server(atlas.METHOD)
    assert status==200 and b'Observation' in body and b'Published intelligence' in body
    assert b'No live AI answers' in body
    assert native_server(atlas.METHOD+'?arbitrary=1')[0]==403
    from cios.applications.flora.mundara_p8 import MEMBERSHIP
    assert MEMBERSHIP == atlas.METHOD+'#membership'
    assert b'id="membership"' in body
    assert ('href="'+MEMBERSHIP+'">Explore membership</a>').encode() in native_server('/')[1]
    # Fragments are client presentation state, never new request selectors.
    plans = body.split(b'<section id="membership"',1)[1]
    assert b'Explore membership</h2>' in plans
    assert plans.count(b'data-membership-plan=') == 3
    for name, price in (('Free','£0'),('Standard','£60'),('Premium','£120')):
        assert f'<h3>{name}</h3>'.encode() in plans
        assert f'<strong>{price}</strong>'.encode() in plans
    assert b'paid tiers and subscription checkout are not enabled' in plans
    assert plans.count(b'Not yet available for purchase') == 2
    assert b'<form' not in plans
    assert native_server(atlas.METHOD,'HEAD')[0]==200
    assert native_server('/mundara/membership')[0]==403
    for invalid in ('?plan=premium','?arbitrary=1','/','?workspace=other'):
        assert native_server(atlas.METHOD+invalid)[0]==403
    assert native_server('/mundara/workspace/growth')[0]==403
    assert native_server('/mundara/my-atlas')[0]==403
    assert native_server('/mundara/compare')[0]==200
    assert native_server('/mundara/compare?left=/mundara/twins&right=/mundara/uk')[0]==403


def test_exact_source_withdrawal_updates_industry_atlas(native_server):
    from cios.applications.flora.mundara_overview_evidence import DOCUMENTS,ROWS
    item=DOCUMENTS['p57-boe-fsr']
    title=ROWS['p57-boe-fsr'][0][2]
    target='/mundara/editions?period=weekly&industry=banking'
    owned([{'url':item[1],'sha256':item[6],'lifecycle':'current'}])
    status,body=native_server(target)
    assert status==200 and title.encode() in body
    assert b'Ability to absorb losses' in native_server(x.BANKING)[1]
    owned([{'url':item[1],'sha256':item[6],'lifecycle':'withdrawn'}])
    status,withdrawn=native_server(target)
    assert status==200 and title.encode() not in withdrawn
    assert b'Ability to absorb losses' not in native_server(x.BANKING)[1]


@pytest.mark.real_security_boundary
def test_explicit_exploration_consent_and_verified_request(authority,tmp_path,monkeypatch):
    monkeypatch.setenv('FLORA_AUTH_PROVIDER','local')
    store,_,csrf,headers,_=signed(authority,tmp_path)
    with ThreadingHTTPServer(('127.0.0.1',0),FloraWebHandler) as server:
        thread=Thread(target=server.serve_forever,daemon=True)
        thread.start()
        def request(path,method='GET',fields=None,authenticated=True,origin='https://flora.test'):
            h=dict(headers) if authenticated else {}
            if method=='POST':
                h.update({'Origin':origin,'Content-Type':'application/x-www-form-urlencoded'})
            with closing(HTTPConnection('127.0.0.1',server.server_port,timeout=30)) as conn:
                conn.request(method,path,body=urlencode(fields or {}) if method=='POST' else None,headers=h)
                res=conn.getresponse()
                return res.status,res.read()
        try:
            assert request(atlas.PERSONAL,authenticated=False)[0]==403
            assert request(atlas.PERSONAL)[0]==200
            assert private.read(headers)==private.Exploration()
            mark={'action':'mark','path':x.BANKING,'view':'landscape','topic':'','csrf':csrf}
            assert request(atlas.ACTION,'POST',mark)[0]==403
            enable={'action':'enable','csrf':csrf}
            assert request(atlas.ACTION,'POST',enable,authenticated=False)[0]==403
            assert request(atlas.ACTION,'POST',enable,origin='https://evil.test')[0]==403
            assert request(atlas.ACTION,'POST',{'action':'enable','csrf':'invalid'})[0]==403
            assert request(atlas.ACTION,'POST',enable)[0]==303
            assert private.read(headers)==private.Exploration(True,())
            assert request(x.BANKING)[0]==200
            assert private.read(headers).topics==()  # GET does not silently record
            assert request(atlas.ACTION,'POST',mark)[0]==303
            assert request(atlas.ACTION,'POST',mark)[0]==303
            assert len(private.read(headers).topics)==1
            assert request(atlas.ACTION,'POST',{**mark,'path':'/mundara/twins'})[0]==403
            assert request(atlas.ACTION,'POST',{**mark,'view':'tools'})[0]==403
            assert request(atlas.ACTION,'POST',{**mark,'workspace_id':'other'})[0]==403
            assert request(atlas.PERSONAL,authenticated=False)[0]==403
            assert request(atlas.ACTION,'POST',{'action':'clear','csrf':csrf})[0]==303
            assert private.read(headers).enabled and private.read(headers).topics==()
            assert request(atlas.ACTION,'POST',{'action':'disable','csrf':csrf})[0]==303
            assert private.read(headers)==private.Exploration()
            assert request(atlas.FEEDBACK,'POST',{'feedback':'sample note','csrf':csrf,'share':'no'})[0]==403
            assert request(atlas.FEEDBACK,'POST',{'feedback':'sample note','csrf':csrf,'share':'yes'})[0]==303
            with store.transaction() as db:
                assert db.execute('SELECT count(*) FROM meta WHERE key LIKE ?',(private._PREFIX+'%',)).fetchone()[0]==0
                assert db.execute('SELECT count(*) FROM meta WHERE key LIKE ?',(private._FEEDBACK+'%',)).fetchone()[0]==1
            store.revoke_offline('synthetic-human','synthetic-workspace')
            assert request(atlas.PERSONAL)[0]==403
            assert request(atlas.ACTION,'POST',enable)[0]==403
        finally:
            server.shutdown()
            thread.join()


from tests.test_flora_auth2_655 import provider
from tests.test_mundara_colleague_alpha import actor
from tests.test_flora_sales_pipeline import web


@pytest.mark.real_security_boundary
def test_owner_schedule_readiness_scope_and_candidate_states(web, actor):
    assert web('/mundara/twins',authenticated=False)[0]==403
    status, plan_html, _ = web(atlas.METHOD)
    assert status == 200 and 'You are signed in. Your current access is unchanged.' in plan_html
    assert '<span>Signed in</span>' in plan_html
    assert 'Not yet available for purchase' in plan_html
    status,html,_=web('/mundara/twins')
    assert status==200
    for text in ('Owner Intelligence Atlas','Separate the states','Research readiness and applicable schedules',
                 'Retained assessment overlays','Top 3 existing research-plan priorities',
                 'Authorised Blueprint candidate packages','No Blueprint candidate packages inspectable'):
        assert text in html
    assert 'Private exploration histories are never shown here.' in html
    assert 'Dot research stays outside runtime' in html


def test_strict_public_method_and_compare_headers(native_server):
    assert native_server(atlas.METHOD,'HEAD')[0]==200
    assert native_server('/mundara/compare','HEAD')[0]==200
    assert native_server('/mundara/twins','HEAD')[0]==403
    assert native_server('/mundara/compare?left=/mundara/twins&right=/mundara/uk','HEAD')[0]==403



@pytest.mark.real_security_boundary
def test_owner_feedback_storage_failure_is_explicit_and_does_not_bypass_authority(web, actor, monkeypatch):
    store,token,csrf,headers=actor
    with store.transaction() as db:
        private.feedback(db,store.resolve(token),{'csrf':[csrf],'feedback':['<review>'],'share':['yes']})
    status,html,_=web('/mundara/twins')
    assert status==200 and '&lt;review&gt;' in html and '<review>' not in html
    assert web('/mundara/twins',authenticated=False)[0]==403

    def unavailable():
        raise PermissionError('Security storage unavailable')
    monkeypatch.setattr(private,'_shared_feedback',unavailable)
    status,html,_=web('/mundara/twins')
    assert status==200 and 'Shared feedback unavailable. No feedback count can be verified.' in html
    assert '&lt;review&gt;' not in html and 'No shared feedback.' not in html
    assert 'Owner Intelligence Atlas' in html and 'Research portfolio' in html
    assert web('/mundara/twins',authenticated=False)[0]==403
    with pytest.raises(PermissionError):
        private.owner_feedback({})


def test_p71_selected_reading_disappears_when_exact_source_withdrawn(native_server):
    route = x.AVIATION+'/nats'
    reading = next(r for r in atlas.inventory() if r.path == route)
    assert reading.available and len(reading.rows) == 1
    row = reading.rows[0]
    key = {'url':row['original_url'],'sha256':row['revision']}
    owned([{**key,'lifecycle':'current'}])
    assert next(r for r in atlas.inventory() if r.path == route).available
    status, body = native_server('/mundara/editions?period=weekly&industry=aviation')
    assert status == 200 and b'NATS</a> \xc2\xb7 Focused' in body
    owned([{**key,'lifecycle':'withdrawn'}])
    assert not next(r for r in atlas.inventory() if r.path == route).available
    status, body = native_server('/mundara/editions?period=weekly&industry=aviation')
    assert status == 200 and b'NATS</a> \xc2\xb7 Focused' not in body


def test_p72_reference_art_in_exploration_canvas(native_server):
    from cios.applications.flora import mundara_connections as connected
    for path, art in ((connected.ARM, 'arm'), (connected.BT, 'bt'),
                      (connected.GOV+'/defra', 'defra'), (x.GRID, 'grid')):
        for view in ('landscape', 'inside'):
            status, body = native_server(path+'?view='+view)
            assert status == 200
            assert body.count(b'class="p72-reference-lead"') == 1
            assert body.count(('/mundara/art/p55-ref-'+art+'"').encode()) == 1
            assert b'Back a screen' in body and b'UK home' in body
            assert b'Sources &amp; evidence' in body
        status, raw = native_server('/mundara/art/p55-ref-'+art)
        assert status == 200 and raw[:4] == b'RIFF'


def test_groe_screen_brand_without_route_or_entitlement_change(native_server):
    # Real public routes retain technical paths while sharing the new product identity.
    import re
    routes=('/', '/mundara/uk', '/mundara/uk/banking',
            '/mundara/uk/banking/lloyds?view=inside', '/mundara/uk/aviation',
            '/mundara/uk/aviation/easyjet?view=inside', '/mundara/uk/energy',
            '/mundara/uk/technology','/mundara/uk/central-government',
            '/mundara/uk/telecommunications', atlas.METHOD, '/mundara/compare',
            '/auth/register')
    for path in routes:
        status,body=native_server(path)
        assert status==200, path
        assert b'<meta name="application-name" content="Groe">' in body, path
        assert b'<meta property="og:site_name" content="Groe">' in body, path
        assert re.search(rb'<title>[^<]+ \xc2\xb7 Groe</title>',body), path
        assert b'<a class="brand" href="/" aria-label="groe">gr<span class="p8-mark" aria-hidden="true"></span>e</a>' in body and b'Insight. Investment. Sales.' in body, path
        assert b'Welcome to Mundara' not in body and b'Ask Mundara</' not in body, path
        assert b'href="/mundara/uk"' in body, path
    # Native fixture deliberately has no usable security store. Test the local
    # unavailable screen without changing its fail-closed status, and inspect
    # the managed sign-in presenter used by the real browser auth suite.
    status,body=native_server('/auth/sign-in')
    assert status==503 and b'<a href="/flora">groe</a>' in body
    from cios.applications.flora.mundara_welcome import signin
    welcome=signin('example-csrf')
    assert 'Welcome to Groe' in welcome and 'Insight. Investment. Sales.' in welcome
    assert 'action="/auth/sign-in"' in welcome and 'name="csrf"' in welcome
    assert native_server('/mundara/my-atlas')[0]==403
    assert native_server('/mundara/workspace/growth?view=pursue')[0]==403

def test_p8_native_explainability_and_assets(native_server):
    from cios.applications.flora import mundara_p8
    status, body = native_server(atlas.METHOD)
    assert status == 200
    assert body.count(b'data-p8-model=') == 6
    for key, *_ in mundara_p8.TOPICS:
        assert ('id="'+key+'"').encode() in body
        assert ('href="#'+key+'"').encode() in body
        status, raw = native_server('/mundara/art/p8-'+key)
        assert status == 200 and raw[:4] == b'RIFF' and raw[8:12] == b'WEBP'
    assert b'Public / Free' in body and b'paid tiers and subscription checkout are not enabled' in body
    assert native_server('/mundara/art/p8-atlas')[1][8:12] == b'WEBP'
    assert b'<h1>Explained</h1>' in body
    assert b'Imagine being able to see how a business works' in body
    assert b'If we don' in body and b'leave that gap visible' in body
    for route, key in (('/', None), ('/mundara/editions?period=weekly&industry=banking', None),
                       ('/mundara/uk?topic=economy','economy'), ('/mundara/uk/banking?view=inside','enterprise'),
                       ('/mundara/uk/aviation?view=forces','forces'),('/mundara/compare','evidence')):
        status, body = native_server(route)
        assert status == 200
        nav = body.split(b'<nav aria-label="Primary">',1)[1].split(b'</nav>',1)[0]
        assert nav.index(b'>Explore</a>') < nav.index(b'>Explained</a>')
        assert ('href="'+atlas.METHOD+'"').encode() in nav
        assert b'Public / Free' in body
        if key:
            assert ('href="'+atlas.METHOD+'#'+key+'">How this works</a>').encode() in body
        else:
            assert b'aria-label="Reading navigation"' not in body
            assert b'<h1>Insight Atlas</h1>' in body
    assert native_server('/mundara/my-atlas')[0] == 403
    assert native_server('/mundara/art/p8-unknown')[0] == 403

def test_certification_mark_is_positive_only_and_atlas_legend_is_compact(native_server):
    # Owner UX feedback: no repeated negative status on any uncertified profile.
    status, body = native_server('/')
    assert status == 200
    intro = body.split(b'class="atlas-intro"',1)[1].split(b'</section>',1)[0]
    assert intro.count(b'id="twin-certification"') == 1
    assert b'data-twin-certification-legend="true"' in intro
    assert b'No certificates published yet' in intro
    assert b'href="/mundara/how-mundara-knows#twin-certification"' in intro
    assert b'Certification not assessed' not in body
    assert b'data-twin-certification="certified"' not in body
    for route in ('/mundara/uk/banking/lloyds?view=inside',
                  '/mundara/uk/aviation/easyjet?view=inside',
                  '/mundara/uk/banking?view=landscape&topic=enterprises',
                  '/mundara/uk/aviation?view=landscape&topic=enterprises'):
        status, body = native_server(route)
        assert status == 200, route
        assert b'Certification not assessed' not in body, route
        assert b'data-twin-certification="certified"' not in body, route
        assert b'data-twin-certification-legend="true"' not in body, route
    status, body = native_server(atlas.METHOD)
    assert status == 200
    assert b'The trust mark beside a profile means a current accepted certification has been published' in body
    assert b'data-twin-certification-legend="true"' in body


@pytest.mark.real_security_boundary
def test_li2_review_queue_is_owner_only(web, actor):
    status, html, _ = web('/mundara/twins')
    assert status == 200
    for label in ('Integration review queue','356 candidate groups','12 enterprise profiles',
                  '84 field-gap tracks','Lloyds and easyJet reference twins','Review only.'):
        assert label in html
    assert 'row_sha256' not in html and 'R26-LBG-01' not in html
    assert web('/mundara/twins',authenticated=False)[0] == 403
    status, public, _ = web('/mundara/uk',authenticated=False)
    assert status == 200 and 'li2-integration-review' not in public


@pytest.mark.real_security_boundary
def test_li3_incremental_intake_is_owner_only(web, actor):
    status, body, _ = web('/mundara/twins')
    assert status == 200
    for label in ('Integration priorities · waves 22–29','456 retained candidate groups',
                  '100 additional groups','356 earlier groups verified unchanged',
                  '193 groups linked','137 have proposed material requirement links',
                  'no certification denominator established'):
        assert label in body
    for hidden in ('row_sha256','R28-DEF-01','R26-LBG-F01','group_requirement_links'):
        assert hidden not in body
    assert web('/mundara/twins',authenticated=False)[0] == 403
    for route in ('/mundara/uk','/mundara/uk/banking/lloyds?view=inside',
                  '/mundara/uk/aviation/easyjet?view=inside'):
        status, public, _ = web(route,authenticated=False)
        assert status == 200 and 'li3-integration-intake' not in public
