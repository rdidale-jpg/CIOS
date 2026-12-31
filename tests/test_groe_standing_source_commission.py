from datetime import datetime, timedelta, timezone
import json
import time
import pytest

from cios.applications.flora import integration_attestation as att
from cios.applications.flora.research_intelligence import source_registration as registration
from cios.applications.flora.research_intelligence import standing_source_commission as commission


def valid():
    now = datetime.now(timezone.utc)
    stamp = lambda dt:dt.isoformat().replace("+00:00","Z")
    policy = {"schema":"groe-standing-source-registration-v1","decision_state":"approved",
              "authority_reference":"reviewed-source-policy","reviewer_sha":"a"*40,
              "valid_from":stamp(now-timedelta(minutes=1)), "valid_until":stamp(now+timedelta(days=20)),
              "categories":[{"category_id":"official-data","publisher":"Synthetic test issuer",
                "document_category":"official_statistics","prefixes":["https://example.org/data/"],
                "lanes":["structured"],"lawful_acquisition_reference":"test-acquisition",
                "cumulative_review_reference":"test-cumulative","terms_review_reference":"test-terms",
                "purpose_approval":"minimal_public_facts_owner_private_staging_and_retention",
                "exceptions":[],"max_revisions":100,"max_atoms_per_revision":20}]}
    pin=att.digest(policy)
    trust=att.Trust("a"*40,"test",pin)
    plan={"commit":"b"*40,"approval":"test-release-only","expires":int(time.time())+3600,
          "policy":policy,"policy_sha256":pin}
    return plan,trust


@pytest.fixture
def owned(tmp_path):
    path=tmp_path/"document-lifecycle.json"
    document={"schema_version":"1.0","revisions":[{"url":"https://example.org/data/old",
        "sha256":"c"*64,"lifecycle":"withdrawn"}],"existing_metadata":"preserve"}
    path.write_text(json.dumps(document))
    return path,document


def test_install_only_exact_policy_no_revision_mutation(owned):
    path, old = owned
    plan,trust=valid()
    result=commission.apply(path,plan,trust=trust)
    assert result["state"]=="installed" and result["source_revision_writes"]==0
    assert json.loads(path.read_text())==old|{registration.POLICY:plan["policy"]}
    assert json.loads((path.parent/commission.ATTEMPT/"before.json").read_text())==old
    current=path.read_bytes()
    assert commission.apply(path,plan,trust=trust)["state"]=="already_installed_no_write"
    assert path.read_bytes()==current


@pytest.mark.parametrize("bad",["pin","reviewer","expired","commit","extra"])
def test_unapproved_or_stale_never_writes(owned,bad):
    path,_=owned; raw=path.read_bytes(); plan,trust=valid()
    if bad=="pin": plan["policy_sha256"]="f"*64
    if bad=="reviewer": trust=att.Trust("z"*40,trust.subject,trust.source_pin)
    if bad=="expired": plan["expires"]=int(time.time())-1
    if bad=="commit": plan["commit"]="not-sha"
    if bad=="extra": plan["policy"]["new_authority"]=True
    with pytest.raises((ValueError,PermissionError)):
        commission.apply(path,plan,trust=trust)
    assert path.read_bytes()==raw and not (path.parent/commission.ATTEMPT).exists()


def test_missing_lifecycle_not_seeded(tmp_path):
    path=tmp_path/"document-lifecycle.json"; plan,trust=valid()
    assert commission.apply(path,plan,trust=trust)["state"]=="uninitialised_no_write"
    assert not path.exists()


def test_existing_different_policy_never_replaced(owned):
    path,old=owned; plan,trust=valid()
    path.write_text(json.dumps(old|{registration.POLICY:{"historical":"preserve"}}))
    raw=path.read_bytes()
    with pytest.raises(PermissionError):
        commission.apply(path,plan,trust=trust)
    assert path.read_bytes()==raw


def test_incomplete_existing_attempt_not_replayed(owned):
    path,_=owned; plan,trust=valid(); raw=path.read_bytes()
    (path.parent/commission.ATTEMPT).mkdir()
    assert commission.apply(path,plan,trust=trust)["state"]=="already_attempted_no_write"
    assert path.read_bytes()==raw
