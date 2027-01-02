"""Exact managed-activation successor, accepted for protected validation only.

Rob accepted publication of local reviewed commit 0a47f0bf520167b2d45e2843514a1e68b8ea122a
in the public CIOS repository on 31 December 2026. The connected commit has
the identical reviewed tree and base. No release, live authority, private
scope, Source grant, or catalogue provisioning is accepted by this pin.
"""
from hashlib import sha256
from pathlib import Path
from . import groe_industry_owner_evolution as industry

APPROVED_HEAD='53ec6b7ccf464f20fda50e3273d06aaa786fa608'
APPROVED_TREE='a15aff820d419630308151f3ed481e065720877b'
BASE='8fda0af8742a5b99a00773deb85be152b93f3c46'
REVIEWER=APPROVED_HEAD
DISPATCH=industry.DISPATCH
CHANGES={'.github/workflows/groe-li7-dispatch.yml': '2fa3a1bdbb18e092ba076e8c7c2862c36108c9acd2fa55b3481058960cdb1521',
 'cios/applications/flora/integration_attestation.py': '2bd0594c38d68bdab2ff306695255b67ad3c41e6129a24337f4622c097e95f6c',
 'cios/applications/flora/integration_control.py': '84c692548f4db16f9b055979d14daa9ace333603df559c5e8dcb0095419f3309',
 'cios/applications/flora/integration_subject_binding.py': '430ea40fec4991c69d337ca0e2bff25e97260b8d1f7a5b3263fab6a5ac3f4d5d',
 'cios/applications/flora/integration_workload_handshake.py': '7b6c5e7cf772b18e6b491797d6d5b64dce32391047371c185df41beb3911f9cf',
 'cios/applications/flora/integration_workload_identity.py': '112002a5120a642f5cf03068feedbfbb632d1a71d0b62f7728e4e88fa9eecf67',
 'tools/research/groe_factory_reviewer.py': '4227950005c787bc621bc02841b0a96eb8dfbb7bc6a5cf2bcf4152860a8a4ca9'}
RUNTIME=tuple(path for path in CHANGES if path!=DISPATCH)
NEW_MARKER='tests/test_groe_li8_managed_activation.py'
PINS={**industry.PINS,**CHANGES}


def present(root):
    from . import groe_reviewer_isolation_owner_evolution as isolation
    from . import groe_renewable_portfolio_owner_evolution as renewable
    from . import groe_operator_commission_owner_evolution as operator
    if operator.present(root) or renewable.present(root) or isolation.present(root): return True
    root=Path(root)
    marker=root/NEW_MARKER
    if marker.exists() or marker.is_symlink():
        return True
    # Any reviewed changed companion selects the complete new successor.
    # Partial, mixed and tampered new trees cannot fall back to an old pin.
    return any((root/path).is_file() and sha256((root/path).read_bytes()).hexdigest()==digest
               for path,digest in CHANGES.items())


def active_pins(root):
    from . import groe_reviewer_isolation_owner_evolution as isolation
    from . import groe_renewable_portfolio_owner_evolution as renewable
    from . import groe_operator_commission_owner_evolution as operator
    from . import groe_inventory_receipt_evolution as inventory
    from . import groe_on_demand_owner_evolution as on_demand
    from . import groe_on_demand_syntax_evolution as syntax
    from . import groe_twin_commissioner_evolution as commissioner
    from . import groe_certification_factory_evolution as certification
    if certification.present(root):return certification.active_pins(root)
    if commissioner.present(root):return commissioner.PINS
    if syntax.present(root):return syntax.PINS
    if on_demand.present(root):return on_demand.PINS
    if inventory.present(root):return inventory.PINS
    if operator.present(root):return operator.PINS
    if renewable.present(root):return renewable.PINS
    return isolation.PINS if isolation.present(root) else PINS


def assert_exact_successor(root):
    from . import groe_reviewer_isolation_owner_evolution as isolation
    from . import groe_renewable_portfolio_owner_evolution as renewable
    from . import groe_operator_commission_owner_evolution as operator
    from . import groe_inventory_receipt_evolution as inventory
    from . import groe_on_demand_owner_evolution as on_demand
    from . import groe_on_demand_syntax_evolution as syntax
    from . import groe_twin_commissioner_evolution as commissioner
    from . import groe_certification_factory_evolution as certification
    if certification.present(root):
        certification.assert_exact_successor(root)
        return
    if commissioner.present(root):
        commissioner.assert_exact_successor(root)
        return
    if syntax.present(root):
        syntax.assert_exact_successor(root)
        return
    if on_demand.present(root):
        on_demand.assert_exact_successor(root)
        return
    if inventory.present(root):
        inventory.assert_exact_successor(root)
        return
    if operator.present(root):
        operator.assert_exact_successor(root)
        return
    if renewable.present(root):
        renewable.assert_exact_successor(root)
        return
    if isolation.present(root):
        isolation.assert_exact_successor(root)
        return
    _assert_pins(root,PINS)


def _assert_pins(root,pins):
    from . import groe_li8_owner_evolution as li8
    from . import groe_operational_owner_evolution as operational
    from . import groe_portfolio_owner_evolution as portfolio
    from . import groe_commissioning_owner_evolution as commissioning
    from . import groe_workload_handshake_evolution as handshake
    root=Path(root)
    for path,expected in pins.items():
        relative=Path(path); target=root/relative
        assert (target.is_file() and not target.stat().st_mode&0o111 and
                not any((root/Path(*relative.parts[:i])).is_symlink()
                        for i in range(1,len(relative.parts)+1))), 'Unreviewed managed activation reviewer file type/mode: '+path
        assert sha256(target.read_bytes()).hexdigest()==expected,'Unreviewed managed activation reviewer companion: '+path
    # Native and memory owners have no new runtime changes. Preserve all
    # predecessor reversibility and complete approved companion guarantees.
    li8.memory_predecessor((root/li8.MEMORY).read_bytes())
    app=(root/portfolio.APP_PATH).read_bytes()
    assert sha256(portfolio.native_predecessor(portfolio.APP_PATH,app)).hexdigest()==commissioning.PINS[portfolio.APP_PATH]
    assert sha256(operational.native_predecessor(portfolio.APP_PATH,app)).hexdigest()==operational.NATIVE_BEFORE
    assert sha256(handshake.predecessor(portfolio.APP_PATH,app)).hexdigest()==handshake.PREDECESSOR
