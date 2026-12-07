"""Exercise a workspace-wide owner binding through the existing operator."""
import json
from types import SimpleNamespace

import pytest

from cios.applications.flora.access import can_access_enterprise, require_resource_scope
from cios.applications.flora.blueprint_import.validator import can_inspect_blueprint_package
from cios.applications.flora.enterprise_canvas.access import repair_enterprise_canvas_access
from cios.applications.flora.security_operator import apply, plan, reconcile
from cios.applications.flora.security_store import SecurityStore, canonical, digest
from tests.test_flora_security_repair_01b import signed


def test_operator_owner_grant_covers_future_resources_within_existing_boundaries(tmp_path, monkeypatch):
    monkeypatch.setenv('FLORA_DATA_DIR', str(tmp_path / 'runtime'))
    snapshot = tmp_path / 'identity'
    snapshot.mkdir()
    (snapshot / 'owner.json').write_text(json.dumps({
        'user_id': 'synthetic-human', 'workspace_id': 'synthetic-workspace',
    }))
    evidence = reconcile(snapshot)
    manifest = {
        'approved': True, 'operator': 'synthetic-operator',
        'approval_reference': 'synthetic-owner-binding',
        'snapshot_digest': digest(canonical(evidence)), 'evidence': evidence['files'],
        'bindings': [{'user_id': 'synthetic-human', 'workspace_id': 'synthetic-workspace',
                      'roles': ['cios_owner'], 'enterprise_ids': ['workspace:all']}],
    }
    store = SecurityStore()
    store.initialize_offline()
    proposed = plan(store, snapshot, manifest)
    receipt = apply(store, snapshot, proposed, proposed['digest'])
    assert receipt['bindings'] == manifest['bindings']
    _, _, _, headers, _ = signed((store,), tmp_path)
    workspace = 'synthetic-workspace'

    def package(scope):
        return SimpleNamespace(identity=SimpleNamespace(enterprise_id='admitted-later'), workspace_id=scope)

    assert can_inspect_blueprint_package(headers, package(workspace))
    assert not can_inspect_blueprint_package(headers, package('another-workspace'))
    assert not can_inspect_blueprint_package(headers, package(''))
    assert not can_access_enterprise(headers, 'admitted-later')
    with pytest.raises(PermissionError):
        require_resource_scope(headers, 'package.review', 'admitted-later', workspace)
    repair_enterprise_canvas_access('admitted-later', workspace, 'synthetic-human')
    require_resource_scope(headers, 'package.review', 'admitted-later', workspace)
    repair_enterprise_canvas_access('foreign-enterprise', 'another-workspace', 'synthetic-human')
    for scope in (workspace, 'another-workspace'):
        with pytest.raises(PermissionError):
            require_resource_scope(headers, 'package.review', 'foreign-enterprise', scope)
    store.revoke_offline('synthetic-human', workspace)
    assert not can_inspect_blueprint_package(headers, package(workspace))
