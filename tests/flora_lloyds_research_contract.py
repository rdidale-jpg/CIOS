"""Finite additive-research exception to earlier presentation-only scope tests."""
import json,subprocess
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
BASE='201fe851a531ecb854d3ba8e3416bc667ab8c860'
DATA='enterprise-knowledge/banking/research-model/Assessment-Overlay.json'
LANDSCAPE_BASE='6d283a3025e6594e2ba50422c1707cd19faf9b92'
LANDSCAPE_SOURCES={'LL-LANDSCAPE-STRATEGY','LL-LANDSCAPE-ANNUAL'}
LANDSCAPE_CLAIMS={'LBG-LS-'+key for key in ('PURPOSE','VISION','PILLARS','PROMISE','MORTGAGE','INSURANCE')}
SOURCES={'LCE-WORKFORCE','LCE-ANNUAL-OPERATIONS','LCE-VERTEX','LCE-DELIVERY','LCE-BOARD','LCE-SETTLEMENT','LCE-LAUNCH'}

def preserved_research_cut():
    from cios.applications.flora.research_intelligence import model
    from cios.applications.flora import lloyds_gold as g
    baseline=json.loads(subprocess.check_output(['git','show',BASE+':'+DATA],cwd=ROOT))
    current=model.load_assessment()
    for key,value in baseline.items():
        if key in {'sources','claims','suppliers','relationships'}:assert current[key][:len(value)]==value,key
        else:assert current[key]==value,key
    before_landscape=json.loads(subprocess.check_output(['git','show',LANDSCAPE_BASE+':'+DATA],cwd=ROOT))
    for key,value in before_landscape.items():
        if key in {'sources','claims'}:assert current[key][:len(value)]==value,key
        else:assert current[key]==value,key
    added_sources=current['sources'][len(before_landscape['sources']):]
    added_claims=current['claims'][len(before_landscape['claims']):]
    assert {x['id'] for x in added_sources}==LANDSCAPE_SOURCES
    assert {x['id'] for x in added_claims}==LANDSCAPE_CLAIMS
    assert len(added_sources)==2 and len(added_claims)==6
    assert all(x['asset_id']=='BK-ENT-001' and set(x['source_ids'])<=LANDSCAPE_SOURCES
               and model.primary_claim_supported(current,x) for x in added_claims)
    new_sources=before_landscape['sources'][len(baseline['sources']):]
    new_claims=before_landscape['claims'][len(baseline['claims']):]
    assert {s['id'] for s in new_sources}==SOURCES
    assert {c['id'] for c in new_claims}=={'LBG-CE-'+k for k in g.CEO_KEYS}
    assert len(new_sources)==7 and len(new_claims)==58
    assert all(set(c['source_ids'])<=SOURCES for c in new_claims)
    assert all(c['asset_id']=='BK-ENT-001' and c['entity_scope']==g.recovery.GROUP for c in new_claims)
    assert {s['id'] for s in current['suppliers'][len(baseline['suppliers']):]}=={'SUP-VISA','SUP-ARCHAX','SUP-CAURA','SUP-PLANNA'}
    assert {r['id'] for r in current['relationships'][len(baseline['relationships']):]}=={'LCE-REL-'+k for k in ('VERTEX','VISAPILOT','ARCHAX','CAURA','PLANNARELATION')}
    changed=subprocess.check_output(['git','diff','--name-only',BASE,'--','enterprise-knowledge'],cwd=ROOT,text=True).splitlines()
    allowed={DATA}|{'enterprise-knowledge/banking/research-model/source-snapshots/'+s+'.txt' for s in SOURCES|LANDSCAPE_SOURCES}
    review_path='enterprise-knowledge/banking/research-model/Understanding-Review.json'
    from cios.applications.flora.research_intelligence.cycle import digest
    old_review=json.loads(subprocess.check_output(['git','show',BASE+':'+review_path],cwd=ROOT))
    new_review=json.loads((ROOT/review_path).read_text())
    assert old_review['baseline_digest']==digest(baseline)
    assert new_review['baseline_digest']==digest(current)
    assert {k:v for k,v in new_review.items() if k not in {'baseline_digest','sources'}}=={k:v for k,v in old_review.items() if k not in {'baseline_digest','sources'}}
    assert len(new_review['sources'])==len(old_review['sources'])
    rebound=[]
    for before,after in zip(old_review['sources'],new_review['sources']):
        assert {k:v for k,v in before.items() if k!='assessment_digest'}=={k:v for k,v in after.items() if k!='assessment_digest'}
        if 'assessment_digest' in before:
            assert before['assessment_digest']==old_review['baseline_digest']
            assert after['assessment_digest']==new_review['baseline_digest']
            rebound.append(before['id'])
        else:assert before==after
    assert set(rebound)=={'DEPTH-LBG-AI','DEPTH-LBG-LEGACY','DEPTH-LBG-WALLET','DEPTH-LBG-CURVE'}
    allowed.add(review_path)
    allowed.update({'enterprise-knowledge/banking/research-model/source-snapshots/PFI-Lloyds-Q326.json','enterprise-knowledge/banking/research-model/source-snapshots/LEI-Lloyds-H126.json'})
    original_facts=json.loads(subprocess.check_output(['git','show','8be67e3d49ad17886c1cc14da3c646271b21017e:enterprise-knowledge/banking/research-model/source-snapshots/PFI-Lloyds-Q326.json'],cwd=ROOT))['fact_bindings']
    current_facts=json.loads((ROOT/'enterprise-knowledge/banking/research-model/source-snapshots/PFI-Lloyds-Q326.json').read_text())['fact_bindings']
    for a,b in zip(original_facts,current_facts):
        assert a['key']==b['key'] and all(b['facts'][k]==v for k,v in a['facts'].items())
    # One separately reviewed BoE vintage. Preserve every original claim,
    # source, right, numeric input, cutoff and private run identity.
    from hashlib import sha256
    folder='enterprise-knowledge/banking/research-model/source-snapshots/'
    prior=folder+'F1-BOE-LPMZ598-Candidate.json'
    release=folder+'F1-BOE-LPMZ598-Review-20261219.json'
    original=(ROOT/prior).read_bytes()
    reviewed=(ROOT/release).read_bytes()
    assert not (ROOT/release).is_symlink()
    assert sha256(original).hexdigest()=='f783bdb4b671c8539e02f69a0fab765a12ecf74ad3bc2ec6c191fb900bfa79d2'
    assert sha256(reviewed).hexdigest()=='c29b704d500eb403e8298fa47d899b06ebeb7100b267e1b635546f1fff8b801c'
    review=json.loads((ROOT/'cios/applications/flora/research_intelligence/historical_review.json').read_bytes())['financial']
    assert review['previous_until']==json.loads(original)['review_until']
    assert json.loads(reviewed)==dict(json.loads(original),revalidation=review,review_until=review['through'])
    allowed.add(release)
    assert set(changed)<=allowed,changed
    # Original source files, asset identities, prior research rights and
    # historical records are preserved; this returns the immutable prior cut
    # so older 39-claim/7-source assertions continue to check their own release.
    return baseline
