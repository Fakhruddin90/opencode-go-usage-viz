// QA driver: OpenCode Go usage viz — Playwright + system Chrome
const { chromium } = require('playwright');
const path = require('path');

const URL = 'file:///D:/hermes-workspace/opencode-go-usage-viz/index.html';
const SHOTS = 'D:/hermes-workspace/opencode-go-usage-viz/qa-shots';
const CHROME = 'C:/Program Files/Google/Chrome/Application/chrome.exe';

const results = [];
function check(name, ok, detail) {
  results.push({ name, ok, detail: detail || '' });
  console.log(`${ok ? 'PASS' : 'FAIL'}  ${name}${detail ? '  — ' + detail : ''}`);
}

(async () => {
  const browser = await chromium.launch({
    executablePath: CHROME,
    headless: true,
    args: ['--allow-file-access-from-files', '--disable-gpu'],
  });
  const page = await browser.newPage({ viewport: { width: 1440, height: 900 } });

  const consoleErrors = [];
  page.on('console', m => { if (m.type() === 'error') consoleErrors.push(m.text()); });
  page.on('pageerror', e => consoleErrors.push('PAGEERROR: ' + e.message));

  await page.goto(URL, { waitUntil: 'load' });
  await page.waitForTimeout(2500); // echarts animations

  // --- boot checks ---
  check('echarts loaded', await page.evaluate(() => typeof echarts === 'object'));
  check('5 chart canvases', (await page.evaluate(() => document.querySelectorAll('canvas').length)) === 5,
    await page.evaluate(() => document.querySelectorAll('canvas').length) + ' canvases');
  check('27 filter chips', (await page.evaluate(() => document.querySelectorAll('#chipRow .chip').length)) === 27);
  check('main title default', (await page.evaluate(() => document.getElementById('mainTitle').textContent)) === 'Estimated Monthly Requests by Model');
  check('scale default LOG', await page.evaluate(() => document.querySelector('#scaleSeg button.active').dataset.scale) === 'log');
  const stats = await page.evaluate(() => [...document.querySelectorAll('#statsGrid .stat-val')].map(e => e.textContent));
  check('stats min/median/max', stats[0] === '490' && stats[2] === '16,300' && stats[5] === '226,600', stats.join(' / '));
  check('compare ratio default 462.4x', (await page.evaluate(() => document.getElementById('cmpRatio').textContent)) === '462.4×',
    await page.evaluate(() => document.getElementById('cmpDesc').textContent));
  check('3 ranking columns', (await page.evaluate(() => document.querySelectorAll('.rank-col').length)) === 3);
  check('ranking #1 monthly = Muse Spark 1.3', (await page.evaluate(() => document.querySelectorAll('.rank-col')[2].querySelector('.rank-item .rank-name').textContent.trim())) === 'Muse Spark 1.3 Contributor');
  check('table 27 rows', (await page.evaluate(() => document.querySelectorAll('#dataTable tbody tr').length)) === 27);
  await page.screenshot({ path: SHOTS + '/01-main-log-monthly.png' });

  // --- period switching ---
  await page.click('#periodSeg button[data-period="weekly"]');
  await page.waitForTimeout(900);
  check('period → weekly title', (await page.evaluate(() => document.getElementById('mainTitle').textContent)) === 'Estimated Weekly Requests by Model');
  const statsW = await page.evaluate(() => [...document.querySelectorAll('#statsGrid .stat-val')].map(e => e.textContent));
  check('weekly stats min/max', statsW[0] === '250' && statsW[5] === '113,300', statsW.join(' / '));
  await page.click('#periodSeg button[data-period="fiveHour"]');
  await page.waitForTimeout(900);
  check('period → 5-hour title', (await page.evaluate(() => document.getElementById('mainTitle').textContent)) === 'Estimated 5-Hour Requests by Model');
  await page.screenshot({ path: SHOTS + '/02-fivehour.png' });

  // --- scale switching (linear) ---
  await page.click('#scaleSeg button[data-scale="linear"]');
  await page.waitForTimeout(900);
  check('scale → linear active', await page.evaluate(() => document.querySelector('#scaleSeg button.active').dataset.scale) === 'linear');
  await page.screenshot({ path: SHOTS + '/03-linear-fivehour.png' });
  await page.click('#scaleSeg button[data-scale="log"]');

  // --- search ---
  await page.fill('#searchInput', 'qwen');
  await page.waitForTimeout(600);
  check('search narrows chips to 5', (await page.evaluate(() => document.querySelectorAll('#chipRow .chip').length)) === 5,
    await page.evaluate(() => [...document.querySelectorAll('#chipRow .chip')].map(c => c.textContent).join(',')));
  check('search hides non-matches (emptyNote hidden)', await page.evaluate(() => document.getElementById('emptyNote').classList.contains('hidden')));
  await page.fill('#searchInput', 'zzznomatch');
  await page.waitForTimeout(600);
  check('empty state shows note', !(await page.evaluate(() => document.getElementById('emptyNote').classList.contains('hidden'))));
  await page.screenshot({ path: SHOTS + '/04-empty-state.png' });
  await page.fill('#searchInput', '');
  await page.waitForTimeout(600);

  // --- chip hide/show ---
  await page.click('#chipRow .chip[data-chip="Grok 4.6"]');
  await page.waitForTimeout(400);
  check('chip toggles off', await page.evaluate(() => document.querySelector('#chipRow .chip[data-chip="Grok 4.6"]').classList.contains('off')));
  check('table still 27 rows (unfiltered)', (await page.evaluate(() => document.querySelectorAll('#dataTable tbody tr').length)) === 27);
  await page.click('#chipRow #chipShowAll');
  await page.waitForTimeout(400);

  // --- highlight via ranking click ---
  await page.click('.rank-col:nth-child(3) .rank-item[data-rank="MiMo-V2.5"]');
  await page.waitForTimeout(400);
  const focusTxt = await page.evaluate(() => document.getElementById('focusChip').textContent);
  check('focus chip shows model', focusTxt.includes('MiMo-V2.5') && focusTxt.includes('150,400'), focusTxt.trim());
  await page.click('#clearFocus');
  await page.waitForTimeout(300);
  check('focus clears', await page.evaluate(() => document.getElementById('focusChip').classList.contains('hidden')));

  // --- compare component ---
  await page.selectOption('#cmpA', 'MiMo-V2.5');
  await page.selectOption('#cmpB', 'Kimi K3');
  await page.click('#cmpPeriodSeg button[data-period="fiveHour"]');
  await page.waitForTimeout(600);
  const ratio1 = await page.evaluate(() => document.getElementById('cmpRatio').textContent);
  const desc1 = await page.evaluate(() => document.getElementById('cmpDesc').textContent);
  check('compare MiMo vs KimiK3 (5h period) ratio', ratio1 === '273.6×', ratio1 + ' — ' + desc1);
  await page.click('#cmpPeriodSeg button[data-period="monthly"]');
  await page.waitForTimeout(600);
  const ratio2 = await page.evaluate(() => document.getElementById('cmpRatio').textContent);
  check('compare monthly ratio 306.9x', ratio2 === '306.9×', ratio2 + ' — ' + await page.evaluate(() => document.getElementById('cmpDesc').textContent));
  const barW = await page.evaluate(() => document.querySelectorAll('.cmp-fill')[0].style.width);
  check('proportional bar width 100%', barW === '100%', barW);
  await page.selectOption('#cmpA', 'DeepSeek V4 Flash');
  await page.selectOption('#cmpB', 'Kimi K3');
  await page.click('#cmpPeriodSeg button[data-period="fiveHour"]');
  await page.waitForTimeout(600);
  check('compare 5h ratio 118.2x', (await page.evaluate(() => document.getElementById('cmpRatio').textContent)) === '118.2×');
  await page.screenshot({ path: SHOTS + '/05-compare.png' });

  // --- compare sort select ---
  await page.selectOption('#compareSort', 'name');
  await page.waitForTimeout(700);
  check('compare chart sorts by name (no error)', consoleErrors.length === 0);
  await page.selectOption('#compareSort', 'monthly');
  await page.waitForTimeout(700);

  // --- table view + sorting ---
  await page.click('#viewSeg button[data-view="table"]');
  await page.waitForTimeout(400);
  check('table view visible', await page.evaluate(() => !document.getElementById('tableView').classList.contains('hidden')));
  check('graph view hidden', await page.evaluate(() => document.getElementById('vizView').classList.contains('hidden')));
  await page.click('#dataTable thead th[data-key="name"]');
  await page.waitForTimeout(300);
  const firstRow = await page.evaluate(() => document.querySelector('#dataTable tbody tr td').textContent);
  check('table sorted by name asc', firstRow === 'DeepSeek V4 Flash', firstRow);
  await page.click('#dataTable thead th[data-key="fiveHour"]');
  await page.waitForTimeout(300);
  const firstRow2 = await page.evaluate(() => document.querySelector('#dataTable tbody tr td').textContent);
  check('table sorted by 5h desc', firstRow2 === 'Muse Spark 1.3 Contributor', firstRow2);
  await page.screenshot({ path: SHOTS + '/06-table.png' });
  await page.click('#viewSeg button[data-view="graph"]');
  await page.waitForTimeout(400);

  // --- reset ---
  await page.click('#resetBtn');
  await page.waitForTimeout(600);
  check('reset restores monthly title', (await page.evaluate(() => document.getElementById('mainTitle').textContent)) === 'Estimated Monthly Requests by Model');
  check('reset restores LOG', await page.evaluate(() => document.querySelector('#scaleSeg button.active').dataset.scale) === 'log');
  check('reset clears search + chips', (await page.evaluate(() => document.querySelectorAll('#chipRow .chip').length)) === 27);
  check('reset restores compare defaults', (await page.evaluate(() => document.getElementById('cmpRatio').textContent)) === '462.4×');

  // --- full page + mobile ---
  await page.setViewportSize({ width: 1280, height: 900 });
  await page.waitForTimeout(600);
  await page.screenshot({ path: SHOTS + '/07-fullpage.png', fullPage: true });
  await page.setViewportSize({ width: 390, height: 844 });
  await page.waitForTimeout(800);
  await page.screenshot({ path: SHOTS + '/08-mobile.png', fullPage: true });
  await page.setViewportSize({ width: 1440, height: 900 });

  check('no console errors at any point', consoleErrors.length === 0, consoleErrors.join(' | ').slice(0, 300));

  const fails = results.filter(r => !r.ok);
  console.log(`\n==== ${results.length - fails.length}/${results.length} checks passed ====`);
  await browser.close();
  process.exit(fails.length ? 1 : 0);
})().catch(e => { console.error('QA CRASH:', e); process.exit(2); });
