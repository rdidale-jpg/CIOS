"""Pure projection contracts. Synthetic fixtures are test-only, not runtime facts."""
import datetime
import unittest

from cios.applications.flora import mundara_atlas as atlas
from cios.applications.flora import mundara_atlas_private as private
from cios.applications.flora.mundara_navigation import visitor_link


class AtlasProjectionTests(unittest.TestCase):
    def test_publication_ignores_reporting_label_and_retrieval(self):
        old={'id':'old','date':'2026-01-02','retrieved':'2026-12-09'}
        newer={'id':'new','date':'2026-02-03','retrieved':'2026-02-04'}
        missing={'id':'missing','period':'2026-12-11','retrieved':'2026-12-11'}
        invalid={'id':'invalid','date':'2026 Q4'}
        self.assertEqual(atlas.publication(old),datetime.date(2026,1,2))
        self.assertIsNone(atlas.publication(missing))
        self.assertIsNone(atlas.publication(invalid))
        self.assertIs(atlas.latest([old,newer,missing,invalid]),newer)
        self.assertIsNone(atlas.latest([missing,invalid]))

    def test_findings_deduplicate_by_id_and_revision(self):
        row={'id':'finding','revision':'source-a'}
        same=dict(row)
        revision={'id':'finding','revision':'source-b'}
        self.assertEqual(len(atlas.unique([row,same,revision,{'id':'missing'}])),2)

    def test_route_exists_is_not_eligible_evidence(self):
        r=atlas.Reading('/example','Sample','/industry',(),0)
        self.assertFalse(r.available)
        self.assertTrue(atlas.Reading(r.path,r.label,r.industry,({'id':'test'},),0).available)
        self.assertTrue(atlas.Reading(r.path,r.label,r.industry,(),1).available)

    def test_private_routes_are_not_visitor_navigation(self):
        for route in (atlas.PERSONAL,atlas.ACTION,atlas.FEEDBACK,'/mundara/twins'):
            self.assertFalse(visitor_link(route))
        self.assertTrue(visitor_link(atlas.METHOD))
        self.assertTrue(visitor_link('/mundara/compare'))

    def test_default_exploration_disabled(self):
        self.assertEqual(private.Exploration(),private.Exploration(False,()))

    def test_private_state_finite(self):
        import sqlite3
        import json
        db=sqlite3.connect(':memory:')
        db.execute('CREATE TABLE meta(key TEXT PRIMARY KEY,value TEXT)')
        self.assertFalse(private._state(db,'anonymous').enabled)
        db.execute('INSERT INTO meta VALUES (?,?)',(private._PREFIX+'self',json.dumps({'enabled':True,'topics':['a','a','b']})))
        self.assertEqual(private._state(db,'self').topics,('a','b'))
        self.assertFalse(private._state(db,'other').enabled)
        db.execute('UPDATE meta SET value=?',(json.dumps({'enabled':True,'topics':[None]}),))
        with self.assertRaises(ValueError):
            private._state(db,'self')


if __name__=='__main__':
    unittest.main()


def test_p64_exact_compatibility_guards_are_not_wildcards():
    import hashlib
    from pathlib import Path
    from tools.research.ux_unify_compatibility import ATLAS_CUTS, atlas_predecessor, reverse_p72_brand
    from tools.research.groe_li6_control_evolution import predecessor as li6_native_predecessor
    root=Path(__file__).resolve().parents[1]
    for path,cut in ATLAS_CUTS.items():
        shipping=(root/path).read_bytes()
        # Reverse only the exact reviewed LI-6 native route/profile cut, then
        # exercise the unchanged historical Atlas and brand digests below.
        # Arbitrary shipping changes must still be left visible, not stripped.
        current=reverse_p72_brand(path,li6_native_predecessor(path,shipping))
        mutation=shipping+b'\n# unrelated shipping change\n'
        assert li6_native_predecessor(path,mutation)==mutation
        assert reverse_p72_brand(path,mutation)==mutation
        assert atlas_predecessor(root,path,mutation)==mutation
        # The historical bytes themselves are verified in the legacy suites
        # (full history checkout). This workflow uses a shallow checkout.
        assert hashlib.sha256(current).hexdigest()==cut[0]
        mutated=current+b'\n# unrelated change\n'
        assert atlas_predecessor(root,path,mutated)==mutated
        prior=current
        for new,old in cut[2]:
            assert prior.count(new)==1
            prior=prior.replace(new,old,1)
        assert hashlib.sha256(prior).hexdigest()==cut[1]

def test_p71_depth_dedup_and_unknown():
    from cios.applications.flora import mundara_p71_coverage as c
    from types import SimpleNamespace
    def row(identifier, topic):
        return dict(id=identifier,revision='test',topic=topic,perimeter='test',
                    period='test',locator='test',summary='test')
    a,b,d = row('a','finance'),row('b','operations'),row('d','partners')
    assert c.depth((a,b,d)).label == 'Detailed'
    assert c.depth((a,a,a)).label == 'Focused'
    assert c.depth((a,b,{**a,'topic':'partners'})).label == 'Focused'
    assert c.depth((row('u','timeline'),)).label == 'Depth unassessed'
    assert c.depth(()).label == 'No selected evidence'
    assert c.depth((row('a','tech'),row('b','strategy'),row('c','partners'))).label == 'Focused'
    assert c.depth((b,d),((None,SimpleNamespace(scope='test',period='test',basis='test')),)).label == 'Detailed'
    r = atlas.Reading('/example','Sample','/industry',(a,b,d),0)
    assert c.summary((r,r,atlas.Reading('/empty','Empty','/industry',(),0))) == (1,{'Detailed':1,'Focused':0,'Depth unassessed':0})


def test_p72_brand_cut_reverses_only_exact_screen_labels():
    """The commercial workflow uses a deliberately shallow checkout.

    Verify both full byte digests and exact reversible labels here. Its
    historical-owner workflows independently apply the unchanged Git-backed
    predecessor assertions; they must not fall back to digest-only checking.
    """
    from hashlib import sha256
    from pathlib import Path
    from tools.research.ux_unify_compatibility import (
        P72_BRAND_CUTS, reverse_p72_brand, p72_brand_predecessor,
    )
    from tools.research.groe_li6_control_evolution import predecessor as li6_native_predecessor
    root = Path(__file__).resolve().parents[1]
    assert len(P72_BRAND_CUTS) == 9
    for path, (new_digest, old_digest, _) in P72_BRAND_CUTS.items():
        shipping = (root / path).read_bytes()
        # LI-6 exact successor checks are additive, never new P7.2 pins.
        current = li6_native_predecessor(path, shipping)
        for mutation in (shipping + b'\n# unreviewed shipping edit\n',
                         shipping.replace(b'Groe', b'Other', 1),
                         shipping.replace(b'groe', b'other', 1)):
            if mutation != shipping:
                assert li6_native_predecessor(path, mutation) == mutation
        assert sha256(current).hexdigest() == new_digest
        prior = reverse_p72_brand(path, current)
        assert current != prior and sha256(prior).hexdigest() == old_digest
        for mutation in (current + b'\n# unreviewed edit\n', current.replace(b'Groe', b'Other', 1),
                         current.replace(b'groe', b'other', 1)):
            if mutation != current:
                assert reverse_p72_brand(path, mutation) == mutation
                assert p72_brand_predecessor(root, path, mutation) == mutation
        assert reverse_p72_brand(path, prior) == prior
    assert reverse_p72_brand('unrelated.py', b'unchanged') == b'unchanged'


def test_p72_full_history_comparison_still_requires_git(monkeypatch):
    """Do not permit a missing or mismatched historical object in owner checks."""
    import subprocess
    import pytest
    from pathlib import Path
    from tools.research.ux_unify_compatibility import P72_BRAND_BASE, p72_brand_predecessor
    root = Path(__file__).resolve().parents[1]
    path = 'cios/applications/flora/design_system.py'
    current = (root / path).read_bytes()
    def missing(command, **kwargs):
        assert command == ['git', 'show', f'{P72_BRAND_BASE}:{path}']
        raise subprocess.CalledProcessError(128, command)
    monkeypatch.setattr(subprocess, 'check_output', missing)
    with pytest.raises(subprocess.CalledProcessError):
        p72_brand_predecessor(root, path, current)
    monkeypatch.setattr(subprocess, 'check_output', lambda *a, **k: b'wrong predecessor')
    with pytest.raises(AssertionError):
        p72_brand_predecessor(root, path, current)

def test_p8_unpositioned_industry_and_eligible_date():
    from datetime import date
    from cios.applications.flora import mundara_p54 as p54, mundara_p8
    html = p54.atlas({'banking':'Banking','future':'Future sector'}, {'banking':None,'future':None}, None,
                     lambda key: '/?industry='+key, intro='<section>Coverage</section>',
                     counts={'banking':(3,1),'future':(2,0)},dates={'banking':date(2026,1,13)})
    assert 'p8-atlas' in html
    assert '13 Jan 2026 disclosure' in html
    assert 'No dated disclosure' in html
    assert 'Other industries' in html and 'Future sector' in html
    assert html.count('class="p54-map-pin"') == 1
    assert 'Public / Free' in mundara_p8.account(False)
    assert 'Signed in' in mundara_p8.account(True)
    assert 'Associate' not in mundara_p8.account(True)


# Explicitly collect the isolated P8-TC contract in the existing hosted Atlas job.
from tests.test_mundara_twin_certification import TestTwinCertification
