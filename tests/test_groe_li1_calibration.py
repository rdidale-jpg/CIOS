"""Isolated LI-1 calibration regressions; no credentials or external network."""
import json
import unittest

from cios.applications.flora.blueprint_import.atomicity import (
    split_atomic_statements, validate_atomic_statement,
)
from tools.research.groe_li1_calibration import INPUT, exercise_pair, records_for


class GroeLI1CalibrationTests(unittest.TestCase):
    def test_fixture_accounting_label_preserves_original_atomicity_owner(self):
        # The protected owner retains its existing literal before/after rule.
        for statement in ('The company reported profit before tax £10m.',
                          'The company reported profit after tax £5m.'):
            self.assertFalse(validate_atomic_statement(statement).atomic)
        for statement in ('The company reported pre-tax profit £10m.',
                          'The company reported post-tax profit £5m.'):
            self.assertTrue(validate_atomic_statement(statement).atomic)

        pack=json.loads(INPUT.read_text())
        for atom in (*pack['atoms'], pack['additional_held_probe']):
            evidence, observation = (r['payload'] for r in records_for(pack, atom, 'li1-fixture-test'))
            self.assertTrue(validate_atomic_statement(observation['atomic_statement']).atomic)
            self.assertEqual(evidence['supported_claim'], observation['atomic_statement'])
            self.assertEqual(evidence['dot_lineage']['source_reported_label'], atom['reported_label'])
            self.assertEqual(evidence['dot_lineage']['source_revision'], atom['source']['sha256'])
            self.assertEqual(evidence['page_range'], atom['locator'])
            self.assertEqual(evidence['metric_identity'], atom['metric'])
            self.assertEqual(evidence['accounting_basis'], atom['basis'])
            self.assertEqual(evidence['reported_amount'], atom['amount_gbp_million'])
            self.assertEqual(evidence['enterprise_scope'], atom['scope'])
            if atom['metric'] in {'profit_before_tax', 'group_headline_pbt'}:
                self.assertIn('pre-tax profit', observation['atomic_statement'])

    def test_real_transitions_and_multi_claims_still_held(self):
        for statement in ('Profit before tax £10m before the merger.',
                          'Profit after tax £5m after the acquisition.',
                          'Profit before tax changed from £10m to £20m.',
                          'Prior state profit before tax £10m.',
                          'Profit before tax may reach £10m.',
                          'Profit before tax £10m; revenue £40m.',
                          'Pre-tax profit changed from ten to twenty million.',
                          'Pre-tax profit £10m before the merger.',
                          'Pre-tax profit £10m; revenue £40m.'):
            self.assertFalse(validate_atomic_statement(statement).atomic, statement)
        self.assertEqual(len(split_atomic_statements('Pre-tax profit £10m; revenue £40m.')), 2)
        self.assertEqual(split_atomic_statements('Pre-tax profit £10m before the merger; revenue £40m.'), ())
        self.assertEqual(split_atomic_statements('Profit before tax £10m; revenue £40m.'), ())
        # Historical validator's from/to tokenization is not expanded here.
        # The fixture harness cannot normalize an arbitrary transition into a
        # single financial atom, even where the old validator is permissive.
        pack=json.loads(INPUT.read_text())
        altered={**pack['atoms'][0], 'reported_label':'pre-tax profit changed from £10m to £20m'}
        with self.assertRaisesRegex(ValueError, 'Unreviewed calibration'):
            records_for(pack, altered, 'li1-fixture-test')

    def test_two_scoped_fixture_transactions(self):
        # Historical inputs: use the pinned manifest here, not the mutable
        # production lifecycle register. The CLI checks the exact base blob.
        pack = json.loads(INPUT.read_text())
        for i, slug in ((0, 'lloyds'), (2, 'easyjet')):
            with self.subTest(slug=slug):
                receipt = exercise_pair(pack, pack['atoms'][i:i+2], slug)
                self.assertTrue(receipt['rollback_preserved_prior'])
                self.assertEqual(receipt['new_package_replay_mutations'], 0)
                self.assertEqual(receipt['production_mutations'], 0)

    def test_nii_typed_projection_and_exact_repair(self):
        pack = json.loads(INPUT.read_text())
        receipt = exercise_pair(
            pack, [pack['additional_held_probe'], pack['atoms'][1]],
            'lloyds-nii', typed_repair_probe=True,
        )
        self.assertTrue(receipt['typed_projection_repair_tested'])
        self.assertTrue(receipt['retained_exact_reuse'])
        self.assertEqual(receipt['production_mutations'], 0)
