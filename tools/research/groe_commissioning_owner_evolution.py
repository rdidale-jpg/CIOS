"""Exact owner-approved portfolio commissioning successor; assurance only.

Rob accepted candidate 9a27a491e20abb9d70f83456b385ea589bf6d24d on
31 December 2026 for fresh validation. Existing historical pins, source,
owner/ACL, transaction and proof-only route contracts are not replaced.
No production deployment, standing policy installation, private scope,
identity grant, recurring activation or release approval is implied.
"""
from hashlib import sha256
from pathlib import Path
from . import groe_operational_owner_evolution as operational
from . import groe_workload_handshake_evolution as handshake
from . import groe_li8_owner_evolution as li8

APPROVED_HEAD = '9a27a491e20abb9d70f83456b385ea589bf6d24d'
APPROVED_TREE = '58e244615224f4c85da355103eee568c8f54b83b'
PREDECESSOR = '5583a76ebb1e33e96caa565690aacbe2184bae06'
REVIEWER = 'b34a3c09db7d20f3471bc6cfdd549e4cd9e0b644'
REVIEWER_TREE = '4031e56ddf19fd425cf9d85fbb772d1cde420a81'
SUBJECT = li8.FLORA+'integration_subject_binding.py'
COMMISSION = li8.FLORA+'research_intelligence/standing_source_commission.py'
CHANGES = {
    '.github/workflows/groe-li7-dispatch.yml': 'bbda70a5be4051f760a91499dda23fc98c7d37d730b41c044494ad5816b9d799',
    '.github/workflows/groe-li7-review.yml': '8cdd72c0a6358f27e4f79cb29a41bcd271cb5144b3c4271a6d4d28f17b7011e4',
    'cios/applications/flora/integration_attestation.py': '8284843af9c37a58a8c1da0cce4729dc2dfac7dde36ed2482207092be744e0f0',
    'cios/applications/flora/integration_control.py': '22d7c26f7d8d40371a9e2a797824aa6d6ee4f178f38b78128071c276ce4b5441',
    SUBJECT: 'b166f3c58721426364fe377938ea1d3bebef82802b15f58c91197ade27eeab32',
    'cios/applications/flora/research_intelligence/source_delivery.py': 'f65592b6b0f686198ef150164d087481cc71c77f83278e1bcc3f1eb6db16f8ef',
    COMMISSION: '94732042939c9fde1360da9f462ee7553b392d78a46b9c6d1223d6f6dc468bb1',
    'tools/research/groe_factory_delivery.py': 'c513f23cd8efc9ec1627241355144565ec03d2cb0c656a4089183055fd64a909',
    'tools/research/groe_factory_research_feed.py': 'e3d8bc5b700c9e5f3d47a1df876805993c5ea4392f465e0211876b52d8dfb74e',
    'tools/research/groe_factory_reviewer.py': '880b924816f75d74e6a0037642a789e7af47aba0fa6d99543b0c3fe64febe1b3',
}
PINS = {**operational.PINS, **handshake.COMPANIONS, **CHANGES}
NEW_MARKERS = (SUBJECT, COMMISSION, 'tools/research/groe_factory_research_feed.py')


def present(root):
    root=Path(root)
    if any((root/p).exists() or (root/p).is_symlink() for p in NEW_MARKERS):
        return True
    # Even if all new-file markers are removed, an exact changed companion
    # cannot silently select a prior contract.
    for path,expected in CHANGES.items():
        target=root/path
        if target.is_file() and sha256(target.read_bytes()).hexdigest()==expected:
            return True
    return False


def assert_exact_successor(root):
    root=Path(root)
    for path,expected in PINS.items():
        relative=Path(path)
        target=root/relative
        assert (target.is_file() and not target.stat().st_mode&0o111
                and not any((root/Path(*relative.parts[:i])).is_symlink()
                            for i in range(1,len(relative.parts)+1))), 'Unreviewed commissioning owner file type/mode: '+path
        assert sha256(target.read_bytes()).hexdigest()==expected, 'Unreviewed commissioning owner companion: '+path
    li8.memory_predecessor((root/li8.MEMORY).read_bytes())
    current=(root/operational.APP_PATH).read_bytes()
    assert sha256(operational.native_predecessor(operational.APP_PATH,current)).hexdigest()==operational.NATIVE_BEFORE
    assert sha256(handshake.predecessor(operational.APP_PATH,current)).hexdigest()==handshake.PREDECESSOR
