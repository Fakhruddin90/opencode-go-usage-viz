// Ground truth from the live ECharts instance + canvas pixel check
const { chromium } = require('playwright-core');
const URL = 'file:///D:/hermes-workspace/opencode-go-usage-viz/index.html';
const CHROME = 'C:/Program Files/Google/Chrome/Application/chrome.exe';

(async () => {
  const browser = await chromium.launch({ executablePath: CHROME, headless: true, args: ['--allow-file-access-from-files', '--disable-gpu'] });
  const page = await browser.newPage({ viewport: { width: 1440, height: 900 } });
  await page.goto(URL, { waitUntil: 'load' });
  await page.waitForTimeout(2500);

  const info = await page.evaluate(() => {
    const c = echarts.getInstanceByDom(document.getElementById('mainChart'));
    const opt = c.getOption();
    const model = c.getModel();
    const series = model.getSeries();
    const xType = opt.xAxis[0].type;
    const xMax = opt.xAxis[0].max;
    const yCatCount = opt.yAxis[0].data.length;
    const canvas = document.getElementById('mainChart').querySelector('canvas');
    const ctx = canvas.getContext('2d');
    const W = canvas.width, H = canvas.height;
    const sat = (x, y) => {
      if (!Number.isFinite(x) || !Number.isFinite(y)) return null;
      x = Math.round(x); y = Math.round(y);
      if (x < 0 || y < 0 || x >= W || y >= H) return null;
      const d = ctx.getImageData(x, y, 1, 1).data;
      const r = d[0], g = d[1], b = d[2];
      if (r > 245 && g > 245 && b > 245) return false;
      if (Math.abs(r - g) < 10 && Math.abs(g - b) < 10) return false;
      return max(r, g, b) > 60;
    };
    const max = Math.max;
    const out = { xType, xMax, yCatCount, rows: [] };
    series.forEach((s, i) => {
      const val = s.getData().get('value', 0);
      const xPx = c.convertToPixel({ xAxisIndex: 0 }, val);
      const yPx = c.convertToPixel({ yAxisIndex: 0 }, s.name);
      out.rows.push({
        name: s.name, val,
        xPx: Math.round(xPx), yPx: Math.round(yPx),
        startColored: sat(Math.round(xPx) - 40, Math.round(yPx)),
        endColored: sat(Math.round(xPx) - 2, Math.round(yPx)),
        pastEnd: sat(Math.round(xPx) + 4, Math.round(yPx))
      });
    });
    return out;
  });
  console.log('xAxis:', info.xType, 'max:', info.xMax, '| y categories:', info.yCatCount, '| series:', info.rows.length);
  info.rows.forEach(r => console.log(
    `${String(r.name).padEnd(18)} val=${String(r.val).padEnd(7)} xPx=${String(r.xPx).padEnd(4)} yPx=${String(r.yPx).padEnd(4)} startColored=${r.startColored} endColored=${r.endColored} pastEnd=${r.pastEnd}`
  ));
  await browser.close();
})().catch(e => { console.error('CRASH', e); process.exit(2); });
