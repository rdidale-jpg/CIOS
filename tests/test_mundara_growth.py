import pytest

from cios.applications.flora import mundara_growth as growth, offers, sales_pipeline
from cios.applications.flora.public_routes import public_request_target
from tests.test_flora_offer_library_587 import adopt, preferences
from tests.test_flora_offers_v1 import actor, pilot, draft
from tests.test_flora_security_repair_01b import authority
from tests.test_flora_sales_pipeline import web

pytestmark = pytest.mark.real_security_boundary


def test_growth_workspace_is_protected_and_role_aware(pilot, web):
    assert not public_request_target(growth.PATH)
    assert web(growth.PATH, authenticated=False)[0] == 403
    draft(pilot, name='Confidential Growth offer')
    shape = {'view': ['shape']}
    assert 'Confidential Growth offer' in growth.render(shape, pilot['seller'])
    assert 'Confidential Growth offer' not in growth.render(shape, pilot['outsider'])
    assert 'Confidential Growth offer' not in growth.render(shape, pilot['foreign'])
    assert 'Offer reviews' in growth.render({}, pilot['reviewer'])
    assert 'Offer reviews' not in growth.render({}, pilot['seller'])
    assert web(growth.PATH)[0] == 200
    sales_pipeline.create_opportunity('easyjet', values={'title':'Seller-owned fixture','problem':'Test scope'},
                                      headers=pilot['seller'])
    assert 'Seller-owned fixture' in growth.render({'view':['close']},pilot['seller'])
    assert 'Seller-owned fixture' not in growth.render({'view':['close']},pilot['owner'])
    assert 'Seller-owned fixture' in growth.render({'view':['close'],'scope':['workspace']},pilot['owner'])
    with pytest.raises(ValueError):
        growth.render({'view': ['shape','close']}, pilot['seller'])


def test_growth_discovers_existing_offer_and_keeps_private_shortlist_gates(pilot):
    from cios.applications.flora.research_intelligence import buying_evidence as research

    preferences(pilot, ('consulting','data','cyber','engineering','advisory'))
    offer = adopt(pilot, next(iter(research.OFFER_DIMENSIONS)))[0]
    offer = offers.save_offer({'evidence':'Synthetic delivery proof'},offer['id'],offer['version'],headers=pilot['seller'])
    offer = offers.transition(offer['id'],offer['version'],'submit',headers=pilot['seller'])
    offer = offers.transition(offer['id'],offer['version'],'approve','Synthetic review',headers=pilot['reviewer'])
    chosen = {'view':['discover'], 'selected':[offer['id']], 'industry':['Banking'], 'cutoff':['2026-11-13']}
    page = growth.render(chosen,pilot['seller'])
    assert 'Inspect offer fit' in page and 'Save a reviewed shortlist' in page
    assert 'buying intent requires separate evidence' in page.lower()
    assert not sales_pipeline.list_opportunities(headers=pilot['seller'])
    assessment = next(row for row in offers.discover('offer',offer['id'],intelligence=True,headers=pilot['seller']) if row['enterprise_slug']=='lloyds')
    detail = growth.render({**chosen, 'assessment':[assessment['assessment_id']]},pilot['seller'])
    assert 'Evidence, dates and limits' in detail and 'Return to matches' in detail


def test_growth_post_destinations_only_keep_existing_success_routes():
    start = 'https://flora.test'+growth.PATH+'?view=discover'
    assert growth.post_destination('/flora/offers/onboard-adopt','/flora/offers',start) == growth.url('shape')
    assert growth.post_destination('/flora/offers/shortlist-save','/flora/offers/shortlists?shortlist=existing',start) == growth.url('shortlists',shortlist='existing')
    assert growth.post_destination('/flora/offers/shortlist-save','/flora/offers/shortlists?shortlist=existing','/flora/offers') == '/flora/offers/shortlists?shortlist=existing'
    assert growth.post_destination('/flora/offers/development-handoff','/flora/sales/opp-'+'a'*32,start) == '/flora/sales/opp-'+'a'*32
