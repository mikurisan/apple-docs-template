+++
summary = "Write inline math and display equations using a set of field readings."
meta = "LaTeX · KaTeX · MathML"
hero = { theme = "math" }
+++
# Equations and notation

Suppose you take three readings at the same site: \(12\), \(14\), and \(16\). What is the mean, and how far do the readings spread out around it?

## Define variables inline

Let \(x_i\) be the \(i\)th reading and \(n\) the number of readings. Use inline math when a symbol belongs in a sentence.

```markdown
Let \(x_i\) be the \(i\)th reading.
```

## Display an equation

Give a longer expression its own paragraph. To find the mean, add the three readings and divide by the number of readings:

\[
\bar{x} = \frac{1}{n}\sum_{i=1}^{n} x_i = \frac{12 + 14 + 16}{3} = 14 .
\]

```latex
\[
\bar{x} = \frac{1}{n}\sum_{i=1}^{n} x_i
\]
```

You can also use `$` on either side of inline math or put `$$` on separate lines around a display equation. Inside a code block, the notation stays visible as plain text.

In raw HTML, such as a figure caption or a `details` note, use `\(…\)` and `\[…\]`. Write `&lt;` for a less-than sign. Math in tag attributes, comments, and `code`, `pre`, `kbd`, `samp`, `script`, `style`, and `textarea` elements stays as written.

## Compare two sets of readings

Two sets can have the same mean but differ in spread. The population standard deviation $\sigma$ measures that spread:

$$
\sigma = \sqrt{\frac{1}{n}\sum_{i=1}^{n}(x_i-\bar{x})^2} .
$$

| Readings | Mean | Population standard deviation |
| --- | --- | --- |
| 12, 14, 16 | 14 | About 1.63 |
| 13, 14, 15 | 14 | About 0.82 |

The closer the readings are to the mean, the smaller the standard deviation. Try moving the points in the [interactive figure](figures.md#demo) to see what changes.
