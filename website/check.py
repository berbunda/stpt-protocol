"""Check rendered links and anchors under the GitHub Pages project prefix."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit
import sys


class Links(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.ids = set()
        self.urls = set()
        self.feed(path.read_text(encoding="utf-8"))

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if "id" in values:
            self.ids.add(values["id"])
        for attr in ("href", "src"):
            if values.get(attr):
                self.urls.add(values[attr])


def check(site):
    pages = {path: Links(path) for path in site.rglob("*.html") if path.name != "404.html"}
    for required in ("index.html", "ru/index.html", "identifiers/index.html",
                     "identifiers-ru/index.html", "specs_en/PROTOCOL/index.html",
                     "specs_ru/PROTOCOL-RU/index.html"):
        if site / required not in pages:
            raise SystemExit(f"Missing page {required}")
    problems = set()
    for path, links in pages.items():
        base = "/stpt-protocol/" + path.relative_to(site).as_posix()
        for url in links.urls:
            target = urlsplit(urljoin(base, url))
            if target.scheme or target.netloc:
                continue
            dest = site / unquote(target.path.removeprefix("/stpt-protocol/"))
            if dest.is_dir():
                dest /= "index.html"
            if not target.path.startswith("/stpt-protocol/") or not dest.is_file():
                problems.add(f"{path.relative_to(site)} -> {url}")
            elif target.fragment and dest in pages and unquote(target.fragment) not in pages[dest].ids:
                problems.add(f"{dest.relative_to(site)} missing #{target.fragment}")
    if problems:
        raise SystemExit("\n".join(sorted(problems)))
    print(f"Checked internal links and anchors on {len(pages)} HTML pages")


if __name__ == "__main__":
    check(Path(sys.argv[1]))
