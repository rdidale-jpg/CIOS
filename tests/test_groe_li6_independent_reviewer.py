"""Exact group and issuer-label archive, with offline synthetic row fixtures."""
import base64
from copy import deepcopy
from datetime import datetime,timedelta,timezone
from hashlib import sha256
import io,json,zipfile
import pytest
from tools.research import groe_li7_reviewer as reviewer

ROWS={
    2025:"""Net income   18,301   17,117   7
Underlying other income   6,120   5,597   9
Operating lease depreciation   (1,454)   (1,325)   (10)
Underlying net interest income   13,635   12,845   6
""",
    2024:"""Net income   17,117   17,932   (5)
Underlying other income   5,597   5,123   9
Operating lease depreciation   (1,325)   (956)   (39)
Underlying net interest income   12,845   13,765   (7)
""",
}

def reader(url,digest,page):
    original=next(o for o in reviewer.ORIGINALS if o[:3]==(url,digest,page))
    return ROWS[original[3]]

@pytest.fixture
def config():
    _,_,result=reviewer.verify_group(reader)
    return dict(scope=dict(owner_id='fixture-owner',workspace_id='fixture-workspace',enterprise_id='fixture-twin'),
        policy_id='fixture-policy',allowed_axes=sorted({(a['scope'],a['metric'],a['basis'],'actual',a['currency']) for a in result['atoms']}),
        semantic_labels=deepcopy(reviewer.LABELS),semantic_review_reference='fixture-signoff',
        review_confidence=100,valid_until=(datetime.now(timezone.utc)+timedelta(days=1)).isoformat().replace('+00:00','Z'),max_atoms=9)

def test_exact_complete_archive(config):
    packet=reviewer.packet_for_review(config,True,reader=reader)
    raw=base64.b64decode(packet['archive'])
    assert packet['review']['archive_sha256']==sha256(raw).hexdigest()
    assert packet['offer']['complete_group_sha256']==reviewer.GROUP_SHA
    assert packet['offer']['archive_sha256']==packet['review']['archive_sha256']
    assert packet['queue']['groups'][0]['scope']==config['scope']
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        evidence=[json.loads(r)['payload'] for r in archive.read('records/evidence.ndjson').splitlines()]
        observations=[json.loads(r)['payload'] for r in archive.read('records/observation.ndjson').splitlines()]
        assert len(evidence)==len(observations)==9
        assert {r['dot_lineage']['source_reported_label'] for r in evidence}==set(reviewer.LABELS.values())
        assert sorted(reviewer.delivery._digest(r) for r in evidence)==packet['review']['claim_fingerprints']
    assert reviewer.packet_for_review(config,False,reader=reader)['offer'] is None

@pytest.mark.parametrize('fault',['semantic','extra_axis','short_group','duplicate_row','wrong_original_row','unreconciled'])
def test_whole_group_holds(config,fault):
    def faulty(*args):
        row=reader(*args)
        if fault=='short_group':return row.replace('Net income','Missing label')
        if fault=='duplicate_row':return row+row
        if fault=='wrong_original_row':return row.replace('6,120','6,121').replace('13,635','13,634')
        if fault=='unreconciled':return row.replace('13,635','13,634')
        return row
    if fault=='semantic':config['semantic_labels']['net_operating_income']='Statutory income'
    if fault=='extra_axis':config['allowed_axes'].append(('x','y','z','actual','GBP'))
    with pytest.raises(ValueError,match='Independent group review held'):
        reviewer.packet_for_review(config,True,reader=faulty)
