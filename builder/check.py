"""Fail the build on broken local links, missing assets or ambiguous anchors."""

from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit


class Page(HTMLParser):
    def __init__(self, path: Path):
        super().__init__()
        self.ids = set()
        self.links = []
        self.path = path
        self.feed(path.read_text(encoding="utf-8"))
        self.close()

    def handle_starttag(self, tag, attrs):
        for name, value in attrs:
            if name == "id":
                if value in self.ids:
                    raise ValueError(f"{self.path}: duplicate id #{value}")
                self.ids.add(value)
            elif name in {"href", "src", "poster"} and value:
                self.links.append(value)


def check_links(root: Path):
    root = root.resolve()
    pages = {path: Page(path) for path in root.rglob("*.html")}
    errors = []
    for path, page in pages.items():
        for link in page.links:
            url = urlsplit(link)
            if url.scheme or url.netloc:
                continue
            target = (path.parent / unquote(url.path)).resolve() if url.path else path
            if (
                not target.is_relative_to(root)
                or not target.is_file()
                or (url.fragment and target in pages and unquote(url.fragment) not in pages[target].ids)
            ):
                errors.append(f"{path.relative_to(root)} → {link}")
    if errors:
        raise ValueError("Broken local links:\n" + "\n".join(errors))
