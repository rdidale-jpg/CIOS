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


def test_p73_role_specific_native_journeys_and_boundaries(native_server):
    from cios.applications.flora import mundara_p73_depth as depth
    # Use real existing source-owner pins, not a fixture that admits Dot claims.
    owned(exact_pins())
    assert len(depth.JOURNEYS) == 7
    for path, journey in depth.JOURNEYS.items():
        for view in ('landscape','inside','forces'):
            status,body = native_server(p5.url(path,view))
            assert status == 200 and b'class="p73-journey"' in body, (path,view)
            assert b'Back a screen' in body and b'UK home' in body
            if view != 'landscape':
                assert body.count(b'class="p73-stage" data-p73-status=') == len(journey.stages)
                assert b'data-p73-status="connected"' in body
                assert b'data-p73-status="gap"' in body
            assert all(experience.visitor_link(href) for href in Links(body).hrefs), (path,view)
        assert native_server(path+'?view=opportunities')[0]==403
    # Do not imply the broader UK-operations route is the GSI legal entity.
    assert b'class="p73-journey"' not in native_server(p6.B+'/goldman-sachs')[1]


def test_p73_natwest_exact_reconciliation_and_nationwide_stock_context(native_server):
    from cios.applications.flora import mundara_p73_depth as depth
    # These lines are obtained through the existing public typed owner.
    nw = p6.B+'/natwest'
    na = p6.B+'/nationwide'
    _, lines = p53.evidence(p53.PROFILES[nw])
    output = depth._financial_visual(nw,lines)
    for expected in ('How reported income becomes profit','£8,862m','−£4,121m','−£423m','£4,318m'):
        assert expected in output
    assert 'two eligible retained source revisions' in output
    assert not depth._financial_visual(nw,[p for p in lines if p[0].metric!='peer_impairment'])
    latest = next(p for p in lines if p[0].metric=='peer_income' and p[0].fiscal_year==2026)
    assert not depth._financial_visual(nw,tuple(lines)+(latest,))
    assert b'How reported income becomes profit' in native_server(nw)[1]
    _, lines = p53.evidence(p53.PROFILES[na])
    stocks=depth._financial_visual(na,lines)
    assert 'Member funding and lending balances' in stocks and '£217,052m' in stocks and '£311,483m' in stocks
    assert 'do not reconcile to one another' in stocks
    assert not depth._financial_visual(na,[p for p in lines if p[0].metric!='loans'])


def test_p73_exact_source_withdrawal_and_conflicts_remove_role_evidence(native_server):
    from cios.applications.flora import mundara_p73_depth as depth
    pins=exact_pins()
    owned(pins)
    path=p6.B+'/starling'
    records,lines=p53.evidence(p53.PROFILES[path])
    selected=next(row for row in records if row['id']=='p59-r3tw-f020')
    assert selected['title'] in depth.render(path,'inside',records,lines)
    conflicting=[*records,dict(selected,summary='Conflicting observation')]
    assert selected['title'] not in depth.render(path,'inside',conflicting,lines)
    doc=p59.DOCUMENTS['p59-starling']
    owned([dict(row,lifecycle='withdrawn') if row['sha256']==doc[6] else row for row in pins])
    assert b'class="p73-journey"' not in native_server(p5.url(path,'inside'))[1]
    owned(pins)


def p75_pins():
    """Only pre-existing exact reviewed originals, never Dot candidate captures."""
    from cios.applications.flora import mundara_banking_research as banking
    from cios.applications.flora import mundara_p510_evidence as p510
    from cios.applications.flora import mundara_p75_depth as depth
    pins = exact_pins()
    for batch in (banking, p510):
        pins += [{'url':doc[1], 'sha256':doc[6], 'lifecycle':'current'}
                 for doc in batch.DOCUMENTS.values() if doc[6] in depth.REVISIONS.values()]
    return list({(pin['url'],pin['sha256']):pin for pin in pins}.values())


def test_p75_existing_owner_native_depth_and_exact_gate(native_server):
    from cios.applications.flora import mundara_p75_depth as depth
    pins=p75_pins()
    owned(pins)
    assert len(depth.JOURNEYS)==12 and len(depth.EXACT_DOT_REUSE)==2
    for path,(_,stages) in depth.JOURNEYS.items():
        for view in ('landscape','inside','forces'):
            status,body=native_server(p5.url(path,view))
            assert status==200, (path,view,status)
            assert body.count(f'data-p75-journey="{path}"'.encode())==1, (path,view)
            assert b'Back a screen' in body and b'UK home' in body
            if view!='landscape':
                assert body.count(b'data-p75-status=')==len(stages)
                assert b'data-p75-status="connected"' in body and b'data-p75-status="gap"' in body
                for _,_,ids in stages:
                    for identifier in ids:
                        assert f'data-p75-claim="{identifier}"'.encode() in body,(path,identifier)
            assert all(experience.visitor_link(href) for href in Links(body).hrefs),path
        assert native_server(path+'?view=opportunities')[0]==403
    hsbc,identifier,revision=depth.EXACT_DOT_REUSE['DOT09-HCTX']
    records,_=p53.evidence(p53.PROFILES[hsbc])
    row=next(r for r in records if r['id']==identifier)
    assert depth.selected(hsbc,[row])
    assert not depth.selected(hsbc,[dict(row,perimeter='different legal perimeter')])
    assert not depth.selected(hsbc,[dict(row,revision='a'*64)])
    assert not depth.selected(hsbc,[row,dict(row,summary='conflict')])
    assert not depth.selected('/mundara/uk/banking/lloyds',[row])
    owned([dict(pin,lifecycle='withdrawn') if pin['sha256']==revision else pin for pin in pins])
    assert b'data-p75-journey' not in native_server(p5.url(hsbc,'inside'))[1]
    owned(pins)
    bt,identifier,revision=depth.EXACT_DOT_REUSE['TEL6-O035']
    status,body=native_server(bt)
    assert status==200 and b'data-p75-chart="bt-service-revenue"' in body
    assert '£7,685m'.encode() in body and '£7,726m'.encode() in body
    assert b'different definitions' in body
    owned([dict(pin,lifecycle='withdrawn') if pin['sha256']==revision else pin for pin in pins])
    assert b'data-p75-chart' not in native_server(bt)[1]
    assert f'data-p75-claim="{identifier}"'.encode() not in native_server(p5.url(bt,'inside'))[1]
    owned(pins)


def test_p75_review_cursor_is_not_a_publication():
    import runpy
    tool=runpy.run_path(str(Path(__file__).parents[1]/'tools/ci/dot_integration_review.py'))
    delta=tool['delta']
    current=[{'id':'A','decision':'review_required'}]
    assert delta(current,current,False)['status']=='no_op'
    assert delta(current,current,True)['changed_or_recheck']==['A']
    assert delta([],current,False)['absent_review']==['A']
    assert delta(current,[],False)['added']==['A']
    assert delta([dict(current[0],decision='hold')],current,False)['changed_or_recheck']==['A']
    artifact=Path(__file__).parents[1]/'docs/flora-runtime/groe-p75'
    receipt=json.loads((artifact/'receipt.json').read_text())
    assert receipt['index_blob']==tool['blob'](artifact/'candidate-index.jsonl')
    assert receipt['source_index_blob']==tool['blob'](artifact/'source-index.json')
    assert receipt['group_records']==852 and receipt['source_identities']==685
    assert receipt['new_source_admissions']==receipt['new_claim_publications']==0
    index=[json.loads(line) for line in (artifact/'candidate-index.jsonl').read_text().splitlines()]
    exact=[row for row in index if row['decision']=='exact_retained_reuse_runtime_gate_required']
    assert {row['id'] for row in exact}=={'DOT09-HCTX','TEL6-O035'}
    assert all(row['publication']=='not a new admission or publication' for row in index)
    assert json.loads((artifact/'replay-receipt.json').read_text())['delta_counts']['status']=='no_op'
