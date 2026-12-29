"""LI-1 offline calibration: actual pinned research, synthetic authority only.

Existing Blueprint, memory and Source services own semantics. This is a test
harness, not an importer, scheduler, grant, deployment or production adapter.
All writes take place in a fresh temporary folder; no private data is read.
"""
from __future__ import annotations

import hashlib
import json
import os
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from tools.research.tpc002_fixture import archive, canonical, sha

ROOT = Path(__file__).resolve().parents[2]
INPUT = ROOT / 'docs/flora-runtime/groe-li1/calibration-input.json'
# Exact, equivalent phrasing for this isolated fixture's typed metrics only.
# The original reported terminology, revision and locator remain in lineage.
# Do not transform arbitrary input or use this as a production admission rule.
_FIXTURE_LABELS = {
    ('profit_before_tax', 'statutory profit before tax'): 'statutory pre-tax profit',
    ('group_headline_pbt', 'headline profit before tax'): 'headline pre-tax profit',
    ('holidays_revenue_net', 'external holidays revenue'): 'external holidays revenue',
    ('group_underlying_nii', 'group underlying net interest income'): 'group underlying net interest income',
}


def git_blob(path):
    raw = path.read_bytes()
    return hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()


def load_calibration(path=INPUT):
    pack = json.loads(path.read_text())
    assert pack['schema_version'] == 'li1-calibration-review-v1'
    assert len(pack['atoms']) == 4
    lifecycle = ROOT / pack['source_register']['path']
    assert git_blob(lifecycle) == pack['source_register']['blob'], 'Changed lifecycle baseline; re-review'
    from cios.applications.flora.research_intelligence.source_lifecycle import parse_revisions
    states = parse_revisions(json.loads(lifecycle.read_text()))
    for atom in pack['atoms']:
        source = atom['source']
        status = states.get((source['url'], source['sha256']), 'not_listed')
        assert status == source['bundled_lifecycle']
        assert status == ('current' if atom['kind'] == 'retained_public_pointer' else 'not_listed')
        assert len(atom['dot_group_sha256']) == 64
    return pack


def records_for(pack, atom, owner):
    from cios.applications.flora.memory.models import stable_observation_fingerprint, stable_observation_id
    source = atom['source']; start, end = atom['start'], atom['end']; amount = atom['amount_gbp_million']
    attr = f"financial_performance.metrics.{atom['metric']}.{start}_to_{end}.actual"
    reported_label = atom['reported_label']
    try:
        fixture_label = _FIXTURE_LABELS[(atom['metric'], reported_label)]
    except KeyError as exc:
        raise ValueError('Unreviewed calibration metric or source label') from exc
    statement = f"{atom['subject']} reported {fixture_label} £{amount}m for the period ended {end}."
    oid_fp = stable_observation_fingerprint(owner, 'financial_metric_reported', statement, attr, end)
    oid = stable_observation_id(oid_fp)
    eid = 'EVID-LI1-' + sha(canonical([owner, atom['scope'], atom['basis'], attr, source['url'], source['sha256'], atom['locator'], amount]))[:24].upper()
    lineage = {'dot_checkpoint':pack['dot'], 'dot_file':atom['dot_file'], 'dot_group_id':atom['dot_group'],
               'dot_group_sha256':atom['dot_group_sha256'], 'source_url':source['url'], 'source_revision':source['sha256'],
               'source_locator':atom['locator'], 'source_reported_label':reported_label,
               'publisher':source['publisher'], 'published':source['published'],
               'retrieved_at':source['retrieved'], 'scope':atom['scope'], 'basis':atom['basis'],
               'period_start':start, 'period_end':end, 'measurement_state':'actual',
               'decision':'pending actual independent Source, identity and Financial review', 'production_authority':False,
               'limitations':'Synthetic calibration owner only; neither actual admission nor novel canonical claim.'}
    ev = {'evidence_id':eid,'enterprise_id':owner,'source_url':source['url'],'page_range':atom['locator'],
          'publication_date':source['published'],'retrieval_date':source['retrieved'][:10], 'supported_claim':statement,
          'scope':atom['scope'],'enterprise_scope':atom['scope'],'accounting_basis':atom['basis'],'period':f'{start}/{end}',
          'state':'actual','metric_identity':atom['metric'],'currency':'GBP','display_value':f'£{amount}m',
          'reported_amount':amount,'reported_scale':'million','normalised_amount':str(Decimal(amount)*1000000),
          'affected_attribute':attr,'dot_lineage':lineage}
    obs = {'observation_id':oid,'observation_fingerprint':oid_fp,'enterprise_id':owner,
           'observation_type':'financial_metric_reported','atomic_statement':statement,'observation_date':end,
           'collection_date':source['retrieved'][:10],'affected_attribute':attr,'supporting_evidence_ids':[eid],
           'scope':atom['scope'],'effective_period':f'{start}/{end}','confidence':50,
           'human_provenance':{'dot_lineage':lineage,'scope':atom['scope'],'effective_period':f'{start}/{end}'}}
    return [{'external_id':eid,'record_class':'evidence','truth_class':'evidence_backed','payload':ev},
            {'external_id':oid,'record_class':'observation','truth_class':'observed','payload':obs}]


def exercise_pair(pack, atoms, slug, *, typed_repair_probe=False):
    from cios.applications.flora import access, security
    from cios.applications.flora.blueprint_import import (BlueprintPackageRegistry, BlueprintPackageValidator,
        CandidateReviewService, ImportMappingService, DryRunPlanningService, CanonicalPromotionService, BlueprintPromotionError)
    from cios.applications.flora.memory.repository import EvidenceRepository, ObservationRepository, EnterpriseModelRepository
    from cios.applications.flora.memory.claim_reconciliation import compare
    from cios.applications.flora.memory.views import factual_digital_twin_workspace
    from cios.applications.flora.research_intelligence.source_lifecycle import lifecycle_path, current_support
    from cios.applications.flora.storage import data_root, atomic_write_json
    from tests.flora_security_fixtures import fixture_context
    retained, candidate = atoms
    owner='li1-fixture-'+slug; reviewer='li1-fixture-reviewer'
    headers={'X-Flora-User':reviewer,'X-Flora-Enterprises':owner,'X-Flora-Roles':'package.review,candidate.promote'}
    wrong={**headers,'X-Flora-Enterprises':'li1-unrelated-owner'}
    with TemporaryDirectory(prefix='groe-li1-') as temp, patch.dict(os.environ, {'FLORA_DATA_DIR':temp}), \
            patch.object(access,'verified_context',fixture_context), patch.object(security,'verified_context',fixture_context):
        assert data_root().resolve() == Path(temp).resolve()
        registry=BlueprintPackageRegistry(); validator=BlueprintPackageValidator()
        review=CandidateReviewService(); mappings=ImportMappingService(); planner=DryRunPlanningService()
        service=CanonicalPromotionService(); models=EnterpriseModelRepository()
        e_repo=EvidenceRepository(); o_repo=ObservationRepository()
        existing=records_for(pack,retained,owner); new=records_for(pack,candidate,owner)
        old_e, old_o = [r['payload'] for r in existing]; new_e,new_o=[r['payload'] for r in new]
        def lifecycle(new_state=None):
            rows=[{'url':retained['source']['url'],'sha256':retained['source']['sha256'],'lifecycle':'current'}]
            if new_state:
                rows.append({'url':candidate['source']['url'],'sha256':candidate['source']['sha256'],'lifecycle':new_state})
            atomic_write_json(lifecycle_path(),{'schema_version':'1.0','revisions':rows})
        def stage(rows,version):
            package=registry.receive(archive(owner,rows,version),'li1-fixture-candidate.zip',reviewer,owner)
            result=validator.validate_and_stage(package.package_ref,reviewer,headers)
            assert not result.errors and result.records_accepted_into_staging==2 and result.canonical_mutations==0, (result.to_dict(), [(c['original_source_id'],c['validation_findings']) for c in validator.staging_summary(package.import_run_id)['candidates']])
            return package,validator.staging_summary(package.import_run_id)['candidates']
        def plan(package, rows, decision, replay=False):
            for item in rows:
                review.record_decision(item['candidate_record_id'],decision,reviewer,'TEST ONLY conditional calibration',headers)
                if decision=='approve' and item['candidate_object_class']=='evidence':
                    mappings.record_mapping(item,'map_existing' if replay else 'propose_create',reviewer,headers,'Evidence',
                                            item['original_source_id'] if replay else None,rationale='TEST ONLY scoped mapping')
                elif decision=='approve' and replay:
                    obs=o_repo.get(item['original_source_id']); assert obs and obs.observation_fingerprint==item['payload']['observation_fingerprint']
                    mappings.record_mapping(item,'duplicate',reviewer,headers,'Observation',obs.observation_id,'TEST ONLY exact replay')
            return planner.create_plan(package.import_run_id,reviewer,headers)
        def execute(package,p):
            permit=service.approve_plan(package.import_run_id,p.plan_id,reviewer,'TEST ONLY fixture approval',headers)
            return permit,service.execute_approved_plan(package.import_run_id,permit.approval_id,reviewer,headers)
        def model_bytes(): return models.path_for(owner).read_bytes()
        def compare_row(row):
            return compare(row,enterprise_id=owner,effective_model=models.get_effective(owner),observations=o_repo.list(),evidence=e_repo.list())
        lifecycle(); assert current_support(old_e) and not current_support(new_e)
        base,base_rows=stage(existing,'1.0.0'); p=plan(base,base_rows,'approve'); assert p.expected_canonical_mutation_count==2
        _,result=execute(base,p); assert result.final_execution_status=='succeeded' and result.actual_mutation_count==2
        if typed_repair_probe:
            key=old_o['affected_attribute']
            original=models.get(owner)
            assert original.attributes[key].current_value==old_e['normalised_amount']
            # Reproduce the previous persisted representation in this isolated
            # fixture only, then use the existing model service to repair it.
            original.attributes[key].current_value=old_o['atomic_statement']
            models.save(original)
            assert models.get_effective(owner).attributes[key].trust_state=='support_unavailable'
            old_bytes=model_bytes()
            from cios.applications.flora.memory.service import ObservationMemoryService
            action=ObservationMemoryService().apply_observation(o_repo.get(old_o['observation_id']))
            assert action.action=='updated' and model_bytes()!=old_bytes
            corrected=models.get(owner).attributes[key]
            assert corrected.current_value==old_e['normalised_amount']
            assert corrected.prior_values[-1]['reason']=='typed_projection_representation_repair'
            stable=model_bytes()
            assert ObservationMemoryService().apply_observation(o_repo.get(old_o['observation_id'])).action=='unchanged'
            assert model_bytes()==stable
            assert models.get_effective(owner).attributes[key].trust_state=='trusted'
            assert compare_row(old_e)['disposition']=='exact_claim_and_source_candidate'
        assert len(models.get(owner).attributes)==1 and compare_row(old_e)['disposition']=='exact_claim_and_source_candidate', (models.get(owner).to_dict(),compare_row(old_e),result.to_dict())
        initial=model_bytes(); pending,pending_rows=stage(new,'1.0.1'); held=plan(pending,pending_rows,'defer')
        assert held.expected_canonical_mutation_count==0 and model_bytes()==initial and len(o_repo.list())==1
        # No actual decision made. Isolated conditional branch only.
        lifecycle('current'); ready=plan(pending,pending_rows,'approve'); assert ready.expected_canonical_mutation_count==2
        try: service.approve_plan(pending.import_run_id,ready.plan_id,reviewer,'TEST wrong scope',wrong)
        except BlueprintPromotionError: pass
        else: raise AssertionError('Wrong enterprise approved')
        permit=service.approve_plan(pending.import_run_id,ready.plan_id,reviewer,'TEST ONLY conditional fixture',headers)
        with patch.object(service,'_project_observation',side_effect=RuntimeError('LI1 deliberate fixture fault')):
            try: service.execute_approved_plan(pending.import_run_id,permit.approval_id,reviewer,headers)
            except BlueprintPromotionError: pass
            else: raise AssertionError('Injected fault reported success')
        assert model_bytes()==initial and len(e_repo.list())==1 and len(o_repo.list())==1
        result=service.execute_approved_plan(pending.import_run_id,permit.approval_id,reviewer,headers)
        assert result.final_execution_status=='succeeded' and result.actual_mutation_count==2 and result.model_projection_status=='complete',result.to_dict()
        model=models.get_effective(owner); assert len(model.attributes)==2
        for ev,obs in ((old_e,old_o),(new_e,new_o)):
            attr=model.attributes[obs['affected_attribute']]
            assert attr.observation_ids==(obs['observation_id'],) and attr.evidence_ids==(ev['evidence_id'],)
            assert Decimal(attr.current_value)==Decimal(ev['normalised_amount']) and attr.trust_state=='trusted'
            assert compare_row(ev)['disposition']=='exact_claim_and_source_candidate'
        changed={**new_e,'normalised_amount':'1'}
        assert compare_row(changed)['disposition']=='conflicting_value_review'
        assert compare_row({**new_e,'enterprise_scope':'unrelated perimeter'})['disposition']=='no_scoped_match_in_supplied_inventory'
        assert compare_row({**new_e,'enterprise_id':'other-owner'})['disposition']=='unresolved'
        stable=model_bytes(); replay=service.execute_approved_plan(pending.import_run_id,permit.approval_id,reviewer,headers)
        assert replay.final_execution_status=='repeat_no_change' and model_bytes()==stable
        repeated, repeated_rows=stage(new,'1.0.2'); plan_repeat=plan(repeated,repeated_rows,'approve',True)
        assert plan_repeat.expected_canonical_mutation_count==0
        _,again=execute(repeated,plan_repeat); assert again.actual_mutation_count==0 and model_bytes()==stable
        html=factual_digital_twin_workspace(owner,title=retained['subject']+' — ISOLATED LI1 TEST ONLY')
        assert all(obs['affected_attribute'] in html and obs['observation_id'] in html and ev['evidence_id'] in html
                   for ev,obs in ((old_e,old_o),(new_e,new_o)))
        lifecycle('withdrawn'); effective=models.get_effective(owner)
        assert effective.attributes[old_o['affected_attribute']].trust_state=='trusted'
        assert effective.attributes[new_o['affected_attribute']].trust_state=='support_unavailable'
        assert compare_row(new_e)['disposition']=='unresolved' and model_bytes()==stable
        assert service._project_observation(new_o['observation_id'])['status']=='not_projected'
        return {'subject':retained['subject'],'typed_projection_repair_tested':typed_repair_probe,'fixture':True,'retained_fixture_objects':2,'new_candidate_preclearance_mutations':0,
                'conditional_candidate_objects':2,'model_attributes_before':1,'model_attributes_after':2,
                'retained_exact_reuse':True,'wrong_scope_denied':True,'rollback_preserved_prior':True,
                'scope_and_conflict_held':True,'same_approval_replay':replay.final_execution_status,
                'new_package_replay_mutations':0,'workspace_lineage_rendered':True,
                'source_withdrawal_hides_current_support_preserves_retained_history':True,
                'actual_owner_scope_verified':False,'native_public_new_claim_verified':False,'production_mutations':0}


def run():
    pack=load_calibration(); results=[]
    for i,slug in ((0,'lloyds'),(2,'easyjet')):
        results.append(exercise_pair(pack,pack['atoms'][i:i+2],slug))
    repaired=exercise_pair(pack,[pack['additional_held_probe'],pack['atoms'][1]],'lloyds-nii',typed_repair_probe=True)
    return {'typed_projection_repair_probe':repaired,'base':pack['main'],'dot_checkpoint':pack['dot'],'authority':'isolated existing service test fixture only',
            'results':results,'live_integration_proven':False,'activation_ready':False,'new_source_admissions':0,'new_public_claims':0}

if __name__=='__main__':
    print(json.dumps(run(),indent=2,sort_keys=True))
