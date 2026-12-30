"""Hosted full native Groe journey regression (no private data or new authority)."""
import os
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch


class LI1NativeJourneyTests(unittest.TestCase):
    def test_native_reference_landscape_and_economic_detail(self):
        from cios.applications.flora import mundara_experience as experience, mundara_li1_evidence as li1
        from cios.applications.flora.research_intelligence.source_lifecycle import lifecycle_path
        from cios.applications.flora.storage import atomic_write_json

        with TemporaryDirectory() as tmp, patch.dict(os.environ,{'FLORA_DATA_DIR':tmp}):
            rows=[{'url':doc[1],'sha256':doc[6],'lifecycle':'current'} for doc in li1.DOCUMENTS.values()]
            def write(): atomic_write_json(lifecycle_path(),{'schema_version':'1.0','revisions':rows})
            write()
            targets=((experience.BANKING+'/lloyds','Interest income is a major driver of Lloyds earnings','11084'),
                     (experience.AVIATION+'/easyjet','Passenger fares and additional services drive airline revenue','2361'))
            for path, heading, value in targets:
                for view,topic in (('landscape',None),('inside','economics')):
                    with self.subTest(path=path,view=view):
                        rendered=experience.render(path,view,topic)
                        self.assertIn(heading,rendered)
                        self.assertIn(value,rendered)
                        self.assertNotIn('li1-fixture-',rendered)
            rows[0]['lifecycle']='withdrawn'; write()
            self.assertNotIn(targets[0][1],experience.render(targets[0][0],'landscape',None))
            self.assertIn(targets[1][1],experience.render(targets[1][0],'landscape',None))
            rows[1]['lifecycle']='withdrawn'; write()
            self.assertNotIn(targets[1][1],experience.render(targets[1][0],'landscape',None))


# Groe Twin Quality: actual native HTTP pages, approved design-only contract,
# deliberate regressions and withdrawal. Runs in the existing commercial gate.
import pytest
from cios.applications.flora import mundara_li1_evidence as li1
from cios.applications.flora.research_intelligence.source_lifecycle import lifecycle_path
from cios.applications.flora.storage import atomic_write_json
from tools.research import groe_native_quality as quality
from tests.test_mundara_p5_exploration import native_server


@pytest.fixture
def quality_pages(native_server):
    pins=[{'url':d[1],'sha256':d[6],'lifecycle':'current'} for d in li1.DOCUMENTS.values()]
    def get(path):
        status,raw=native_server(path)
        assert status==200,path
        return raw
    atomic_write_json(lifecycle_path(),{'schema_version':'1.0','revisions':pins})
    pages={route:get(route).decode() for route in quality.ROUTES}
    return pages,get,pins


def test_actual_native_design_withdrawal_and_restore(quality_pages):
    pages,get,pins=quality_pages
    assert quality.evaluate_set(pages,art_read=get)['disposition']=='DESIGN_PASS'
    route_l=quality.p5.LLOYDS; route_e=quality.p5.EASYJET
    assert 'Interest income is a major driver of Lloyds earnings' in pages[route_l]
    assert 'Passenger fares and additional services drive airline revenue' in pages[route_e]
    pins[0]['lifecycle']='withdrawn'
    atomic_write_json(lifecycle_path(),{'schema_version':'1.0','revisions':pins})
    withdrawal={r:get(r).decode() for r in quality.ROUTES}
    assert quality.evaluate_set(withdrawal,art_read=get)['disposition']=='DESIGN_PASS'
    assert 'Interest income is a major driver of Lloyds earnings' not in withdrawal[route_l]
    assert 'Passenger fares and additional services drive airline revenue' in withdrawal[route_e]
    pins[0]['lifecycle']='current';pins[1]['lifecycle']='withdrawn'
    atomic_write_json(lifecycle_path(),{'schema_version':'1.0','revisions':pins})
    withdrawal={r:get(r).decode() for r in quality.ROUTES}
    assert quality.evaluate_set(withdrawal,art_read=get)['disposition']=='DESIGN_PASS'
    assert 'Interest income is a major driver of Lloyds earnings' in withdrawal[route_l]
    assert 'Passenger fares and additional services drive airline revenue' not in withdrawal[route_e]
    pins[1]['lifecycle']='current'
    atomic_write_json(lifecycle_path(),{'schema_version':'1.0','revisions':pins})
    restored={r:get(r).decode() for r in quality.ROUTES}
    assert quality.evaluate_set(restored,art_read=get)['disposition']=='DESIGN_PASS'
    assert all(quality.structure(restored[r])==quality.structure(pages[r]) for r in pages)


def test_native_design_regressions_held(quality_pages):
    mutations=[
    (lambda p:p.replace('<style>','<style>main{opacity:.1}',1),'protected_styles_changed'),
    (lambda p:p.replace('class="p5-panorama"','class="p5-panorama-lost"',1),'protected_shell_changed'),
    (lambda p:p.replace('/mundara/art/bank-cutaway','/mundara/art/airport-cutaway',1),'protected_art_changed'),
    (lambda p:p.replace('<main class=','<main hidden class=',1),'protected_main_changed'),
    (lambda p:p.replace('class="p5-panorama"','class="p5-panorama" style="display:none"',1),'protected_shell_changed'),
    (lambda p:p.replace('style="left:18%;top:56%" href="/mundara/uk/banking/lloyds?view=inside&amp;topic=retail"','style="left:18%;top:56%" href="/mundara/uk/banking/lloyds?view=inside&amp;topic=commercial"',1),'protected_hotspots_changed'),
    ]
    pages,get,_=quality_pages
    route=quality.p5.url(quality.p5.LLOYDS,'inside')
    for mutation,reason in mutations:
        candidate=mutation(pages[route])
        assert candidate!=pages[route],reason
        result=quality.evaluate(route,candidate,art_read=get)
        assert result['disposition']=='HOLD' and reason in result['reasons'],result
    # Industry-specific negative examples, including a plausible but wrong
    # peer illustration and disappearance of an industry operating section.
    route=quality.p5.url(quality.p5.AVIATION,'inside')
    for old,new,reason in (
        ('/mundara/art/aviation-system','/mundara/art/banking-system','protected_art_changed'),
        ('class="p6-activities"','class="p6-activities-lost"','protected_shell_changed'),
    ):
        candidate=pages[route].replace(old,new,1)
        assert candidate!=pages[route],reason
        result=quality.evaluate(route,candidate,art_read=get)
        assert result['disposition']=='HOLD' and reason in result['reasons'],result


def test_missing_route_asset_or_wrong_asset_bytes_holds(quality_pages):
    pages,get,_=quality_pages
    route=quality.p5.url(quality.p5.LLOYDS,'inside')
    assert quality.evaluate_set({r:p for r,p in pages.items() if r!=route},art_read=get)['disposition']=='HOLD'
    assert quality.evaluate('/not-a-native-template',pages[route],art_read=get)['disposition']=='HOLD'
    result=quality.evaluate(route,pages[route],art_read=lambda a:b'asset replacement')
    assert result['disposition']=='HOLD' and 'approved_art_bytes_changed' in result['reasons']


def test_text_is_not_frozen_or_a_claim_of_fact_validation(quality_pages):
    pages,get,_=quality_pages
    route=quality.p5.LLOYDS
    original=pages[route]
    # Test a text/number-only change. Design policy must not pretend this proves
    # it factually true; the existing independently authorised data gate decides.
    changed=original.replace('11084','22000')
    assert changed!=original
    result=quality.evaluate(route,changed,art_read=get)
    assert result['disposition']=='DESIGN_PASS' and 'design check only' in result['authority']
