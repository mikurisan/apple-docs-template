+++
summary = "Package the whole site and check that search, equations, and source links work offline."
meta = "Build · Package · Verify"
hero = { theme = "offline" }
+++
# Offline reading

If you need the handbook in a lab or in the field, take the whole site with you. Once the files are on your device, you can open chapters, search headings, and print a page to PDF without a web server.

## Package the site {#package}

After installing the dependencies, run the build from the repository root. Open `dist/index.html` to check the result.

```bash
npm run build
```

<figure class="study-figure">
<div class="study-lab-map">
<div><span class="study-kicker">01 / Pages</span><strong>Standalone HTML</strong><span>Each chapter contains its text and navigation links.</span></div>
<div><span class="study-kicker">02 / Assets</span><strong>Styles and fonts</strong><span>The site includes the header pattern, images, and fonts for equations.</span></div>
<div><span class="study-kicker">03 / Index</span><strong>Heading search</strong><span>A local script lists the headings. Search needs no server or API.</span></div>
</div>
<figcaption>Figure 1. Copy all three parts together. Saving one page leaves out the other chapters and their shared assets.</figcaption>
</figure>

## Preserve relative paths

Zip the entire `dist/` directory. Ask readers to extract the archive before opening `index.html`. An archive viewer may show the first page without making the other files available to the browser.

| Path | Contents |
| --- | --- |
| `index.html` | Home page and table of contents |
| `pages/` | One HTML file per chapter |
| `assets/` | Styles, scripts, search index, and math fonts |
| `media/` | Images, downloads, and custom scripts |
| `sources/` | Previews of linked source files |

## Test without a connection

1. Disconnect from the network. Open a chapter, press `⌘ K` or `Ctrl+K`, and search for `equations`.
2. Open [Equations and notation](math.md). Check the fractions and square root.
3. Follow the link to [line 4 of average.py](../sources/average.py#L4). Check the highlighted line and the links back to the chapters.
4. Select **Print / PDF**. In the preview, the text should be visible without the sidebar or controls.

<details class="exercise"><summary>Why does the text look different offline?</summary><p>Local pages use fonts installed on your device. The site includes its own math fonts, so equations still render offline.</p></details>

## Update a copy

Replace the old directory with a fresh build so the search index matches the pages. Use relative paths for your own images, scripts, and downloads. Links to external sites still require an internet connection.
