"""Narrow F2 compatibility check for two historically byte-pinned dispatchers.

All previous statements, imports, decorators, functions and their order remain
exact AST matches. Only one exact new guard at its specified anchor is allowed.
AUTH-1 separately permits one exactly pinned security-store safety repair,
verified against its preserved before-cut. This is test assurance, not runtime
permission or a baseline/signature refresh.
"""
import ast
import subprocess

BASE = '98fcab91aa94180b11c41c60f4cf7e4d4ad39e40'
GUARDS = {
    'cios/applications/flora/security_web.py': ('private_read', '''
if path in {'/industries/banking','/enterprises/lloyds'}:
    from .financial_intelligence.analyst import authorise_request
    return authorise_request(handler.path,headers=handler.headers)
''', "path=parsed.path"),
    'cios/applications/flora/visual_streams.py': ('render', '''
if 'analysis'in query:
    from .financial_intelligence.analyst import selection
    ctx,run_id=selection(path,query)
    return panels(ctx,headers,financial_run_id=run_id)
''', 'from .visual_panels import render as panels'),
}


def dump(node): return ast.dump(node,include_attributes=False)


def visitor_security_predecessor(root, path):
    # Compare the exact historical test after reversing only the documented
    # new 403 expectations. All private-read and no-mutation assertions remain.
    actual = (root / path).read_bytes()
    reviewed = b'''        workspace_only = {
            '/mundara/scenarios',
            '/industries/technology/experience/pipeline',
            '/industries/technology/experience/opportunity',
        }
        assert status == (403 if path in workspace_only else 200), (path, status)
'''
    assert actual.count(reviewed) == 1
    return actual.replace(reviewed, b'        assert status==200,(path,status)\n', 1)


def assert_owner_compatible(root,path,expected):
    actual=(root/path).read_bytes()
    if actual==expected:
        return
    if path == 'tests/test_flora_security_review_closure.py':
        assert visitor_security_predecessor(root, path) == expected
        return
    if path == 'cios/applications/flora/access.py':
        from tools.research.ux_unify_compatibility import predecessor
        assert predecessor(root, path) == expected, 'Unreviewed enterprise access change'
        return
    if path in {'enterprise-knowledge/banking/research-model/Assessment-Overlay.json',
                'enterprise-knowledge/banking/research-model/Understanding-Review.json'}:
        # Gold v2 is an exact additive research cut, not an owner/rights change.
        # Preserve the historical bytes, all records and the unchanged comparator.
        before=subprocess.check_output(['git','show','1c8c8ae17bb2af3c95bf264d7df9befb60b0b576:'+path],cwd=root)
        assert expected==before, 'Unknown historical research-owner cut'
        from tools.research.history_integrity import verify_history
        verify_history(root)  # rejects any unknown addition, mutation or review
        return
    if path=='.github/workflows/flora-validation.yml':
        # Merged #739 retired only the two legacy release-preflight path
        # triggers. All commands, security gates and other paths stay exact.
        from hashlib import sha256
        assert sha256(expected).hexdigest()=='f3a398d7c243d845978f3dca195ac6edfa7b9cb50335ea2dfccd2b16dd877fd1', 'Unrecognised historical validation workflow'
        retired=b"      - '.github/workflows/flora-release-preflight.yml'\n"
        assert expected.count(retired)==2
        approved=expected.replace(retired,b'')
        # v3's observed main run exhausted 30 minutes only after the strict
        # comparator passed. Retain every command, path, permission and case;
        # this exact budget extension lets the full existing workflow finish.
        assert approved.count(b'timeout-minutes: 30')==1
        extended=approved.replace(b'timeout-minutes: 30',b'timeout-minutes: 45',1)
        commissioning_test = b'tests/test_flora_web.py::test_home_accessibility_basics -q'
        assert extended.count(commissioning_test) == 1
        added = extended.replace(commissioning_test, commissioning_test.replace(
            b' -q', b' tests/test_mundara_owner_commissioning.py -q'))
        diagnostic = added.replace(b' tests/test_mundara_owner_commissioning.py -q',
                                   b' tests/test_mundara_owner_commissioning.py tests/test_mundara_commissioning_preflight.py -q')
        assert diagnostic != added
        # IE1 reached the 45-minute limit twice, including after every step
        # succeeded. Allow only the exact budget change on the IE1 predecessor.
        assert sha256(diagnostic).hexdigest() == '6bc8eddb58bce51dcaab2533e531d95738133ea106e55216b8010d873259fa6d'
        assert diagnostic.count(b'timeout-minutes: 45') == 1
        ie1 = diagnostic.replace(b'timeout-minutes: 45', b'timeout-minutes: 60', 1)
        # R1 is an exact, separately reviewed CI-only succession. Preserve the
        # full previous workflow and original comparator/baseline; admit only
        # the precisely pinned partitioned workflow, never a wildcard exception.
        assert sha256(ie1).hexdigest() == 'ee965b5d69b0f38ed9ce17fec62df285af1e04c7558faf4c61aba4ba86b46f45'
        r1 = 'f09dffbfb1c01b95779c1745f8b9cf08e3da3731e758d60230363f69bf285fa5'
        assert actual in {approved, extended, added, diagnostic, ie1} or sha256(actual).hexdigest() in {r1, '8c841295bbe764bf0bfd69dd29ac9c540e5302c4d554c0a318266b8a407ec0b0', '4615ac7a764e2870c63314e7161473583ea372ef5b08a61e472c2c17835b11af'}, 'Unreviewed validation workflow change'
        return
    if path=='cios/applications/flora/memory/service.py':
        # LI-2: owner-approved exact successor; historical bytes and all
        # other owner paths remain protected. No wildcard compatibility.
        from tools.research.groe_li2_owner_evolution import assert_memory_owner_evolution
        assert_memory_owner_evolution(root, path, expected)
        return
    if path=='cios/applications/flora/blueprint_import/promotion.py':
        # LI-5: exact owner-approved successor, preserving all historical
        # bytes and the other owner contracts. Not a runtime or release grant.
        from tools.research.groe_li5_owner_evolution import assert_promotion_owner_evolution
        assert_promotion_owner_evolution(root,path,expected)
        return
    if path=='cios/applications/flora/security_store.py':
        from tools.research.auth1_quality import assert_store_evolution
        assert_store_evolution(root,path,expected)
        return
    from tools.research.rud1_compatibility import assert_evolution
    import json
    from tools.research.rud1_compatibility import ROOT
    changes=json.loads((ROOT/'docs/flora-runtime/rud1-648/Owner-Evolution.json').read_text())
    ux=ROOT/'docs/flora-runtime/uxr1-650/Owner-Evolution.json'
    if ux.exists():changes.update(json.loads(ux.read_text()))
    if path in changes:
        assert_evolution(root, path, expected)
        return
    assert path in GUARDS, 'No F2 exception for this protected owner: '+path
    baseline=subprocess.check_output(['git','show',BASE+':'+path],cwd=root)
    assert baseline==expected, 'Historical owner must match the verified F1 cut'
    name,guard_text,anchor_text=GUARDS[path]
    tree=ast.parse(actual)
    functions=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name==name]
    assert len(functions)==1
    fn=functions[0]
    guard=ast.parse(guard_text).body[0];anchor=ast.parse(anchor_text).body[0]
    positions=[i for i,node in enumerate(fn.body) if dump(node)==dump(guard)]
    assert len(positions)==1, 'Exactly the reviewed F2 guard is required'
    index=positions[0]
    assert index>0 and dump(fn.body[index-1])==dump(anchor), 'F2 guard moved before the existing authority anchor'
    del fn.body[index]
    assert dump(tree)==dump(ast.parse(expected)), 'A previous owner statement or contract changed'
