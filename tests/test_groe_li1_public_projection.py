"""LI1 native reference evidence selections: strict existing Source gate."""
import os
import unittest
from tempfile import TemporaryDirectory
from unittest.mock import patch

from cios.applications.flora import mundara_ie1, mundara_li1_evidence as li1
from cios.applications.flora.mundara_twin_analysis import organisation_evidence
from cios.applications.flora.mundara_twin_evidence import published_evidence
from cios.applications.flora.research_intelligence.source_lifecycle import lifecycle_path
from cios.applications.flora.storage import atomic_write_json


class LI1PublicProjectionTests(unittest.TestCase):
    def setUp(self):
        tmp=TemporaryDirectory(); self.addCleanup(tmp.cleanup)
        env=patch.dict(os.environ,{'FLORA_DATA_DIR':tmp.name}); env.start(); self.addCleanup(env.stop)
        self.revisions=[{'url':doc[1],'sha256':doc[6],'lifecycle':'current'} for doc in li1.DOCUMENTS.values()]

    def save(self):
        atomic_write_json(lifecycle_path(),{'schema_version':'1.0','revisions':self.revisions})

    def selection(self, enterprise):
        return [row for row in published_evidence(enterprise) if row['id'] in li1.identifiers(enterprise)]

    def html(self, enterprise):
        # Same existing renderer + identifier selection as the native
        # Lloyds/easyJet reference Landscape, not a parallel UI.
        return organisation_evidence(enterprise,'landscape',identifiers=mundara_ie1.identifiers(enterprise))

    def test_strict_current_and_native_selection(self):
        self.assertEqual(self.selection('lloyds'),[])
        self.assertEqual(self.selection('easyjet'),[]) # no bundled fallback
        self.save()
        for enterprise, marker, values in (
            ('lloyds','Interest income is a major driver of Lloyds earnings',[11084,10106]),
            ('easyjet','Passenger fares and additional services drive airline revenue',[2361,2156,1075,978])):
            with self.subTest(enterprise=enterprise):
                rows=self.selection(enterprise)
                self.assertEqual(len(rows),1)
                self.assertEqual([m['value'] for m in rows[0]['metrics']],values)
                markup=self.html(enterprise)
                self.assertIn(marker,markup)
                for v in values:self.assertIn(str(v)+' GBP million',markup)
                self.assertIn(rows[0]['revision'],markup)
                self.assertIn('Source, basis and limits',markup)
                self.assertEqual(len({r['id'] for r in published_evidence(enterprise)}),len(published_evidence(enterprise)))
        self.assertNotIn('Passenger fares and additional services drive airline revenue',self.html('lloyds'))
        self.assertNotIn('Interest income is a major driver of Lloyds earnings',self.html('easyjet'))
        self.assertFalse(self.selection('natwest'))
        self.assertFalse(self.selection('british-airways'))

    def test_withdrawal_and_conflicting_current_revisions(self):
        self.save()
        self.revisions[0]['lifecycle']='withdrawn'; self.save()
        self.assertFalse(self.selection('lloyds'))
        self.assertNotIn('Interest income is a major driver of Lloyds earnings',self.html('lloyds'))
        self.assertTrue(self.selection('easyjet'))
        self.revisions.append({**self.revisions[1],'sha256':'a'*64}); self.save()
        self.assertFalse(self.selection('easyjet'))
        self.assertNotIn('Passenger fares and additional services drive airline revenue',self.html('easyjet'))
