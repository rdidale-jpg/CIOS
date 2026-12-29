"""Pinned incremental intake and real scoped preflight, isolated data only."""
from collections import Counter
from copy import deepcopy
from hashlib import sha256
import json

import pytest

from tools.research.groe_li3_review import (
    CHECKPOINT, EXTRA, PRIOR, PRIOR_SHA, ROOT, crosswalk, ingest, read_pin,
)
from tools.research.groe_li2_review import LANES, ROTATION
from tools.research.groe_li1_calibration import load_calibration, records_for
from cios.applications.flora.memory.integration_review import review_batch
from cios.applications.flora.memory.models import Observation
from cios.applications.flora.memory.repository import EvidenceRepository, EnterpriseModelRepository, ObservationRepository
from cios.applications.flora.memory.service import ObservationMemoryService
from cios.applications.flora.research_intelligence.source_lifecycle import lifecycle_path
from cios.applications.flora.storage import atomic_write_json
from cios.applications.flora.security_store import COOKIE
from tests.flora_security_fixtures import existing_resource_acl
from tests.test_flora_auth2_655 import provider, bind, login
from tests.test_flora_security_repair_01b import authority

SNAPSHOT = ROOT/'docs/flora-runtime/groe-li3/intake.json'
SNAPSHOT_SHA = '7605d95e50e15a9951566f96e5b22f171ca157f7455b9fdf90ca16f73ee16042'


def test_li3_frozen_intake():
    assert sha256(SNAPSHOT.read_bytes()).hexdigest() == SNAPSHOT_SHA
    assert sha256(PRIOR.read_bytes()).hexdigest() == PRIOR_SHA
    data=json.loads(SNAPSHOT.read_bytes())
    previous=json.loads(PRIOR.read_bytes())['queue']
    assert data['checkpoint']==CHECKPOINT
    assert data['authority']=='review_only_no_admission_or_certification'
    assert data['prior_sha256']==PRIOR_SHA
    assert data['verified_overlap']==data['retained_groups']==len(previous)==356
    assert [r['run'] for r in data['inputs']]==[28,29]
    assert [(r['delta_blob'],r['matrix_blob']) for r in data['inputs']]==[(x[-2],x[-1]) for x in EXTRA]
    added=data['added_groups']; all_groups=previous+added
    assert len(added)==100 and not data['replayed_incoming_ids']
    assert len({r['group_id'] for r in all_groups})==len(all_groups)==456
    counts=data['counts']
    assert counts['lanes']==Counter(r['lane'] for r in all_groups)
    assert counts['industries']==Counter(r['industry'] for r in all_groups)
    by_id={r['group_id']:r for r in all_groups}
    assert set(data['review_order'])==set(by_id) and len(data['review_order'])==456
    order=[by_id[gid] for gid in data['review_order']]
    assert [LANES.index(r['lane']) for r in order]==sorted(LANES.index(r['lane']) for r in order)
    links=data['group_requirement_links']
    material=set(data['material_linked_ids'])
    assert set(links)<=set(by_id) and material<=set(links)
    assert len(links)==counts['linked_groups']==193
    assert len(material)==counts['material_linked_groups']==137
    for gid,refs in links.items():
        assert len(refs)==len(set(refs)) and refs
        strand=by_id[gid]['strand']
        # References are research worklist IDs, not certificate IDs.
        assert all(r.startswith(f'{gid.split("-")[0]}-{strand}-') or
                   (strand=='DEFRA' and r.startswith('R28-DEF-')) for r in refs)
    for lane in LANES:
        rows=[r for r in order if r['lane']==lane]
        assert [r['industry'] for r in rows[:len({r['industry'] for r in rows})]] == [
            d for d in ROTATION if d in {r['industry'] for r in rows}]
        if lane in {'reference_twin_review','enterprise_review'}:
            for d in ROTATION:
                bucket=[r['group_id'] not in material for r in rows if r['industry']==d]
                assert bucket==sorted(bucket)
    assert all(set(r)=={'group_id','industry','strand','lane','research_disposition','pointer','row_sha256'} for r in added)


def test_li3_replay_and_crosswalk_fail_closed(monkeypatch):
    row={'group_id':'X','row_sha256':'a'*64}
    assert ingest([row],[deepcopy(row)])==([],['X'])
    assert ingest([row],[])==([],[])  # omission cannot delete earlier groups
    with pytest.raises(ValueError,match='Conflicting'):
        ingest([row],[dict(row,row_sha256='b'*64)])
    with pytest.raises(ValueError,match='Duplicate'):
        ingest([row,row],[])
    matrix={'requirements_crosswalk':{'S':{'native_source_worklist':[{'requirement_id':'Q','schedule_tier':'M'}]}},
            'enterprise_before_after_fields':{'S':[{'claim_refs':['X'],'requirement_refs':['Q']}]*7}}
    assert crosswalk(matrix,{'X':'S'},('S',))=={'X':[{'id':'Q','tier':'M'}]}
    with pytest.raises(ValueError,match='strand'):
        crosswalk(matrix,{'X':'other'},('S',))
    with pytest.raises(ValueError,match='Unknown'):
        crosswalk(matrix | {'enterprise_before_after_fields':{'S':[{'claim_refs':['X'],'requirement_refs':['unknown']}]*7}},
                  {'X':'S'},('S',))
    monkeypatch.setattr('tools.research.groe_li3_review.subprocess.check_output',lambda *a,**k:b'{}')
    with pytest.raises(ValueError,match='Pinned research changed'):
        read_pin('anything','a'*40)


@pytest.mark.real_security_boundary
@pytest.mark.parametrize('atom_index',[0,2],ids=['Lloyds','easyJet'])
def test_li3_real_owner_preflight(authority,provider,atom_index,monkeypatch):
    # Real isolated security session and ACL, actual LI1 pinned calibration
    # claims, fixture-only source lifecycle and canonical model.
    store=authority[0];bind(store);token,csrf=login(store)
    headers={'Cookie':COOKIE+'='+token}
    owner='synthetic-enterprise'; workspace='synthetic-workspace'
    pack=load_calibration(); atom=pack['atoms'][atom_index]
    ev,obs=[r['payload'] for r in records_for(pack,atom,owner)]
    def item(cid,claim): return {'candidate_id':cid,'claim':claim}
    def review(items,h=headers): return review_batch(owner,items,h,checkpoint=CHECKPOINT)
    with pytest.raises(PermissionError):
        review([item('exact',ev)])
    existing_resource_acl(enterprise_id=owner,workspace_id=workspace,principal_id='synthetic-human')
    assert review([item('exact',ev)])['counts']=={'hold_missing_scoped_inventory':1}
    src=atom['source']; additional='https://source.example.invalid/review.pdf'
    def lifecycle(state='current',extra=True):
        rows=[{'url':src['url'],'sha256':src['sha256'],'lifecycle':state}]
        if extra: rows.append({'url':additional,'sha256':'b'*64,'lifecycle':'current'})
        atomic_write_json(lifecycle_path(),{'schema_version':'1.0','revisions':rows})
    lifecycle()
    canonical=ev|{'status':'accepted','governed_source_scope':{'enterprise_id':owner,'workspace_id':workspace}}
    EvidenceRepository().save(canonical)
    ObservationMemoryService().apply_observation(ObservationRepository().save(Observation(**{k:v for k,v in obs.items() if k not in ('scope','effective_period')})))
    # Distinct typed dimensions do not become conflicts or new admissions.
    cases=[item('exact',ev),item('same_input',ev),item('same_input',ev),
           item('conflict',ev|{'normalised_amount':'1'}),
           item('basis',ev|{'accounting_basis':'distinct basis'}),
           item('scope',ev|{'enterprise_scope':'distinct scope'}),
           item('period',ev|{'period':'2023-01-01/2023-12-31'}),
           item('state',ev|{'state':'forecast'}),item('currency',ev|{'currency':'USD'}),
           item('corroboration',ev|{'source_url':additional,'dot_lineage':ev['dot_lineage']|{'source_url':additional,'source_revision':'b'*64}}),
           item('missing',ev|{'dot_lineage':ev['dot_lineage']|{'source_revision':'c'*64}}),
           item('malformed',ev|{'dot_lineage':'invalid'}),
           item('other_owner',ev|{'enterprise_id':'different'}),
           item('inactive',ev|{'status':'withdrawn'}),
           item('contradiction',ev|{'contradiction_state':'open'})]
    paths=[EnterpriseModelRepository().path_for(owner),ObservationRepository().path,
           EvidenceRepository().path,lifecycle_path()]
    before=[p.read_bytes() for p in paths]
    receipt=review(cases)
    assert receipt==review(cases)
    assert receipt['duplicate_inputs']==1
    assert receipt['repeated_typed_source_candidates']==1
    assert receipt['results'][1]['same_typed_source_candidate_as']=='exact'
    assert receipt['counts']=={'exact_claim_and_source_candidate':2,'conflicting_value_review':1,
        'no_scoped_match_in_supplied_inventory':5,'corroborating_claim_candidate':1,
        'hold_candidate_source_revision':2,'hold_untyped_or_unbound':2,'hold_explicit_contradiction':1}
    assert not any(receipt[k] for k in ('complete_inventory','source_approval','identity_approval',
                                       'canonical_mutation_allowed','certification_decision'))
    assert str(ev['normalised_amount']) not in json.dumps(receipt)
    assert src['url'] not in json.dumps(receipt)
    with pytest.raises(ValueError,match='Conflicting duplicate'):
        review([item('same',ev),item('same',ev|{'normalised_amount':'1'})])
    for denied in ({},{'X-Flora-User':'synthetic-human','X-Flora-Roles':'cios_owner'}):
        with pytest.raises(PermissionError):
            review(cases,denied)
    assert before==[p.read_bytes() for p in paths]
    from cios.applications.flora.memory import integration_review as service
    # Source change during the advisory comparison invalidates its outcome.
    original=service.current_revisions
    revisions=iter([original(),set()])
    with monkeypatch.context() as patch:
        patch.setattr(service,'current_revisions',lambda:next(revisions))
        assert review([item('exact',ev)])['counts']=={'hold_source_state_changed':1}
    assert review([item('dependency',ev|{'document_revisions':[{'url':additional,'sha256':'c'*64}]})])['counts']=={'hold_candidate_source_revision':1}
    atomic_write_json(lifecycle_path(),{'schema_version':'1.0','revisions':[
        {'url':src['url'],'sha256':src['sha256'],'lifecycle':'current'},
        {'url':src['url'],'sha256':'f'*64,'lifecycle':'current'}]})
    assert review([item('ambiguous',ev)])['counts']=={'hold_candidate_source_revision':1}
    lifecycle('withdrawn')
    assert review([item('exact',ev)])['counts']=={'hold_candidate_source_revision':1}
    assert before[:3]==[p.read_bytes() for p in paths[:3]]
    store.logout(token,csrf)
    with pytest.raises(PermissionError):
        review(cases)
