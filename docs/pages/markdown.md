+++
summary = "Use headings, lists, tables, and notes to make a long chapter easy to scan."
meta = "Headings · Lists · Tables"
hero = { theme = "glossary" }
+++
# Formatting a chapter

Give each chapter a question to answer. In the overview, tell readers what they will do and how to recognize a successful result. Use sections for the steps that follow.

## Organize the text

Start each file with one `#` heading after the page settings. The sidebar lists `##` headings under **On this page**. Search also finds `###` headings. On a desktop, hover over a section heading and select the `#` to link to it.

### Quotes and notes

Use a block quote for someone’s exact words. Use a note to point out a detail that readers might miss.

> Even if you return to the same spot, record the height and direction of the camera.

<div class="note"><strong>Keep the originals.</strong> A camera may reuse file names. When importing photos, save them in separate folders by date and location.</div>

### Numbered steps

1. Mark the camera position.
2. Set up the tripod and record its height and orientation.
3. Take a test photo. Check the timestamp and exposure.

## Compare options

Wide tables scroll horizontally on small screens without making the page itself wider. Put the information readers need most in the first columns.

| File | Format | Best for | Open with |
| --- | --- | --- | --- |
| Field log | Markdown | Notes and captions | Docs site |
| Measurements | CSV | Readings over time | Spreadsheet |
| Device settings | TOML | Groups of parameters | Text editor |

## Add optional details

Use HTML `details` and `summary` elements for longer explanations. Select the question below to reveal the answer. The print view opens these sections automatically.

<details class="exercise"><summary>How do I search the full text?</summary><p>Sidebar search matches headings across chapters. To find a phrase in the current chapter, press ⌘ F or Ctrl+F in your browser.</p></details>

```html
<details class="exercise">
  <summary>Where should I save the photos?</summary>
  <p>Use a separate folder for each visit.</p>
</details>
```
