"""Owner-operated read-only reconciliation of selected typed candidate atoms.

Use ONLY an authorised, isolated copy of Flora memory and Source lifecycle.
This is not a live endpoint, role grant, private-data export, or importer.
It reports bounded claim dispositions and scoped identifiers; no raw retained
statement/value data is printed. Missing bindings or inventory are HOLD.
"""
import argparse
import json
import os
from pathlib import Path
import re
import sys
from decimal import Decimal


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--authorised-snapshot',type=Path,required=True)
    parser.add_argument('--owner-bindings',type=Path,required=True,
                        help='JSON keyed by candidate proposed_subject; reviewed enterprise_id, workspace_id, scope, owner_review_ref')
    parser.add_argument('--candidates',type=Path,required=True,help='TPC selected-candidates.json, NOT unatomised groups')
    args=parser.parse_args()
    root=args.authorised_snapshot.resolve(strict=True)
    required=['memory/observations.jsonl','memory/evidence.jsonl','research_intelligence/document-lifecycle.json',
              'memory/enterprise_models']
    if root==Path('/var/data/flora').resolve() or root==Path(os.environ.get('FLORA_DATA_DIR','/var/data/flora')).resolve():
        raise SystemExit('Use an authorised isolated copy, never the configured runtime root')
    for name in required:
        path=root/name
        if not path.exists() or path.is_symlink() or not path.resolve().is_relative_to(root):
            raise SystemExit('Incomplete isolated snapshot; no novelty or identity conclusion')
    os.environ['FLORA_DATA_DIR']=str(root)
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
    from cios.applications.flora.storage import data_root
    from cios.applications.flora.memory.repository import EvidenceRepository,ObservationRepository,EnterpriseModelRepository
    from cios.applications.flora.memory.claim_reconciliation import compare
    if data_root().resolve()!=root:
        raise SystemExit('Storage must be the supplied copy')
    binds=json.loads(args.owner_bindings.read_text())
    atoms=json.loads(args.candidates.read_text())
    evidence=EvidenceRepository().list()
    observations=ObservationRepository().list()
    model_repo=EnterpriseModelRepository()
    report=[]
    for atom in atoms:
        lineage=atom['lineage']; owner=binds.get(atom['proposed_subject'],{})
        receipt={'dot_group_id':lineage['dot_group_id'],'candidate_observation_id':atom['observation_id']}
        path=atom['proposed_attribute']
        match=re.fullmatch(r'financial_performance\.metrics\.([a-z0-9_]+)\.([0-9-]+)_to_([0-9-]+)\.actual',path)
        if (not all(isinstance(owner.get(k),str) and owner[k].strip()
                    for k in ('enterprise_id','workspace_id','scope','owner_review_ref'))
                or owner['scope']!=lineage['scope'] or not match
                or (match[2],match[3])!=(lineage['period_start'],lineage['period_end'])):
            report.append(receipt|{'disposition':'hold_missing_exact_owner_scope_binding'})
            continue
        ent, ws=owner['enterprise_id'],owner['workspace_id']
        model_path=model_repo.path_for(ent)
        if not model_path.is_file() or model_path.is_symlink() or not model_path.resolve().is_relative_to(root):
            report.append(receipt|{'disposition':'hold_missing_canonical_model'})
            continue
        scoped=[r for r in evidence if r.get('enterprise_id')==ent
                and isinstance(r.get('governed_source_scope'),dict)
                and r['governed_source_scope'].get('enterprise_id')==ent
                and r['governed_source_scope'].get('workspace_id')==ws]
        scoped_ids={r['evidence_id'] for r in scoped}
        scoped_obs=[o for o in observations if o.enterprise_id==ent and o.supporting_evidence_ids
                    and set(o.supporting_evidence_ids)<=scoped_ids]
        if not scoped_obs or not scoped:
            report.append(receipt|{'disposition':'hold_missing_scoped_inventory'})
            continue
        model=model_repo.get_effective(ent,observations=scoped_obs,evidence=scoped)
        candidate={'enterprise_id':ent,'enterprise_scope':lineage['scope'],
                   'affected_attribute':path,'metric_identity':match[1],
                   'period':match[2]+'/'+match[3],'accounting_basis':lineage['basis'],
                   'state':'actual','currency':'GBP',
                   'normalised_amount':str(Decimal(atom['amount_gbp_million'])*1000000),
                   'source_url':lineage['source_url'],'page_range':lineage['source_locator'],
                   'dot_lineage':lineage}
        result=compare(candidate,enterprise_id=ent,effective_model=model,observations=scoped_obs,evidence=scoped)
        # Scope is intentionally not enlarged to legacy unbound records.
        report.append(receipt|result)
    print(json.dumps({'scope':'authorised snapshot, selected typed atoms only; never proof of full inventory',
                      'source_grants':0,'canonical_mutations':0,'results':report},indent=2))

if __name__=='__main__':main()
