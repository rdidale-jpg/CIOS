"""Read-only Dot checkpoint reconciliation. Not a Source or runtime writer.

Inputs are explicit, immutable checkout directories supplied by the operator.
Outputs are review artifacts (stdout/files), never live state. Comparing
document pins cannot establish claim equivalence, current owner lifecycle,
legal subject identity, or publication. Candidate data never enters runtime.
"""
import argparse
import ast
import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

HEX = re.compile(r'[0-9a-f]{64}\Z')
SHA = re.compile(r'[0-9a-f]{40}\Z')
RUN = re.compile(r'(?:run-|wave-)(\d\d)')
# Exact reviewed reuse only. Whole-record fingerprint is populated in the
# immutable review decision and must match on every future comparison.
REUSE = {
    'DOT09-HCTX': ('/mundara/uk/banking/hsbc-uk', 'r31-hsbc-adoption',
                  'e3b601b52275a3ea888b76357d80df5133115b9519c7f991bc6352b6a9c3ad31'),
    'TEL6-O035': ('/mundara/uk/telecommunications/bt', 'bt-h127-service-revenue',
                  'bb1bf3c2d3a921300e0762cab6725bc8d7299cdd88c02c241f9fdfa4c11fbc16'),
}

def digest(obj):
    return hashlib.sha256(json.dumps(obj, ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def blob(path):
    data=path.read_bytes()
    return hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()

def read(path):
    return json.loads(path.read_text(encoding='utf-8'))

def run_number(name):
    match=RUN.search(name)
    return int(match[1]) if match else 1

def pair(s):
    url = next((s.get(k) for k in ('original_locator','original_url','requested_url','url','source_url') if isinstance(s.get(k),str) and s[k].startswith('https://')), None)
    rev = next((s.get(k) for k in ('sha256','original_sha256','original_digest') if isinstance(s.get(k),str) and HEX.fullmatch(s[k])), None)
    return (url,rev) if url and rev else None

def pins(main):
    """Static source references, not live current decisions."""
    flora=main/'cios/applications/flora'
    pairs=set()
    for f in sorted(flora.glob('mundara_*.py')):
        for node in ast.walk(ast.parse(f.read_text(encoding='utf-8'))):
            if not isinstance(node,(ast.Tuple,ast.List)):
                continue
            try: v=ast.literal_eval(node)
            except (ValueError,TypeError,SyntaxError): continue
            if not isinstance(v,(tuple,list)): continue
            if len(v)==9 and isinstance(v[1],str) and v[1].startswith('https://') and isinstance(v[6],str) and HEX.fullmatch(v[6]):
                pairs.add((v[1],v[6]))
            elif f.name=='mundara_banking_research.py' and len(v)==7 and isinstance(v[5],str) and v[5].startswith('https://') and isinstance(v[6],str) and HEX.fullmatch(v[6]):
                pairs.add((v[5],v[6]))
    bundle=read(flora/'research_intelligence/mundara_public_revisions.json')['revisions']
    current={(r['url'],r['sha256']) for r in bundle if r.get('lifecycle')=='current'}
    return pairs,current

def manifest_indexes(dot):
    indexes=defaultdict(lambda:defaultdict(set))
    manifests=[]
    for p in sorted(dot.glob('*.json')):
        name=p.name
        if not ('source-manifest' in name or 'wave-02-aviation-observations' in name or name in ('banking-economic-candidates.json','gsi-financial-candidates.json')):
            continue
        x=read(p); run=run_number(name)
        rows=next((x[k] for k in ('sources','source_records','source_identity_records','records') if isinstance(x.get(k),list)),[])
        idx=indexes[run]
        for row in rows:
            pp=pair(row)
            if not pp: continue
            for key in ('id','document_id','source_identity'):
                if row.get(key): idx[str(row[key])].add((pp,name))
        for alias,identity in x.get('source_alias_to_identity',{}).items():
            if isinstance(identity,str): idx[alias].update(idx.get(identity,set()))
        manifests.append(name)
    return indexes, manifests

def reference_ids(record):
    refs=set()
    for k in ('source_id','source','source_ids','sources','source_refs','source_identity_refs','related_source_ids','exact_source_refs'):
        v=record.get(k,[])
        if not isinstance(v,list):v=[v]
        for item in v:
            if isinstance(item,str) and item: refs.add(item)
            elif isinstance(item,dict):
                # Prefer stable manifest identity over local alias when supplied.
                ident=next((item.get(k) for k in ('identity','source_identity','source_id','id','alias') if isinstance(item.get(k),str)),None)
                if ident:refs.add(ident)
    return sorted(refs)

def status(r):
    s=str(next((r[k] for k in ('group_disposition','newness','novelty','research_status','research_class','classification','status') if r.get(k)), '')).lower()
    if 'corroboration_or_merged' in s: return 'alias_or_corroboration'
    if 'held_only' in s or s.startswith('held') or 'held_candidate_not_usable' in s or 'held_research' in s: return 'held'
    if 'partial' in s and 'held' in s: return 'partial_hold'
    if 'context' in s or 'revalidation' in s: return 'retained_context'
    if 'web-only' in s or 'web-rendered' in s: return 'hold_capture'
    return 'candidate'

def source_class(pp, static, bundle):
    if pp in static and pp in bundle: return 'static_and_bundled_current'
    if pp in static: return 'static_exact_owner_current_unknown'
    if pp in bundle: return 'bundle_only_exact'
    if any(url==pp[0] for url,_ in static|bundle): return 'changed_literal_locator_revision'
    return 'no_exact_main_static_pin'

def entries(dot):
    for p in sorted(dot.glob('*observations.json')):
        x=read(p)
        rows=x.get('observations',x.get('records',[]))
        for row in rows:
            yield p,row,str(row['id'])
    # Wave 1 uses heterogeneous series and prose, not one group schema. Preserve
    # each structured series with a stable metric/source/locator key.
    p=dot/'banking-economic-candidates.json'
    for row in read(p)['sources']:
        yield p,{**row,'source_id':row['id'],'scope':row.get('reporting_scope'),'profile':'Banking industry'},row['id']
    p=dot/'gsi-financial-candidates.json'
    for row in read(p)['series']:
        key='GSI-SERIES-'+digest([row['metric'],row.get('source'),row.get('locator')])[:16]
        yield p,{**row,'profile':'Goldman Sachs International legal entity','scope':'GSI legal entity only','status':'held_legal_vs_uk_operations'},key

def reconcile(dot, main, review):
    static,bundle=pins(main)
    idx,manifests=manifest_indexes(dot)
    seen=set(); source_index={}; out=[]
    for p,r,key in entries(dot):
        if key in seen: raise ValueError('duplicate candidate identity: '+key)
        seen.add(key)
        run=run_number(p.name); ids=reference_ids(r)
        references=[]; categories=[]; unresolved=[]
        for ident in ids:
            options=idx[run].get(ident,set())
            # Never resolve the same alias across different runs by name.
            pairs={x for x,_ in options}
            if len(pairs)!=1:
                unresolved.append(ident);continue
            pp=next(iter(pairs)); source_key=digest(pp)
            cat=source_class(pp,static,bundle)
            source_index[source_key]={'locator_sha256':hashlib.sha256(pp[0].encode()).hexdigest(),
                'original_revision':pp[1],'static_disposition':cat,
                'effective_owner_lifecycle':'not established by static review'}
            references.append({'alias':ident,'source_key':source_key,'manifests':sorted({name for _,name in options})})
            categories.append(cat)
        st=status(r)
        # Only exact record and exact source pin previously reviewed; a
        # changing record or missing source returns to review, never upgrades.
        approved=review.get(key)
        target=REUSE.get(key)
        fp=digest(r)
        exact=False
        if approved and target and fp==approved.get('record_sha256') and len(references)==1 and not unresolved and source_index[references[0]['source_key']]['original_revision']==target[2] and source_index[references[0]['source_key']]['locator_sha256']==approved.get('locator_sha256') and categories[0] in ('static_and_bundled_current','static_exact_owner_current_unknown'):
            exact=True
        if key.startswith('GSI-SERIES-'): st='held_scope'
        if st in ('held','held_scope','hold_capture','partial_hold','alias_or_corroboration'):
            decision=st
        elif exact:decision='exact_retained_reuse_runtime_gate_required'
        elif st=='retained_context':decision='context_review_only'
        elif unresolved or not references:decision='review_unresolved_source_trace'
        elif any(c=='changed_literal_locator_revision' for c in categories):decision='changed_revision_review'
        elif all(c.startswith('static_') for c in categories):decision='existing_source_new_claim_review'
        else:decision='new_or_mixed_source_claim_review'
        subject=next((r[k] for k in ('profile','profiles','entity','entities','enterprise','profile_key','subject') if r.get(k)),None)
        # Minimal pointers, no report text or sensitive signed source URL.
        out.append({'id':key,'file':p.name,'record_sha256':fp,'run':run,
                    'subject':subject,'existing_route':r.get('existing_route',r.get('route')),
                    'scope':r.get('scope',r.get('reporting_period_and_scope')),
                    'period':r.get('reporting_period',r.get('period_or_event_date',r.get('period',r.get('periods')))),
                    'refs':references,'unresolved_aliases':unresolved,'author_disposition':st,'decision':decision,
                    'reuse_target':list(target) if exact else None,
                    'publication':'not a new admission or publication'})
    return out,source_index,manifests

def delta(current, previous, authority_changed):
    """No-op only on exact persisted dispositions and unchanged authority.

    Review context version changes re-evaluate; abandoned/partial output is
    never treated as a completed cursor. Absent records are held for review,
    not silently deleted or withdrawn.
    """
    old={r['id']:r for r in previous}
    new={r['id']:r for r in current}
    added=sorted(new.keys()-old.keys())
    removed=sorted(old.keys()-new.keys())
    changed=sorted(k for k in new.keys()&old.keys() if authority_changed or new[k]!=old[k])
    return {'added':added,'changed_or_recheck':changed,'absent_review':removed,
            'unchanged':len(new)-len(added)-len(changed),
            'status':'no_op' if not added and not removed and not changed else 'review_required'}

def main_cli():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--dot',type=Path,required=True);p.add_argument('--main',type=Path,required=True)
    p.add_argument('--main-sha',required=True);p.add_argument('--dot-sha',required=True)
    p.add_argument('--review',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    p.add_argument('--previous',type=Path)
    a=p.parse_args()
    if not SHA.fullmatch(a.main_sha) or not SHA.fullmatch(a.dot_sha):p.error('exact full SHAs required')
    if a.output.exists():p.error('output exists; never overwrite an earlier checkpoint')
    review=read(a.review)
    groups,sources,manifests=reconcile(a.dot,a.main,review)
    inputs={f.name:blob(f) for f in sorted(a.dot.glob('*')) if f.is_file()}
    authority=digest([a.main_sha,blob(a.review),sorted(pins(a.main)[0]),sorted(pins(a.main)[1])])
    prior=[]; prior_authority=None
    if a.previous:
        receipt=read(a.previous/'receipt.json')
        if (receipt.get('complete') is not True or receipt.get('index_blob')!=blob(a.previous/'candidate-index.jsonl')
                or receipt.get('source_index_blob')!=blob(a.previous/'source-index.json')):
            p.error('previous receipt incomplete or index changed; resume from last complete cursor')
        prior=[json.loads(line) for line in (a.previous/'candidate-index.jsonl').read_text().splitlines()]
        prior_authority=receipt['authority_fingerprint']
    report=delta(groups,prior,authority!=prior_authority)
    a.output.mkdir(parents=True)
    index=a.output/'candidate-index.jsonl'
    index.write_text(''.join(json.dumps(r,sort_keys=True,ensure_ascii=False,separators=(',',':'))+'\n' for r in groups),encoding='utf-8')
    (a.output/'source-index.json').write_text(json.dumps(sources,sort_keys=True,separators=(',',':'))+'\n',encoding='utf-8')
    receipt={'complete':True,'main_sha':a.main_sha,'dot_sha':a.dot_sha,'authority_fingerprint':authority,
             'input_blobs':inputs,'source_manifest_files':manifests,'index_blob':blob(index),'source_index_blob':blob(a.output/'source-index.json'),
             'group_records':len(groups),'source_identities':len(sources),'decisions':dict(Counter(r['decision'] for r in groups)),
             'by_run':dict(Counter(r['run'] for r in groups)),'delta_counts':{k:len(v) if isinstance(v,list) else v for k,v in report.items()},
             'new_source_admissions':0,'new_claim_publications':0,'runtime_live_verified':False}
    # Receipt last: a partial output never becomes a successfully processed cursor.
    (a.output/'receipt.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n',encoding='utf-8')
    print(json.dumps(receipt['decisions'],sort_keys=True))

if __name__=='__main__':
    main_cli()
