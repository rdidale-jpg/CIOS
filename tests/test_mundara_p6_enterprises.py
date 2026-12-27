"""P6 public enterprise depth: exact existing sources and native journeys."""
import json
from pathlib import Path

from cios.applications.flora import mundara_p6_enterprises as p6
from cios.applications.flora import mundara_p6_enterprise_evidence as retained
from cios.applications.flora import mundara_p59_evidence as p59
from cios.applications.flora import mundara_p53 as p53, mundara_p5 as p5
from cios.applications.flora import mundara_experience as experience
from cios.applications.flora import mundara_twin_evidence as twin
from tests.test_mundara_intelligence_delivery import owned
from tests.test_mundara_p5_exploration import native_server
from tests.test_flora_mundara_explore import Links


def exact_pins():
    base = json.loads(twin._RELEASE_REVISIONS.read_text())['revisions']
    pins = [{'url':doc[1], 'sha256':doc[6], 'lifecycle':'current'} for doc in p59.DOCUMENTS.values()]
    return base+pins


def test_p6_retained_balance_sheet_matches_original_review():
    ledger = json.loads((Path(__file__).parents[1]/'docs/research/mundara-r3/priority-ledger.json').read_text())
    sources = {row['source_ref']:row for row in ledger['sources']}
    values = {row['source_ref']:row for row in ledger['financial_comparison']}
    for key,ref in (('p59-starling','R3TW-STAR26'),('p59-coventry','R3TW-COV25')):
        doc = p59.DOCUMENTS[key]
        result = retained.rows_for(key, doc)
        assert len(result)==1
        source = sources[ref]
        assert (doc[1],doc[6]) == (source['final_url'], source['sha256'])
        metrics = {label: value for label,value,unit in result[0][-1] if unit=='GBP million'}
        facts = values[ref]['measures']
        from decimal import Decimal
        for label, field in (('Total assets','total_assets'),
                             ('Customer lending carrying amount','customer_lending_carrying_amount'),
                             ('Customer funding','customer_funding')):
            assert Decimal(metrics[label]) == Decimal(facts[field]['current_gbp_m'])
        assert not retained.rows_for(key, doc[:6]+('a'*64,)+doc[7:])
        assert not retained.rows_for(key, doc[:1]+('https://invalid.example.test/',)+doc[2:])


def test_p6_measure_uses_only_eligible_exact_reported_value():
    row = {'id':'test','summary':'Over 59 reported here.','metrics':[]}
    ref = p6.Measure('test','Reported','Not a market total.', '59')
    assert p6._metric(None,ref,{'test':row})[1]=='59'
    assert not p6._metric(None,ref,{})
    assert not p6._metric(None,ref,{'test':dict(row,summary='Revised result.')})
    assert p6._safe_rows([row,row])=={'test':row}
    assert not p6._safe_rows([row,dict(row,summary='Conflicting.')])


def test_p6_enterprise_depth_native_journeys(native_server):
    owned(exact_pins())
    assert len(p6.P6_PLANS)==12
    assert {p.industry for p in p6.P6_PLANS.values()} == {p6.B,p6.A,p6.G,p6.N,p6.T,p6.C}
    assert all(sum(p.industry==industry for p in p6.P6_PLANS.values())==2
               for industry in {p6.B,p6.A,p6.G,p6.N,p6.T,p6.C})
    for path,plan in p6.P6_PLANS.items():
        directory = p5.url(plan.industry,'landscape','enterprises')
        assert path in Links(native_server(directory)[1]).hrefs
        for view in ('landscape','inside','forces'):
            status,body = native_server(p5.url(path,view))
            assert status == 200, (path,view,status)
            assert (f'data-p6-enterprise="{path}"').encode() in body, (path,view)
            assert b'not a completed enterprise twin' in body, (path,view)
            assert b'Coverage and research still required' in body
            assert b'Back a screen' in body and b'UK home' in body
            if view=='landscape':
                assert body.count(b'data-p6-measure="')==len(plan.measures), path
            elif view=='inside':
                assert b'data-p6-lens' in body, path
            else:
                assert b'Question to investigate' in body, path
            assert all(experience.visitor_link(link) for link in Links(body).hrefs), path
        assert native_server(path+'?view=opportunities')[0]==403
    # Telecom uses the already-owned technology provider routes only.
    assert all(p6.C+'/'+path.rsplit('/',1)[-1] not in experience.PLACES for path in p6.PROVIDER_PATHS
               if p6.PLANS[path].industry==p6.C and path in p6.P6_PLANS)


def test_p6_withdrawal_removes_new_balance_sheet_headline_and_lenses(native_server):
    target=p6.B+'/starling'
    doc=p59.DOCUMENTS['p59-starling']
    original={'url':doc[1],'sha256':doc[6],'lifecycle':'current'}
    pins=exact_pins()
    others=[row for row in pins if row['url']!=doc[1]]
    owned(pins)
    records,_=p53.evidence(p53.PROFILES[target])
    assert any(row['id']=='p6-r3-starling-balance' for row in records)
    status,body=native_server(target)
    assert status==200 and b'data-p6-enterprise' in body and doc[6].encode() in body
    assert b'p6-r3-starling-balance' in body
    for change in ([dict(original,lifecycle='withdrawn')],[],[original,dict(original,sha256='a'*64)]):
        owned(others+change)
        assert not p53.evidence(p53.PROFILES[target])[0]
        status,body=native_server(target)
        assert status==200 and b'No eligible scoped evidence' in body
        assert b'data-p6-enterprise' not in body
        assert doc[6].encode() not in body
        assert b'Banking returns and software' not in body

def test_p6_provider_context_withdrawal_is_not_reconstructed(native_server):
    from cios.applications.flora import mundara_r2_breadth as breadth
    target=p6.T+'/cityfibre'
    plan=p6.PLANS[target]
    docs=[breadth.DOCUMENTS[key] for key in breadth.ORGANISATION_SOURCES['cityfibre']]
    pins=exact_pins()
    filter_urls={doc[1] for doc in docs}
    owned(pins)
    status,body=native_server(target)
    assert status==200 and plan.headline.encode() in body
    owned([row for row in pins if row['url'] not in filter_urls])
    status,body=native_server(target)
    assert status==200 and b'data-p6-enterprise' not in body
    assert plan.headline.encode() not in body
