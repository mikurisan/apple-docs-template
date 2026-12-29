+++
summary = "Explain a process with a diagram, then let readers change the values in a live example."
meta = "SVG · Captions · Controls"
hero = { theme = "coordinates" }
+++
# Interactive figures

Start with the caption. What should the reader notice? A diagram can show a sequence of steps. A control can help readers explore what happens when one variable changes.

## Draw a process diagram

Each box describes one step in a field observation. The diagram wraps into two rows on small screens.

<figure class="flow-figure">
<div class="flow-line">
<div><b>Collect</b><span>Take three readings at one site.</span></div><i aria-hidden="true">→</i>
<div><b>Convert</b><span>Use the same units for all three.</span></div><i aria-hidden="true">→</i>
<div><b>Calculate</b><span>Find the mean and standard deviation.</span></div><i aria-hidden="true">→</i>
<div><b>Plot</b><span>Mark each value on a number line.</span></div>
</div>
<figcaption>Figure 1. Convert all readings to the same units before comparing them.</figcaption>
</figure>

## Change the spread {#demo}

The middle reading stays at 14. Drag the slider to move the other two points closer to the center or farther apart. Watch the mean and standard deviation. Which one stays the same?

<figure class="interactive" id="spread-demo">
<label for="spread">Distance from the center <output for="spread">2</output></label>
<input type="range" min="0" max="6" step="1" value="2" id="spread">
<svg viewBox="0 0 360 88" aria-hidden="true">
  <path d="M18 44H342M36 39V49M180 39V49M324 39V49" fill="none" stroke="#86868b"/>
  <g text-anchor="middle"><text x="36" y="67">8</text><text x="180" y="67">14</text><text x="324" y="67">20</text></g>
  <g fill="#0071e3"><circle cx="132" cy="44" r="5"/><circle cx="228" cy="44" r="5"/></g>
  <circle cx="180" cy="44" r="5" fill="#1d1d1f"/>
</svg>
<figcaption aria-live="polite">Readings: 12, 14, 16 · Mean: 14 · Standard deviation: 1.63</figcaption>
</figure>
<script defer src="../media/spread.js"></script>

<details class="exercise"><summary>Why does the mean stay the same?</summary><p>The outer points move by equal amounts in opposite directions. The readings always add up to 42, so the mean stays at 14. Moving the points farther apart increases the standard deviation.</p></details>

## Make figures work offline

Keep images and scripts in `docs/media/` and refer to them from a chapter with a relative path like `../media/spread.js`. Give the figure and caption an initial state that makes sense even when JavaScript is off.

```html
<script defer src="../media/spread.js"></script>
```
