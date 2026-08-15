// Shape analysis: find every painted bar rectangle + verify category order
const { chromium } = require('playwright-core');
const URL = 'file:///D:/hermes-workspace/opencode-go-usage-viz/index.html';
const CHROME = 'C:/Program Files/Google/Chrome/Application/chrome.exe';

(async () => {
  const browser = await chromium.launch({ executablePath: CHROME, headless: true, args: ['--allow-file-access-from-files', '--disable-gpu'] });
  const page = await browser.newPage({ viewport: { width: 1440, height: 900 } });
  await page.goto(URL, { waitUntil: 'load' });
  await page.waitForTimeout(3000);

  const info = await page.evaluate(() => {
    const c = echarts.getInstanceByDom(document.getElementById('mainChart'));
    const opt = c.getOption();
    const cats = opt.yAxis[0].data;
    const canvas = document.getElementById('mainChart').querySelector('canvas');
    const ctx = canvas.getContext('2d');
    const W = canvas.width, H = canvas.height;
    const img = ctx.getImageData(0, 0, W, H).data;
    const saturated = (x, y) => {
      const i = (y * W + x) * 4;
      const r = img[i], g = img[i + 1], b = img[i + 2];
      if (r > 245 && g > 245 && b > 245) return false;
      if (Math.abs(r - g) < 10 && Math.abs(g - b) < 10) return false;
      return Math.max(r, g, b) > 60;
    };
    // collect per-row (y) pixel spans of saturated color
    const spans = [];
    for (let y = 0; y < H; y += 1) {
      let run = null;
      for (let x = 140; x < W; x += 1) {
        if (saturated(x, y)) {
          if (run === null) run = [x, x];
          else run[1] = x;
        } else if (run) {
          if (run[1] - run[0] > 8) spans.push([y, run[0], run[1]]);
          run = null;
        }
      }
      if (run && run[1] - run[0] > 8) spans.push([y, run[0], run[1]]);
    }
    // merge consecutive y rows with overlapping x into rects
    const rects = [];
    for (const [y, x0, x1] of spans) {
      const last = rects[rects.length - 1];
      if (last && y - last.y1 <= 2 && x0 < last.x1 && x1 > last.x0) {
        last.y1 = y; last.x0 = Math.min(last.x0, x0); last.x1 = Math.max(last.x1, x1);
      } else {
        rects.push({ y0: y, y1: y, x0, x1 });
      }
    }
    return {
      catCount: cats.length,
      catFirst: cats[0], catLast: cats[cats.length - 1],
      seriesNames: opt.series.map(s => s.name),
      rects: rects.map(r => `y=${r.y0}-${r.y1} x=${r.x0}-${r.x1} (w=${r.x1 - r.x0})`)
    };
  });
  console.log('categories:', info.catCount, '| first:', info.catFirst, '| last:', info.catLast);
  console.log('series names:', info.seriesNames.join(', '));
  console.log('painted rects:');
  info.rects.forEach(r => console.log('  ' + r));
  await browser.close();
})().catch(e => { console.error('CRASH', e); process.exit(2); });
