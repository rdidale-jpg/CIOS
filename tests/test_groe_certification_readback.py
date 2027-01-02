"""New Source family and readback boundaries; no production certificate fixture."""
from datetime import datetime, timezone
from copy import deepcopy
from hashlib import sha256
import json
import pytest
from cios.applications.flora import integration_attestation as att, integration_certification as cert
from cios.applications.flora import mundara_twin_certification as ux
from cios.applications.flora.research_intelligence import source_registration as reg
from tests.test_groe_standing_source_commission import valid
from tools.research import groe_factory_verify as verify

def v2():
    plan,trust=valid();p=plan['policy'];p['schema']='groe-standing-source-registration-v2'
    c=p['categories'][0]
    c.update(prefixes=['https://example.org/data/'],url_templates=['https://example.org/data/{asset}/annual-{fy}.pdf'],
             max_revisions=500,max_atoms_per_revision=1000)
    return p,c

def test_family_not_just_one_revision_and_not_arbitrary_host():
    p,c=v2()
    assert reg._policy({reg.POLICY:p},now=datetime.now(timezone.utc))==p
    for url in ('https://example.org/data/abcde/annual-2025-26.pdf','https://example.org/data/z9x87/annual-2026-27.pdf'):
        assert reg._category(p,url,'structured')==c
    for url in ('https://elsewhere.org/data/abcde/annual-2025-26.pdf',
                'https://example.org/data/abcde/other-2025-26.pdf',
                'https://example.org/data/abcde/annual-2025-26.pdf?token=1',
                'https://example.org/data/abcde/../annual-2025-26.pdf',
                'https://example.org/data/%61bcde/annual-2025-26.pdf'):
        with pytest.raises((ValueError,PermissionError)):reg._category(p,url,'structured')
    with pytest.raises(PermissionError):reg._category(p,'https://example.org/data/abcde/annual-2025-26.pdf','monetary')

@pytest.mark.parametrize('template',['https://{asset}.example.org/data/annual-{fy}.pdf','https://example.org/data/*',
    'https://example.org/data/{other}/annual-{fy}.pdf','https://example.org/data/{asset}/annual-{fy}.pdf?x=1'])
def test_no_wildcard_or_unbounded_template(template):
    p,c=v2();c['url_templates']=[template]
    with pytest.raises((PermissionError,ValueError)):reg._policy({reg.POLICY:p},now=datetime.now(timezone.utc))

def test_private_decision_is_not_public_permission(monkeypatch):
    p,c=v2();now=datetime.now(timezone.utc)
    monkeypatch.setattr(att,'configured',lambda:att.Trust(p['reviewer_sha'],'subject',att.digest(p)))
    u='https://example.org/data/abcde/annual-2025-26.pdf';h='a'*64
    row={'url':u,'sha256':h,'lifecycle':'current',reg.REGISTRATION:{'authority_revision':att.digest(p),
              'lanes':['structured'],'category_id':c['category_id']}}
    doc={reg.POLICY:p,'revisions':[row]}
    with pytest.raises(PermissionError):reg.public_decision(u,h,'structured',document=doc,now=now)
    c['public_projection']={'decision_reference':'independent-public-decision','terms_review_reference':'separate-terms',
                 'audience':'public','retained_form':'minimal_attributed_facts','exceptions':[]}
    row[reg.REGISTRATION]['authority_revision']=att.digest(p)
    from cios.applications.flora.research_intelligence import integration_source_authority as authority
    monkeypatch.setattr(authority,'owned_records',lambda *a:())
    assert reg.public_decision(u,h,'structured',document=doc,now=now)==c
    for bad in ('withdrawn','restricted','superseded'):
        row['lifecycle']=bad
        with pytest.raises(PermissionError):reg.public_decision(u,h,'structured',document=doc,now=now)
    row['lifecycle']='current'
    with pytest.raises(PermissionError):reg.public_decision(u,'b'*64,'structured',document=doc,now=now)

def test_missing_or_untrusted_acceptance_never_publishes(monkeypatch):
    monkeypatch.delenv(cert.ARM,raising=False);monkeypatch.delenv(cert.PIN,raising=False)
    path='/mundara/uk/aviation/easyjet'
    assert not cert.certified(path) and cert.projection(path)=='' and cert.aggregate()==[]
    raw=json.dumps({'schema':cert.SCHEMA,'certificate':True})
    monkeypatch.setenv(cert.ARM,raw);monkeypatch.setenv(cert.PIN,sha256(raw.encode()).hexdigest())
    assert not cert.certified(path) and cert.projection(path)=='' and cert.aggregate()==[]
    assert ux.directory_status(path)=='' and 'No certificates published yet' in ux.discovery()

def test_distinct_air_passenger_population_preserves_legacy_conflict_hold():
    from cios.applications.flora.memory import structured_facts as facts
    key=lambda predicate,scope:('fixture',scope,predicate,'reported; denominator: exact population','2024-01-01/2024-12-31','actual','percent')
    direct=key('direct_passenger_market_share','direct passengers metropolitan France')
    lowcost=key('low_cost_carrier_market_share','low cost traffic touching metropolitan France')
    generic=key('market_share','unspecified population')
    assert not facts.overlaps(direct,lowcost)
    assert facts.overlaps(direct,generic) and facts.overlaps(generic,lowcost)
    assert facts.overlaps(direct,direct) and facts.overlaps(lowcost,lowcost)
