// Shared Playwright setup: mocked API (stateful), demo illustration images, onboarding suppressed.
const fs = require('fs');
const path = require('path');
const { chromium } = require('D:/Exam/hau-exam/node_modules/@playwright/test');
const D = require('./data.cjs');
const { makeRouter, createState } = require('./router2.cjs');

const BASE = 'http://127.0.0.1:4173';
const ASSETS = path.join(__dirname, 'assets');

async function launch({ width = 1440, height = 860, scale = 1.5, mobile = false, initScripts = [], origin = BASE } = {}) {
  const state = createState();
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: { width, height }, deviceScaleFactor: scale, isMobile: mobile, hasTouch: mobile, locale: 'vi-VN', timezoneId: 'Asia/Ho_Chi_Minh' });
  await ctx.addInitScript((uids) => {
    window.__HAU_DISABLE_ONBOARDING__ = true;
    try {
      localStorage.setItem('hau-exam.cookie-preferences-v1', 'essential');
      for (const id of uids) localStorage.setItem('hau-qm:whats-new:' + id, '2026.09.27');
      if (!localStorage.getItem('hau-exam-theme')) localStorage.setItem('hau-exam-theme', 'light');
    } catch { /* storage unavailable */ }
  }, [D.ids.user, D.ids.subjectAdmin, D.ids.sysAdmin, 'anonymous']);
  for (const s of initScripts) await ctx.addInitScript(s);
  const route = makeRouter(state);
  await ctx.route('**/api/v1/**', (r) => {
    const req = r.request(); const url = new URL(req.url());
    const h = { 'Access-Control-Allow-Origin': origin, 'Access-Control-Allow-Credentials': 'true', 'Access-Control-Allow-Headers': '*', 'Access-Control-Allow-Methods': '*', 'Content-Type': 'application/json' };
    if (req.method() === 'OPTIONS') return r.fulfill({ status: 204, headers: h });
    let body = null; try { body = req.postDataJSON(); } catch { /* not JSON */ }
    const res = route(req.method(), url.pathname, url, body);
    if (res && res.__pdf) return r.fulfill({ status: 200, headers: { ...h, 'Content-Type': 'application/pdf' }, body: fs.readFileSync(path.join(ASSETS, 'sample.pdf')) });
    const status = res && res.__status ? res.__status : 200; if (res && res.__status) delete res.__status;
    return r.fulfill({ status, headers: h, body: JSON.stringify(res) });
  });
  await ctx.route('https://res.cloudinary.com/**', (r) => {
    const name = new URL(r.request().url()).pathname.split('/').pop();
    const file = path.join(ASSETS, name);
    return fs.existsSync(file) ? r.fulfill({ status: 200, contentType: 'image/png', body: fs.readFileSync(file) }) : r.fulfill({ status: 404 });
  });
  await ctx.route('**/ws/**', (r) => r.abort());
  if (ctx.routeWebSocket) await ctx.routeWebSocket(/\/ws(\/|\?|$)/, (ws) => ws.close()).catch(() => {});
  const page = await ctx.newPage();
  page.on('pageerror', (e) => console.log('PAGEERROR', e.message));
  return { browser, ctx, page, state };
}

module.exports = { launch, BASE, D };
