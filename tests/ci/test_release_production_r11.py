"""Isolated R1.1 integration/failure proof: no network, no credentials, no production writes."""
import copy
import hashlib
import io
from zipfile import ZipFile
from urllib.error import HTTPError
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tools/ci'))
import release_production_r11 as r

A, B, T, M = 'a'*40, 'b'*40, 'c'*40, 'd'*40
N, APP = 123, 7654321
BRANCH = 'codex/example'
PATH = '.github/workflows/assurance.yml'
GATE = '.github/workflows/gate.yml'
MANIFEST = {'version': 1, 'required': {PATH: ['security', 'browser']}, 'conditional': {},
            'excluded': [], 'gate': GATE}
WORKFLOWS = [PATH, GATE]
CREATED = '2026-01-01T00:00:00Z'
ENV = {'GITHUB_REPOSITORY': r.REPO, 'GITHUB_REPOSITORY_ID': str(r.REPO_ID), 'GITHUB_EVENT_NAME': 'workflow_dispatch',
       'GITHUB_REF': 'refs/heads/main', 'GITHUB_ACTOR': r.OWNER, 'GITHUB_TRIGGERING_ACTOR': r.OWNER,
       'GITHUB_ACTOR_ID': r.OWNER_ID, 'GITHUB_RUN_ATTEMPT': '1', 'GITHUB_SHA': B}
EVENT = {'inputs': {'pr_number': str(N), 'candidate_sha': A, 'base_sha': B, 'candidate_tree': T, 'mode': 'release'}}


def rr(sha, branch):
    return {'sha': sha, 'ref': branch, 'repo': {'full_name': r.REPO, 'id': r.REPO_ID}}


def run(path, rid):
    return {'id': rid, 'path': path, 'event': 'pull_request', 'head_sha': A, 'head_branch': BRANCH,
            'head_repository': {'full_name': r.REPO}, 'repository': {'full_name': r.REPO},
            'created_at': CREATED, 'pull_requests': [{'number': N}], 'status': 'completed',
            'conclusion': 'success', 'run_attempt': 1}


def job(name, rid, ident):
    return {'id': ident, 'name': name, 'run_id': rid, 'run_attempt': 1, 'head_sha': A, 'status': 'completed',
            'conclusion': 'success', 'created_at': CREATED, 'started_at': '2026-01-01T00:01:00Z',
            'completed_at': '2026-01-01T00:04:00Z',
            'check_run_url': f'https://api.github.com/repos/{r.REPO}/check-runs/{ident}'}


class GitHub:
    def __init__(self):
        self.main = B
        self.pr = {'number': N, 'state': 'open', 'draft': False, 'merged': False,
                   'head': rr(A, BRANCH), 'base': rr(B, 'main'), 'created_at': CREATED}
        self.runs = [run(PATH, 1), run(GATE, 2)]
        self.jobs = {1: [job('security', 1, 11), job('browser', 1, 12)], 2: [job(r.CONTEXT, 2, 21)]}
        self.verdict = {'version': 1, 'passed': True, 'mode': 'read-only', 'pr': N,
                        'candidate_sha': A, 'base_sha': B, 'candidate_tree': T, 'repository': r.REPO,
                        'required': [PATH], 'checks': {PATH: {'run_id': 1, 'attempt': 1, 'jobs': [
                            {'id': 11, 'name': 'security', 'conclusion': 'success'},
                            {'id': 12, 'name': 'browser', 'conclusion': 'success'}]}}}
        self.file_rows = [{'filename': 'cios/example.py', 'status': 'modified'}]
        self.merges = 0
        self.merge_tree = T
        self.parents = [B, A]
        self.mutate_after_merge = False
        self.bad_rule = False
        self.bad_environment = False
        self.check_app = r.ACTIONS_APP
        self.repo = r.REPO

    def get(self, path, **query):
        if path == f'/pulls/{N}':
            return copy.deepcopy(self.pr)
        if path == '/branches/main':
            return {'commit': {'sha': self.main}}
        if path == f'/git/commits/{A}':
            return {'sha': A, 'tree': {'sha': T}}
        if path == f'/git/commits/{M}':
            return {'sha': M, 'tree': {'sha': self.merge_tree}, 'parents': [{'sha': x} for x in self.parents]}
        if path == f'/compare/{B}...{A}':
            return {'merge_base_commit': {'sha': B}, 'behind_by': 0, 'status': 'ahead', 'files': self.file_rows}
        if path == '/check-runs/21':
            return {'app': {'id': self.check_app}, 'name': r.CONTEXT, 'conclusion': 'success'}
        if path in {'/actions/runs/1', '/actions/runs/2'}:
            return {'created_at': CREATED}
        if path.startswith('/rulesets/'):
            if path.endswith('/4'):
                return {'name': 'CIOS main assurance', 'target': 'branch', 'enforcement': 'active',
                        'conditions': {'ref_name': {'include': ['refs/heads/main'], 'exclude': []}},
                        'bypass_actors': ([{'actor_type': 'RepositoryRole', 'actor_id': 5, 'bypass_mode': 'always'}]
                                          if self.bad_rule else []),
                        'rules': [{'type': 'deletion'}, {'type': 'non_fast_forward'},
                                  {'type': 'pull_request', 'parameters': {'required_approving_review_count': 0,
                                   'dismiss_stale_reviews_on_push': True, 'require_code_owner_review': False,
                                   'require_last_push_approval': False, 'required_review_thread_resolution': True,
                                   'allowed_merge_methods': ['merge']}},
                                  {'type': 'required_status_checks', 'parameters': {'strict_required_status_checks_policy': True,
                                   'required_status_checks': [{'context': r.CONTEXT, 'integration_id': r.ACTIONS_APP}]}}]}
            return {'target': 'branch', 'enforcement': 'active',
                    'conditions': {'ref_name': {'include': ['refs/heads/main'], 'exclude': []}},
                    'bypass_actors': [{'actor_id': APP, 'actor_type': 'Integration', 'bypass_mode': 'pull_request'}],
                    'rules': [{'type': 'update', 'parameters': {'update_allows_fetch_and_merge': False}}]}
        if path == '/environments/' + r.ENVIRONMENT:
            return {'deployment_branch_policy': {'protected_branches': False, 'custom_branch_policies': True}}
        raise AssertionError(path)

    def page(self, path, key=None, **query):
        if path == '/pulls':
            return [copy.deepcopy(self.pr)]
        if path == '/actions/runs':
            return copy.deepcopy(self.runs)
        if path.startswith('/actions/runs/') and path.endswith('/jobs'):
            return copy.deepcopy(self.jobs[int(path.split('/')[3])])
        if path == '/rulesets':
            return [{'id': 4, 'name': 'CIOS main assurance'}, {'id': 5, 'name': 'CIOS main sole release actor'}]
        if path.endswith('/deployment-branch-policies'):
            return [{'name': '*' if self.bad_environment else 'main', 'type': 'branch'}]
        raise AssertionError(path)

    def receipt(self, rid, attempt):
        return copy.deepcopy(self.verdict)

    def merge(self, pr, sha):
        assert self.main == B and pr == N and sha == A
        self.merges += 1
        self.main = M
        self.pr.update(state='closed', merged=True, merge_commit_sha=M)
        if self.mutate_after_merge:
            self.runs[0]['conclusion'] = 'failure'
        return {'merged': True, 'sha': M}


class Render:
    def __init__(self):
        self.rows = [{'status': 'live', 'commit': {'id': B}, 'id': 'dep-base'}]
        self.writes = 0
        self.deploy_status = 'live'
        self.wrong_commit = False
        self.service_changed = False
        self.dup = False

    def service(self):
        r.require(not self.service_changed, 'Auto-deploy unexpectedly enabled')

    def deployments(self):
        return copy.deepcopy(self.rows)

    def deploy(self, sha):
        assert sha == M
        self.writes += 1
        self.rows[0]['status'] = 'deactivated'
        row = {'id': 'dep-merge', 'status': self.deploy_status, 'commit': {'id': B if self.wrong_commit else M}}
        self.rows.insert(0, row)
        return copy.deepcopy(row)

    def deployment(self, ident):
        assert ident == 'dep-merge'
        return copy.deepcopy(self.rows[0])


class Proof(unittest.TestCase):
    def setUp(self):
        self.gh, self.render = GitHub(), Render()
        self.intent = r.owner_request(ENV, EVENT)
        self.statuses = []
        self.probes = []
        self.no_network = patch.object(r, 'request', side_effect=AssertionError('network prohibited'))
        self.no_network.start()
        self.addCleanup(self.no_network.stop)
        orig = r.gate.wait_for
        self.wait = patch.object(r.gate, 'wait_for', side_effect=lambda check, _: orig(check, 0))
        self.wait.start()
        self.addCleanup(self.wait.stop)

    def perform(self):
        r.execute(self.gh, self.render, self.intent, MANIFEST, WORKFLOWS,
                  lambda state, **fields: self.statuses.append((state, fields)), APP,
                  probe=lambda sha: self.probes.append(sha) or ['isolated checks'], pause=lambda _: None)

    def blocks(self, *, merge=0, deploy=0):
        with self.assertRaises((r.Blocked, r.Pending)):
            self.perform()
        self.assertEqual((self.gh.merges, self.render.writes), (merge, deploy))
        self.assertFalse(any(s == 'live' for s, _ in self.statuses))

    def test_full_exact_release_and_duplicate_rejected(self):
        self.perform()
        self.assertEqual((self.gh.merges, self.render.writes, self.probes), (1, 1, [M]))
        self.assertEqual(self.statuses[-1][0], 'live')
        self.assertEqual(self.statuses[-1][1]['verified_production_sha'], M)
        self.statuses.clear()
        self.blocks(merge=1, deploy=1)

    def test_dry_run_is_no_write(self):
        self.intent['mode'] = 'dry-run'
        self.perform()
        self.assertEqual((self.gh.merges, self.render.writes, self.probes), (0, 0, []))
        self.assertEqual(self.statuses[-1][0], 'dry-run passed')

    def test_invalid_owner_wrong_ref_rerun_and_wrong_base(self):
        for field, value in [('GITHUB_ACTOR', 'someone'), ('GITHUB_ACTOR_ID', '8'), ('GITHUB_TRIGGERING_ACTOR', 'other'),
                             ('GITHUB_REF', 'refs/heads/untrusted'), ('GITHUB_RUN_ATTEMPT', '2'),
                             ('GITHUB_EVENT_NAME', 'pull_request'), ('GITHUB_REPOSITORY_ID', '3'), ('GITHUB_SHA', A)]:
            with self.subTest(field=field), self.assertRaises(r.Blocked):
                r.owner_request(dict(ENV, **{field: value}), EVENT)

    def test_failed_required(self):
        self.gh.runs[0]['conclusion'] = 'failure'
        self.blocks()

    def test_cancelled_required(self):
        self.gh.runs[0]['conclusion'] = 'cancelled'
        self.blocks()

    def test_missing_required(self):
        self.gh.runs.pop(0)
        self.blocks()

    def test_missing_job(self):
        self.gh.jobs[1].pop()
        self.blocks()

    def test_new_attempt_invalidates_receipt(self):
        self.gh.runs[0]['run_attempt'] = 2
        for j in self.gh.jobs[1]:
            j['run_attempt'] = 2
        self.blocks()

    def test_failed_gate(self):
        self.gh.runs[1]['conclusion'] = 'failure'
        self.blocks()

    def test_missing_gate(self):
        self.gh.runs.pop(1)
        self.blocks()

    def test_wrong_check_app(self):
        self.gh.check_app = 12
        self.blocks()

    def test_stale_gate_base(self):
        self.gh.verdict['base_sha'] = A
        self.blocks()

    def test_stale_gate_tree(self):
        self.gh.verdict['candidate_tree'] = A
        self.blocks()

    def test_gate_policy_changed(self):
        self.gh.verdict['required'] = []
        self.blocks()

    def test_changed_head(self):
        self.gh.pr['head']['sha'] = B
        self.blocks()

    def test_changed_main(self):
        self.gh.main = A
        self.blocks()

    def test_draft_blocked(self):
        self.gh.pr['draft'] = True
        self.blocks()

    def test_policy_files_rejected(self):
        for path in ['.github/workflows/gate.yml', 'tools/ci/release_gate_r1.json', 'tests/existing.py',
                     'requirements.txt', 'render.yaml', 'architecture/decisions/ADR.md']:
            self.gh.file_rows = [{'filename': path, 'status': 'modified'}]
            with self.subTest(path=path):
                self.blocks()

    def test_reviewed_modified_app_tests_same_owner_decision(self):
        self.gh.file_rows = [{'filename': 'tests/test_example.py', 'status': 'modified'}]
        self.blocks()
        self.intent['existing_test_changes_reviewed'] = True
        self.perform()
        self.assertEqual(self.render.writes, 1)

    def test_review_cannot_authorise_removal_or_ci_policy(self):
        self.intent['existing_test_changes_reviewed'] = True
        self.gh.file_rows = [{'filename': 'tests/test_example.py', 'status': 'removed'}]
        self.blocks()
        self.gh.file_rows = [{'filename': 'tests/ci/test_policy.py', 'status': 'modified'}]
        self.blocks()

    def test_rename_from_protected_rejected(self):
        self.gh.file_rows = [{'filename': 'innocent.py', 'previous_filename': '.github/workflows/gate.yml', 'status': 'renamed'}]
        self.blocks()

    def test_admin_bypass_rejected(self):
        self.gh.bad_rule = True
        self.blocks()

    def test_environment_branch_wildcard_rejected(self):
        self.gh.bad_environment = True
        self.blocks()

    def test_autodeploy_enabled_rejected(self):
        self.render.service_changed = True
        self.blocks()

    def test_live_base_differs(self):
        self.render.rows[0]['commit']['id'] = A
        self.blocks()

    def test_deployment_inflight_stops_before_merge(self):
        self.render.rows.append({'status': 'build_in_progress', 'id': 'dep-pending', 'commit': {'id': A}})
        self.blocks()

    def test_wrong_merge_tree_stops_before_deploy(self):
        self.gh.merge_tree = A
        self.blocks(merge=1)

    def test_wrong_merge_parent_stops_before_deploy(self):
        self.gh.parents = [A, B]
        self.blocks(merge=1)

    def test_changed_checks_after_merge_stops_before_deploy(self):
        self.gh.mutate_after_merge = True
        self.blocks(merge=1)

    def test_existing_deployment_same_commit_not_duplicated(self):
        self.render.rows.append({'status': 'build_failed', 'id': 'dep-old', 'commit': {'id': M}})
        self.blocks(merge=1)

    def test_deployment_fails_no_retry_no_rollback(self):
        self.render.deploy_status = 'build_failed'
        self.blocks(merge=1, deploy=1)
        self.blocks(merge=1, deploy=1)

    def test_deployment_wrong_sha(self):
        self.render.wrong_commit = True
        self.blocks(merge=1, deploy=1)

    def test_live_verification_failure(self):
        with patch.object(r, 'smoke', side_effect=r.Blocked('wrong runtime')):
            with self.assertRaises(r.Blocked):
                r.execute(self.gh, self.render, self.intent, MANIFEST, WORKFLOWS,
                          lambda *_a, **_k: None, APP, probe=r.smoke)
        self.assertEqual((self.gh.merges, self.render.writes), (1, 1))

    def test_probe_wrong_health_and_exact_sha(self):
        with patch.object(r, 'request', return_value=b'{"status":"unhealthy"}'), self.assertRaises(r.Blocked):
            r.smoke(M)
        with patch.object(r, 'request', side_effect=[b'{"status":"healthy","service":"flora"}',
                json.dumps({'service': 'flora', 'commit_sha': A, 'application_module': 'cios.applications.flora.web.app'}).encode()]), self.assertRaises(r.Blocked):
            r.smoke(M)


class TransportAndTriggerProof(unittest.TestCase):
    def test_metadata_events_are_not_validation_triggers_and_other_events_unchanged(self):
        root = Path(__file__).resolve().parents[2]
        flora = (root / '.github/workflows/flora-validation.yml').read_bytes()
        gate = (root / '.github/workflows/cios-release-gate-r1.yml').read_bytes()
        trigger = b'types: [opened, synchronize, reopened]'
        self.assertIn(trigger, flora)
        self.assertIn(trigger, gate)
        self.assertNotIn(b'ready_for_review', flora)
        self.assertNotIn(b'edited', flora.split(b'  push:')[0])
        self.assertEqual(hashlib.sha256(flora).hexdigest(), '4615ac7a764e2870c63314e7161473583ea372ef5b08a61e472c2c17835b11af')
        self.assertIn(b'8c841295bbe764bf0bfd69dd29ac9c540e5302c4d554c0a318266b8a407ec0b0',
                      (root / 'tests/flora_f2_owner_contract.py').read_bytes())
        self.assertIn(b'4615ac7a764e2870c63314e7161473583ea372ef5b08a61e472c2c17835b11af',
                      (root / 'tests/flora_f2_owner_contract.py').read_bytes())

    def test_artifact_exact_digest_and_contents(self):
        buf = io.BytesIO()
        with ZipFile(buf, 'w') as z:
            z.writestr('receipt.json', '{"passed":true}')
        raw = buf.getvalue()
        api = r.GitHub(r.REPO, 'fake')
        item = {'id': 1, 'name': 'cios-release-gate-2-1', 'expired': False,
                'size_in_bytes': len(raw), 'digest': 'sha256:' + hashlib.sha256(raw).hexdigest()}
        with patch.object(api, 'page', return_value=[item]), patch.object(r, 'request', return_value=raw):
            self.assertEqual(api.receipt(2, 1), {'passed': True})
        with patch.object(api, 'page', return_value=[dict(item, digest='sha256:wrong')]), patch.object(r, 'request', return_value=raw), self.assertRaises(r.Blocked):
            api.receipt(2, 1)

    def test_artifact_expired_or_missing_stops(self):
        api = r.GitHub(r.REPO, 'fake')
        for rows in ([], [{'name': 'cios-release-gate-2-1', 'expired': True}]):
            with patch.object(api, 'page', return_value=rows), self.assertRaises(r.Blocked):
                api.receipt(2, 1)

    def test_artifact_redirect_does_not_send_api_token(self):
        buf = io.BytesIO()
        with ZipFile(buf, 'w') as z:
            z.writestr('receipt.json', '{}')
        raw = buf.getvalue()
        api = r.GitHub(r.REPO, 'fake-token')
        row = {'id': 1, 'name': 'cios-release-gate-2-1', 'expired': False, 'size_in_bytes': len(raw),
               'digest': 'sha256:' + hashlib.sha256(raw).hexdigest()}
        redirect = HTTPError('https://api.github.com', 302, 'redirect', {'Location': 'https://example.blob.core.windows.net/signed'}, None)
        with patch.object(api, 'page', return_value=[row]), patch.object(r, 'request', side_effect=[redirect, raw]) as req:
            api.receipt(2, 1)
            self.assertEqual(req.call_args_list[0].kwargs['token'], 'fake-token')
            self.assertNotIn('token', req.call_args_list[1].kwargs)

    def test_absent_digest_blocks(self):
        buf = io.BytesIO()
        with ZipFile(buf, 'w') as z:
            z.writestr('receipt.json', '{}')
        raw = buf.getvalue()
        api = r.GitHub(r.REPO, 'fake')
        item = {'id': 1, 'name': 'cios-release-gate-2-1', 'expired': False, 'size_in_bytes': len(raw)}
        with patch.object(api, 'page', return_value=[item]), patch.object(r, 'request', return_value=raw), self.assertRaises(r.Blocked):
            api.receipt(2, 1)

    def test_render_post_is_exact_one_commit(self):
        render = r.Render('fake')
        with patch.object(r, 'request', return_value=b'{"id":"dep-a"}') as req:
            render.deploy(M)
            req.assert_called_once_with(f'https://api.render.com/v1/services/{r.SERVICE}/deploys',
                                        token='fake', method='POST', data={'commitId': M, 'clearCache': 'do_not_clear'})

    def test_render_actual_service_contract_and_config_drift(self):
        service = {'id': r.SERVICE, 'name': 'Flora - Current', 'repo': 'https://github.com/' + r.REPO,
                   'branch': 'main', 'autoDeploy': 'no', 'autoDeployTrigger': 'off',
                   'ownerId': 'tea-d91cjgrtqb8s73clr72g', 'environmentId': 'evm-d91d2b19rddc73c6n6pg',
                   'type': 'web_service', 'suspended': 'not_suspended',
                   'serviceDetails': {'url': r.ORIGIN, 'maintenanceMode': {'enabled': False},
                        'disk': {'id': 'dsk-dbo9i2mc6qcc73d1ci90', 'mountPath': '/var/data/flora', 'sizeGB': 10},
                        'plan': '0.5c-512mb', 'numInstances': 1, 'runtime': 'python',
                        'envSpecificDetails': {'buildCommand': 'pip install -r requirements.txt',
                            'startCommand': 'python -m cios.applications.flora.web.app'}}}
        render = r.Render('fake')
        with patch.object(render, 'get', return_value=service):
            self.assertEqual(render.service()['id'], r.SERVICE)
        service['serviceDetails']['disk']['sizeGB'] = 20
        with patch.object(render, 'get', return_value=service), self.assertRaises(r.Blocked):
            render.service()

    def test_live_probes_success_and_private_denial(self):
        health = b'{"status":"healthy","service":"flora"}'
        deployment = json.dumps({'service': 'flora', 'commit_sha': M,
            'application_module': 'cios.applications.flora.web.app',
            'pilot_import_mode': 'disabled-security-repair-01a',
            'privileged_access': 'disabled-security-repair-01a'}).encode()
        private = HTTPError(r.ORIGIN, 403, 'forbidden', {}, None)
        with patch.object(r, 'request', side_effect=[health, deployment] + [('<title>' + m + ' · Mundara</title>').encode() for _, m in r.SAFE_PROBES] + [private]) as req:
            proof = r.smoke(M)
            self.assertIn('private growth denied', proof)
            self.assertTrue(all(call.kwargs.get('method', 'GET') == 'GET' for call in req.call_args_list))


if __name__ == '__main__':
    unittest.main()
