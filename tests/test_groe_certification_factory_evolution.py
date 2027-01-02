"""Exact reviewer and predecessor proof; no reduced historical gates."""
from hashlib import sha256
from pathlib import Path
import subprocess
import pytest
from tools.research import groe_certification_factory_evolution as cert
from tools.research import groe_li8_owner_evolution as li8
from tools.research import groe_twin_commissioner_evolution as old
ROOT=Path(__file__).resolve().parents[1]

def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT)

def test_exact_reviewed_runtime_tree_and_current_successor():
    assert git('rev-parse',cert.BASE+'^{tree}').decode().strip()==cert.BASE_TREE
    assert git('rev-parse',cert.REVIEWER+'^{tree}').decode().strip()==cert.REVIEWER_TREE
    headers=git('cat-file','-p',cert.REVIEWER).split(b'\n\n',1)[0].splitlines()
    assert [p for p in headers if p.startswith(b'parent ')]==[b'parent '+cert.BASE.encode()]
    assert set(git('diff','--name-only',cert.BASE,cert.REVIEWER).decode().splitlines())==set(cert.RUNTIME_PATHS)
    for path in cert.RUNTIME_PATHS:
        assert cert.performance_predecessor(path,(ROOT/path).read_bytes())==git('show',cert.REVIEWER+':'+path)
    assert li8.active_pins(ROOT)==cert.PINS
    li8.assert_exact_successor(ROOT)
    for path,expected in cert.PREVIOUS_HASHES.items():
        prior=cert.predecessor(path,(ROOT/path).read_bytes())
        assert sha256(prior).hexdigest()==expected
        assert prior==git('show',cert.BASE+':'+path)

@pytest.fixture
def exact(tmp_path):
    for path in cert.PINS:
        p=tmp_path/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes((ROOT/path).read_bytes())
    return tmp_path

@pytest.mark.parametrize('path',cert.PINS)
def test_tamper_and_missing_fail(exact,path):
    li8.assert_exact_successor(exact)
    p=exact/path;p.write_bytes(p.read_bytes()+b'\n# tampered')
    with pytest.raises(AssertionError):li8.assert_exact_successor(exact)
    p.unlink()
    with pytest.raises(AssertionError):li8.assert_exact_successor(exact)

@pytest.mark.parametrize('path',cert.PREVIOUS_HASHES)
def test_mixed_predecessor_fails(exact,path):
    p=exact/path;p.write_bytes(cert.predecessor(path,p.read_bytes()))
    with pytest.raises(AssertionError):li8.assert_exact_successor(exact)


def _wrapped_catalogue():
    import json
    raw=git('show',cert.LANE_BASE+':tools/research/groe_public_review_catalogue.json')
    assert sha256(raw).hexdigest()==cert.PERFORMANCE_PINS['tools/research/groe_public_review_catalogue.json']
    return json.dumps({'schema':'groe-scheduled-portfolio-v1','mode':'proposal',
                       'catalogue':json.loads(raw)},sort_keys=True,separators=(',',':')).encode()


def test_exact_reviewer_package_and_bare_live_catalogue_are_distinct():
    import json
    from cios.applications.flora import integration_attestation as att, integration_inventory_receipt as inventory
    path='tools/research/groe_public_review_catalogue.json'
    assert git('rev-parse',cert.PACKAGE_BASE+'^{tree}').decode().strip()==cert.PACKAGE_BASE_TREE
    assert git('rev-parse',cert.PACKAGE_REVIEWER+'^{tree}').decode().strip()==cert.PACKAGE_TREE
    headers=git('cat-file','-p',cert.PACKAGE_REVIEWER).split(b'\n\n',1)[0].splitlines()
    assert [p for p in headers if p.startswith(b'parent ')]==[b'parent '+cert.PACKAGE_BASE.encode()]
    assert git('diff','--name-only',cert.PACKAGE_BASE,cert.PACKAGE_REVIEWER).decode().splitlines()==[path]
    packaged=git('show',cert.PACKAGE_REVIEWER+':'+path)
    assert packaged==_wrapped_catalogue() and sha256(packaged).hexdigest()==cert.PACKAGE_ENVELOPE_SHA
    assert json.loads(packaged)['catalogue']==json.loads(git('show',cert.REVIEWER+':'+path))
    assert cert.lane_predecessor(path,(ROOT/path).read_bytes())==git('show',cert.PACKAGE_BASE+':'+path)==git('show',cert.REVIEWER+':'+path)
    assert att.ON_DEMAND_REVIEWER==inventory.REVIEWER==cert.LANE_REVIEWER
    for p,h in cert.PACKAGE_BASE_PIN_HASHES.items():
        prior=git('show',cert.PACKAGE_BASE+':'+p)
        assert sha256(prior).hexdigest()==h
        assert cert.performance_predecessor(p,(ROOT/p).read_bytes())==prior.replace(cert.REVIEWER.encode(),cert.PACKAGE_REVIEWER.encode())
    for p in ('tools/research/groe_factory_reviewer.py','.github/workflows/groe-li7-review.yml'):
        assert cert.lane_predecessor(p,(ROOT/p).read_bytes())==git('show',cert.PACKAGE_BASE+':'+p)==git('show',cert.PACKAGE_REVIEWER+':'+p)


@pytest.mark.parametrize('mode,event',[('on_demand','issue_comment'),('scheduled','schedule')])
def test_packaged_bootstrap_reaches_managed_handshake_not_legacy_fallback(tmp_path,monkeypatch,mode,event):
    import json
    from tools.research import groe_factory_reviewer as reviewer, groe_factory_research_feed as feed
    from cios.applications.flora import integration_attestation as att
    package=tmp_path/'groe_public_review_catalogue.json';package.write_bytes(_wrapped_catalogue())
    assert sha256(package.read_bytes()).hexdigest()==cert.PACKAGE_ENVELOPE_SHA
    config=json.loads(package.read_bytes())['catalogue']; pin={'commit':cert.REVIEWER,'sha256':cert.PERFORMANCE_PINS['tools/research/groe_public_review_catalogue.json']}
    calls=[]
    monkeypatch.setattr(reviewer,'PUBLIC_CONFIG',package)
    for k,v in {'LI8_MODE':mode,'LI8_OPERATOR_CATALOGUE':'','GITHUB_REPOSITORY_ID':att.REPO_ID,
                'GITHUB_REF':'refs/heads/main','GITHUB_EVENT_NAME':event,'GITHUB_RUN_NUMBER':'1',
                'LI8_LIVING_FEED':'true'}.items():monkeypatch.setenv(k,v)
    monkeypatch.setattr(reviewer,'managed_event',lambda:event)
    def signed(): calls.append('signed_configuration');return 'proposal',config,pin
    monkeypatch.setattr(reviewer,'managed_schedule_configuration',signed)
    monkeypatch.setattr(feed,'fetch_head',lambda:'actual-test-checkpoint')
    monkeypatch.setattr(feed,'inspect',lambda checkpoint:None)
    monkeypatch.setattr(feed,'route',lambda *_:({},None))
    monkeypatch.setattr(reviewer.factory,'load_cycle_checkpoint',lambda *_:([],[]))
    def submit(packet):
        assert packet['review'][att.CATALOGUE_BINDING]==pin;calls.append('pinned_submit');return None
    monkeypatch.setattr(reviewer,'submit',submit)
    def run(groups,rows,chosen,**kwargs):
        assert calls==['signed_configuration'] and chosen==config and kwargs['mode']=='proposal'
        assert kwargs['rotation']==0;kwargs['submit_reviewed']({'review':{}})
        return {'outcomes':{'awaiting_owner_activation':1}}
    monkeypatch.setattr(reviewer,'run',run)
    reviewer.main();assert calls==['signed_configuration','pinned_submit']


def test_packaged_on_demand_denial_still_cannot_deliver(tmp_path,monkeypatch,capsys):
    from tools.research import groe_factory_reviewer as reviewer
    from cios.applications.flora import integration_attestation as att
    package=tmp_path/'groe_public_review_catalogue.json';package.write_bytes(_wrapped_catalogue())
    monkeypatch.setattr(reviewer,'PUBLIC_CONFIG',package)
    for k,v in {'LI8_MODE':'on_demand','LI8_OPERATOR_CATALOGUE':'','GITHUB_REPOSITORY_ID':att.REPO_ID,
                'GITHUB_REF':'refs/heads/main','GITHUB_EVENT_NAME':'issue_comment'}.items():monkeypatch.setenv(k,v)
    monkeypatch.setattr(reviewer,'managed_event',lambda:'issue_comment')
    monkeypatch.setattr(reviewer,'managed_schedule_configuration',lambda:('dry',None,None))
    monkeypatch.setattr(reviewer,'submit',lambda *_:pytest.fail('denied on-demand attempted a submit'))
    reviewer.main();assert 'managed_configuration_unavailable' in capsys.readouterr().out


def test_exact_performance_reviewer_pin_rotation_and_historical_reconstruction():
    import json
    path='tools/research/groe_public_review_catalogue.json'
    assert git('rev-parse',cert.PERFORMANCE_BASE+'^{tree}').decode().strip()==cert.PERFORMANCE_BASE_TREE
    assert git('rev-parse',cert.PERFORMANCE_REVIEWER+'^{tree}').decode().strip()==cert.PERFORMANCE_TREE
    headers=git('cat-file','-p',cert.PERFORMANCE_REVIEWER).split(b'\n\n',1)[0].splitlines()
    assert [p for p in headers if p.startswith(b'parent ')]==[b'parent '+cert.PERFORMANCE_BASE.encode()]
    assert set(git('diff','--name-only',cert.PERFORMANCE_BASE,cert.PERFORMANCE_REVIEWER).decode().splitlines())==set(cert.PERFORMANCE_RUNTIME_PATHS)|{path}
    assert git('show',cert.PERFORMANCE_REVIEWER+':'+path)==_wrapped_catalogue()
    assert cert.lane_predecessor(path,(ROOT/path).read_bytes())==git('show',cert.PERFORMANCE_BASE+':'+path)
    for p,h in cert.PERFORMANCE_PREVIOUS_HASHES.items():
        raw=cert.lane_predecessor(p,(ROOT/p).read_bytes())
        old=cert.performance_predecessor(p,raw)
        assert sha256(old).hexdigest()==h and old==git('show',cert.PERFORMANCE_BASE+':'+p)
        if p in cert.PERFORMANCE_RUNTIME_PATHS:
            assert raw==git('show',cert.PERFORMANCE_REVIEWER+':'+p)
        else:
            assert raw==old.replace(cert.PACKAGE_REVIEWER.encode(),cert.PERFORMANCE_REVIEWER.encode())
    li8.assert_exact_successor(ROOT)


@pytest.mark.parametrize('path', tuple(p for p in cert.PERFORMANCE_CHANGES if p in cert.CERTIFICATION_PINS))
def test_mixed_performance_predecessor_fails(exact,path):
    p=exact/path;p.write_bytes(cert.performance_predecessor(path,p.read_bytes()))
    with pytest.raises(AssertionError):li8.assert_exact_successor(exact)


def test_exact_independent_lane_reviewer_and_bare_catalogue():
    import json
    from cios.applications.flora import integration_attestation as att
    path='tools/research/groe_public_review_catalogue.json'
    assert git('rev-parse',cert.LANE_BARE+'^{tree}').decode().strip()==cert.LANE_BARE_TREE
    assert git('rev-parse',cert.LANE_REVIEWER+'^{tree}').decode().strip()==cert.LANE_REVIEWER_TREE
    for head,parent in ((cert.LANE_BARE,cert.LANE_BASE),(cert.LANE_REVIEWER,cert.LANE_BARE)):
        headers=git('cat-file','-p',head).split(b'\n\n',1)[0].splitlines()
        assert [p for p in headers if p.startswith(b'parent ')]==[b'parent '+parent.encode()]
    assert git('diff','--name-only',cert.LANE_BARE,cert.LANE_REVIEWER).decode().splitlines()==[path]
    expect=set(cert.LANE_CHANGES)-{'.github/workflows/groe-li7-dispatch.yml','cios/applications/flora/integration_inventory_receipt.py'}
    assert set(git('diff','--name-only',cert.LANE_BASE,cert.LANE_BARE).decode().splitlines())==expect
    bare=git('show',cert.LANE_BARE+':'+path)
    wrapped=git('show',cert.LANE_REVIEWER+':'+path)
    assert (ROOT/path).read_bytes()==bare and json.loads(wrapped)['catalogue']==json.loads(bare)
    assert sha256(wrapped).hexdigest()==cert.LANE_ENVELOPE_SHA
    assert att.ON_DEMAND_REVIEWER==cert.LANE_REVIEWER
    for p,h in cert.LANE_PREVIOUS_HASHES.items():
        raw=(ROOT/p).read_bytes()
        assert sha256(raw).hexdigest()==cert.LANE_CHANGES[p]
        assert cert.lane_predecessor(p,raw)==git('show',cert.LANE_BASE+':'+p)
        assert sha256(cert.lane_predecessor(p,raw)).hexdigest()==h
    for p in expect-{path,'cios/applications/flora/integration_attestation.py'}:
        assert (ROOT/p).read_bytes()==git('show',cert.LANE_BARE+':'+p)
    assert (ROOT/'cios/applications/flora/integration_attestation.py').read_bytes()==git('show',cert.LANE_BARE+':cios/applications/flora/integration_attestation.py').replace(cert.PERFORMANCE_REVIEWER.encode(),cert.LANE_REVIEWER.encode())
    li8.assert_exact_successor(ROOT)

@pytest.mark.parametrize('path',tuple(cert.LANE_PREVIOUS_HASHES))
def test_independent_lane_predecessor_cannot_be_mixed(exact,path):
    p=exact/path;p.write_bytes(cert.lane_predecessor(path,p.read_bytes()))
    with pytest.raises(AssertionError):li8.assert_exact_successor(exact)
