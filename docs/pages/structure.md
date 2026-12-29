+++
summary = "Reorder chapters and rename headings without breaking links."
meta = "Groups · Links · IDs"
hero = { theme = "map" }
+++
# Chapters and links

A chapter has three names with different jobs. Its file name determines the URL, its heading tells readers what to expect, and its number shows where it falls in the reading order.

## Set the reading order

In the `[groups]` section of `docs/site.toml`, each group lists the files in `docs/pages/` without the `.md` extension. For example, a field guide with three chapters might use two groups:

```toml
[groups]
"Before you leave" = ["start", "equipment"]
"In the field" = ["location"]
```

Chapter numbers start at `00` and continue across groups. Move `location` ahead of `equipment` and rebuild. The home page, sidebar, and previous and next links all update. The URL `pages/location.html` stays the same.

## Link to another chapter

Write links relative to the current Markdown file. For example, `[Offline reading](offline.md)` becomes a link to `offline.html` in the published site. Try it here: [Offline reading](offline.md). Links in raw HTML, such as `<a href="offline.md">`, work the same way. Only chapters listed in `[groups]` change to `.html`. A link to another Markdown file, such as `../media/notes.md`, keeps its address.

To link directly to a section, give its heading an explicit ID:

```markdown
## Package the site {#package}
```

Now `[Package the site](offline.md#package)` will still lead to [the same section](offline.md#package) if you rewrite the heading. Keep the ID unchanged.

## Keep drafts out of the site

The builder skips Markdown files that are not in `[groups]`. You can commit a draft and add it to the list after review. This does not make the draft private: anyone who can read the repository can still see it. The builder also copies everything in `docs/media/`, even files that no chapter links to.
