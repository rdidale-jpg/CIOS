"""Exact owner-approved LI-5 successor; never a release or Source permission.

The historical byte manifests and inherited-failure comparators stay intact.
Only the reviewed existing Blueprint promotion owner and exact companions
from PR #837 head 1472a2d4 are recognised. Unknown bytes are rejected.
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
    for dependency,expected_sha in COMPANIONS.items():
        assert sha256((root/dependency).read_bytes()).hexdigest()==expected_sha,'Unreviewed LI-5 companion: '+dependency
