"""Real CIOS authority over isolated memory; no live provider or production writes."""
import base64
import json
import re

import pytest

from cios.applications.flora.memory.models import Observation
from cios.applications.flora.memory.repository import (
    EvidenceRepository, EnterpriseModelRepository, ObservationRepository,
)
from cios.applications.flora.memory.service import ObservationMemoryService
from cios.applications.flora.memory.twin_inventory import inventory, reconcile, receipt_panel, targets
from cios.applications.flora.research_intelligence.source_lifecycle import lifecycle_path
from cios.applications.flora.storage import atomic_write_json
from cios.applications.flora.security_store import COOKIE
from tests.flora_security_fixtures import existing_resource_acl
from tests.test_flora_auth2_655 import provider, bind, login
from tests.test_flora_security_repair_01b import authority

pytestmark = pytest.mark.real_security_boundary
ENT = 'synthetic-enterprise'
WS = 'synthetic-workspace'
URL = 'https://source.example.invalid/results.pdf'
REV = 'a' * 64
ATTR = 'financial_performance.metrics.operating_profit.2025.actual'


def state(lifecycle):
    atomic_write_json(lifecycle_path(), {'schema_version':'1.0','revisions':[
        {'url':URL,'sha256':REV,'lifecycle':lifecycle}]})


def evidence(eid, workspace, attr):
    return EvidenceRepository().save({
        'evidence_id':eid,'enterprise_id':ENT,'status':'accepted',
        'governed_source_scope':{'enterprise_id':ENT,'workspace_id':workspace},
        'dot_lineage':{'source_url':URL,'source_revision':REV},
        'source_url':URL,'page_range':'4',
        'enterprise_scope':'Example consolidated group','metric_identity':'operating_profit',
        'accounting_basis':'reported','period':'2025-01-01/2025-12-31',
        'state':'actual','currency':'GBP','normalised_amount':'10000000',
        'affected_attribute':attr,
    })


def project(eid, attr, text):
    obs = ObservationRepository().save(Observation(
        ENT,'financial_metric_reported',text,'2025-12-31','2026-01-01',
        attr,60,(eid,),human_provenance={'scope':'Example consolidated group',
        'effective_period':'2025-01-01/2025-12-31','dot_lineage':{'source_revision':REV}}))
    ObservationMemoryService().apply_observation(obs)


def test_real_owner_scoped_receipt_and_revocation(authority, provider):
    store=authority[0]; bind(store); token,csrf=login(store)
    headers={'Cookie':COOKIE+'='+token}
    # No ACL is not a new grant.
    assert targets(headers)==[]
    with pytest.raises(PermissionError):
        inventory(ENT,headers)
    existing_resource_acl(enterprise_id=ENT,workspace_id=WS,principal_id='synthetic-human')
    assert inventory(ENT,headers)['state']=='hold_missing_model'
    state('current')
    candidate=evidence('E-allowed',WS,ATTR)
    project('E-allowed',ATTR,'Example reported operating profit £10m.')
    # Same enterprise, different tenant: never disclose even an attribute name,
    # fingerprint or count from this foreign source/support lineage.
    other='financial_performance.metrics.foreign_private.2025.actual'
    evidence('E-foreign','foreign-workspace',other)
    project('E-foreign',other,'Foreign private operating profit £10m.')
    paths=[EnterpriseModelRepository().path_for(ENT),ObservationRepository().path,
           EvidenceRepository().path,lifecycle_path()]
    before=[p.read_bytes() for p in paths]
    receipt=inventory(ENT,headers)
    assert receipt['counts']=={'scoped_evidence':1,'scoped_observations':1,'scoped_model_attributes':1}
    assert len(receipt['typed_claims'])==1
    assert 'foreign' not in json.dumps(receipt)
    assert reconcile(ENT,[candidate],headers)[0]['disposition']=='exact_claim_and_source_candidate'
    assert targets(headers)==[ENT]
    panel=receipt_panel(ENT,headers)
    rendered=json.loads(re.search(r'id="canonical-twin-inventory-json">(.*?)</script>',panel).group(1))
    download=json.loads(base64.b64decode(re.search(r'data:application/json;base64,([^"]+)',panel).group(1)))
    assert rendered==download
    assert rendered['typed_claims']==receipt['typed_claims']
    assert 'foreign' not in panel
    assert before==[p.read_bytes() for p in paths]
    for denied in ({},{'X-Flora-User':'synthetic-human','X-Flora-Roles':'cios_owner'}):
        with pytest.raises(PermissionError):
            inventory(ENT,denied)
        assert not receipt_panel(ENT,denied)
    # Withdrawal affects the exported index but preserves the historical model.
    state('withdrawn')
    assert inventory(ENT,headers)['typed_claims']==[]
    assert reconcile(ENT,[candidate],headers)[0]['disposition']=='unresolved'
    assert before[:3]==[p.read_bytes() for p in paths[:3]]
    store.logout(token,csrf)
    with pytest.raises(PermissionError):
        inventory(ENT,headers)
    assert not receipt_panel(ENT,headers)
