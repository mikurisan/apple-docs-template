+++
summary = "Give readers a snippet to copy or link to a specific line in the full source file."
meta = "Syntax · Copying · Links"
hero = { theme = "source" }
+++
# Code and source files

Include short commands directly in a chapter. When readers need the surrounding code, link to a line in the source file so they can see how the example fits together.

## Copy a runnable example

Put three backticks above and below a code block. After the opening backticks, name the language, such as `python`, `bash`, or `json`. Copy and run this Python example. It should print `14.0`.

```python
readings = [12, 14, 16]
mean = sum(readings) / len(readings)
print(mean)
```

Select **Copy** to copy just the code, without the language label. If your browser blocks clipboard access, the button changes to **Selected**. Press `⌘ C` or `Ctrl+C` to copy the selection.

## Link to a source line {#source}

The snippet assumes there is at least one reading. Open [line 4 of average.py](../sources/average.py#L4) to see how the full function handles an empty list.

```markdown
[Line 4 of average.py](../sources/average.py#L4)
```

Place the file in `docs/sources/` and link to it from a chapter, either in Markdown or with an HTML `<a href>` inside a figure or note. The builder creates a separate preview with line numbers. Under **Referenced by**, the preview links back to every chapter that cites the file.

## Choose what to publish

Use only UTF-8 text files that you can share publicly. Check for tokens, internal hostnames, and personal paths. Even if you link to just one line, the preview shows the entire file.
