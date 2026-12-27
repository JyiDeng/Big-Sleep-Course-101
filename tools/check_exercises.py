"""Test course charts, chapter records and the time calculator in Chrome."""
import csv
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"


def check_chart(page, base):
    with (ROOT / "data" / "timing.csv").open(encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    page.goto(base + "index.html")
    assert page.locator(".bar3 b").inner_text() == "8.4 个月"
    for width, height in [(1001, 720), (1040, 720), (1280, 720), (390, 844)]:
        page.set_viewport_size(dict(width=width, height=height))
        for mode in ("cost_", ""):
            page.locator(f'[data-cost="{mode}"]').click()
            unit = "分" if mode else "个月"
            for i, row in enumerate(rows):
                page.locator("#duration").select_option(index=i)
                numbers = page.locator(".bars b").all_inner_texts()
                initial = float(row["months"]) * (2 if mode else 1)
                for literal, column in zip(numbers, ("", "always", "fixed", "release")):
                    amount, actual_unit = literal.split()
                    rate = float(row[mode + column]) if column else 0
                    expected = initial * (100 - rate) / 100
                    assert unit == actual_unit and abs(float(amount) - expected) < 0.0001
                assert numbers[3] in page.locator(".take").inner_text()
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
                if width > 1000:
                    assert page.locator(".front").evaluate("e => e.scrollHeight <= e.clientHeight"), (
                        width, mode, i, page.locator(".take").inner_text())
    print(f"Compared {len(rows)} durations in both modes at four widths.")


def check_records(page, base):
    for width in (390, 1280):
        page.set_viewport_size(dict(width=width, height=840))
        for file in sorted((ROOT / "reading").glob("*.md")):
            name = file.stem[3:]
            page.goto(base + name + ".html")
            page.locator(".exercise-link").click()
            assert page.url.endswith("#exercise")
            record = page.locator(".record")
            fields = record.locator("textarea")
            assert fields.count() >= 4
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            example = record.locator("small").first
            assert example.is_visible() == (name != "school")
            if name == "school":
                answers = page.locator("#exercise ~ details")
                assert not answers.evaluate("e => e.open")
                answers.locator("summary").click()
                assert "75%" in answers.inner_text()
            record.locator(".record-header button").click()
            assert example.is_visible() == (name == "school")
            fields.first.fill("测试记录\n第二行")
            fields.last.fill("末项")
            with page.expect_download() as download:
                record.locator(".worksheet-tools button").click()
            text = download.value.path().read_text(encoding="utf-8")
            assert "测试记录\n第二行" in text and "末项" in text
            assert "例　" not in text and "未填写" not in text
            for field in fields.all():
                assert field.get_attribute("aria-label") in text
            if name == "work":
                page.locator("#effort [data-example]").click()
                answer = page.locator("#effort output").inner_text()
                assert all(x in answer for x in ["240 分钟", "220 分钟", "20 分钟", "第 3 次"])
                page.locator("#effort [type=reset]").click()
                assert page.locator("#effort input").first.input_value() == ""
        print(f"Tested ten worksheets, downloads and the calculator at {width}px.")


def main(base):
    with sync_playwright() as engine:
        browser = engine.chromium.launch(channel="chrome", headless=True)
        page = browser.new_page(accept_downloads=True)
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        check_chart(page, base)
        check_records(page, base)
        browser.close()
        assert not errors, errors


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else DOCS.as_uri() + "/")
