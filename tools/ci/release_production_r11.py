"""Trusted-main-only release executor. No candidate code is imported or executed.
The only writes are one exact-head GitHub merge and one exact-commit Render deploy.
No retries of writes and no rollback. The isolated proof uses fake transports.
"""
from __future__ import annotations

import argparse
import base64
import hashlib
from html import unescape
import io
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import time
from datetime import datetime, timezone
from urllib.error import HTTPError
from urllib.parse import urlencode, urlsplit
from urllib.request import Request, HTTPRedirectHandler, build_opener
from zipfile import ZipFile

import release_gate_r1 as gate

REPO = 'rdidale-jpg/CIOS'
REPO_ID = 1283098632
OWNER = 'rdidale-jpg'
OWNER_ID = '297654141'
SERVICE = 'srv-d97unhbtqb8s739huf1g'
ORIGIN = 'https://flora-current.onrender.com'
CONTEXT = 'CIOS exact candidate release gate'
ACTIONS_APP = 15368  # Confirm against actual check-run source before enablement.
ENVIRONMENT = 'cios-production-release'
PENDING_DEPLOY = {'created', 'queued', 'build_in_progress', 'pre_deploy_in_progress', 'update_in_progress'}
FAILED_DEPLOY = {'build_failed', 'pre_deploy_failed', 'update_failed', 'canceled', 'deactivated'}
PROTECTED_PREFIXES = ('.github/', 'tools/ci/', 'tests/ci/', 'docs/product/flora-delivery-acceleration/',
                      'architecture/', 'knowledge-packs/')
PROTECTED_ROOTS = {'render.yaml', 'render.yml', 'pyproject.toml', 'pytest.ini', 'conftest.py',
                   'setup.cfg', 'tox.ini', 'Makefile', 'Dockerfile', 'CODEOWNERS', 'AGENTS.md'}
SAFE_PROBES = (('/', 'Mundara Today'), ('/mundara/uk', 'United Kingdom'),
               ('/mundara/uk/banking', 'UK Banking'), ('/mundara/uk/banking/lloyds?view=inside', 'Lloyds'),
               ('/mundara/uk/aviation', 'Commercial Aviation'), ('/mundara/uk/aviation/easyjet?view=inside', 'easyJet'))
MAX_RECEIPT = 2_000_000
require = gate.require
Blocked = gate.Blocked
Pending = gate.Pending


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def request(url, *, token=None, data=None, method='GET', limit=8_000_000, headers=None):
    """No automatic redirects (in particular, no credential forwarding)."""
    require(urlsplit(url).scheme == 'https' and bool(urlsplit(url).hostname), 'Non-HTTPS request refused')
    h = dict(headers or {})
    if token:
        h['Authorization'] = 'Bearer ' + token
    body = None if data is None else json.dumps(data).encode()
    if body is not None:
        h['Content-Type'] = 'application/json'
    req = Request(url, data=body, method=method, headers=h)
    with build_opener(NoRedirect()).open(req, timeout=30) as response:
        raw = response.read(limit + 1)
        require(len(raw) <= limit, 'HTTP response exceeds size limit')
        return raw


def gh_headers():
    return {'Accept': 'application/vnd.github+json', 'X-GitHub-Api-Version': '2022-11-28'}


class GitHub(gate.Api):
    def get(self, path, **query):
        url = self.prefix + path + ('?' + urlencode(query) if query else '')
        return json.loads(request(url, token=self.token, headers=gh_headers()))

    def merge(self, pr, sha):
        return json.loads(request(self.prefix + '/pulls/' + str(pr) + '/merge',
                                  token=self.token, headers=gh_headers(), method='PUT',
                                  data={'sha': sha, 'merge_method': 'merge'}))

    def receipt(self, run_id, attempt):
        artifacts = self.page(f'/actions/runs/{run_id}/artifacts', 'artifacts')
        name = f'cios-release-gate-{run_id}-{attempt}'
        rows = [a for a in artifacts if a['name'] == name]
        require(len(rows) == 1 and rows[0].get('expired') is False, 'Gate artifact absent, duplicate or expired')
        artifact = rows[0]
        require(0 < artifact['size_in_bytes'] <= MAX_RECEIPT, 'Gate artifact size invalid')
        url = self.prefix + f"/actions/artifacts/{artifact['id']}/zip"
        try:
            raw = request(url, token=self.token, headers=gh_headers(), limit=MAX_RECEIPT)
        except HTTPError as exc:
            require(exc.code in {301, 302, 303, 307, 308}, 'Gate artifact download failed')
            signed = exc.headers.get('Location', '')
            parsed = urlsplit(signed)
            host = parsed.hostname or ''
            require(parsed.scheme == 'https' and not parsed.username and not parsed.password and
                    (host.endswith('.blob.core.windows.net') or host.endswith('.actions.githubusercontent.com')),
                    'Unrecognised artifact storage redirect')
            raw = request(signed, limit=MAX_RECEIPT)  # no token or API headers
        digest = artifact.get('digest')
        require(digest == 'sha256:' + hashlib.sha256(raw).hexdigest(), 'Gate artifact digest absent or mismatched')
        with ZipFile(io.BytesIO(raw)) as archive:
            require(archive.namelist() == ['receipt.json'], 'Unexpected gate artifact contents')
            require(archive.getinfo('receipt.json').file_size <= MAX_RECEIPT, 'Gate receipt too large')
            return json.loads(archive.read('receipt.json'))


class Render:
    def __init__(self, token):
        self.token = token
        self.prefix = 'https://api.render.com/v1/services/' + SERVICE

    def get(self, path=''):
        return json.loads(request(self.prefix + path, token=self.token))

    def service(self):
        row = self.get()
        require(row.get('id') == SERVICE and row.get('name') == 'Flora - Current'
                and row.get('repo') == 'https://github.com/' + REPO and row.get('branch') == 'main'
                and row.get('autoDeploy') == 'no' and row.get('autoDeployTrigger') == 'off'
                and row.get('ownerId') == 'tea-d91cjgrtqb8s73clr72g'
                and row.get('environmentId') == 'evm-d91d2b19rddc73c6n6pg'
                and row.get('type') == 'web_service' and row.get('suspended') == 'not_suspended',
                'Render service identity, branch, auto-deploy or suspension differs')
        d = row['serviceDetails']
        require(d.get('url') == ORIGIN and d.get('maintenanceMode', {}).get('enabled') is False
                and d.get('disk', {}).get('id') == 'dsk-dbo9i2mc6qcc73d1ci90'
                and d['disk'].get('mountPath') == '/var/data/flora' and d['disk'].get('sizeGB') == 10
                and d.get('plan') == '0.5c-512mb' and d.get('numInstances') == 1
                and d.get('runtime') == 'python' and d.get('envSpecificDetails', {}).get('buildCommand') == 'pip install -r requirements.txt'
                and d.get('envSpecificDetails', {}).get('startCommand') == 'python -m cios.applications.flora.web.app',
                'Render runtime or persistent disk identity differs')
        return row

    def deployments(self):
        result, seen = [], set()
        cursor = ''
        for _ in range(20):
            rows = self.get('/deploys?' + urlencode({'limit': 100, **({'cursor': cursor} if cursor else {})}))
            require(isinstance(rows, list), 'Invalid Render deployment list')
            result.extend(row['deploy'] for row in rows)
            if len(rows) < 100:
                require(bool(result) and len({d['id'] for d in result}) == len(result), 'Deploy inventory ambiguous')
                return result
            cursor = rows[-1]['cursor']
            require(cursor and cursor not in seen, 'Render deploy cursor repeated')
            seen.add(cursor)
        raise Blocked('Deploy inventory exceeded bounded pagination; reconcile manually')

    def deploy(self, sha):
        return json.loads(request(self.prefix + '/deploys', token=self.token, method='POST',
                                  data={'commitId': sha, 'clearCache': 'do_not_clear'}))

    def deployment(self, ident):
        require(re.fullmatch(r'dep-[a-z0-9]+', ident), 'Invalid Render deploy ID')
        return self.get('/deploys/' + ident)


def sha_ok(value):
    return isinstance(value, str) and re.fullmatch(r'[0-9a-f]{40}', value) is not None


def owner_request(env, event):
    require(env.get('GITHUB_REPOSITORY') == REPO and env.get('GITHUB_REPOSITORY_ID') == str(REPO_ID)
            and env.get('GITHUB_EVENT_NAME') == 'workflow_dispatch' and env.get('GITHUB_REF') == 'refs/heads/main'
            and env.get('GITHUB_ACTOR') == OWNER and env.get('GITHUB_TRIGGERING_ACTOR') == OWNER
            and env.get('GITHUB_ACTOR_ID') == OWNER_ID and env.get('GITHUB_RUN_ATTEMPT') == '1',
            'Not a first-attempt owner dispatch of trusted main')
    inputs = event['inputs']
    number = inputs['pr_number']
    require(re.fullmatch(r'[1-9][0-9]{0,8}', number), 'Invalid PR number')
    sha, base, tree = (inputs[k] for k in ('candidate_sha', 'base_sha', 'candidate_tree'))
    require(all(sha_ok(x) for x in (sha, base, tree)) and sha != base
            and env.get('GITHUB_SHA') == base, 'Owner inputs or trusted main checkout SHA differ')
    require(inputs['mode'] in {'dry-run', 'release'}, 'Invalid release mode')
    return {'pr': int(number), 'sha': sha, 'base': base, 'tree': tree, 'mode': inputs['mode'],
            'owner': OWNER, 'name': 'PR #' + number,
            'existing_test_changes_reviewed': inputs.get('existing_test_changes_reviewed') == 'true'}


def policy_paths(rows, reviewed_tests=False):
    require(isinstance(rows, list) and len(rows) < 300, 'Compare file inventory may be truncated')
    paths = []
    for row in rows:
        require(row.get('status') in {'added', 'modified', 'removed', 'renamed', 'copied', 'changed'},
                'Unknown diff file status')
        for path in filter(None, (row.get('filename'), row.get('previous_filename'))):
            require(not path.startswith(PROTECTED_PREFIXES) and path not in PROTECTED_ROOTS
                    and not path.startswith('requirements')
                    and not path.endswith('/conftest.py')
                    and not (path.startswith('tests/') and row['status'] not in {'added', 'modified'}),
                    'Governed assurance/policy change requires separate reviewed bootstrap: ' + path)
            require(not (path.startswith('tests/') and row['status'] == 'modified') or reviewed_tests,
                    'Existing application test changed; exact-candidate test-equivalence review required: ' + path)
            paths.append(path)
    require(bool(paths), 'Empty or unavailable candidate diff')
    return paths


def main_at(api, sha):
    require(api.get('/branches/main')['commit']['sha'] == sha, 'Main changed')


def candidate(api, intent, manifest, workflows):
    n, sha, base, tree = (intent[k] for k in ('pr', 'sha', 'base', 'tree'))
    pr = api.get('/pulls/' + str(n))
    require(pr.get('draft') is False and pr.get('merged') is False, 'PR is draft or already merged')
    branch = pr['head']['ref']
    gate.candidate_matches(pr, REPO, n, sha, base, branch)
    require(pr['head']['repo']['id'] == REPO_ID and pr['base']['repo']['id'] == REPO_ID, 'Repository ID mismatch')
    main_at(api, base)
    commit = api.get('/git/commits/' + sha)
    require(commit['sha'] == sha and commit['tree']['sha'] == tree, 'Candidate tree changed')
    diff = api.get(f'/compare/{base}...{sha}', per_page=100, page=1)
    require(diff['merge_base_commit']['sha'] == base and diff['behind_by'] == 0
            and diff['status'] == 'ahead', 'Candidate does not integrate exact current base')
    paths = policy_paths(diff['files'], intent.get('existing_test_changes_reviewed', False))
    required = gate.required_workflows(manifest, paths, workflows)
    return pr, branch, required


def latest_gate(api, intent, pr, branch, manifest, required, checks):
    sha, base, tree, n = (intent[k] for k in ('sha', 'base', 'tree', 'pr'))
    runs = api.page('/actions/runs', 'workflow_runs', event='pull_request', head_sha=sha)
    rows = [r for r in runs if r.get('path') == manifest['gate'] and r.get('event') == 'pull_request'
            and r.get('head_sha') == sha and r.get('head_branch') == branch
            and (r.get('head_repository') or {}).get('full_name') == REPO
            and (r.get('repository') or {}).get('full_name') == REPO
            and r.get('created_at', '') >= pr['created_at']
            and (not r.get('pull_requests') or any(p.get('number') == n for p in r['pull_requests']))]
    if not rows:
        raise Pending('Missing candidate release-gate workflow')
    row = max(rows, key=lambda r: r['id'])
    if row.get('status') != 'completed':
        raise Pending('Candidate release-gate workflow pending')
    require(row.get('conclusion') == 'success', 'Candidate release gate did not succeed')
    rid, attempt = row['id'], row['run_attempt']
    jobs = api.page(f'/actions/runs/{rid}/attempts/{attempt}/jobs', 'jobs')
    require(len(jobs) == 1 and jobs[0].get('name') == CONTEXT and jobs[0].get('conclusion') == 'success'
            and jobs[0].get('status') == 'completed' and jobs[0].get('head_sha') == sha
            and jobs[0].get('run_id') == rid and jobs[0].get('run_attempt') == attempt, 'Gate job invalid')
    # GitHub Actions source is explicit, not merely a same-named status.
    check_url = jobs[0].get('check_run_url', '')
    match = re.fullmatch(r'https://api.github.com/repos/rdidale-jpg/CIOS/check-runs/([0-9]+)', check_url)
    require(match is not None, 'Gate check-run identity absent')
    check = api.get('/check-runs/' + match.group(1))
    require(check.get('app', {}).get('id') == ACTIONS_APP and check.get('name') == CONTEXT
            and check.get('conclusion') == 'success', 'Gate check source or verdict differs')
    receipt = api.receipt(rid, attempt)
    expected = {'version': 1, 'passed': True, 'mode': 'read-only', 'pr': n, 'candidate_sha': sha,
                'base_sha': base, 'candidate_tree': tree, 'repository': REPO, 'required': sorted(required)}
    require(receipt.get('passed') is True and all(receipt.get(k) == v for k, v in expected.items()), 'Gate receipt not bound to owner-approved candidate/base/tree/policy')
    require(receipt.get('checks') == checks, 'Gate receipt no longer matches latest assurance attempts')
    return {'run_id': rid, 'attempt': attempt, 'job_id': jobs[0]['id']}


def verify(api, intent, manifest, workflows):
    require(manifest.get('version') == 1, 'Unsupported trusted assurance manifest')
    pr, branch, required = candidate(api, intent, manifest, workflows)
    checks = gate.observe(api, manifest, required, repo=REPO, pr_number=intent['pr'],
                          sha=intent['sha'], base=intent['base'], branch=branch)
    verdict = latest_gate(api, intent, pr, branch, manifest, required, checks)
    return pr, branch, required, checks, verdict


def verify_after_merge(api, intent, pr, branch, manifest, required, checks, verdict):
    runs = api.page('/actions/runs', 'workflow_runs', event='pull_request', head_sha=intent['sha'])
    observed = gate.evaluate(runs, lambda rid, at: api.page(f'/actions/runs/{rid}/attempts/{at}/jobs', 'jobs'),
                             required, sha=intent['sha'], repo=REPO, number=intent['pr'], branch=branch,
                             created_at=pr['created_at'], manifest=manifest)
    require(observed == checks, 'Assurance run changed after merge; no deployment')
    require(latest_gate(api, intent, pr, branch, manifest, required, observed) == verdict,
            'Gate changed after merge; no deployment')


def rulesets(api, app_id):
    """Exact two-layer policy; reject absent/disabled/mismatched settings."""
    require(isinstance(app_id, int) and app_id > 0 and app_id != ACTIONS_APP, 'Dedicated release App ID required')
    refs = {'ref_name': {'include': ['refs/heads/main'], 'exclude': []}}
    expected = {
        'CIOS main assurance': ([], {
            'deletion': {}, 'non_fast_forward': {},
            'pull_request': {'required_approving_review_count': 0, 'dismiss_stale_reviews_on_push': True,
                             'require_code_owner_review': False, 'require_last_push_approval': False,
                             'required_review_thread_resolution': True, 'allowed_merge_methods': ['merge']},
            'required_status_checks': {'strict_required_status_checks_policy': True,
                                       'required_status_checks': [{'context': CONTEXT, 'integration_id': ACTIONS_APP}]}}),
        'CIOS main sole release actor': ([{'actor_id': app_id, 'actor_type': 'Integration', 'bypass_mode': 'pull_request'}],
                                       {'update': {'update_allows_fetch_and_merge': False}}),
    }
    rows = api.page('/rulesets')
    require(len(rows) == 2 and {r['name'] for r in rows} == set(expected), 'Unexpected ruleset inventory')
    for row in rows:
        d = api.get(f"/rulesets/{row['id']}")
        actors, rules = expected[row['name']]
        require(d.get('enforcement') == 'active' and d.get('target') == 'branch'
                and d.get('conditions') == refs and d.get('bypass_actors') == actors, 'Ruleset enforcement or bypass differs: ' + row['name'])
        actual = {r['type']: r.get('parameters') or {} for r in d['rules']}
        # Optional API defaults may be absent or explicit; only the non-bypass defaults are accepted.
        if 'required_status_checks' in actual:
            require(actual['required_status_checks'].pop('do_not_enforce_on_create', False) is False,
                    'Required checks have a create bypass')
        if 'pull_request' in actual:
            pr_rule = actual['pull_request']
            require(pr_rule.pop('required_reviewers', []) == []
                    and pr_rule.pop('require_extra_approval_for_unattributed_changes', False) is False
                    and pr_rule.pop('dismissal_restriction', {'enabled': False, 'allowed_actors': []})
                    == {'enabled': False, 'allowed_actors': []}, 'Unexpected pull-request rule parameters')
        require(actual == rules and len(actual) == len(d['rules']), 'Ruleset assurance differs: ' + row['name'])
    e = api.get('/environments/' + ENVIRONMENT)
    require(e.get('deployment_branch_policy') == {'protected_branches': False, 'custom_branch_policies': True},
            'Production environment not restricted to selected branches')
    branches = api.page('/environments/' + ENVIRONMENT + '/deployment-branch-policies', 'branch_policies')
    require(len(branches) == 1 and branches[0].get('name') == 'main' and branches[0].get('type') == 'branch',
            'Production environment allows refs other than main')


def live_base(render, sha):
    render.service()
    rows = render.deployments()
    require(all(r.get('status') in PENDING_DEPLOY | FAILED_DEPLOY | {'live'} for r in rows), 'Unknown Render deployment state')
    require(not any(r.get('status') in PENDING_DEPLOY for r in rows), 'Render deployment already in flight')
    live = [r for r in rows if r['status'] == 'live']
    require(len(live) == 1 and live[0].get('commit', {}).get('id') == sha, 'Live Render commit differs from expected main')
    return live[0]['id']


def verify_merge(api, intent, merged):
    require(merged.get('merged') is True and sha_ok(merged.get('sha')), 'Merge response is not a verified success')
    sha = merged['sha']
    main_at(api, sha)
    p = api.get('/pulls/' + str(intent['pr']))
    require(p.get('merged') is True and p.get('merge_commit_sha') == sha and p['head']['sha'] == intent['sha'],
            'Merged PR receipt differs')
    c = api.get('/git/commits/' + sha)
    require(c['sha'] == sha and c['tree']['sha'] == intent['tree']
            and [p['sha'] for p in c['parents']] == [intent['base'], intent['sha']],
            'Merge tree or exact parent identities differ')
    return sha


def smoke(sha):
    health = json.loads(request(ORIGIN + '/health'))
    require(health == {'status': 'healthy', 'service': 'flora'}, 'Flora health not healthy')
    deployment = json.loads(request(ORIGIN + '/deployment'))
    require(deployment.get('service') == 'flora' and deployment.get('commit_sha') == sha
            and deployment.get('application_module') == 'cios.applications.flora.web.app'
            and deployment.get('pilot_import_mode') == 'disabled-security-repair-01a'
            and deployment.get('privileged_access') == 'disabled-security-repair-01a',
            'Public runtime fingerprint differs from exact deployed commit')
    for path, marker in SAFE_PROBES:
        page = request(ORIGIN + path).decode()
        title = re.search(r'<title[^>]*>([^<]+)</title>', page, re.IGNORECASE)
        require(title is not None and marker.casefold() in unescape(title.group(1)).casefold(),
                'Public journey title missing or wrong: ' + path)
    try:
        request(ORIGIN + '/mundara/workspace/growth')
    except HTTPError as exc:
        require(exc.code == 403, 'Private journey returned unexpected status')
    else:
        raise Blocked('Unauthenticated private journey was not denied')
    return ['health', 'exact deployment SHA', *[p for p, _ in SAFE_PROBES], 'private growth denied']


def timings(api, checks, verdict):
    rows = []
    for evidence in [*checks.values(), verdict]:
        rid, attempt = evidence['run_id'], evidence['attempt']
        run = api.get(f'/actions/runs/{rid}')
        for job in api.page(f'/actions/runs/{rid}/attempts/{attempt}/jobs', 'jobs'):
            def stamp(value):
                return datetime.fromisoformat(value.replace('Z', '+00:00'))
            created, start, finish = (stamp(job[k]) for k in ('created_at', 'started_at', 'completed_at'))
            require(created <= start <= finish, 'Invalid job timing evidence')
            rows.append((job['name'], stamp(run['created_at']), created, start, finish))
    first = min(r[1] for r in rows)
    latest = max(r[4] for r in rows)
    bottleneck = max((r for r in rows if r[0] != CONTEXT), key=lambda r: r[4])
    return {'validation_elapsed_seconds': round((latest-first).total_seconds()),
            'runner_execution_seconds': round(sum((r[4]-r[3]).total_seconds() for r in rows)),
            'aggregate_job_queue_seconds': round(sum((r[3]-r[2]).total_seconds() for r in rows)),
            'critical_path_job': bottleneck[0], 'critical_path_job_queue_seconds': round((bottleneck[3]-bottleneck[2]).total_seconds()),
            'critical_path_job_execution_seconds': round((bottleneck[4]-bottleneck[3]).total_seconds())}


def execute(api, render, intent, manifest, workflows, status, app_id=None, *, probe=smoke, pause=time.sleep):
    """Use the same sequence in the isolated proof; never retry a write."""
    status('awaiting validation')
    proof = (gate.wait_for(lambda: verify(api, intent, manifest, workflows), 2400)
             if intent['mode'] == 'dry-run' else verify(api, intent, manifest, workflows))
    pr, branch, required, checks, verdict = proof
    status('validated', release_name=pr.get('title', intent['name']), checks=checks, gate=verdict, timings=timings(api, checks, verdict))
    if intent['mode'] == 'dry-run':
        status('dry-run passed', message='No merge, deploy or production authentication')
        return
    rulesets(api, app_id)
    base_deployment = live_base(render, intent['base'])
    status('validated', verified_base_deployment=base_deployment, observed_render_live_sha=intent['base'])
    # Re-read after governance/service inspection, immediately before the only merge write.
    require(verify(api, intent, manifest, workflows)[3:] == (checks, verdict), 'Assurance changed before merge')
    rulesets(api, app_id)
    status('merging')
    merged = api.merge(intent['pr'], intent['sha'])
    sha = verify_merge(api, intent, merged)
    status('merge verified', merge_sha=sha)
    verify_after_merge(api, intent, pr, branch, manifest, required, checks, verdict)
    live_base(render, intent['base'])
    main_at(api, sha)
    require(not any(d.get('commit', {}).get('id') == sha for d in render.deployments()),
            'Existing deployment for merge SHA; no duplicate POST')
    status('deploying')
    dep = render.deploy(sha)
    ident = dep.get('id', '')
    require(re.fullmatch(r'dep-[a-z0-9]+', ident) and dep.get('commit', {}).get('id') == sha,
            'Render deploy response does not identify requested commit; manual reconciliation')
    status('deploying', deployment_id=ident)
    deadline = time.monotonic() + 900
    while True:
        main_at(api, sha)
        render.service()
        row = render.deployment(ident)
        require(row.get('id') == ident and row.get('commit', {}).get('id') == sha, 'Render deployment identity changed')
        if row.get('status') == 'live':
            break
        require(row.get('status') in PENDING_DEPLOY, 'Render deployment blocked: ' + str(row.get('status')))
        require(time.monotonic() < deadline, 'Render deployment monitoring timed out; no retry or rollback')
        pause(15)
    require(live_base(render, sha) == ident, 'Unexpected live deploy ID')
    verify_after_merge(api, intent, pr, branch, manifest, required, checks, verdict)
    status('verifying live', observed_render_live_sha=sha)
    journeys = probe(sha)
    main_at(api, sha)
    require(live_base(render, sha) == ident, 'Production changed during live verification')
    status('live', verified_production_sha=sha, journeys=journeys)


def b64(raw):
    return base64.urlsafe_b64encode(raw).rstrip(b'=')


def installation_token(app_id, installation, pem):
    """One-repo, one-hour installation token. No admin/write-workflow permission."""
    require(app_id.isdecimal() and installation.isdecimal() and bool(pem), 'Missing release App credentials')
    now = int(time.time())
    header = b64(b'{"alg":"RS256","typ":"JWT"}')
    payload = b64(json.dumps({'iat': now - 60, 'exp': now + 540, 'iss': app_id}).encode())
    signing = header + b'.' + payload
    with tempfile.NamedTemporaryFile(mode='w') as key:
        key.write(pem)
        key.flush()
        signature = subprocess.check_output(['openssl', 'dgst', '-sha256', '-sign', key.name], input=signing)
    jwt = (signing + b'.' + b64(signature)).decode()
    permissions = {'contents': 'write', 'pull_requests': 'read', 'actions': 'read', 'checks': 'read', 'administration': 'read'}
    result = json.loads(request('https://api.github.com/app/installations/' + installation + '/access_tokens',
                                token=jwt, method='POST', headers=gh_headers(),
                                data={'repository_ids': [REPO_ID], 'permissions': permissions}))
    token = result.get('token')
    require(isinstance(token, str) and bool(token), 'Installation token unavailable')
    require(all(result['permissions'].get(k) == v for k, v in permissions.items()), 'Installation token permissions differ')
    print('::add-mask::' + token, flush=True)
    return token


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--phase', choices=['preflight', 'live'], required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    receipt = {'version': 1, 'state': 'blocked', 'run_id': os.environ.get('GITHUB_RUN_ID')}
    started = time.monotonic()

    def update(state, **fields):
        receipt.update(state=state, elapsed_seconds=round(time.monotonic()-started), **fields)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(receipt, indent=2) + '\n')
        print('Release status: ' + state, flush=True)

    try:
        intent = owner_request(os.environ, json.loads(Path(os.environ['GITHUB_EVENT_PATH']).read_text()))
        receipt.update(intent)
        require(gate.git('rev-parse', 'HEAD') == intent['base'], 'Trusted main checkout mismatch')
        manifest = json.loads(gate.MANIFEST.read_text())
        workflows = gate.git('ls-files', '.github/workflows/').splitlines()
        api = GitHub(REPO, os.environ['GH_TOKEN'])
        if args.phase == 'preflight':
            preflight = dict(intent, mode='dry-run')
            execute(api, None, preflight, manifest, workflows, update)
        else:
            require(intent['mode'] == 'release' and os.environ.get('RELEASE_ENABLED') == 'true',
                    'Production automation not explicitly enabled')
            app_id = os.environ['APP_ID']
            token = installation_token(app_id, os.environ['APP_INSTALLATION_ID'], os.environ['APP_PRIVATE_KEY'])
            try:
                execute(GitHub(REPO, token), Render(os.environ['RENDER_API_KEY']), intent, manifest, workflows, update, int(app_id))
            finally:
                # Best effort revocation; no retry of any release write.
                try:
                    request('https://api.github.com/installation/token', token=token, method='DELETE', headers=gh_headers())
                except (OSError, ValueError):
                    print('Installation token revocation unavailable; expires within one hour')
        code = 0
    except Exception as exc:
        # Never emit raw HTTP errors/URLs, signed redirect locations, or credential values.
        reason = str(exc) if isinstance(exc, (Blocked, Pending)) else type(exc).__name__
        update('blocked', reason=reason, prior_phase=receipt.get('state'), reconciliation_required=receipt.get('state') in
               {'merging', 'merge verified', 'deploying', 'verifying live'})
        code = 1
    summary = os.environ.get('GITHUB_STEP_SUMMARY')
    if summary:
        with open(summary, 'a') as out:
            out.write('## CIOS release receipt\n\n')
            out.write(' • '.join(str(receipt.get(k, '')) for k in ('name', 'state', 'elapsed_seconds')) + '\n\n')
            if 'timings' in receipt:
                out.write('Validation seconds: ' + str(receipt['timings']['validation_elapsed_seconds']) +
                          '; runner seconds: ' + str(receipt['timings']['runner_execution_seconds']) +
                          '; bottleneck: ' + receipt['timings']['critical_path_job'] + '\n\n')
            out.write('Completed assurance workflows: ' + str(len(receipt.get('checks', {}))) + '\n\n')
            out.write('See the JSON receipt artifact for exact candidate/base/tree, check and deployment identities.\n\n')
            if receipt.get('reason'):
                out.write('Blocked: ' + receipt['reason'].replace('\n', ' ') + '\n')
    return code


if __name__ == '__main__':
    raise SystemExit(main())
