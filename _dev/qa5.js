// Raw truth: dump option data, stored dims, and pixel colors along rows 0..6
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
      const d = ctx.getImageData(Math.round(x), Math.round(y), 1, 1).data;
      return [d[0], d[1], d[2]];
    };
    const rows = [];
    for (let i = 0; i < 7; i++) {
      const s = series[i];
      const yPx = c.convertToPixel({ yAxisIndex: 0 }, s.name);
      const optData = c.getOption().series[i].data[0];
      const dims = s.getData().getValues(0);
      // sample colors along the row
      const samples = [];
      for (let x = 160; x <= 1000; x += 40) {
        const p = px(x, yPx);
        if (p[0] + p[1] + p[2] > 90) samples.push(`${x}:rgb(${p.join(',')})`);
      }
      rows.push({
        name: s.name, optData: JSON.stringify(optData), dims: JSON.stringify(dims),
        yPx: Math.round(yPx), samples: samples.slice(0, 24)
      });
    }
    return rows;
  });
  info.forEach(r => {
    console.log(`${r.name.padEnd(18)} opt=${r.optData.padEnd(34)} dims=${r.dims.padEnd(18)} y=${r.yPx}`);
    console.log(`    ${r.samples.join('  ')}`);
  });
  await browser.close();
})().catch(e => { console.error('CRASH', e); process.exit(2); });
