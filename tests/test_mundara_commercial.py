from cios.applications.flora import mundara_commercial as commercial, mundara_warm
from cios.applications.flora.public_routes import public_request_target


def test_native_investigations_keep_industry_selection_and_private_handoff():
    for industry, (path, _) in commercial.sectors().items():
        target = commercial.url('programmes', industry, industry)
        assert public_request_target(target)
        html = mundara_warm.serve(commercial.OPPORTUNITIES, {
            'tab': 'programmes', 'industry': industry, 'record': industry,
        })
        assert 'Buyer, budget and award remain unconfirmed.' in html
        assert path + '?view=opportunities&amp;topic=qualification' not in html
        assert commercial.url('programmes', industry).replace('&', '&amp;') in html

    assert not public_request_target(commercial.url('programmes', 'technology', 'aviation'))
    assert not public_request_target(commercial.url('pipeline', record='technology'))
    assert not public_request_target(commercial.PIPELINE)


def test_commercial_announcement_uses_existing_withdrawal_rule(monkeypatch):
    selection = {'tab': 'new', 'industry': 'aviation', 'record': 'easyjet-channel'}
    detail = commercial.url('new', 'aviation', 'easyjet-channel')
    assert public_request_target(detail)
    assert not public_request_target(commercial.url('new', 'banking', 'easyjet-channel'))
    title, body, _ = commercial.content(selection)
    assert title == 'Travel discovery channel'
    assert 'https://www.easyjet.com/en/news/' in body
    assert 'Contract award, terms and buying intent remain unconfirmed.' in body

    snapshot = commercial.aviation._read_assessment()
    source = next(row for row in snapshot['sources'] if row['id'] == 'SRC-AV-CHAT26')
    source['revoked'] = True
    monkeypatch.setattr(commercial.aviation, '_read_assessment', lambda: snapshot)
    title, body, _ = commercial.content(selection)
    assert title == 'Announcement unavailable'
    assert 'easyjet.com' not in body
    _, register, _ = commercial.content({'tab': 'new', 'industry': 'aviation'})
    assert 'No eligible contract awards' in register
    assert 'easyjet-channel' not in register


def test_empty_registers_keep_scope_and_publication_criteria():
    for tab in ('buying', 'expiring'):
        source = commercial.url(tab, 'energy')
        assert public_request_target(source)
        _, body, nav = commercial.content({'tab': tab, 'industry': 'energy'})
        assert 'selected>Energy &amp; Utilities' in body
        assert '<table' in body
        assert 'Publication criteria' in body
        assert (source, commercial.TABS[tab], True) in nav
