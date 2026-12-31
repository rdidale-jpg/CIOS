"""Exact industry-source format successor; accepted for assurance only.

Rob approved the exact published format candidate in chat on 31 December
2026. This accepts protected code evolution and fresh validation, not live
release or authority, catalogue provisioning, Source rights, or identity.
"""
from hashlib import sha256
from pathlib import Path
from . import groe_joint_owner_evolution as joint

APPROVED_HEAD='37e3cc1635da877b9d1f27494a9404e1f68e5617'
APPROVED_TREE='a9ea32791fde262301afa03a8cbf42b43fb84919'
BASE='f444defb0bfdf2f47245342ea8f60cf764bcccb2'
REVIEWER=APPROVED_HEAD
DISPATCH=joint.DISPATCH
CHANGES={'.github/workflows/groe-li7-dispatch.yml': '57bf6d97e19b3cbb63ecd8f65d518d5171c9e1a61cbfb445f43135ca7b85e066',
 'tools/research/groe_factory_ods.py': '4e878b7e4488754e7a725888b6cfafd1c27d9a6c3d29afb023cd34a46134d9c0',
 'tools/research/groe_factory_reviewer.py': '5da083ad32c79a45bb74e0c9115428e1b21665448cf04eb9fc6ed73746a80a05',
 'tools/research/groe_factory_verify.py': '1ad71f54839f5994bc4d2708322439cd84214a45c61f24781a18f26becc0ed74',
 'tools/research/groe_li6_candidate_preparation.py': '9a811173cd9554b23d5a6a5c816e629f5a4fc367b26c3a82ef7e95ff896fca44'}
RUNTIME=tuple(path for path in CHANGES if path!=DISPATCH)
NEW_MARKER='tools/research/groe_factory_ods.py'
PINS={**joint.PINS,**CHANGES}


def present(root):
    root=Path(root)
    marker=root/NEW_MARKER
    if marker.exists() or marker.is_symlink():
        return True
    # Any reviewed changed companion selects the complete new successor.
    # Partial, mixed and tampered new trees cannot fall back to an old pin.
    return any((root/path).is_file() and sha256((root/path).read_bytes()).hexdigest()==digest
               for path,digest in CHANGES.items())


def assert_exact_successor(root):
    from . import groe_li8_owner_evolution as li8
    from . import groe_operational_owner_evolution as operational
    from . import groe_portfolio_owner_evolution as portfolio
    from . import groe_commissioning_owner_evolution as commissioning
    from . import groe_workload_handshake_evolution as handshake
    root=Path(root)
    for path,expected in PINS.items():
        relative=Path(path); target=root/relative
        assert (target.is_file() and not target.stat().st_mode&0o111 and
                not any((root/Path(*relative.parts[:i])).is_symlink()
                        for i in range(1,len(relative.parts)+1))), 'Unreviewed industry reviewer file type/mode: '+path
        assert sha256(target.read_bytes()).hexdigest()==expected,'Unreviewed industry reviewer companion: '+path
    # Native and memory owners have no new runtime changes. Preserve all
    # predecessor reversibility and complete approved companion guarantees.
    li8.memory_predecessor((root/li8.MEMORY).read_bytes())
    app=(root/portfolio.APP_PATH).read_bytes()
    assert sha256(portfolio.native_predecessor(portfolio.APP_PATH,app)).hexdigest()==commissioning.PINS[portfolio.APP_PATH]
    assert sha256(operational.native_predecessor(portfolio.APP_PATH,app)).hexdigest()==operational.NATIVE_BEFORE
    assert sha256(handshake.predecessor(portfolio.APP_PATH,app)).hexdigest()==handshake.PREDECESSOR
