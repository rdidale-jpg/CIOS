"""Complete public research groups, never a live grant or canonical identity."""
from collections import Counter
from decimal import Decimal, localcontext
import base64
from copy import deepcopy
import json
from pathlib import Path
from types import SimpleNamespace
import pytest

from tools.research import groe_li6_candidate_preparation as prep
from cios.applications.flora.blueprint_import import automatic_promotion as auto
from cios.applications.flora.blueprint_import.registry import BlueprintPackageRegistry
from cios.applications.flora.blueprint_import.validator import BlueprintPackageValidator
from cios.applications.flora.blueprint_import.candidates import CandidateStagingRepository
from tests.test_groe_li5_automatic_promotion import isolated, authority, provider, OWNER, WORKSPACE, ENTERPRISE

from tests.test_groe_li6_control import bundle, action, sign, raw
from tests.test_groe_li5_automatic_promotion import snapshot
from cios.applications.flora import integration_control as control
from cios.applications.flora.memory.repository import EnterpriseModelRepository
from cios.applications.flora.research_intelligence.source_lifecycle import lifecycle_path
from cios.applications.flora.storage import atomic_write_json

L=prep.DIR+'2026-12-29-run-20-banking-certification-'
E=prep.DIR+'2026-12-29-run-21-aviation-certification-'
L_GROUP='52cdad489045544921021dc9ef544adf22750b1f'
L_MANIFEST='64e235ba0bc1c3be27de06598d292439d022f48a'
E_GROUP='bfc4dc64e2665c84ee2ac7d14b4d585908c41fae'
E_MANIFEST='62dbc79ba5e074f5faa3b745fc05525e42b38143'
L_SHA='74d5e2f3642514893ec4b414d36faaa23c28ab791f4c59ed892aa57bf069743c'
E_SHA='cba90bc5c8b52e834f8bb5e10ff9ee5fe4c9360e0966b875aab73a31133d58b3'


def lloyds():
    return prep.load_group(prep.CHECKPOINT,L+'lbg-observations.json',L_GROUP,L+'source-manifest.json',L_MANIFEST,'D20-LBG-02',L_SHA)


def test_every_group_at_exact_checkpoint():
    for p,name,g,m,expect in [
        (L,'lbg',L_GROUP,L_MANIFEST,{'structurally_prepared_unsigned':3,'hold_complete_group':20}),
        (E,'ezj',E_GROUP,E_MANIFEST,{'hold_complete_group':17}),
    ]:
        raw,blob=prep.git_blob(prep.CHECKPOINT,p+name+'-observations.json')
        manifest,mb=prep.git_blob(prep.CHECKPOINT,p+'source-manifest.json')
        assert (blob,mb)==(g,m)
        assert Counter(prep.assess_group(row,json.loads(manifest))['status'] for row in json.loads(raw)['records'])==expect
    row,manifest=prep.load_group(prep.CHECKPOINT,E+'ezj-observations.json',E_GROUP,E+'source-manifest.json',E_MANIFEST,'D21-EZJ-02',E_SHA)
    assert 'mixed_revalidation_or_held_group' in prep.assess_group(row,manifest)['reasons']
    assert 'uncovered_group_source_dependency' in prep.assess_group(row,manifest)['reasons']


def test_exact_pins_and_full_group():
    with pytest.raises(ValueError,match='Complete group changed'):
        prep.load_group(prep.CHECKPOINT,L+'lbg-observations.json',L_GROUP,L+'source-manifest.json',L_MANIFEST,'D20-LBG-02','0'*64)
    row,man=lloyds()
    row=deepcopy(row);row['metrics'][0]['disposition']='retained'
    assert prep.assess_group(row,man)['status']=='hold_complete_group'


@pytest.mark.real_security_boundary
def test_actual_prepared_group_passes_existing_typed_packet_in_isolation(isolated):
    row,man=lloyds()
    a=prep.assess_group(row,man)
    axes={(x['scope'],x['metric'],x['basis'],'actual',x['currency']) for x in a['atoms']}
    args=dict(scope=dict(owner_id=OWNER,workspace_id=WORKSPACE,enterprise_id=ENTERPRISE),checkpoint=prep.CHECKPOINT,
              path=L+'lbg-observations.json',blob=L_GROUP,policy_id='synthetic-policy',allowed_axes=axes,review_confidence=92)
    result,raw=prep.build_unsigned(row,man,**args)
    assert result['authority']=='none' and result['metric_count']==9 and len(result['dependencies'])==2
    assert prep.build_unsigned(row,man,**args)==(result,raw)
    assert prep.build_unsigned(row,man,**(args|{'allowed_axes':set()}))[1] is None
    registry=BlueprintPackageRegistry()
    package=registry.receive(raw,'unsigned-fixture.zip',OWNER,WORKSPACE)
    validated=BlueprintPackageValidator().validate_and_stage(package.package_ref,OWNER,isolated[-1])
    assert not validated.errors and not validated.warnings and not validated.canonical_mutations,validated
    rows=CandidateStagingRepository().list_candidates(package.import_run_id)
    _,deps,claims,evidence,*_=auto._packet(package,rows,SimpleNamespace(enterprise_id=ENTERPRISE,workspace_id=WORKSPACE),axes,20)
    assert len(evidence)==9
    assert deps=={(x['url'],x['sha256']) for x in result['dependencies']}
    assert claims==set(result['claim_fingerprints'])


# The genuine research-derived group, not hand-constructed financial atoms.
# All keys, scope, lifecycle, policy and Source receipts are independent
# synthetic stand-ins, confined to the existing isolated security fixture.


@pytest.mark.real_security_boundary
@pytest.mark.parametrize("isolated", [(0,1)], indirect=True, ids=["Lloyds"])
def test_actual_complete_group_signed_native_admission_and_replay(isolated,bundle):
    packet,keys,policy=bundle
    row,man=lloyds()
    assessed=prep.assess_group(row,man)
    axes=sorted({(a['scope'],a['metric'],a['basis'],'actual',a['currency']) for a in assessed['atoms']})
    result,content=prep.build_unsigned(row,man,scope=dict(owner_id=OWNER,workspace_id=WORKSPACE,enterprise_id=ENTERPRISE),
        checkpoint=prep.CHECKPOINT,path=L+'lbg-observations.json',blob=L_GROUP,policy_id=policy,allowed_axes=axes,review_confidence=92)
    binding={k:result[k] for k in ('checkpoint','group_id','group_sha256','archive_sha256','scope','dependencies','claim_fingerprints')}
    old_pins=json.loads(lifecycle_path().read_text())
    pins={(p['url'],p['sha256']):p for p in old_pins['revisions']}
    pins.update({(d['url'],d['sha256']):d|{'lifecycle':'current'} for d in binding['dependencies']})
    atomic_write_json(lifecycle_path(),old_pins|{'revisions':list(pins.values())})
    packet['archive']=base64.b64encode(content).decode()
    review=packet['review']['payload']|binding|{k:result[k] for k in ('research_path','research_blob')}
    packet['review']=sign(review,keys['review'])
    for purpose in ('staging','canonical'):
        original=packet[purpose]['payload']
        decisions=[original['decisions'][0]|d for d in binding['dependencies']]
        packet[purpose]=sign(original|binding|{'decisions':decisions},keys['source'])
    offer=packet['offer']['payload']|dict(allowed_axes=[list(a) for a in axes],max_atoms=9,
        complete_group_sha256=result['group_sha256'],archive_sha256=result['archive_sha256'])
    packet['offer']=sign(offer,keys['review'])
    queue=packet['queue']['payload']|dict(groups=[dict(checkpoint=result['checkpoint'],group_id=result['group_id'],
        scope=result['scope'],policy_id=policy,priority=1)])
    packet['queue']=sign(queue,keys['review'])
    before=snapshot()
    assert control.submit(raw(packet))['status']=='awaiting_owner_activation'
    assert snapshot()==before
    action(isolated,bundle,'activate')
    assert snapshot()==before
    packet['offer']=None
    assert control.submit(raw(packet))=={'status':'promoted','promoted_groups':1,'canonical_mutations':18}
    model=EnterpriseModelRepository().get(ENTERPRISE)
    for a in assessed['atoms']:
        start,end=a['period'].split('/')
        attr=f"financial_performance.metrics.{a['metric']}.{start}_to_{end}.actual"
        with localcontext() as ctx:
            ctx.prec=220
            assert Decimal(model.attributes[attr].current_value)==Decimal(a["amount"])*1000000
    assert isolated[4]['affected_attribute'] in model.attributes
    after=snapshot()
    assert before!=after and before[-1]==after[-1]
    assert control.submit(raw(packet))['status']=='replayed'
    assert snapshot()==after


@pytest.mark.parametrize("value", ["NaN","Infinity","1e101","1e96","0."+"1"*101])
def test_amount_outside_projection_bounds_holds_complete_group(value):
    row,man=lloyds()
    row=deepcopy(row)
    row['metrics'][0]['value']=value
    assert prep.assess_group(row,man)['status']=='hold_complete_group'
