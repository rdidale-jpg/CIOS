"""Hosted full native Groe journey regression (no private data or new authority)."""
import os
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch


class LI1NativeJourneyTests(unittest.TestCase):
    def test_native_reference_landscape_and_economic_detail(self):
        from cios.applications.flora import mundara_experience as experience, mundara_li1_evidence as li1
        from cios.applications.flora.research_intelligence.source_lifecycle import lifecycle_path
        from cios.applications.flora.storage import atomic_write_json

        with TemporaryDirectory() as tmp, patch.dict(os.environ,{'FLORA_DATA_DIR':tmp}):
            rows=[{'url':doc[1],'sha256':doc[6],'lifecycle':'current'} for doc in li1.DOCUMENTS.values()]
            def write(): atomic_write_json(lifecycle_path(),{'schema_version':'1.0','revisions':rows})
            write()
            targets=((experience.BANKING+'/lloyds','Interest income is a major driver of Lloyds earnings','11084'),
                     (experience.AVIATION+'/easyjet','Passenger fares and additional services drive airline revenue','2361'))
            for path, heading, value in targets:
                for view,topic in (('landscape',None),('inside','economics')):
                    with self.subTest(path=path,view=view):
                        rendered=experience.render(path,view,topic)
                        self.assertIn(heading,rendered)
                        self.assertIn(value,rendered)
                        self.assertNotIn('li1-fixture-',rendered)
            rows[0]['lifecycle']='withdrawn'; write()
            self.assertNotIn(targets[0][1],experience.render(targets[0][0],'landscape',None))
            self.assertIn(targets[1][1],experience.render(targets[1][0],'landscape',None))
            rows[1]['lifecycle']='withdrawn'; write()
            self.assertNotIn(targets[1][1],experience.render(targets[1][0],'landscape',None))
