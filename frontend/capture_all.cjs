const puppeteer = require('puppeteer');
const path = require('path');
const fs = require('fs');

async function capture() {
  const screenshotsDir = path.resolve(__dirname, '../docs/screenshots');
  if (!fs.existsSync(screenshotsDir)) {
    fs.mkdirSync(screenshotsDir, { recursive: true });
  }

  const browser = await puppeteer.launch({
    headless: 'new',
    args: ['--no-sandbox', '--disable-setuid-sandbox']
  });

  const page = await browser.newPage();
  await page.setViewport({ width: 1400, height: 900 });

  // 1. Dashboard
  console.log('Navigating to Dashboard...');
  await page.goto('http://127.0.0.1:5173/', { waitUntil: 'networkidle2' });
  await page.waitForTimeout ? page.waitForTimeout(1500) : new Promise(r => setTimeout(r, 1500));
  await page.screenshot({ path: path.join(screenshotsDir, 'dashboard.png'), fullPage: false });
  console.log('Captured dashboard.png');

  // 2. Incident Detail
  console.log('Opening first incident detail...');
  // Click first incident in table
  const incidentRow = await page.$('table tbody tr');
  if (incidentRow) {
    await incidentRow.click();
    await new Promise(r => setTimeout(r, 1500));
    await page.screenshot({ path: path.join(screenshotsDir, 'incident_detail.png'), fullPage: false });
    console.log('Captured incident_detail.png');
  }

  // 3. Tool Logs
  console.log('Navigating to Tool Logs...');
  const toolLogsBtn = await page.evaluateHandle(() => {
    const buttons = Array.from(document.querySelectorAll('aside nav button'));
    return buttons.find(b => b.textContent.includes('Tool Logs'));
  });
  if (toolLogsBtn) {
    await toolLogsBtn.click();
    await new Promise(r => setTimeout(r, 1500));
    // Click first row to expand input/output details
    const logRow = await page.$('table tbody tr');
    if (logRow) {
      await logRow.click();
      await new Promise(r => setTimeout(r, 800));
    }
    await page.screenshot({ path: path.join(screenshotsDir, 'tool_logs.png'), fullPage: false });
    console.log('Captured tool_logs.png');
  }

  // 4. Reports Catalog
  console.log('Navigating to Reports...');
  const reportsBtn = await page.evaluateHandle(() => {
    const buttons = Array.from(document.querySelectorAll('aside nav button'));
    return buttons.find(b => b.textContent.includes('Reports'));
  });
  if (reportsBtn) {
    await reportsBtn.click();
    await new Promise(r => setTimeout(r, 1200));
    await page.screenshot({ path: path.join(screenshotsDir, 'reports.png'), fullPage: false });
    console.log('Captured reports.png');
  }

  await browser.close();
  console.log('All screenshots captured successfully!');
}

capture().catch(err => {
  console.error('Capture failed:', err);
  process.exit(1);
});
