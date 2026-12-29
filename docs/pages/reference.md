+++
summary = "Find the file to edit or the shortcut to search, navigate, and print."
meta = "Files · Settings · Keys"
hero = { theme = "references" }
+++
# Settings and shortcuts

To change a single chapter, edit its Markdown file. To change the home page or the reading order, edit the site configuration.

## File locations

| What to change | Source |
| --- | --- |
| Site name, home page, and table of contents | `docs/site.toml` |
| Chapter titles, summaries, headers, and text | `docs/pages/*.md` |
| Images, scripts, and downloads | `docs/media/` |
| Files for source previews | `docs/sources/` |
| Sample header pattern and palettes | `theme/heroes/pattern.svg` and `theme/heroes/palettes.toml` |
| Page structure and navigation | `theme/templates/` |
| Styles and browser behavior | `theme/assets/` |
| Build and deployment workflow | `.github/workflows/pages.yml` |

## Chapter settings

```toml
summary = "Describe the task this chapter helps readers complete."
meta = "Examples · Reference"
hero = { theme = "map", from = "#e9f2fc", to = "#f8fbff" }
```

The required `summary` appears in the table of contents and the chapter header. Use `meta` for an optional note below the summary. Omit `hero` for a light gradient without a pattern.

## Interface text

Set `lang` in `docs/site.toml` to choose the interface language. `en` and `zh-CN` are included. Other languages use English until you translate the labels. Override any phrase in a `[labels]` table. The keys and the built-in text are listed in `theme/labels.toml` in the repository.

```toml
lang = "zh-CN"

[labels]
chapter = "第 {number} 章"
sections = "{n} 节"
lines = ["{n} line", "{n} lines"]
```

The builder replaces `{n}`, `{number}`, `{title}`, and `{file}`. Give a count a single string, or `[singular, plural]` for languages that need both.

## Keyboard shortcuts

| Keys | Action |
| --- | --- |
| `⌘ K` or `Ctrl+K` | Open the sidebar and focus the search field. |
| `Escape` | Clear the search. On a small screen, press again to close the drawer. |
| `Tab` or `Shift+Tab` | Move to the next or previous control. |
| `Enter` | Follow a link or expand or collapse a note. |
| `⌘ P` or `Ctrl+P` | Print the current page. |
