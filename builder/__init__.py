"""Generate standalone pages with relative URLs for both GitHub Pages and file://."""

import json
import shutil
import tomllib
from dataclasses import asdict
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined
from markupsafe import Markup

from .check import check_links
from .content import ROOT, THEME, hero, labels, read_chapters
from .markdown import copy_button, render_chapters, source_lines


def assets(docs: Path, output: Path, chapters):
    target = output / "assets"
    shutil.copytree(THEME / "assets", target)
    if (docs / "media").is_dir():
        shutil.copytree(docs / "media", output / "media")
    katex = ROOT / "node_modules/katex"
    shutil.copytree(katex / "dist/fonts", target / "katex/fonts")
    shutil.copyfile(katex / "dist/katex.min.css", target / "katex/katex.min.css")
    shutil.copyfile(katex / "LICENSE", target / "katex/LICENSE")
    index = [
        {
            "id": c.slug,
            "number": c.number,
            "title": c.title,
            "url": c.url,
            "headings": [asdict(h) for h in c.headings],
        }
        for c in chapters
    ]
    # Loading a classic script also works in browsers that forbid fetch() on file://.
    (target / "search-index.js").write_text(
        "window.DOCS_CHAPTERS = " + json.dumps(index, ensure_ascii=False) + ";\n", encoding="utf-8"
    )


def build(docs: Path, output: Path):
    site = tomllib.loads((docs / "site.toml").read_text(encoding="utf-8"))
    site.setdefault("lang", "en")
    home_title = site["home"].setdefault("title", "Table of contents")
    label = labels(site)
    chapters = render_chapters(read_chapters(site, docs), label)
    groups = {name: [] for name in site["groups"]}
    sources = {}
    for chapter in chapters:
        groups[chapter.group].append(chapter)
        for file in sorted(chapter.sources):
            sources.setdefault(file, []).append(chapter)

    env = Environment(
        loader=FileSystemLoader([THEME / "templates", THEME]),
        autoescape=True,
        undefined=StrictUndefined,
        trim_blocks=True,
        lstrip_blocks=True,
    )
    env.globals.update(
        site=site,
        chapters=chapters,
        groups=groups,
        label=label,
        copy_button=lambda text, name: Markup(copy_button(label, text, name)),
    )

    def write(url, template, chapter=None, **context):
        root = "../" * (len(Path(url).parts) - 1)
        html = env.get_template(template).render(root=root, chapter=chapter, **context)
        path = output / url
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(html + "\n", encoding="utf-8")

    assets(docs, output, chapters)
    write(
        "index.html",
        "index.html",
        kind="home",
        title=home_title,
        position=home_title,
        hero=hero(site["home"].get("hero", {}), docs),
    )
    write("pages/index.html", "redirect.html")
    for i, chapter in enumerate(chapters):
        write(
            chapter.url,
            "article.html",
            kind="chapter",
            chapter=chapter,
            title=chapter.title,
            hero=chapter.hero,
            previous=chapters[i - 1] if i else None,
            following=chapters[i + 1] if i + 1 < len(chapters) else None,
        )
    for file, backlinks in sources.items():
        path = (docs / "sources" / file).resolve()
        if not path.is_relative_to((docs / "sources").resolve()) or not path.is_file():
            raise ValueError(f"Missing or invalid source file: {file}")
        language, count, code = source_lines(path, label)
        write(
            f"sources/{file}.html",
            "source.html",
            kind="source",
            title=path.name,
            position=label("source_code"),
            file=file,
            language=language,
            count=count,
            code=code,
            backlinks=backlinks,
        )
    (output / ".nojekyll").touch()
    check_links(output)
    return len(chapters), len(sources)
