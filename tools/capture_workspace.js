// Capture Stage 33 workspace screenshots from a running Flet web preview.
//
//   node tools/capture_workspace.js <url> <out.png> [width] [height] [scale] [waitMs]
//
// Uses the pre-installed Playwright Chromium with software GL (CanvasKit).
// `scale` is the device pixel ratio: 1, 1.25, 1.5 or 2 emulate 100–200 %
// Windows display scaling for the high-DPI checks.
//
// A page that still shows the loading screen after `waitMs` is waited for, up
// to a minute. What was not as usual is printed: how late the page was drawn,
// and that a second browser had to be started.
const fs = require('fs');
const { chromium } = require('playwright');

const LATEST = 60000;
const pause = (ms) => new Promise((done) => setTimeout(done, ms));

// Less than nine tenths of the picture are one colour, as check_image in
// workspace_screenshot_suite.py asks for.
async function isDrawn(browser, picture) {
  const page = await browser.newPage();
  try {
    return await page.evaluate(async (data) => {
      const image = new Image();
      image.src = `data:image/png;base64,${data}`;
      await image.decode();
      const canvas = document.createElement('canvas');
      canvas.width = Math.ceil(image.width / 4);
      canvas.height = Math.ceil(image.height / 4);
      const context = canvas.getContext('2d');
      context.drawImage(image, 0, 0, canvas.width, canvas.height);
      const { data: pixels } = context.getImageData(0, 0, canvas.width, canvas.height);
      const counts = new Map();
      for (let i = 0; i < pixels.length; i += 4) {
        const colour = (pixels[i] << 16) | (pixels[i + 1] << 8) | pixels[i + 2];
        counts.set(colour, (counts.get(colour) || 0) + 1);
      }
      return Math.max(...counts.values()) <= 0.9 * (pixels.length / 4);
    }, picture.toString('base64'));
  } finally {
    await page.close();
  }
}

async function capture(url, out, width, height, scale, wait) {
  const browser = await chromium.launch({
    args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader'],
  });
  try {
    const page = await browser.newPage({
      viewport: { width: Number(width), height: Number(height) },
      deviceScaleFactor: Number(scale),
    });
    await page.goto(url, { waitUntil: 'networkidle', timeout: 180000 });
    await page.waitForTimeout(Number(wait));
    // One frame of the larger pages (Analyze) can take longer than
    // Playwright's default 30 s with software rendering on a busy runner.
    const shot = () => page.screenshot({ timeout: 120000 });
    const began = Date.now();
    let picture = await shot();
    let drawn = await isDrawn(browser, picture);
    const late = !drawn;
    while (!drawn && Date.now() - began < LATEST) {
      await pause(1000);
      picture = await shot();
      drawn = await isDrawn(browser, picture);
    }
    const seconds = Math.round((Number(wait) + Date.now() - began) / 1000);
    if (late && drawn) {
      await page.waitForTimeout(Number(wait));      // what a page loads after its first picture
      picture = await shot();
    }
    fs.writeFileSync(out, picture);
    return { drawn, note: late ? `${drawn ? 'drawn only' : 'nothing drawn'} after ${seconds} s` : '' };
  } finally {
    await browser.close().catch(() => {});
  }
}

(async () => {
  const [url, out, width = '1440', height = '900', scale = '1', wait = '9000'] =
    process.argv.slice(2);
  const once = () => capture(url, out, width, height, scale, wait);
  let result;
  try {
    result = await once();
  } catch (error) {
    // The software renderer occasionally crashes the browser tab on large
    // high-DPI canvases ("Page crashed") or delivers no frame in time on a
    // busy CI runner, and the last frame can be that of the loading screen.
    // None of them is a picture of the app, so it is tried once more in a
    // fresh browser, and said; a second failure, and any other error, fails.
    // workspace_screenshot_suite.py checks the picture, and whether the
    // program had finished its page for the first browser as well.
    if (!/Page crashed|Target crashed|screenshot: Timeout/i.test(String(error))) throw error;
    result = { drawn: false, note: error.message.split('\n')[0] };
  }
  const notes = [result.note];
  if (!result.drawn) {
    result = await once();
    notes.push('a second browser', result.note || 'drawn');
  }
  if (notes.some(Boolean)) console.log(notes.filter(Boolean).join('; '));
})().catch((error) => {
  console.error(error);
  process.exit(1);
});
