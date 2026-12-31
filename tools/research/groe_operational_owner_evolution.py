"""Exact #847 owner-approved runtime succession, assurance only.

Rob accepted the exact protected code boundary 31 December 2026, following
review of 81ccf334fab1b0bc9eb6259dd7068568b544e02e. The earlier accepted
owners, historical pins and controls remain unchanged. No production,
Source rights, private scope, recurring workload or release authority.
"""
from hashlib import sha256
from pathlib import Path
from . import groe_li8_owner_evolution as li8

APPROVED_HEAD = '81ccf334fab1b0bc9eb6259dd7068568b544e02e'
APPROVED_TREE = '8f1c7a5bce8ea62b41c6acfb13de6e1f46e2ae03'
PREDECESSOR = '7dc4f660da4cb0215de103ab1f606dd59e6e18d1'
REGISTRATION = li8.FLORA + 'research_intelligence/source_registration.py'
APP_PATH = li8.FLORA + 'web/app.py'
REVIEWED_RUNTIME = ('cios/applications/flora/blueprint_import/automatic_promotion.py', 'cios/applications/flora/blueprint_import/integration_handoff.py', 'cios/applications/flora/integration_control.py', 'cios/applications/flora/memory/industry_refresh.py', 'cios/applications/flora/research_intelligence/integration_source_authority.py', 'cios/applications/flora/research_intelligence/source_lifecycle.py', 'cios/applications/flora/research_intelligence/source_registration.py', 'cios/applications/flora/web/app.py')
PINS = {**li8.PINS,
    'cios/applications/flora/blueprint_import/automatic_promotion.py': 'da548427fce74eacad5e1da337654eacc1af01c0a66a54857fa91d8f60693cf4',
    'cios/applications/flora/blueprint_import/integration_handoff.py': 'de0423f92c27ad3f8956a90337f42527a75f7e31eed28e9cb0ef9ce490b403f6',
    'cios/applications/flora/integration_control.py': '88eb995d799d309c037d3443402f033d29f68501494d717fd9139ed0982fc54c',
    'cios/applications/flora/memory/industry_refresh.py': '9ed4fe777731c61973a22125b151381979348e9d64e2cf4608b1fa15ffcacf6c',
    'cios/applications/flora/research_intelligence/integration_source_authority.py': '6f12ab587f25d1d417ecb9473b1774997d3cd0f696737beb2ba0c6c2713fcd5b',
    'cios/applications/flora/research_intelligence/source_lifecycle.py': 'f3bc0938000570c755150027a4aa68ecd7cff1ed578838baebb59da4f65a3ef5',
    'cios/applications/flora/research_intelligence/source_registration.py': 'e28948823bcb5d8c0f48dc993e5c60a03f17213c1b2a12b90ad77be51ddb9740',
    'cios/applications/flora/web/app.py': 'dd327bbf66cf17225322a18ea8b79ee6c9e66b411640ae544822276a72d01c6f',
    'cios/applications/flora/research_intelligence/source_delivery.py': '9c4639eec4c18d29042e690e3f534307c898ff9b2e405872fdee528072a62903',
    'cios/applications/flora/research_intelligence/source_import.py': '768893a6798a77c682bea54ccea0fdeeda3d8263d3a6e44417e7345cdf3bd7a1',
}
NATIVE_BEFORE = '015302ce5ad1ed9304e699251c81e2b747aa32e75adc76596d16182dcc048b97'
INSERTION = b'            if self.path == \'/mundara/integration-control/activate-portfolio\':\n                from cios.applications.flora import integration_control\n                from cios.applications.flora.mundara_users import owner\n                owner(self.headers)\n                _, values = read_form(self, 16384)\n                if set(values)!={\'csrf\',\'plan\'} or any(len(v)!=1 for v in values.values()):\n                    raise PermissionError("Request verification failed")\n                integration_control.owner_activate_portfolio(self.headers,one(values,\'csrf\'),one(values,\'plan\'))\n                self._redirect(integration_control.PATH)\n                return\n'

def present(root):
    from . import groe_portfolio_owner_evolution as portfolio
    if portfolio.present(root): return True
    from . import groe_commissioning_owner_evolution as commissioning
    if commissioning.present(root): return True
    root = Path(root)
    marker = root / REGISTRATION
    if marker.exists() or marker.is_symlink():
        return True
    # A missing primary marker cannot select an older contract while any
    # exact changed runtime companion remains. Existing earlier isolated
    # cuts without any such marker retain the historical verifier.
    for path in REVIEWED_RUNTIME:
        target = root / path
        if target.is_file() and sha256(target.read_bytes()).hexdigest() == PINS[path]:
            return True
    return False


def active_pins(root):
    from . import groe_portfolio_owner_evolution as portfolio
    if portfolio.present(root): return portfolio.active_pins(root)
    from . import groe_commissioning_owner_evolution as commissioning
    return commissioning.PINS if commissioning.present(root) else PINS


def assert_exact_successor(root):
    from . import groe_portfolio_owner_evolution as portfolio
    if portfolio.present(root):
        portfolio.assert_exact_successor(root)
        return
    from . import groe_commissioning_owner_evolution as commissioning
    if commissioning.present(root):
        commissioning.assert_exact_successor(root)
        return
    root = Path(root)
    for path, expected in PINS.items():
        relative = Path(path)
        target = root / relative
        assert (target.is_file() and not target.stat().st_mode & 0o111
                and not any((root / Path(*relative.parts[:i])).is_symlink()
                            for i in range(1, len(relative.parts) + 1))), 'Unreviewed operational owner file type/mode: ' + path
        assert sha256(target.read_bytes()).hexdigest() == expected, 'Unreviewed operational owner companion: ' + path
    li8.memory_predecessor((root / li8.MEMORY).read_bytes())
    assert sha256(native_predecessor(APP_PATH, (root / APP_PATH).read_bytes())).hexdigest() == NATIVE_BEFORE


def native_predecessor(path, current):
    from . import groe_portfolio_owner_evolution as portfolio
    current=portfolio.native_predecessor(path,current)
    if path != APP_PATH or sha256(current).hexdigest() != PINS[APP_PATH]:
        return current
    assert current.count(INSERTION) == 1, 'Unreviewed portfolio route'
    prior = current.replace(INSERTION, b'', 1)
    assert sha256(prior).hexdigest() == NATIVE_BEFORE, 'Unreviewed native predecessor'
    return prior
