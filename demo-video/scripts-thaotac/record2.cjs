// Hands-on demo: every step really performs the action against the stateful mock API (router2.cjs).
// Records JPEG frames via CDP screencast; voice-over marks go to vo2/marks.json.
const fs = require('fs');
const path = require('path');
const { launch, BASE, D } = require('./harness.cjs');
const DIR = __dirname;
const FRAMES = path.join(DIR, 'frames2');
const VO = path.join(DIR, 'vo2');
fs.mkdirSync(FRAMES, { recursive: true });
for (const f of fs.readdirSync(FRAMES)) fs.unlinkSync(path.join(FRAMES, f));
const FX = fs.readFileSync(path.join(DIR, 'fx.js'), 'utf8');
const DRY = !!process.env.DRY;
const DUR = DRY ? new Proxy({}, { get: () => 1 }) : JSON.parse(fs.readFileSync(path.join(VO, 'durations.json'), 'utf8'));
const LOGO = 'data:image/jpeg;base64,' + fs.readFileSync('D:/Exam/hau-exam/src/assets/logo.jpg').toString('base64');
const LOGO_HTML = `<div class="logo" style="background:#005baa;overflow:hidden;padding:0"><img src="${LOGO}" style="width:100%;height:100%;object-fit:cover"></div>`;

(async () => {
  const { browser, ctx, page, state } = await launch({ width: 1600, height: 900, scale: 1.2 });
  await ctx.addInitScript(FX);
  page.on('dialog', (d) => d.accept().catch(() => {}));
  state.aiJobDelayMs = 9000;

  const cdp = await ctx.newCDPSession(page);
  const frames = []; let n = 0; let recording = true;
  cdp.on('Page.screencastFrame', async (f) => {
    try { await cdp.send('Page.screencastFrameAck', { sessionId: f.sessionId }); } catch { /* */ }
    if (!recording) return;
    const file = String(n++).padStart(6, '0') + '.jpg';
    fs.writeFileSync(path.join(FRAMES, file), Buffer.from(f.data, 'base64'));
    frames.push({ file, t: f.metadata.timestamp, wall: Date.now() / 1000 });
  });

  // ---- helpers (same behaviour as the first recorder)
  const wait = (ms) => page.waitForTimeout(ms);
  const fx = (fn, ...args) => page.evaluate(([f, a]) => window.__fx && window.__fx[f](...a), [fn, args]).catch(() => {});
  async function moveTo(x, y, steps = 26) { await page.mouse.move(x, y, { steps }); }
  async function box(target) { const loc = typeof target === 'string' ? page.locator(target).first() : target; await loc.waitFor({ state: 'visible', timeout: 8000 }); await loc.scrollIntoViewIfNeeded().catch(() => {}); return loc.boundingBox(); }
  async function hover(target) { const b = await box(target); await moveTo(b.x + b.width / 2, b.y + b.height / 2); return b; }
  async function click(target, pause = 320) { await hover(target); await wait(pause); await page.mouse.down(); await wait(70); await page.mouse.up(); }
  async function type(target, text, delay = 45) { await click(target, 180); await wait(250); await page.keyboard.type(text, { delay }); }
  async function pick(target, option) { const loc = typeof target === 'string' ? page.locator(target).first() : target; await hover(loc); await wait(300); await loc.selectOption(option); await wait(500); }
  async function zoom(target, scale = 1.5, ms = 2400) { const b = await box(target); await fx('zoom', b, scale); await wait(ms); await fx('zoom', null); await wait(900); }
  async function ring(target, ms = 1800) { const b = await box(target); await fx('ring', b); await wait(ms); await fx('ring', null); await wait(250); }
  async function scrollBy(dy, ms = 1300) { await page.evaluate(([d, t]) => new Promise((res) => { const s = scrollY, st = performance.now(); (function f(now) { const k = Math.min(1, (now - st) / t); const e = k < .5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2; scrollTo(0, s + d * e); k < 1 ? requestAnimationFrame(f) : res(); })(st); }), [dy, ms]); }
  let speechEnd = 0; const marks = [];
  async function hold() { const ms = speechEnd - Date.now(); if (ms > 0) await wait(ms); }
  async function say(key) { if (!key) return; await hold(); marks.push({ key, wall: Date.now() / 1000 }); speechEnd = Date.now() + DUR[key] * 1000 + 450; }
  const cap = async (k, t, s, key) => { await say(key); await fx('caption', k, t, s); };
  const uncap = () => fx('caption', null);
  async function go(p, settle = 1300) { await hold(); await uncap(); await fx('zoom', null); await page.evaluate((to) => { window.scrollTo(0, 0); history.pushState({}, '', to); dispatchEvent(new PopStateEvent('popstate', { state: {} })); }, p); await page.waitForLoadState('networkidle').catch(() => {}); await wait(settle); }
  async function hardGo(p, settle = 1300) { await hold(); recording = false; await page.goto(BASE + p, { waitUntil: 'domcontentloaded' }); await page.waitForLoadState('networkidle').catch(() => {}); await wait(700); recording = true; await wait(settle); }
  async function card(html, ms, key) { await hold(); await uncap(); await fx('badge', null); await fx('card', html); await say(key); await wait(ms); }
  async function closeCard() { await hold(); await page.evaluate(() => document.getElementById('fx-blank')?.remove()).catch(() => {}); await fx('card', null); await wait(800); }
  async function step(name, fn) { try { await fn(); } catch (e) { console.log('STEP FAIL', name, e.message.split('\n')[0]); await fx('zoom', null); await fx('ring', null); } }
  const L = (t) => page.getByLabel(t).first();
  async function login(role, code, badge, key) {
    state.role = role; state.signedIn = false;
    await hardGo('/login', 900);
    await closeCard();
    await fx('badge', `<i>●</i>${badge}`);
    await cap('Đăng nhập', 'Đăng nhập bằng mã giảng viên / cán bộ', 'Mật khẩu băm BCrypt · giới hạn số lần nhập sai bằng Redis · refresh token trong cookie HttpOnly', key);
    await type('input[name="lecturerCode"]', code, 80);
    await type('input[name="password"]', 'Hau@2027secure', 45);
    await wait(400); await hold(); await uncap();
    await click('button[type="submit"]');
    await page.waitForURL(/dashboard/, { timeout: 8000 }).catch(() => {});
    await page.waitForLoadState('networkidle').catch(() => {});
    await wait(1800);
  }
  const QTEXT = 'Trong thuật toán A*, hàm đánh giá f(n) của một nút được tính như thế nào?';

  await cdp.send('Page.startScreencast', { format: 'jpeg', quality: 92, maxWidth: 1920, maxHeight: 1080, everyNthFrame: 1 });
  await page.goto(BASE + '/', { waitUntil: 'domcontentloaded' });
  await page.evaluate(() => { const d = document.createElement('div'); d.id = 'fx-blank'; d.style.cssText = 'position:fixed;inset:0;background:#061a35;z-index:2147482990'; document.body.appendChild(d); });
  await wait(1000);

  // ---------------- INTRO
  await step('intro', async () => {
    await card(`${LOGO_HTML}<div class="kicker">Trường Đại học Kiến trúc Hà Nội</div><h1>HAU EXAM</h1><p>Thao tác thực tế: đăng ký → duyệt tài khoản → soạn câu hỏi → AI tạo câu hỏi có ảnh → xét duyệt → sinh bộ đề</p><div class="chips"><b>Microservices</b><b>RabbitMQ</b><b>AI tạo sinh</b><b>Redis</b><b>WebSocket</b><b>JWT + RBAC</b></div>`, 4500, 'intro1');
    await card(`<div class="kicker">Ba vai trò</div><h1>Ai sử dụng HAU EXAM?</h1><div class="grid"><div><b>Giảng viên</b><span>Tải học liệu, soạn câu hỏi, dùng AI, gửi duyệt.</span></div><div><b>Quản trị chuyên môn</b><span>Xét duyệt theo khoa, phân công, ma trận và bộ đề.</span></div><div><b>Quản trị hệ thống</b><span>Duyệt tài khoản, phân quyền, quản lý khoa.</span></div></div>`, 3500, 'intro2');
  });

  // ---------------- 1. REGISTER
  await step('register', async () => {
    await card(`<div class="kicker">Bước 1</div><h1>Đăng ký tài khoản</h1><p>Giảng viên mới tự đăng ký — tài khoản phải được quản trị viên hệ thống phê duyệt</p>`, 2500, 'regCard');
    state.signedIn = false;
    await hardGo('/register', 800); await closeCard();
    await fx('badge', '<i>●</i>Khách · đăng ký mới');
    await cap('Đăng ký', 'Điền thông tin giảng viên', 'Kiểm tra định dạng ở giao diện và kiểm tra lại tại Auth Service', 'regFill');
    await type('input[name="fullName"]', 'Đỗ Minh Khoa', 70);
    await type('input[name="lecturerCode"]', 'GV1050', 80);
    await type('input[name="email"]', 'minhkhoa@hau.edu.vn', 45);
    await pick('select[name="facultyId"]', { label: 'Công nghệ thông tin' });
    await type('input[name="password"]', 'Hau@2027secure', 45);
    await type('input[name="confirmPassword"]', 'Hau@2027secure', 45);
    await click(page.locator('input[type="checkbox"]').first());
    await wait(500); await hold(); await uncap();
    await click(page.getByRole('button', { name: 'Đăng ký tài khoản' }));
    await page.waitForURL(/registration-pending/, { timeout: 8000 }).catch(() => {});
    await wait(1200);
    await cap('Chờ phê duyệt', 'Tài khoản ở trạng thái PENDING_APPROVAL', 'Chưa thể đăng nhập · sự kiện đăng ký được gửi qua RabbitMQ', 'regDone');
    await wait(1500);
  });

  // ---------------- 2. SYSTEM ADMIN APPROVES
  await step('admin', async () => {
    await card(`<div class="kicker">Bước 2</div><h1>Quản trị viên hệ thống</h1><p>Duyệt tài khoản vừa đăng ký</p>`, 2200, null);
    await login('SYSTEM_ADMIN', 'ADMIN01', 'Quản trị hệ thống · ThS Phạm Quốc Hưng', 'admLogin');
    await go('/admin/registrations', 1500);
    const row = page.locator('table tbody tr', { hasText: 'GV1050' });
    await cap('Duyệt đăng ký', 'Tài khoản mới xuất hiện trong danh sách chờ duyệt', 'Kiểm tra họ tên, mã giảng viên, email và khoa đăng ký', 'admReg');
    await zoom(row, 1.5, 2600);
    await click(row.getByRole('button', { name: 'Duyệt' }));
    await wait(900);
    await click(page.locator('dialog[open]').getByRole('button', { name: 'Duyệt' }).last());
    await wait(1500);
    await cap('Đã kích hoạt', 'Tài khoản chuyển sang trạng thái hoạt động', 'User Service → RabbitMQ → Auth Service · email thông báo qua Notification Service', 'admDone');
    await wait(1800);
  });

  // ---------------- 3. LECTURER WRITES + SUBMITS A QUESTION
  await step('user-new', async () => {
    await card(`<div class="kicker">Bước 3</div><h1>Giảng viên</h1><p>Soạn câu hỏi, gửi duyệt và dùng AI tạo câu hỏi từ học liệu</p>`, 2200, null);
    await login('USER', 'GV1001', 'Giảng viên · ThS Nguyễn Minh Anh · Khoa CNTT', 'userLogin');
    await go('/questions/new', 1500);
    await cap('Tạo câu hỏi', 'Soạn nội dung và phân loại câu hỏi', 'Môn học → chương → chủ đề → độ khó', 'userNew');
    await type('[contenteditable="true"]', QTEXT, 32);
    await pick(L('Môn học'), { label: 'Trí tuệ nhân tạo' });
    await pick(L('Chương'), { label: 'Tìm kiếm trong không gian trạng thái' });
    await pick(L('Chủ đề'), { label: 'Tìm kiếm có thông tin (A*)' });
    await pick(L('Độ khó'), { label: 'Trung bình' });
    await cap('Phương án trả lời', 'Nhập phương án và chọn đáp án đúng', 'Mỗi phương án có thể kèm ảnh', 'userOpts');
    const opts = page.locator('input[placeholder^="Nhập nội dung phương án"]');
    const vals = ['f(n) = g(n) − h(n)', 'f(n) = g(n) + h(n)', 'f(n) = g(n) × h(n)', 'f(n) = h(n)'];
    for (let i = 0; i < 4; i++) await type(opts.nth(i), vals[i], 32);
    await click(page.locator('input[name="correctAnswer"]').nth(1));
    await wait(600); await hold(); await uncap();
    await click(page.getByRole('button', { name: 'Tạo câu hỏi', exact: true }));
    await page.waitForURL(/\/questions\/[0-9a-f-]{36}/, { timeout: 8000 }).catch(() => {});
    await wait(1500);
    await cap('Gửi duyệt', 'Nháp → Chờ duyệt', 'Quản trị viên chuyên môn của khoa nhận thông báo', 'userSubmit');
    await wait(1200);
    await click(page.getByRole('button', { name: 'Gửi duyệt' }).first());
    await wait(900);
    await click(page.locator('dialog[open]').getByRole('button', { name: 'Gửi duyệt' }).last()).catch(() => {});
    await wait(2000);
  });

  // ---------------- 3b. AI GENERATION WITH IMAGES
  await step('user-ai', async () => {
    await go('/ai/generate', 1500);
    await cap('AI tạo câu hỏi', 'Tạo câu hỏi từ giáo trình', 'Chế độ ảnh: tự động — ưu tiên ảnh trong tài liệu, thiếu thì AI vẽ', 'userAi');
    await pick(L('Tài liệu nguồn'), { label: 'Giao_trinh_TTNT_C2.pdf' });
    await pick(L(/^Môn học/), { label: 'Trí tuệ nhân tạo' });
    await pick(L(/^Chương/), { label: 'Tìm kiếm trong không gian trạng thái' });
    await pick(L(/^Chủ đề/), { index: 1 });
    await click(L(/^Số lượng câu hỏi/)); await page.keyboard.press('Control+A'); await page.keyboard.type('4', { delay: 80 });
    await pick(L('Ảnh minh họa cho câu hỏi'), { index: 3 });
    await wait(600); await hold(); await uncap();
    await click(page.getByRole('button', { name: 'Tạo câu hỏi bằng AI' }));
    await wait(1500);
    const link = page.getByRole('link', { name: 'Mở chi tiết tác vụ' });
    await link.scrollIntoViewIfNeeded().catch(() => {});
    await cap('HTTP 202', 'Đã tiếp nhận tác vụ', 'AI Service tạo job, đưa vào RabbitMQ · consumer xử lý nền, có retry và DLQ', 'userAiSent');
    await ring(link.locator('xpath=ancestor::*[self::section or contains(@class,"card") or contains(@class,"panel")][1]'), 2200).catch(() => {});
    await hold(); await uncap();
    await click(link);
    await wait(1200);
    await cap('Tiến độ tác vụ', 'Theo dõi từng bước xử lý', 'Trích xuất học liệu và ảnh → sinh câu hỏi → gắn ảnh minh họa', 'userAiProg');
    await page.getByText('Hoàn thành', { exact: false }).first().waitFor({ timeout: 20000 }).catch(() => {});
    await wait(1500);
    await hold(); await uncap();
    const fig1 = page.locator('figure.ai-question-image').first();
    await fig1.waitFor({ timeout: 10000 });
    await fig1.evaluate((e) => e.closest('article,section,div').scrollIntoView({ behavior: 'smooth', block: 'start' }));
    await wait(1200);
    await cap('Ảnh từ tài liệu', 'Hình đồ thị trích từ trang 37 của giáo trình', 'Ảnh lưu ở dịch vụ lưu trữ, câu hỏi chỉ giữ đường dẫn imageUrl', 'userAiDone');
    await zoom(fig1, 1.45, 3000);
    await hold(); await uncap();
    const fig2 = page.locator('figure.ai-question-image').nth(1);
    await fig2.scrollIntoViewIfNeeded(); await scrollBy(220, 900); await wait(600);
    await cap('Ảnh do AI vẽ', 'Gắn nhãn “cần kiểm tra độ chính xác khi duyệt”', 'Câu hỏi AI vào trạng thái nháp, phải qua xét duyệt chuyên môn', 'userAiImg');
    await zoom(fig2, 1.4, 3000);
  });

  // ---------------- 4. SUBJECT ADMIN REVIEWS + GENERATES EXAM
  await step('sa-review', async () => {
    await card(`<div class="kicker">Bước 4</div><h1>Quản trị viên chuyên môn</h1><p>Xét duyệt câu hỏi trong phạm vi khoa và sinh bộ đề</p>`, 2200, null);
    await login('SUBJECT_ADMIN', 'GV1002', 'Quản trị chuyên môn · TS Trần Thu Hà · Khoa CNTT', 'saLogin');
    await go('/review', 1600);
    const row = page.locator('table tbody tr', { hasText: 'A*, hàm đánh giá' });
    await cap('Hàng đợi xét duyệt', 'Chỉ câu hỏi thuộc khoa Công nghệ thông tin', 'Phạm vi khoa được kiểm tra tại Question Service (403 nếu khác khoa)', 'saReview');
    await zoom(row, 1.45, 2400);
    await hold(); await uncap();
    await click(row.locator('a').first());
    await wait(1600);
    await cap('Phê duyệt', 'Đối chiếu nội dung, đáp án và phân loại', 'Mỗi quyết định được ghi lịch sử xét duyệt và phát sự kiện thông báo', 'saApprove');
    await zoom(page.getByText('f(n) = g(n) + h(n)').first().locator('xpath=ancestor::*[contains(@class,"option")][1]'), 1.6, 2000).catch(() => wait(1500));
    await click(page.getByRole('button', { name: 'Phê duyệt' }).first());
    await wait(800);
    await type(page.locator('dialog[open] textarea'), 'Nội dung chính xác, phương án nhiễu hợp lý.', 35);
    await wait(400);
    await click(page.locator('dialog[open]').getByRole('button', { name: 'Phê duyệt' }));
    await wait(2200);
  });
  await step('sa-exam', async () => {
    await go('/exams/generate', 1500);
    await cap('Tạo đề thi', 'Sinh bộ đề từ ngân hàng câu hỏi đã duyệt', 'Exam Service lấy câu hỏi qua API của Question Service', 'saExam');
    await type(page.getByPlaceholder('VD: Kiểm tra giữa kỳ - Lập trình Java'), 'Kiểm tra giữa kỳ – Trí tuệ nhân tạo', 35);
    await type(page.getByPlaceholder('VD: JAVA-001'), 'TTNT-GK-2027', 60);
    await click(page.getByPlaceholder('VD: 60')); await page.keyboard.press('Control+A'); await page.keyboard.type('45', { delay: 90 });
    await pick(page.locator('select:has(option:text("Chọn ma trận đề"))'), { index: 1 });
    await wait(1200);
    await cap('Kiểm tra ma trận', 'Đủ câu hỏi đã duyệt cho 5 mã đề', 'Đảo câu hỏi, đảo đáp án, ưu tiên câu hỏi khác nhau giữa các mã đề', 'saExamCheck');
    await zoom(page.getByText('Xem trước khả năng tạo đề').locator('xpath=ancestor::*[self::section or self::aside or self::div][1]'), 1.35, 2600).catch(() => wait(2000));
    await hold(); await uncap();
    await click(page.getByRole('button', { name: /Tạo \d+ mã đề/ }));
    await page.waitForURL(/\/exams\/[0-9a-f-]{36}/, { timeout: 10000 }).catch(() => {});
    await wait(1800);
    await cap('Bộ đề', 'Mã đề 101 – 105', 'Xuất PDF đề thi và đáp án cho từng mã đề', 'saExamDone');
    await scrollBy(320, 1300); await wait(500);
    await ring(page.getByRole('button', { name: /Xuất PDF/ }).first(), 2000).catch(() => {});
  });

  // ---------------- 5. LECTURER SEES RESULT + KUTE
  await step('user-back', async () => {
    await card(`<div class="kicker">Bước 5</div><h1>Giảng viên nhận kết quả</h1><p>Thông báo thời gian thực và trợ lý Kute</p>`, 2200, null);
    await login('USER', 'GV1001', 'Giảng viên · ThS Nguyễn Minh Anh · Khoa CNTT', null);
    await go('/notifications', 1500);
    await cap('Thông báo', 'Câu hỏi đã được phê duyệt', 'Lưu cơ sở dữ liệu và đẩy qua WebSocket · email tổng hợp hằng ngày · Telegram', 'userBack');
    await zoom(page.getByText('đã được phê duyệt', { exact: false }).first().locator('xpath=ancestor::*[self::li or self::article][1]'), 1.5, 2600).catch(() => wait(2500));
  });
  await step('kute', async () => {
    await go('/system-help', 1500);
    await cap('Trợ lý Kute', 'Hỏi đáp cách sử dụng hệ thống', 'Trả lời theo vai trò · chỉ có quyền đọc hướng dẫn', 'kute');
    await type(page.locator('main textarea').last(), 'Làm sao để tạo câu hỏi bằng AI có ảnh minh họa?', 35);
    await click(page.getByRole('button', { name: 'Gửi', exact: true }));
    await wait(3500);
  });

  // ---------------- OUTRO
  await step('outro', async () => {
    await card(`<div class="kicker">Kiến trúc kỹ thuật</div><h1>8 dịch vụ · Clean Architecture</h1><div class="grid"><div><b>Giao tiếp</b><span>REST qua API Gateway · RabbitMQ cho tác vụ nền, retry và DLQ · WebSocket/STOMP</span></div><div><b>Dữ liệu</b><span>PostgreSQL riêng cho từng dịch vụ · Flyway · Redis cho OTP, cache, rate limit</span></div><div><b>An toàn</b><span>JWT + Spring Security · RBAC và phạm vi khoa · BCrypt · kiểm tra đầu vào</span></div></div>`, 5000, 'outro1');
    await card(`${LOGO_HTML}<h1>HAU EXAM</h1><p>Cảm ơn quý thầy cô đã theo dõi</p><div class="chips"><b>exam.nova.io.vn</b><b>GVHD: TS. Trần Trung</b><b>SVTH: Đinh Quốc Bảo</b></div>`, 3500, 'outro2');
  });

  await hold(); await wait(900);
  recording = false;
  await cdp.send('Page.stopScreencast').catch(() => {});
  await wait(300);
  const lines = ['ffconcat version 1.0'];
  for (let i = 0; i < frames.length; i++) {
    const d = i + 1 < frames.length ? Math.max(0.001, frames[i + 1].t - frames[i].t) : 1.5;
    lines.push(`file 'frames2/${frames[i].file}'`, `duration ${d.toFixed(4)}`);
  }
  lines.push(`file 'frames2/${frames[frames.length - 1].file}'`);
  fs.writeFileSync(path.join(DIR, 'frames2.ffconcat'), lines.join('\n'));
  const t0 = frames[0].wall;
  fs.mkdirSync(VO, { recursive: true });
  fs.writeFileSync(path.join(VO, DRY ? 'marks-dry.json' : 'marks.json'), JSON.stringify(marks.map((m) => ({ key: m.key, at: +(m.wall - t0).toFixed(3) })), null, 2));
  console.log('frames', frames.length, 'seconds', frames.length ? (frames[frames.length - 1].t - frames[0].t).toFixed(1) : 0);
  await browser.close();
})();
