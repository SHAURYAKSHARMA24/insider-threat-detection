const { chromium } = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const path = require('path');
(async () => {
  const browser = await chromium.launch({headless:true, ...(process.env.BROWSER_EXECUTABLE ? {executablePath:process.env.BROWSER_EXECUTABLE} : {})});
  try {
    const page = await browser.newPage({viewport:{width:1360,height:900},deviceScaleFactor:1});
    for (const [route,file] of [['api','06_api_anomalies_high.png'],['evaluation','07_evaluation_terminal.png'],['pytest','08_pytest_pass.png']]) {
      await page.goto(`http://127.0.0.1:${process.argv[2]}/__evidence/${route}`);
      await page.screenshot({path:path.join(process.argv[3],file),fullPage:true});
    }
    await page.goto(`http://127.0.0.1:${process.argv[2]}/`);
    await page.waitForFunction(() => document.body.innerText.includes('299 anomalies'));
    await page.screenshot({path:path.join(process.argv[3],'09_current_dashboard.png'),fullPage:true});
  } finally {await browser.close();}
})().catch(e=>{console.error(e.message);process.exit(1)});
