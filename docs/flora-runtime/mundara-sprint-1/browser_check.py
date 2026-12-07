"""Exercise the isolated review in Chromium, with touch-sized viewports."""
import argparse

from playwright.sync_api import sync_playwright


def check(browser, base, name, width, height, touch, javascript=True):
    page = browser.new_page(viewport={'width': width, 'height': height},
                            has_touch=touch, java_script_enabled=javascript)
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    assert page.goto(base + '/flora/industries').status == 200
    page.get_by_role('link', name='Explore UK energy investment').click()
    page.get_by_role('heading', name='United Kingdom', exact=True).wait_for()
    page.get_by_role('link', name='Explore Energy & Utilities').click()
    page.get_by_role('heading', name='Energy & Utilities', exact=True).wait_for()
    page.get_by_role('link', name='Explore National Grid').click()
    page.get_by_role('heading', name='National Grid', exact=True).wait_for()
    assert page.get_by_text('£3.722bn', exact=True).is_visible()
    assert page.get_by_text('52.5%', exact=False).is_visible()
    assert page.locator('.mundara-art').evaluate(
        '(image) => image.complete && image.naturalWidth > 0')
    summary = page.get_by_text('Evidence and calculation basis', exact=True)
    summary.focus()
    page.keyboard.press('Enter')
    assert page.get_by_text('Source nrg-ng-h127', exact=False).is_visible()
    page.get_by_text('Tools Library', exact=True).click()
    assert page.get_by_role('link', name='Existing Industry Twins').is_visible()
    assert page.get_by_role('link', name='AI Blueprint').is_visible()
    page.get_by_role('link', name='Forces & Future', exact=True).click()
    assert page.get_by_role('heading', name='£28.1bn upfront RIIO-3 funding').is_visible()
    assert page.reload().status == 200
    page.go_back()
    assert page.get_by_text('£3.722bn', exact=True).is_visible()
    page.go_forward()
    assert page.get_by_role('heading', name='Where power capacity could matter').is_visible()
    page.get_by_role('link', name='Inside', exact=True).click()
    assert page.get_by_role('heading', name='Transmission and distribution').is_visible()
    page.get_by_role('navigation', name='Perspectives').get_by_role('link', name='Opportunities', exact=True).click()
    assert page.get_by_role('heading', name='Questions to qualify').is_visible()
    page.get_by_role('link', name='United Kingdom', exact=True).click()
    assert page.get_by_role('heading', name='United Kingdom', exact=True).is_visible()
    if javascript:
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    assert not errors, errors
    page.close()
    print(f'{name}: passed')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base', default='http://127.0.0.1:8765')
    parser.add_argument('--chromium', default=None)
    args = parser.parse_args()
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=args.chromium)
        for viewport in (
            ('desktop', 1440, 900, False), ('iPad portrait', 768, 1024, True),
            ('iPad landscape', 1024, 768, True), ('mobile', 390, 844, True),
        ):
            check(browser, args.base, *viewport)
        check(browser, args.base, 'no JavaScript', 1024, 768, False, False)


if __name__ == '__main__':
    main()
