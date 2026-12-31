"""Bounded public-source format/label readiness, without admission or grants."""
from copy import deepcopy
from decimal import Decimal
from io import BytesIO
from zipfile import ZipFile
import pytest

from tools.research import groe_factory_verify as ver, groe_li6_candidate_preparation as prep
from cios.applications.flora.blueprint_import.atomicity import validate_atomic_statement
from cios.applications.flora.memory.models import stable_observation_fingerprint

NS='''xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0"
 xmlns:table="urn:oasis:names:tc:opendocument:xmlns:table:1.0"
 xmlns:text="urn:oasis:names:tc:opendocument:xmlns:text:1.0"'''
CONTENT=f'''<office:document-content {NS}><office:body><office:spreadsheet>
<table:table table:name="Data"><table:table-row>
<table:table-cell office:value-type="string"><text:p>Units: £ millions. HMRC<text:s/></text:p></table:table-cell>
<table:table-cell office:value-type="float" office:value="12.51"><text:p>13</text:p></table:table-cell>
<table:table-cell office:value-type="string"><text:p>[No Data]</text:p></table:table-cell>
</table:table-row></table:table></office:spreadsheet></office:body></office:document-content>'''

def ods(xml=CONTENT, *, duplicate=False):
    stream=BytesIO()
    with ZipFile(stream,"w") as z:
        z.writestr("mimetype","application/vnd.oasis.opendocument.spreadsheet")
        z.writestr("content.xml",xml)
        if duplicate:z.writestr("content.xml",xml)
    return stream.getvalue()

def test_exact_display_value_and_literal_context():
    raw=ods()
    assert ver.source_select(raw,"ods",("text_fragment","Data",1,1,"£ millions"))=="£ millions"
    assert ver.source_select(raw,"ods",("text_fragment","Data",1,1,"HMRC"))=="HMRC"
    assert ver.source_select(raw,"ods",("display_integer","Data",1,2))=="13"
    for selector in (("display_integer","Data",1,3),("display_integer","Data",2,2),
                     ("display_integer","Other",1,2),("text_fragment","Data",1,1,"million"),
                     ("display_integer","Data",1,1)):
        with pytest.raises(ver.ReviewHold):ver.source_select(raw,"ods",selector)

@pytest.mark.parametrize("changed",[
    CONTENT.replace('office:value="12.51"','office:value="12.49"'),
    CONTENT.replace('office:value="12.51"','office:value="12.51" table:formula="of:=1+1"'),
    CONTENT.replace('office:value="12.51"','office:value="12.51" table:number-columns-repeated="2"'),
    CONTENT.replace('<text:p>13</text:p>','<text:p><text:a>13</text:a></text:p>'),
    '<!DOCTYPE a [<!ENTITY e "13">]>'+CONTENT,
    CONTENT.replace('table:name="Data"','table:name="Other"'),
])
def test_unsafe_or_inconsistent_ods_cell_held(changed):
    with pytest.raises(ver.ReviewHold):ver.source_select(ods(changed),"ods",("display_integer","Data",1,2))

def test_duplicate_zip_member_held():
    with pytest.warns(UserWarning):data=ods(duplicate=True)
    with pytest.raises(ver.ReviewHold):ver.source_select(data,"ods",("display_integer","Data",1,2))

def test_pdf_only_bounded_original_limit():
    big=b"%PDF"+b"x"*ver.MAX_ORIGINAL
    assert ver.original_size_allowed(big,"pdf")
    assert not ver.original_size_allowed(big,"html")
    assert not ver.original_size_allowed(big,"ods")
    assert not ver.original_size_allowed(b"abcd"+big[4:],"pdf")
    assert not ver.original_size_allowed(b"%PDF"+b"x"*ver.MAX_PDF_ORIGINAL,"pdf")
    assert not ver.original_size_allowed(b"","pdf")

@pytest.mark.parametrize("unit,exponent",[("£ 000",3),("£million",6),("£ millions",6)])
def test_exact_money_units_not_approximate_or_blank(unit,exponent):
    raw_axis=("revenue","Company","2025-01-01/2025-12-31","statutory","GBP million")
    vals=("Issuer","Revenue","Company","2025","statutory",unit)
    rule=ver.Rule(*raw_axis[:1],"Company",*raw_axis[1:], "decimal",("https://example.org/a","a"*64),
                  "json",("value",),tuple(((str(i),),x) for i,x in enumerate(vals)),("metrics",0,"value"),
                  ver.MoneyNormalization(raw_axis,vals,"signed"))
    assert ver.original_amount("12,000",rule)==Decimal(12000).scaleb(exponent-6)
    with pytest.raises(ver.ReviewHold):ver.original_amount("-",rule)

def test_precise_pre_tax_statement_preserves_canonical_identity_and_gate():
    a=dict(metric="profit_before_tax",period="2023-10-01/2024-09-30",currency="GBP",amount="182",
      scope="Standalone legal company",basis="Statutory",url="https://example.org/a",revision="a"*64,
      locator="Page 15",publisher="Example",published="2025-02-11",retrieved="2026-12-31")
    kw=dict(owner="test-twin",subject="easyJet plc",group_id="test-group",group_hash="b"*64,
            checkpoint="c"*40,path="docs/test",review_confidence=100,source_labels={"profit_before_tax":"Profit before tax"})
    records,claims=prep.monetary_records([a],**kw)
    e=records[0][-1];o=records[1][-1]
    assert e["metric_identity"]=="profit_before_tax"
    assert "financial_performance.metrics.profit_before_tax." in e["affected_attribute"]
    assert e["dot_lineage"]["source_reported_label"]=="Profit before tax"
    assert e["supported_claim"]==o["atomic_statement"]=="easyJet plc reported pre-tax profit GBP 182 million for the period ended 2024-09-30."
    assert o["observation_fingerprint"]==stable_observation_fingerprint("test-twin","financial_metric_reported",e["supported_claim"],e["affected_attribute"],"2024-09-30")
    assert not validate_atomic_statement("Profit before 2023 and after 2024 changed.").atomic
    assert not validate_atomic_statement("Example may report a profit.").atomic
    with pytest.raises(ValueError):prep.monetary_records([a|{"metric":"profit_before_and_after_tax"}],**kw)
