+++
summary = "Catch broken links, narrow-screen layout issues, and print problems before you publish."
meta = "Tests · Troubleshooting"
hero = { theme = "troubleshooting" }
+++
# Preflight checks

Build the site locally first. The builder checks page IDs, header settings, local links, source line numbers, and duplicate anchors. It replaces the previous build only after these checks pass.

## Run the tests

Install the dependencies and Chromium before the first run. After that, run `npm test` whenever you change the site.

```bash
npm ci
npx playwright install --only-shell chromium
npm test
```

## Read a build error

| Message | What to check |
| --- | --- |
| `Unknown hero theme` | Check `hero.theme` against the names in `theme/heroes/palettes.toml`. |
| `Broken local links` | The file before the arrow contains the link. Check the path and anchor after the arrow. |
| `duplicate id` | Look for repeated IDs in custom HTML or heading anchors. |
| `Missing or invalid hero image` | Check the file name and capitalization under `docs/media/`. |

## Try the site as a reader

- Open the longest heading on a phone. Check how it wraps and follow the links to adjacent chapters.
- Copy a command. Make sure the text contains no prompt or line numbers.
- Check captions, equations, and tables in print preview.
- Copy `dist/` to another directory and open `index.html` offline.
