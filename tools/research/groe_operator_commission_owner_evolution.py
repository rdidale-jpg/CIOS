"""Exact operator commissioning successor accepted for release validation.

Rob authorised merging and deploying PR #856 after its workflows pass.
Only the identified immutable candidate receives a successor pin; this
does not grant Source authority, a native identity, or live twin access.
"""
from hashlib import sha256
from pathlib import Path
from . import groe_renewable_portfolio_owner_evolution as renewable

APPROVED_HEAD='d707a245591dd971bfb7ffb0e50aff1d92a9144c'
APPROVED_TREE='e221e849f502476771e5744f1107b56a68f08482'
BASE='8d727a5ba31befe4f972c92c7870ce4889c7d487'
REVIEWER=renewable.REVIEWER
APP_PATH='cios/applications/flora/web/app.py'
NEW_MARKER='cios/applications/flora/integration_operator_commission.py'
REGRESSION='tests/test_groe_li9_operator_commission.py'
DOC='docs/flora-runtime/groe-autonomous-factory/release-operator-commission.md'
CHANGES={'cios/applications/flora/integration_attestation.py': 'b85a6349fb125d3f9e9d2f09dfab325cf64f2648b41a3fda8b7aad8f0b48c222', 'cios/applications/flora/integration_control.py': 'e0221b1719c1ffa9447a473ec768be52b1742bf9bba2f84ab8eb875e18aa23c8', 'cios/applications/flora/integration_subject_commission.py': 'f7459ddf671d758825854a34ac56d72ceb19f6d54113975c25dd66fce10c9df4', 'cios/applications/flora/integration_operator_commission.py': 'fcd780dd01b7545750e62fe59d33074f5d3aeaf587f12b40d5c2a53669cc7316', 'cios/applications/flora/web/app.py': '6dad5cb370c5cdaeba629193c13a902a1224c00b3d76c80e3bd0e39c7b068e6a'}
PINS={**renewable.PINS,**CHANGES}
INSERTION=(b'    from cios.applications.flora.integration_operator_commission import run_if_armed as commission_portfolio\n'
           b'    commission_portfolio(storage, pilot_requested=auto_status.requested)\n')

def present(root):
    root=Path(root)
    for path in (NEW_MARKER,REGRESSION):
        target=root/path
        if target.exists() or target.is_symlink(): return True
    return any((root/path).is_file() and sha256((root/path).read_bytes()).hexdigest()==digest
               for path,digest in CHANGES.items())

def native_predecessor(path,raw):
    if path!=APP_PATH or sha256(raw).hexdigest()!=CHANGES[APP_PATH]:
        return raw
    assert raw.count(INSERTION)==1
    prior=raw.replace(INSERTION,b'',1)
    assert sha256(prior).hexdigest()==renewable.PINS[APP_PATH]
    return prior

def assert_exact_successor(root):
    from . import groe_managed_activation_owner_evolution as managed
    managed._assert_pins(root,PINS)
