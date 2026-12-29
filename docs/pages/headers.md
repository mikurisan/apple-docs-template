+++
summary = "Recolor the sample wave, replace it with an image, or keep just the gradient."
meta = "Colors · Images"
hero = { theme = "advanced" }
+++
# Page headers

The wave in this header is a sample. Each chapter has its own `hero` setting between the `+++` lines. The home page uses the same setting under `[home]` in `docs/site.toml`.

## Choose a palette {#presets}

[Your first chapter](start.md) and [Chapters and links](structure.md) share one pattern. Change `theme` from `start` to `map` to switch from green to blue.

```toml
hero = { theme = "map" }
```

See `theme/heroes/palettes.toml` for all the colors. To change the pattern across the site, edit `theme/heroes/pattern.svg`.

## Adjust individual colors

Use `ink` for the wave and `from` and `to` for the gradient. Each accepts a six-digit hex color. Override only the colors you want to change.

```toml
hero = { theme = "map", ink = "#5575bd" }
```

For a gradient without the wave, omit `theme` or set it to `plain`. Set `from` and `to` to the same color for a solid background.

## Use your own image {#image}

Place an image in `docs/media/`, for example `docs/media/cover.svg`. Replace the chapter’s `hero` line with:

```toml
hero = { image = "cover.svg" }
```

The image replaces the wave and fills the header from the center. You can keep `theme` to show its gradient through transparent areas. Small screens may crop the edges, so keep essential information in the text.
