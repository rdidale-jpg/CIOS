"""Deterministic, offline review manifest. No Source or application writes.

Pass two exact frozen research ledgers and the trusted release lifecycle
snapshot. This is a reviewer queue, not an admission mechanism or runtime feed.
"""
import argparse
from collections import Counter
from hashlib import sha256
import json
import os
import tempfile
from pathlib import Path

FILES = (
    ('2026-12-27-run-07-banking-depth-observations.json', 'records'),
    ('2026-12-28-run-08-aviation-depth-observations.json', 'observations'),
)
# The retained P5.9 Starling original has a strict current-owner gate; the
# bundled release lifecycle does not admit it. Never use this as an eligibility
# decision or a stand-in for live owner state.
STARLING = (
    'https://www.starlingbank.com/docs/annual-reports/Starling-Group-Annual-Report-2026.pdf',
    '3246f4d93ede38b0be645dfb3d80bc2f7f3279bef3e5beadf28e05d3c1a3fb44',
)
PATHS = {
    'NatWest Group':'banking/natwest',
    'Nationwide Building Society':'banking/nationwide',
    'Barclays / Barclays Bank UK PLC':'banking/barclays',
    'Starling Group':'banking/starling',
    'Lloyds Banking Group benchmark':'banking/lloyds',
    'British Airways':'aviation/british-airways',
    'Heathrow':'aviation/heathrow',
    'NATS':'aviation/nats',
    'easyJet':'aviation/easyjet',
}


def canonical(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(',', ':'))


def digest(obj):
    return sha256(canonical(obj).encode()).hexdigest()


def reconcile(ledgers, snapshot, *, checkpoint, main):
    revisions = {(r['url'],r['sha256']):r['lifecycle'] for r in snapshot['revisions']}
    if len(revisions) != len(snapshot['revisions']):
        raise ValueError('Ambiguous lifecycle snapshot')
    result, seen, identities = [], {}, set()
    for file, section in FILES:
        for record in ledgers[file][section]:
            identifier = record['id']
            if identifier in identities:
                raise ValueError('Repeated candidate identifier')
            identities.add(identifier)
            traces = []
            for src in record['source_refs']:
                original = src['original_url']
                url = src.get('effective_url') or original
                stamp = (url,src.get('sha256'))
                exact = revisions.get(stamp)
                if stamp == STARLING:
                    source_status = 'existing strict owner catalogue; effective state not established'
                elif exact is not None:
                    source_status = 'bundled lifecycle '+exact+'; effective state not established'
                elif any(u==url for u,_ in revisions):
                    source_status = 'changed or unmatched revision at retained locator'
                else:
                    source_status = 'no exact retained lifecycle pair in inspected release snapshot'
                traces.append({'source_id':src['id'],'original_url':original,'effective_url':url,
                               'sha256':src.get('sha256'),'publisher':src.get('publisher'),
                               'locator':src.get('locator') or record.get('locator'),
                               'document_date':src.get('document_date'),
                               'reporting_period':src.get('reporting_period') or record.get('period_or_event_date'),
                               'reporting_scope':src.get('reporting_scope') or record.get('scope'),
                               'source_review':source_status,
                               'rights':'independent exact source use/rights review required'})
            names = record.get('profiles') or [record['profile']]
            routes = ['/mundara/uk/'+PATHS[n] for n in names]
            prior = record.get('retained_predecessor_refs') or record.get('prior_ref') or []
            statement = record.get('statement') or record.get('observation')
            measures = record.get('measurements',[])
            # A group may contain multiple observations; don't invent scalar
            # counts from narrative. Keep exact structured measurement keys,
            # where supplied, plus a digest of the entire original claim group.
            claim = {'routes':routes,'scope':record.get('scope'),
                     'period':record.get('period_or_event_date'),
                     'fields':record.get('fields') or [record.get('field')],
                     'measurement_basis':record.get('measurement_basis'),
                     'measurements':measures,'statement':statement,
                     'source_stamps':sorted((str(t['effective_url']),str(t['sha256']),str(t['locator']),str(t['reporting_period']),str(t['reporting_scope'])) for t in traces)}
            fingerprint = digest(claim)
            novelty = record['novelty']
            if novelty == 'held':
                disposition = 'held_original_research'
            elif fingerprint in seen:
                disposition = 'exact_duplicate_candidate'
            elif novelty in ('context','context_revalidation'):
                disposition = 'context_duplicate_or_revalidation_not_new'
            else:
                disposition = 'held_for_source_identity_and_claim_review'
            # An exact duplicate is only established for the full explicit
            # key; similar wording and same document are not enough.
            row = {'candidate_id':identifier,'ledger':file,'routes':routes,
                   'scope':claim['scope'],'period':claim['period'],
                   'fields':claim['fields'],'claim_sha256':fingerprint,
                   'measurement_basis':claim['measurement_basis'],
                   'structured_measurement_sha256':digest(measures) if measures else None,
                   'structured_subclaims': (
                       [{'measurement':m.get('measure'), 'unit':m.get('unit'),
                         'basis':m.get('basis'), 'exact_measurement_sha256':digest(m)}
                        for m in (measures if isinstance(measures,list) else measures.get('measures',[]))]
                       if measures else []),
                   'prior_refs':prior,'source_refs':traces,
                   'disposition':disposition,
                   'duplicate_of':seen.get(fingerprint),
                   'candidate_equivalence_to_owner':'not established',
                   'new_admission':False,'new_connection':False,'new_render':False}
            if identifier == 'DOT07-STAR-02':
                row['supersession_review'] = ('Research proposes restated comparator; do not combine prior '
                                             'and revised revenue definitions. No owner supersession or overwrite.')
            if identifier == 'DOT08-NACTX':
                row['retained_context'] = ('Reuse the existing p59-growth-nats programme stage only when '
                                           'currently eligible; different source revision, not a new Dot admission.')
            if identifier in ('DOT07-LBG-FCA','DOT08-EJCTX'):
                row['benchmark'] = 'Preserve calibrated route, no new claim or scope transfer.'
            seen.setdefault(fingerprint,identifier)
            result.append(row)
    return {'schema':1,'checkpoint':checkpoint,'base_main':main,
            'ledger_content_sha256':{f:digest(ledgers[f]) for f,_ in FILES},
            'lifecycle_snapshot_content_sha256':digest(snapshot),
            'review_unit':'candidate groups, not scalar claims or complete profiles',
            'effective_runtime_source_state':'not independently available; all new claims withheld',
            'counts':dict(sorted(Counter(r['disposition'] for r in result).items())),
            'rows':result}


def write_if_changed(output, payload):
    data=(json.dumps(payload,ensure_ascii=False,indent=2)+'\n').encode()
    if output.exists() and output.read_bytes()==data:
        return False
    # Atomic local review-file replacement; no production/runtime state.
    # Interrupted generation leaves prior receipt intact.
    tmp = None
    try:
        with tempfile.NamedTemporaryFile(dir=output.parent, delete=False) as handle:
            tmp = Path(handle.name)
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp,output)
    finally:
        if tmp is not None:
            tmp.unlink(missing_ok=True)
    return True


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--dot-directory',type=Path,required=True)
    p.add_argument('--snapshot',type=Path,required=True)
    p.add_argument('--checkpoint',required=True)
    p.add_argument('--main',required=True)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    ledgers={f:json.loads((a.dot_directory/f).read_text()) for f,_ in FILES}
    result=reconcile(ledgers,json.loads(a.snapshot.read_text()),checkpoint=a.checkpoint,main=a.main)
    print('changed' if write_if_changed(a.output,result) else 'unchanged')
    print(result['counts'])


if __name__=='__main__':
    main()
