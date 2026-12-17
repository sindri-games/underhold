import assert from 'node:assert/strict';

export async function playMobile(page, canvas, start, out, difference, poweredShaft) {
  const pad = page.locator('#touch-pad');
  await pad.waitFor();
  const control = code => pad.locator(`[data-code="${code}"]`);
  const touch = await page.context().newCDPSession(page);
  const send = (type, touchPoints) => touch.send('Input.dispatchTouchEvent', { type, touchPoints });
  async function point(code, id) {
    const { x, y, width, height } = await control(code).boundingBox();
    assert(width >= 44 && height >= 44, code + ' should fit a thumb');
    return { id, x: x + width / 2, y: y + height / 2 };
  }
  const capture = async name => {
    await page.waitForTimeout(700);
    return page.screenshot({ path: `${out}/mobile-${name}.png` });
  };
  await capture('pad');
  await control('KeyE').tap();
  const shop = await capture('workshop');
  assert(difference(start, shop) > 0.18, 'Tap should open equipment');
  // The first item costs more than a fresh survey holds.
  await page.touchscreen.tap(480, 189);
  const refusal = await capture('price');
  assert(difference(shop, refusal) > 0.001, 'Tap a row to attempt purchase');
  await page.touchscreen.tap(480,410);
  await page.waitForTimeout(500);
  await control('KeyC').tap();
  await page.waitForTimeout(400);
  await send('touchStart', [await point('KeyS', 1)]);
  let shaft;
  for (let attempt = 0; attempt < 5; attempt++) {
    await page.waitForTimeout(1400);
    shaft = await canvas.screenshot();
    if (poweredShaft(shaft)) break;
  }
  await send('touchEnd', []);
  assert(poweredShaft(shaft), 'Dig and Cable should work together');
  await capture('shaft');
  const right = await point('KeyD', 1);
  const drill = await point('KeyF', 2);
  await send('touchStart', [right, drill]);
  assert.equal(await pad.locator('.down').count(), 2, 'Steer while drilling');
  await send('touchCancel', []);
  assert.equal(await pad.locator('.down').count(), 0, 'No stuck fingers');
  await canvas.evaluate(el => {
    el.dataset.rescues = '0';
    el.addEventListener('keydown', event => {
      if (event.code === 'KeyR') el.dataset.rescues++;
    });
  });
  const rescue = await point('KeyR', 3);
  await send('touchStart', [rescue]);
  await send('touchMove', [{...rescue, y: rescue.y + 100}]);
  await send('touchEnd', []);
  assert.equal(await pad.locator('.down').count(), 0);
  assert.equal(await canvas.getAttribute('data-rescues'), '0', 'Sliding away cancels SOS');
  await send('touchStart', [rescue]);
  await page.waitForTimeout(1000);
  await send('touchEnd', []);
  assert.equal(await canvas.getAttribute('data-rescues'), '1', 'Long press confirms SOS once');
  await page.setViewportSize({ width: 390, height: 844 });
  await pad.locator('aside').waitFor();
  await capture('rotate');
}

// Same input capabilities and a narrower viewport than the phone, but a
// desktop browser. Exercise the shipped gate without starting another GPU.
export async function checkTouchDesktop(browser, source) {
  const page = await browser.newPage({
    viewport: {width: 520, height: 320}, hasTouch: true, isMobile: false,
  });
  try {
    await page.setContent('<canvas id="sindri-canvas"></canvas>');
    await page.addScriptTag({content: source});
    await page.evaluate(() => window.dispatchEvent(new Event('sindri:ready')));
    assert.equal(await page.locator('#touch-pad').count(), 0,
      'Narrow touchscreen laptops should retain desktop controls');
  } finally {
    await page.close();
  }
}
