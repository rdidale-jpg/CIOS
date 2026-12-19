"""Review-time exact compatibility for the bounded audited statement slice."""
import ast
from hashlib import sha256
import subprocess

BASE = '38ae6acb92d7ffcd6a0b82e162b291e3fd4705ce'
CUTS = {
    'cios/applications/flora/research_intelligence/source_import.py': ('d6d9d567699018167ccecbf9cf96d671bb39d3e365ee2c2156433ada26e1b89b', ('official_url', 'public_statement_record')),
    'cios/applications/flora/visual_panels.py': ('251ba94b4984188626d5b72dff3c12755398920f02176c6e00a3f1c50426e37a', ('render',)),
    'tools/research/history_integrity.py': ('d147e4f49cb9e4ad6d367659e4a6e0057884886c6e79c3840e5d2e4430691560', ('verify_history',)),
}

EEI3_BASE = 'e6d49f3391f5cd1527ace9010db8ab56f459b87b'
EEI3_CUTS = {'cios/applications/flora/research_intelligence/source_import.py': ('a7d1744b6b9b8d02470100d29cae8954ac67ec20affe8e1bf536c7413c3b5fe8', ('routine_factual_use',)), 'cios/applications/flora/visual_panels.py': ('61d11d985ba0f00e5a8adbd439556e77b6803a30daf4f3aefb2fad69c998f732', ('render',))}


FLAGSHIP_BASE = '6af7ef0afeb8e8ad4059fbb27460add7f80d4ec1'
FLAGSHIP_CUTS = {'tools/research/history_integrity.py': ('6bbbcbfc3f22f3a0c4f627d7f1b031a2736572ab84e51103f4252c19c80e5391', ('verify_history',)), 'cios/applications/flora/lloyds_recovery.py': ('5f2443489d9fe79639f101102951082e8b8ef9f5621889ab89242dd8f8cfa84b', ('landscape',)), 'cios/applications/flora/visual_streams.py': ('35948fa8947c3a0882d3934265ef5a25e5e4373fcd61b5af145cb15eaaa10f42', ('resolve',)), 'cios/applications/flora/visual_panels.py': ('c606965067e6439445f479e588c6f83ba73d5b882eb0105ba61fccd0e2b58d64', ('render',))}


# Native Factory layout adds one checked slot. Preserve the previous owner cut.
FACTORY_BASE = 'f9b939c31dfc4993fe3a59d1e9d05dbe24683226'
FACTORY_CUTS = {'cios/applications/flora/visual_panels.py': ('84503654abe987c913a85953cd1de977233edf3c5899e84255d3bf4ed2066ea8', ('_frame', 'render'))}


# Draft executive restoration changes only public header and arrival presentation.
# Preserve exact predecessor checks alongside current-head security and browser runs.
EXECUTIVE_BASE = 'c04b242b1c09b584156d838c8634b504e1c988bf'
EXECUTIVE_CUTS = {
    'cios/applications/flora/design_system.py': ('b33220e71eaf4c7489086efffee19b16cd2c2c6ca79aadce38d019e3028ba7a8', ('header',)),
    'cios/applications/flora/visual_panels.py': ('91bef548be804a88deebab13fd0d09cdd6b1bad5838cdbd42ab2f11d9efd9624', ('_trail', '_top', '_enterprise_arrival', '_frame')),
}


# Accepted UX recovery: exact current bytes and only the reviewed presentation functions.
# This preserves every historical check; it grants no runtime or Source authority.
UX_RECOVERY_BASE = '9822c883f90bd1bff1e1eb4d6bc284c003e92b25'
UX_RECOVERY_CUTS = {'cios/applications/flora/easyjet_capabilities.py': ('2ac52cf9d83f9a1270404dbf204f65e1c56afb24afae45105c2945ce507f1150',
                                                     ('main',)),
 'cios/applications/flora/enterprise_economics.py': ('c8ee62d9f225a976d91aeabdf51ff280cbad21663606d2f02af3f0cb0db0f6d7',
                                                     ('_composition', 'annual_statement_view', 'banking')),
 'cios/applications/flora/experience_composition.py': ('1b570fec56978be09ed1fcc3c4c7234e2203682a8858723ff155a13cc92bc8fe',
                                                       ('_capability_root',
                                                        '_interpret',
                                                        'banking_forces',
                                                        'enterprise_forces',
                                                        'uk_forces')),
 'cios/applications/flora/lloyds_recovery.py': ('d65a2f2d884fac43eb082b8d0176b34a27231f718dc40fa81634bf4299d2b9f8',
                                                ('forces', 'inside', 'landscape')),
 'cios/applications/flora/visual_panels.py': ('983c6016b28b72f274e59674169cf2a3e5d2d59d4c7da080eefb0db573cba0ae',
                                              ('_frame', 'render', 'research_inspection'))}


# Optional Living Enterprise frame slots; exact bytes, one presentation function.
# Existing historical cuts and security/failure baselines remain unchanged.
PREVIEW_BASE = '97d316c640c96d99c2301819f8aac00b3b9c1398'
PREVIEW_CUTS = {'cios/applications/flora/visual_panels.py': ('592ecfbbc2b0d70baf1019c839981d62ddce23b137afbeacc2c2dc5fdf75400d', ('_frame',))}


# A1 adds one pinned re-review. Both the archived adapter and the current
# adapter retain every function, including the original review-expiry guard.
A1_BASE = '274d4f43b35feda77a75d7bca37983926d7e5bb7'
A1_HISTORY = {'tools/research/history_integrity.py': ('7c9abff66c73f7074315245cff987f0d2c5d3007ef3a68417a3c7042f8adbae7', ('verify_history',))}
A1_FINANCIAL = 'cios/applications/flora/financial_intelligence/candidate_analytics.py'
A1_DIGEST = '0f83538f2f51f00f7e9dff3a715322cbcecb99bbfda75090892e0df7b9939c6f'


def financial_review_delta(previous):
    return previous.replace(
        b"SOURCE_FILE = 'F1-BOE-LPMZ598-Candidate.json'\nSOURCE_PIN = 'e3e590854f31a4559e2bb75ded79fd2aad94b59de0adba336cd5d75d22805533'",
        b"SOURCE_FILE = 'F1-BOE-LPMZ598-Review-20261219.json'\nSOURCE_PIN = '82dd97760582ce94dd00cc1c620da83111ec2cc752ef33c59f3b9c0d194804c4' if date.today() >= date(2026, 12, 19) else ''",
    )


# Exact public alpha navigation cut. Preserve historical presentation tests
# only after checking that functions outside the bounded change are identical.
PUBLIC_ALPHA_BASE = '689376b22df518c2f81569f5984697bdddcfc04b'
PUBLIC_ALPHA_CUTS = {'cios/applications/flora/design_system.py': ('2805131065f908e1acd82d7707d8d0a8e1f7284eca4e7eaa23199189167de22e', ('header',)), 'cios/applications/flora/visual_panels.py': ('1ccd855444fb06cae66ef094fd8e810e97f24ed4d66f5641a0ab2eb77877ab0e', ('_frame', '_enterprise_arrival'))}


def predecessor(root, path, current):
    current = checked_cut(root, path, current, PUBLIC_ALPHA_BASE, PUBLIC_ALPHA_CUTS)
    current = checked_cut(root, path, current, A1_BASE, A1_HISTORY)
    if path == A1_FINANCIAL and sha256(current).hexdigest() == A1_DIGEST:
        original = subprocess.check_output(['git', 'show', A1_BASE + ':' + path], cwd=root)
        assert current == financial_review_delta(original), 'Unexpected financial owner change'
        current = original
    from .ux_unify_compatibility import ceo_predecessor
    current = ceo_predecessor(root,path,current)
    current = checked_cut(root, path, current, PREVIEW_BASE, PREVIEW_CUTS)
    current = checked_cut(root, path, current, UX_RECOVERY_BASE, UX_RECOVERY_CUTS)
    current = checked_cut(root, path, current, EXECUTIVE_BASE, EXECUTIVE_CUTS)
    current = checked_cut(root, path, current, FACTORY_BASE, FACTORY_CUTS)
    current = checked_cut(root, path, current, FLAGSHIP_BASE, FLAGSHIP_CUTS)
    current = checked_cut(root, path, current, EEI3_BASE, EEI3_CUTS)
    return checked_cut(root, path, current, BASE, CUTS)


def checked_cut(root, path, current, base, cuts):
    cut = cuts.get(path)
    if cut is None or sha256(current).hexdigest() != cut[0]:
        return current
    old = subprocess.check_output(['git', 'show', base + ':' + path], cwd=root)

    def protected(raw):
        tree = ast.parse(raw)
        tree.body = [node for node in tree.body
                     if not isinstance(node, ast.FunctionDef) or node.name not in cut[1]]
        return ast.dump(tree, include_attributes=False)

    assert protected(old) == protected(current), 'Unexpected change outside statement integration boundary'
    return old
