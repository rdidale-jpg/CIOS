"""Explicit capture of an evidenced research candidate into existing Pipeline."""

from . import easyjet_capabilities, intelligence_presentation as evidence, sales_pipeline
from .access import require_resource_scope
from .research_intelligence.registry import enterprise_reference
from .security import verified_service_read, verified_service_write

PATH = '/mundara/workspace/growth/accept'
RECORD = 'easyjet-channel'
ORIGIN = 'RCO-EJ-002'


def _disclosure():
    return easyjet_capabilities.fact(easyjet_capabilities._data(), 'AV-CHAT')


def _scope(headers, write=False):
    from .offers import _actor

    actor = _actor(headers, edit=write)
    return require_resource_scope(headers, 'commercial_context.edit' if write else 'commercial_context.view',
                                  enterprise_reference('easyjet').id, actor.workspace, require_acl=False)


@verified_service_read('commercial_context.view')
def panel(headers):
    from .mundara_experience import _link

    try:
        _scope(headers)
    except PermissionError:
        return ''
    fact = _disclosure()
    if not fact:
        return ''
    action = ''
    try:
        _scope(headers, write=True)
        action = (f'<form method="post" action="{PATH}">'
                  f'<input type="hidden" name="record" value="{RECORD}">'
                  '<label><input type="checkbox" name="confirm" value="yes" required> '
                  'Save this research candidate to my Pipeline</label>'
                  '<button type="submit">Accept as a discovery</button></form>')
    except PermissionError:
        pass
    return ('<section class="growth-record"><h2>Travel discovery channel</h2>'
            '<p>Investigate whether the disclosed handoff affects booking conversion or service effort. '
            'Buyer need, timing and budget are unconfirmed.</p>' + evidence.render(fact)
            + '<p>' + _link('/mundara/opportunities?tab=new&industry=aviation&record=easyjet-channel','Explore') + '</p>'
            + action + '</section>')


@verified_service_write('commercial_context.edit')
def submit(form, headers):
    if set(form) != {'record', 'confirm', 'csrf'} or form['record'] != [RECORD] or form['confirm'] != ['yes']:
        raise sales_pipeline.SalesValidationError('Confirm an eligible research candidate.')
    _scope(headers, write=True)
    if not _disclosure():
        raise sales_pipeline.SalesValidationError('This announcement is no longer available for capture.')
    record = sales_pipeline.create_opportunity('easyjet', ORIGIN, headers=headers)
    return '/flora/sales/'+record['id']
