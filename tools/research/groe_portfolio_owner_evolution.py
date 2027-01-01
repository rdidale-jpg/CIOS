"""Exact portfolio readiness successor; validation only, never live authority.

The 31 December chat acknowledgement after the exact candidate decision is
recorded as consent to fresh protected-code validation, not any release,
Source or private-data permission, configuration, or production activation.
Earlier owner pins and comparator baselines stay intact.
"""
from hashlib import sha256
from pathlib import Path
from . import groe_commissioning_owner_evolution as commissioning

APPROVED_HEAD='dfddb1acc99fd5ec4c3246b98152a2d075f4c831'
APPROVED_TREE='25d2640d5aae0228f670a2d370b05b4d414ddced'
PREDECESSOR='0ad20a686e22b8d866fe2fb4639311497fe3f843'
REVIEWER=APPROVED_HEAD
APP_PATH='cios/applications/flora/web/app.py'
DISPATCH='.github/workflows/groe-li7-dispatch.yml'
CHANGES={'.github/workflows/groe-li7-dispatch.yml': '01bed0798de6c785d812c5a81fd98f27ad259d8c575ba155f978a8bc0057f6c4',
 'cios/applications/flora/integration_control.py': 'd02e8f4abcfdcf7e48342c8a33c555875afbe9c5b58ee48b8a37597a388a4a29',
 'cios/applications/flora/integration_subject_binding.py': '367a3e4143836ddd8157a45e7669f0011202a3db0e64c5db5db1434c6b892dd2',
 'cios/applications/flora/integration_subject_commission.py': '08e1553d5ab4ee460537d799978a8b75d32757e3334128097ab383488c3b7d2f',
 'cios/applications/flora/web/app.py': '07bf1f4ebec5877931e97d16ea07b7bb0b1849fcbcbbe25724d0f62f6986c33b',
 'tools/research/groe_factory_html.py': 'df669284374f3e81bbe8b28ff68b8026dc5277baa3126e3bb9c7e7b048a1eb09',
 'tools/research/groe_factory_reviewer.py': '1e7589a24466b8fc9a89f376f9dd2cff5e2014668e26fcf54bee191de3623c00',
 'tools/research/groe_factory_verify.py': '26a8a35d575b4c1e9500691e5ae5441e23d689e266d48e883c98cdd62ecf088a'}
RUNTIME=tuple(path for path in CHANGES if path!=DISPATCH)
PINS={**commissioning.PINS,**CHANGES}
NEW_MARKERS=('cios/applications/flora/integration_subject_commission.py','tools/research/groe_factory_html.py')
INSERTION=b'            if self.path in {\'/mundara/integration-control/bind-portfolio\',\'/mundara/integration-control/revoke-bindings\'}:\n                from cios.applications.flora import integration_subject_commission as commission, integration_control\n                from cios.applications.flora.mundara_users import owner\n                owner(self.headers)\n                _, values = read_form(self, 16384)\n                if set(values)!={\'csrf\',\'plan\'} or any(len(v)!=1 for v in values.values()):\n                    raise PermissionError("Request verification failed")\n                operation=commission.approve if self.path.endswith(\'/bind-portfolio\') else commission.revoke\n                operation(self.headers,one(values,\'csrf\'),one(values,\'plan\'))\n                self._redirect(integration_control.PATH)\n                return\n'


def present(root):
    from . import groe_joint_owner_evolution as joint
    if joint.present(root): return True
    root=Path(root)
    if any((root/path).exists() or (root/path).is_symlink() for path in NEW_MARKERS):
        return True
    return any((root/path).is_file() and sha256((root/path).read_bytes()).hexdigest()==digest
               for path,digest in CHANGES.items())


def active_pins(root):
    from . import groe_joint_owner_evolution as joint
    from . import groe_industry_owner_evolution as industry
    from . import groe_managed_activation_owner_evolution as managed
    if managed.present(root): return managed.active_pins(root)
    if industry.present(root): return industry.PINS
    return joint.PINS if joint.present(root) else PINS


def native_predecessor(path,current):
    from . import groe_operator_commission_owner_evolution as operator
    current=operator.native_predecessor(path,current)
    if path!=APP_PATH or sha256(current).hexdigest()!=CHANGES[APP_PATH]:
        return current
    assert current.count(INSERTION)==1,'Unreviewed public subject commissioning route'
    previous=current.replace(INSERTION,b'',1)
    assert sha256(previous).hexdigest()==commissioning.PINS[APP_PATH]
    return previous


def assert_exact_successor(root):
    from . import groe_joint_owner_evolution as joint
    if joint.present(root):
        joint.assert_exact_successor(root)
        return
    from . import groe_li8_owner_evolution as li8, groe_operational_owner_evolution as operational
    from . import groe_workload_handshake_evolution as handshake
    root=Path(root)
    for path,expected in PINS.items():
        relative=Path(path); target=root/relative
        assert (target.is_file() and not target.stat().st_mode&0o111 and
                not any((root/Path(*relative.parts[:i])).is_symlink() for i in range(1,len(relative.parts)+1))), 'Unreviewed portfolio readiness file type/mode: '+path
        assert sha256(target.read_bytes()).hexdigest()==expected,'Unreviewed portfolio readiness companion: '+path
    li8.memory_predecessor((root/li8.MEMORY).read_bytes())
    current=(root/APP_PATH).read_bytes()
    assert sha256(native_predecessor(APP_PATH,current)).hexdigest()==commissioning.PINS[APP_PATH]
    assert sha256(operational.native_predecessor(APP_PATH,current)).hexdigest()==operational.NATIVE_BEFORE
    assert sha256(handshake.predecessor(APP_PATH,current)).hexdigest()==handshake.PREDECESSOR
