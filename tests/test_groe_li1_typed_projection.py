"""Structured financial projection uses accepted Evidence, not prose."""
import json
import os
from dataclasses import replace
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from cios.applications.flora.memory.financial_projection import typed_dot_projection
from cios.applications.flora.memory.models import Observation
from cios.applications.flora.memory.repository import EvidenceRepository, EnterpriseModelRepository, ObservationRepository
from cios.applications.flora.memory.service import ObservationMemoryService
from cios.applications.flora.research_intelligence.source_lifecycle import lifecycle_path
from cios.applications.flora.storage import atomic_write_json
from tools.research.groe_li1_calibration import INPUT, records_for


class TypedFinancialProjectionTests(unittest.TestCase):
    def setUp(self):
        self.tmp=TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        env=patch.dict(os.environ, {'FLORA_DATA_DIR':self.tmp.name}); env.start(); self.addCleanup(env.stop)
        pack=json.loads(INPUT.read_text())
        atom=pack['additional_held_probe']
        e,o=records_for(pack,atom,'li1-test-owner')
        self.ev=e['payload']
        self.obs=Observation(**{k:v for k,v in o['payload'].items() if k not in {'scope','effective_period'}})
        self.state('current')

    def state(self, status):
        atomic_write_json(lifecycle_path(),{'schema_version':'1.0','revisions':[
            {'url':self.ev['source_url'],'sha256':self.ev['dot_lineage']['source_revision'],'lifecycle':status}]})

    def test_numeric_is_reloaded_current_and_readable(self):
        EvidenceRepository().save(self.ev); stored=ObservationRepository().save(self.obs)
        proc=ObservationMemoryService()
        proc.apply_observation(ObservationRepository().get(stored.observation_id))
        key=stored.affected_attribute
        repo=EnterpriseModelRepository()
        self.assertEqual(repo.get(stored.enterprise_id).attributes[key].current_value,'11084000000')
        self.assertEqual(repo.get_effective(stored.enterprise_id).attributes[key].trust_state,'trusted')
        self.assertEqual(typed_dot_projection(stored,[self.ev]).display,'£11084m')
        before=repo.path_for(stored.enterprise_id).read_bytes()
        self.state('withdrawn')
        self.assertEqual(repo.get_effective(stored.enterprise_id).attributes[key].trust_state,'support_unavailable')
        self.assertEqual(repo.path_for(stored.enterprise_id).read_bytes(),before)
        with self.assertRaises(ValueError): proc.apply_observation(stored)
        self.assertEqual(repo.path_for(stored.enterprise_id).read_bytes(),before)

    def test_typed_axes_and_amount_are_conjunctive(self):
        for change in ({'normalised_amount':'1'}, {'normalised_amount':'NaN'},
                       {'normalised_amount':'1E1000'}, {'reported_amount':'1'},
                       {'enterprise_id':'wrong'}, {'accounting_basis':'wrong'},
                       {'enterprise_scope':'wrong'}, {'period':'2025-01-01/2025-09-30'},
                       {'metric_identity':'different'}, {'currency':'JPY'},
                       {'affected_attribute':'wrong'}, {'state':'forecast'},
                       {'supported_claim':'Unrelated text'}, {'dot_lineage':{}}, {'dot_lineage':'malformed'},
                       {'reported_scale':'unknown'}, {'display_value':'£1m'}, {'source_url':'https://unrelated.invalid/'}):
            with self.subTest(change=change):
                with self.assertRaises(ValueError):
                    typed_dot_projection(self.obs,[{**self.ev,**change}])
        for rows in ([], [self.ev,self.ev]):
            with self.assertRaises(ValueError):
                typed_dot_projection(self.obs,rows)
        with self.assertRaises(ValueError):
            typed_dot_projection(replace(self.obs,affected_attribute='financial_performance.metrics.bad'),[self.ev])
        duplicate=replace(self.obs,supporting_evidence_ids=(self.ev['evidence_id'],)*2)
        self.assertEqual(duplicate.supporting_evidence_ids,(self.ev['evidence_id'],))
        duplicate.supporting_evidence_ids=(self.ev['evidence_id'],)*2
        with self.assertRaises(ValueError):
            typed_dot_projection(duplicate,[self.ev])
        row={**self.ev,'evidence_id':'E-SECOND'}
        joint=replace(self.obs,supporting_evidence_ids=(self.ev['evidence_id'],'E-SECOND'))
        self.assertEqual(typed_dot_projection(joint,[self.ev,row]).amount,'11084000000')
        with self.assertRaises(ValueError):
            typed_dot_projection(joint,[self.ev,{**row,'normalised_amount':'1'}])

    def test_unbound_or_inconsistent_observation_never_projects(self):
        EvidenceRepository().save({**self.ev,'normalised_amount':'1'})
        stored=ObservationRepository().save(self.obs)
        with self.assertRaises(ValueError):
            ObservationMemoryService().apply_observation(stored)
        self.assertFalse(EnterpriseModelRepository().get(stored.enterprise_id).attributes)

    def test_signed_amount_stays_signed_and_not_prose(self):
        obs=replace(self.obs,atomic_statement='Example reported a loss of £552m.',observation_id=None,observation_fingerprint=None)
        row={**self.ev,'supported_claim':obs.atomic_statement,'reported_amount':'-552','normalised_amount':'-552000000','display_value':'£-552m'}
        self.assertEqual(typed_dot_projection(obs,[row]).amount,'-552000000')

    def test_basis_and_currency_collision_held(self):
        EvidenceRepository().save(self.ev); repo=ObservationRepository(); svc=ObservationMemoryService()
        first=repo.save(self.obs); svc.apply_observation(first)
        before=EnterpriseModelRepository().path_for(first.enterprise_id).read_bytes()
        for field,alt in (('accounting_basis','statutory'),('currency','USD')):
            alternate=replace(first,atomic_statement='Example reports alternate amount £12000m.',
                              supporting_evidence_ids=('E-ALT-'+field,),observation_id=None,observation_fingerprint=None)
            e={**self.ev,field:alt,'evidence_id':alternate.supporting_evidence_ids[0],
               'supported_claim':alternate.atomic_statement,'reported_amount':'12000','normalised_amount':'12000000000',
               'display_value':('US$' if field=='currency' else '£')+'12000m'}
            if field=='accounting_basis': e['dot_lineage']={**e['dot_lineage'],'basis':alt}
            EvidenceRepository().save(e); repo.save(alternate)
            with self.assertRaises(ValueError): svc.apply_observation(alternate)
            self.assertEqual(EnterpriseModelRepository().path_for(first.enterprise_id).read_bytes(),before)
