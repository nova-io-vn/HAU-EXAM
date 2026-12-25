// Records the HAU EXAM demo as high-quality JPEG frames via CDP screencast.
const fs = require('fs');
const path = require('path');
const { chromium } = require('D:/Exam/hau-exam/node_modules/@playwright/test');
const { makeRouter } = require('./router.cjs');
const D = require('./data.cjs');
const BASE = 'http://127.0.0.1:4173';
const DIR = __dirname;
const FRAMES = path.join(DIR, 'frames');
fs.mkdirSync(FRAMES, { recursive: true });
for (const f of fs.readdirSync(FRAMES)) fs.unlinkSync(path.join(FRAMES, f));
const FX = fs.readFileSync(path.join(DIR, 'fx.js'), 'utf8');
const DUR = JSON.parse(fs.readFileSync(path.join(DIR, 'vo', 'durations.json'), 'utf8'));
const only = process.env.ONLY ? process.env.ONLY.split(',') : null;

(async () => {
  const state = { role: 'USER', signedIn: false };
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: { width: 1600, height: 900 }, deviceScaleFactor: 1.2, locale: 'vi-VN', timezoneId: 'Asia/Ho_Chi_Minh' });
  await ctx.addInitScript((uids) => {
    window.__HAU_DISABLE_ONBOARDING__ = true;
    try { localStorage.setItem('hau-exam.cookie-preferences-v1', 'essential'); for (const id of uids) localStorage.setItem('hau-qm:whats-new:' + id, '2026.09.27'); localStorage.setItem('hau-exam-theme', 'light'); } catch { /* */ }
  }, [D.ids.user, D.ids.subjectAdmin, D.ids.sysAdmin, 'anonymous']);
  await ctx.addInitScript(FX);
  const route = makeRouter(state);
  await ctx.route('**/api/v1/**', (r) => {
    const req = r.request(); const url = new URL(req.url());
    const h = { 'Access-Control-Allow-Origin': BASE, 'Access-Control-Allow-Credentials': 'true', 'Access-Control-Allow-Headers': '*', 'Access-Control-Allow-Methods': '*', 'Content-Type': 'application/json' };
    if (req.method() === 'OPTIONS') return r.fulfill({ status: 204, headers: h });
    let body = null; try { body = req.postDataJSON(); } catch { /* */ }
    const res = route(req.method(), url.pathname, url, body); const status = res && res.__status ? res.__status : 200; if (res && res.__status) delete res.__status;
    return r.fulfill({ status, headers: h, body: JSON.stringify(res) });
  });
  await ctx.route('**/ws/**', (r) => r.abort());
  const page = await ctx.newPage();
  page.on('pageerror', (e) => console.log('PAGEERROR', e.message));

  // ---- screencast capture
  const cdp = await ctx.newCDPSession(page);
  const frames = []; let n = 0; let recording = true;
  cdp.on('Page.screencastFrame', async (f) => {
    try { await cdp.send('Page.screencastFrameAck', { sessionId: f.sessionId }); } catch { /* */ }
    if (!recording) return;
    const file = String(n++).padStart(6, '0') + '.jpg';
    fs.writeFileSync(path.join(FRAMES, file), Buffer.from(f.data, 'base64'));
    frames.push({ file, t: f.metadata.timestamp, wall: Date.now() / 1000 });
  });

  // ---- helpers
  const wait = (ms) => page.waitForTimeout(ms);
  const fx = (fn, ...args) => page.evaluate(([f, a]) => window.__fx && window.__fx[f](...a), [fn, args]).catch(() => {});
  let mx = 800, my = 450;
  async function moveTo(x, y, steps = 28) { await page.mouse.move(x, y, { steps }); mx = x; my = y; }
  async function box(target) { const loc = typeof target === 'string' ? page.locator(target).first() : target; await loc.waitFor({ state: 'visible', timeout: 6000 }); await loc.scrollIntoViewIfNeeded().catch(() => {}); return loc.boundingBox(); }
  async function hover(target) { const b = await box(target); await moveTo(b.x + b.width / 2, b.y + b.height / 2); return b; }
  async function click(target, pause = 350) { await hover(target); await wait(pause); await page.mouse.down(); await wait(70); await page.mouse.up(); }
  async function type(target, text, delay = 55) { await click(target, 200); await wait(350); await page.keyboard.type(text, { delay }); }
  async function zoom(target, scale = 1.6, hold = 2600) {
    const b = await box(target); await fx('zoom', b, scale); await wait(hold); await fx('zoom', null); await wait(1100);
  }
  async function ring(target, hold = 2000) { const b = await box(target); await fx('ring', b); await wait(hold); await fx('ring', null); await wait(300); }
  // ---- voice-over pacing: each line starts after the previous one ends; scene changes wait for it
  let speechEnd = 0; const marks = [];
  async function hold() { const ms = speechEnd - Date.now(); if (ms > 0) await wait(ms); }
  async function say(key) { if (!key) return; if (!DUR[key]) throw new Error('no voice ' + key); await hold(); marks.push({ key, wall: Date.now() / 1000 }); speechEnd = Date.now() + DUR[key] * 1000 + 450; }
  const cap = async (k, t, s, key) => { await say(key); await fx('caption', k, t, s); };
  async function go(p, settle = 1400) { await hold(); await fx('caption', null); await fx('zoom', null); await page.evaluate((to) => { window.scrollTo(0, 0); history.pushState({}, '', to); dispatchEvent(new PopStateEvent('popstate', { state: {} })); }, p); await page.waitForLoadState('networkidle').catch(() => {}); await wait(settle); }
  async function hardGo(p, settle = 1500) { await hold(); recording = false; await page.goto(BASE + p, { waitUntil: 'domcontentloaded' }); await page.waitForLoadState('networkidle').catch(() => {}); await wait(700); recording = true; await wait(settle); }
  async function scrollBy(dy, ms = 1400) { await page.evaluate(([d, t]) => new Promise((res) => { const s = scrollY, st = performance.now(); (function f(now) { const k = Math.min(1, (now - st) / t); const e = k < .5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2; scrollTo(0, s + d * e); k < 1 ? requestAnimationFrame(f) : res(); })(st); }), [dy, ms]); }
  const byText = (t) => page.getByText(t, { exact: false }).first();
  const panelOf = (t) => byText(t).locator('xpath=ancestor::*[self::section or contains(@class,"surface") or contains(@class,"panel")][1]');
  async function step(name, fn) { if (only && !only.some((o) => name.startsWith(o))) return; try { await fn(); } catch (e) { console.log('STEP FAIL', name, e.message.split('\n')[0]); await fx('zoom', null); await fx('ring', null); } }
  async function card(html, ms, key) { await hold(); await fx('caption', null); await fx('badge', null); await fx('card', html); await say(key); await wait(ms); }
  async function closeCard() { await hold(); await page.evaluate(() => document.getElementById('fx-blank')?.remove()).catch(() => {}); await fx('card', null); await wait(900); }
  async function login(role, code, roleLabel, key) {
    state.role = role; state.signedIn = false;
    await hardGo('/login', 1500);
    await closeCard();
    await fx('badge', `<i>●</i>${roleLabel}`);
    await cap('Đăng nhập', 'Đăng nhập bằng mã giảng viên', 'Tài khoản do quản trị hệ thống phê duyệt · mật khẩu băm BCrypt · khóa tạm khi nhập sai nhiều lần', key);
    await type('input[name="lecturerCode"]', code, 90);
    await type('input[name="password"]', '••••••••••', 60);
    await wait(500);
    await hold();
    await fx('caption', null);
    await click('button[type="submit"]');
    await page.waitForURL(/dashboard/, { timeout: 8000 }).catch(() => {});
    await page.waitForLoadState('networkidle').catch(() => {});
    await wait(2200);
  }

  await cdp.send('Page.startScreencast', { format: 'jpeg', quality: 92, maxWidth: 1920, maxHeight: 1080, everyNthFrame: 1 });
  await page.goto(BASE + '/', { waitUntil: 'domcontentloaded' }); await page.evaluate(() => { const d = document.createElement('div'); d.id = 'fx-blank'; d.style.cssText = 'position:fixed;inset:0;background:#061a35;z-index:2147482990'; document.body.appendChild(d); }); await wait(1200);

  // ---------------- INTRO
  await step('intro', async () => {
    await card(`<div class="logo">H</div><div class="kicker">Đại học Kiến trúc Hà Nội</div><h1>HAU EXAM</h1><p>Hệ thống quản lý ngân hàng đề thi trắc nghiệm ứng dụng AI tạo sinh, RabbitMQ và các kỹ thuật lập trình an toàn</p><div class="chips"><b>Microservices</b><b>RabbitMQ</b><b>AI tạo sinh</b><b>Redis</b><b>WebSocket</b><b>Spring Security + JWT</b></div>`, 5200, 'intro1');
    await card(`<div class="kicker">Một nền tảng · ba vai trò</div><h1>Ai sử dụng HAU EXAM?</h1><div class="grid"><div><b>Giảng viên</b><span>Biên soạn câu hỏi, tải học liệu, nhờ AI sinh câu hỏi và theo dõi kết quả duyệt.</span></div><div><b>Quản trị chuyên môn</b><span>Quản lý cấu trúc kiến thức, duyệt câu hỏi theo khoa, phân công và tạo đề thi.</span></div><div><b>Quản trị hệ thống</b><span>Duyệt tài khoản, phân quyền, quản lý khoa và giám sát toàn hệ thống.</span></div></div>`, 5200, 'intro2');
    await closeCard();
    await cap('Trang giới thiệu', 'Cổng thông tin công khai của hệ thống', 'Giới thiệu tính năng, hướng dẫn sử dụng và tải ứng dụng di động', 'landing');
    await moveTo(800, 400, 20); await wait(1800); await scrollBy(700, 2200); await wait(1200); await scrollBy(800, 2200); await wait(1200);
  });

  // ---------------- USER
  await step('user', async () => {
    await card(`<div class="kicker">Vai trò 1</div><h1>Giảng viên</h1><p>Biên soạn câu hỏi thủ công hoặc nhờ AI tạo sinh từ học liệu — mọi câu hỏi đều phải qua quy trình xét duyệt</p>`, 3600, 'userCard');
    await login('USER', 'GV1001', 'Giảng viên · ThS Nguyễn Minh Anh', 'userLogin');
    await cap('Tổng quan', 'Bảng điều khiển cá nhân', 'Thống kê câu hỏi theo trạng thái, tác vụ AI đang chạy và thông báo mới nhất', 'userDash');
    await wait(1500);
    await zoom(page.locator('[class*="kpi"]').first().locator('xpath=..'), 1.45, 2600).catch(async () => { await wait(2000); });
    await zoom(panelOf('Phân bố trạng thái câu hỏi'), 1.5, 2600);
  });
  await step('user-assign', async () => {
    await go('/question-assignments');
    await cap('Công việc được giao', 'Nhận chỉ tiêu biên soạn từ quản trị chuyên môn', 'Số câu theo độ khó, hạn hoàn thành và tiến độ được cập nhật tự động', 'userAssign');
    await wait(1200); await zoom('table tbody tr', 1.7, 3000);
  });
  await step('user-new', async () => {
    await go('/questions/new', 1800);
    await cap('Tạo câu hỏi', 'Soạn câu hỏi với trình soạn thảo định dạng', 'Chèn ảnh, phân loại theo môn – chương – chủ đề – độ khó, đánh dấu đáp án đúng', 'userNew');
    await type('[contenteditable="true"]', 'Trong thuật toán A*, hàm đánh giá f(n) được tính như thế nào?', 38);
    await wait(600);
    const opts = page.locator('.option-content-field input');
    const vals = ['f(n) = g(n) − h(n)', 'f(n) = g(n) + h(n)', 'f(n) = g(n) × h(n)', 'f(n) = h(n)'];
    for (let i = 0; i < Math.min(4, await opts.count()); i++) { await type(opts.nth(i), vals[i], 30); }
    await click(page.locator('.correct-control').nth(1)).catch(() => {});
    await wait(800); await zoom('.answer-section', 1.25, 2400);
  });
  await step('user-ai', async () => {
    await go('/ai/generate', 1800);
    await cap('Không gian AI', 'AI tạo sinh câu hỏi từ học liệu', 'Chọn tài liệu, môn học, số câu và độ khó — yêu cầu chạy nền qua RabbitMQ, trả về ngay mã tác vụ (HTTP 202)', 'userAi');
    await wait(1500); await zoom('form', 1.3, 2800).catch(() => wait(2500));
    await go('/ai/jobs/' + D.jobs[1].jobId, 2000);
    await cap('Kết quả AI', 'Xem trước câu hỏi do AI sinh ra', 'Kết quả có cấu trúc JSON được kiểm tra trước khi lưu — câu hỏi AI vẫn phải qua xét duyệt', 'userAiResult');
    await wait(1200); await zoom(page.locator('.option-preview, [class*="option"]').nth(1), 1.8, 3000).catch(() => wait(2500));
    await scrollBy(500, 1600); await wait(1500);
  });
  await step('user-notif', async () => {
    await go('/notifications', 1800);
    await cap('Thông báo tức thời', 'Thông báo qua WebSocket, email và Telegram', 'Kết quả duyệt, công việc được giao, tác vụ AI hoàn tất — người dùng tự bật/tắt từng kênh', 'userNotif');
    await wait(1200); await zoom('.notification-page-list', 1.35, 3000);
  });

  // ---------------- SUBJECT ADMIN
  await step('sa', async () => {
    await card(`<div class="kicker">Vai trò 2</div><h1>Quản trị viên chuyên môn</h1><p>Quản lý nội dung học thuật trong phạm vi khoa được phân công — không thể thao tác dữ liệu của khoa khác</p>`, 3600, 'saCard');
    await login('SUBJECT_ADMIN', 'GV1002', 'Quản trị chuyên môn · TS Trần Thu Hà · Khoa CNTT', 'saLogin');
    await cap('Tổng quan chuyên môn', 'Toàn cảnh ngân hàng câu hỏi của khoa', 'Môn học phụ trách, câu hỏi chờ duyệt, tỉ lệ đã phê duyệt', 'saDash');
    await wait(1500); await zoom(panelOf('Số câu hỏi theo trạng thái'), 1.4, 2600);
  });
  await step('sa-knowledge', async () => {
    await go('/knowledge', 1200); await page.locator('.knowledge-chapter').first().waitFor({ timeout: 10000 }).catch(() => {}); await wait(800);
    await cap('Cấu trúc kiến thức', 'Môn học → Chương → Chủ đề → Nội dung kiến thức', 'Đặt mục tiêu số câu Dễ / Trung bình / Khó cho từng nội dung; có thể trích xuất cấu trúc từ giáo trình PDF bằng AI', 'saKnowledge');
    await wait(1000); await zoom('.knowledge-chapter', 1.45, 3200);
  });
  await step('sa-review', async () => {
    await go('/review', 2000);
    await cap('Xét duyệt câu hỏi', 'Hàng đợi câu hỏi chờ duyệt của khoa', 'Lọc theo nguồn (thủ công / AI) và độ khó; hệ thống kiểm tra phạm vi khoa ở phía máy chủ', 'saReview1');
    await wait(1600);
    await fx('caption', null); await click(page.locator('table tbody tr').first().locator('a').first()); await wait(1800);
    await cap('Xét duyệt câu hỏi', 'Đối chiếu nội dung, đáp án và phân loại', 'Phê duyệt, từ chối hoặc yêu cầu chỉnh sửa kèm lý do — giảng viên nhận thông báo ngay', 'saReview2');
    await zoom(page.locator('[class*="option"]').nth(1), 1.7, 2800).catch(() => wait(2500));
    const approve = page.getByRole('button', { name: /Phê duyệt/ }).first();
    await ring(approve, 2200).catch(() => {});
  });
  await step('sa-coverage', async () => {
    await go('/coverage', 2200);
    await cap('Độ bao phủ kiến thức', 'Đo mức phủ của câu hỏi đã duyệt trên cấu trúc kiến thức', 'Chỉ ra ngay nội dung còn thiếu câu hỏi để phân công biên soạn bổ sung', 'saCoverage');
    await wait(1200); await zoom('.coverage-overall', 1.6, 2600).catch(() => wait(2000)); await scrollBy(450, 1500); await wait(1600);
  });
  await step('sa-assign', async () => {
    await go('/question-assignments', 2000);
    await cap('Phân công biên soạn', 'Giao chỉ tiêu câu hỏi cho giảng viên', 'Theo môn học, chương, độ khó và hạn hoàn thành — tiến độ tính tự động từ câu hỏi được duyệt', 'saAssign');
    await wait(1200); await zoom('table', 1.35, 3000);
  });
  await step('sa-matrix', async () => {
    await go('/exam-matrices/' + D.matrices[0].id, 2000);
    await cap('Ma trận đề', 'Thiết kế phân bố câu hỏi theo chương và độ khó', 'Hệ thống kiểm tra ngân hàng có đủ câu hỏi đã duyệt cho ma trận trước khi sinh đề', 'saMatrix');
    await wait(1200); await zoom('table', 1.4, 3200);
  });
  await step('sa-exam', async () => {
    await go('/exams/' + D.exams[0].id, 2000);
    await cap('Sinh bộ đề', 'Nhiều mã đề từ một ma trận', 'Đảo câu hỏi và đáp án, hạn chế trùng lặp giữa các mã đề · xuất PDF đề thi và đáp án', 'saExam');
    await wait(1200); await scrollBy(380, 1500); await wait(600);
    await ring(page.getByRole('button', { name: /Xuất PDF/ }).first(), 2000).catch(() => {});
    await wait(800);
  });

  // ---------------- SYSTEM ADMIN
  await step('adm', async () => {
    await card(`<div class="kicker">Vai trò 3</div><h1>Quản trị hệ thống</h1><p>Quản lý tài khoản, vai trò và khoa trên toàn hệ thống — không tham gia xét duyệt chuyên môn</p>`, 3600, 'admCard');
    await login('SYSTEM_ADMIN', 'ADMIN01', 'Quản trị hệ thống · ThS Phạm Quốc Hưng', 'admLogin');
    await cap('Tổng quan hệ thống', 'Người dùng trực tuyến, lượt truy cập và tài khoản chờ duyệt', 'Số người trực tuyến được cập nhật theo thời gian thực', 'admDash');
    await wait(1500); await zoom('[class*="kpi-grid"]', 1.35, 2600).catch(() => wait(2000)); await zoom(panelOf('Người truy cập website'), 1.35, 2600);
  });
  await step('adm-reg', async () => {
    await go('/admin/registrations', 1600);
    await cap('Duyệt đăng ký', 'Tài khoản mới phải được phê duyệt trước khi đăng nhập', 'Phê duyệt kích hoạt tài khoản qua sự kiện RabbitMQ giữa User Service và Auth Service', 'admReg');
    await wait(1000); await zoom('table tbody tr', 1.6, 2600);
    await ring(page.getByRole('button', { name: 'Duyệt' }).first(), 2000).catch(() => {});
  });
  await step('adm-users', async () => {
    await go('/admin/users', 2000);
    await cap('Quản lý giảng viên', 'Phân quyền theo vai trò và khoa', 'Ba vai trò: Quản trị hệ thống · Quản trị chuyên môn · Giảng viên; khóa/mở khóa, nhập danh sách từ Excel', 'admUsers');
    await wait(1200); await zoom('table', 1.3, 3000);
  });
  await step('adm-fac', async () => {
    await go('/admin/faculties', 2000);
    await cap('Quản lý khoa', 'Danh mục khoa và quản trị chuyên môn phụ trách', 'Phạm vi dữ liệu (Faculty Data Scope) giới hạn quyền của từng quản trị chuyên môn', 'admFac');
    await wait(1200); await zoom('table', 1.3, 2800);
  });
  await step('adm-ai', async () => {
    await go('/admin/ai-jobs', 2000);
    await cap('Giám sát tác vụ AI', 'Theo dõi hàng đợi xử lý AI toàn hệ thống', 'Tiến độ, thời lượng, lỗi từ nhà cung cấp AI · thử lại hoặc hủy tác vụ — có giới hạn retry và hàng đợi lỗi (DLQ)', 'admAi');
    await wait(1200); await zoom('table', 1.3, 3000);
  });
  await step('adm-dark', async () => {
    await cap('Trải nghiệm', 'Giao diện sáng / tối, trợ lý Kute', 'Kute hướng dẫn sử dụng hệ thống theo từng bước; giao diện tương thích máy tính và điện thoại', 'admDark');
    await click(page.getByRole('button', { name: /giao diện|tối|sáng|theme/i }).first()).catch(() => {});
    await wait(2600);
    await click(page.getByRole('button', { name: /giao diện|tối|sáng|theme/i }).first()).catch(() => {});
    await wait(1200);
  });

  // ---------------- OUTRO
  await step('outro', async () => {
    await card(`<div class="kicker">Kiến trúc kỹ thuật</div><h1>8 dịch vụ · Clean Architecture</h1><div class="grid"><div><b>Giao tiếp</b><span>REST qua API Gateway · RabbitMQ cho tác vụ nền, retry và DLQ · WebSocket/STOMP cho thông báo</span></div><div><b>Dữ liệu</b><span>PostgreSQL riêng cho từng dịch vụ · Flyway migration · Redis cho cache, OTP, rate limit</span></div><div><b>An toàn</b><span>JWT + Spring Security · RBAC và phạm vi khoa · BCrypt · kiểm tra đầu vào · giới hạn tần suất</span></div></div>`, 6000, 'outro1');
    await card(`<div class="logo">H</div><h1>HAU EXAM</h1><p>Cảm ơn quý thầy cô đã theo dõi</p><div class="chips"><b>exam.nova.io.vn</b><b>Web · Android · iOS</b></div>`, 4500, 'outro2');
  });

  await hold(); await wait(900);
  recording = false;
  await cdp.send('Page.stopScreencast').catch(() => {});
  await wait(300);
  // concat list with real frame durations
  const lines = ['ffconcat version 1.0'];
  for (let i = 0; i < frames.length; i++) {
    const d = i + 1 < frames.length ? Math.max(0.001, frames[i + 1].t - frames[i].t) : 1.5;
    lines.push(`file 'frames/${frames[i].file}'`, `duration ${d.toFixed(4)}`);
  }
  lines.push(`file 'frames/${frames[frames.length - 1].file}'`);
  fs.writeFileSync(path.join(DIR, 'frames.ffconcat'), lines.join('\n'));
  // voice-over offsets on the video timeline (frame timestamps are continuous across paused reloads)
  const t0 = frames[0].wall;
  fs.writeFileSync(path.join(DIR, 'vo', 'marks.json'), JSON.stringify(marks.map((m) => ({ key: m.key, at: +(m.wall - t0).toFixed(3) })), null, 2));
  const total = frames.length ? frames[frames.length - 1].t - frames[0].t : 0;
  console.log('frames', frames.length, 'seconds', total.toFixed(1));
  await browser.close();
})();
