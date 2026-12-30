"""Synthetic, owner-private cohort recomputation and source category checks."""
from copy import deepcopy
from dataclasses import replace
from datetime import datetime,timedelta,timezone
import base64
import io
import json
from types import SimpleNamespace
import zipfile
import pytest

from cios.applications.flora import integration_delivery as d
from cios.applications.flora.memory import industry_refresh as refresh
from cios.applications.flora.memory.models import Observation,EnterpriseModel,EnterpriseModelAttribute
from cios.applications.flora.research_intelligence import source_lifecycle
from cios.applications.flora.storage import atomic_write_json
from tools.research import groe_factory_delivery as delivery, groe_factory_source_policy as source
from tests.test_groe_li6_factory_delivery import example,CHECKPOINT,BLOB
from tests.test_groe_li6_keyless import keyless,bundle,isolated,authority,provider


def fixture_member(sector,member):
    g,row,p,content=example(sector,scope=dict(owner_id="owner",workspace_id="workspace",enterprise_id=member),
                           url="https://www.gov.uk/"+member)
    packet=delivery.prepare(g,row,p,lambda *_:content,checkpoint=CHECKPOINT,blob=BLOB)
    with zipfile.ZipFile(io.BytesIO(base64.b64decode(packet["archive"]))) as z:
        e=json.loads(z.read("records/evidence.ndjson"))["payload"]
        o=json.loads(z.read("records/observation.ndjson"))["payload"]
    obs=Observation(**{k:v for k,v in o.items() if k not in ("scope","effective_period")})
    attr=EnterpriseModelAttribute("financial_performance",e["affected_attribute"],e["normalised_amount"],90,
        obs.observation_date,"current",(obs.observation_id,),(e["evidence_id"],),"evidence-backed")
    model=EnterpriseModel(enterprise_id=member,attributes={e["affected_attribute"]:attr})
    record=SimpleNamespace(enterprise_id=member,workspace_id="workspace",owner_account="owner")
    return (record,model,[obs],[e]),packet["review"]["dependencies"][0]


@pytest.mark.parametrize("sector",["banking","aviation","government","energy","technology","telecommunications"])
def test_all_six_compatible_cohorts_recompute_and_hold_withdrawal(sector,tmp_path,monkeypatch):
    monkeypatch.setenv("FLORA_DATA_DIR",str(tmp_path))
    a,rev_a=fixture_member(sector,"member-a")
    b,rev_b=fixture_member(sector,"member-b")
    current=[rev_a|{"lifecycle":"current"},rev_b|{"lifecycle":"current"}]
    atomic_write_json(source_lifecycle.lifecycle_path(),{"schema_version":"1.0","revisions":current})
    plan=refresh.Cohort(sector,"revenue","2025-01-01/2025-12-31","statutory","GBP",
        (refresh.Member("member-a","Example Group"),refresh.Member("member-b","Example Group")),"synthetic-review")
    result=refresh.calculate(plan,{"member-a":a,"member-b":b})
    assert result["status"]=="derived_comparable_cohort" and result["value"]=="24000000"
    assert result["publication_authority"] is False
    assert refresh.calculate(plan,{"member-b":b,"member-a":a})==result
    assert refresh.calculate(plan,{"member-a":a})["status"]=="HOLD"
    assert refresh.calculate(replace(plan,basis="underlying"),{"member-a":a,"member-b":b})["status"]=="HOLD"
    current[0]["lifecycle"]="withdrawn"
    atomic_write_json(source_lifecycle.lifecycle_path(),{"schema_version":"1.0","revisions":current})
    assert refresh.calculate(plan,{"member-a":a,"member-b":b})["status"]=="HOLD"


def test_source_category_never_grants_or_overwrites(keyless):
    _,_,record=keyless
    record=deepcopy(record)
    existing=record.pop("integration_factual_operations")
    now=datetime.now(timezone.utc)
    stamp=lambda days:(now+timedelta(days=days)).isoformat().replace("+00:00","Z")
    policy=source.Category("generic-category","independent-owner","d"*64,("banking","aviation","technology"),
         (record["publisher"],),(record["source_category"],),stamp(-1),stamp(1),
         ((d.STAGE_PURPOSE,tuple(d.STAGE_USES)),(d.CANONICAL_PURPOSE,tuple(d.CANONICAL_USES))),d.AUDIENCE,d.RETAINED_FORM)
    rev=existing["original_sha256"]
    acq=source.Acquisition("technology",record["url"],rev,"lawful-acquisition","cumulative-review",policy.category_id)
    current={(record["url"],rev)}
    result=source.assess(policy,acq,record,current_revisions=current,now=now)
    assert result["status"]=="proposal_only_requires_existing_source_owner"
    assert all(x["decision_state"]=="proposed" for x in result["proposed_metadata"]["operations"].values())
    assert "integration_factual_operations" not in record
    for bad in (replace(acq,sector="government"),replace(acq,lawful_acquisition_reference=""),replace(acq,original_sha256="a"*64)):
        assert source.assess(policy,bad,record,current_revisions=current,now=now)=={"status":"HOLD"}
    assert source.assess(policy,acq,record|{"integration_factual_operations":existing},current_revisions=current,now=now)=={"status":"HOLD"}
    assert source.assess(policy,acq,record,current_revisions=set(),now=now)=={"status":"HOLD"}
