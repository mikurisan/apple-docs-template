// Pre-render a batch in one Node process. No KaTeX JavaScript is shipped to readers.
const { readFileSync } = require('node:fs');
const katex = require('katex');
const formulas = JSON.parse(readFileSync(0, 'utf8'));
const output = formulas.map(({ tex, displayMode, page }) => {
  try {
    return katex.renderToString(tex, {
      displayMode, output: 'htmlAndMathml', strict: 'ignore', trust: false, throwOnError: true,
    });
  } catch (error) {
    throw new Error(`${page}.md: ${error.message}`);
  }
});
process.stdout.write(JSON.stringify(output));
