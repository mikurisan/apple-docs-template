"""Markdown tokens are the single source for HTML, outline links and search."""

import json
import posixpath
import re
import subprocess
from html import escape, unescape
from pathlib import Path
from urllib.parse import unquote, urlsplit

from markdown_it import MarkdownIt
from markdown_it.token import Token
from mdit_py_plugins.dollarmath import dollarmath_plugin
from mdit_py_plugins.texmath import texmath_plugin
from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import TextLexer, get_lexer_by_name, get_lexer_for_filename
from pygments.util import ClassNotFound

from .content import Chapter, Heading


def copy_button(label, text: str, name: str) -> str:
    return (
        f'<button type="button" class="copy-code" aria-label="{escape(label(name))}" aria-live="polite" '
        f'data-copied="{escape(label("copied"))}" data-selected="{escape(label("selected"))}">'
        f"{escape(label(text))}</button>"
    )


def code_block(tokens, i, options, env):
    token = tokens[i]
    language = token.info.split()[0] if token.info.strip() else "text"
    try:
        lexer = get_lexer_by_name(language, stripnl=False, ensurenl=False)
    except ClassNotFound:
        lexer = TextLexer(stripnl=False, ensurenl=False)
    code = highlight(token.content, lexer, HtmlFormatter(nowrap=True))
    return (
        f'<div class="code-block"><div class="code-head"><span>{escape(language.upper())}</span>'
        f'{copy_button(env["label"], "copy", "copy_code")}</div>'
        f'<pre><code class="language-{escape(language)}">{code}</code></pre></div>\n'
    )


def source_lines(path: Path, label):
    text = path.read_text(encoding="utf-8")
    try:
        lexer = get_lexer_for_filename(path.name, stripnl=False, ensurenl=False)
    except ClassNotFound:
        lexer = TextLexer(stripnl=False, ensurenl=False)
    lines = highlight(text, lexer, HtmlFormatter(nowrap=True)).splitlines()
    numbered = "\n".join(
        f'<span class="source-line" id="L{n}"><a class="source-line-number" href="#L{n}" '
        f'aria-label="{escape(label("line", n=n))}" data-line="{n}"></a>{line}</span>'
        for n, line in enumerate(lines, 1)
    )
    return lexer.name, len(lines), numbered + ("\n" if text.endswith("\n") else "")


# Raw HTML keeps code, scripts, styles and comments verbatim; links and math apply elsewhere.
VERBATIM = re.compile(
    r"<(pre|code|kbd|samp|script|style|textarea)\b.*?</\1\s*>|<!--.*?-->", re.DOTALL | re.IGNORECASE
)
TAG = re.compile(r"</?[A-Za-z][^>]*>")
TAG_SPLIT = re.compile(r"(</?[A-Za-z][^>]*>)")
HREF = re.compile(r"(\bhref\s*=\s*)([\"'])(.*?)\2", re.DOTALL | re.IGNORECASE)
HTML_MATH = re.compile(r"\\\[(.+?)\\\]|\\\((.+?)\\\)", re.DOTALL)


def outside_verbatim(html: str, transform) -> str:
    parts, last = [], 0
    for match in VERBATIM.finditer(html):
        parts += [transform(html[last : match.start()]), match[0]]
        last = match.end()
    return "".join(parts + [transform(html[last:])])


def rewrite_href(href: str, chapter: Chapter, pages: set[str]) -> str:
    parts = urlsplit(href)
    if parts.scheme or parts.netloc:
        return href
    path = parts.path
    if path.startswith("../sources/"):
        file = unquote(path.removeprefix("../sources/"))
        if not file or any(p in ("", ".", "..") for p in file.split("/")):
            raise ValueError(f"Invalid source path: {path}")
        chapter.sources.add(file)
        path += ".html"
    elif posixpath.normpath(posixpath.join("pages", unquote(path))) in pages:
        # Only chapters become HTML; other Markdown files, such as media downloads, keep their URL.
        path = path[:-3] + ".html"
    else:
        return href
    return parts._replace(path=path).geturl()


def rewrite_html_links(html: str, chapter: Chapter, pages: set[str]) -> str:
    def attribute(match):
        value = unescape(match[3])
        target = rewrite_href(value, chapter, pages)
        if target == value:
            return match[0]
        return f"{match[1]}{match[2]}{escape(target, quote=True)}{match[2]}"

    return outside_verbatim(html, lambda text: TAG.sub(lambda tag: HREF.sub(attribute, tag[0]), text))


def add_heading(chapter: Chapter, opening: Token, inline: Token, ids: set[str]):
    children = inline.children
    # An explicit {#id} keeps external links stable when the title changes.
    if not children:
        raise ValueError(f"{chapter.slug}.md: empty heading")
    last = children[-1]
    custom = re.search(r"\s+\{#([\w-]+)\}$", last.content) if last.type == "text" else None
    if custom:
        last.content = last.content[: custom.start()]
    title = "".join(t.content for t in children if t.type != "html_inline").strip()
    level = int(opening.tag[1:])
    if not title:
        raise ValueError(f"{chapter.slug}.md: empty heading")
    if level == 1:
        chapter.title = chapter.title or title
        anchor = f"{chapter.slug}-title"
    elif custom:
        anchor = custom[1]
    else:
        stem = re.sub(r"[^\w]+", "-", title.lower()).strip("-") or "heading"
        anchor = stem
        n = 2
        while anchor in ids:
            anchor = f"{stem}-{n}"
            n += 1
    if anchor in ids:
        raise ValueError(f"{chapter.slug}.md: duplicate heading ID: {anchor}")
    ids.add(anchor)
    chapter.headings.append(Heading(anchor, title, level))
    opening.attrSet("id", anchor)
    opening.attrSet("data-title", title)
    opening.attrSet("data-search-heading", "true")
    if level in (2, 3) and not any(t.type == "link_open" for t in children):
        children.insert(
            0, Token("link_open", "a", 1, attrs={"class": "heading-anchor", "href": f"#{anchor}"})
        )
        children.append(Token("link_close", "a", -1))


def parse(md: MarkdownIt, chapter: Chapter, body: str, pages: set[str]) -> list[Token]:
    tokens = md.parse(body)
    if (
        not tokens
        or tokens[0].tag != "h1"
        or sum(t.type == "heading_open" and t.tag == "h1" for t in tokens) != 1
    ):
        raise ValueError(f"{chapter.slug}.md: start with exactly one # title")
    ids = {chapter.slug, f"{chapter.slug}-overview"}
    for i, token in enumerate(tokens):
        if token.type == "heading_open":
            add_heading(chapter, token, tokens[i + 1], ids)
        if token.type == "html_block":
            token.content = rewrite_html_links(token.content, chapter, pages)
        for child in token.children or []:
            if child.type == "link_open":
                child.attrSet("href", rewrite_href(child.attrGet("href"), chapter, pages))
            elif child.type == "html_inline":
                child.content = rewrite_html_links(child.content, chapter, pages)
    return tokens[3:]  # The template places the H1 inside the hero.


def render_math(documents):
    # Operate on math tokens and on text in raw HTML, never on fenced, inline or <code> code.
    formulas = []
    targets = []
    blocks = []

    def collect(chapter, tex, display):
        formulas.append({"page": chapter.slug, "tex": tex.strip(), "displayMode": display})
        return len(formulas) - 1

    def html_math(chapter, html):
        def formula(match):
            display = match[1] is not None
            # Raw HTML escapes < and & as entities; KaTeX expects the characters.
            return f"\0{collect(chapter, unescape(match[1] if display else match[2]), display)}\0"

        # Odd parts are tags, so attribute values never become math.
        def text(segment):
            parts = TAG_SPLIT.split(segment)
            parts[::2] = [HTML_MATH.sub(formula, part) for part in parts[::2]]
            return "".join(parts)

        return outside_verbatim(html, text)

    for chapter, tokens in documents:
        for block in tokens:
            if block.type == "html_block":
                content = html_math(chapter, block.content)
                if content != block.content:
                    block.content = content
                    blocks.append(block)
            for token in block.children or [block]:
                if token.type in ("math_inline", "math_block", "math_block_eqno"):
                    targets.append((token, collect(chapter, token.content, token.type != "math_inline")))
    if not formulas:
        return
    result = subprocess.run(
        ["node", Path(__file__).with_name("math.cjs")],
        input=json.dumps(formulas),
        text=True,
        stdout=subprocess.PIPE,
        check=True,
    )
    rendered = json.loads(result.stdout)
    markup = [
        f'<div class="math-display">{html}</div>' if formula["displayMode"]
        else f'<span class="math-inline">{html}</span>'
        for formula, html in zip(formulas, rendered, strict=True)
    ]
    for block in blocks:
        # Markdown replaces NUL with U+FFFD, so these markers cannot come from the source.
        block.content = re.sub(r"\0(\d+)\0", lambda m: markup[int(m[1])], block.content)
    for token, index in targets:
        if token.type == "math_inline":
            token.type = "html_inline"
            token.content = markup[index]
        else:
            label = f" ({escape(token.info)})" if token.type == "math_block_eqno" else ""
            token.type = "html_block"
            token.content = f'<div class="math-display">{rendered[index]}{label}</div>\n'


def render_chapters(chapters, label) -> list[Chapter]:
    md = MarkdownIt("commonmark", {"html": True}).enable("table")
    md.use(texmath_plugin, delimiters="brackets").use(
        dollarmath_plugin, allow_labels=False, allow_space=False
    )
    md.renderer.rules.update(
        {
            "fence": code_block,
            "code_block": code_block,
            "table_open": lambda *_: '<div class="table-wrap"><table>\n',
            "table_close": lambda *_: "</table></div>\n",
        }
    )
    chapters = list(chapters)
    pages = {f"pages/{c.slug}.md" for c, _ in chapters}
    documents = [(c, parse(md, c, body, pages)) for c, body in chapters]
    render_math(documents)
    for chapter, tokens in documents:
        chapter.body = md.renderer.render(tokens, md.options, {"label": label})
    return [c for c, _ in documents]
