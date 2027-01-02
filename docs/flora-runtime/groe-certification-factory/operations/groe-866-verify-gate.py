import json,hashlib,urllib.request,concurrent.futures,zipfile,pathlib,base64
B='https://api.github.com/repos/rdidale-jpg/CIOS'
HEAD='2360cd994b79e56783aa2dbd7c1a013d2e58395e';BASE='d2020ec7555f55a96ffe81861b2c459faafb3988';TREE='850c71a07e8a1d8756447d2b3d7679eb6ea7246e';BRANCH='codex/groe-independent-lanes-recovery-20270102';GATE=53317476363
import sys
MERGE=sys.argv[1] if len(sys.argv)>1 else None
def get(p):
 return json.load(urllib.request.urlopen(urllib.request.Request(B+p,headers={'User-Agent':'CIOS-release-verification','Accept':'application/vnd.github+json'}),timeout=25))
def exact():
 p=get('/pulls/866');assert p['head']['sha']==HEAD and p['head']['ref']==BRANCH and p['base']['ref']=='main' and p['head']['repo']['full_name']==p['base']['repo']['full_name']=='rdidale-jpg/CIOS'
 if MERGE:
  assert p['merged'] and p['merge_commit_sha']==MERGE and get('/branches/main')['commit']['sha']==MERGE
  c=get('/git/commits/'+MERGE);assert [x['sha'] for x in c['parents']]==[BASE,HEAD] and c['tree']['sha']==TREE
 else:
  assert not p['merged'] and p['state']=='open' and not p['draft'] and p['base']['sha']==BASE and get('/branches/main')['commit']['sha']==BASE
 assert get('/git/commits/'+HEAD)['tree']['sha']==TREE
 return p
p=exact()
for path in ['tools/ci/release_gate_r1.py','tools/ci/release_gate_r1.json','.github/workflows/cios-release-gate-r1.yml']:
 old=get('/contents/'+path+'?ref='+BASE);new=get('/contents/'+path+'?ref='+HEAD);assert old['sha']==new['sha']
 if path.endswith('.json'): manifest=json.loads(base64.b64decode(old['content']))
required=manifest['required'];assert len(required)==16 and sum(map(len,required.values()))==29
def snapshot():
 r=get('/actions/runs?event=pull_request&head_sha='+HEAD+'&per_page=100')
 assert r['total_count']==17 and len(r['workflow_runs'])==17
 runs={x['path']:x for x in r['workflow_runs']};assert len(runs)==17 and set(runs)==set(required)|{manifest['gate']}
 assert runs[manifest['gate']]['id']==GATE
 for x in runs.values():
  assert x['head_sha']==HEAD and x['event']=='pull_request' and x['head_branch']==BRANCH and x['status']=='completed' and x['conclusion']=='success' and x['repository']['full_name']=='rdidale-jpg/CIOS' and x['head_repository']['full_name']=='rdidale-jpg/CIOS' and (not x['pull_requests'] or any(y['number']==866 for y in x['pull_requests']))
 def jobs(k):
  run=runs[k];j=get('/actions/runs/'+str(run['id'])+'/attempts/'+str(run['run_attempt'])+'/jobs?per_page=100');names=required.get(k,['CIOS exact candidate release gate'])
  assert j['total_count']==len(names) and len(j['jobs'])==len(names) and {x['name'] for x in j['jobs']}==set(names)
  for x in j['jobs']:assert x['run_id']==run['id'] and x['run_attempt']==run['run_attempt'] and x['head_sha']==HEAD and x['status']=='completed' and x['conclusion']=='success'
  return k,{'run_id':run['id'],'attempt':run['run_attempt'],'jobs':[{'id':x['id'],'name':x['name'],'conclusion':x['conclusion']} for x in j['jobs']]}
 with concurrent.futures.ThreadPoolExecutor(max_workers=8) as e: out=dict(e.map(jobs,runs))
 return out
checks=snapshot();assert sum(len(x['jobs']) for x in checks.values())==30
artifact=get('/actions/runs/'+str(GATE)+'/artifacts?per_page=100');a=[v for v in artifact['artifacts'] if v['name']==f'cios-release-gate-{GATE}-{checks[manifest["gate"]]["attempt"]}' and not v['expired']];assert len(a)==1;a=a[0]
raw=pathlib.Path('/tmp/groe-866-r1-gate.zip').read_bytes();assert 'sha256:'+hashlib.sha256(raw).hexdigest()==a['digest']
with zipfile.ZipFile('/tmp/groe-866-r1-gate.zip') as z:
 assert z.namelist()==['receipt.json'];receipt=json.loads(z.read('receipt.json'))
assert receipt['version']==1 and receipt['passed'] is True and receipt['mode']=='read-only' and receipt['pr']==866 and receipt['repository']=='rdidale-jpg/CIOS' and receipt['candidate_sha']==HEAD and receipt['base_sha']==BASE and receipt['candidate_tree']==TREE and set(receipt['required'])==set(required)
assert receipt['checks']=={k:v for k,v in checks.items() if k!=manifest['gate']}
exact()
print('VERIFIED',json.dumps({'pr':866,'merge':MERGE,'tree':TREE,'workflows':len(checks),'jobs':sum(len(x['jobs']) for x in checks.values()),'gate':GATE,'artifact':a['id'],'digest':a['digest']}))
