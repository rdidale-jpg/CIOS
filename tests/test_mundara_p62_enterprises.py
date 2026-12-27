"""P6.2: use already-governed evidence for additional native enterprise readings."""
import json

from cios.applications.flora import mundara_p6_enterprises as depth
from cios.applications.flora import mundara_p53 as scoped, mundara_p5 as p5
from cios.applications.flora import mundara_experience as experience
from cios.applications.flora import mundara_twin_evidence as evidence
from cios.applications.flora.research_intelligence import source_delivery
from tests.test_mundara_intelligence_delivery import owned
from tests.test_mundara_p5_exploration import native_server
from tests.test_flora_mundara_explore import Links


def exact_pins():
    base = json.loads(evidence._RELEASE_REVISIONS.read_text())['revisions']
    # Fixture-only simulation of existing lifecycle approvals; not a claim all
    # production owner decisions are current.
    pins = source_delivery.batch_pins(source_delivery.P510_BATCH).values()
    return base + [{'url':url,'sha256':sha,'lifecycle':'current'} for url,sha in pins]


def rows_for(path):
    if path in depth.PROVIDER_PATHS:
        return depth._safe_rows(evidence.published_evidence(path.rsplit('/',1)[-1],include_r2=True))
    return depth._safe_rows(scoped.evidence(scoped.PROFILES[path])[0])


def test_p62_exact_readings_and_existing_routes(native_server):
    owned(exact_pins())
    assert not set(depth.P62_PLANS) & set(depth.P6_PLANS)
    assert len(depth.P6_PLANS)==12
    counts = {industry:sum(plan.industry==industry for plan in depth.P62_PLANS.values())
              for industry in (depth.B,depth.A,depth.G,depth.N,depth.T,depth.C)}
    assert all(count>=2 for count in counts.values()),counts
    for path,plan in depth.P62_PLANS.items():
        assert path in experience.PLACES, path
        assert plan.headline_requires and plan.lenses and plan.gap
        rows=rows_for(path)
        assert set(plan.headline_requires) <= set(rows), (path,plan.headline_requires,tuple(rows))
        assert all(lens.identifier in rows for lens in plan.lenses),(path,tuple(rows))
        assert all(depth._metric(plan,measure,rows) for measure in plan.measures), (path,tuple(rows))
        directory=p5.url(plan.industry,'landscape','enterprises')
        status, body=native_server(directory)
        assert status==200 and path in Links(body).hrefs,(path,directory)
        import re
        match = re.search(rb'<article[^>]*data-enterprise="'+re.escape(path.encode())+rb'"[^>]*>.*?</article>',body,re.S)
        assert match and body.count(('data-enterprise="'+path+'"').encode())==1,(path,directory)
        if path not in {depth.T+'/arm',depth.C+'/bt'}:
            expected=depth.directory_qualifier(path,rows.values(),'Scoped fallback')
            assert expected!='Scoped fallback' and expected.encode() in match.group(),path
        else:
            assert b'Reference enterprise' in match.group(),path
        for view in ('landscape','inside','forces'):
            status,body=native_server(p5.url(path,view))
            assert status==200,(path,view,status)
            assert body.count((f'data-p6-enterprise="{path}"').encode())==1,(path,view)
            assert b'not a completed enterprise twin' in body,(path,view)
            assert b'Coverage and research still required' in body,(path,view)
            assert b'Back a screen' in body and b'UK home' in body
            if view=='landscape':
                assert body.count(b'data-p6-measure="')==len(plan.measures),(path,view)
                for measure in plan.measures:
                    proof=rows[measure.identifier]['revision']
                    assert proof.encode() in body,(path,measure.identifier)
            if view=='inside':
                assert body.count(b'data-p6-lens="')==len(plan.lenses),(path,view)
            if view=='forces':
                assert b'Question to investigate' in body,(path,view)
            assert all(experience.visitor_link(link) for link in Links(body).hrefs),path
        # Do not add a commercial entitlement for the new readings.
        assert native_server(path+'?view=opportunities')[0]==403,path
        if plan.industry==depth.C and path.startswith(depth.T+'/'):
            assert depth.C+'/'+path.rsplit('/',1)[-1] not in experience.PLACES,path


def test_p62_source_loss_hides_selected_readings(native_server):
    pins=exact_pins()
    for path,plan in depth.P62_PLANS.items():
        owned(pins)
        rows=rows_for(path)
        required=rows[plan.headline_requires[0]]
        digest=required['revision']
        # An exact source may serve more than one observation in the same
        # reviewed document, so remove all rows governed by the selected pin.
        assert any(row['sha256']==digest for row in pins),(path,digest)
        filtered=[dict(row,lifecycle='withdrawn') if row['sha256']==digest else row for row in pins]
        owned(filtered)
        remaining=rows_for(path)
        assert plan.headline_requires[0] not in remaining,(path,required['id'])
        assert depth.directory_qualifier(path,remaining.values(),'Scoped fallback')=='Scoped fallback',path
        status,body=native_server(path)
        assert status==200,(path,status)
        from html import escape
        assert escape(plan.headline).encode() not in body,path
        for measure in plan.measures:
            if rows[measure.identifier]['revision']==digest:
                assert f'data-p6-measure="{measure.identifier}"'.encode() not in body,(path,measure.identifier)
    owned(pins)


def test_p62_no_source_delivery_or_protected_scope_change():
    assert source_delivery.batch_digest() == '8f629a2a22691d6211445a62ed1b5ef6a56a3fe8f0abc05750d1ce057c5d2e8e'
    assert source_delivery.batch_digest(source_delivery.P59_BATCH) == 'c618b83a601e1fe42f05dbb15462294fb024d014334593a8e2082f7ae349544b'
    assert source_delivery.batch_digest(source_delivery.P510_BATCH) == '649811dc3814eaf89b7b45bfa40fcdcc48fe6a85cc5da292684ec0de03e8da5f'
    assert source_delivery.batch_digest(source_delivery.P61_BATCH) == '214432348a6fc32c1581752204001b642cfb012baf938a844e0bf06375ab18ec'
    assert not any(path.endswith('/opportunities') for path in depth.P62_PLANS)
