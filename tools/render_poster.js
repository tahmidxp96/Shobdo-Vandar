/*
 * Renders tools/poster.html to docs/assets/. Needs Node.js, Playwright and ffmpeg.
 * Usage: node tools/render_poster.js
 */
const fs = require('fs');
const os = require('os');
const path = require('path');
const { execFileSync } = require('child_process');
const { pathToFileURL } = require('url');
const { chromium } = require('playwright');

const ASSETS = path.join(__dirname, '..', 'docs', 'assets');
const VIEWS = {
  'tall': ['poster.png', 800, 1000],
  'wide': ['poster-wide.png', 1200, 630],
  'compare': ['comparison.png', 1200, 610],
  'border': ['border.png', 1200, 55],
  'card-en-bn': ['download-en-bn.png', 600, 250],
  'card-bn': ['download-bn.png', 600, 250],
};
const FPS = 15, WORDS = 3, SECONDS_PER_WORD = 4;

const open = async (page, view) => {
  await page.goto(`${pathToFileURL(path.join(__dirname, 'poster.html'))}?view=${view}`);
  await page.waitForSelector('body[data-done]');
};

/** Films a demo by stepping its clock: `sewing` draws any moment, `endings` runs on animation frames. */
async function film(browser, view) {
  const page = await browser.newPage({ viewport: { width: 900, height: 270 } });
  await page.addInitScript(() => {
    let queue = [];
    window.requestAnimationFrame = f => queue.push(f);
    window.step = t => { const due = queue; queue = []; due.forEach(f => f(t)); };
  });
  await open(page, view);
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), `${view}-`));
  let n = 0;
  for (let word = 0; word < WORDS; word++) {
    await page.evaluate(i => window.play(i), word);
    for (let f = 0; f < FPS * SECONDS_PER_WORD; f++) {
      const url = await page.evaluate(t => { window.frame ? window.frame(t) : window.step(t); return document.querySelector('canvas').toDataURL(); }, 1 + f * 1000 / FPS);
      fs.writeFileSync(path.join(dir, `${String(n++).padStart(4, '0')}.png`), Buffer.from(url.split(',')[1], 'base64'));
    }
  }
  execFileSync('ffmpeg', ['-loglevel', 'error', '-y', '-framerate', FPS, '-i', path.join(dir, '%04d.png'),
    '-vf', `split[a][b];[a]palettegen=max_colors=24:stats_mode=full[p];[b][p]paletteuse=dither=none`, path.join(ASSETS, `${view}.gif`)]);
  fs.rmSync(dir, { recursive: true });
}

(async () => {
  const browser = await chromium.launch();
  for (const [view, [file, width, height]] of Object.entries(VIEWS)) {
    const page = await browser.newPage({ viewport: { width, height }, deviceScaleFactor: 2 });
    await open(page, view);
    await page.screenshot({ path: path.join(ASSETS, file) });
    await page.close();
  }
  await film(browser, 'sewing');
  await film(browser, 'endings');
  await browser.close();
})();
