"""A1. Derive commercial judgements from eligible evidence. No persistence or authority."""

from dataclasses import dataclass
from datetime import date
from html import escape

from . import mundara_growth_evidence as growth
from .mundara_twin_evidence import published_evidence


TENDER = 'Tender submission'
PARTICIPATE = 'Request to participate'
ENGAGE = 'Market engagement'
EARLY = 'Early investigation'
MONITOR = 'Watch for a decision'
DELIVERY = 'Existing or allocated work'
HISTORY = 'Historical milestone'
CONTEXT = 'Context only'
HOLD = 'Evidence unavailable'
DISCOVERY = 'Discovery question'
FIT = 'Capability evidence'
REJECT = 'Unsupported match'
POTENTIAL = 'Potential opportunity'
PLANNING = 'Buyer planning'
SIGNALS = (PARTICIPATE, ENGAGE, EARLY, PLANNING)
VERSION = 'A1.1'
REVIEWED = date(2026, 12, 19)


@dataclass(frozen=True)
class Decision:
    """Reviewed interpretation tied to one admitted buyer and scope, never seller authority."""

    buyer: str
    scope: str
    reason: str
    test: str
    through: date
    residual: str = ''
    external_route: str = ''
    committed: bool = False
    contradiction: bool = False
    response: str = ''


def qualify(decision, row, today):
    if (
        decision.buyer != row.organisation
        or decision.scope != row.source_url
        or not decision.reason
        or not decision.test
        or decision.contradiction
    ):
        return HOLD
    if row.stage in {'Cancelled', 'Withdrawn', 'Superseded', 'Terminated'}:
        return HISTORY
    if row.deadline and row.deadline <= today.isoformat():
        return HISTORY if row.deadline < today.isoformat() else MONITOR
    if decision.committed:
        return DELIVERY
    if today > decision.through or today < REVIEWED:
        return MONITOR
    if row.kind == 'procurement' and row.deadline_kind == 'tender submission':
        if (
            row.stage == 'Tender notice'
            and row.deadline
            and decision.response
            and decision.residual
            and decision.external_route
        ):
            return TENDER
        return MONITOR
    if row.kind in {'award', 'partnership'}:
        return CONTEXT
    if decision.residual and decision.external_route:
        return POTENTIAL
    if row.kind == 'pipeline' and row.deadline_kind == 'engagement':
        return ENGAGE
    return PLANNING if row.kind == 'pipeline' else EARLY


# These bounds are review checkpoints for this decision, never inferred buyer deadlines.
OCDS = 'https://www.find-tender.service.gov.uk/api/1.0/ocdsRecordPackages/ocds-h6vhtk-'
DECISIONS = {
    'bc-alumni': Decision(
        'British Council',
        OCDS + '07c736',
        'Alumni UK needs discovery and delivery on its existing digital service.',
        'Confirm access, HubSpot constraints and amendments before deciding to bid.',
        date(2027, 1, 18),
        'Review journeys and data architecture before implementing changes.',
        'Open procedure',
        response='12:00 GMT',
    ),
    'invest-ni': Decision(
        'Invest Northern Ireland',
        OCDS + '07c792',
        'The agency seeks a CRM supplier. Existing Microsoft services require interoperability without prescribing a product.',
        'Check specification 6539628 and eligibility on eTendersNI.',
        date(2027, 1, 18),
        'Implement and support CRM, subject to integration and security requirements.',
        'Competitive flexible procedure',
        response='15:00 GMT',
    ),
    's1-ho-saru': Decision(
        'Home Office',
        OCDS + '06ef6e',
        'The Subject Access Request Unit plans a secure case platform and managed service. Stage 1 was anticipated in early January.',
        'Check for a tender notice and Jaggaer event itt_2022. Final assurance could change scope or stop the plan.',
        date(2027, 1, 15),
        'Test submission, case handling and managed-service boundaries.',
        'UK3 planned competition, subject to approval. No response window established.',
    ),
    'moj-probate': Decision(
        'Ministry of Justice',
        OCDS + '058ea0',
        'HMCTS is defining its next probate records service. The RFI requests responses by 6 January 2027.',
        'Check PQQ_641 in Jaggaer and which digital services could be separated from incumbent storage.',
        date(2027, 1, 5),
        'Secure retrieval, hosting and records management may be sourced together.',
        'UK2 market engagement only. July is the engagement horizon.',
    ),
    'home-office': Decision(
        'Home Office',
        OCDS + '07c591',
        'A data delivery plan covers governance and embedded capability across Migration & Borders.',
        'Identify eligible framework suppliers and remaining scope after internal handover.',
        date(2027, 1, 31),
    ),
    'nhs-fdp': Decision(
        'NHS England',
        OCDS + '07c7c7',
        'The 11 December UK2 update invites market input and announces a 19 January 2027 webinar. July is an engagement milestone.',
        'Verify the interest form, market questionnaire and incumbent transition scope. No contract period established.',
        date(2027, 1, 19),
    ),
    'nc-ip': Decision(
        'Government Commercial Agency',
        OCDS + '07c86c',
        'Cloud infrastructure registration was due 18 December. Written input is due 31 January for participants.',
        'Check whether registration is still possible before preparing a response.',
        date(2027, 1, 30),
    ),
}

CHALLENGES = {
    'hmrc-itsa-poc': (
        HISTORY,
        'The tender closed. Later award activity needs Source review.',
        'Verify notice 119365-2026 and signature before assessing any remaining work.',
    ),
    's1-gbr-retail': (
        MONITOR,
        'A later participation amendment makes the retained January date unsafe.',
        'Reconcile notice 120045-2026 before relying on any participation date.',
    ),
    'dwp-dasi': (
        MONITOR,
        'The initial feedback deadline was 16 November 2026. The estate contract has extension options.',
        'Verify any 2027 sessions. The 2028 engagement milestone does not reopen responses.',
    ),
    'ho-scbp': (
        MONITOR,
        'The supplier event was in May. The December milestone does not confirm another invitation.',
        'Find a current platform notice and separate modernisation from contracted support.',
    ),
    'll-frontier': (
        DELIVERY,
        'The supplier reports deployment. Seat adoption cannot establish a new licence requirement.',
        'Seek a buyer-confirmed gap outside the existing rollout.',
    ),
    'ej-growth': (
        MONITOR,
        'The operations centre and Jetstream are already in use.',
        'Check disruption outcomes and limits of existing tools before proposing changes.',
    ),
    'ba': (
        MONITOR,
        'BA reported progress and investment in an existing transformation.',
        'Find an outstanding Heathrow operational bottleneck and check delivery ownership.',
    ),
}


@dataclass(frozen=True)
class Review:
    key: str
    industry: str
    title: str
    disposition: str
    reason: str
    test: str
    source: str = ''
    published: str = ''
    link: str = ''
    scope: str = ''
    revision: str = ''
    locator: str = ''


# Named decisions that can be tested before a tender exists. A broad policy,
# acquisition, saving, investment or incumbent alone is insufficient.
QUESTIONS = {
    'bank-payments': (
        'Synchronisation is a future service target beyond the RTGS renewal.',
        'Check the Bank’s onboarding roadmap and which interfaces participants must change.',
    ),
    'nats': (
        'The proposed NR28 plan faces regulatory review.',
        'Which airspace work packages survive the CAA determination and require external delivery?',
    ),
    'defra-rpa-controls': (
        'Future scheme design depends on operating evidence.',
        'Confirm which assurance controls change and who will deliver them.',
    ),
}

# References into the existing Twin source projection, never copied evidence.
TWIN_QUESTIONS = {
    'easyjet-h126-fleet': (
        'aviation',
        'easyjet',
        'Fleet retirement could change maintenance and training demand.',
        'Which handovers remain unallocated after existing maintenance arrangements?',
    ),
    'grid-h127-projects': (
        'energy',
        'national-grid',
        'Sea Link consent and pending Eastern Green Links applications imply different decisions.',
        'Check the consent conditions, delivery packages and incumbent allocations for each link.',
    ),
    'bt-transformation': (
        'telecommunications',
        'bt',
        'An extended savings target leaves delivery choices to test.',
        'Which FY30 workstreams still have a measurable gap after internal delivery and existing partners?',
    ),
    'arm-oci-roadmap': (
        'technology',
        'arm',
        'A planned OCI introduction could require workload readiness testing.',
        'Verify the launch gate, UK demand and who funds compatibility testing.',
    ),
    'r2-next-po-horizon': (
        'central-government',
        'fujitsu',
        'A buyer business case separates transition and replacement responsibilities.',
        'Check each lot for awards and remaining scope. The exit does not establish a new Fujitsu sale.',
    ),
}


# Replacing the fact pack alone must not transfer a positive review to new evidence.
REVIEWED_ORIGINALS = {
    'bc-alumni': 'cec21adb6f4cb6b055b7e270347eae0473028ceb9f7309de45da0384d889be8b',
    'invest-ni': 'd6f04a4261189ebee12af588c7d667744daba42f8c38440ae71ef329b223c4f7',
    's1-ho-saru': 'dd1f95540469c4cb7cb935cdcd9358d98aa62e776bf0bbc7d94f4575bf48fd48',
    'moj-probate': '8ed380aba3a5661d8672fe53f362d202dfee54708a9eb24599eca08a918f0ea0',
    'home-office': '9ad324c2abe9d06d740b046a10ce9b8b443baf34cd560932fc1e696492ac18a6',
    'nhs-fdp': '78c0fde696d1e88afee30c9f399098e314aee4e88a5889522decbd63b5e153bc',
    'nc-ip': 'a0c35ce64b04f867ed8643c26e02b1bcba37afb61ca3bdf1d8400670d0d612b8',
    'bank-payments': '95fe497ddb19f534e4d5ad2e5b0cdd60d2da162af92047825295a3f9bd63ecf9',
    'nats': '5e84b3aebaa61492f72301015407091b5a08d9a5fb1c9d9360315cc3f2a032a4',
    'defra-rpa-controls': '17029992f88dfd04bc75064d0c8bd1b3e3ac620f56f932ae8933cb0a0c9f3924',
}


def assess(key, row, today):
    """Classify a retained record only after its owner has admitted the revision."""
    from .mundara_commercial import url

    tab = {'programme': 'programmes', 'award': 'new', 'partnership': 'new'}.get(row.kind, 'buying')

    def result(status, why, task):
        return Review(
            key,
            row.industry,
            row.title,
            status,
            why,
            task,
            row.evidence_url,
            row.published,
            url(tab, row.industry, key),
            row.organisation,
            row.original_sha256,
            row.locator,
        )

    try:
        published = date.fromisoformat(row.published)
        deadline = date.fromisoformat(row.deadline) if row.deadline else None
        end = date.fromisoformat(row.end_date) if row.end_date else None
    except ValueError:
        return result(HOLD, 'Inconsistent dates.', 'Check the original notice.')
    if (
        not row.organisation
        or not row.locator
        or not row.summary
        or published > today
        or deadline
        and deadline < published
    ):
        return result(HOLD, 'Source scope or sequence is unresolved.', 'Verify the buyer and dates.')
    if row.stage in {'Cancelled', 'Withdrawn', 'Superseded', 'Terminated'}:
        return result(HISTORY, row.stage, 'Verify the replacement scope and procedure.')
    if key in CHALLENGES:
        return result(*CHALLENGES[key])
    if key == 'renew-dft-street':
        return result(
            DELIVERY if end and end >= today else HISTORY,
            'The reported Kainos agreement has a conditional extension. A later performance report needs review.',
            'Check notice 119665-2026 and the extension decision before considering replacement.',
        )
    if row.kind == 'award' or key in {
        'ej-dhl',
        'ej-milan',
        'stansted-skylinks',
        'synergy',
        'defra-migration-gap',
    }:
        if end and end < today:
            return result(HISTORY, 'The stated term passed.', 'Check for an extension or successor award.')
        return result(
            DELIVERY,
            row.stage + '. Allocated or proposed scope limits new access.',
            'Verify remaining scope, signature and extension options before assuming a renewal.',
        )
    if row.kind in {'procurement', 'pipeline'} and deadline:
        if deadline < today:
            return result(
                HISTORY,
                f'The {row.deadline_kind} date passed on {row.deadline}.',
                'Find an amendment, successor notice or award before reopening.',
            )
        if deadline == today:
            return result(
                MONITOR,
                'The stated date is today. The response window may already have closed.',
                'Check the exact local cutoff and amendments immediately.',
            )
    if key in DECISIONS:
        decision = DECISIONS[key]
        # A new source, date, identity or scope needs its own review.
        if row != growth.RECORDS.get(key) or row.original_sha256 != REVIEWED_ORIGINALS.get(key):
            return result(HOLD, 'The reviewed record changed.', 'Reconcile the latest publication.')
        status = qualify(decision, row, today)
        if status in {HOLD, MONITOR}:
            return result(status, 'The decision needs a fresh buyer check.', decision.test)
        timing = f'Submit by {row.deadline} at {decision.response}.' if decision.response else ''
        why = ' '.join(filter(None, (decision.reason, decision.residual, decision.external_route, timing)))
        return result(status, why, decision.test)
    if key in QUESTIONS:
        if row != growth.RECORDS.get(key) or row.original_sha256 != REVIEWED_ORIGINALS.get(key):
            return result(HOLD, 'Buyer or programme changed.', 'Reassess the underlying source.')
        return result(EARLY if REVIEWED <= today <= date(2027, 1, 31) else MONITOR, *QUESTIONS[key])
    if key.startswith('renew-moj-'):
        return result(
            HISTORY,
            'An old pipeline entry is the only timing evidence.',
            'Find an updated competition notice.',
        )
    if key in {
        'odf5-tsb-integration',
        'odf5-virgin-money-integration',
        'odf5-telehouse',
        'odf5-luton',
        'dft-rail-reform',
    }:
        return result(
            MONITOR,
            'A completed milestone could lead to a separate delivery decision.',
            'Establish a specific outstanding work package and responsible buyer.',
        )
    return result(
        CONTEXT,
        row.stage + ' does not identify an outstanding external requirement.',
        'Seek a named decision, unmet outcome and delivery route.',
    )


def rollup(records, today):
    # An OCDS process is a single sourcing scope here. Never deduplicate by
    # supplier or title. A conflicting latest revision requires human review.
    from collections import defaultdict
    from dataclasses import replace

    groups = defaultdict(list)
    for key, row in records.items():
        identity = row.source_url if row.source_url.startswith(OCDS) else key
        groups[identity].append((key, row))
    for rows in groups.values():
        latest = max(row.published for _, row in rows)
        revisions = [(key, row) for key, row in rows if row.published == latest]
        key, row = min(revisions, key=lambda pair: (pair[0] not in DECISIONS, pair[0]))
        review = assess(key, row, today)
        if len({record for _, record in revisions}) > 1:
            review = replace(
                review,
                disposition=HOLD,
                reason='Conflicting revisions for one process.',
                test='Resolve the latest buyer instruction.',
            )
        yield review


def market(today=None):
    from .mundara_research_request import TWIN_PATHS
    from .mundara_r2 import provider_path

    today = today or date.today()
    rows = list(rollup(growth.published_records(), today))
    for key, (industry, slug, why, task) in TWIN_QUESTIONS.items():
        fact = next((r for r in published_evidence(slug, include_r2=True) if r['id'] == key), None)
        if fact and date.fromisoformat(fact['date']) <= today:
            path = TWIN_PATHS.get(slug) or provider_path(slug)
            view = {'partners': 'inside', 'timeline': 'forces', 'strategy': 'forces'}.get(
                fact['topic'], 'inside'
            )
            if key == 'r2-next-po-horizon':
                view = 'opportunities'
            rows.append(
                Review(
                    key,
                    industry,
                    fact['title'],
                    MONITOR,
                    why,
                    task,
                    fact['url'],
                    fact['date'],
                    path + '?view=' + view,
                    fact['publisher'],
                    fact['revision'],
                    fact['locator'],
                )
            )
    return rows


def describe(row):
    return (
        f'<p><strong>{escape(row.disposition)}</strong> · {escape(row.reason)}</p>'
        f'<p>Next check · {escape(row.test)}</p>'
    )


def card(row):
    from .mundara_experience import _link

    title = _link(row.link, row.title) if row.link else escape(row.title)
    source = _link(row.source, row.scope or 'Source') if row.source else escape(row.scope)
    proof = ''
    if row.revision:
        proof = (
            f'<details><summary>Evidence and revision</summary>{escape(row.locator)}'
            f'<p style="overflow-wrap:anywhere"><code>{escape(row.revision)}</code></p></details>'
        )
    return (
        f'<article class="growth-record" data-review="{escape(row.key)}"><h3>{title}</h3>'
        f'<small>{source} {escape(row.published)}</small>{describe(row)}{proof}</article>'
    )


# Exact cross-document links supplement shared claim IDs. An archetype match
# alone is useful for reviewing rejected pairs, never for asserting relevance.
CROSS_REFERENCES = {
    'r2-platform-oracle-lloyds-programme': {'r2-platform-oracle-lloyds-product'},
    'r2-platform-cisco-united-network': {'r2-platform-cisco-sdwan-offer'},
    'r2-platform-cisco-nestle-network': {'r2-platform-cisco-sdwan-offer'},
    'r2-platform-sap-harrods-integration': {'r2-platform-sap-btp-integration'},
    'r2-ibm-bbc-turbonomic': {'r2-next-ibm-turbonomic'},
}


def match(role, item):
    """Both inputs must have independently cleared the source lifecycle."""
    identifier, supplier, _, _, claim, _, _, _ = role
    if supplier != item.slug:
        return False
    return claim in item.sources or bool(CROSS_REFERENCES.get(identifier, set()).intersection(item.sources))


def role_industry(role):
    # Provider evidence without a reviewed UK buyer-sector link stays in
    # Technology. This is a directory attribution, not a UK delivery claim.
    key, _, _, customer = role[:4]
    if customer in {'lloyds', 'bt', 'national-grid', 'defra', 'easyjet'}:
        return {
            'lloyds': 'banking',
            'bt': 'telecommunications',
            'national-grid': 'energy',
            'defra': 'central-government',
            'easyjet': 'aviation',
        }[customer]
    if key in {
        'r2-accenture-boe-rtgs',
        'r2-cognizant-natwest-tyl',
        'r2-platform-snow-natwest-programme',
        'natwest-openai',
        'barclays-anthropic',
        'r2-breadth-quantexa-hsbc',
        'r2-breadth-quantexa-standard-chartered',
    }:
        return 'banking'
    if key in {
        'r2-ntt-british-airways',
        'r2-platform-salesforce-heathrow-programme',
        'r2-platform-oracle-heathrow-programme',
    }:
        return 'aviation'
    if key in {
        'r2-equal-experts-hmrc',
        'r2-version1-cafcass-case',
        'r2-version1-national-highways',
        'r2-kainos-national-highways-lab',
        'r2-kainos-dft-street-manager',
        'dwp-hpe',
        'dsit-deepmind',
        'r2-next-fujitsu-post-office-exit',
        'r2-dxc-post-office',
        'r2-node4-acas-case',
        'r2-kainos-nhs-uec',
        'nhs-sbs-oracle',
    }:
        return 'central-government'
    if key in {
        'r2-wipro-electricity-northwest',
        'r2-platform-sap-centrica-programme',
        'r2-platform-sap-serica-programme',
        'r2-breadth-rubrik-harbour',
        'r2-infosys-bp',
    }:
        return 'energy'
    if key in {'r2-platform-snow-vodafone-programme', 'r2-platform-microsoft-vodafone-copilot'}:
        return 'telecommunications'
    return 'technology'


def offer_checks(roles, offers):
    """Reconcile the union of previous suggestions and specific evidence joins."""
    from .mundara_r2 import provider_path

    for role, fact in roles:
        key, provider, customer, _, _, status, capability, question = role
        for identifier, item in offers[provider].items():
            linked = match(role, item)
            if not linked and item.archetype != capability:
                continue
            why = (
                status + ' This supports capability research only.'
                if linked
                else 'Shared category only. The source does not establish this proposition for the stated customer role.'
            )
            yield Review(
                key + '/' + identifier,
                role_industry(role),
                customer + ' · ' + item.name,
                FIT if linked else REJECT,
                why,
                question,
                fact['url'],
                fact['date'],
                provider_path(provider) + '?view=opportunities',
                fact['publisher'],
                fact['revision'],
                fact['locator'],
            )


def candidate_checks():
    """Use the same current-source test as capture without reading private Pipeline records."""
    from . import mundara_growth_capture as capture

    for industry in capture.DOMAINS:
        data = capture.model.load_assessment(industry)
        eligible = {row['id'] for row, _ in capture._eligible_rows(industry)}
        for row in data['candidates']:
            key = row['id']
            if key not in eligible:
                yield Review(
                    key,
                    industry,
                    key,
                    HOLD,
                    'No eligible chain to current enterprise evidence.',
                    'Recheck original revisions and enterprise scope before using this hypothesis.',
                )
                continue
            yield Review(
                key,
                industry,
                row['title'],
                DISCOVERY,
                row['problem'],
                'Validate residual demand, external delivery, authority and timing with the buyer.',
                link='/mundara/workspace/growth?view=evidence&record=' + key,
                scope='Access subject to account permissions',
            )


def trigger_checks(today):
    """The existing pilot has its own retained and superseded evidence contract."""
    from .research_intelligence import buying_evidence

    for slug, account in buying_evidence.accounts({}).items():
        research = account['trigger_research']
        industry = 'telecommunications' if slug == 'bt' else research['identity']['industry']
        visible = {f['id']: f for f in buying_evidence.available_facts(research, today.isoformat())}
        for original in research['facts']:
            key = original['id']
            fact = visible.get(key)
            if not fact:
                yield Review(
                    key,
                    industry,
                    key,
                    HOLD,
                    'Outside the current pilot evidence set.',
                    'Review status and dates.',
                )
                continue
            status = CONTEXT
            if fact['kind'] in {'closed', 'completed'}:
                status = HISTORY
            elif (
                fact['kind'] in {'programme', 'catalyst'}
                and fact['dated_current']
                and fact['scope_confirmed']
            ):
                status = MONITOR
            yield Review(
                key,
                industry,
                account['name'] + ' · ' + key,
                status,
                fact['interpretation_limit'],
                fact['next_evidence_task'],
                source=fact['source_url'],
                published=fact['publication_date'] or 'Undated',
                scope=fact['source_title'],
                revision=fact['reference_digest'],
                locator=fact['locator'],
            )


def signal_status(identifier):
    return {
        'lloyds-q326-curve': DISCOVERY,
        'grid-h127-connections': MONITOR,
        'defra-fy26-remit': DELIVERY,
        'bt-business-ai-ops': DELIVERY,
    }.get(identifier, CONTEXT)


def direct_checks(portfolio):
    from .mundara_research_request import TWIN_PATHS

    for offers in portfolio.values():
        for identifier, item in offers.items():
            if not item.signal:
                continue
            customer, key, reason = item.signal
            fact = next((r for r in published_evidence(customer) if r['id'] == key), None)
            if fact:
                path = TWIN_PATHS[customer]
                yield Review(
                    key + '/' + identifier,
                    path.split('/')[-2],
                    item.name,
                    signal_status(key),
                    reason,
                    item.question,
                    fact['url'],
                    fact['date'],
                    path,
                    fact['publisher'],
                    fact['revision'],
                    fact['locator'],
                )


def template_checks(today, *, strategic):
    """Run the operational trigger policy without creating or approving seller offers."""
    from . import offer_library, offers
    from .research_intelligence import buying_evidence

    accounts = offers.accounts()
    policy = offers.POLICY
    if strategic:
        accounts = buying_evidence.accounts(accounts)
        policy = offers.TRIGGER_POLICY
    for template in offer_library.catalogue()['offers']:
        identifier = template['id']
        if template['stage'] != 'deep' or template['status'] != 'active':
            continue
        if strategic and identifier not in buying_evidence.OFFER_DIMENSIONS:
            continue
        offer = dict(
            id=identifier,
            version=template['version'],
            state='draft',
            content=offer_library.offer_content(template),
            library_playbook=template,
            template_source=offer_library.source_ref(template),
        )
        for slug, account in accounts.items():
            result = offers.assess_fit({}, offer, account, today.isoformat(), policy)
            if not strategic:
                sector = {'lloyds': 'banking', 'easyjet': 'aviation', 'equinix': 'technology'}[slug]
                yield Review(
                    slug + '/' + identifier,
                    sector,
                    account['name'] + ' · ' + template['name'],
                    CONTEXT,
                    result['capability_fit'],
                    result['next_validation_action'],
                    scope='General method · no buyer trigger',
                )
                continue
            trigger = result['buying_trigger']
            sector = 'telecommunications' if slug == 'bt' else trigger['identity_scope']['industry']
            yield Review(
                slug + '/' + identifier,
                sector,
                account['name'] + ' · ' + template['name'],
                trigger['tier'],
                trigger['stage'] + '. ' + result['capability_fit'],
                trigger['next_evidence_task'],
                scope='Unapproved template test',
            )


def programme_checks():
    from . import mundara_growth_capture as capture

    revisions = capture.current_revisions(published=capture.RELEASE_REVISIONS)
    for industry in capture.DOMAINS:
        data = capture.model.load_assessment(industry)
        for row in data['programmes'] + data['watchlist']:
            key = row['id']
            if not capture._current_support(data, row, revisions):
                yield Review(
                    key,
                    industry,
                    key,
                    HOLD,
                    'Incomplete current enterprise evidence.',
                    'Check claim scope, source rights and revisions.',
                )
            else:
                yield Review(
                    key,
                    industry,
                    row['title'],
                    CONTEXT,
                    row.get('reason') or row['signal_class'],
                    'Check for a distinct, unallocated decision before creating another hypothesis.',
                )


def populations(today):
    from . import mundara_r2 as r2, mundara_suppliers as suppliers, mundara_commercial as commercial

    roles = list(r2.live_relationships())
    portfolio = {slug: suppliers.available(slug) for slug in r2.providers()}
    return {
        'Market evidence': market(today),
        'Disclosed integrations': [
            Review(
                key,
                item.industry,
                item.title,
                CONTEXT,
                item.kind,
                'Check remaining integration scope.',
                link=commercial.url('new', item.industry, key),
            )
            for key, item in commercial._announcements()
        ],
        'Enterprise programmes and watchlist': list(programme_checks()),
        'Retained discovery candidates': list(candidate_checks()),
        'Offer pilot facts': list(trigger_checks(today)),
        'Strategic template checks': list(template_checks(today, strategic=True)),
        'General template checks': list(template_checks(today, strategic=False)),
        'Direct supplier hypotheses': list(direct_checks(portfolio)),
        'Documented supplier roles': [
            Review(
                role[0],
                role_industry(role),
                role[2] + ' · ' + fact['title'],
                CONTEXT,
                role[5],
                role[7],
                fact['url'],
                fact['date'],
                r2.provider_path(role[1]) + '?view=opportunities',
                fact['publisher'],
                fact['revision'],
                fact['locator'],
            )
            for role, fact in roles
        ],
        'Supplier offer checks': list(offer_checks(roles, portfolio)),
    }


def group(rows, title):
    """Render headline, subtotals and actual rows from one materialised population."""
    from collections import defaultdict

    buckets = defaultdict(list)
    for item in rows:
        buckets[item.disposition].append(item)
    content = ''.join(
        f'<details><summary>{escape(status)} · {len(items)}</summary>'
        + ''.join(card(item) for item in items)
        + '</details>'
        for status, items in buckets.items()
    )
    return (
        f'<details class="twin-record"><summary>{escape(title)} · {sum(map(len, buckets.values()))}</summary>'
        + (content or '<p>No records in this scope.</p>')
        + '</details>'
    )


def unavailable():
    import json
    from .research_intelligence.source_lifecycle import lifecycle_path, parse_revisions

    try:
        path = lifecycle_path()
        if not path.exists() and not path.is_symlink() and not path.parent.is_symlink():
            path = growth.RELEASE_REVISIONS
        states = parse_revisions(json.loads(path.read_text()))
    except (ValueError, OSError):
        states = {}
    current = growth.current_revisions(published=growth.RELEASE_REVISIONS)
    rows = []
    for key, row in growth.RECORDS.items():
        if growth._eligible(row, current):
            continue
        state = states.get((row.source_url, row.original_sha256))
        status = 'Withheld' if state in ('withdrawn', 'superseded', 'restricted') else HOLD
        rows.append(
            Review(
                key,
                row.industry,
                key,
                status,
                'Source revision or use permission unavailable.',
                'Verify owner lifecycle and rights.',
            )
        )
    return rows


def dashboard():
    from . import mundara_commercial as commercial, mundara_r2 as r2

    today = date.today()
    groups = populations(today)
    public = groups['Market evidence']
    roles = groups['Documented supplier roles']
    candidates = groups['Retained discovery candidates']
    notices = [r for r in public if r.disposition == TENDER]
    early = [r for r in public if r.disposition in SIGNALS]
    potential = select(public, (POTENTIAL,))
    aged = [
        r for r in public if r.disposition != HOLD and (today - date.fromisoformat(r.published)).days > 90
    ]
    content = (
        f'<section id="commercial-quality"><h2>Commercial intelligence quality</h2>'
        f'<p class="kicker">{VERSION} · {today.isoformat()} · Running evidence projection</p>'
        f'<p>{len(early)} signals to investigate · {len(potential)} potential opportunities · {len(notices)} future submission deadlines · '
        f'{sum(r.disposition == DISCOVERY for r in candidates)} evidence-supported discovery questions</p>'
        '<p>Counts reflect separate research populations. A programme can support several roles or offers. '
        'No private pursuits, forecasts or seller values enter these totals. Account permissions can reduce personal views. Supplier roles without a reviewed UK sector mapping remain under Technology. Strategic checks use unapproved templates and no private seller inputs.</p>'
        '<details><summary>How we decide</summary><p>Check source permission, revision, buyer, scope and date before testing '
        'the next decision. Separate planning, engagement and requests to participate from tenders. '
        'Pause at the deadline until the exact time is confirmed. Completed delivery and supplier claims need '
        'separate buyer evidence. Offer matches require the specific supplier and documented capability.</p></details>'
    )
    live = {r.key for r in roles}
    pairs = {(role[1], role[3] or role[2].casefold()) for role in r2.RELATIONSHIPS if role[0] in live}
    content += (
        f'<p>{len(roles)} supplier roles across {len(pairs)} distinct supplier–customer pairs. '
        'Use the R2 inventory for full provider coverage. This screen cannot verify the production disk.</p>'
    )
    content += group(aged, 'Published over 90 days ago · review timing')
    content += (
        '<details><summary>Factory priorities</summary><ol>'
        '<li>Recheck response deadlines, amendments and access for potential opportunities and tenders.</li>'
        '<li>Check scope remaining after incumbent delivery and confirm the responsible buyer.</li>'
        '<li>Resolve missing originals before reusing retained hypotheses.</li></ol>'
        '<a href="#portfolio">Request research against a supported enterprise</a> · '
        '<a href="/blueprint-import">Review a Blueprint package</a></details>'
    )
    for industry, (_, label) in commercial.sectors().items():
        counts = [sum(r.industry == industry for r in items) for items in (early, potential, notices)]
        content += f'<details class="twin-record"><summary>{escape(label)} · {counts[0]} signals · {counts[1]} potential · {counts[2]} tenders</summary>'
        for title, records in groups.items():
            content += group([r for r in records if r.industry == industry], title)
        content += '</details>'
    missing = unavailable()
    content += (
        f'<p>{len(growth.RECORDS)} retained register and support records · '
        f'{len(missing)} outside the current evidence set · {len(r2.RELATIONSHIPS) - len(roles)} roles unavailable. '
        'Review Source status before reuse.</p>'
    )
    for key, (_, name) in commercial.sectors().items():
        exceptions = [row for row in missing if row.industry == key]
        if exceptions:
            content += group(exceptions, name + ' · Source exceptions')
    if not growth.RECORDS:
        content += '<p>Register unavailable. Verify the release digest before interpreting zeros.</p>'
    return content + '</section>'


def select(rows, dispositions, industry=''):
    return [
        row for row in rows if row.disposition in dispositions and (not industry or row.industry == industry)
    ]


def overview(industry='', enterprise='', *, rows=None):
    """Keep UK, sector, enterprise, and seller views on one buyer-scope projection."""
    records = market() if rows is None else rows
    if enterprise:
        from .mundara_research_request import TWIN_PATHS
        from .mundara_r2 import provider_path

        records = [
            row
            for row in records
            if row.link.partition('?')[0] == (TWIN_PATHS.get(enterprise) or provider_path(enterprise))
            or enterprise in ENTERPRISE_RECORDS
            and row.key in ENTERPRISE_RECORDS[enterprise]
        ]
    html = '<section class="commercial-review"><h2>Commercial evidence</h2>'
    for title, states in (
        ('Buying signals', SIGNALS),
        ('Potential opportunities', (POTENTIAL,)),
        ('Active buying · tender submissions', (TENDER,)),
        ('Research watchlist', (MONITOR,)),
    ):
        selected = select(records, states, industry)
        html += (
            f'<details><summary>{title} · {len(selected)}</summary>'
            + (
                ''.join(card(r) for r in selected)
                or '<p>No qualifying evidence. Check programme updates and buyer notices.</p>'
            )
            + '</details>'
        )
    return html + '</section>'


ENTERPRISE_RECORDS = {
    'lloyds': {'ll-frontier'},
    'easyjet': {'ej-growth', 'ej-dhl', 'ej-milan'},
    'arm': {'arm-cobalt'},
    'defra': {'defra-migration-gap', 'defra-mel'},
}
