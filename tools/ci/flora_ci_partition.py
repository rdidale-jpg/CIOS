"""R1 isolated execution partitions; original comparator and frozen baseline remain byte-identical."""
from __future__ import annotations
import argparse
import json
import os
from pathlib import Path
import re
import sqlite3
import subprocess
import sys
import xml.etree.ElementTree as ET

BASELINE = Path(__file__).with_name('flora-baseline-v1.json')


# Reuse the immutable approved comparator, signature and integrity implementation.
from flora_ci import compare, read_junit, integrity


PARTITIONS = ('core', 'security', 'extended')
CORE = frozenset(('aviation_twin', 'banking_explorer', 'commercial_assessment',
                  'domain', 'financial', 'legacy', 'multi_industry_integration',
                  'primary_enrichment', 'research_intelligence', 'sales_pipeline'))


def partition_suites(spec, partition):
    if partition == 'all':
        return set(spec['suites'])
    if partition == 'security':
        return {'security'} & set(spec['suites'])
    if partition == 'core':
        return CORE & set(spec['suites'])
    if partition == 'extended':
        return set(spec['suites']) - CORE - {'security'}
    raise ValueError('Unknown partition')


def profile_for(repo, profile='auto'):
    detected = '01b' if (repo/'docs/flora-runtime/security-repair-01b/01E-Bounded-Remediation-Evidence.json').exists() else '01a'
    if profile != 'auto' and profile != detected:
        raise ValueError('Profile does not match source boundary')
    return detected


def expected_integrity(profile):
    if profile == '01b':
        counts = {'hash-comparison.json': 52, '01c-integrity.json': 9,
                  '01d-integrity.json': 62, 'acceptance-integrity.json': 5, '01e-integrity.json': 18}
        return {'unchanged_comparisons': sum(counts.values()), 'counts': counts,
                'audit_chains': 15, 'audit_record_digests': 17, 'cleanup_audits': 1}
    return {'profile': '01A fail-closed tests assert rejection fingerprints; 01B journal/audit totals not applicable'}


def run(repo, output, profile='auto', partition='all'):
    baseline = json.loads(BASELINE.read_text())
    if baseline.get('version') != 1:
        raise ValueError('Unsupported baseline version')
    profile = profile_for(repo, profile)
    spec = baseline['profiles'][profile]
    found = sorted(str(p.relative_to(repo)) for p in (repo/'tests').glob('test_flora_security*.py'))
    if found != spec['security_modules']:
        raise ValueError('Security discovery differs from approved profile')
    if output.exists():
        raise ValueError('Use a new empty output directory; do not overwrite evidence')
    output.mkdir(parents=True)
    private = output/'private'
    private.mkdir()
    artifacts = output/'artifacts'
    artifacts.mkdir()
    result = {'baseline_version': 1, 'profile': profile, 'partition': partition, 'suites': {}, 'issues': [],
              'head_sha': subprocess.check_output(['git','rev-parse','HEAD'], cwd=repo, text=True).strip(),
              'runtime': sys.version.split()[0]}
    for ref in ['GITHUB_SHA', 'GITHUB_HEAD_REF', 'GITHUB_BASE_REF']:
        result[ref.lower()] = os.environ.get(ref, '')
    def execute(label, args, fixture=False):
        xml = private/(label+'.xml')
        env = dict(os.environ)
        env.update(FLORA_DATA_DIR=str(private/(label+'-data')), FLORA_PILOT_DIR=str(private/(label+'-data')),
                   FLORA_ENVIRONMENT='development', PYTHONPATH=str(repo), PYTHONDONTWRITEBYTECODE='1')
        # The hosted job supplies no secrets. Drop common provider/runtime
        # credentials as a further local guard; this is not an OS sandbox.
        for key in list(env):
            if key in {'GITHUB_TOKEN','GH_TOKEN','OPENAI_API_KEY','FLORA_SESSION_SECRET','FLORA_PILOT_SECRET'}:
                env.pop(key)
        command = [sys.executable,'-m','pytest','-q','--tb=short','--basetemp='+str(private/(label+'-tmp')),
                   '--junitxml='+str(xml)]
        if fixture:
            command += ['-o','usefixtures=verified_flora_test_authority']
        command += args
        with (private/(label+'.log')).open('w') as log:
            proc = subprocess.run(command, cwd=repo, env=env, stdout=log, stderr=subprocess.STDOUT)
        if proc.returncode not in (0,1):
            raise ValueError('Test infrastructure/collection failed: ' + label)
        cases = read_junit([xml], checkout_sha=result['head_sha'])
        if (proc.returncode == 0) != all(row['status'] != 'failed' for row in cases.values()):
            raise ValueError('Process/result mismatch: ' + label)
        return cases
    try:
        for name, suite in spec['suites'].items():
            if name not in partition_suites(spec, partition):
                continue
            cases = {}
            for index, selection in enumerate(suite['selections']):
                rows = execute(name+'-'+str(index), selection, fixture=suite.get('fixture',False))
                if set(rows) & set(cases):
                    raise ValueError('Duplicate selection')
                cases.update(rows)
            report = compare(suite['cases'], cases, strict=name=='security')
            result['suites'][name] = report
            result['issues'] += [{'suite':name,**r} for r in report['issues']]
            print(name, json.dumps(report['counts']), 'issues', len(report['issues']), flush=True)
        all_ids = [k for v in result['suites'].values() for k in v['cases']]
        if len(set(all_ids)) != len(all_ids):
            raise ValueError('Duplicate cross-suite identities')
        result['unique_ids'] = len(all_ids)
        if partition in ('all', 'security'):
            result['integrity'] = integrity(private) if profile == '01b' else expected_integrity(profile)
    except (ValueError,OSError,KeyError,ET.ParseError,sqlite3.Error) as exc:
        # Raw exceptions may contain paths/data. Safe class and stage only.
        result['issues'].append({'kind':'validation_error','error_type':type(exc).__name__})
        (private/'validator-error.txt').write_text(str(exc)+'\n')
    return write_report(result, artifacts)


def write_report(result, artifacts):
    profile = result['profile']
    result['passed'] = not result['issues']
    (artifacts/'summary.json').write_text(json.dumps(result,indent=2)+'\n')
    junit = ET.Element('testsuites')
    for name, report in result['suites'].items():
        suite = ET.SubElement(junit,'testsuite',name=name,tests=str(len(report['cases'])))
        for key,row in report['cases'].items():
            node = ET.SubElement(suite,'testcase',classname=key.split('::')[0],name=key.split('::',1)[1])
            if row['status']=='failed': ET.SubElement(node,'failure',message='Reported inherited or unexpected failure; consult sanitized summary')
            if row['status']=='skipped': ET.SubElement(node,'skipped',message='Reported retained-input skip; consult sanitized summary')
    ET.ElementTree(junit).write(artifacts/'results.xml',encoding='unicode')
    markdown = '# FLORA validation\n\nProfile: '+profile+'; gate: '+('PASS' if result['passed'] else 'FAIL')+'\n\n'
    markdown += '\n'.join('- '+name+': '+json.dumps(v['counts']) for name,v in result['suites'].items())+'\n'
    (artifacts/'summary.md').write_text(markdown)
    print(markdown,flush=True)
    return 0 if result['passed'] else 1


def aggregate(repo, output, inputs):
    """Recheck the approved baseline against independent, SHA-bound shard receipts."""
    baseline = json.loads(BASELINE.read_text())
    if baseline.get('version') != 1:
        raise ValueError('Unsupported baseline version')
    profile = profile_for(repo)
    spec = baseline['profiles'][profile]
    sha = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=repo, text=True).strip()
    found = sorted(str(p.relative_to(repo)) for p in (repo/'tests').glob('test_flora_security*.py'))
    if found != spec['security_modules']:
        raise ValueError('Security discovery differs from approved profile')
    result = {'baseline_version': 1, 'profile': profile, 'partition': 'all',
              'head_sha': sha, 'runtime': sys.version.split()[0], 'suites': {}, 'issues': []}
    if set(inputs) != set(PARTITIONS) or not re.fullmatch(r'[0-9a-f]{40}', sha):
        raise ValueError('Missing/extra partitions or invalid SHA')
    if output.exists():
        raise ValueError('Use a new empty output directory')
    artifacts = output/'artifacts'
    artifacts.mkdir(parents=True)
    for group in PARTITIONS:
        report = json.loads(inputs[group].read_text())
        wanted = partition_suites(spec, group)
        if (report.get('partition') != group or report.get('head_sha') != sha
                or report.get('profile') != profile or report.get('baseline_version') != 1
                or report.get('passed') is not True or report.get('issues') != []
                or set(report.get('suites', {})) != wanted):
            raise ValueError('Invalid/missing shard receipt: ' + group)
        if group == 'security':
            if report.get('integrity') != expected_integrity(profile):
                raise ValueError('Missing or changed security integrity receipt')
            result['integrity'] = report['integrity']
        elif 'integrity' in report:
            raise ValueError('Unexpected integrity receipt: ' + group)
        ids = []
        for name in sorted(wanted):
            if name in result['suites']:
                raise ValueError('Duplicate suite')
            row = report['suites'][name]
            checked = compare(spec['suites'][name]['cases'], row['cases'], strict=name == 'security')
            if checked != row or checked['issues']:
                raise ValueError('Comparison receipt mismatch: ' + name)
            result['suites'][name] = checked
            ids.extend(row['cases'])
        if len(set(ids)) != len(ids) or report.get('unique_ids') != len(ids):
            raise ValueError('Shard test identity mismatch')
    all_ids = [k for v in result['suites'].values() for k in v['cases']]
    if set(result['suites']) != set(spec['suites']) or len(all_ids) != len(set(all_ids)):
        raise ValueError('Missing or duplicate cross-suite identities')
    result['unique_ids'] = len(all_ids)
    return write_report(result, artifacts)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo',type=Path,default=Path.cwd())
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--profile',choices=['auto','01a','01b'],default='auto')
    parser.add_argument('--partition', choices=('all', *PARTITIONS), default='all')
    parser.add_argument('--aggregate', type=Path, help='Directory of three downloaded shard receipts')
    args=parser.parse_args()
    try:
        if args.aggregate:
            if args.partition != 'all' or args.profile != 'auto':
                raise ValueError('Aggregate requires all partitions and auto profile')
            return aggregate(args.repo.resolve(), args.output.resolve(),
                             {p: args.aggregate / p / 'summary.json' for p in PARTITIONS})
        return run(args.repo.resolve(),args.output.resolve(),args.profile,args.partition)
    except (ValueError,OSError,KeyError,json.JSONDecodeError) as exc:
        print('FLORA CI preflight failed:',type(exc).__name__,file=sys.stderr)
        return 1


if __name__=='__main__':
    raise SystemExit(main())
