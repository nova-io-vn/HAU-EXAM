// Usage: node preview.cjs ROLE /path1,/path2
const { setup, BASE } = require('./lib.cjs');
const D = require('./data.cjs');
const OUT = 'C:/Users/QuocBao/AppData/Local/Temp/claude/s/401442855497/scratchpad/demo/shots/';
(async () => {
  const role = process.argv[2];
  const paths = process.argv[3].split(',').map(p => p.replace('{q}', D.questions[0].id).replace('{exam}', D.exams[0].id).replace('{job}', D.jobs[1].jobId).replace('{matrix}', D.matrices[0].id));
  const state = { role, signedIn: true };
  const { browser, page } = await setup({ state, width: 1600, height: 900 });
  for (const p of paths) {
    console.log('--', p);
    await page.goto(BASE + p); await page.waitForTimeout(2500);
    await page.screenshot({ path: OUT + role + p.replace(/\W+/g, '_').slice(0, 40) + '.png' });
  }
  await browser.close();
})();
