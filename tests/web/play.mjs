import { playMobile, checkTouchDesktop } from './mobile.mjs';
import { chromium } from 'playwright';
import { PNG } from 'pngjs';
import { mkdir } from 'node:fs/promises';
import assert from 'node:assert/strict';

const out = process.env.CAPTURE_DIR || 'captures';
const url = process.env.GAME_URL || 'http://127.0.0.1:4173/underhold/';
await mkdir(out, { recursive: true });
const browser = await chromium.launch({
  // Linux WebGPU presentation needs a display; CI provides one with Xvfb.
  headless: !!process.env.HEADLESS,
  // CI installs Playwright's own Chromium; elsewhere point this at one.
  executablePath: process.env.CHROMIUM_PATH || undefined,
  args: ['--enable-unsafe-webgpu', '--use-webgpu-adapter=swiftshader', '--use-angle=vulkan',
    '--use-vulkan=swiftshader', '--enable-features=Vulkan', '--disable-vulkan-surface'],
});

function difference(a, b) {
  const x = PNG.sync.read(a), y = PNG.sync.read(b);
  let changed = 0;
  for (let i = 0; i < x.data.length; i += 4) {
    if (Math.abs(x.data[i] - y.data[i]) + Math.abs(x.data[i + 1] - y.data[i + 1])
      + Math.abs(x.data[i + 2] - y.data[i + 2]) > 40) changed++;
  }
  return changed / (x.width * x.height);
}

// The vertical conductor uses #4cffdc. Look above the helmet to avoid
// counting suit or HUD pixels. Allow a little colour conversion variance.
function poweredShaft(bytes) {
  const { width, data } = PNG.sync.read(bytes);
  let pixels = 0;
  for (let y = 0; y < 247; y++) {
    for (let x = 474; x <= 486; x++) {
      const i = 4 * (width * y + x);
      if (Math.abs(data[i] - 76) + Math.abs(data[i+1] - 255) +
          Math.abs(data[i+2] - 220) < 40) pixels++;
    }
  }
  return pixels > 12;
}

// Someone is talking while the amber lip of the speech panel is on screen,
// just under the station apron.
function speaking(bytes) {
  const { width, data } = PNG.sync.read(bytes);
  for (let y = 296; y < 308; y++) {
    let lip = 0;
    for (let x = 220; x < 740; x++) {
      const i = 4 * (width * y + x);
      if (Math.abs(data[i] - 246) + Math.abs(data[i+1] - 167) +
          Math.abs(data[i+2] - 80) < 40) lip++;
    }
    if (lip > 480) return true;
  }
  return false;
}

// Hear the station master out, by whichever means this device has.
async function dismiss(page, canvas, next) {
  assert(speaking(await canvas.screenshot()), 'The story should open with Odell');
  for (let press = 0; press < 20; press++) {
    await next();
    await page.waitForTimeout(250);
    if (!speaking(await canvas.screenshot())) return;
  }
  assert.fail('The opening should end once every line has been advanced');
}

try {
  for (const [name, viewport] of [
    ['desktop', { width: 960, height: 540 }],
    ['mobile', { width: 960, height: 540 }],
  ]) {
    const mobile = name === 'mobile';
    const context = await browser.newContext({
      viewport, deviceScaleFactor: 1, hasTouch: mobile, isMobile: mobile,
    });
    const page = await context.newPage();
    await page.route('**/favicon.ico', route => route.fulfill({ status: 204 }));
    const errors = [];
    page.on('pageerror', error => {
      errors.push(String(error));
      page.evaluate(() => { window.__underholdFailed = true; }).catch(() => {});
    });
    page.on('console', message => {
      console.log(name + ': ' + message.type() + ': ' + message.text());
      if (message.type() === 'error') errors.push(message.text());
    });
    await page.goto(url, { waitUntil: 'networkidle' });
    await page.waitForFunction(() =>
      window.__underholdFailed || (!document.querySelector('#sindri-loading') &&
      document.querySelector('#sindri-canvas') &&
      document.querySelector('#sindri-error')?.dataset.visible !== 'true'),
      null, { timeout: 60000 });
    assert.deepEqual(errors, [], name + ': the game must start without errors');
    await page.waitForTimeout(1500);
    const canvas = page.locator('#sindri-canvas');
    await canvas.screenshot({ path: `${out}/${name}-story.png` });
    await dismiss(page, canvas, () => mobile
      ? page.touchscreen.tap(480, 370) : page.keyboard.press('t', { delay: 150 }));
    const start = await canvas.screenshot({ path: `${out}/${name}-start.png` });
    if (mobile) {
      await playMobile(page, canvas, start, out, difference, poweredShaft);
      assert.deepEqual(errors, []);
      await context.close();
      continue;
    }
    assert.equal(await page.locator('#touch-pad').count(), 0, 'Desktop has no pad');
    await checkTouchDesktop(browser, await page.locator("#underhold-input").textContent());
    // In this framing the second row ends at y=383. Any bright seam
    // below it reveals hidden rock, even if it is just one pixel wide.
    const surface = PNG.sync.read(start);
    for (let y = 401; y < 440; y++) {
      for (let x = 4; x < surface.width - 4; x++) {
        const i = (surface.width * y + x) * 4;
        assert(surface.data[i] < 20 && surface.data[i+1] < 20 && surface.data[i+2] < 30,
          `Light leak at ${x},${y}`);
      }
    }
    await canvas.click({ position: { x: 10, y: 10 } });
    async function tap(key) {
      await page.keyboard.down(key);
      await page.waitForTimeout(300);
      await page.keyboard.up(key);
      await page.waitForTimeout(300);
    }
    await tap('j');
    const journal = await canvas.screenshot({ path: `${out}/journal.png` });
    assert(difference(start, journal) > 0.2, 'Journal should open');
    await tap('j');
    await tap('e');
    const shop = await canvas.screenshot({ path: `${out}/workshop.png` });
    assert(difference(journal, shop) > 0.01, 'Workshop should show different entries');
    await tap('e');
    await tap('c');
    await page.keyboard.down('s');
    // Software adapters can take very different amounts of wall time to
    // advance two metres. Keep drilling until a live segment is exposed.
    let mine;
    for (let attempt = 0; attempt < 5; attempt++) {
      await page.waitForTimeout(1500);
      mine = await canvas.screenshot({ path: `${out}/shaft.png` });
      if (poweredShaft(mine)) break;
    }
    await page.keyboard.up('s');
    assert(poweredShaft(mine), 'A live conductor should follow the miner');
    assert(difference(start, mine) > 0.1, 'Descending must change the view');
    assert.deepEqual(errors, []);
    await context.close();
  }
} finally {
  await browser.close();
}
