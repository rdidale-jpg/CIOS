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


def test_native_self_review_and_targeted_industry_refresh(native_server):
    from cios.applications.flora import mundara_p61_economic_evidence as ons
    from tools.research import groe_factory_quality_cycle as cycle
    from tools.research import groe_factory_view_binding as binding
    from tools.research.groe_factory_refresh_proof import Stimulus

    pins={(d[1],d[6]) for b in (li1,ons) for d in b.DOCUMENTS.values()}
    def pin(values):
        atomic_write_json(lifecycle_path(),{"schema_version":"1.0","revisions":[
            dict(url=u,sha256=h,lifecycle="current") for u,h in sorted(values)]})
    def get(path):
        status,raw=native_server(path)
        assert status==200,path
        return raw
    seen=[]
    def page(route):
        seen.append(route)
        return get(route).decode()
    pin(pins)
    current=cycle.run(read_page=page,art_read=get)
    assert current["review_status"]=="DESIGN_CONTENT_IMPACT_CHECKED",current["failed"]
    assert len(seen)==16
    baseline=current["candidate"]
    assert current["publication"].startswith("HOLD_")
    assert set(current["independent_unbound_slots"])=={binding.BANK,binding.AIR,binding.NWG,binding.BA}
    for route in (cycle.P5.BANKING,cycle.P5.AVIATION):
        assert baseline.routes[route]["design"]["variant"]=="eligible_sector"

    # Fake a number with the same protected visual structure: design passes,
    # content fails. A truthful eligible design cannot be selected by the page.
    ll=cycle.P5.LLOYDS
    raw=page(ll)
    tampered=raw.replace("11084 GBP million","22000 GBP million")
    assert tampered!=raw
    assert cycle.design.evaluate(ll,tampered,art_read=get)["disposition"]=="DESIGN_PASS"
    assert cycle.content(ll,tampered,baseline.snapshot)
    stimulus=Stimulus("owned-source-lifecycle",li1.DOCUMENTS["li1-lbg-q326"][1])
    rejected=cycle.run(previous=baseline,stimuli=[stimulus],
        read_page=lambda r:tampered if r==ll else page(r),art_read=get)
    assert rejected["review_status"]=="HOLD" and ll in rejected["failed"]
    assert rejected["candidate"].routes[ll]["design"]["disposition"]=="DESIGN_PASS"
    assert rejected["candidate"].routes[ll]["content"]=="HOLD"
    # Self-correct by re-reading actual owners; no owner review or baseline overwrite.
    retry=cycle.run(previous=baseline,stimuli=[stimulus],read_page=page,art_read=get)
    assert retry["review_status"]=="DESIGN_CONTENT_IMPACT_CHECKED" and retry["candidate"].digest==baseline.digest

    av=cycle.P5.AVIATION
    eligible=page(av)
    wrong=eligible.replace('data-value="1.8"','data-value="18.0"',1)
    assert wrong!=eligible
    assert cycle.design.evaluate(av,wrong,art_read=get)["disposition"]=="DESIGN_PASS"
    assert cycle.content(av,wrong,baseline.snapshot)==["sector_component_differs_from_owner"]
    swapped=eligible.replace('/mundara/art/p74-land-transport','/mundara/art/p74-water-transport',1)
    assert swapped!=eligible and cycle.design.evaluate(av,swapped,art_read=get)["disposition"]=="HOLD"

    def withdraw(doc,previous,expected,subjects):
        seen.clear()
        stimulus=Stimulus("owned-source-lifecycle",doc[1])
        pin(pins-{(doc[1],doc[6])})
        result=cycle.run(previous=previous,stimuli=[stimulus,stimulus],read_page=page,art_read=get)
        assert result["review_status"]=="DESIGN_CONTENT_IMPACT_CHECKED",result["failed"]
        assert set(result["changed"])==expected and set(result["nominated"])==expected
        requested={r for r,t in cycle.design.ROUTES.items() if t[0] in subjects}
        assert set(seen)==requested
        for r in set(cycle.design.ROUTES)-requested:
            assert result["candidate"].routes[r] is previous.routes[r]
        return result,stimulus

    # easyJet withdrawal invalidates airline analytical candidate, but not
    # independently verified sector composition. It must NOT be published to
    # the unbound airline comparison merely because the industry route renders.
    doc=li1.DOCUMENTS["li1-ezj-h126"]
    after,stimulus=withdraw(doc,baseline,{binding.EZJ,binding.AIR},{cycle.P5.EASYJET,cycle.P5.AVIATION})
    assert after["candidate"].snapshot.receipts[binding.AIR]["result"] is None
    assert after["candidate"].routes[av]["design"]["variant"]=="eligible_sector"
    assert after["candidate"].routes[av]["page_sha256"]!=baseline.routes[av]["page_sha256"]
    assert after["candidate"].routes[av]["design"]["sector_selection_digest"]==baseline.routes[av]["design"]["sector_selection_digest"]
    assert 'Passenger fares and additional services drive airline revenue' not in page(av)
    assert cycle.content(av,eligible,after["candidate"].snapshot)==["native_industry_brief_differs_from_current_owner"]
    replay=cycle.run(previous=after["candidate"],stimuli=[stimulus],read_page=page,art_read=get)
    assert replay["changed"]==() and replay["candidate"].digest==after["candidate"].digest
    pin(pins)
    restored=cycle.run(previous=after["candidate"],stimuli=[stimulus],read_page=page,art_read=get)
    assert restored["candidate"].digest==baseline.digest

    doc=li1.DOCUMENTS["li1-lbg-q326"]
    bank,stimulus=withdraw(doc,baseline,{binding.LBG},{cycle.P5.LLOYDS,cycle.P5.BANKING})
    assert 'Other income moved in different directions across the divisions' not in page(cycle.P5.BANKING)
    assert bank['candidate'].routes[cycle.P5.BANKING]['brief_digest']!=baseline.routes[cycle.P5.BANKING]['brief_digest']
    assert bank["candidate"].routes[cycle.P5.BANKING]["design"]["sector_selection_digest"]==baseline.routes[cycle.P5.BANKING]["design"]["sector_selection_digest"]
    pin(pins)
    assert cycle.run(previous=bank["candidate"],stimuli=[stimulus],read_page=page,art_read=get)["candidate"].digest==baseline.digest

    # Economic structure is allowed to change to the approved partial design
    # when a genuine sector input is unavailable; a stale eligible page holds.
    doc=ons.DOCUMENTS["KZY4"]
    partial,stimulus=withdraw(doc,baseline,{binding.AIR_SECTOR},{cycle.P5.AVIATION})
    assert partial["candidate"].routes[av]["design"]["variant"]=="standard_or_partial"
    assert cycle.design.evaluate(av,eligible,art_read=get)["disposition"]=="HOLD"
    assert cycle.content(av,eligible,partial["candidate"].snapshot)
    # No event can smuggle an unreported owner change into a successful cycle.
    unreported=cycle.run(previous=baseline,stimuli=[],read_page=page,art_read=get)
    assert "owner_drift_or_unreported_impact" in unreported["failed"]
    pin(pins)
    restored=cycle.run(previous=partial["candidate"],stimuli=[stimulus],read_page=page,art_read=get)
    assert restored["candidate"].digest==baseline.digest
