from dataclasses import replace
from hashlib import sha256
import pytest
from tools.research import groe_factory_verify as ver, groe_factory_reviewer as reviewer
from tools.research import groe_factory_html as html
from tests.test_groe_li6_factory_delivery import example, CHECKPOINT, BLOB
from tests.test_groe_li8_factory_reviewer import catalogued

DOC = b'''<!doctype html><html><body>
<h1 id="subject">Example</h1><p id="scope">Group</p>
<p id="period">2025</p><p id="basis">Reported</p><p id="unit">GBP</p>
<table id="results"><caption>Results</caption><thead><tr><th>Measure</th><th>2025</th></tr></thead>
<tbody><tr><th>Revenue</th><td>1,234</td></tr></tbody></table></body></html>'''

def test_exact_html_table_and_elements():
    assert ver.source_select(DOC,'html',('table','Results','Revenue','2025')) == '1,234'
    assert ver.source_select(DOC,'html',('table','results','Revenue','2025')) == '1,234'
    assert ver.source_select(DOC,'html',('element','scope')) == 'Group'

@pytest.mark.parametrize('bad',[
    DOC.replace(b'<p id="scope">',b'<p hidden id="scope">'),
    DOC.replace(b'<p id="scope">',b'<p style="display:none" id="scope">'),
    DOC.replace(b'<p id="scope">',b'<p aria-hidden="true" id="scope">'),
    DOC.replace(b'<p id="scope">',b'<p id="scope">X</p><p id="scope">'),
])
def test_hidden_or_ambiguous_context_holds(bad):
    with pytest.raises(html.HTMLHold): ver.source_select(bad,'html',('element','scope'))

@pytest.mark.parametrize('bad',[
    DOC.replace(b'<td>1,234',b'<td colspan="2">1,234'),
    DOC.replace(b'<td>1,234',b'<td rowspan="2">1,234'),
    DOC.replace(b'<td>1,234',b'<td><script>1,234</script>'),
    DOC.replace(b'<th>Revenue',b'<td>Revenue'),
    DOC.replace(b'</tbody>',b'<tr><th>Revenue</th><td>999</td></tr></tbody>'),
    DOC.replace(b'</body>',b'<table id="results"><caption>Results</caption></table></body>'),
])
def test_ambiguous_or_unsupported_table_holds(bad):
    with pytest.raises(html.HTMLHold): ver.source_select(bad,'html',('table','Results','Revenue','2025'))

def test_full_group_six_industry_html_dry_review():
    groups=[];rows={};plans=[];originals={};config={'schema':reviewer.SCHEMA,'policies':[],'bindings':[]}
    for sector in ('banking','aviation','government','technology','telecommunications','energy'):
        group,row,plan,original=example(sector)
        # Preserve candidate facts; construct a synthetic issuer document for
        # all approved semantic axes. Nothing is live or source-authorised.
        rule=plan.semantics.rules[0]; src=plan.sources[0]
        vals=(rule.subject,rule.scope,rule.period,rule.basis,rule.unit)
        fields=''.join(f'<p id="axis{i}">{v}</p>' for i,v in enumerate(vals))
        value=ver.pointer(row,rule.candidate_pointer)
        document=(f'<html><body>{fields}<table id="r"><tr><th>Measure</th><th>Value</th></tr><tr><th>Revenue</th><td>{value}</td></tr></table></body></html>').encode()
        pair=(src.pair[0],sha256(document).hexdigest()); originals[pair]=document
        group=replace(group,pairs=(pair,))
        rule=replace(rule,source=pair,format='html',selector=('table','r','Revenue','Value'),context=tuple((('element',f'axis{i}'),v) for i,v in enumerate(vals)))
        plan=replace(plan,semantics=replace(plan.semantics,rules=(rule,)),sources=(replace(src,pair=pair),))
        p,b=catalogued(group,plan);config['policies'].append(p);config['bindings'].extend(b)
        groups.append(group);rows[group.digest]=(row,BLOB)
    result=reviewer.run(groups,rows,config,checkpoint=CHECKPOINT,read_original=lambda *pair:originals[pair])
    assert result['outcomes']=={'verified_unsigned':6}
    # Changed original bytes cannot be admitted despite matching visible text.
    result=reviewer.run(groups,rows,config,checkpoint=CHECKPOINT,read_original=lambda *pair:originals[pair]+b'\n')
    assert result['outcomes']=={'independent_review_hold':6}
