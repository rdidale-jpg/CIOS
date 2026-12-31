"""Exact portfolio mixed/normalization successor, validation only.

Rob accepted the exact 311acdcc791a8d49a112c9ed27329c9dc6be26a9
code boundary on 31 December 2026 in chat after the review decision.
The reviewed tree is immutable, not a release or Source/identity grant.
Prior owner pins, native routes, and historical baselines remain intact.
"""
from hashlib import sha256
from pathlib import Path
from . import groe_portfolio_owner_evolution as portfolio

APPROVED_HEAD='311acdcc791a8d49a112c9ed27329c9dc6be26a9'
APPROVED_TREE='6bf74a7057d33bf6aaa5eb5cee1688cb1479cab0'
BASE='4456ecc7eaa21e97ebb9ee2e3fd14fc3353e8f27'
PARENT='fc19493959a852b56c0ea3b567305120f0269e43'
REVIEWER=APPROVED_HEAD
DISPATCH=portfolio.DISPATCH
CHANGES={'.github/workflows/groe-li7-dispatch.yml': '93bbf42d8885b4aad1bd15e6ab07f6aaf5fc5456b918757f3b9abae0cb039fba',
 'cios/applications/flora/blueprint_import/automatic_promotion.py': '4797c23a736f27a4b98a80bfd761b4ddbad6f87d7b051b8e217981a1445c3151',
 'cios/applications/flora/blueprint_import/integration_handoff.py': '97727e6950baa8b6371454343805a55545fc4f00ea97fea21db5d7d9d8aa14a7',
 'cios/applications/flora/integration_control.py': 'd07ee5bc22a05899c6819c64b28113677bde6f2374c9c86b0a6b5e0e834bafe5',
 'cios/applications/flora/integration_delivery.py': '905da76f5434cc7a9af29b348ae04d219debba606155a159f6ee5b6f5648bde2',
 'cios/applications/flora/integration_policy_operator.py': '2dc04bfe143dbc8f8cf51f15a54c17cccd85d4bcb9f94aff4a593f96cad60507',
 'cios/applications/flora/integration_subject_binding.py': 'd9d44a8c9ad929964cfe5ca9fc054da1cba74c2155ef54d78bf32b94122c99e9',
 'cios/applications/flora/memory/structured_facts.py': '2ae4bf46375b55f95f2baa957724ba0488292d8a127cff83a3392c699000fa0f',
 'cios/applications/flora/research_intelligence/integration_source_authority.py': '6037f1a9c156b56f67b000ed8313afcdf1045d46c6b5bba59e2919075fd8c4a3',
 'cios/applications/flora/research_intelligence/source_registration.py': '32e00f7785f1e07cf88ef80c595c240bff66337e49c9b7d5665cfe8a6e510fe3',
 'tools/research/groe_factory_delivery.py': '4edbdf643b9eaacf63a39dea4b0fbc43dbbf49680b20f8681c8a48664005a290',
 'tools/research/groe_factory_facts.py': '9b7e873c119ce84d22b7a114b2d1a0e617fa2915250ced3a639b6659856714ab',
 'tools/research/groe_factory_mixed.py': '665c6a0b3f03143aea63da77ba9cf0aafa794a11266a9ab11f0f81b1b9217790',
 'tools/research/groe_factory_normalise.py': 'a258251ecfc772cde39879449921fc6ede5b15218da9631888de9f6397a08a75',
 'tools/research/groe_factory_reviewer.py': 'a713d0968618f092765e59a8aa15302c22bc1e4f17b3fbd5e751445dd7447f18',
 'tools/research/groe_factory_verify.py': '827859e2e7e008bc8f0f248b36efda6ac415f062c0e1abf6e39e482937c68c13',
 'tools/research/groe_li6_candidate_preparation.py': '79cacb8b910f0071f40874a63ff092c8e7ab2b603c582b715ef02f7542a64c1e',
 'tools/research/groe_money_public_regression.py': '224ce8838f51e17afbba771e2f233dcc8f5f71535329236cdcf8ed6245cb849d',
 'tools/research/groe_portfolio_coverage.py': '694a189c34f549634ca88ea95250d479ad626ebc90549ea9337628cb8f5e4f96',
 'tools/research/groe_portfolio_shape_audit.py': 'b2586a78c3692b1f422df886596e77e3445ec4958feee3ae0c6af78b997237b2',
 'tools/research/groe_structured_public_regression.py': 'b157ce9432752b2d486705bdc4982feebce6b0ac50ee8ee53d4f99364bef2b4d'}

RUNTIME=tuple(path for path in CHANGES if path!=DISPATCH)
PINS={**portfolio.PINS,**CHANGES}
NEW_MARKERS=('tools/research/groe_factory_mixed.py',
             'tools/research/groe_portfolio_coverage.py',
             'tools/research/groe_portfolio_shape_audit.py',
             'tools/research/groe_money_public_regression.py',
             'tools/research/groe_structured_public_regression.py')


def present(root):
    from . import groe_industry_owner_evolution as industry
    from . import groe_managed_activation_owner_evolution as managed
    if managed.present(root) or industry.present(root): return True
    root=Path(root)
    if any((root/path).exists() or (root/path).is_symlink() for path in NEW_MARKERS):
        return True
    return any((root/path).is_file() and sha256((root/path).read_bytes()).hexdigest()==digest
               for path,digest in CHANGES.items())


def assert_exact_successor(root):
    from . import groe_industry_owner_evolution as industry
    from . import groe_managed_activation_owner_evolution as managed
    if managed.present(root):
        managed.assert_exact_successor(root)
        return
    if industry.present(root):
        industry.assert_exact_successor(root)
        return
    from . import groe_li8_owner_evolution as li8, groe_operational_owner_evolution as operational
    from . import groe_commissioning_owner_evolution as commissioning
    from . import groe_workload_handshake_evolution as handshake
    root=Path(root)
    for path,expected in PINS.items():
        relative=Path(path); target=root/relative
        assert (target.is_file() and not target.stat().st_mode&0o111 and
                not any((root/Path(*relative.parts[:i])).is_symlink()
                        for i in range(1,len(relative.parts)+1))), 'Unreviewed joint promotion file type/mode: '+path
        assert sha256(target.read_bytes()).hexdigest()==expected,'Unreviewed joint promotion companion: '+path
    li8.memory_predecessor((root/li8.MEMORY).read_bytes())
    app=(root/portfolio.APP_PATH).read_bytes()
    assert sha256(portfolio.native_predecessor(portfolio.APP_PATH,app)).hexdigest()==commissioning.PINS[portfolio.APP_PATH]
    assert sha256(operational.native_predecessor(portfolio.APP_PATH,app)).hexdigest()==operational.NATIVE_BEFORE
    assert sha256(handshake.predecessor(portfolio.APP_PATH,app)).hexdigest()==handshake.PREDECESSOR
