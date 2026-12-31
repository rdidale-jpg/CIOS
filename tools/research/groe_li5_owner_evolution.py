"""Exact owner-approved LI-5 successor; never a release or Source permission.

The historical byte manifests and inherited-failure comparators stay intact.
The original LI-5 proof and exact LI-6 adapter successor are recognised.
Unknown bytes and mixed successors are rejected.
"""
import ast
from hashlib import sha256

PATH='cios/applications/flora/blueprint_import/promotion.py'
BEFORE='3cc1f396203addffe92f93b1a8173ad4edb7a9db55b02b7c2308455d40d441c2'
AFTER='3cfee1b20e2768380e197934edf823dd17ceecb07e25162673574c93238a76fd'
COMPANIONS={
    'cios/applications/flora/blueprint_import/planning.py':'1bec730c93efc2f0517232c83fe88845c3bb37d25a7f6b0b194ad073ba3bd761',
    'cios/applications/flora/blueprint_import/lifecycle.py':'202409cfcd0b40100f7c158eca62e5b47ca962ffce71a8aae426ac4aaed17fc8',
    'cios/applications/flora/blueprint_import/automatic_promotion.py':'ae6e3fa38d22fe05ac2351a99deb1d2d99799df30f8e19fa23487057b3067389',
}

def _dump(n):return ast.dump(n,include_attributes=False)

def _one(items,kind,name):
    matches=[n for n in items if isinstance(n,kind) and getattr(n,'name',None)==name]
    assert len(matches)==1
    return matches[0]


def verify_proposal(before,after):
    assert sha256(before).hexdigest()==BEFORE,'Unreviewed historical Blueprint promotion owner'
    assert sha256(after).hexdigest()==AFTER,'Unreviewed Blueprint promotion successor'
    old,new=ast.parse(before),ast.parse(after)
    oa=_one(old.body,ast.ClassDef,'CanonicalPromotionApproval')
    na=_one(new.body,ast.ClassDef,'CanonicalPromotionApproval')
    for field in ('approval_kind','standing_policy_ref'):
        fields=[n for n in na.body if isinstance(n,ast.AnnAssign) and isinstance(n.target,ast.Name) and n.target.id==field]
        assert len(fields)==1
        na.body.remove(fields[0])
    assert _dump(oa)==_dump(na)
    oc=_one(old.body,ast.ClassDef,'CanonicalPromotionService')
    nc=_one(new.body,ast.ClassDef,'CanonicalPromotionService')
    oe=_one(oc.body,ast.FunctionDef,'_execute_approved_plan')
    ne=_one(nc.body,ast.FunctionDef,'_execute_approved_plan')
    shared=_one(nc.body,ast.FunctionDef,'_execute_authorized_plan')
    # Reassemble the original human execution sequence from its preserved
    # prelude and shared body; remove only the exact policy branch/additions.
    anchor=_dump(ast.parse('from .twin_governance import project_twin_identity').body[0])
    old_anchor=next(i for i,n in enumerate(oe.body) if _dump(n)==anchor)
    new_anchor=next(i for i,n in enumerate(shared.body) if _dump(n)==anchor)
    guard=_dump(ast.parse("if a.approval_kind != 'human':\n    raise BlueprintPromotionError('Policy approval requires its dedicated verified executor')").body[0])
    prelude=[n for n in ne.body[:-1] if _dump(n)!=guard]
    assert len(prelude)==old_anchor and [_dump(n) for n in prelude]==[_dump(n) for n in oe.body[:old_anchor]]
    suffix=shared.body[new_anchor:]
    # Only two exact changes in shared transactional flow: preserve prior
    # whole-twin release on automated increments and the final policy gate.
    for i,n in enumerate(suffix):
        if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='previous_release' for t in n.targets):
            suffix[i]=ast.parse('previous_release=releases.current_release(package)').body[0]
        if isinstance(n,ast.Try):
            for j,s in enumerate(n.body):
                if isinstance(s,ast.If) and isinstance(s.test,ast.Name) and s.test.id=='automated':
                    assert len(s.orelse)==1
                    n.body[j]=s.orelse[0]
    ne.body=prelude+suffix
    nc.body.remove(shared)
    assert _dump(old)==_dump(new),'Existing human owner or shared transaction changed beyond exact additions'


def assert_promotion_owner_evolution(root,path,expected):
    assert path==PATH,'Unknown LI-5 protected owner'
    verify_proposal(expected,(root/path).read_bytes())
    from . import groe_li8_owner_evolution as li8
    if li8.present(root):
        li8.assert_exact_successor(root)
        return
    current=sha256((root/AUTOMATIC).read_bytes()).hexdigest()
    if current==COMPANIONS[AUTOMATIC]:
        accepted=COMPANIONS
        # Historical handoff must not be combined with the new adapter.
        accepted={**accepted,HANDOFF:DIRECTORY_AFTER[HANDOFF]}
        assert not any((root/p).exists() or (root/p).is_symlink() for p in (ATTESTATION,SOURCE_AUTHORITY)),'Unreviewed LI-5 companion mix'
    else:
        # Exact historical transport remains valid only without the new control.
        if any((root/p).exists() or (root/p).is_symlink() for p in (ATTESTATION,SOURCE_AUTHORITY)):
            delivery_pins=KEYLESS_DELIVERY_COMPANIONS
        else:
            delivery_pins = NATIVE_DELIVERY_COMPANIONS if (root/CONTROL).exists() else LI6_DELIVERY_COMPANIONS
        accepted={**CURRENT_COMPANIONS,**delivery_pins}
    for dependency,expected_sha in accepted.items():
        target=root/dependency
        assert target.is_file() and not target.is_symlink() and not target.stat().st_mode&0o111,'Unreviewed LI-5 companion: '+dependency
        assert sha256(target.read_bytes()).hexdigest()==expected_sha,'Unreviewed LI-5 companion: '+dependency


# These are the three existing Economics directory-level contracts, not new
# baseline cuts. Keep every original protected path and reject any change
# outside the exact reviewed LI-5 Blueprint directory evolution.
import subprocess
from pathlib import Path

BLUEPRINT='cios/applications/flora/blueprint_import'
HANDOFF=BLUEPRINT+'/integration_handoff.py'
DIRECTORY_BEFORE={
    PATH:BEFORE,
    BLUEPRINT+'/planning.py':'cd85ebf142bb13af02bc9f8982d2800f9ead43e5ace2571eb4521608a10cde9a',
    BLUEPRINT+'/lifecycle.py':'4cdc7d938b9040f0c0687946b100f09041ee4271224c0600fa78e94e749449f9',
}
DIRECTORY_AFTER={
    PATH:AFTER,**COMPANIONS,
    HANDOFF:'7e8f74e49b0bf749170bfae3049b7469a85b0a6627745f6a6a8d4c57d90258f5',
}

# Exact, owner-approved LI-6 transport-only evolution. The original LI-5 and
# all historical base hashes above are immutable. No change to promotion.py,
# planning.py or lifecycle.py is authorised here.
AUTOMATIC=BLUEPRINT+'/automatic_promotion.py'
DELIVERY='cios/applications/flora/integration_delivery.py'
CURRENT_COMPANIONS={**COMPANIONS,AUTOMATIC:'89b2137572f7c184fab9fbea911e5d41e9dbc4ee90519253e86de8d89cfbea96'}
LI6_DELIVERY_COMPANIONS={
    HANDOFF:'14bdccd4d65097d4198de603edf1a7655aa1e2a0a6b389c0e8cb3f338cf7f885',
    DELIVERY:'d9128a812fdf6cc568cef3f5af459166861ea2f794d13f2527793a4ad81a950f',
}
CONTROL='cios/applications/flora/integration_control.py'
NATIVE_DELIVERY_COMPANIONS={
    **LI6_DELIVERY_COMPANIONS,
    DELIVERY:'ebe7731d7de18c77e8ff75c11da027099f378fef511e2d5b15f85e29b66a4e28',
    CONTROL:'7b29919458872c04cf1ac33e3734ea27cde851ed059bb77a5e3859e003bcf0e4',
}

ATTESTATION='cios/applications/flora/integration_attestation.py'
SOURCE_AUTHORITY='cios/applications/flora/research_intelligence/integration_source_authority.py'
# Exact LI-7 companion set; predecessor pins above remain unchanged.
KEYLESS_DELIVERY_COMPANIONS={
    **NATIVE_DELIVERY_COMPANIONS,
    DELIVERY:'c4a56264e084adde3ad89b440436efe4952ac7514412b081acc5870daee6a734',
    CONTROL:'b4ac58b3d4a46584b8afe1b7dbfa4610401ed49d47d97487e258c8cf77fa2af6',
    ATTESTATION:'7bfd1818da87d336fa3fa8273996e18df2a4cb7e389e4a6c76a619bbad0ded9d',
    SOURCE_AUTHORITY:'e3779f21badd472e434e91ab09b60c4be0931a0f4883d59720ff6f3ee4a37e26',
}
CURRENT_DIRECTORY_AFTER={**DIRECTORY_AFTER,**CURRENT_COMPANIONS,HANDOFF:LI6_DELIVERY_COMPANIONS[HANDOFF]}

_COMMON_PROTECTED=frozenset((
    'architecture/decisions',BLUEPRINT,'tools/ci/flora-baseline-v1.json','tools/ci/flora_ci.py',
))
_EXTENDED_PROTECTED=_COMMON_PROTECTED|{'cios/applications/flora/visual_streams.py'}
HISTORICAL_SCOPES={
    '1c8c8ae17bb2af3c95bf264d7df9befb60b0b576':_COMMON_PROTECTED,
    '3d9bdb84e64908a3a99dea1f857fecb57b835b88':_EXTENDED_PROTECTED,
    '08763fca342fcaf67c37f261948d8a8c9642d2c3':_EXTENDED_PROTECTED,
}
DIRECTORY_CHANGES={
    path:('100644','100644','M') if path in DIRECTORY_BEFORE else ('000000','100644','A')
    for path in DIRECTORY_AFTER
}


def _protected_changes(raw):
    if not raw:
        return {}
    fields=raw.rstrip(b'\0').split(b'\0')
    assert len(fields)%2==0,'Unexpected protected diff record'
    changes={}
    for header,path in zip(fields[::2],fields[1::2]):
        oldmode,newmode,_,_,status=header.decode().removeprefix(':').split()
        name=path.decode()
        assert name not in changes,'Duplicate protected diff path'
        changes[name]=(oldmode,newmode,status)
    return changes


def _verify_directory_successor(root,changes,read_before):
    assert changes==DIRECTORY_CHANGES,'Unexpected protected directory change set: '+repr(changes)
    for path,expected_sha in DIRECTORY_BEFORE.items():
        assert sha256(read_before(path)).hexdigest()==expected_sha,'Unreviewed historical directory owner: '+path
    current=sha256((root/AUTOMATIC).read_bytes()).hexdigest()
    from . import groe_li8_owner_evolution as li8
    if li8.present(root):
        # Same historical protected change set, exact approved successor
        # bytes. The original directory/companion proof stays intact.
        expected={path:li8.active_pins(root)[path] for path in DIRECTORY_AFTER}
    else:
        expected=DIRECTORY_AFTER if current==COMPANIONS[AUTOMATIC] else CURRENT_DIRECTORY_AFTER
    for path,expected_sha in expected.items():
        target=root/path
        assert target.is_file() and not target.is_symlink() and not target.stat().st_mode&0o111, 'Unreviewed LI-5 file type/mode: '+path
        assert sha256(target.read_bytes()).hexdigest()==expected_sha,'Unreviewed LI-5 directory successor: '+path
    assert_promotion_owner_evolution(root,PATH,read_before(PATH))


def assert_protected_paths_compatible(root,base,paths):
    """Preserve the full historical contract, or prove its one exact successor."""
    assert base in HISTORICAL_SCOPES,'Unknown historical protected cut'
    assert frozenset(paths)==HISTORICAL_SCOPES[base] and len(paths)==len(HISTORICAL_SCOPES[base]),'Changed historical protected scope'
    root=Path(root)
    def git(*args):
        return subprocess.check_output(['git',*args],cwd=root)
    assert not git('ls-files','--others','--exclude-standard','-z','--',*paths),'Untracked protected path'
    changes=_protected_changes(git('diff','--raw','--no-renames','--no-abbrev','-z',base,'--',*paths))
    if not changes:
        return  # Original byte-preserved cut remains valid.
    _verify_directory_successor(root,changes,lambda path:git('show',base+':'+path))
