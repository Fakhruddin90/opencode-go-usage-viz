// Dump per-series layout (x,y) + painted pixel at that location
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
    const series = c.getModel().getSeries();
    const canvas = document.getElementById('mainChart').querySelector('canvas');
    const ctx = canvas.getContext('2d');
    const W = canvas.width, H = canvas.height;
    const px = (x, y) => {
      x = Math.round(x); y = Math.round(y);
      if (x < 0 || y < 0 || x >= W || y >= H) return null;
      const d = ctx.getImageData(x, y, 1, 1).data;
      return `${d[0]},${d[1]},${d[2]}`;
    };
    const out = [];
    series.forEach((s, i) => {
      const d = s.getData();
      const x = d.getLayout('x', 0);
      const y = d.getLayout('y', 0);
      const val = d.getValues(0)[0];
      const yPx = c.convertToPixel({ yAxisIndex: 0 }, s.name);
      const xPx = c.convertToPixel({ xAxisIndex: 0 }, val);
      out.push({
        i, name: s.name, val,
        layoutX: Math.round(x), layoutY: Math.round(y),
        convertX: Math.round(xPx), convertY: Math.round(yPx),
        pixelAtLayout: px(x, y),
        pixelAtConvert: px(xPx, yPx)
      });
    });
    return out;
  });
  info.forEach(r => console.log(
    `${String(r.i).padStart(2)} ${r.name.padEnd(18)} val=${String(r.val).padEnd(7)} ` +
    `layout=(${String(r.layoutX).padStart(4)},${String(r.layoutY).padStart(4)}) convert=(${String(r.convertX).padStart(4)},${String(r.convertY).padStart(4)}) ` +
    `paint@layout=${r.pixelAtLayout} paint@convert=${r.pixelAtConvert}`
  ));
  await browser.close();
})().catch(e => { console.error('CRASH', e); process.exit(2); });
