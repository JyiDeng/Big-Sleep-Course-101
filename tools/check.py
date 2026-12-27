"""Verify offline reading, source parity, course links and example scores."""
import ast
import csv
import json
import re
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote

from build import ROOT, OUT, PAGES, LINKS, home_page, reading_page


class Page(HTMLParser):
    def __init__(self, file):
        super().__init__()
        self.ids = set()
        self.links = set()
        self.headings = 0
        self.data = None
        self.feed(file.read_text(encoding="utf-8"))
        self.close()
        assert self.headings == 1, file

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            assert attrs["id"] not in self.ids, attrs["id"]
            self.ids.add(attrs["id"])
        if tag == "h1":
            self.headings += 1
        if "data-values" in attrs:
            self.data = json.loads(attrs["data-values"])
        for attr in ("href", "src"):
            if attr in attrs:
                self.links.add(attrs[attr])


def main():
    pages = {path: Page(path) for path in OUT.glob("*.html")}
    assert len(pages) == len(PAGES) + 1
    for i, (source, path, _, _) in enumerate(PAGES):
        assert (OUT / path).read_text(encoding="utf-8") == reading_page(i), source
    assert (OUT / "index.html").read_text(encoding="utf-8") == home_page()
    for source in ("LICENSE", "LICENSE-CODE", "data/pairs.csv", "data/prices.csv", "data/horizon.csv", "data/timing.csv"):
        assert (ROOT / source).read_bytes() == (OUT / LINKS[source]).read_bytes()
    checked = 0
    for path, page in pages.items():
        for link in page.links:
            parts = urlsplit(link)
            if parts.scheme:
                assert parts.scheme == "https", link
                continue
            assert not parts.netloc, link
            dest = (path.parent / unquote(parts.path)).resolve() if parts.path else path
            assert OUT in dest.parents and dest.is_file(), (path, link)
            if parts.fragment:
                assert unquote(parts.fragment) in pages[dest].ids, (path, link)
            checked += 1
    texts = [ROOT / "README.md"] + [ROOT / p[0] for p in PAGES]
    for file in texts:
        raw = file.read_text(encoding="utf-8")
        for link in re.findall(r"\]\(([^)]+)\)", raw):
            if link.startswith("https://jyideng.github.io/Big-Sleep-Course-101/"):
                parts = urlsplit(link)
                dest = OUT / (parts.path.split("/")[-1] or "index.html")
                assert dest in pages, link
                if parts.fragment:
                    assert parts.fragment in pages[dest].ids
            elif not link.startswith("https://"):
                assert (file.parent / unquote(urlsplit(link).path)).is_file(), (file, link)
            checked += 1
        if file.parent.name == "chapters":
            assert len(re.findall(r"^## [1-5]\.[1-4]　", raw, re.MULTILINE)) == 4
        if file.parent.name == "reading":
            number = int(file.name[:2])
            assert re.findall(r"^## ([0-9]+[.][0-9])　", raw, re.MULTILINE) == [f"{number}.{i}" for i in range(1,5)]
    assert len(list((ROOT / "reading").glob("*.md"))) == 10
    for name, expected in (("prices",34), ("timing",11), ("horizon",26)):
        with (ROOT / f"data/{name}.csv").open(encoding="utf-8") as f:
            series=list(csv.DictReader(f))
        assert len(series)==expected
        if name=="prices":
            assert sum(int(v["records"])-1 for v in series)==119
    with (ROOT / "data/pairs.csv").open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 40
    rendered = pages[OUT / "index.html"].data
    assert rendered == {"old": [2]*17 + [0]*3, "new": [2]*16 + [1]*4}
    for source in list((ROOT / "practice").glob("*.py")) + list((ROOT / "tools").glob("*.py")):
        ast.parse(source.read_text(encoding="utf-8"))
    print(f"Checked {len(pages)} pages, {checked} references, 10 chapters, 5 workshops and {len(rows)} predictions.")


if __name__ == "__main__":
    main()
