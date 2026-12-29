+++
summary = "Preview the sample site, rename it, and write your first chapter in Markdown."
nav_title = "Your first chapter"
numbered = false
meta = "Setup · Preview · Editing"
hero = { theme = "start" }
+++
# Build a docs site with Markdown

This handbook uses the template you’re about to edit. The wave in the header is a sample. You can [change its color or use your own image](headers.md) on any page. Start with the site title to see how a change in one file appears across the site.

## Preview the site

Install Node.js 24 and uv. From the repository root, run:

```bash
npm ci
npm run preview
```

Open `http://127.0.0.1:8000/` in your browser. Leave the server running. After each edit, run `npm run build` in a second terminal and refresh the page. Press `Ctrl+C` in the first terminal to stop the server.

## Rename the site

In `docs/site.toml`, change `title` to the name of your project. It appears on the home page, at the top of the sidebar, and in the browser tab. Use `brand` for the shorter name in the breadcrumb.

```toml
title = "North Shore Field Guide"
brand = "North Shore"
```

## Write your first chapter

Replace the contents of `docs/pages/start.md` with the example below. The two `+++` lines enclose the page settings. The first Markdown heading becomes the chapter title.

```markdown
+++
summary = "Record the time, location, and visibility at your observation site."
hero = { theme = "map" }
+++
# Your first observation

Before you leave, check that your camera and data logger show the same time.

## Mark the location

Record the site name and coordinates so you can return to the same spot.
```

Replace the entire `[groups]` section in `docs/site.toml` with these two lines. Rebuild the site. The table of contents should now list only your new chapter.

```toml
[groups]
"Field notes" = ["start"]
```

<div class="note"><strong>Edit the source files.</strong> Each build replaces <code>dist/</code>. Any changes you make directly to the generated HTML will be lost.</div>

## Share the handbook

Run `npm run build`. For readers without a network connection, [package the entire site](offline.md#package). For a permanent web address, [publish it on GitHub Pages](deploy.md).
