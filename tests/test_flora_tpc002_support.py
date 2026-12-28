"""Bounded regression tests for current support, without production authority."""
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from cios.applications.flora.memory.models import Observation, EnterpriseModelAttribute
from cios.applications.flora.memory.repository import EvidenceRepository, EnterpriseModelRepository, ObservationRepository
from cios.applications.flora.memory.service import ObservationMemoryService
from cios.applications.flora.research_intelligence.source_lifecycle import current_support as evidence_is_current
from cios.applications.flora.research_intelligence.source_lifecycle import lifecycle_path
from cios.applications.flora.storage import atomic_write_json, data_root
from cios.applications.flora.memory.factual_twin import coverage_for_model

OWNER='tpc-fixture-owner'
ATTR='financial_performance.metrics.operating_profit.2025.actual'


class EffectiveSupportTests(unittest.TestCase):
    def setUp(self):
        self.temp=TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.env=patch.dict(os.environ, {'FLORA_DATA_DIR':self.temp.name})
        self.env.start()
        self.addCleanup(self.env.stop)
        self.assertEqual(data_root().resolve(),Path(self.temp.name).resolve())
        self.evidence=EvidenceRepository()
        self.models=EnterpriseModelRepository()
        self.observations=ObservationRepository()
        self.svc=ObservationMemoryService(self.observations,self.models)
        self.rows=[{'url':f'https://source{i}.example.org/statement.pdf','sha256':str(i)*64,'lifecycle':'current'} for i in (1,2)]
        self.write_sources()
        for i,row in enumerate(self.rows,1):
            self.evidence.save({'evidence_id':f'E-{i}','enterprise_id':OWNER,
                                'document_revisions':[{'url':row['url'],'sha256':row['sha256']}]})

    def write_sources(self):
        atomic_write_json(lifecycle_path(),{'schema_version':'1.0','revisions':self.rows})

    def obs(self, text, refs, scope='group'):
        obs=self.observations.save(Observation(OWNER,'financial_metric_reported',text,
            '2025-12-31','2026-01-01',ATTR,60,tuple(refs),
            human_provenance={'scope':scope,'effective_period':'2025-01-01/2025-12-31'}))
        self.svc.apply_observation(obs)
        return obs

    def trust(self):
        return self.models.get_effective(OWNER).attributes[ATTR].trust_state

    def test_independently_supported_same_scope_value_survives_one_withdrawal(self):
        self.obs('Example reported operating profit £10m.', ['E-1'])
        self.obs('Example recorded operating profit £10m.', ['E-2'])
        self.assertEqual(self.trust(),'trusted')
        old=self.models.path_for(OWNER).read_bytes()
        self.rows[0]['lifecycle']='withdrawn'; self.write_sources()
        self.assertEqual(self.trust(),'trusted')
        self.rows[1]['lifecycle']='withdrawn'; self.write_sources()
        self.assertEqual(self.trust(),'support_unavailable')
        self.assertEqual(self.models.path_for(OWNER).read_bytes(),old)
        coverage=coverage_for_model(self.models.get_effective(OWNER))['financial_performance']
        self.assertIn(ATTR,coverage['stale_attributes'])
        self.assertNotIn(ATTR,coverage['populated_attributes'])

    def test_joint_support_is_not_assumed_independent(self):
        self.obs('Example reported operating profit £10m.', ['E-1','E-2'])
        self.assertEqual(self.trust(),'trusted')
        self.rows[0]['lifecycle']='superseded'; self.write_sources()
        self.assertEqual(self.trust(),'support_unavailable')

    def test_scope_mismatch_is_not_corroboration(self):
        self.obs('Example reported operating profit £10m.', ['E-1'])
        self.obs('Example recorded operating profit £10m.', ['E-2'],scope='subsidiary')
        self.assertEqual(self.trust(),'support_unavailable')

    def test_ambiguous_revision_and_explicit_withdrawal_fail_closed(self):
        self.obs('Example reported operating profit £10m.', ['E-1'])
        self.rows.append({**self.rows[0],'sha256':'a'*64})
        self.write_sources()
        self.assertEqual(self.trust(),'support_unavailable')
        self.assertFalse(evidence_is_current(self.evidence.get('E-1')))
        self.assertFalse(evidence_is_current({'status':'withdrawn'}))
        self.assertFalse(evidence_is_current({'withdrawn':True}))
        self.assertFalse(evidence_is_current({'status':'restricted'}))

    def test_legacy_snapshot_without_revision_contract_preserves_display_until_known_withdrawal(self):
        model = self.models.get(OWNER)
        model.attributes[ATTR] = EnterpriseModelAttribute(
            'financial_performance', ATTR, '10', 60, '2025-12-31',
            'current', ('legacy-observation',), ('E-legacy',), 'evidence-backed')
        self.models.save(model)
        self.evidence.save({'evidence_id':'E-legacy','enterprise_id':OWNER,'source_id':'legacy'})
        old = self.models.path_for(OWNER).read_bytes()
        self.assertEqual(self.trust(),'trusted')
        self.evidence.save({'evidence_id':'E-legacy','enterprise_id':OWNER,'source_id':'legacy','withdrawn':True})
        from cios.applications.flora.blueprint_import.mapping import evidence_is_current as legacy_helper
        self.assertTrue(legacy_helper({'lifecycle_state':'accepted','withdrawn':True}))
        self.assertFalse(legacy_helper(self.evidence.get('E-legacy')))
        self.assertEqual(self.trust(),'support_unavailable')
        self.assertEqual(old,self.models.path_for(OWNER).read_bytes())

if __name__=='__main__': unittest.main()
