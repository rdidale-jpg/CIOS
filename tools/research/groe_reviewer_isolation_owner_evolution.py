"""Exact scheduled reviewer dependency isolation; validation only.

On 1 January 2027 Rob accepted the two-file local repair
25cd4a94f92be44e8e91a588e60dac49a65da185 for protected validation.
The connected commit has the same reviewed tree and base. This is not
a release, Source/identity grant, or live configuration decision.
"""
from hashlib import sha256
from pathlib import Path
from . import groe_managed_activation_owner_evolution as managed

APPROVED_HEAD='f272849b65d982665087b1f0427eee08b10b50d6'
APPROVED_TREE='4bf12338121739e8943c0cc456da5068e190665b'
BASE='417c4d60812ef3996d703458e938af9dd8fdf0fc'
REVIEWER=APPROVED_HEAD
DISPATCH=managed.DISPATCH
BINDING='cios/applications/flora/integration_subject_binding.py'
REGRESSION='tests/test_groe_li8_managed_activation.py'
NEW_MARKER='tests/test_groe_li9_reviewer_isolation_owner_evolution.py'
CHANGES={DISPATCH: '2cc9f9efcbfad1157be9247dadd90d00d353e814fc846a4f1e38749e5e9400a0',
         BINDING: 'af229239f68ab68be97b5989acb608fb82ee39d610ca38185dfd9ffce3dd8268'}
RUNTIME=(BINDING,)
PINS={**managed.PINS,**CHANGES}


def present(root):
    root=Path(root)
    marker=root/NEW_MARKER
    if marker.exists() or marker.is_symlink(): return True
    return any((root/path).is_file() and sha256((root/path).read_bytes()).hexdigest()==digest
               for path,digest in CHANGES.items())


def assert_exact_successor(root):
    # Keep the historical managed checks, exact native/memory predecessor
    # proofs and full companion/mode validation. Only two pins differ.
    managed._assert_pins(root,PINS)
