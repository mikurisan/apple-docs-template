import json
import tempfile
import unittest
from pathlib import Path

from builder import build
from builder.check import Page
from builder.content import PALETTES, hero, labels, read_chapters
from builder.markdown import render_chapters

SITE = """lang = "en"
brand = "A & B"
title = "Sample handbook"
description = "Test the documentation template."
footer = ["A & B"]
web_fonts = false
[home]
hero = { theme = "map", image = "cover.svg" }
eyebrow = "Examples"
meta = []
action = "Start reading"
hint = ""
heading = "Table of contents"
intro = "Choose a chapter."
[groups]
"Examples" = ["offline", "demo"]
"""

ARTICLE = r"""+++
summary = "Summary <&>"
nav_title = "Field notes"
numbered = false
hero = { theme = "start", from = "#ff0022", ink = "#5575bd" }
+++
# A field guide to taking notes

[Chapter](demo.md#target) · [Source](../sources/nested/demo.py#L2)

## Café locations

Inline math: \(x^2\) and $y$.

\[x+y\]

$$x^2$$

```text
\(not math\) $x$
```

## Café locations

<details class="exercise"><summary>Appendix</summary><p>Extra details.</p></details>
"""


def fixture(docs):
    for sub in ["pages", "media", "sources/nested"]:
        (docs / sub).mkdir(parents=True)
    for file, text in {
        "site.toml": SITE,
        "media/cover.svg": '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20"/>',
        "sources/nested/demo.py": 'x = 1\nprint("1 < 2")\n',
        "pages/offline.md": ARTICLE,
        "pages/demo.md": (
            '+++\nsummary = "Example"\nhero = { theme = "offline", ink = "#39795e" }\n+++\n'
            '# Second chapter\n\n## Destination {#target}\n'
        ),
    }.items():
        (docs / file).write_text(text, encoding="utf-8")


class BuildTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.docs = Path(directory.name) / "docs"
        self.dist = Path(directory.name) / "site"
        fixture(self.docs)

    def test_all_presets_render_under_unrelated_ids(self):
        slugs = []
        for i, theme in enumerate(PALETTES):
            slugs.append(f"article-{i}")
            (self.docs / f"pages/{slugs[-1]}.md").write_text(
                f'+++\nsummary = "…"\nhero = {{ theme = "{theme}" }}\n+++\n# Documentation\n', encoding="utf-8"
            )
        (self.docs / "site.toml").write_text(
            SITE.replace('["offline", "demo"]', json.dumps(slugs)), encoding="utf-8"
        )
        self.assertEqual(build(self.docs, self.dist), (len(slugs), 0))
        for slug, key in zip(slugs, PALETTES):
            text = (self.dist / f"pages/{slug}.html").read_text(encoding="utf-8")
            self.assertIn(f'data-hero-theme="{key}"', text)
            for prop, color in zip(("from", "to", "ink"), PALETTES[key], strict=True):
                self.assertIn(f"--hero-{prop}:{color}", text)
            self.assertEqual(text.count('class="hero-mark"'), int(key != "plain"))

    def test_favicon_is_copied_and_linked(self):
        self.assertEqual(build(self.docs, self.dist), (2, 1))
        self.assertTrue((self.dist / "assets/favicon.svg").is_file())
        home = (self.dist / "index.html").read_text(encoding="utf-8")
        chapter = (self.dist / "pages/offline.html").read_text(encoding="utf-8")
        self.assertIn('rel="icon" type="image/svg+xml" href="assets/favicon.svg"', home)
        self.assertIn('rel="icon" type="image/svg+xml" href="../assets/favicon.svg"', chapter)

    def test_anchors_index_and_math(self):
        self.assertEqual(build(self.docs, self.dist), (2, 1))
        page = self.dist / "pages/offline.html"
        html = page.read_text(encoding="utf-8")
        self.assertIn('href="demo.html#target"', html)
        self.assertIn("Summary &lt;&amp;&gt;", html)
        self.assertIn('id="café-locations-2"', html)
        self.assertEqual(html.count('class="katex"'), 4)
        self.assertIn(r"\(not math\) $x$", html)
        self.assertNotIn("katex.min.js", html)
        index = (self.dist / "assets/search-index.js").read_text(encoding="utf-8")
        for entry in json.loads(index.split(" = ", 1)[1].rstrip(";\n")):
            anchors = Page(self.dist / entry["url"]).ids
            for heading in entry["headings"]:
                self.assertIn(heading["id"], anchors)

    def test_english_defaults_and_singular_counts(self):
        settings = SITE.removeprefix('lang = "en"\n').replace('["offline", "demo"]', '["offline"]')
        (self.docs / "site.toml").write_text(settings, encoding="utf-8")
        (self.docs / "pages/offline.md").write_text(
            '+++\nsummary = "One example"\n+++\n# Readings\n\n## First reading\n\n[Source](../sources/one.py)\n',
            encoding="utf-8",
        )
        (self.docs / "sources/one.py").write_text("print(1)\n", encoding="utf-8")
        build(self.docs, self.dist)
        for path in self.dist.rglob("*.html"):
            self.assertIn('<html lang="en">', path.read_text(encoding="utf-8"), path)
        home = (self.dist / "index.html").read_text(encoding="utf-8")
        self.assertIn("<title>Table of contents · Sample handbook</title>", home)
        self.assertIn("<span>1 chapter</span>", home)
        chapter = (self.dist / "pages/offline.html").read_text(encoding="utf-8")
        self.assertIn("<span>Chapter 00</span>", chapter)
        self.assertIn("<span>1 section</span>", chapter)
        source = (self.dist / "sources/one.py.html").read_text(encoding="utf-8")
        self.assertIn("1 line ·", source)

    def test_invalid_links_are_rejected(self):
        for index, link in enumerate(
            ["demo.md#missing", "../sources/nested/demo.py#L3", "/root.png", "../missing.svg"]
        ):
            with self.subTest(link=link), self.assertRaisesRegex(ValueError, "Broken local links"):
                (self.docs / "pages/offline.md").write_text(
                    ARTICLE + f"\n[bad]({link})\n", encoding="utf-8"
                )
                build(self.docs, self.dist / str(index))

    def test_bad_content_is_rejected(self):
        for setting in [{"theme": "bad"}, {"image": "../site.toml"}, {"from": "blue"}, {"imag": "x"}]:
            with self.subTest(setting=setting), self.assertRaises(ValueError):
                hero(setting, self.docs)
        for names in [["offline", "offline"], ["../offline"], ["index"], []]:
            with self.subTest(names=names), self.assertRaises(ValueError):
                list(read_chapters({"groups": {"x": names}}, self.docs))
        for body in ["## no title", "# one\n\n# two", "# title\n\n## A {#test}\n\n## B {#test}"]:
            with self.subTest(body=body), self.assertRaises(ValueError):
                chapter, _ = next(read_chapters({"groups": {"x": ["offline"]}}, self.docs))
                render_chapters([(chapter, body)], labels({"lang": "en"}))

    def test_raw_html_math_and_links(self):
        (self.docs / "media/notes.md").write_text("# Notes\n", encoding="utf-8")
        (self.docs / "pages/demo.md").write_text(
            '+++\nsummary = "Example"\n+++\n# Second chapter\n\n## Destination {#target}\n\n'
            '<details><summary>\\(a &lt; b\\)</summary><p title="\\(t\\)">Text \\(x^2\\) and '
            '<code>\\(kept\\)</code>.</p>\n<div>\\[y\\]</div>\n<!-- \\(comment\\) -->\n'
            '<a href="../sources/nested/demo.py#L2">Source</a> <a href="offline.md">Back</a></details>\n\n'
            'Inline <a href="../sources/one.py">one</a>, [notes](../media/notes.md) and [first](./offline.md).\n',
            encoding="utf-8",
        )
        (self.docs / "sources/one.py").write_text("print(1)\n", encoding="utf-8")
        self.assertEqual(build(self.docs, self.dist), (2, 2))
        html = (self.dist / "pages/demo.html").read_text(encoding="utf-8")
        self.assertEqual(html.count('class="katex"'), 3)
        self.assertEqual(html.count('class="math-display"'), 1)
        self.assertIn("<mo>&lt;</mo>", html)
        for kept in ['title="\\(t\\)"', "<code>\\(kept\\)</code>", "<!-- \\(comment\\) -->"]:
            self.assertIn(kept, html)
        for link in ["../sources/nested/demo.py.html#L2", "../sources/one.py.html", "../media/notes.md", "./offline.html"]:
            self.assertIn(f'href="{link}"', html)
        self.assertIn('href="offline.html"', html)
        source = (self.dist / "sources/one.py.html").read_text(encoding="utf-8")
        self.assertIn('href="../pages/demo.html"', source)

    def test_labels_follow_language_and_overrides(self):
        settings = SITE.replace('lang = "en"', 'lang = "zh-CN"') + '[labels]\nsections = "共 {n} 节"\n'
        (self.docs / "site.toml").write_text(settings, encoding="utf-8")
        build(self.docs, self.dist)
        chapter = (self.dist / "pages/offline.html").read_text(encoding="utf-8")
        for text in ["<span>第 00 单元</span>", "<span>共 2 节</span>", ">概览</a>", "<p>本章内容</p>",
                     'data-copied="已复制"', 'data-empty="没有匹配的标题', ">下一章 →</span>",
                     'aria-label="打印本章 / PDF"']:
            self.assertIn(text, chapter)
        self.assertNotIn("Overview", chapter)
        self.assertIn("<span>2 个学习单元</span>", (self.dist / "index.html").read_text(encoding="utf-8"))
        source = (self.dist / "sources/nested/demo.py.html").read_text(encoding="utf-8")
        self.assertIn('aria-label="第 2 行"', source)
        self.assertIn("2 行 · 点击行号", source)
        self.assertIn("<span>打印源码 / PDF</span>", source)
        for bad, error in [({"overveiw": "x"}, ValueError), ({"overview": 1}, TypeError),
                           ({"overview": ["a", "b"]}, TypeError), ({"lines": ["a"]}, TypeError)]:
            with self.subTest(labels=bad), self.assertRaises(error):
                labels({"lang": "en", "labels": bad})
        self.assertEqual(labels({"lang": "fr"})("lines", n=1), "1 line")
