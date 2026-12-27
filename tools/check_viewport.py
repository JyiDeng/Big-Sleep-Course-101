"""Optional browser checks with Playwright and a local Chrome installation."""
from pathlib import Path

from playwright.sync_api import sync_playwright

DOCS = Path(__file__).resolve().parents[1] / "docs"
SIZES = [(1440, 900), (1440, 800), (1280, 720), (1920, 1080)]


def check_frame(page):
    assert page.evaluate("""() => {
        const {documentElement: root, body} = document;
        const main = document.querySelector('main');
        return [root, body, main].every(el =>
            el.scrollHeight <= el.clientHeight && el.scrollWidth <= el.clientWidth
        ) && root.scrollHeight <= innerHeight;
    }"""), (page.url, page.viewport_size)


def check_home(page):
    check_frame(page)
    assert page.locator(".front").evaluate(
        "el => el.clientHeight > 0 && el.scrollHeight <= el.clientHeight"
    )
    assert page.locator(".paths").evaluate(
        "el => el.getBoundingClientRect().bottom <= document.querySelector('footer').getBoundingClientRect().top"
    )


def main():
    with sync_playwright() as engine:
        browser = engine.chromium.launch(channel="chrome", headless=True)
        page = browser.new_page(device_scale_factor=1)
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        for width, height in SIZES:
            page.set_viewport_size(dict(width=width, height=height))
            for path in DOCS.glob("*.html"):
                page.goto(path.as_uri())
                check_frame(page)
                if path.name != "index.html":
                    for panel in (".side", ".lesson"):
                        assert page.locator(panel).evaluate("""el => {
                            el.scrollTop = el.scrollHeight;
                            return Math.abs(el.scrollHeight-el.clientHeight-el.scrollTop) < 2;
                        }""")
                    continue
                check_home(page)
                for cost in ("cost_", ""):
                    page.locator(f'[data-cost="{cost}"]').click()
                    for option in ("0", "10", "7"):
                        page.locator("#duration").select_option(option)
                        check_home(page)
                page.locator('a[href="#chapters"]').click()
                page.locator("#chapters").wait_for()
                assert page.locator(".topic>a").count() == 40
                check_frame(page)
                page.locator(".topic>a").last.click()
                page.wait_for_url("**/results.html#s4")
                assert page.locator("#s4").evaluate("el => el.getBoundingClientRect().top < innerHeight")
                page.go_back()
                page.locator('.mast a[href$="#resources"]').click()
                page.locator("#resources").wait_for()
                check_frame(page)
                page.locator('a[href="#lab"]').click()
                page.locator("#wait").focus()
                check_frame(page)
                page.locator(".start-link").click()
                page.locator("#chart").wait_for()
                check_home(page)
            print(f"Checked {width} × {height}")
        browser.close()
        assert not errors, errors


if __name__ == "__main__":
    main()
