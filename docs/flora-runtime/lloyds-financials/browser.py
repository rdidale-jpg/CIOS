"""Exercise the native financial views on an isolated local Flora server."""
from argparse import ArgumentParser
from pathlib import Path
from shutil import which
import os
import sys
from tempfile import TemporaryDirectory
from threading import Thread
from http.server import ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

from playwright.sync_api import expect, sync_playwright

expect.set_options(timeout=15000)

sys.path.insert(0, str(Path.cwd()))
from cios.applications.flora.web.app import FloraWebHandler


ENTERPRISE = '/enterprises/lloyds'
TOP_LEVEL = {
    'opening': '',
    'economics': '?focus=economics',
    'retail': '?focus=retail',
    'commercial': '?focus=commercial',
    'insurance': '?focus=retirement',
    'operating': '?stream=inside&focus=operations',
    'organisation': '?stream=inside&focus=people&detail=leadership',
    'technology': '?stream=inside&focus=applications',
    'agenda': '?stream=forces&focus=markets',
    'strategy': '?stream=forces&focus=strategy&detail=goals',
    'competition': '?stream=forces&focus=competition',
    'swot': '?stream=forces&focus=analysis',
}


def capture_top_level(page, output, phase):
    for name, query in TOP_LEVEL.items():
        assert page.goto(ENTERPRISE + query).status == 200
        page.evaluate('document.fonts.ready')
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 2')
        page.screenshot(path=output / f'{phase}-desktop-{name}.jpg', quality=82)


def check_executive_story(page, output, device):
    assert page.goto(ENTERPRISE).status == 200
    main = page.locator('main')
    opening = main.locator('.lp-landscape')
    for text in ('Where Lloyds earns its profit', '2,256', '1,425', '245', '289',
                 '£6.625bn', '+1,947m', '+851m', 'Central reporting perimeter'):
        expect(opening).to_contain_text(text)
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 2')
    page.screenshot(path=output / f'after-{device}-opening.jpg', quality=82)
    opening.get_by_role('link', name='Where earnings came from', exact=True).click()
    expect(main).to_contain_text('2,332')
    expect(main).to_contain_text('single-quarter comparisons')
    expect(main).to_contain_text('+64m')
    expect(main).to_contain_text('separate nine-month bridge')

    for business, label, first, follow, check in (
        ('retail', 'Retail mortgages', 'Retail lending', 'Verify income and underwrite', 'Vertex AI'),
        ('commercial', 'Commercial transaction banking', 'Corporate & Institutional Banking', 'Manage cash, trade and payments', 'Natasha Condon'),
        ('retirement', 'Insurance, pensions and wealth', 'Insurance, pensions & wealth',
         'Administer policies and investments', '84,000'),
    ):
        page.goto(ENTERPRISE + TOP_LEVEL['operating'])
        main.get_by_role('link', name=first, exact=True).click()
        rail = main.get_by_role('navigation', name=label, exact=True)
        expect(rail).to_be_visible()
        rail.get_by_role('link', name=follow, exact=True).click()
        assert parse_qs(urlsplit(page.url).query)['subject'] == [business]
        expect(main).to_contain_text(check)
        page.reload()
        expect(main).to_contain_text(check)
        page.go_back()
        expect(rail).to_be_visible()

    page.goto(ENTERPRISE + TOP_LEVEL['agenda'])
    choices = main.locator('.lp-forces')
    for label in ('49.3%', '17.9%', 'below 50%', 'Below 45%', 'Curve', 'What would change the decision'):
        if label != 'What would change the decision':
            expect(choices).to_contain_text(label)
    main.get_by_role('link', name='Prepare for the executive decision', exact=True).click()
    for label in ('CFO · Sustainable earnings and capital', 'COO · Deliver change while protecting service',
                  'CEO · Grow customer activity and earn the investment'):
        expect(main.get_by_role('link', name=label, exact=True)).to_be_visible()
    main.get_by_role('link', name='COO · Deliver change while protecting service', exact=True).click()
    expect(main).to_contain_text('end-to-end completion')


def check_integration(page, output, device):
    assert page.goto(ENTERPRISE).status == 200
    main = page.locator('main')
    opening = main.locator('.lp-landscape')
    for amount in ('3,926', '+289', '−34', '+112', '4,293', '2,332', '6,625',
                   '+1,262', '+851', '−70', '−312', '−35', '+251'):
        expect(opening).to_contain_text(amount.replace('−', '-'))
    for route, numbers in (
        ('retail', ('27,574', 'income verification')),
        ('commercial', ('7,955', 'digitally')),
        ('retirement', ('6,025', '84,000')),
    ):
        assert page.goto(ENTERPRISE + '?focus=' + route).status == 200
        connection = main.locator('.gold-evidence-paths')
        for text in numbers:
            expect(connection).to_contain_text(text)
        connection.get_by_role('link', name='Operating detail').click()
        assert parse_qs(urlsplit(page.url).query)['subject'] == [route]
        expect(main.locator('.gold-evidence-paths')).to_be_visible()
        page.reload()
        expect(main.locator('.gold-evidence-paths')).to_be_visible()
        page.go_back()
        expect(main.locator('.gold-evidence-paths')).to_contain_text(numbers[0])
    assert page.goto(ENTERPRISE).status == 200
    opening.get_by_role('link', name='Strategy and reported progress').click()
    assert parse_qs(urlsplit(page.url).query)['detail'] == ['goals']
    expect(main.locator('.gold-evidence-paths')).to_contain_text('Cost efficiency and investment')
    expect(main.locator('.gold-evidence-paths')).to_contain_text('Payments growth and customer use')
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 2')
    page.screenshot(path=output / f'after-{device}-strategy.jpg', quality=82)
    assert page.goto(ENTERPRISE + TOP_LEVEL['swot']).status == 200
    expect(main).to_contain_text('Business SWOT in evidence')
    expect(main).to_contain_text('Payment competition and substitutes')
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 2')
    page.screenshot(path=output / f'after-{device}-swot.jpg', quality=82)
    assert page.goto(ENTERPRISE + TOP_LEVEL['competition']).status == 200
    peer = main.get_by_role('heading', name='Customer service across named UK banks').locator('..')
    for count in ('118,762', '90,678', '79,323', '92,548'):
        expect(peer).to_contain_text(count)
    peer.get_by_role('link', name='Inspect the UK Banking evidence').click()
    assert urlsplit(page.url).path == '/industries/banking'
    expect(page.locator('main')).to_contain_text('90,678')
    page.go_back()
    expect(peer).to_contain_text('118,762')


def check_business_questions(page, output, device):
    main = page.locator('main')
    for route, profit, movement, explanation in (
        ('?focus=retail', '2,256', '+282m', ('+430', '-223')),
        ('?focus=commercial', '1,425', '+231m', ('Business and Commercial Banking', '67.5', '28.7')),
        ('?focus=retirement', '245', '+101m', ('225', '61%', 'different stages')),
        ('?focus=economics&detail=central', '289', '+40m', ('Signed movement',)),
    ):
        assert page.goto(ENTERPRISE + route).status == 200
        result = main.locator('.gold-business-result')
        for value in (profit, movement, *explanation):
            expect(result).to_contain_text(value)
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 2')
        target = result.get_by_role('link', name='Signed movement in underlying pretax profit', exact=False)
        target.click()
        expect(page.locator('#financial-evidence')).to_contain_text('Remediation')
        page.go_back()
        expect(result).to_contain_text(movement)

    for label, detail, values in (
        ('Business and Commercial Banking', 'business-banking', ('28.7', 'digitally', 'net savings')),
        ('Corporate and Institutional Banking', 'institutional-banking', ('67.5', 'Transaction Banking', 'settlement pilot')),
    ):
        assert page.goto(ENTERPRISE + '?focus=commercial').status == 200
        main.get_by_role('link', name=label, exact=True).click()
        assert parse_qs(urlsplit(page.url).query)['detail'] == [detail]
        for value in values:
            expect(main).to_contain_text(value)
    page.goto(ENTERPRISE + TOP_LEVEL['competition'])
    matched = main.get_by_role('link', name='Lloyds and NatWest statutory profit before tax', exact=False)
    for value in ('4,293', '4,318', '3,504', '3,585', 'separately consolidated'):
        expect(matched).to_contain_text(value)
    matched.click()
    expect(page.locator('#financial-evidence')).to_contain_text('NatWest Group plc')
    page.go_back()
    expect(matched).to_contain_text('4,318')
    page.goto(ENTERPRISE + '?stream=forces&focus=strategy&detail=objective-efficiency')
    for value in ('Returns through the strategy cycle', '12.9%', '14.8%', '17.9%', 'checkpoint'):
        expect(main).to_contain_text(value)
    page.screenshot(path=output / f'after-{device}-returns.jpg', quality=82)


def capture_business_context(page, output, phase, device):
    views = (
        ('retail-scope', '?focus=retail', '£2.256bn', 'Mortgage delivery', 'journey-credit',
         'Mortgage decision', 'objective-mortgage'),
        ('business-banking-scope', '?focus=commercial&detail=business-banking', '28.7', 'Digital business servicing',
         'digital-business', 'Business banking digital strategy', 'objective-business-digital'),
        ('institutional-scope', '?focus=commercial&detail=institutional-banking', '67.5', 'Transaction Banking delivery',
         'journey-payments', 'Institutional transaction strategy', 'transaction-direction'),
        ('insurance-scope', '?focus=retirement', '£245m', 'Insurance operations', 'journey-insurance',
         'Group customer access context', 'objective-access'),
        ('group-functions', '?focus=economics&detail=central', '£289m', 'Finance and shared services', 'journey-finance',
         'Capital and investment', 'objective-investment'),
    )
    for name, route, amount, label, detail, decision, decision_detail in views:
        assert page.goto(ENTERPRISE + route).status == 200
        page.evaluate('document.fonts.ready')
        expect(page.locator('main')).to_contain_text(amount)
        page.screenshot(path=output / f'{phase}-{device}-{name}.jpg', quality=82)
        if phase == 'after' and label:
            nav = page.get_by_role('navigation', name='Explore this business across perspectives')
            target = nav.get_by_role('link', name=label, exact=False)
            target.click()
            assert parse_qs(urlsplit(page.url).query)['detail'] == [detail]
            expect(nav).to_be_visible()
            subject = parse_qs(urlsplit(page.url).query)['subject']
            nav.get_by_role('link', name=decision, exact=False).click()
            selection = parse_qs(urlsplit(page.url).query)
            assert selection['stream'] == ['forces']
            assert selection['detail'] == [decision_detail]
            assert selection['subject'] == subject
            expect(page.locator('main').get_by_role('link', name='Evidence & boundaries')).to_be_visible()
            page.go_back()
            page.go_back()
            assert page.url.endswith(route)


def capture_primary(page, output, phase, name):
    for view in ('opening', 'operating', 'agenda'):
        assert page.goto(ENTERPRISE + TOP_LEVEL[view]).status == 200
        page.evaluate('document.fonts.ready')
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 2')
        if phase == 'after':
            canvas = page.locator('main .lloyds-primary')
            expect(canvas).to_be_visible()
            assert canvas.locator('.ce-map').count() == 0
            business_map = canvas.locator('.ll-business-map') if view == 'operating' else canvas
            first_row = business_map.locator(':scope > a.lp-row').first
            assert first_row.evaluate('row => getComputedStyle(row).display === "grid"')
            if view == 'opening':
                assert canvas.locator('.ll-economics-bars').count() == 4
                assert canvas.locator('.ll-business-branches a').count() == 2
                expect(canvas.locator('.ll-business-branches')).to_contain_text('£28.7bn')
                expect(canvas.locator('.ll-business-branches')).to_contain_text('£67.5bn')
            if view == 'operating':
                assert business_map.locator(':scope > a .ll-stage').count() == 10
                if name == 'desktop':
                    assert first_row.evaluate('row => row.offsetTop === row.nextElementSibling.offsetTop')
                    assert first_row.evaluate('row => row.offsetLeft < row.parentElement.children[4].offsetLeft')
            if view == 'agenda':
                assert canvas.locator('.ll-change-map nav > a').count() == 7
                assert canvas.locator('.ll-threshold').count() == 2
                assert canvas.locator('.ll-question').count() >= 5
                if name == 'desktop':
                    assert first_row.evaluate('row => row.offsetWidth > row.nextElementSibling.offsetWidth')
            if view == 'operating':
                for term in ('27,574', '7,955', '84,000', '18,507', 'Natasha Condon', 'Visa settlement pilot'):
                    expect(canvas).to_contain_text(term)
        page.screenshot(path=output / f'{phase}-{name}-{view}.jpg', quality=82)


def check(base_url, output, browser, phase):
    for name, width, height in (('desktop', 1440, 1000), ('ipad-landscape', 1366, 1024),
                                ('ipad-portrait', 1024, 1366), ('mobile', 390, 844)):
        page = browser.new_page(base_url=base_url, viewport={'width': width, 'height': height},
                                has_touch=name != 'desktop')
        if name == 'desktop':
            capture_top_level(page, output, phase)
        capture_primary(page, output, phase, name)
        capture_business_context(page, output, phase, name)
        if phase == 'before':
            for view in ('opening', 'strategy', 'swot'):
                assert page.goto(ENTERPRISE + TOP_LEVEL[view]).status == 200
                page.evaluate('document.fonts.ready')
                page.screenshot(path=output / f'before-{name}-{view}.jpg', quality=82)
            page.close()
            continue
        check_executive_story(page, output, name)
        check_integration(page, output, name)
        check_business_questions(page, output, name)
        income = '/enterprises/lloyds?focus=economics&detail=income'
        assert page.goto(income).status == 200
        expect(page.locator('main')).to_contain_text('1,947')
        expect(page.locator('main h3').get_by_text('Income to statutory profit')).to_be_visible()
        page.evaluate('document.fonts.ready')
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        page.screenshot(path=output / (name + '.jpg'), quality=82)
        target = page.get_by_role('link', name='Income to statutory profit', exact=False)
        if name == 'desktop':
            target.focus()
            page.keyboard.press('Enter')
        else:
            target.tap()
        expect(page.locator('#financial-evidence')).to_be_visible()
        assert 'detail=sources' in page.url
        page.reload()
        expect(page.locator('#financial-evidence')).to_contain_text('EDGAR')
        page.go_back()
        expect(page.locator('main')).to_contain_text('1,947')
        assert page.goto('/enterprises/lloyds?focus=economics&detail=divisions').status == 200
        expect(page.locator('main')).to_contain_text('4,293')
        assert page.goto('/enterprises/lloyds?focus=commercial').status == 200
        expect(page.locator('main')).to_contain_text('1,425')
        assert page.goto('/enterprises/lloyds?stream=forces&focus=strategy&detail=objective-efficiency').status == 200
        expect(page.locator('main')).to_contain_text('FY2026 guidance')
        expect(page.locator('main')).to_contain_text('49.3%')
        expect(page.locator('main')).to_contain_text('17.9%')
        expect(page.locator('main')).to_contain_text('nine-month actuals are a checkpoint only')
        for route in ('/industries/banking', '/industries/aviation', '/enterprises/easyjet',
                      '/enterprises/lloyds/legacy', '/enterprises/lloyds/preview'):
            assert page.goto(route).status == 200
        page.close()
        print(name, 'passed', flush=True)


if __name__ == '__main__':
    parser = ArgumentParser()
    parser.add_argument('output', type=Path)
    parser.add_argument('--before', action='store_true')
    args = parser.parse_args()
    captures = args.output
    captures.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix='flora-financial-browser-') as runtime, sync_playwright() as playwright:
        os.environ.update(FLORA_DATA_DIR=runtime, FLORA_ENVIRONMENT='development',
                          FLORA_AUTH_PROVIDER='local', FLORA_TRUST_PROXY_HEADERS='0')
        os.environ.pop('OPENAI_API_KEY', None)
        with ThreadingHTTPServer(('127.0.0.1', 0), FloraWebHandler) as server:
            thread = Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                browser = playwright.chromium.launch(executable_path=which('chromium'))
                check(f'http://127.0.0.1:{server.server_port}', captures, browser, 'before' if args.before else 'after')
                browser.close()
            finally:
                server.shutdown()
                thread.join()
