# Docs Pages Template

Write a handbook in Markdown and publish it on GitHub Pages. The template builds a static site with a searchable sidebar, section links, syntax highlighting, math, and a print layout. Each chapter has its own URL and works under a project path or directly from disk.

The [12 sample chapters](docs/pages) double as a guide to the template. Replace them with your own content when you are ready.

## Preview the site

Install **Node.js 24** (with npm) and **uv**. The build uses `package-lock.json` and `uv.lock` to install the project dependencies.

```sh
npm ci
npm run preview
```

Open `http://127.0.0.1:8000/`. The preview command builds once and starts a local server. After an edit, run `npm run build` in another terminal and refresh the page.

For offline reading, open `dist/index.html` directly. To share the site, copy or zip the **entire** `dist/` directory. The next build replaces that directory, so make edits in the source files instead.

## Write your first chapter

1. Set the site name, description, footer, and `[home]` fields in [docs/site.toml](docs/site.toml).
2. Create `docs/pages/intro.md` using the example below.
3. Replace the **entire** `[groups]` section at the end of `docs/site.toml` with the one below, then run `npm run build`.

`docs/pages/intro.md`:

```markdown
+++
summary = "Install the tools and check the result with a sample dataset."
nav_title = "Installation"
meta = "Setup · Verification"
hero = { theme = "offline" }
+++
# Run your first example

Start with the sample data before importing your own files.

## Check the environment {#environment}

Confirm that the tools are available in your terminal.
```

`docs/site.toml`:

```toml
[groups]
"Getting started" = ["intro"]
```

### Files, titles, and navigation

- **File names** determine URLs. `intro.md` becomes `pages/intro.html`. Start with a lowercase letter or digit and use only lowercase letters, digits, `-`, and `_`. The name `index` is reserved.
- **Reading order** comes from `[groups]`. List each chapter once, without its extension. The builder numbers chapters from `00` and generates the sidebar, table of contents, and previous and next links. Unlisted Markdown files stay out of the site.
- **Page settings** go between the `+++` lines as TOML. The required `summary` appears on the home page and in the chapter header. Use `nav_title` for a shorter navigation label, `meta` for extra details, and `numbered = false` to hide the number in the main heading.
- **Headings** start with exactly one `#` title. The **On this page** list uses `##` headings. Second- and third-level headings get links automatically. For a stable link, add an explicit ID such as `{#environment}` and write `[Check the environment](intro.md#environment)` in another chapter.

## Customize page headers

The home page and chapters share a [sample wave pattern](theme/heroes/pattern.svg). Each page can use its own colors or replace the wave with a custom image. Set `hero` in a chapter’s front matter or under `[home]` in `docs/site.toml`. Choose **one** of these examples per page:

```toml
hero = { theme = "start" }                    # Use a preset palette
hero = { theme = "map", ink = "#5575bd" }     # Change the wave color
hero = { from = "#f0f4e9", to = "#fbfcf8" }   # Show only a gradient
hero = { image = "cover.svg" }                # Use your own docs/media/cover.svg
```

`theme` selects a [palette](theme/heroes/palettes.toml). The default, `plain`, has no pattern. `from`, `to`, and `ink` accept `#RRGGBB` values. An `image` path is relative to `docs/media/`. The image fills the header, with the gradient visible through transparent areas. See [Page headers](docs/pages/headers.md) for details.

## Reading and writing features

| Feature | How to use it |
| --- | --- |
| Navigation | Press `⌘ K` or `Ctrl+K` to search headings across chapters. Press `Esc` to clear the search. Select the current section in the top bar to find it in the sidebar. |
| Code | Add a language to a fenced block for highlighting. Link to `../sources/average.py#L4` to generate a [source preview](docs/pages/code.md) with line numbers and links back to the chapters. |
| Math | Use `\(…\)` or `$…$` inline and `\[…\]` or `$$…$$` for display equations. Inside raw HTML such as figures and `details`, use `\(…\)` and `\[…\]`. The build renders HTML and MathML and includes the KaTeX fonts. |
| Figures and notes | Add [tables, notes, and expandable details](docs/pages/markdown.md) or [SVG figures and scripts](docs/pages/figures.md). The print view expands details and hides navigation and decorative artwork. |
| Language | Set `lang` in `docs/site.toml`. English and Simplified Chinese (`zh-CN`) include all interface text, such as **Overview**, **Copy**, and the chapter count. To change a phrase, add a `[labels]` table with keys from [theme/labels.toml](theme/labels.toml), for example `overview = "Summary"`. |
| Fonts | With `web_fonts = true`, online pages try installed fonts first, then Apple web fonts. Set it to `false` to disable web fonts. Offline pages and `file://` use system fonts. |

**Publish only trusted content.** Markdown can include raw HTML and scripts. The site includes every file in `docs/media/` and a full preview of each linked file in `docs/sources/`, even if a chapter links to just one line. Keep credentials and private files out of both directories.

## Publish on GitHub Pages

To offer this repository as a template, enable **Template repository** under **Settings → General**. To start a new site from it:

1. Select **Use this template → Create a new repository**.
2. In the new repository, open **Settings → Pages**. Under **Build and deployment**, set **Source** to **GitHub Actions**.
3. Open **Actions → Pages → Run workflow** and select the default branch, or push a change to that branch.

The [Pages workflow](.github/workflows/pages.yml) builds and tests the site. It deploys `dist/` only on a push or manual run on the default branch. Pull requests never deploy. You do not need to commit generated files or configure a base URL.

## Run the checks

```sh
npx playwright install --only-shell chromium
npm test
```

The build checks local links, source line references, duplicate IDs, and header settings. Browser tests exercise both the current site and a separate test handbook, so the tests still work after you remove the sample chapters. On Linux, add `--with-deps` to the browser installation command if system libraries are missing.

**Optional visual comparison:** If you have the original `study/` directory, run `npm run test:reference -- /path/to/study`. The script builds a temporary site from the reference content, matches the UI labels in memory, and hides the decorative header artwork on both sides. It compares the gradients and layout in Chromium at widths of 1440, 390, and 320 pixels. The 63 comparisons cover the home page and 18 chapter headers, plus the full viewport on the home page and the `offline` chapter. Differences are saved in `test-results/reference/`. This check is independent of the sample chapters and the deployment workflow.

## Repository layout

| Directory | Contents |
| --- | --- |
| `docs/` | Site settings, chapters, media, and source examples |
| `theme/templates/` | Jinja templates for the home page, chapters, navigation, and source previews |
| `theme/heroes/` | Color palettes and the shared SVG pattern |
| `theme/assets/` | Styles, responsive layout, print rules, and browser interactions |
| `builder/` | Markdown parsing, code and math rendering, search indexing, and link checks |
| `tests/` | Build tests and Playwright browser tests |

[MIT License](LICENSE). The generated site includes the KaTeX license at `assets/katex/LICENSE`.
