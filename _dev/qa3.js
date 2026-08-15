// Element screenshots of each chart for pixel probing
const { chromium } = require('playwright-core');
const URL = 'file:///D:/hermes-workspace/opencode-go-usage-viz/index.html';
const SHOTS = 'D:/hermes-workspace/opencode-go-usage-viz/qa-shots';
const CHROME = 'C:/Program Files/Google/Chrome/Application/chrome.exe';

(async () => {
  const browser = await chromium.launch({ executablePath: CHROME, headless: true, args: ['--allow-file-access-from-files', '--disable-gpu'] });
  const page = await browser.newPage({ viewport: { width: 1440, height: 900 } });
  await page.goto(URL, { waitUntil: 'load' });
  await page.waitForTimeout(2500);
  for (const id of ['mainChart', 'relativeChart', 'familyChart', 'compareChart', 'distChart']) {
    await page.locator('#' + id).screenshot({ path: `${SHOTS}/el-${id}.png` });
    console.log('shot', id);
  }
  // also linear mode main chart
  await page.click('#scaleSeg button[data-scale="linear"]');
  await page.waitForTimeout(900);
  await page.locator('#mainChart').screenshot({ path: `${SHOTS}/el-main-linear.png` });
  console.log('shot main-linear');
  await browser.close();
})().catch(e => { console.error('CRASH', e); process.exit(2); });
