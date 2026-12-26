"""Failure injection for the read-only release gate and original-baseline shard reconciliation."""
import copy
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tools/ci'))
import release_gate_r1 as gate
import flora_ci_partition as ci

SHA = 'a' * 40
BASE = 'b' * 40
REPO = 'example/CIOS'
BRANCH = 'codex/release'
PATH = '.github/workflows/example.yml'


class ReleaseGateTests(unittest.TestCase):
    def setUp(self):
        self.manifest = {'gate': '.github/workflows/gate.yml', 'conditional': {},
                         'required': {PATH: ['security', 'browser']}, 'excluded': []}
        self.run = {'id': 10, 'event': 'pull_request', 'head_sha': SHA,
                    'head_branch': BRANCH, 'head_repository': {'full_name': REPO},
                    'repository': {'full_name': REPO}, 'created_at': '2026-01-02T00:00:00Z',
                    'path': PATH, 'status': 'completed', 'conclusion': 'success',
                    'run_attempt': 1, 'pull_requests': [{'number': 3}]}
        self.jobs = [{'id': i, 'run_id': 10, 'run_attempt': 1, 'head_sha': SHA,
                      'status': 'completed', 'conclusion': 'success', 'name': n}
                     for i, n in enumerate(['security', 'browser'], 1)]

    def evaluate(self, runs=None, jobs=None):
        return gate.evaluate([self.run] if runs is None else runs,
                             lambda *_: self.jobs if jobs is None else jobs,
                             self.manifest['required'], sha=SHA, repo=REPO, number=3,
                             branch=BRANCH, created_at='2026-01-01T00:00:00Z',
                             manifest=self.manifest)

    def test_all_success(self):
        self.assertEqual(self.evaluate()[PATH]['run_id'], 10)

    def test_failure_and_cancellation(self):
        for conclusion in ('failure', 'cancelled', 'skipped', 'neutral', 'timed_out', 'action_required'):
            with self.subTest(conclusion=conclusion):
                self.run['conclusion'] = conclusion
                with self.assertRaises(gate.Blocked):
                    self.evaluate()

    def test_missing_workflow_never_passes(self):
        with self.assertRaises(gate.Pending):
            self.evaluate(runs=[])

    def test_missing_workflow_blocks_at_deadline(self):
        with self.assertRaisesRegex(gate.Blocked, 'Wait expired'):
            gate.wait_for(lambda: self.evaluate(runs=[]), 0)

    def test_wait_allows_reconciliation_beyond_old_limit_but_stays_bounded(self):
        # The 85-minute observation budget is not a pass or a retry of a failed job.
        with patch.object(gate.time, 'monotonic', side_effect=[0, 2401, 2401, 5100]), \
                patch.object(gate.time, 'sleep') as sleeper:
            with self.assertRaisesRegex(gate.Blocked, 'Wait expired'):
                gate.wait_for(lambda: self.evaluate(runs=[]), 5100)
            sleeper.assert_called_once_with(30)
        with patch.object(gate.time, 'monotonic', side_effect=[0, 5100]), \
                patch.object(gate.time, 'sleep') as sleeper:
            with self.assertRaisesRegex(gate.Blocked, 'Wait expired'):
                gate.wait_for(lambda: self.evaluate(runs=[]), 99999)
            sleeper.assert_not_called()

    def test_missing_duplicate_or_skipped_job(self):
        for jobs in (self.jobs[:1], self.jobs + self.jobs, [dict(self.jobs[0], conclusion='skipped'), self.jobs[1]]):
            with self.subTest(jobs=jobs), self.assertRaises(gate.Blocked):
                self.evaluate(jobs=jobs)

    def test_job_changed_sha_or_attempt(self):
        for field, value in [('head_sha', BASE), ('run_attempt', 2)]:
            jobs = [dict(self.jobs[0], **{field: value}), self.jobs[1]]
            with self.subTest(field=field), self.assertRaises(gate.Blocked):
                self.evaluate(jobs=jobs)

    def test_stale_success_cannot_override_new_failed_run(self):
        newer = dict(self.run, id=11, conclusion='failure', run_attempt=2)
        with self.assertRaises(gate.Blocked):
            self.evaluate(runs=[newer, self.run])

    def test_changed_head_or_base(self):
        pr = {'number': 3, 'state': 'open', 'head': {'sha': SHA, 'ref': BRANCH, 'repo': {'full_name': REPO}},
              'base': {'sha': BASE, 'ref': 'main', 'repo': {'full_name': REPO}}}
        gate.candidate_matches(pr, REPO, 3, SHA, BASE, BRANCH)
        for key in ('head', 'base'):
            edited = copy.deepcopy(pr)
            edited[key]['sha'] = 'c' * 40
            with self.subTest(key=key), self.assertRaises(gate.Blocked):
                gate.candidate_matches(edited, REPO, 3, SHA, BASE, BRANCH)

    def test_unrelated_branch_or_pr_or_sha_cannot_satisfy(self):
        for row in [dict(self.run, head_branch='other'), dict(self.run, pull_requests=[{'number': 4}]),
                    dict(self.run, head_sha=BASE), dict(self.run, event='push')]:
            with self.subTest(row=row), self.assertRaises(gate.Pending):
                self.evaluate(runs=[row])

    def test_unknown_inventory_and_conditional_path(self):
        self.manifest['conditional'] = {'special.yml': {'paths': ['data/**'], 'jobs': ['source']}}
        known = [PATH, self.manifest['gate'], 'special.yml']
        self.assertIn('special.yml', gate.required_workflows(self.manifest, ['data/value'], known))
        self.assertNotIn('special.yml', gate.required_workflows(self.manifest, ['other'], known))
        with self.assertRaises(gate.Blocked):
            gate.required_workflows(self.manifest, [], known + ['unknown.yml'])

    def test_in_progress_cannot_pass(self):
        with self.assertRaises(gate.Pending):
            self.evaluate(runs=[dict(self.run, status='in_progress', conclusion=None)])


class PartitionTests(unittest.TestCase):
    def test_original_baseline_partition_is_total_and_disjoint(self):
        baseline = json.loads(ci.BASELINE.read_text())
        for profile, spec in baseline['profiles'].items():
            with self.subTest(profile=profile):
                groups = [ci.partition_suites(spec, p) for p in ci.PARTITIONS]
                self.assertEqual(set().union(*groups), set(spec['suites']))
                self.assertEqual(sum(map(len, groups)), len(spec['suites']))

    def test_receipts_reconciled_and_fail_closed(self):
        # Real original profile and all approved identities; synthetic receipts
        # exercise the reconciler, not the product or security tests themselves.
        baseline = json.loads(ci.BASELINE.read_text())
        spec = baseline['profiles']['01b']
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            marker = root/'docs/flora-runtime/security-repair-01b/01E-Bounded-Remediation-Evidence.json'
            marker.parent.mkdir(parents=True); marker.touch()
            for p in spec['security_modules']:
                f = root/p; f.parent.mkdir(parents=True, exist_ok=True); f.touch()
            inputs = {}
            for part in ci.PARTITIONS:
                suites = {name: ci.compare(spec['suites'][name]['cases'], spec['suites'][name]['cases'],
                                           strict=name == 'security') for name in ci.partition_suites(spec, part)}
                data = {'partition': part, 'head_sha': SHA, 'profile': '01b', 'baseline_version': 1,
                        'passed': True, 'issues': [], 'suites': suites,
                        'unique_ids': sum(len(row['cases']) for row in suites.values())}
                if part == 'security':
                    data['integrity'] = ci.expected_integrity('01b')
                path = root/(part + '.json'); path.write_text(json.dumps(data)); inputs[part] = path
            with patch.object(ci.subprocess, 'check_output', return_value=SHA+'\n'):
                self.assertEqual(ci.aggregate(root, root/'pass', inputs), 0)
                output = json.loads((root/'pass/artifacts/summary.json').read_text())
                self.assertEqual(output['unique_ids'], sum(len(s['cases']) for s in spec['suites'].values()))
                for i, fault in enumerate(('changed_sha', 'missing_suite', 'failed', 'bad_integrity', 'missing_id')):
                    p = inputs['security']
                    original = p.read_text(); altered = json.loads(original)
                    if fault == 'changed_sha': altered['head_sha'] = BASE
                    elif fault == 'missing_suite': altered['suites'] = {}
                    elif fault == 'failed': altered['passed'] = False
                    elif fault == 'bad_integrity': altered['integrity']['audit_chains'] = 0
                    else: altered['suites']['security']['cases'].pop(next(iter(altered['suites']['security']['cases'])))
                    p.write_text(json.dumps(altered))
                    with self.subTest(fault=fault), self.assertRaises(ValueError):
                        ci.aggregate(root, root/('fail'+str(i)), inputs)
                    p.write_text(original)
                with self.assertRaises(ValueError):
                    ci.aggregate(root, root/'missing', {'security': inputs['security']})
