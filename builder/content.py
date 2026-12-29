"""Read the ordered table of contents and the metadata of each document."""

import re
import tomllib
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
THEME = ROOT / "theme"
PALETTES = tomllib.loads((THEME / "heroes/palettes.toml").read_text(encoding="utf-8"))
LABELS = tomllib.loads((THEME / "labels.toml").read_text(encoding="utf-8"))


def labels(site: dict):
    """Return a label(key, **values) function for the site's language and [labels] overrides."""
    language = site["lang"].lower().split("-")[0]
    text = {**LABELS["en"], **LABELS.get(language, {})}
    overrides = site.get("labels", {})
    if not isinstance(overrides, dict):
        raise TypeError("[labels] must be a table")
    if unknown := overrides.keys() - text.keys():
        raise ValueError(f"Unknown labels: {', '.join(sorted(unknown))}")
    for key, value in overrides.items():
        counted = isinstance(LABELS["en"][key], list)
        if not (
            isinstance(value, str)
            or counted and isinstance(value, list) and len(value) == 2 and all(isinstance(v, str) for v in value)
        ):
            expected = "a string or [singular, plural]" if counted else "a string"
            raise TypeError(f"labels.{key} must be {expected}")
    text.update(overrides)

    def label(key: str, **values) -> str:
        value = text[key]
        if isinstance(value, list):
            value = value[values["n"] != 1]
        for name, item in values.items():
            value = value.replace(f"{{{name}}}", str(item))
        return value

    return label


@dataclass(frozen=True)
class Hero:
    theme: str
    start: str
    end: str
    ink: str
    image: str = ""


def hero(config: dict, docs: Path) -> Hero:
    """Resolve the page's palette and optional replacement image independently of its ID."""
    if not isinstance(config, dict) or config.keys() - {"theme", "from", "to", "ink", "image"}:
        raise ValueError(f"Invalid hero configuration: {config}")
    name = config.get("theme", "plain")
    if not isinstance(name, str) or name not in PALETTES:
        raise ValueError(f"Unknown hero theme: {name}")
    colors = [config.get(k, v) for k, v in zip(("from", "to", "ink"), PALETTES[name], strict=True)]
    if not all(isinstance(c, str) and re.fullmatch(r"#[0-9a-fA-F]{6}", c) for c in colors):
        raise ValueError(f"Expected #RRGGBB hero colors: {colors}")
    image = config.get("image", "")
    if not isinstance(image, str):
        raise TypeError("hero.image must be a filename relative to media/")
    if image:
        media = docs / "media"
        path = (media / image).resolve()
        if not path.is_relative_to(media.resolve()) or not path.is_file():
            raise ValueError(f"Missing or invalid hero image in media/: {image}")
        image = quote(path.relative_to(media.resolve()).as_posix())
    return Hero(name, *colors, image)


@dataclass(frozen=True)
class Heading:
    id: str
    title: str
    level: int


@dataclass
class Chapter:
    slug: str
    number: str
    group: str
    summary: str
    hero: Hero
    meta: str
    title: str = ""
    numbered: bool = True
    body: str = ""
    headings: list[Heading] = field(default_factory=list)
    sources: set[str] = field(default_factory=set)

    @property
    def url(self) -> str:
        return f"pages/{self.slug}.html"

    @property
    def heading(self) -> str:
        prefix = f"{self.number} · " if self.numbered else ""
        return prefix + self.headings[0].title

    @property
    def sections(self) -> list[Heading]:
        return [h for h in self.headings if h.level == 2]


def read_article(path: Path, docs: Path, group: str, number: int) -> tuple[Chapter, str]:
    source = path.read_text(encoding="utf-8-sig")
    front, separator, body = source.removeprefix("+++\n").partition("\n+++\n")
    if not source.startswith("+++\n") or not separator:
        raise ValueError("missing +++ TOML front matter")
    data = tomllib.loads(front)
    if unknown := data.keys() - {"summary", "nav_title", "numbered", "meta", "hero"}:
        raise ValueError(f"Unknown page settings: {', '.join(sorted(unknown))}")
    if not all(isinstance(data.get(k, ""), str) for k in ("summary", "nav_title", "meta")):
        raise TypeError("summary, nav_title and meta must be strings")
    if not isinstance(data.get("numbered", True), bool):
        raise TypeError("numbered must be true or false")
    if not data.get("summary", "").strip():
        raise ValueError("summary is required")
    chapter = Chapter(
        slug=path.stem,
        number=f"{number:02}",
        group=group,
        summary=data["summary"],
        hero=hero(data.get("hero", {}), docs),
        meta=data.get("meta", ""),
        title=data.get("nav_title", ""),
        numbered=data.get("numbered", True),
    )
    return chapter, body


def read_chapters(site: dict, docs: Path):
    seen = set()
    for group, slugs in site["groups"].items():
        if not group.strip() or not isinstance(slugs, list) or not slugs:
            raise ValueError(f"Expected a nonempty group of page IDs: {group}")
        for slug in slugs:
            if (
                not isinstance(slug, str)
                or not re.fullmatch(r"[a-z0-9][a-z0-9_-]*", slug)
                or slug == "index"
                or slug in seen
            ):
                raise ValueError(f"Invalid, reserved or duplicate page ID: {slug}")
            path = docs / "pages" / f"{slug}.md"
            try:
                article = read_article(path, docs, group, len(seen))
            except (TypeError, ValueError) as error:
                raise ValueError(f"{path}: {error}") from error
            seen.add(slug)
            yield article
    if not seen:
        raise ValueError("Add at least one page to [groups]")
