// Optional fidelity check against an existing copy of the original study/ site.
// Generate matching content in a temporary directory; never ship the course or edit either site.
import { execFileSync } from 'node:child_process';
import { mkdtemp, mkdir, readFile, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { basename, join, resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
import { chromium } from 'playwright';

if (!process.argv[2]) throw new Error('Usage: npm run test:reference -- /path/to/study');
const reference = resolve(process.argv[2]);
const temp = await mkdtemp(join(tmpdir(), 'docs-compare-'));
const browser = await chromium.launch();
const url = path => pathToFileURL(path).href;
const quote = JSON.stringify;

async function fixture(page) {
  await page.goto(url(join(reference, 'index.html')));
  const {site, home, groups, links} = await page.evaluate(() => {
    const text = selector => document.querySelector(selector).textContent;
    const cards = [...document.querySelectorAll('.chapter-card')];
    return {
      site: {lang: document.documentElement.lang, brand: text('.breadcrumb'), title: text('h1'),
        description: text('.landing-intro'), web_fonts: false, footer: []},
      home: {title: text('#reading-position'), eyebrow: text('.chapter-eyebrow'),
        meta: [...document.querySelectorAll('.chapter-meta span')].slice(1).map(el => el.textContent),
        action: text('.start-reading').replace(/ →$/, ''), hint: text('.reading-hint'),
        heading: text('.course-content > h2'), intro: text('.course-content > p')},
      groups: Object.fromEntries([...document.querySelectorAll('.course-group')].map(group => [
        group.querySelector('h2').textContent,
        [...group.querySelectorAll('.chapter-card')].map(a => a.dataset.chapterCard),
      ])),
      links: cards.map(a => [a.getAttribute('href'), `pages/${a.dataset.chapterCard}.html`]),
    };
  });
  if (links.length !== 18) throw new Error('Expected the original study index with 18 chapters');
  await mkdir(join(temp, 'pages'));
  for (const [path, dest] of links) {
    await page.goto(url(join(reference, path)));
    const article = await page.evaluate(() => {
      const text = selector => document.querySelector(selector).textContent;
      return {
        title: text('h1'), nav: text('.breadcrumb span:last-child'), summary: text('.chapter-goal'),
        meta: text('.chapter-meta span:last-child'),
        theme: document.querySelector('.document-hero').dataset.heroTheme,
        headings: [...document.querySelectorAll('h2[data-search-heading]')].map(el => el.textContent),
      };
    });
    const title = article.title.replace(/^\d+ · /, '');
    const front = ['+++', `summary = ${quote(article.summary)}`, `nav_title = ${quote(article.nav)}`,
      `numbered = ${title !== article.title}`, `meta = ${quote(article.meta)}`,
      `hero = { theme = ${quote(article.theme)} }`, '+++', `# ${title}`];
    // Only the offline article's opening text is needed for the full viewport comparison.
    const sections = article.headings.map(h => `## ${h}`);
    if (article.theme === 'offline') {
      const md = await readFile(join(reference, 'chapters', basename(path, '.html') + '.md'), 'utf8');
      const [intro, first] = md.split(/^## /m);
      sections[0] = intro.slice(intro.indexOf('\n')) + '## ' + first;
    }
    await writeFile(join(temp, dest.replace(/html$/, 'md')), [front.join('\n'), ...sections].join('\n\n'));
  }
  const toml = obj => Object.entries(obj).map(([key, value]) => `${quote(key)} = ${quote(value)}`).join('\n');
  await writeFile(join(temp, 'site.toml'), [toml(site), '[home]', toml(home), 'hero = { theme = "course" }',
    '[groups]', toml(groups)].join('\n'));
  execFileSync('uv', ['run', '--locked', 'python', '-c',
    'from builder import build; from pathlib import Path; import sys; p=Path(sys.argv[1]); build(p,p/"generated")',
    temp]);
  return [['index.html', 'index.html'], ...links];
}

// Give the reference the same English UI strings in memory. Keep its original
// elements, styles, article text, and icons (including the nested arrow) intact.
async function matchLabels(original, template) {
  const labels = await template.evaluate(() => {
    const selectors = ['.documentation-title > a', '#print-button span', '.chapter-meta span:first-child'];
    if (document.querySelector('.chapter')) {
      selectors.push('.hero-action', '.chapter-meta span:nth-child(2)', '.chapter-outline p',
        '.chapter-outline a:first-of-type', '.chapter-content h2:first-child a');
    }
    return {
      placeholder: document.querySelector('#search').placeholder,
      text: selectors.map(selector => [selector, document.querySelector(selector).firstChild.nodeValue]),
    };
  });
  await original.evaluate(({placeholder, text}) => {
    document.querySelector('#search').placeholder = placeholder;
    for (const [selector, value] of text) document.querySelector(selector).firstChild.nodeValue = value;
  }, labels);
}

try {
  const original = await browser.newPage({reducedMotion: 'reduce'});
  const template = await browser.newPage({reducedMotion: 'reduce'});
  const pairs = await fixture(original);
  let total = 0;
  let failed = 0;
  for (const [ref, dest] of pairs) {
    await original.goto(url(join(reference, ref)));
    await template.goto(url(join(temp, 'generated', dest)));
    await matchLabels(original, template);
    // Compare the original gradients and layout, not the intentionally replaced artwork.
    for (const page of [original, template]) {
      await page.addStyleTag({content: '.document-hero > .hero-mark { visibility: hidden !important; }'});
    }
    for (const width of [1440, 390, 320]) {
      const screenshots = await Promise.all([original, template].map(async page => {
        await page.setViewportSize({width, height: width === 1440 ? 960 : 844});
        await page.evaluate(() => document.fonts.ready);
        const images = [await page.locator('.document-hero').screenshot()];
        if (['index.html', 'pages/offline.html'].includes(dest)) images.push(await page.screenshot());
        return images;
      }));
      for (const [i, expected] of screenshots[0].entries()) {
        total++;
        const actual = screenshots[1][i];
        if (actual.equals(expected)) continue;
        failed++;
        const dir = `test-results/reference/${basename(dest, '.html')}-${width}-${i ? 'viewport' : 'hero'}`;
        await mkdir(dir, {recursive: true});
        await writeFile(join(dir, 'expected.png'), expected);
        await writeFile(join(dir, 'actual.png'), actual);
        console.error(`Mismatch: ${dir}`);
      }
    }
  }
  console.log(`${total - failed}/${total} identical Chromium screenshots (file://, excluding hero artwork).`);
  if (failed) process.exitCode = 1;
} finally {
  await browser.close();
  await rm(temp, {recursive: true, force: true});
}
