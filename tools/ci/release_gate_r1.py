"""Read-only SHA-bound release candidate gate. Never merges or deploys."""
from __future__ import annotations
import argparse
import fnmatch
import json
import os
from pathlib import Path
import re
import subprocess
import time
from urllib.parse import urlencode
from urllib.request import Request, urlopen

MANIFEST = Path(__file__).with_suffix('.json')


class Blocked(ValueError):
    pass


class Pending(ValueError):
    pass


def require(ok, reason):
    if not ok:
        raise Blocked(reason)


def git(*args):
    return subprocess.check_output(['git', *args], text=True).strip()


def required_workflows(manifest, paths, workflows):
    required = dict(manifest['required'])
    conditional = manifest['conditional']
    known = set(required) | set(conditional) | set(manifest['excluded']) | {manifest['gate']}
    require(set(workflows) == known, 'Workflow inventory changed; review manifest before release')
    # The recorded patterns are positive only. fnmatch intentionally overmatches
    # '*' across directories: ambiguity blocks rather than silently skips a check.
    for path, entry in conditional.items():
        if any(fnmatch.fnmatchcase(changed, pattern)
               for changed in paths for pattern in entry['paths']):
            required[path] = entry['jobs']
    return required


def candidate_matches(pr, repo, number, sha, base, branch):
    require(pr.get('number') == number and pr.get('state') == 'open', 'PR no longer open')
    head, target = pr['head'], pr['base']
    require(head['sha'] == sha and head['ref'] == branch and head['repo']['full_name'] == repo,
            'Candidate SHA, branch or repository changed')
    require(target['sha'] == base and target['ref'] == 'main' and target['repo']['full_name'] == repo,
            'Base SHA, branch or repository changed')


def evaluate(runs, jobs_for, required, *, sha, repo, number, branch, created_at, manifest):
    """Evaluate latest PR runs only; stale, missing and non-successful jobs cannot pass."""
    relevant = {}
    for run in runs:
        if (run.get('event') != 'pull_request' or run.get('head_sha') != sha
                or run.get('head_branch') != branch
                or (run.get('head_repository') or {}).get('full_name') != repo
                or (run.get('repository') or {}).get('full_name') != repo
                or run.get('created_at', '') < created_at):
            continue
        associations = run.get('pull_requests', [])
        if associations and not any(p.get('number') == number for p in associations):
            continue
        path = run.get('path')
        if path == manifest['gate']:
            continue
        # If a conditional workflow did run, it must succeed even when no
        # recorded path matched. New unclassified PR workflows block.
        require(path in required or path in manifest['conditional'],
                'Unclassified PR workflow run: ' + str(path))
        if path not in relevant or run['id'] > relevant[path]['id']:
            relevant[path] = run
    expected = dict(required)
    for path in relevant:
        if path not in expected:
            expected[path] = manifest['conditional'][path]['jobs']
    evidence, waiting = {}, []
    # Check workflow statuses before opening job listings; avoids spending API
    # quota repeatedly on already-green workflows while the long shards run.
    for path, names in sorted(expected.items()):
        run = relevant.get(path)
        if run is None:
            waiting.append('missing workflow ' + path)
            continue
        if run.get('status') != 'completed':
            waiting.append('pending workflow ' + path)
            continue
        require(run.get('conclusion') == 'success', 'Workflow not successful: ' + path + ': ' + str(run.get('conclusion')))
    if waiting:
        raise Pending('; '.join(waiting))
    for path, names in sorted(expected.items()):
        run = relevant[path]
        attempt = run.get('run_attempt')
        require(isinstance(attempt, int) and attempt > 0, 'Missing workflow attempt')
        jobs = jobs_for(run['id'], attempt)
        require(len(jobs) == len(names) and {j.get('name') for j in jobs} == set(names),
                'Missing, duplicate or changed job inventory: ' + path)
        for j in jobs:
            require(j.get('run_id') == run['id'] and j.get('run_attempt') == attempt
                    and j.get('head_sha') == sha and j.get('status') == 'completed'
                    and j.get('conclusion') == 'success',
                    'Job not successful for exact candidate/attempt: ' + path + ': ' + str(j.get('name')))
        evidence[path] = {'run_id': run['id'], 'attempt': attempt,
                          'jobs': [{'id': j['id'], 'name': j['name'], 'conclusion': j['conclusion']} for j in jobs]}
    return evidence


class Api:
    def __init__(self, repo, token):
        self.prefix = 'https://api.github.com/repos/' + repo
        self.token = token

    def get(self, path, **query):
        url = self.prefix + path + ('?' + urlencode(query) if query else '')
        request = Request(url, headers={'Authorization': 'Bearer ' + self.token,
                          'Accept': 'application/vnd.github+json',
                          'X-GitHub-Api-Version': '2022-11-28'})
        with urlopen(request, timeout=30) as response:
            return json.load(response)

    def page(self, path, key=None, **query):
        result = []
        for page in range(1, 11):
            data = self.get(path, per_page=100, page=page, **query)
            rows = data[key] if key else data
            require(isinstance(rows, list), 'Invalid API list response')
            result.extend(rows)
            if len(rows) < 100:
                if key:
                    require(len(result) == data['total_count'], 'Truncated or changed API result')
                return result
        raise Blocked('API pagination limit; cannot establish complete check inventory')


def observe(api, manifest, required, *, repo, pr_number, sha, base, branch):
    pr = api.get('/pulls/' + str(pr_number))
    candidate_matches(pr, repo, pr_number, sha, base, branch)
    require(api.get('/branches/main')['commit']['sha'] == base, 'Main advanced; retest integrated candidate')
    # GitHub may return an empty pull_requests array on workflow runs.
    # Require a unique open same-repo PR using this head branch.
    matches = api.page('/pulls', state='open', head=repo.split('/')[0] + ':' + branch)
    require([p['number'] for p in matches] == [pr_number], 'Ambiguous candidate PR')
    runs = api.page('/actions/runs', 'workflow_runs', event='pull_request', head_sha=sha)
    evidence = evaluate(runs, lambda run_id, attempt: api.page(
        '/actions/runs/' + str(run_id) + '/attempts/' + str(attempt) + '/jobs', 'jobs'),
        required, sha=sha, repo=repo, number=pr_number, branch=branch,
        created_at=pr['created_at'], manifest=manifest)
    latest = api.page('/actions/runs', 'workflow_runs', event='pull_request', head_sha=sha)
    confirmed = evaluate(latest, lambda run_id, attempt: api.page(
        '/actions/runs/' + str(run_id) + '/attempts/' + str(attempt) + '/jobs', 'jobs'),
        required, sha=sha, repo=repo, number=pr_number, branch=branch,
        created_at=pr['created_at'], manifest=manifest)
    require(evidence == confirmed, 'Latest run or attempt changed during observation')
    # Re-read authority after the checks. A release executor must repeat this
    # and confirm the latest attempt IDs immediately before performing a merge.
    candidate_matches(api.get('/pulls/' + str(pr_number)), repo, pr_number, sha, base, branch)
    require(api.get('/branches/main')['commit']['sha'] == base, 'Main advanced during gate')
    return evidence


def wait_for(check, seconds):
    deadline = time.monotonic() + max(0, min(seconds, 5100))
    while True:
        try:
            return check()
        except Pending as exc:
            if time.monotonic() >= deadline:
                raise Blocked('Wait expired: ' + str(exc))
            print(str(exc), flush=True)
            time.sleep(min(30, max(0, deadline - time.monotonic())))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--wait-seconds', type=int, default=0)
    args = parser.parse_args()
    receipt = {'version': 1, 'passed': False, 'mode': 'read-only'}
    try:
        event = json.loads(Path(os.environ['GITHUB_EVENT_PATH']).read_text())
        pr = event['pull_request']
        repo = os.environ['GITHUB_REPOSITORY']
        number, sha, base, branch = pr['number'], pr['head']['sha'], pr['base']['sha'], pr['head']['ref']
        receipt.update(pr=number, candidate_sha=sha, base_sha=base, repository=repo)
        require(re.fullmatch(r'[0-9a-f]{40}', sha) and re.fullmatch(r'[0-9a-f]{40}', base), 'Invalid SHA')
        candidate_matches(pr, repo, number, sha, base, branch)
        require(git('rev-parse', 'HEAD') == sha, 'Checkout SHA mismatch')
        require(subprocess.run(['git', 'merge-base', '--is-ancestor', base, sha]).returncode == 0,
                'Candidate does not contain current base; update and retest')
        receipt['candidate_tree'] = git('rev-parse', 'HEAD^{tree}')
        manifest = json.loads(MANIFEST.read_text())
        require(manifest['version'] == 1, 'Unsupported gate manifest version')
        paths = git('diff', '--name-only', '-z', '--no-renames', base, sha).split('\0')
        workflows = git('ls-files', '.github/workflows/').splitlines()
        required = required_workflows(manifest, paths, workflows)
        receipt['required'] = sorted(required)
        api = Api(repo, os.environ['GH_TOKEN'])
        receipt['checks'] = wait_for(lambda: observe(api, manifest, required,
            repo=repo, pr_number=number, sha=sha, base=base, branch=branch), args.wait_seconds)
        receipt['passed'] = True
        print('Exact candidate gate: PASS (read-only; not merge or deployment approval)')
    except (Blocked, KeyError, OSError, ValueError, subprocess.SubprocessError) as exc:
        receipt['error'] = str(exc) if isinstance(exc, Blocked) else type(exc).__name__
        print('Exact candidate gate: BLOCKED:', receipt['error'])
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(receipt, indent=2) + '\n')
    return 0 if receipt['passed'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
