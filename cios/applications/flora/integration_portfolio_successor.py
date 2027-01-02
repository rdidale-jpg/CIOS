"""Exact, append-audited successor of an active release-operator portfolio.

The separately pinned successor authorises particular new public lane terms
and Source *category IDs*. The Source owner still installs and validates the
actual current decision; this module cannot create it. Existing private IDs,
ACLs, canonical data, receipts, proof counters and cycle consumption survive.
No paused/revoked/expired or partially proved policy is revived.
"""
import json
import os
import re
import time
import secrets
from hashlib import sha256

from . import integration_attestation as att, integration_delivery as d
from . import integration_subject_binding as binding
from .security_store import canonical, digest
from .research_intelligence import source_registration as source

ARM = 'FLORA_GROE_PORTFOLIO_SUCCESSOR'
PIN = 'FLORA_GROE_PORTFOLIO_SUCCESSOR_SHA256'
SCHEMA = 'groe-portfolio-successor-v1'
HISTORY = 'groe:portfolio-successor-history:'


def require(ok):
    if not ok:
        raise PermissionError('Exact portfolio successor unavailable')


def armed():
    return os.getenv(ARM) not in (None, '', 'disabled') or bool(os.getenv(PIN))


def settings(plan, pin, entries):
    raw, sha = os.getenv(ARM, ''), os.getenv(PIN, '')
    require(0 < len(raw.encode()) <= 100000 and att.hex_value(sha,64)
            and sha256(raw.encode()).hexdigest()==sha)
    s = att._json(raw)
    d._keys(s, ('schema','previous_manifest_sha256','previous_subject_plan_sha256',
                'previous_source_authority_sha256','previous_reviewer_sha','previous_catalogue','successor_manifest_sha256',
                'approval','expires','proof_anchor','lanes'))
    require(s['schema']==SCHEMA and s['successor_manifest_sha256']==pin
            and all(att.hex_value(s[k],64) for k in ('previous_manifest_sha256','previous_subject_plan_sha256',
                         'previous_source_authority_sha256','successor_manifest_sha256'))
            and att.hex_value(s['previous_reviewer_sha'],40)
            and s['previous_manifest_sha256']!=pin
            and s['approval']==plan['approval'] and type(s['expires']) is int
            and time.time()<s['expires']<=plan['expires']
            and isinstance(s['lanes'],dict) and set(s['lanes'])==set(entries))
    d._keys(s['previous_catalogue'],('commit','sha256'))
    require(att.hex_value(s['previous_catalogue']['commit'],40)
            and att.hex_value(s['previous_catalogue']['sha256'],64))
    anchor=entries.get(s['proof_anchor'])
    require(anchor is not None and anchor['identity']['type']=='industry'
            and anchor['policy']['sector']=='aviation')
    for k,lane in s['lanes'].items():
        replacement=lane.get('unopened_proof_replacement')
        d._keys(lane,('previous_policy_sha256','source_category_ids')+
                (('unopened_proof_replacement',) if replacement is not None else ()))
        if replacement is not None:
            d._keys(replacement,('previous_group','replacement_group'))
            require(lane['previous_policy_sha256'] is not None
                    and all(att.hex_value(v,64) for v in replacement.values())
                    and replacement['previous_group']!=replacement['replacement_group'])
        require(lane['previous_policy_sha256'] is None or att.hex_value(lane['previous_policy_sha256'],64))
        ids=lane['source_category_ids']
        require(type(ids) is list and 0<len(ids)<=500 and len(set(ids))==len(ids)
                and all(d._id(x) for x in ids))
    require(s['lanes'][s['proof_anchor']]['previous_policy_sha256'] is not None)
    return s,sha


def categories(entry, lane):
    approved=source.approved_categories(entry['policy']['lane'])
    ids=set(lane['source_category_ids'])
    selected={k:[v for v in vs if v[0] in ids] for k,vs in approved.items()}
    require(all({v[0] for v in vs}==ids for vs in selected.values()))
    return selected


def _preserve(old, new, *, unopened_replacement=None):
    # Only expressly additive exact terms, never a change of target, review
    # class, confidence, designated first proof or end date. A separately
    # approved term renewal is intentionally not inferred.
    mutable={'allowed_axes','max_atoms','max_groups_per_cycle'}
    if unopened_replacement is not None:
        require(old['proposal_group']==unopened_replacement['previous_group']
                and new['proposal_group']==unopened_replacement['replacement_group']
                and old['max_atoms']==new['max_atoms']
                and old['max_groups_per_cycle']==new['max_groups_per_cycle'])
        mutable.add('proposal_group')
    require({k:v for k,v in old.items() if k not in mutable}==
            {k:v for k,v in new.items() if k not in mutable}
            and set(map(tuple,old['allowed_axes']))<=set(map(tuple,new['allowed_axes']))
            and new['max_atoms']>=old['max_atoms']
            and new['max_groups_per_cycle']>=old['max_groups_per_cycle'])


def _spec(row):
    return dict(key=row['key'],marker=binding.marker(row['binding']['policy']),
                binding_sha256=att.digest(row['binding']),identity_sha256=row['identity_sha256'],
                row_sha256=att.digest(row))


def _unopened_prior_lane(db,op,control,old,s,pid,current,row,entry,cats):
    """Carry an already armed, never-proposed new lane on reviewer-only repair.

    Unlike a recurring policy, this row has no proposal, grant, cycle or
    activation history to migrate. Exact previous successor receipt proves
    it was newly introduced; negative or partial policy history is a HOLD.
    No new permission or factual operation is established here.
    """
    # Verify every immutable predecessor until the lane's original addition.
    # A further release must never treat an existing but unproved lane as new.
    prior=old;seen=set()
    for _ in range(32):
        prior_sha=prior.get('successor_sha256')
        require(att.hex_value(prior_sha,64) and prior_sha not in seen)
        seen.add(prior_sha)
        history=op._stored(db,HISTORY+prior_sha)
        require(history is not None and att.digest(history)==prior['history_sha256']
                and history['successor_sha256']==prior_sha
                and sorted(history['records'])==prior['continued']
                and pid not in prior['continued']
                and op._stored(db,op.PREFIX+history['predecessor']['manifest_sha256'])==history['predecessor'])
        predecessor=history['predecessor']
        if pid not in predecessor['specs']:
            break
        require(pid in history.get('unopened',[]) and pid in prior['specs']
                and all(prior['specs'][pid][k]==predecessor['specs'][pid][k]
                        for k in ('key','identity_sha256')))
        prior=predecessor
    else:
        require(False)
    replacement=s.get('lanes',{}).get(row.get('key'),{}).get('unopened_proof_replacement')
    if replacement is None:
        require(current['binding']['policy']==row['binding']['policy']
                and s['previous_catalogue']==att.catalogue_binding(att.catalogue_pin()))
    else:
        # Exact old and new groups are individually pinned by the operator.
        # The previous catalogue is independently checked against each of
        # the carried recurring records in _existing. No grant exists here.
        _preserve(current['binding']['policy'],row['binding']['policy'],unopened_replacement=replacement)
        require(s['previous_catalogue']!=att.catalogue_binding(att.catalogue_pin()))
    require(control.operator._tables(db)=='current'
            and control._get(db,pid) is None
            and not db.execute('SELECT 1 FROM integration_promotion_policies WHERE policy_id=?',(pid,)).fetchone()
            and not db.execute('SELECT 1 FROM integration_promotion_receipts WHERE policy_id=?',(pid,)).fetchone()
            and not db.execute("SELECT 1 FROM audit WHERE json_extract(payload,'$.policy_id')=? LIMIT 1",(pid,)).fetchone())
    # The unopened lane may only retain the exact existing eligible category
    # set (not select a new or overlapping authority). Scope is re-read.
    require(cats==source.approved_categories(entry['policy']['lane']))
    row['binding']['policy_id']=pid
    op._validate_scope(db,row,entry)


def _existing(db, op, control, old, anchor, s, rows, entries):
    require(old is not None and old['manifest_sha256']==s['previous_manifest_sha256']
            and old['anchor']==anchor and db.execute('SELECT 1 FROM audit WHERE digest=? AND event=?',
                (old['audit'],'integration_release_commission_armed')).fetchone())
    old_by_key={v['key']:(pid,v) for pid,v in old['specs'].items()}
    require(len(old_by_key)==len(old['specs']) and set(old_by_key)<=set(entries)
            and {k for k,v in s['lanes'].items() if v['previous_policy_sha256'] is not None}==set(old_by_key))
    proposals={}; old_records={}; newrows=[]; unopened=set()
    for row in rows:
        k=row['key'];lane=s['lanes'][k];entry=entries[k];p=row['binding']['policy']
        cats=categories(entry,lane)
        current=op._stored(db,k)
        if k not in old_by_key:
            require(current is None and control._get(db,row['binding']['policy_id']) is None)
            newrows.append(row)
            continue
        pid,spec=old_by_key[k]
        require(current is not None and current['active'] is True
                and current['pin']==s['previous_subject_plan_sha256']
                and att.digest(current)==spec['row_sha256']
                and att.digest(current['binding'])==spec['binding_sha256']
                and binding.marker(current['binding']['policy'])==spec['marker']
                and lane['previous_policy_sha256']==spec['marker']['policy_sha256']
                and current['identity_sha256']==row['identity_sha256']==spec['identity_sha256']
                and current['public_identity_sha256']==row['public_identity_sha256']
                and current['binding']['scope']==row['binding']['scope']
                and current['binding']['policy_id']==pid)
        rec=control._get(db,pid)
        replacement=lane.get('unopened_proof_replacement')
        require(replacement is None or rec is None)
        _preserve(current['binding']['policy'],p,unopened_replacement=replacement)
        if rec is None:
            _unopened_prior_lane(db,op,control,old,s,pid,current,row,entry,cats)
            unopened.add(pid);newrows.append(row)
            continue
        grant=control._policy(db,pid)
        require(rec['state']=='recurring' and rec['operator_commission']==s['previous_manifest_sha256']
                and rec['promoted']>=1 and rec['replayed']>=1 and rec['mutations']>=2
                and rec['cadence_hours']==control.PORTFOLIO_CADENCE
                and rec['scope']==row['binding']['scope'] and grant['active']==1
                and grant['expires']>time.time() and grant['actor_id']==rec['policy_actor'])
        prior=rec['proposal']
        require(prior['plan_digest']==digest(canonical({k:v for k,v in prior.items() if k!='plan_digest'}))
                and prior['pins']==att.Trust(s['previous_reviewer_sha'],att.configured().subject,s['previous_source_authority_sha256']).pins
                and prior['catalogue']==s['previous_catalogue']
                and prior['public_binding']=={'marker':spec['marker'],'entry_sha256':spec['binding_sha256']}
                and prior['axes']==current['binding']['policy']['allowed_axes']==json.loads(grant['allowed_axes'])
                and prior['max_atoms']==grant['max_atoms']==current['binding']['policy']['max_atoms']
                and prior['max_groups_per_cycle']==current['binding']['policy']['max_groups_per_cycle']
                and prior['fact_lane']==p['lane'] and grant['policy_version']==prior['policy_version']==p['version']
                and prior['expires']==grant['expires']==d._time(p['valid_until']).timestamp())
        # Independently current category decisions must be the same decisions
        # for existing retention; no replacement by a similarly named category.
        require(all(set(map(tuple,control._approved_categories(rec)[label]))<=set(map(tuple,cats[label]))
                    for label in cats))
        row['binding']['policy_id']=pid
        # Existing auth owner and persisted resource must not have drifted.
        scope=op._validate_scope(db,row,entry)
        require(all(grant[key]==val for key,val in scope.items()))
        updated=dict(prior, axes=p['allowed_axes'],max_atoms=p['max_atoms'],
                     max_groups_per_cycle=p['max_groups_per_cycle'],pins=att.configured().pins,
                     catalogue=att.catalogue_binding(att.catalogue_pin()),categories=cats,
                     public_binding={'marker':binding.marker(p),'entry_sha256':att.digest(row['binding'])})
        updated.pop('plan_digest')
        updated['plan_digest']=digest(canonical(updated))
        old_records[pid]=rec
        proposals[pid]=updated
        newrows.append(row)
    require(s['proof_anchor'] in old_by_key)
    anchor_rec=old_records[old_by_key[s['proof_anchor']][0]]
    require(anchor_rec['promoted']>=2 and anchor_rec['mutations']>=4)
    return newrows,old_records,proposals,unopened


def apply(db, store, plan, pin, entries, rows, anchor):
    from . import integration_operator_commission as op, integration_control as control
    s,sha=settings(plan,pin,entries)
    key=op.PREFIX+pin
    existing=op._stored(db,key)
    if existing is not None:
        # Restart must verify exact continued row and history, not redo the
        # transition or re-arm a later paused/revoked lane.
        require(existing.get('successor_sha256')==sha and existing['anchor']==anchor
                and existing['approval']==plan['approval']
                and existing['specs']=={r['binding']['policy_id']:_spec(r) for r in rows}
                and all(op._stored(db,r['key'])==r for r in rows)
                and db.execute('SELECT 1 FROM audit WHERE digest=? AND event=?',
                           (existing['audit'],'integration_release_commission_armed')).fetchone()
                and op._stored(db,HISTORY+sha) is not None)
        return existing
    old=op._stored(db,op.PREFIX+s['previous_manifest_sha256'])
    rows,prior,proposals,unopened=_existing(db,op,control,old,anchor,s,rows,entries)
    require(op._stored(db,HISTORY+sha) is None)
    specs={r['binding']['policy_id']:_spec(r) for r in rows}
    require(len(specs)==len(rows))
    # Separate immutable historical record, containing old approval and
    # proposal/cycle/counters, not a destructive replacement of the audit.
    history={'predecessor':old,'records':prior,'successor_sha256':sha}
    if unopened:history['unopened']=sorted(unopened)
    db.execute('INSERT INTO meta VALUES(?,?)',(HISTORY+sha,canonical(history)))
    audit=store.audit(db,'integration_release_commission_armed',manifest_sha256=pin,
                      predecessor_sha256=s['previous_manifest_sha256'],successor_sha256=sha,
                      history_sha256=att.digest(history),approval_reference=plan['approval'],binding_count=len(rows))
    for row in rows:
        pid=row['binding']['policy_id']
        if pid in prior:
            p=proposals[pid]
            db.execute('UPDATE integration_promotion_policies SET allowed_axes=?,max_atoms=?,credential_hash=? WHERE policy_id=?',
                        (canonical(p['axes']),p['max_atoms'],digest(secrets.token_urlsafe(32)),pid))
            rec=dict(prior[pid],proposal=p,operator_commission=pin,portfolio_approval=audit,
                     portfolio_categories=p['categories'])
            control._save(db,rec)
            db.execute('UPDATE meta SET value=? WHERE key=?',(canonical(row),row['key']))
        elif pid in unopened:
            # Previously armed routing only: retain ID and scope, no grant,
            # record, credential, counter, Source or canonical fact write.
            db.execute('UPDATE meta SET value=? WHERE key=?',(canonical(row),row['key']))
        else:
            db.execute('INSERT INTO meta VALUES(?,?)',(row['key'],canonical(row)))
    body=dict(manifest_sha256=pin,anchor=anchor,specs=specs,approval=plan['approval'],
              audit=audit,successor_sha256=sha,proof_anchor=s['proof_anchor'],
              continued=sorted(prior),history_sha256=att.digest(history))
    db.execute('INSERT INTO meta VALUES(?,?)',(key,canonical(body)))
    db.execute("UPDATE meta SET value=CAST(value AS INTEGER)+1 WHERE key='generation'")
    return body
