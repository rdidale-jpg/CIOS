"""P7.5 bounded reuse of existing Source-owned public disclosures.

No research payload or source permissions are loaded at runtime. A selected
observation must be returned by the existing route owner with its exact
retained revision. Questions are analytical gaps, not claims or organisation
charts. New Dot facts and changed source originals stay outside this module.
"""
from decimal import Decimal, InvalidOperation
import hashlib
import json
from html import escape as e

from .mundara_p6_enterprises import _safe_rows

ROOT = '/mundara/uk'
# Only the first two records are exact, claim-level Dot revalidations. The
# other readings are existing main evidence contextualising the catch-up queue.
# Each selection is an explicit route + id + revision; names never grant access.
EXACT_DOT_REUSE = {
    'DOT09-HCTX': (ROOT+'/banking/hsbc-uk', 'r31-hsbc-adoption',
                  'e3b601b52275a3ea888b76357d80df5133115b9519c7f991bc6352b6a9c3ad31'),
    'TEL6-O035': (ROOT+'/telecommunications/bt', 'bt-h127-service-revenue',
                  'bb1bf3c2d3a921300e0762cab6725bc8d7299cdd88c02c241f9fdfa4c11fbc16'),
}

# (operating question, exact reviewed row ID(s)). Empty selections or missing
# rows yield a question only. Do not map new evidence by slugs or source URL.
JOURNEYS = {
    ROOT+'/banking/hsbc-uk': ('Trade customers and the ring-fenced bank', (
        ('Customer needs', 'Which UK banking customers and trade flows belong to this reporting entity?', ()),
        ('Trade platform', 'What was disclosed historically about trade-client migration, and what is still current?', ('r31-hsbc-adoption',)),
        ('Service economics and controls', 'Which comparable UK bank results, transaction outcomes and control responsibilities are verified?', ()),
    )),
    ROOT+'/telecommunications/bt': ('From network access to paid services', (
        ('Network reach and take-up', 'Which premises can receive service, and which have connected?', ('bt-openreach',)),
        ('Service and revenue', 'What changes in adjusted service revenue and reported revenue are supported on their separate bases?', ('bt-h127-service-revenue',)),
        ('Service delivery', 'Which named service relationships and programme outcomes are established, rather than planned?', ('bt-business-ai-ops',)),
        ('Accountability', 'Which business-unit cost, investment and delivered service outcomes can be reconciled?', ()),
    )),
    ROOT+'/aviation/ryanair': ('From flight capacity to airline returns', (
        ('Passenger demand', 'Which passenger and utilisation measures refer to the group, rather than UK-only operations?', ('p59-ryanair-returns',)),
        ('Unit economics', 'What reported fare and ancillary measures describe passenger economics?', ('p59-ryanair-unit',)),
        ('Delivery and control', 'Which operating entities, fleet obligations, cost drivers and technology relationships are evidenced?', ()),
    )),
    ROOT+'/aviation/virgin-atlantic': ('Network demand, utilisation and returns', (
        ('Traffic and utilisation', 'Which group passenger and load-factor measures are reported?', ('p59-virgin-atlantic-traffic',)),
        ('Reported returns', 'How do revenue and statutory results compare without substituting adjusted earnings?', ('p59-virgin-atlantic-results',)),
        ('Delivery', 'What is known about legal operator boundaries, fleet and distribution dependencies?', ()),
    )),
    ROOT+'/aviation/gatwick': ('Airport capacity, passengers and economics', (
        ('Traffic and returns', 'What is reported for the airport operator and its passenger activity?', ('p59-gatwick-traffic',)),
        ('Capacity and investment', 'Which capacity milestones are decisions, targets or actual delivered capacity?', ('p59-gatwick-capacity',)),
        ('Operational responsibility', 'Which airside, baggage, technology and supplier outcomes are verified?', ()),
    )),
    ROOT+'/energy/neso': ('System operation, planning and market coordination', (
        ('System role', 'How does the disclosed system operation remit differ from owning transmission assets?', ('p59-neso-remit',)),
        ('Operational interfaces', 'Which balancing, planning and settlement responsibilities are measured at the appropriate perimeter?', ()),
        ('Funding and performance', 'Which regulated cost flows and service outcomes can be reconciled?', ()),
    )),
    ROOT+'/central-government/dwp': ('Public service delivery and commercial stewardship', (
        ('Service channels', 'What is disclosed about channel modernisation, distinct from a commercial saving?', ('p59-r4-priority-02-context',)),
        ('Value for money', 'What reported saving refers to the commercial team rather than whole-department spend?', ('p59-r4-priority-02',)),
        ('Delivery accountability', 'Which services, citizen outcomes and accountable programmes are independently established?', ()),
    )),
    ROOT+'/technology/arm': ('IP licensing, royalties and future silicon', (
        ('Intellectual property economics', 'Which reported revenue components arise from agreements or royalties?', ('arm-revenue',)),
        ('Future commercial delivery', 'Which announced silicon and cloud milestones are still prospective?', ('arm-silicon','arm-oci-roadmap')),
        ('Customer outcomes', 'Which unit volumes, commitments and costs are independently reported on a compatible basis?', ()),
    )),
    ROOT+'/technology/vodafonethree': ('Network integration and customer service', (
        ('Combined operating role', 'Which organisation and brand boundaries are disclosed?', ('r2-breadth-vodafonethree',)),
        ('Operating progress', 'Which integration milestones, coverage denominators and customer outcomes are actually measured?', ()),
        ('Economics and suppliers', 'What same-perimeter earnings and independently confirmed supplier scopes are available?', ()),
    )),
    ROOT+'/technology/cityfibre': ('Wholesale fibre access and partner delivery', (
        ('Network provision', 'Which infrastructure activities are distinct from retail service?', ('r2-breadth-cityfibre',)),
        ('Partner offers', 'Which wholesale connectivity offers are described, not assumed signed contracts?', ('r2-breadth-ecosystem-cityfibre',)),
        ('Investment and adoption', 'What measured build, take-up, finance and delivery outcomes are supported?', ()),
    )),
    ROOT+'/telecommunications/giffgaff': ('Retail service and host networks', (
        ('Host access', 'Which disclosed host-network responsibilities are distinct from the retail brand?', ('p510-giffgaff-role',)),
        ('Service operation', 'Which customer service, distribution and usage outcomes are independently measured?', ()),
        ('Economics', 'What brand-specific economics and contractual responsibilities can be attributed without adding host-network totals?', ()),
    )),
    ROOT+'/telecommunications/pxc': ('Wholesale connectivity during integration', (
        ('Wholesale role', 'How is the disclosed wholesale brand distinguished from its parent and retail broadband?', ('p59-pxc-ownership',)),
        ('Delivery and integration', 'What has been delivered, and which service and integration outcomes are still unverified?', ()),
        ('Economics and accountability', 'Which legal reporting perimeter, roles and supplier terms are independently supported?', ()),
    )),
}

# Group identical pins only when the reviewed document underlies each row.
REVISIONS = {
    'r31-hsbc-adoption': EXACT_DOT_REUSE['DOT09-HCTX'][2],
    'bt-h127-service-revenue': EXACT_DOT_REUSE['TEL6-O035'][2],
    'bt-openreach': '3627c4c7f670b4f35dfbcef5d83dca039f48f03bc13458c8db1f0b2b822b077b',
    'bt-business-ai-ops': 'ab53a91919ca1c2436e54397750b23edd0df0a310f62bc3674730aca70cf7b4d',
    'p59-ryanair-returns': 'c48a41798e0805d2875fdd358529257613c6cf5e594223bc43ae0e98db31b20a',
    'p59-ryanair-unit': 'c48a41798e0805d2875fdd358529257613c6cf5e594223bc43ae0e98db31b20a',
    'p59-virgin-atlantic-results': '8cb818182b01901dcb59b1b2c26b17547b7c3b78a9e381928a8c58d2067f5e61',
    'p59-virgin-atlantic-traffic': '8cb818182b01901dcb59b1b2c26b17547b7c3b78a9e381928a8c58d2067f5e61',
    'p59-gatwick-traffic': '14521af75b4de92adc26889dc8ae56d78283f23efc84aa767b782ebc45025e2e',
    'p59-gatwick-capacity': '14521af75b4de92adc26889dc8ae56d78283f23efc84aa767b782ebc45025e2e',
    'p59-neso-remit': '564c1afe5d3c64551712445abd86f1657505240bdccd56c9f586a88b555d66eb',
    'p59-r4-priority-02': '129acf333db1a90022d1b6528e89dc61b4d8402a0f5c8c4dbec35593b48fd817',
    'p59-r4-priority-02-context': '129acf333db1a90022d1b6528e89dc61b4d8402a0f5c8c4dbec35593b48fd817',
    'arm-revenue': 'a66666e92e58f568fcd9bffcc156243e5d70cb108469d96cbc76c395b0388201',
    'arm-silicon': 'a66666e92e58f568fcd9bffcc156243e5d70cb108469d96cbc76c395b0388201',
    'arm-oci-roadmap': 'd57da2ce9711d68c240ed657d8b91555f1fb0369f13427af16a3bc7a27636574',
    'r2-breadth-vodafonethree': '3db12dc49a245f14db0e401098bf8fba528d80d5c496b8198343255d3c14feb4',
    'r2-breadth-cityfibre': '1c081d74ae8a9048752b153c47ddfdc35b914d14f3cfe466d977344e96c5212e',
    'r2-breadth-ecosystem-cityfibre': '3466616baf922c1fb5757950dee8df2c3a8ba705d461d4f182cf5863a14de53c',
    'p510-giffgaff-role': 'c81d378c439439bc45fc45fbd9d40dca38d83a986f35ddf294f41d50d86f6aef',
    'p59-pxc-ownership': '7ec416b322898d0f48d631ffb4ac9f8ed70f0f819fd62b41182e26100c99b9e9',
}


# Digest of the exact retained semantic fields, including scope, period,
# locator and measures, not the source document alone.
ROW_DIGESTS = {'r31-hsbc-adoption': '0463dc922cfac834906a31c52bfc1fb2b2b45d4206ac0b2844c8c417898aab42', 'bt-h127-service-revenue': 'e6ae4d3676eb3070369417f7353a0e7fac8aec11f8d58cb0a59017583532b47e', 'bt-openreach': 'd4d9e6c3d1df728af0f87359ad125bbcdfcbb597cf955ae45170e0c070a2dc33', 'bt-business-ai-ops': '7b0afbfb22fe178eb4782599d6ec8ef7c87b61317c9484bd5609751f4047292d', 'p59-ryanair-returns': 'ccffb81c4bfe525f8d5b0fcab194c1dd6c812456f6d39451f57f469d0df81f4a', 'p59-ryanair-unit': '90d49ce089b8b394238f5b0d7f4f0dd795c67d4f1dd4367f1930445d3e8559ec', 'p59-virgin-atlantic-results': '759dc20a676add6dc9ec02b284b6dcae81e24f7e7ae686f8661baac1b95fe208', 'p59-virgin-atlantic-traffic': 'cf57384bc16c1987342518e453573d3a9c5a100f72d55ac230e08f1f4025bc27', 'p59-gatwick-traffic': '573ec5c514a2eb14db5b3458c888897d1e7c037be163bb99ca8c588d0a5de39d', 'p59-gatwick-capacity': '1eae23dab38432ac585d72013c8b19e503365a11a60b92ae628ef7ec333ab9ee', 'p59-neso-remit': '9d430c3a78db00cdb438f58b496d31d63eaf31216f44269c68cc0e051569c383', 'p59-r4-priority-02': 'f183dff209c7d7f49b615def6e4f8ca72c6db43e6803a215c30dd443cb027e54', 'p59-r4-priority-02-context': '6b0a11d43e8cdbd4c5eb052e6d367251474ba76c185b031e14b91c172fd241bc', 'arm-revenue': '4b0402e8695f0fb0981cea0f1e53e12af737e01de7e02b79e6fa7dc3b87325b7', 'arm-silicon': '0e57d93cfb1fd901287d3c0d6ad6936c5cd8b54a31eedf723b8c93a7abf6dd5b', 'arm-oci-roadmap': '66d89fdc90cc0268a7e333ade1dd8dca6351c24f9800d3504df2699e0c658680', 'r2-breadth-vodafonethree': '13514eae3b8b917eafad5b8012218eae3452cc093e13a151a83d36b1f6c426cc', 'r2-breadth-cityfibre': 'e80684e4b0e65537fd1c8c7241415544f250aaf5bdc0a1987d048aa91c0f94d9', 'r2-breadth-ecosystem-cityfibre': '5e291671a4ccc98d0fdfa77e7c0d087b7ded015154ef8848c613d5e7f0ab0a85', 'p510-giffgaff-role': '11c0577507256d0d16d209a99e46b42e6c8a9299a87e10339204e0a2fb56a114', 'p59-pxc-ownership': '429d2e1bd874d29de9cc147a619f395be2e0b6ef2e1bff43115fe0282957ced9'}

def _semantic_digest(row):
    fields = ('id','revision','topic','title','summary','perimeter','period','locator','metrics')
    return hashlib.sha256(json.dumps({key:row.get(key) for key in fields},sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()


def selected(path, records):
    """Re-evaluate exact existing row eligibility on every request."""
    journey = JOURNEYS.get(path)
    if not journey:
        return {}
    ids = {identifier for _, _, identifiers in journey[1] for identifier in identifiers}
    return {key: row for key, row in _safe_rows(records).items()
            if key in ids and row.get('revision') == REVISIONS[key]
            and all(row.get(k) for k in ('period','perimeter','locator','title','summary'))
            and _semantic_digest(row) == ROW_DIGESTS[key]}


def _bt_visual(row):
    """Two period comparisons from one existing reviewed group disclosure.

    Never compare reported revenue to adjusted service revenue as a margin
    or infer that the difference is a business division. No new Dot values.
    """
    labels = (('Revenue H1 FY26','Revenue H1 FY27','Reported total revenue'),
              ('Adjusted service revenue H1 FY26','Adjusted service revenue H1 FY27','Adjusted service revenue'))
    metrics = row.get('metrics', ())
    amounts = {}
    try:
        for m in metrics:
            if m['label'] in amounts or m['unit'] != 'GBP million':
                return ''
            value = Decimal(str(m['value']))
            if not value.is_finite() or value < 0:
                return ''
            amounts[m['label']] = value
        if set(amounts) != {key for prior,current,_ in labels for key in (prior,current)}:
            return ''
    except (KeyError, TypeError, AttributeError, InvalidOperation):
        return ''
    from .mundara_p53 import source_row
    result = []
    for prior,current,title in labels:
        largest = max(amounts[prior],amounts[current]) or Decimal(1)
        delta = amounts[current]-amounts[prior]
        items = ''.join(f'<li><span>{period}</span><div class="p73-track" aria-hidden="true"><i style="width:{amounts[key]/largest*100:.4f}%"></i></div><strong>£{amounts[key]:,}m</strong></li>'
                        for key,period in ((prior,'H1 FY26'),(current,'H1 FY27')))
        result.append(f'<article><h3>{e(title)}</h3><ul class="p73-bars">{items}</ul><p>Reported movement: {"+" if delta>=0 else "−"}£{abs(delta):,}m</p></article>')
    return ('<section class="p73-financial" data-p75-chart="bt-service-revenue"><h2>Two measures, two reporting bases</h2>'
            f'<p>{e(row["perimeter"])} · {e(row["period"])}</p>'+''.join(result)
            +'<p>Compare each pair over time. Total revenue and adjusted service revenue have different definitions; neither chart establishes why the change occurred.</p>'
            +'<details><summary>Original reviewed disclosure and basis</summary>'+source_row(row)+'</details></section>')


def render(path, view, records):
    if path not in JOURNEYS or view not in ('landscape','inside','forces'):
        return ''
    rows = selected(path, records)
    if not rows:
        return ''
    from .mundara_p53 import source_row
    from .mundara_p5 import link
    title, stages = JOURNEYS[path]
    chart = _bt_visual(rows['bt-h127-service-revenue']) if view == 'landscape' and 'bt-h127-service-revenue' in rows else ''
    heading = title if view != 'forces' else 'Evidence to monitor as the business changes'
    if view == 'landscape':
        return (chart+f'<section class="p73-journey" data-p75-journey="{e(path,quote=True)}"><h2>{e(heading)}</h2>'
                '<p>Explore reported operating activities and the questions that remain open.</p>'
                +link(path,'inside',text='Explore operating activities and evidence →')+'</section>')
    cards = []
    for name, question, ids in stages:
        matched = [rows[key] for key in ids if key in rows]
        facts = ''.join(f'<div data-p75-claim="{e(row["id"],quote=True)}"><p><strong>{e(row["title"])}</strong><br>{e(row["perimeter"])} · {e(row["period"])}</p><p>{e(row["summary"])}</p>'+source_row(row)+'</div>'
                        for row in matched)
        cards.append(f'<article class="p73-stage" data-p75-status="{"connected" if matched else "gap"}"><h3>{e(name)}</h3><p>{e(question)}</p>'
                     +('<details><summary>Reviewed disclosure</summary>'+facts+'</details>' if matched else '<p class="p73-gap">Further eligible evidence required.</p>')+'</article>')
    return (f'<section class="p73-journey" data-p75-journey="{e(path,quote=True)}"><h2>{e(heading)}</h2>'
            '<p>Selected eligible evidence and analytical questions; not a complete operating model or buying signal.</p>'
            '<div class="p73-map">'+''.join(cards)+'</div></section>')
