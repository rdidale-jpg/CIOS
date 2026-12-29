"""TPC-001 sandbox proof. Never an application/import scheduler or Source writer.

Requires exact Dot Run 12 files and accepted main checkout. Local fixture authority
ONLY exercises the existing domain services. No production authority or source
eligibility is claimed. Always uses a fresh TemporaryDirectory for all writes.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
import tempfile
import subprocess
import zipfile
from pathlib import Path
from unittest.mock import patch
from decimal import Decimal
from dataclasses import replace

DOT_SHA = 'd4746d1d09a5a1962182a0efb722261c46e06e1b'
MAIN_SHA = '00fc830375dddd464a96946c6c344573afe9323d'
RUN7 = '2026-12-27-run-07-banking-depth-observations.json'
RUN8 = '2026-12-28-run-08-aviation-depth-observations.json'
INPUT_BLOBS = {RUN7: 'a624c0fb0f06758f8c20653bac7e7370dfbe160d',
               RUN8: 'f48282455b45784d8345114e23758bf726875b40'}
CONFIG = (
    # These are proposed scope/identity bindings for isolated calibration ONLY.
    # The group label, route slug and legal entity are not interchangeable.
    ('NatWest Group plc', 'natwest-group-plc', '/mundara/uk/banking/natwest',
     RUN7, 'DOT07-NWG-01', 'operating_profit', 'operating profit',
     'NatWest Group consolidated management reporting', 'reported operating profit',
     [('2026-09-30','2026-01-01','6543'), ('2025-09-30','2025-01-01','5768')]),
    ('British Airways (IAG operating company)', 'british-airways-iag-operating-company',
     '/mundara/uk/aviation/british-airways', RUN8, 'DOT08-BA03',
     'operating_profit_pre_exceptional', 'operating profit',
     'British Airways operating-company reporting within IAG, not statutory BA plc',
     'before exceptional items',
     [('2026-09-30','2026-01-01','1493'), ('2025-09-30','2025-01-01','1637')]),
    ('NATS Holdings Limited consolidated group', 'nats-holdings-limited',
     '/mundara/uk/aviation/nats', RUN8, 'DOT08-NA04',
     'revenue', 'revenue',
     'NATS Holdings consolidated group after intercompany elimination',
     'reported consolidated revenue',
     [('2026-03-31','2025-04-01','1076.4'), ('2025-03-31','2024-04-01','1071.6')]),
)

def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(',', ':'), ensure_ascii=False)

def sha(value):
    return hashlib.sha256(value.encode() if isinstance(value,str) else value).hexdigest()

def blob(path):
    b=path.read_bytes()
    return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()

def source_index(dot):
    result={}
    for f,want in INPUT_BLOBS.items():
        p=dot/f
        if blob(p)!=want: raise ValueError('Frozen input blob mismatch: '+f)
        data=json.loads(p.read_text())
        for r in data.get('records',data.get('observations',[])):
            result[r['id']]=r
    return result

def records_for(config, raw):
    from cios.applications.flora.memory.models import stable_observation_fingerprint, stable_observation_id
    label, owner, route, filename, rid, key, metric, scope, basis, periods=config
    assert len(raw['source_refs'])==1 and raw['id']==rid
    source=raw['source_refs'][0]
    if raw.get('novelty') not in {'new_element','new_candidate'}:
        raise ValueError('Only explicitly selected non-held candidate groups supported')
    if rid=='DOT07-NWG-01':
        m=next(m for m in raw['measurements']['measures'] if m['measure']=='operating profit')
        i=raw['measurements']['series_order'].index('Group total')
        assert [str(m[x][i]) for x in ('current','prior')]==[p[2] for p in periods]
    elif rid=='DOT08-BA03':
        assert '£1,493m from £1,637m' in raw['observation']
    elif rid=='DOT08-NA04':
        assert 'consolidated 1,076.4m' in raw['observation'] and '1,071.6' in raw['observation']
    records=[]
    atoms=[]
    for end,start,amount in periods:
        loc=source.get('locator') or raw['locator']
        attr=f'financial_performance.metrics.{key}.{start}_to_{end}.actual'
        qualifier=' excluding exceptional items' if key=='operating_profit_pre_exceptional' else ''
        text=f'{label} reported {metric} £{amount}m{qualifier} for the period ended {end}.'
        fp=stable_observation_fingerprint(owner,'financial_metric_reported',text,attr,end)
        oid=stable_observation_id(fp)
        identity=[owner,scope,basis,key,start,end,'GBP','million','actual']
        eid='EVID-TPC-'+sha(canonical([identity,source['original_url'],source['sha256'],loc,amount]))[:24].upper()
        # Actual source eligibility is deliberately NOT encoded as accepted.
        # Package validation accepts STRUCTURE only; a real reviewer must
        # defer until this exact claim, permitted use and identity are cleared.
        proof={'dot_checkpoint':DOT_SHA,'dot_file':filename,'dot_group_id':rid,
               'dot_group_sha256':sha(canonical(raw)),'source_revision':source['sha256'],
               'source_url':source['original_url'],'source_locator':loc,
               'publisher':source['publisher'],'published':source['document_date'],
               'retrieved_at':source['retrieved_at'],'limitations':raw['limitations'],
               'proposed_route':route,'scope':scope,'basis':basis,
               'period_start':start,'period_end':end,'measurement_state':'actual',
               'decision':'pending independent Source/Financial/identity review',
               'production_authority':False}
        ev={'evidence_id':eid,'enterprise_id':owner,'source_url':source['original_url'],
            'page_range':loc,'publication_date':source['document_date'][:10],
            'retrieval_date':source['retrieved_at'][:10],'supported_claim':text,
            'scope':scope,'enterprise_scope':scope,'accounting_basis':basis,
            'period':f'{start}/{end}','state':'actual','metric_identity':key,
            'display_value':f'£{amount}m','reported_amount':amount,'reported_scale':'million',
            'normalised_amount':str(Decimal(amount)*1000000),
            'dot_lineage':proof}
        obs={'observation_id':oid,'observation_fingerprint':fp,'enterprise_id':owner,
             'observation_type':'financial_metric_reported','atomic_statement':text,
             'observation_date':end,'collection_date':source['retrieved_at'][:10],
             'affected_attribute':attr,'supporting_evidence_ids':[eid],
             'scope':scope,'effective_period':f'{start}/{end}',
             'confidence':50, # fixture-only constructor value; not a published score
             'human_provenance':{'dot_lineage':proof,'scope':scope,'effective_period':f'{start}/{end}'}}
        records.extend([{'external_id':eid,'record_class':'evidence','truth_class':'evidence_backed','payload':ev},
                        {'external_id':oid,'record_class':'observation','truth_class':'observed','payload':obs}])
        atoms.append({'observation_id':oid,'evidence_id':eid,'proposed_attribute':attr,
                      'proposed_subject':owner,'amount_gbp_million':amount,'statement':text,
                      'lineage':proof})
    return records,atoms

def archive(owner, records, tag='1.0.0'):
    groups={rc:[r for r in records if r['record_class']==rc] for rc in ('evidence','observation')}
    files={f'records/{rc}.ndjson':('\n'.join(canonical(r) for r in rows)+'\n').encode() for rc,rows in groups.items() if rows}
    manifest={'package_id':'tpc001-'+owner,'package_version':tag,'enterprise_id':owner,'profile_version':'1.0',
              'files':[{'path':p,'sha256':sha(b),'required':True} for p,b in files.items()],
              'record_sets':[{'record_class':rc,'path':f'records/{rc}.ndjson','count':len(rows),'required':True}
                             for rc,rows in groups.items() if rows]}
    # Deterministic portable archive; no generated ZIP is committed to Git.
    out=io.BytesIO()
    with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED) as z:
        for p,b in [('blueprint_manifest.json',canonical(manifest).encode()),*files.items()]:
            z.writestr(zipfile.ZipInfo(p,date_time=(2026,12,28,0,0,0)),b)
    return out.getvalue()

def exercise(config, records, atoms, source_register):
    from cios.applications.flora import access,security
    from cios.applications.flora.storage import data_root, data_path
    from cios.applications.flora.blueprint_import import (BlueprintPackageRegistry,BlueprintPackageValidator,
        CandidateReviewService,ImportMappingService,DryRunPlanningService)
    from cios.applications.flora.blueprint_import.promotion import CanonicalPromotionService, BlueprintPromotionError
    from cios.applications.flora.memory.repository import EnterpriseModelRepository,ObservationRepository,EvidenceRepository
    from cios.applications.flora.memory.views import factual_digital_twin_workspace
    from tests.flora_security_fixtures import fixture_context
    owner=config[1]; data=archive(owner,records)
    hdr={'X-Flora-User':'tpc-fixture-reviewer','X-Flora-Enterprises':owner,
         'X-Flora-Roles':'package.review,candidate.promote'}
    wrong={**hdr,'X-Flora-Enterprises':'tpc-unrelated-enterprise'}
    reviewer=hdr['X-Flora-User']
    source_pairs={(r['url'],r['sha256']) for r in source_register['revisions'] if r['lifecycle']=='current'}
    source=atoms[0]['lineage']
    current=(source['source_url'],source['source_revision']) in source_pairs
    assert not current # frozen real input is NOT admitted in the bundled register
    out={'entity':config[0],'proposed_owner':owner,'public_route':config[2],
         'archive_sha256':sha(data),'current_bundled_source':current,
         'real_disposition':'hold: effective Source/claim/Financial/subject and workspace owner decisions absent',
         'fixture_only':True}
    with tempfile.TemporaryDirectory(prefix='cios-tpc001-') as temp, patch.dict(os.environ,{'FLORA_DATA_DIR':temp}), \
         patch.object(access,'verified_context',fixture_context),patch.object(security,'verified_context',fixture_context):
        root=Path(temp)
        if data_root().resolve()!=root.resolve() or not data_path("memory").resolve().is_relative_to(root.resolve()):
            raise RuntimeError("Refusing non-isolated storage")
        registry=BlueprintPackageRegistry(); validator=BlueprintPackageValidator()
        package=registry.receive(data,'tpc001-CANDIDATE-NOT-ADMITTED.zip',reviewer,owner)
        result=validator.validate_and_stage(package.package_ref,reviewer,hdr)
        if result.records_accepted_into_staging != 4: print([(c["original_source_id"],c["validation_findings"],c["payload"].get("atomic_statement")) for c in validator.staging_summary(package.import_run_id)["candidates"]])
        assert not result.errors and result.records_accepted_into_staging==4 and result.canonical_mutations==0, result.to_dict()
        candidates=validator.staging_summary(package.import_run_id)['candidates']
        review=CandidateReviewService(); plan_svc=DryRunPlanningService()
        assert not (root/'memory').exists()
        for c in candidates:
            review.record_decision(c['candidate_record_id'],'defer',reviewer,'Source and identity approvals not established',hdr)
        held=plan_svc.create_plan(package.import_run_id,reviewer,hdr)
        assert held.expected_canonical_mutation_count==0
        out['staged']=4; out['real_plan_mutations']=0
        # Positive fixture branch: exactly the same payloads, explicitly
        # simulated independent approvals, local service test provider only.
        # No Source registry is written or changed even in this test.
        for c in candidates:
            review.record_decision(c['candidate_record_id'],'approve',reviewer,'TEST ONLY conditional source and identity clearance',hdr)
            if c['candidate_object_class']=='evidence':
                ImportMappingService().record_mapping(c,'propose_create',reviewer,hdr,'Evidence',rationale='TEST ONLY exact scoped candidate')
        plan=plan_svc.create_plan(package.import_run_id,reviewer,hdr)
        assert plan.expected_canonical_mutation_count==4
        svc=CanonicalPromotionService()
        try: svc.approve_plan(package.import_run_id,plan.plan_id,reviewer,'test',wrong)
        except BlueprintPromotionError: out['wrong_scope_denied']=True
        else: raise AssertionError('Wrong scope accepted')
        approval=svc.approve_plan(package.import_run_id,plan.plan_id,reviewer,'TEST ONLY conditional approval',hdr)
        before=EnterpriseModelRepository().get(owner)
        assert not before.attributes
        # Force a mid-promotion exception through the real compensation path.
        with patch.object(svc,'_project_observation',side_effect=RuntimeError('TPC deliberate projection fault')):
            try: svc.execute_approved_plan(package.import_run_id,approval.approval_id,reviewer,hdr)
            except BlueprintPromotionError: pass
            else: raise AssertionError('Injected failure reported success')
        assert not EvidenceRepository().list() and not ObservationRepository().list() and not EnterpriseModelRepository().get(owner).attributes
        out['rollback_passed']=True
        result=svc.execute_approved_plan(package.import_run_id,approval.approval_id,reviewer,hdr)
        assert result.final_execution_status=='succeeded' and result.actual_mutation_count==4
        assert result.model_projection_status=='complete',result.to_dict()
        model=EnterpriseModelRepository().get(owner)
        assert len(model.attributes)==2
        for atom in atoms:
            attr=model.attributes[atom['proposed_attribute']]
            assert attr.observation_ids==(atom['observation_id'],) and attr.evidence_ids==(atom['evidence_id'],)
            assert Decimal(attr.current_value)==Decimal(atom['amount_gbp_million'])*1000000
            ev=EvidenceRepository().get(atom['evidence_id'])
            assert ev['dot_lineage']['source_revision']==atom['lineage']['source_revision']
        model_path=EnterpriseModelRepository().path_for(owner); fp=sha(model_path.read_bytes())
        again=svc.execute_approved_plan(package.import_run_id,approval.approval_id,reviewer,hdr)
        assert again.final_execution_status=='repeat_no_change' and sha(model_path.read_bytes())==fp
        assert len(ObservationRepository().list())==2 and len(EvidenceRepository().list())==2
        html=factual_digital_twin_workspace(owner,title=config[0]+" — isolated fixture")
        assert all(a['proposed_attribute'] in html and a['evidence_id'] in html and a['observation_id'] in html for a in atoms)
        # A new exchange package with the same facts must not manufacture
        # canonical mutations. Explicit mappings use exact canonical IDs;
        # general semantic claim matching is not implemented by this test.
        pkg2=registry.receive(archive(owner,records,'1.0.1'),'tpc001-repeat-TEST.zip',reviewer,owner)
        r2=validator.validate_and_stage(pkg2.package_ref,reviewer,hdr)
        assert r2.records_accepted_into_staging==4
        for c in validator.staging_summary(pkg2.import_run_id)['candidates']:
            review.record_decision(c['candidate_record_id'],'approve',reviewer,'TEST ONLY verified unchanged release',hdr)
            if c['candidate_object_class']=='evidence':
                mapping=ImportMappingService().record_mapping(c,'map_existing',reviewer,hdr,'Evidence',c['original_source_id'],rationale='TEST ONLY exact existing Evidence')
                assert mapping.disposition=='map_existing'
            else:
                existing=ObservationRepository().get(c['original_source_id'])
                assert existing and existing.observation_fingerprint==c['payload']['observation_fingerprint']
                ImportMappingService().record_mapping(c,'duplicate',reviewer,hdr,'Observation',existing.observation_id,'TEST ONLY exact existing Observation')
        plan2=plan_svc.create_plan(pkg2.import_run_id,reviewer,hdr)
        assert plan2.expected_canonical_mutation_count==0,plan2.to_dict()
        a2=svc.approve_plan(pkg2.import_run_id,plan2.plan_id,reviewer,'TEST ONLY unchanged exchange',hdr)
        res2=svc.execute_approved_plan(pkg2.import_run_id,a2.approval_id,reviewer,hdr)
        assert res2.actual_mutation_count==0
        assert len(ObservationRepository().list())==2 and len(EvidenceRepository().list())==2 and sha(model_path.read_bytes())==fp
        out['new_package_exact_mapping_no_mutations']=True
        # Exercise lifecycle behavior in the model domain only, not a
        # new authorised import. All variants below are artificial test
        # events, never intended to represent source facts.
        first=atoms[0]; old=ObservationRepository().get(first['observation_id'])
        evidence=EvidenceRepository().get(first['evidence_id'])
        # Disclose remaining boundary: withdrawing Evidence alone does NOT
        # update the already persisted model value via the public Source gate.
        EvidenceRepository().save({**evidence,'lifecycle_state':'retired'})
        rejected=svc._project_observation(old.observation_id)
        assert rejected['status']=='not_projected'
        assert EnterpriseModelRepository().get(owner).attributes[old.affected_attribute].trust_state=='trusted'
        out['evidence_withdrawal_blocks_reprojection_but_existing_model_remains_trusted']=True
        EvidenceRepository().save(evidence)
        # Explicit observation retirement can be applied by the existing
        # owner; there is no automatic link from the Source lifecycle here.
        retired=ObservationRepository().update_lifecycle(old.observation_id,{'lifecycle_state':'retired','freshness':'retired'})
        retire_result=svc.memory.apply_observation(retired)
        assert retire_result.action=='retired'
        assert EnterpriseModelRepository().get(owner).attributes[old.affected_attribute].trust_state=='retired'
        out['explicit_observation_retirement_retains_history']=True
        # Separate fixture for same-period numeric contradiction/supersession:
        # use the other still-current observation. Alternative numbers below
        # are disposable artificial inputs, never candidate or retained facts.
        prior=ObservationRepository().get(atoms[1]['observation_id'])
        synthetic_text=prior.atomic_statement.replace('£'+atoms[1]['amount_gbp_million']+'m','£1m')
        other=replace(prior,atomic_statement=synthetic_text,observation_id=None,observation_fingerprint=None,
                      human_provenance={**prior.human_provenance,'synthetic_test_variant':True})
        other=ObservationRepository().save(other)
        conflict=svc.memory.apply_observation(other)
        assert conflict.contradiction and conflict.action=='contradiction_recorded',conflict
        a=EnterpriseModelRepository().get(owner).attributes[prior.affected_attribute]
        assert a.contradiction_state=='contradicted' and Decimal(a.current_value)==Decimal(atoms[1]['amount_gbp_million'])*1000000
        out['same_scope_same_period_numeric_conflict_preserved_original']=True
        # Explicit supersession of the alternative: retire its state and
        # supersede the original via an artificial corrected observation.
        ObservationRepository().update_lifecycle(other.observation_id,{'lifecycle_state':'retired','freshness':'retired'})
        corrected=replace(prior,atomic_statement=prior.atomic_statement.replace('£'+atoms[1]['amount_gbp_million']+'m','£2m'),
                          observation_id=None,observation_fingerprint=None,supersedes_observation_id=prior.observation_id,
                          human_provenance={**prior.human_provenance,'synthetic_test_variant':True})
        corrected=ObservationRepository().save(corrected)
        update=svc.memory.apply_observation(corrected)
        a=EnterpriseModelRepository().get(owner).attributes[prior.affected_attribute]
        assert not update.contradiction and Decimal(a.current_value)==Decimal(2000000) and a.prior_values
        assert ObservationRepository().get(prior.observation_id)
        out['explicit_supersession_preserved_prior_observation']=True
        out.update({'fixture_mutations':result.actual_mutation_count,'model_attributes_before':len(before.attributes),
                    'model_attributes_after':len(model.attributes),'model_projection':result.model_projection_status,
                    'same_approval_replay':again.final_execution_status,'model_bytes_unchanged':True,
                    'existing_factual_twin_workspace_rendered':True,'native_public_groe_rendered':False,
                    'projection_results':list(result.model_projection_results)})
        return out,html

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--dot',type=Path,required=True)
    p.add_argument('--main',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--exercise-fixture',action='store_true',required=True)
    args=p.parse_args()
    if args.output.exists(): raise SystemExit('Output exists; use a new path')
    if (args.main/'.git').exists():
        checkout=subprocess.check_output(['git','-C',str(args.main),'rev-parse','HEAD'],text=True).strip()
        if checkout!=MAIN_SHA: raise SystemExit('Expected exact accepted main '+MAIN_SHA)
    import sys
    sys.path.insert(0,str(args.main.resolve()))
    raw=source_index(args.dot); register_path=args.main/'cios/applications/flora/research_intelligence/mundara_public_revisions.json'
    assert blob(register_path)=='9461f04a000c4e00094a9b2179533cc58a01d74c'
    register=json.loads(register_path.read_text())
    receipts=[]; selected=[]; renders=[]
    for config in CONFIG:
        records,atoms=records_for(config,raw[config[4]])
        selected.extend(atoms)
        receipt,html=exercise(config,records,atoms,register); receipts.append(receipt); renders.append((config[1],html))
    args.output.mkdir()
    for name, obj in [('selected-candidates.json',selected),('fixture-receipt.json',{'main':MAIN_SHA,'dot':DOT_SHA,'scope':'isolated fixture only; no live canonical state read or written','authority':'tests.flora_security_fixtures.fixture_context; no production authentication or Source approval','results':receipts,'new_production_claims':0})]:
        (args.output/name).write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n')
    for owner,html in renders:
        (args.output/(owner+'.html')).write_text('<!doctype html><meta charset=utf-8><title>TPC-001 fixture only</title><h1>ISOLATED TEST ONLY — NOT ADMITTED OR PUBLIC GROE</h1>'+html)
    print(json.dumps(receipts,indent=2))
if __name__=='__main__': main()
