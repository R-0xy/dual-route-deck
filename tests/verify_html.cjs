// Offline Chromium regression test for dist/demo-deck.html
const assert = require('node:assert/strict');
const path = require('node:path');
const { pathToFileURL } = require('node:url');
const { chromium } = require('playwright');

const ROOT = path.resolve(__dirname, '..');
const HTML_URL = pathToFileURL(path.join(ROOT, 'dist', 'demo-deck.html')).href;

async function main() {
  const browser = await chromium.launch({
    executablePath: process.env.CHROMIUM_PATH || undefined
  });
  try {
    const context = await browser.newContext({
      offline: true,
      viewport: { width: 1280, height: 720 }
    });
    const page = await context.newPage();
    const errors = [];
    const requests = [];
    page.on('console', msg => { if (msg.type() === 'error') errors.push(msg.text()); });
    page.on('pageerror', err => errors.push(err.message));
    page.on('request', req => { if (/^https?:/.test(req.url())) requests.push(req.url()); });

    await page.goto(HTML_URL);

    // 1. Walk full route forward via ArrowRight
    const visitedFull = new Set();
    for (let guard = 0; guard < 40; guard++) {
      const state = await page.evaluate(() => ({
        id: document.querySelector('.slide.active').id,
        nextDisabled: document.querySelector('#next').disabled,
        overflow: document.querySelector('.slide.active').scrollHeight > 1085
      }));
      assert.equal(state.overflow, false, `Overflow detected on ${state.id}`);
      visitedFull.add(state.id);
      if (state.nextDisabled) break;
      await page.keyboard.press('ArrowRight');
    }
    assert.equal(visitedFull.size, 8, `Expected 8 slides in full route, visited ${visitedFull.size}`);

    // 2. Switch to short route and verify counter + traversal
    await page.locator('#more').click();
    await page.locator('#routeMode').selectOption('short');
    await page.keyboard.press('Home');
    const visitedShort = [];
    for (let guard = 0; guard < 30; guard++) {
      const state = await page.evaluate(() => ({
        id: document.querySelector('.slide.active').id,
        nextDisabled: document.querySelector('#next').disabled
      }));
      if (visitedShort.at(-1) !== state.id) visitedShort.push(state.id);
      if (state.nextDisabled) break;
      await page.keyboard.press('ArrowRight');
    }
    assert.deepEqual(visitedShort, ['slide-1', 'slide-3', 'slide-5', 'slide-8']);

    // 3. Verify notes dialog opens with N key
    await page.keyboard.press('n');
    const noteOpen = await page.evaluate(() => document.querySelector('#notesDialog').open);
    assert.equal(noteOpen, true, 'Notes dialog failed to open on N key');

    assert.deepEqual(errors, [], `Console/page errors: ${errors.join('; ')}`);
    assert.deepEqual(requests, [], `Unexpected network requests: ${requests.join('; ')}`);
    console.log(JSON.stringify({ status: 'ok', fullSlides: visitedFull.size, shortRoute: visitedShort, errors: 0, requests: 0 }));
  } finally {
    await browser.close();
  }
}

main().catch(err => {
  console.error(err);
  process.exit(1);
});
