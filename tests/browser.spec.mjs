import { test, expect } from '@playwright/test';
import { pathToFileURL } from 'node:url';
import { resolve } from 'node:path';

// Feature tests use a separate fixture so deleting the example manual never breaks CI.
test('project URL: every article fits the viewport and has working navigation', async ({page}) => {
  const errors = [];
  page.on('pageerror', error => errors.push(error.message));
  page.on('response', response => {
    if (response.status() >= 400 && response.url().includes('127.0.0.1')) errors.push(response.url());
  });
  await page.route('https://www.apple.com/**', route => route.abort());
  await page.goto('/project/');
  const cards = await page.locator('.chapter-card').evaluateAll(links => links.map(a => a.href));
  expect(cards.length).toBeGreaterThan(0);
  test.setTimeout(30_000 + cards.length * 1000);
  for (const [index, url] of cards.entries()) {
    await page.goto(url);
    expect(new URL(url).pathname).toMatch(/^\/project\/pages\//);
    await expect(page.locator('h1')).toHaveCount(1);
    await expect(page.locator('[aria-current=page]')).toHaveCount(1);
    await expect(page.locator('.chapter-pagination [rel=prev]')).toHaveCount(index ? 1 : 0);
    await expect(page.locator('.chapter-pagination [rel=next]')).toHaveCount(index + 1 < cards.length ? 1 : 0);
    await expect(page.locator('progress, [data-progress], .side-progress, .checkpoint')).toHaveCount(0);
    for (const width of [1440, 320]) {
      await page.setViewportSize({width, height: 844});
      await page.evaluate(() => document.fonts.ready);
      expect(await page.evaluate(() => document.documentElement.scrollWidth), url).toBe(width);
    }
  }
  expect(errors).toEqual([]);
});

test('landing-page reading position opens the sidebar', async ({page}) => {
  await page.setViewportSize({width: 390, height: 844});
  await page.goto('/example/');
  await expect(page.locator('#reading-position')).toHaveRole('button');
  await expect(page.locator('.sidebar')).toBeHidden();
  await page.locator('#reading-position').click();
  await expect(page.locator('.sidebar')).toHaveClass(/open/);
  await expect(page.locator('#reading-position')).toHaveAttribute('aria-expanded', 'true');
});

test('a custom image replaces the shared pattern; page palettes tint it independently', async ({page}) => {
  const image = page.waitForResponse(response => response.url().endsWith('cover.svg'));
  await page.goto('/example/');
  await expect(page.locator('.chapter-meta')).toHaveText('2 chapters');
  expect((await image).ok()).toBe(true);
  expect((await image).url()).toContain('/example/media/cover.svg');
  await expect(page.locator('.document-hero .hero-mark')).toHaveCount(0);
  await page.locator('.start-reading').click();
  const hero = page.locator('#offline > header');
  const mark = page.locator('.document-hero .hero-mark');
  await expect(hero).toHaveAttribute('data-hero-theme', 'start');
  await expect(hero).toHaveCSS('background-image', /rgb\(255, 0, 34\)/);
  await expect(mark).toHaveCSS('stroke', 'rgb(85, 117, 189)');
  const pattern = await mark.evaluate(svg => svg.outerHTML);
  await expect(hero.locator('h1')).toHaveText('A field guide to taking notes');
  await expect(hero.locator('.chapter-meta span')).toHaveText(['Chapter 00', '2 sections']);
  await expect(page.locator('[aria-current=page]')).toContainText('Field notes');
  await page.locator('a[rel=next]').click();
  await expect(page.locator('#demo > header')).toHaveAttribute('data-hero-theme', 'offline');
  expect(await mark.evaluate(svg => svg.outerHTML)).toBe(pattern);
  await expect(mark).toHaveCSS('stroke', 'rgb(57, 121, 94)');
  await page.setViewportSize({width: 390, height: 844});
  await expect(mark).toBeVisible();
  await expect(mark).toHaveCSS('pointer-events', 'none');
});

test('topbar controls stay aligned to the viewport edges on resize', async ({page}) => {
  await page.goto('/example/pages/offline.html');
  const offsets = () => page.evaluate(() => {
    const rect = selector => document.querySelector(selector).getBoundingClientRect();
    return {
      menu: rect('#menu-toggle svg').left,
      title: rect('.documentation-title > a').left,
      print: document.documentElement.clientWidth - rect('#print-button').right,
    };
  });
  const desktop = {menu: 22, title: 52, print: 22};
  for (const width of [1440, 1920, 2497, 2560, 3840]) {
    await page.setViewportSize({width, height: 600});
    expect(await offsets(), `${width}px`).toEqual(desktop);
  }
  await page.locator('#menu-toggle').click();
  await page.locator('.hero-action').click();
  await expect(page.locator('.topbar')).toHaveClass(/is-scrolled/);
  expect(await offsets()).toEqual(desktop);
  await page.setViewportSize({width: 390, height: 844});
  expect(await offsets()).toEqual({menu: 16, title: 46, print: 16});
});

test('sticky navigation, typography, section tracking, keyboard search and print', async ({page}) => {
  await page.setViewportSize({width: 1440, height: 600});
  await page.goto('/example/pages/offline.html');
  await expect(page.locator('body')).toHaveCSS('line-height', '25px');
  await expect(page.locator('body')).toHaveCSS('font-size', '17px');
  await expect(page.locator('h1')).toHaveCSS('font-size', '40px');
  await expect(page.locator('.chapter-content')).toHaveCSS('width', '820px');
  await expect(page.locator('.chapter-content h2').first()).toHaveCSS('font-size', '32px');
  await expect(page.locator('.topbar')).toHaveCSS('height', '52px');
  await expect(page.locator('.code-block')).toHaveCSS('border-radius', '15px');
  await page.locator('.hero-action').click();
  await expect(page.locator('#reading-position')).toHaveText('Overview');
  await expect(page.locator('.topbar')).toHaveClass(/is-scrolled/);
  await page.locator('#menu-toggle').click();
  await expect(page.locator('.sidebar')).toBeHidden();
  await page.locator('#reading-position').click();
  await expect(page.locator('.chapter-outline a').first()).toBeFocused();
  await expect(page.locator('.chapter-outline a').first()).toHaveClass(/is-revealed/);
  await page.keyboard.press('Control+k');
  await expect(page.locator('#search')).toBeFocused();
  await page.locator('#search').fill('destination');
  await expect(page.locator('#search-results a')).toHaveAttribute('href', '../pages/demo.html#target');
  await page.keyboard.press('Escape');
  await expect(page.locator('.toc')).toBeVisible();
  await page.evaluate(() => scrollTo(0, document.body.scrollHeight));
  await expect(page.locator('.chapter-outline a').last()).toHaveAttribute('aria-current', 'location');
  await page.emulateMedia({media: 'print'});
  await page.evaluate(() => dispatchEvent(new Event('beforeprint')));
  await expect(page.locator('details')).toHaveJSProperty('open', true);
  await expect(page.locator('.sidebar')).toBeHidden();
  await expect(page.locator('.hero-mark')).toBeHidden();
  await page.evaluate(() => dispatchEvent(new Event('afterprint')));
  await expect(page.locator('details')).toHaveJSProperty('open', false);
});

test('small screens: drawer, focus, backdrop and result navigation', async ({page}) => {
  await page.setViewportSize({width: 320, height: 640});
  await page.goto('/example/pages/offline.html');
  await expect(page.locator('.topbar')).toHaveCSS('height', '48px');
  await expect(page.locator('h1')).toHaveCSS('font-size', '28px');
  await expect(page.locator('.sidebar')).toBeHidden();
  await page.keyboard.press('Control+k');
  await expect(page.locator('.sidebar')).toBeVisible();
  expect((await page.locator('.sidebar').boundingBox()).width).toBeLessThanOrEqual(288);
  await page.locator('#search').fill('none');
  await expect(page.locator('.search-empty')).toContainText('No matching headings.');
  await page.keyboard.press('Escape');
  await page.keyboard.press('Escape');
  await expect(page.locator('#menu-toggle')).toBeFocused();
  await page.locator('#menu-toggle').click();
  await page.mouse.click(310, 220);
  await expect(page.locator('.sidebar')).toBeHidden();
  await page.keyboard.press('Control+k');
  await page.locator('#search').fill('destination');
  await page.locator('.search-results a').click();
  await expect(page).toHaveURL(/demo\.html#target$/);
  await expect(page.locator('.sidebar')).toBeHidden();
});

test('English navigation labels and clipboard confirmation', async ({page, context}) => {
  await context.grantPermissions(['clipboard-read', 'clipboard-write']);
  await page.goto('/example/pages/offline.html');
  await expect(page.getByRole('button', {name: 'Toggle sidebar'})).toBeVisible();
  await expect(page.getByRole('button', {name: 'Print / PDF'})).toBeVisible();
  await expect(page.getByRole('searchbox', {name: 'Search chapters and headings'})).toBeVisible();
  await expect(page.getByRole('navigation', {name: 'On this page'})).toBeVisible();
  const copy = page.getByRole('button', {name: 'Copy code'});
  await copy.click();
  await expect(copy).toHaveText('Copied');
  expect(await page.evaluate(() => navigator.clipboard.readText())).toContain('not math');
});

test('formula output, clipboard fallback and source deep links', async ({page}) => {
  await page.goto('/example/pages/offline.html');
  await expect(page.locator('.katex math')).toHaveCount(4);
  await expect(page.locator('.math-display')).toHaveCount(2);
  expect(await page.locator('.math-display').first().evaluate(el => el.innerText)).not.toContain('(x+y)');
  await page.evaluate(() => Object.defineProperty(navigator, 'clipboard', {value: undefined}));
  await page.getByRole('button', {name: 'Copy code'}).click();
  await expect(page.locator('.copy-code')).toHaveText('Selected');
  expect(await page.evaluate(() => getSelection().toString())).toContain('not math');
  await page.getByRole('link', {name: 'Source', exact: true}).click();
  await expect(page).toHaveURL(/example\/sources\/nested\/demo\.py\.html#L2$/);
  await expect(page.locator('.source-line:target')).toHaveText('print("1 < 2")');
  await expect(page.getByRole('link', {name: 'Line 2'})).toHaveAttribute('href', '#L2');
  await expect(page.getByRole('button', {name: 'Copy source code'})).toBeVisible();
  await page.locator('.source-backlinks a').click();
  await expect(page).toHaveURL(/example\/pages\/offline\.html$/);
});

test('file:// navigation and local search work without a network', async ({page, context}) => {
  await context.setOffline(true);
  await page.goto(pathToFileURL(resolve('dist/index.html')).href);
  await page.locator('.start-reading').click();
  await expect(page.locator('.chapter-content')).toBeVisible();
  await page.keyboard.press('Control+k');
  await page.locator('#search').fill('00');
  await expect(page.locator('.search-results a').first()).toBeVisible();
  await page.locator('.search-results a').first().click();
  await expect(page.locator('h1:target')).toBeVisible();
});

test('without JavaScript the article, math, anchors and pagination are readable', async ({browser, baseURL}) => {
  const page = await browser.newPage({baseURL, javaScriptEnabled: false, viewport: {width: 390, height: 844}});
  await page.goto('/example/');
  await page.locator('.chapter-card').first().click();
  await expect(page.locator('.hero-mark')).toBeVisible();
  await expect(page.locator('.katex-html').first()).toBeVisible();
  await expect(page.locator('pre code')).toContainText('not math');
  await page.locator('.hero-action').click();
  await expect(page).toHaveURL(/#offline-overview$/);
  await page.locator('[rel=next]').click();
  await expect(page).toHaveURL(/\/demo.html$/);
  await page.close();
});
