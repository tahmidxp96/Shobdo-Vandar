/*
 * Renders tools/poster.html to docs/assets/. Needs Node.js and Playwright.
 * Usage: node tools/render_poster.js
 */
const path = require('path');
const { pathToFileURL } = require('url');
const { chromium } = require('playwright');

const VIEWS = { tall: ['poster.png', 800, 1000], wide: ['poster-wide.png', 1200, 630], compare: ['comparison.png', 1200, 610] };

(async () => {
  const browser = await chromium.launch();
  for (const [view, [file, width, height]] of Object.entries(VIEWS)) {
    const page = await browser.newPage({ viewport: { width, height }, deviceScaleFactor: 2 });
    await page.goto(`${pathToFileURL(path.join(__dirname, 'poster.html'))}?view=${view}`);
    await page.waitForSelector('body[data-done]');
    await page.screenshot({ path: path.join(__dirname, '..', 'docs', 'assets', file) });
  }
  await browser.close();
})();
