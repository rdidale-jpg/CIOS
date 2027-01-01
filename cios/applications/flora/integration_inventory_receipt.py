"""Finite, independently armed, read-only native industry identity recovery.

The existing scheduled GitHub workload authenticates the request; it is not
an owner, Source or promotion actor. Only the exact previously commissioned
owner's current ACL-backed six industry identities may be inspected.
The public workflow receives no inventory, even on success. Its response
remains the ordinary disabled configuration response. A hybrid encrypted
receipt in the service's private operator logs is addressed to the exact
separately approved recipient key. No plaintext inventory, credentials,
private IDs, Source decisions, binding rows or canonical records leave here.
"""
from contextlib import closing
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import sqlite3
import time

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import x25519
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.hkdf import HKDF

from . import integration_attestation as att, integration_delivery as delivery
from . import integration_workload_identity as identity
from . import integration_operator_commission as operator
from . import integration_subject_commission as subjects
from . import mundara_owner_commissioning as owner
from .enterprise_canvas.access import EnterpriseCanvasAccessRepository
from .protected_storage import ProtectedJournal
from .security_store import SecurityStore, canonical
from .storage import data_root

ARM='FLORA_GROE_INVENTORY_RECEIPT'
PIN='FLORA_GROE_INVENTORY_RECEIPT_SHA256'
SCHEMA='groe-six-industry-inventory-receipt-v1'
REVIEWER='ea3791315ae26f5f5cdeda8423c205a233e58bcb'
SUBJECT='repo:rdidale-jpg/CIOS:ref:refs/heads/main'
# Exact public research and product labels only. Alternate labels are not
# aliases for routing: the actual accepted name is retained and still has
# to match the independent promotion policy. No fuzzy or ID inference.
LABELS={
    'aviation':('UK Commercial Aviation','Commercial Aviation'),
    'banking':('UK Banking','UK Banking and wider Financial Services','UK Banking Industry Twin'),
    'energy':('UK Energy & Utilities','Energy & Utilities'),
    'government':('UK Central Government','Central Government'),
    'technology':('UK Technology','Technology'),
    'telecommunications':('UK Telecommunications','Telecommunications','UK Telecommunications Industry Twin'),
}
MAX_RECORDS=1000
MAX_OWNER_RECORDS=160

def require(ok):
    if not ok:
        raise PermissionError('Restricted inventory receipt held')

def armed():
    return os.getenv(ARM) not in (None,'','disabled') or bool(os.getenv(PIN))

def approval(commit, *, now):
    raw,pin=os.getenv(ARM,''),os.getenv(PIN,'')
    require(0<len(raw.encode())<=4096 and att.hex_value(pin,64)
            and sha256(raw.encode()).hexdigest()==pin)
    plan=att._json(raw)
    require(type(plan) is dict and set(plan)=={'schema','commit','service','approval','expires','reviewer_sha','recipient_key'})
    require(plan['schema']==SCHEMA and plan['commit']==commit and att.hex_value(commit,40)
            and plan['service']==owner.SERVICE and plan['reviewer_sha']==REVIEWER
            and isinstance(plan['approval'],str) and re.fullmatch(r'[A-Za-z0-9._-]{1,100}',plan['approval'])
            and type(plan['expires']) is int and now<plan['expires']<=now+7200
            and att.hex_value(plan['recipient_key'],64))
    key=x25519.X25519PublicKey.from_public_bytes(bytes.fromhex(plan['recipient_key']))
    # Reject low-order/invalid recipient keys before ever accessing storage.
    x25519.X25519PrivateKey.generate().exchange(key)
    return plan,pin,key

def _environment(commit):
    from .pilot_auth import pilot_auto_sign_in_status
    from .research_intelligence import source_delivery, standing_source_commission, standing_source_transition
    require(os.getenv('RENDER_SERVICE_ID')==owner.SERVICE
            and os.getenv('FLORA_PUBLIC_ORIGIN')==owner.ORIGIN
            and os.getenv('RENDER_GIT_COMMIT')==commit
            and os.getenv('RENDER_GIT_BRANCH','main')=='main'
            and data_root()==owner.DATA_ROOT and data_root().resolve()==owner.DATA_ROOT
            and not pilot_auto_sign_in_status().requested
            and os.getenv(att.SCHEDULE_ENV,'disabled')=='disabled'
            and not operator.armed()
            and all(os.getenv(k) in (None,'','disabled') for k in
                    (owner.ARM,'FLORA_MUNDARA_COMMISSION_PREFLIGHT',source_delivery.ARM,
                     standing_source_commission.ARM,standing_source_transition.ARM)))
    require(any(line.split()[4:5]==[str(owner.DATA_ROOT)]
                for line in Path('/proc/self/mountinfo').read_text().splitlines()))
    store=SecurityStore()
    require(store.path==owner.DATA_ROOT/'security'/'authority.sqlite3')
    store._private()
    return store

def _quiesced(store):
    journal=ProtectedJournal(store)
    require(not os.path.lexists(journal.path) and not os.path.lexists(journal.staging)
            and not any(os.path.lexists(str(store.path)+suffix) for suffix in ('-wal','-shm','-journal')))
    info=store.path.stat()
    return (info.st_dev,info.st_ino,info.st_size,info.st_mtime_ns,info.st_ctime_ns)

def _rows(records):
    from .integration_control import _scope_for_record
    require(len(records)<=MAX_RECORDS)
    own=[r for r in records if r.owner_account==owner.USER and r.workspace_id==owner.WORKSPACE]
    require(len(own)<=MAX_OWNER_RECORDS)
    names={name:sector for sector,labels in LABELS.items() for name in labels}
    results={sector:[] for sector in LABELS}
    held=0
    for record in own:
        try:
            scope=delivery._scope(record)
            _scope_for_record(scope)  # unique current exact owner ACL
            public,identity_sha=subjects._current_identity(record)
            if public['type']!='industry' or public['name'] not in names:
                continue
            require(all(isinstance(public[k],str) and 0<len(public[k])<=300
                        and not any(ord(c)<32 for c in public[k])
                        for k in ('public_subject_id','name','scope'))
                    and att.hex_value(identity_sha,64))
            results[names[public['name']]].append({'identity':public,'identity_sha256':identity_sha})
        except (OSError,ValueError,PermissionError,KeyError,TypeError,AttributeError):
            held+=1
    # An identity may not represent two sectors. Ambiguous data never yields a
    # proposed binding, nor is an unresolved record asserted absent.
    ids=[r['identity']['public_subject_id'] for rows in results.values() for r in rows]
    lanes={}
    for sector,rows in results.items():
        if len(rows)==1 and ids.count(rows[0]['identity']['public_subject_id'])==1:
            lanes[sector]={'status':'matched',**rows[0]}
        else:
            lanes[sector]={'status':'ambiguous' if rows else 'not_matched'}
    return {'owner_anchor_verified':True,'lanes':lanes,'owner_records_with_unverified_identity':held,
            'matched':sum(x['status']=='matched' for x in lanes.values()),'canonical_mutations':0,
            'routing_mutations':0,'production_authority':False}

def read_inventory(commit):
    """No SecurityStore.transaction() (its recovery can write).
    Use an existing private SQLite file in read-only mode with a snapshot;
    reject any recovery/sidecar or changing authority and scoped inventory.
    """
    store=_environment(commit)
    start=_quiesced(store)
    with closing(sqlite3.connect(store.path.as_uri()+'?mode=ro',uri=True,timeout=5,isolation_level=None)) as db:
        db.row_factory=sqlite3.Row
        db.execute('PRAGMA query_only=ON')
        db.execute('BEGIN')
        require(db.execute("SELECT value FROM meta WHERE key='schema'").fetchone()[0]=='1')
        anchor=operator._anchor(db,full=True)
        first=EnterpriseCanvasAccessRepository().list()
        result=_rows(first)
        # Compare twice under the same existing authority read snapshot; do not
        # treat unstable import lineage or a concurrent change as proof.
        second=EnterpriseCanvasAccessRepository().list()
        require(first==second and result==_rows(second)
                and operator._anchor(db)==anchor and _quiesced(store)==start)
        db.rollback()
    require(_quiesced(store)==start)
    return result

def _seal(body, plan, pin, ctx, recipient):
    meta={'schema':SCHEMA,'commit':plan['commit'],'manifest_sha256':pin,
          'run_id':ctx.run_id,'run_attempt':ctx.run_attempt}
    associated=att.canonical(meta)
    ephemeral=x25519.X25519PrivateKey.generate()
    secret=ephemeral.exchange(recipient)
    key=HKDF(algorithm=hashes.SHA256(),length=32,salt=None,info=associated).derive(secret)
    nonce=os.urandom(12)
    ciphertext=AESGCM(key).encrypt(nonce,att.canonical(body),associated)
    return {'event':'groe_inventory_receipt','state':'encrypted',**meta,
            'ephemeral':ephemeral.public_key().public_bytes(serialization.Encoding.Raw,serialization.PublicFormat.Raw).hex(),
            'nonce':nonce.hex(),'ciphertext':ciphertext.hex()}

def recover(packet, *, deployed_sha, keys=None, now=None):
    """Called only from the signed schedule-configuration purpose.
    Never returns an identity or a grant to GitHub; safely logs a sealed
    receipt to the exact approved recipient after owner verification.
    """
    now=time.time() if now is None else now
    plan,pin,recipient=approval(deployed_sha,now=now)
    ctx=identity.ScheduledConfigurationContext(**packet['context'])
    require(att.managed_event(ctx.event) and ctx.reviewer_sha==REVIEWER and ctx.main_sha==deployed_sha)
    receipt=identity.verify_identity(packet['token'],ctx,keys=keys,now=now)
    require(receipt['subject']==SUBJECT)
    # Authenticated scope is fixed by config, not by request. No request field
    # can choose a target or a recipient key.
    try:
        body=read_inventory(deployed_sha)
        require(approval(deployed_sha,now=time.time())[1]==pin)
        result=_seal(body,plan,pin,ctx,recipient)
    except (OSError,ValueError,PermissionError,KeyError,TypeError,AttributeError,sqlite3.Error):
        result={'event':'groe_inventory_receipt','state':'held','reason':'existing_owner_or_native_inventory_unverified',
                'commit':deployed_sha,'manifest_sha256':pin,'run_id':ctx.run_id,'run_attempt':ctx.run_attempt}
    print(canonical(result),flush=True)
