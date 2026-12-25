const { chromium } = require('D:/Exam/hau-exam/node_modules/@playwright/test');
const { makeRouter } = require('./router.cjs');
const BASE = 'http://127.0.0.1:4173';

async function setup({ video, width = 1920, height = 1080, state }) {
  const browser = await chromium.launch();
  const ctx = await browser.newContext({
    viewport: { width, height }, deviceScaleFactor: 1, locale: 'vi-VN', timezoneId: 'Asia/Ho_Chi_Minh',
    ...(video ? { recordVideo: { dir: video, size: { width, height } } } : {}),
  });
  await ctx.addInitScript((uids) => {
    window.__HAU_DISABLE_ONBOARDING__ = true;
    try {
      localStorage.setItem('hau-exam.cookie-preferences-v1', 'essential');
      for (const id of uids) localStorage.setItem('hau-qm:whats-new:' + id, '2026.09.27');
    } catch { /* ignore */ }
  }, ['00000000-0000-4000-8000-000000000001', '00000000-0000-4000-8000-000000000002', '00000000-0000-4000-8000-000000000003', 'anonymous']);
  const route = makeRouter(state);
  await ctx.route('**/api/v1/**', (r) => {
    const req = r.request(); const url = new URL(req.url());
    const h = { 'Access-Control-Allow-Origin': BASE, 'Access-Control-Allow-Credentials': 'true', 'Access-Control-Allow-Headers': '*', 'Access-Control-Allow-Methods': '*', 'Content-Type': 'application/json' };
    if (req.method() === 'OPTIONS') return r.fulfill({ status: 204, headers: h });
    let body = null; try { body = req.postDataJSON(); } catch { /* none */ }
    const res = route(req.method(), url.pathname, url, body);
    const status = res && res.__status ? res.__status : 200;
    if (res && res.__status) delete res.__status;
    return r.fulfill({ status, headers: h, body: JSON.stringify(res) });
  });
  await ctx.route('**/ws/**', (r) => r.abort());
  await ctx.route('**/_vercel/**', (r) => r.fulfill({ status: 204 }));
  const page = await ctx.newPage();
  page.on('pageerror', (e) => console.log('PAGEERROR', e.message));
  page.on('console', (m) => { if (m.type() === 'error' && !/WebSocket|ERR_FAILED|Failed to load resource/.test(m.text())) console.log('CONSOLE', m.text().slice(0, 300)); });
  return { browser, ctx, page };
}
module.exports = { setup, BASE };
