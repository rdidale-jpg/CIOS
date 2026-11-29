"""Read-only presentation of the retained Lloyds Researcher assessment."""

from dataclasses import asdict
from html import escape
import json

from . import intelligence_presentation as presentation
from . import lloyds_financials as finance
from .enterprise_intelligence.models import stable_hash
from .research_intelligence import model


def evidence_inputs(facts, *, data=None):
    """Bind to the eligible public owner projections, including current financial source revisions."""
    result = {key: (item, stable_hash(asdict(item))) for key, item in facts.items() if presentation.eligible(item)}
    if data is None:
        data = finance.current()
    for key, scope, metric, end, start in (
        ('Q3-income', finance.GROUP, 'u_net', '2026-09-30', None),
        ('Q3-profit', finance.GROUP, 'pbt', '2026-09-30', None),
        ('Q3-profit-prior', finance.GROUP, 'pbt', '2025-09-30', None),
        ('Q3-remediation', finance.GROUP, 'u_remediation', '2026-09-30', None),
        ('Q3-remediation-prior', finance.GROUP, 'u_remediation', '2025-09-30', None),
        ('Q3-cost', finance.GROUP, 'u_cost', '2026-09-30', None),
        ('Q3-cost-prior', finance.GROUP, 'u_cost', '2025-09-30', None),
        ('H1-Lloyds-profit', finance.GROUP, 'pbt', '2026-06-30', None),
        ('H1-Lloyds-deposits', finance.GROUP, 'peer_deposits', '2026-06-30', ''),
        ('H1-BCB-loans', finance.MANAGEMENT_BUSINESSES[0], 'business_net_loans', '2026-06-30', ''),
        ('FY25-BCB-loans', finance.MANAGEMENT_BUSINESSES[0], 'business_net_loans', '2025-12-31', ''),
        ('H1-CIB-loans', finance.MANAGEMENT_BUSINESSES[1], 'business_net_loans', '2026-06-30', ''),
    ):
        pair, = finance.select(data, (metric,), end, scope=scope, start=start)
        if pair and presentation.eligible(pair[1]):
            row, item = pair
            result[key] = (item, stable_hash(row.model_dump(mode='json')))
    for row, item in finance.peer_profit_rows():
        if str(row.period.end) == '2026-06-30' and presentation.eligible(item):
            result['H1-NatWest-profit'] = (item, stable_hash(row.model_dump(mode='json')))
    for row, item in finance.peer_deposit_rows():
        if presentation.eligible(item):
            result['H1-NatWest-deposits'] = (item, stable_hash(row.model_dump(mode='json')))
    return result


def load():
    path = model.REPO / 'docs/flora-runtime/research-intelligence-v2/lloyds-executive-assessment-v1.json'
    try:
        data = json.loads(path.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return None
    return data if data.get('enterprise_id') == 'BK-ENT-001' else None


def status(finding, inputs):
    missing = [key for key in finding['evidence'] if key not in inputs]
    changed = [key for key, digest in finding['evidence'].items() if key in inputs and inputs[key][1] != digest]
    return missing, changed


# Opening labels and qualification questions share the assessment's exact evidence gate.
OPENING = {
    'portfolio': ('Follow the brand to the business that serves the customer',
                  'Which customer, channel and decision owner are in scope?'),
    'earnings': ('Profit recovered faster than the cost base',
                 'Which savings survive parallel running and the cost of change?'),
    'commercial': ('Two commercial businesses serve different needs',
                   'Is the issue business origination or institutional cash, trade and payments?'),
    'mortgage': ('One mortgage check sped up. Follow the rest of the journey.',
                 'What happened to completion times, exceptions and cost per application?'),
    'wealth': ('New accounts show activity. Funded balances determine its value.',
               'How much funded business stayed and what did it contribute after servicing costs?'),
    'peer': ('Compare Lloyds and NatWest on the same reporting period',
             'How much of the gap is explained by portfolio, capital and credit costs?'),
    'payments': ('Acquisition, a settlement pilot and adoption need different proof',
                 'Which customer use case has a measured result or a live delivery gap?'),
    'renewal': ('Renewal and AI depend on running a reliable service',
                'Where did service continuity or net cost improve after the change?'),
}


def opening(facts, stream, target, *, data=None):
    assessment = load()
    if not assessment:
        return ''
    inputs = evidence_inputs(facts, data=data)
    entries = []
    for finding in assessment['findings']:
        if finding['perspectives'][0] != stream or any(status(finding, inputs)):
            continue
        label, question = OPENING[finding['id']]
        url = target.split('#', 1)[0] + '#finding-' + finding['id']
        for key in finding['evidence']:
            presentation.note_editorial_sources(inputs[key][0].sources)
        entries.append(
            f'<a class="canvas-region" data-canvas-region="analysis" href="{escape(url, quote=True)}">'
            f'<strong>{escape(label)}</strong><span>{escape(question)}</span></a>'
        )
    if not entries:
        return ''
    return ('<section class="ll-opening-read" aria-label="Executive findings">'
            '<h2>What to investigate</h2><nav aria-label="Investigate these findings">' + ''.join(entries) + '</nav></section>')


def swot(facts, target):
    assessment = load()
    if not assessment:
        return ''
    inputs = evidence_inputs(facts)
    findings = {item['id']: item for item in assessment['findings']}
    body = '<section class="ll-assessed-swot"><h2>Assessed SWOT</h2><div>'
    for entry in assessment['swot']:
        finding = findings[entry['finding']]
        missing, changed = status(finding, inputs)
        label = entry['category'].split(' · ', 1)[0] if missing or changed else entry['category']
        reading = 'Reassessment needed' if missing or changed else entry['reading']
        url = target.split('#', 1)[0]+'#finding-'+finding['id']
        body += (f'<a data-canvas-region="analysis" class="canvas-region" href="{escape(url, quote=True)}">'
                 f'<strong>{escape(label)}</strong><span>{escape(reading)}</span></a>')
    body += '</div><p class="lp-basis">Working Researcher assessment. Opportunity here refers to a Lloyds strategic option.</p></section>'
    return body


def landscape_interpretation(assessment, inputs):
    finding = assessment.get('landscape')
    if not finding:
        return ''
    body = '<section class="ll-finding" id="landscape-interpretation" tabindex="-1"><h3>Customer reach and mortgage position</h3>'
    if any(status(finding, inputs)):
        return body + '<p><strong>Reassessment needed</strong></p></section>'
    body += '<p>' + escape(finding['conclusion']) + '</p>'
    body += '<details><summary>Inspect the comparison and evidence</summary><dl>'
    for label, key in (
        ('Assessment date', 'assessed'), ('Evidence cut-off', 'cutoff'), ('Scope', 'scope'),
        ('Why it matters', 'significance'), ('Alternative explanation', 'alternative'),
        ('Counter-evidence', 'counter'), ('What remains unresolved', 'unknown'),
        ('What would change this reading', 'reassess'),
    ):
        body += f'<dt>{label}</dt><dd>{escape(finding[key])}</dd>'
    body += '</dl>'
    for key in finding['evidence']:
        item = inputs[key][0]
        presentation.note_editorial_sources(item.sources)
        body += presentation.render(item, compact=True)
    return body + '</details></section>'


def render(facts, stream, navigate):
    assessment = load()
    if not assessment:
        return '<p>The retained assessment is unavailable.</p>'
    inputs = evidence_inputs(facts)
    body = ('<section class="ll-assessment"><h2>Executive Intelligence Assessment</h2>'
            f'<p class="lp-basis">Working Researcher interpretation · {escape(assessment["version"])} · '
            f'Evidence through {escape(assessment["cutoff"])} · {escape(assessment["review_status"])}.</p>')
    body += '<details><summary>Assessment scope and limitations</summary><dl>'
    for name, definition in assessment['coverage'].items():
        body += f'<dt>{escape(name)}</dt><dd>{escape(definition)}</dd>'
    body += '</dl><p>Prepared '+escape(assessment['prepared'])+' · '+escape(assessment['process'])+'</p>'
    body += '<p>Lineage · '+escape('; '.join(assessment['lineage']))+'</p></details>'
    if stream == 'forces':
        body += '<details><summary>SWOT and competing explanations</summary><dl>'
        for entry in assessment['swot']:
            finding = next(item for item in assessment['findings'] if item['id'] == entry['finding'])
            missing, changed = status(finding, inputs)
            if not missing and not changed:
                body += '<dt>'+escape(entry['category'])+'</dt><dd>'+escape(entry['reading'])+'</dd>'
        body += '</dl></details>'
    for finding in sorted(assessment['findings'], key=lambda item: item['perspectives'][0] != stream):
        missing, changed = status(finding, inputs)
        identity = escape(finding['id'], quote=True)
        body += f'<article class="ll-finding" id="finding-{identity}" tabindex="-1"><h3>'
        summary = 'Finding '+finding['id'] if missing or changed else finding['title']
        body += escape(summary)+'</h3>'
        if missing or changed:
            body += '<p><strong>Reassessment needed</strong></p>'
            for explanation, keys in (('Evidence unavailable', missing), ('Evidence revised', changed)):
                if keys:
                    body += f'<p>{explanation} · {escape(", ".join(keys))}</p>'
            body += '<p>Return this finding to the Researcher for review against current evidence.</p></article>'
            continue
        body += '<p class="lp-basis">'+escape(finding['status'])+' · '+escape(finding['scope'])+'</p>'
        body += '<p>'+escape(finding['conclusion'])+'</p>'
        body += '<p class="ll-sales-question"><strong>Ask next</strong> '+escape(OPENING[finding['id']][1])+'</p>'
        body += '<details><summary>Inspect reasoning and evidence</summary><dl>'
        for label, key in (('Why it matters','significance'), ('Alternative explanation','alternative'),
                           ('Counter-evidence','counter'), ('What remains unresolved','unknown'),
                           ('Management response','response'), ('Executive decision','decision'),
                           ('What would change this reading','reassess')):
            body += f'<dt>{label}</dt><dd>{escape(finding[key])}</dd>'
        body += '</dl><p>Domains · '+escape(', '.join(finding['domains']))+'</p>'
        for key in finding['evidence']:
            item = inputs[key][0]
            presentation.note_editorial_sources(item.sources)
            body += presentation.render(item, compact=True)
        body += '</details>'
        body += ''.join(navigate(*route) for route in finding['routes'])
        body += '</article>'
    if stream == 'landscape':
        body += landscape_interpretation(assessment, inputs)
    return body+'</section>'
