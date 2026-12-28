"""Synthetic requirement completeness tests. No certificate is issued."""
from dataclasses import replace
import unittest
from cios.applications.flora import mundara_twin_certification as c


def complete(key):
    return c.RequirementResult(key, 'complete', ('approved-source-revision-test-only',),
                               verified=True, source_eligible=True,
                               no_unresolved_material_contradiction=True, connected=True,
                               operational=True, current=True, independently_reviewed=True)


class TestTwinCertification(unittest.TestCase):
    def test_complete_inventory_is_reviewable_not_certified(self):
        self.assertEqual(c.completion_blockers(('identity', 'economics'),
                         (complete('identity'), complete('economics'))), ())
        self.assertEqual('', c.subject_status())
        self.assertEqual('', c.directory_status())
        self.assertNotIn('data-twin-certification="certified"', c.subject_status())

    def test_every_required_item_must_be_present_exactly_once(self):
        a = complete('identity')
        for ids, rows in (((), ()), (('identity', 'identity'), (a,)),
                          (('identity', 'economics'), (a,)),
                          (('identity',), (a, a)), (('identity',), (a, complete('economics')))):
            with self.subTest(ids=ids, rows=rows):
                self.assertTrue(c.completion_blockers(ids, rows))

    def test_partial_held_unknown_and_exhausted_fail(self):
        for status in ('partial', 'held', 'unknown', 'exhausted', 'conditional', 'missing'):
            self.assertTrue(c.completion_blockers(('economics',),
                            (replace(complete('economics'), outcome=status),)))

    def test_each_assurance_gate_is_mandatory(self):
        for gate in ('verified', 'source_eligible', 'no_unresolved_material_contradiction', 'connected',
                     'operational', 'current', 'independently_reviewed'):
            self.assertTrue(c.completion_blockers(('economics',),
                            (replace(complete('economics'), **{gate: False}),)))
        for refs in ((), ('',), ('  ',)):
            self.assertTrue(c.completion_blockers(('economics',),
                            (replace(complete('economics'), evidence_revisions=refs),)))

    def test_not_applicable_requires_reviewed_explicit_reason(self):
        a = complete('identity')
        n = c.RequirementResult('shareholder_return', 'not_applicable', independently_reviewed=True,
                                non_applicability_reason='Public authority, not shareholder-owned.',
                                non_applicability_accepted=True)
        self.assertEqual(c.completion_blockers(('identity','shareholder_return'), (a,n)), ())
        for change in ({'non_applicability_reason':''}, {'non_applicability_accepted':False},
                       {'independently_reviewed':False}):
            self.assertTrue(c.completion_blockers(('identity','shareholder_return'), (a,replace(n,**change))))
        self.assertTrue(c.completion_blockers(('shareholder_return',), (n,)))

    def test_public_projection_does_not_claim_count_or_certificate(self):
        self.assertEqual('', c.directory_status())
        self.assertEqual('', c.subject_status())
        self.assertIn(c.METHOD, c.discovery())
        self.assertIn('No certificates published yet', c.discovery())
        self.assertIn('data-twin-certification-legend="true"', c.discovery())
        self.assertIn('aria-hidden="true"', c.mark_key())
        self.assertNotIn('data-twin-certification="certified"', c.discovery())
        self.assertNotIn('Certification not assessed', c.explained())
        self.assertIn('id="twin-certification"', c.discovery())
        self.assertIn('id="twin-certification"', c.explained())
        self.assertIn('Every applicable', c.explained())
        self.assertIn('not external accreditation', c.explained())
        self.assertNotIn('0 certified', c.discovery())


if __name__ == '__main__':
    unittest.main()
