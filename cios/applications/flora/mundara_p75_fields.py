"""Native field-level readout of the existing eligible profile projection.

This module never reads a research checkpoint, resolves a new identity or
admits a claim. It receives the route owner's already-scoped public records
and typed statements, and does not cache them across requests.
"""
from html import escape as e
import json

ROOT = '/mundara/uk'
B, A = ROOT+'/banking', ROOT+'/aviation'

# Field labels explain the role, not an asserted organisation chart.
# All eight fields are explicit; no available field implies another is covered.
ROLE_LABELS = {
    B+'/natwest': ('Group/reporting perimeter', 'Funding, income, risk and returns',
                    'Banking and payment services', 'People and accountability',
                    'Banking systems and change delivery', 'External delivery relationships',
                    'Reported decisions and programmes', 'Reported outcomes and measures'),
    B+'/nationwide': ('Mutual and group perimeter', 'Member funding, lending and returns',
                    'Member services and integration', 'People and accountability',
                    'Platforms and migration', 'Delivery relationships',
                    'Reported decisions and programmes', 'Reported outcomes and measures'),
    B+'/barclays': ('UK, Group and legal perimeter', 'Banking economics and risk',
                    'Customer and markets workflows', 'People and accountability',
                    'Knowledge and routing technology', 'Delivery relationships',
                    'Reported decisions and programmes', 'Reported outcomes and measures'),
    B+'/starling': ('Bank, Group and Engine perimeter', 'Banking and software economics',
                    'Customer service and lending', 'People and accountability',
                    'Engine and digital delivery', 'Customer and supplier relationships',
                    'Reported decisions and programmes', 'Reported outcomes and measures'),
    A+'/british-airways': ('Airline and reporting perimeter', 'Airline economics and capacity',
                    'Passenger, fleet and recovery workflows', 'People and accountability',
                    'Continuity and technology delivery', 'Airport and supplier relationships',
                    'Reported decisions and programmes', 'Reported outcomes and measures'),
    A+'/heathrow': ('Operator and financing perimeter', 'Airport economics and capacity',
                    'Passenger and terminal workflows', 'People and accountability',
                    'Airport and back-office systems', 'Airline and supplier relationships',
                    'Reported decisions and programmes', 'Reported outcomes and measures'),
    A+'/nats': ('Regulated and group perimeter', 'Air navigation economics and capacity',
                    'Airspace and controller services', 'People and accountability',
                    'Systems and resilience', 'Service and delivery relationships',
                    'Reported decisions and programmes', 'Reported outcomes and measures'),
}

FIELDS = ('perimeter','economics','operations','accountability','technology',
          'relationships','decisions','measures')
VIEWS = ('landscape','landscape','inside','inside','inside','inside','forces','forces')
# A row is assigned once, based on its owner's explicit topic. No inference
# from title, slug, candidate ledger, or presence of a number.
TOPIC_FIELD = {'finance':'economics','economics':'economics','operations':'operations',
               'market':'operations','people':'accountability','organisation':'accountability',
               'tech':'technology','technology':'technology','partners':'relationships',
               'strategy':'decisions','timeline':'decisions'}
# A Growth programme can establish only its disclosed decision stage, not
# actual outcomes or procurement. This is the existing NATS exact owner ID.
ROW_FIELD = {'p59-growth-nats':'decisions'}
SUBJECTS = {
    B+'/natwest': ('research-subject:natwest-group-plc','NatWest Group plc'),
    B+'/nationwide': ('research-subject:nationwide-building-society-group','Nationwide Building Society Group'),
}
_REQUIRED = ('id','revision','period','perimeter','locator','title','summary','source_title','publisher','url','date')


def collect(path, records, lines):
    """Return distinct owner observations by field; conflicting IDs withhold.

    Repeated identical rows are one observation, never new evidence. A typed
    line is retained only for the exact existing subject, actual measurement,
    and a unique latest metric/period from the current owner.
    """
    if path not in ROLE_LABELS:
        return {}
    from .mundara_p6_enterprises import _safe_rows
    from .mundara_p73_depth import _typed
    groups = {key: [] for key in FIELDS}
    observed = set()
    for row in sorted(_safe_rows(records).values(), key=lambda row: row['id']):
        if not all(row.get(k) for k in _REQUIRED):
            continue
        if row.get('status') in ('withdrawn','held','superseded'):
            continue
        field = ROW_FIELD.get(row['id'], TOPIC_FIELD.get(row.get('topic')))
        # Exact duplicate aliases count once. Different scopes, periods, source
        # locators, measurement values or summaries are never collapsed.
        signature = (row['revision'], row.get('original_url') or row['url'],
                     row['perimeter'], row['period'], row['locator'], row['summary'],
                     json.dumps(row.get('metrics', []), sort_keys=True, ensure_ascii=False))
        if field is not None and signature not in observed:
            observed.add(signature)
            groups[field].append(('row', row))
    subject = SUBJECTS.get(path)
    if subject:
        # Selection is restricted to the known typed owner. A mixed-scope
        # conflict must not silently select one of the competing identities.
        for metric in sorted({line.metric for line, _ in lines}):
            pair = _typed(lines, metric)
            if pair is None:
                continue
            line, fact = pair
            if ((line.subject_id, line.subject_name) != subject or
                    line.revision_state == 'superseded' or
                    fact.measurement_state != 'actual' or
                    not all((line.measurement_id, line.source.source_revision,
                             line.source.locator, fact.scope, fact.period, fact.basis, fact.unit))):
                continue
            groups['economics'].append(('typed', pair))
    return groups


def render(path, view, records, lines):
    """Field-specific native details, using the existing source read renderers."""
    if path not in ROLE_LABELS or view not in VIEWS:
        return ''
    groups = collect(path, records, lines)
    if not any(groups.values()):
        return ''
    from .mundara_p53 import source_row, financial_line
    from .mundara_p5 import url
    labels = dict(zip(FIELDS, ROLE_LABELS[path]))
    result = []
    # The perimeter is explicitly a boundary, not an inferred identity claim.
    # Actual scopes are already attached to each connected disclosure.
    for key, target in zip(FIELDS,VIEWS):
        label = labels[key]
        if target != view:
            continue
        entries = groups[key]
        if key == 'perimeter':
            body = '<p>Read the reporting scope beside each disclosure. These records do not establish a new legal-entity identity or a complete group map.</p>'
        elif key == 'measures':
            body = ('<p>Read reported economics and operating disclosures for their stated measures. '
                    'A number, announced target or programme is not necessarily a measured outcome.</p>'
                    f'<p><a href="{e(url(path,"landscape"),quote=True)}#p75-fields">Reported economics</a> · '
                    f'<a href="{e(url(path,"inside"),quote=True)}#p75-fields">Operating disclosures</a></p>')
        elif not entries:
            body = '<p>No selected eligible disclosure for this field in this reading.</p>'
        else:
            detail = []
            for kind, entry in entries:
                if kind == 'row':
                    row = entry
                    detail.append(f'<article class="p75-claim" data-p75-claim="{e(row["id"],quote=True)}">'
                                  f'<h4>{e(row["title"])}</h4><p>{e(row["perimeter"])} · {e(row["period"])}</p>'
                                  f'<p>{e(row["summary"])}</p>{source_row(row)}</article>')
                else:
                    line, fact = entry
                    detail.append(f'<article class="p75-claim" data-p75-claim="{e(line.measurement_id,quote=True)}">'
                                  f'{financial_line(line,fact)}<p>Reviewed revision <code>{e(line.source.source_revision)}</code></p></article>')
            body = ''.join(detail)
        status = 'connected' if entries else 'boundary' if key in ('perimeter','measures') else 'gap'
        result.append(f'<details class="p75-field" data-p75-field="{key}" data-p75-status="{status}">'
                      f'<summary>{e(label)} · {len(entries)} selected</summary>{body}</details>')
    navigation = ' · '.join(f'<a href="{e(url(path,target),quote=True)}#p75-fields">{name}</a>'
                             for target,name in (('landscape','Overview'),('inside','Inside'),('forces','What’s changing'))
                             if target != view)
    count = sum(len(entries) for entries in groups.values())
    return ('<section class="p75-fields" id="p75-fields" aria-label="Field-level evidence">'
            '<h2>Evidence by field</h2>'
            f'<p>{count} distinct selected disclosures or typed measures across this profile. '
            'Read each field in context; not a completeness score or newly admitted research.</p>'
            f'<p>{navigation}</p>{"".join(result)}</section>')
