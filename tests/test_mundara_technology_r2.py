"""R2 evidence and commercial views through Flora's ordinary read boundaries."""

import json

from cios.applications.flora import mundara_r2 as r2, mundara_suppliers as offers
from cios.applications.flora.mundara_twin_evidence import _RELEASE_REVISIONS, published_evidence
from cios.applications.flora.research_intelligence.source_lifecycle import lifecycle_path, parse_revisions
from cios.applications.flora.storage import atomic_write_json
from tests.test_mundara_colleague_alpha import actor, authority, provider, web


def test_r2_rendered_journey_and_dashboard(web, actor):
    main = '/mundara/uk/technology'
    assert '£177.2 billion' in web(main + '?topic=economics', authenticated=False)[1]
    assert 'AI demand and the economics of adoption' in web(main + '?view=forces', authenticated=False)[1]
    assert web(main + '?view=opportunities', authenticated=False)[0] == 403
    opportunities = web(main + '?view=inside', authenticated=False)[1]
    assert 'Technology programme investigations' in opportunities
    assert 'href="/mundara/uk/technology/aws">Amazon Web Services</a>' in opportunities
    assert 'How the districts earn and spend' in web(main + '?topic=services', authenticated=False)[1]
    for path, title in (
        (main + '/servicenow?view=inside', 'BT expands ServiceNow scope'),
        (main + '/openai?view=inside', 'NatWest describes collaboration with OpenAI'),
        ('/mundara/uk/aviation/easyjet?view=inside', 'Microsoft reports easyJet contact-centre adoption'),
    ):
        status, body, _ = web(path, authenticated=False)
        assert status == 200 and title in body
    assert web('/mundara/twins', authenticated=False)[0] == 403
    status, body, _ = web('/mundara/twins')
    assert status == 200 and '80 retained provider entries' in body and 'UK Technology · R2' in body
    assert 'Strategic platforms and infrastructure · 12 provider entries' in body
    assert 'Wider provider estate · 46 provider entries' in body


def test_owner_lifecycle_withdrawal_reaches_both_relationship_ends(web):
    matching = 'BT expands ServiceNow scope'
    supplier = '/mundara/uk/technology/servicenow?view=inside'
    customer = '/mundara/uk/telecommunications/bt?view=inside'
    assert all(matching in web(path, authenticated=False)[1] for path in (supplier, customer))
    assert 'r2-customer-bt-servicenow' not in {row['id'] for row in published_evidence('bt')}
    assert 'r2-customer-bt-servicenow' in {row['id'] for row in published_evidence('bt', include_r2=True)}
    revisions = json.loads(_RELEASE_REVISIONS.read_text())
    original = r2.DOCUMENTS['r2-customer-bt-servicenow']
    for row in revisions['revisions']:
        if (row['url'], row['sha256']) == (original[1], original[6]):
            row['lifecycle'] = 'withdrawn'
    atomic_write_json(lifecycle_path(), revisions)
    assert all(matching not in web(path, authenticated=False)[1] for path in (supplier, customer))
    assert published_evidence('uk-digital-sector', include_r2=True)
    lifecycle_path().write_text('invalid')
    assert not published_evidence('uk-digital-sector', include_r2=True)
    assert not published_evidence('servicenow', include_r2=True)
    assert not offers.available('servicenow')
    atomic_write_json(lifecycle_path(), {'schema_version': '1.0', 'revisions': []})
    assert not published_evidence('uk-digital-sector', include_r2=True)
    assert not published_evidence('servicenow', include_r2=True)


def test_release_pins_bind_exact_originals_without_duplicate_claim_ids():
    available = parse_revisions(json.loads(_RELEASE_REVISIONS.read_text()))
    for _, url, _, _, _, _, revision, _, _ in r2.DOCUMENTS.values():
        assert available[url, revision] == 'current'
    identifiers = [row[0] for rows in r2.ROWS.values() for row in rows]
    assert len(set(identifiers)) == len(identifiers)
    assert len({row[0] for row in r2.RELATIONSHIPS}) == len(r2.RELATIONSHIPS)
    assert all(row[4] in identifiers for row in r2.RELATIONSHIPS)
    foundation, _ = r2.technology.load()
    assert {row['key'] for row in foundation['providers']} == set(r2.providers())
    assert {row['key'] for row in foundation['relationships']} == set(r2.RETAINED_PROGRAMMES)
    assert set().union(*map(set, r2.RETAINED_PROGRAMMES.values())) <= {row[0] for row in r2.RELATIONSHIPS}
    for slug in r2.providers():
        intended = [row[2] for row in r2.PROPOSITIONS if row[0] == slug]
        existing = {row.name for row in offers.available(slug).values()}
        assert set(intended) <= existing


def test_r2_offer_is_only_a_personal_selection(web, actor):
    from cios.applications.flora.commercial_mission import resolve_commercial_mission

    def save(section, **values):
        mission = resolve_commercial_mission(actor[3])
        version = str(mission.version if mission else 0)
        return web('/mundara/profile/save', dict(section=section, profile_version=version, intent='save', **values))[0]

    assert save('organisation', employer='ServiceNow', organisation_reference='') == 303
    offer_id = next(iter(offers.available('servicenow')))
    assert offer_id in web('/mundara/profile?section=offers')[1]
    assert save('offers', selected_offer_ids=offer_id, offer_portfolio='') == 303
    assert resolve_commercial_mission(actor[3]).selected_offer_ids == (offer_id,)
    assert save('offers', selected_offer_ids='research:sap:forged', offer_portfolio='') == 422
    assert resolve_commercial_mission(actor[3]).selected_offer_ids == (offer_id,)

    atomic_write_json(lifecycle_path(), {'schema_version': '1.0', 'revisions': []})
    assert offer_id not in web('/mundara/profile?section=offers')[1]
    assert resolve_commercial_mission(actor[3]).selected_offer_ids == (offer_id,)


def test_directory_keeps_all_provider_entries_and_bt_identity(web):
    industry = '/mundara/uk/technology?topic=enterprises'
    status, contents, _ = web(industry, authenticated=False)
    assert status == 200
    for slug, provider_label in r2.providers().items():
        assert r2.provider_path(slug) in contents
        assert provider_label['label'].split()[0] in contents
    assert r2.provider_path('bt') == '/mundara/uk/telecommunications/bt'
    assert web('/mundara/uk/technology/bt', authenticated=False)[0] in {403, 404}


def test_r22_supplier_economics_and_buyer_scope(web):
    for slug, text in (
        ('deloitte', '5.809bn'),
        ('equal-experts', '13.9%'),
        ('ntt-data', '0.7%'),
        ('version-1', '199.1m'),
        ('fujitsu', 'return to operating profit'),
    ):
        assert text in web('/mundara/uk/technology/'+slug, authenticated=False)[1]
    case = 'Post Office set out two lots for the Fujitsu Horizon exit'
    supplier = '/mundara/uk/technology/fujitsu?view=inside'
    assert case in web(supplier, authenticated=False)[1]
    revisions = json.loads(_RELEASE_REVISIONS.read_text())
    source = r2.DOCUMENTS['r2-next-po-horizon']
    for row in revisions['revisions']:
        if (row['url'], row['sha256']) == (source[1], source[6]):
            row['lifecycle'] = 'withdrawn'
    atomic_write_json(lifecycle_path(), revisions)
    assert case not in web(supplier, authenticated=False)[1]
    assert 'return to operating profit' in web('/mundara/uk/technology/fujitsu', authenticated=False)[1]


def test_r22_bt_and_researched_offer_delivery(web):
    bt = '/mundara/uk/telecommunications/bt'
    assert 'BT Business Broadband' in web(bt+'?view=inside', authenticated=False)[1]
    assert 'BT distinguishes customer-facing units and Openreach' in web(bt+'?view=inside', authenticated=False)[1]
    for slug, name in (
        ('ibm', 'IBM Cloudability · Cloud cost allocation'),
        ('sopra-steria', 'Sopra Steria · Savings operations'),
    ):
        assert name in web('/mundara/uk/technology/'+slug+'?view=landscape', authenticated=False)[1]
