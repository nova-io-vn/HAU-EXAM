// Stateful mock API for HAU EXAM: actions (create, submit, approve, generate…) really change the data,
// so recorded walkthroughs and report screenshots show each step's result. All data is fictional.
const D = require('./data.cjs');
const { ok, page, ids, people, U } = D;
const enc = (v) => Buffer.from(JSON.stringify(v)).toString('base64url');
const IMG_BASE = 'https://res.cloudinary.com/hau-exam/image/upload/hau-exam/ai-questions/';

function sessionFor(role) {
  const me = role === 'USER' ? people[ids.user] : role === 'SUBJECT_ADMIN' ? people[ids.subjectAdmin] : people[ids.sysAdmin];
  const token = `${enc({ alg: 'none' })}.${enc({ sub: me.id, lecturerCode: me.lecturerCode, role, facultyId: me.facultyId })}.sig`;
  return { me, session: { userId: me.id, lecturerCode: me.lecturerCode, role, currentUser: { id: me.id, lecturerCode: me.lecturerCode, role, facultyId: me.facultyId }, facultyId: me.facultyId, accessToken: token, refreshToken: 'demo-refresh', accessTokenExpiresAt: '2099-01-01T00:00:00Z', refreshTokenExpiresAt: '2099-01-01T00:00:00Z' } };
}

function createState() {
  const clone = (v) => JSON.parse(JSON.stringify(v));
  const s = {
    role: 'USER', signedIn: false, seq: 0,
    people: clone(people), questions: clone(D.questions), assignments: clone(D.assignments), matrices: clone(D.matrices),
    exams: clone(D.exams), jobs: clone(D.jobs), documents: clone(D.documents),
    notifications: { [ids.user]: clone(D.notifications), [ids.subjectAdmin]: [], [ids.sysAdmin]: [] },
    aiJobDelayMs: 7000,
  };
  s.notifications[ids.subjectAdmin] = [
    { id: U(1751), type: 'QUESTION_SUBMITTED', title: 'Có câu hỏi mới chờ duyệt', content: 'ThS Lê Hoàng Nam đã gửi 3 câu hỏi môn Trí tuệ nhân tạo.', read: false, referenceType: 'QUESTION', createdAt: D.ago(1) },
  ];
  s.notifications[ids.sysAdmin] = [
    { id: U(1761), type: 'USER_REGISTRATION_REQUESTED', title: 'Có tài khoản mới chờ duyệt', content: 'ThS Hoàng Gia Bảo (GV1031) – Khoa Công nghệ thông tin.', read: false, referenceType: 'USER', createdAt: D.ago(5) },
  ];
  return s;
}

const nowIso = () => new Date().toISOString();

/** AI result: two questions carry illustrations (document picture and AI-drawn figure). */
function aiResultFor(job) {
  const base = D.aiResult.questions.map((q) => ({ ...q, topicName: 'Tìm kiếm trong không gian trạng thái' }));
  base[0] = { ...base[0], question: 'Cho đồ thị trong hình. Thứ tự duyệt các đỉnh của thuật toán BFS bắt đầu từ đỉnh A (ưu tiên theo thứ tự chữ cái) là gì?', options: [{ label: 'A', content: 'A, B, D, E, C, F, G' }, { label: 'B', content: 'A, B, C, D, E, F, G' }, { label: 'C', content: 'A, C, G, F, B, E, D' }, { label: 'D', content: 'A, B, E, F, C, D, G' }], correctAnswer: 'B', difficulty: 'EASY', imageUrl: IMG_BASE + 'doc-graph.png', storageKey: 'hau-exam/ai-questions/doc-graph', imageSource: 'DOCUMENT', imagePage: 37 };
  base[1] = { ...base[1], question: 'Trên cây tìm kiếm trong hình (g: chi phí đã đi, h: heuristic), A* sẽ mở rộng nút nào ngay sau nút S?', options: [{ label: 'A', content: 'Nút A vì f(A) = 6 nhỏ nhất' }, { label: 'B', content: 'Nút B vì g(B) lớn hơn' }, { label: 'C', content: 'Nút G vì là đích' }, { label: 'D', content: 'Nút C vì h(C) nhỏ nhất' }], correctAnswer: 'A', difficulty: 'MEDIUM', imageUrl: IMG_BASE + 'ai-astar.png', storageKey: 'hau-exam/ai-questions/ai-astar', imageSource: 'GENERATED', imagePrompt: 'Clean A* search tree with nodes S, A, B, C, D, G labelled with g and h values' };
  return { questions: base, jobId: job.jobId };
}

function makeRouter(state) {
  const notify = (userId, n) => { (state.notifications[userId] ||= []).unshift({ id: U(5000 + ++state.seq), read: false, createdAt: nowIso(), ...n }); };
  const findQ = (id) => state.questions.find((x) => x.id === id);
  const refreshJob = (job) => {
    if (job.status === 'PROCESSING' && job._doneAt && Date.now() >= job._doneAt) {
      Object.assign(job, { status: 'COMPLETED', progress: 100, progressPercent: 100, currentStep: null, generatedCount: 4, completedAt: nowIso(), durationSeconds: Math.round((job._doneAt - Date.parse(job.startedAt)) / 1000) });
      notify(ids.user, { type: 'AI_GENERATION_COMPLETED', title: 'AI đã tạo xong 4 câu hỏi', content: `Tác vụ ${job.jobCode} đã hoàn tất · 2 câu có ảnh minh họa.`, referenceId: job.jobId, referenceType: 'AI_JOB' });
    } else if (job.status === 'PROCESSING' && job._doneAt) {
      const left = job._doneAt - Date.now(); const pct = Math.max(10, Math.min(95, Math.round(100 - left / state.aiJobDelayMs * 90)));
      Object.assign(job, { progress: pct, progressPercent: pct, currentStep: pct < 40 ? 'Đang trích xuất học liệu và ảnh' : pct < 75 ? 'Đang sinh câu hỏi' : 'Đang gắn ảnh minh họa' });
    }
    return job;
  };

  return function route(method, path, url, body) {
    const role = state.role;
    const { me, session } = sessionFor(role);
    const q = (k) => url.searchParams.get(k);

    // ---- auth / session
    if (path === '/api/v1/auth/web/refresh' || path === '/api/v1/auth/refresh') return state.signedIn ? ok(session) : { __status: 401, success: false, code: 'INVALID_REFRESH_TOKEN', message: 'Phiên đăng nhập đã hết hạn', data: null };
    if (path === '/api/v1/auth/web/login' || path === '/api/v1/auth/login') { state.signedIn = true; return ok(session, 'LOGIN_SUCCESS'); }
    if (path.endsWith('/logout')) { state.signedIn = false; return ok(null); }
    if (path === '/api/v1/auth/register' && method === 'POST') {
      const id = U(7000 + ++state.seq);
      const fac = D.faculties.find((f) => f.id === body?.facultyId || f.code === body?.facultyId) || D.faculties[0];
      state.people[id] = { id, userId: id, lecturerCode: body?.lecturerCode || 'GV1099', fullName: body?.fullName || 'Giảng viên mới', academicDegree: body?.academicDegree || 'ThS', role: 'USER', facultyId: fac.code, facultyName: fac.name, email: body?.email, phone: body?.phone, status: 'PENDING_APPROVAL', createdAt: nowIso() };
      notify(ids.sysAdmin, { type: 'USER_REGISTRATION_REQUESTED', title: 'Có tài khoản mới chờ duyệt', content: `${body?.fullName || 'Giảng viên mới'} (${body?.lecturerCode || ''}) – ${fac.name}.`, referenceType: 'USER', referenceId: id });
      return { __status: 201, ...ok({ userId: id, status: 'PENDING_APPROVAL' }, 'REGISTRATION_PENDING_APPROVAL') };
    }
    if (path === '/api/v1/public/system-branding') return ok({ systemName: 'HAU EXAM', shortName: 'HAU EXAM', logoUrl: null, faviconUrl: null });

    // ---- users
    if (path === '/api/v1/users/me/onboarding') return ok({ role, versionCompleted: 99, completedAt: D.ago(100) });
    if (path === '/api/v1/users/me') return ok(state.people[me.id]);
    if (path.startsWith('/api/v1/users/me/directory')) return ok(Object.values(state.people));
    if (path === '/api/v1/users/me/chat-contacts') return ok([]);
    if (path === '/api/v1/public/faculties' || path === '/api/v1/faculties' || path === '/api/v1/admin/faculties') return page(D.faculties);
    if (/^\/api\/v1\/(admin\/)?faculties\/[^/]+$/.test(path)) return ok(D.faculties[0]);
    const um = path.match(/^\/api\/v1\/users\/([^/]+)\/(approve|reject|lock|unlock)$/);
    if (um && method === 'POST') {
      const p = state.people[um[1]]; if (!p) return { __status: 404, success: false, code: 'USER_NOT_FOUND', data: null };
      p.status = { approve: 'ACTIVE', reject: 'REJECTED', lock: 'LOCKED', unlock: 'ACTIVE' }[um[2]];
      return ok(p);
    }
    if (/^\/api\/v1\/users\/[^/]+$/.test(path)) { const p = state.people[path.split('/').pop()]; return p ? ok(p) : ok(state.people[ids.user]); }
    if (path === '/api/v1/users') {
      let list = Object.values(state.people).filter((p) => p.role !== 'SYSTEM_ADMIN');
      if (q('status')) list = list.filter((p) => p.status === q('status'));
      return page(list);
    }
    if (path === '/api/v1/presence/online-count') return ok({ count: 27, onlineCount: 27 });
    if (path === '/api/v1/presence/online-users') return ok({ userIds: [ids.user, ids.subjectAdmin, ids.lect2, ids.lect3] });
    if (path === '/api/v1/admin/analytics/traffic') return ok({ configured: true, today: { visitors: 184, pageviews: 1240 }, lastSevenDays: { visitors: 1320, pageviews: 9875 }, monthToDate: { visitors: 2460, pageviews: 18420 } });
    if (path.startsWith('/api/v1/admin/platform')) return ok({ configured: true, tokenConfigured: true, cloudName: 'hau-exam', status: 'WORKING' });

    // ---- catalog
    if (path === '/api/v1/subjects') return D.subjects;
    if (path === '/api/v1/chapters') return D.chapters.filter((c) => !q('subjectId') || c.subjectId === q('subjectId'));
    if (path === '/api/v1/topics') return D.topics.filter((t) => !q('chapterId') || t.chapterId === q('chapterId'));
    if (path === '/api/v1/knowledge-items') return D.knowledgeItems.filter((k) => !q('topicId') || k.topicId === q('topicId'));
    if (/\/api\/v1\/subjects\/[^/]+\/lecturers$/.test(path)) return [state.people[ids.user], state.people[ids.lect2]];
    if (/\/api\/v1\/subjects\/[^/]+\/eligible-lecturers$/.test(path)) return [state.people[ids.user], state.people[ids.lect2]];
    if (path === '/api/v1/textbook-structures') return [];
    if (path.startsWith('/api/v1/coverage/subjects/')) return ok(D.coverage);

    // ---- questions
    if (path === '/api/v1/questions/statistics') {
      const c = (st) => state.questions.filter((x) => x.status === st).length;
      return ok({ total: 118 + state.questions.length, draft: 10 + c('DRAFT'), pendingReview: 6 + c('PENDING_REVIEW'), approved: 90 + c('APPROVED'), needRevision: 5 + c('NEED_REVISION'), rejected: 5 + c('REJECTED') });
    }
    if (path === '/api/v1/questions' && method === 'POST') {
      const id = U(6000 + ++state.seq);
      const opts = (body?.options || []).map((o, j) => ({ id: U(6500 + state.seq * 10 + j), label: o.label, content: o.content, correct: Boolean(o.correct), sortOrder: j, imageUrl: o.imageUrl || null }));
      const created = { id, facultyId: 'CNTT', subjectId: body?.subjectId, subjectName: 'Trí tuệ nhân tạo', chapterId: body?.chapterId, topicId: body?.topicId || null, knowledgeItemId: body?.knowledgeItemId || null, content: body?.content || '', type: body?.type || 'SINGLE_CHOICE', difficulty: body?.difficulty || 'MEDIUM', source: 'MANUAL', aiGenerated: false, status: 'DRAFT', createdBy: me.id, createdAt: nowIso(), updatedAt: nowIso(), explanation: body?.explanation || '', options: opts, reviewHistory: [], assignmentId: body?.assignmentId || null, imageUrl: body?.imageUrl || null };
      state.questions.unshift(created);
      return ok(created);
    }
    if (path === '/api/v1/questions' || path === '/api/v1/questions/approved') {
      let list = state.questions;
      if (path.endsWith('approved')) list = list.filter((x) => x.status === 'APPROVED');
      if (q('status')) list = list.filter((x) => x.status === q('status'));
      if (q('difficulty')) list = list.filter((x) => x.difficulty === q('difficulty'));
      if (q('source')) list = list.filter((x) => x.source === q('source'));
      if (role === 'USER' && !path.endsWith('approved') && q('mine') !== 'false') list = list.filter((x) => x.createdBy === me.id || !q('status'));
      if (q('size') === '1') return ok({ items: list.slice(0, 1), page: 0, size: 1, totalElements: list.length * 7, totalPages: list.length * 7 });
      return ok({ items: list, page: 0, size: 20, totalElements: list.length, totalPages: 1 });
    }
    const qm = path.match(/^\/api\/v1\/questions\/([^/]+)(\/(approve|reject|request-revision|submit|archive))?$/);
    if (qm) {
      const found = findQ(qm[1]) || state.questions[0];
      if (method === 'PUT') { Object.assign(found, { content: body?.content ?? found.content, difficulty: body?.difficulty ?? found.difficulty, updatedAt: nowIso() }); return ok(found); }
      const action = qm[3];
      if (action && method === 'POST') {
        const reason = body?.reason || body?.comment || null;
        const next = { submit: 'PENDING_REVIEW', approve: 'APPROVED', reject: 'REJECTED', 'request-revision': 'NEED_REVISION', archive: 'ARCHIVED' }[action];
        found.status = next; found.updatedAt = nowIso();
        if (action === 'submit') {
          found.submittedAt = nowIso();
          notify(ids.subjectAdmin, { type: 'QUESTION_SUBMITTED', title: 'Có câu hỏi mới chờ duyệt', content: `ThS Nguyễn Minh Anh đã gửi câu hỏi “${found.content.replace(/<[^>]+>/g, '').slice(0, 50)}…”.`, referenceId: found.id, referenceType: 'QUESTION' });
        } else {
          found.reviewedBy = me.id;
          found.reviewHistory = [{ id: U(8800 + ++state.seq), action: next, actorId: me.id, reason, createdAt: nowIso() }, ...(found.reviewHistory || [])];
          const labels = { APPROVED: ['QUESTION_APPROVED', 'Câu hỏi đã được phê duyệt'], NEED_REVISION: ['QUESTION_REVISION_REQUESTED', 'Câu hỏi cần chỉnh sửa'], REJECTED: ['QUESTION_REJECTED', 'Câu hỏi bị từ chối'] }[next];
          if (labels) notify(found.createdBy, { type: labels[0], title: labels[1], content: `TS Trần Thu Hà (GV1002): ${reason || 'Nội dung chính xác, đạt yêu cầu.'}`, referenceId: found.id, referenceType: 'QUESTION' });
        }
        return ok(found);
      }
      return ok(found);
    }

    // ---- assignments
    if (path === '/api/v1/question-assignments' && method === 'POST') {
      const a = { id: U(9100 + ++state.seq), facultyId: 'CNTT', lecturerId: body?.lecturerId || ids.user, assignedBy: me.id, subjectId: body?.subjectId, chapterId: body?.chapterId, topicId: body?.topicId || null, knowledgeItemId: body?.knowledgeItemId || null, requiredQuestionCount: Number(body?.requiredQuestionCount || 0), requiredEasy: Number(body?.requiredEasy || 0), requiredMedium: Number(body?.requiredMedium || 0), requiredHard: Number(body?.requiredHard || 0), createdCount: 0, submittedCount: 0, approvedCount: 0, deadline: body?.deadline, status: 'ASSIGNED', note: body?.note || '', createdAt: nowIso() };
      state.assignments.unshift(a);
      notify(a.lecturerId, { type: 'QUESTION_ASSIGNMENT_CREATED', title: 'Bạn có công việc biên soạn mới', content: `Môn TTNT: ${a.requiredQuestionCount} câu (Dễ ${a.requiredEasy} · Trung bình ${a.requiredMedium} · Khó ${a.requiredHard}).`, referenceId: a.id, referenceType: 'ASSIGNMENT' });
      return ok(a);
    }
    if (path === '/api/v1/question-assignments') return ok(role === 'USER' ? state.assignments.filter((a) => a.lecturerId === ids.user) : state.assignments);
    if (path.startsWith('/api/v1/question-assignments/')) return ok(state.assignments.find((a) => path.includes(a.id)) || state.assignments[0]);

    // ---- matrices / exams
    if (path === '/api/v1/exam-matrices' && method === 'POST') { const m = { ...state.matrices[0], ...body, id: U(9300 + ++state.seq), createdAt: nowIso(), updatedAt: nowIso() }; state.matrices.unshift(m); return ok(m); }
    if (path === '/api/v1/exam-matrices') return ok(state.matrices);
    if (path.startsWith('/api/v1/exam-matrices/')) {
      if (path.endsWith('/validate')) return ok({ valid: true, items: [] });
      if (path.includes('/capacity')) { const n = Number(url.searchParams.get('endCode')) - Number(url.searchParams.get('startCode')) + 1; return ok({ canGenerate: true, completeUniquenessPossible: true, estimatedReuseRate: 0.0028, warning: null, shortages: [], maxVersions: 12, requestedVersions: n, feasible: true, items: [] }); }
      return ok(state.matrices.find((m) => path.includes(m.id)) || state.matrices[0]);
    }
    if (path === '/api/v1/exams/generate' && method === 'POST') {
      const start = Number(body?.startCode || 101), end = Number(body?.endCode || 104);
      const versions = []; for (let c = start; c <= end; c++) versions.push({ ...D.exams[0].versions[0], id: U(9500 + c + state.seq), versionCode: c, version: c });
      const exam = { ...D.exams[0], id: U(9400 + ++state.seq), name: body?.name || 'Đề thi mới', examCode: body?.examCode || 'DE-MOI', matrixId: body?.matrixId || state.matrices[0].id, durationMinutes: Number(body?.durationMinutes || 60), versionStartCode: start, versionEndCode: end, versions, createdAt: nowIso() };
      state.exams.unshift(exam);
      return ok(exam);
    }
    if (path === '/api/v1/exams') return ok(state.exams);
    if (/^\/api\/v1\/exams\/[^/]+\/pdf/.test(path)) return { __pdf: true };
    if (path.startsWith('/api/v1/exams/')) return ok(state.exams.find((e) => path.includes(e.id)) || state.exams[0]);

    // ---- documents / AI
    if (path === '/api/v1/documents' && method === 'POST') { const d = { ...D.documents[0], id: U(9600 + ++state.seq), title: 'Giáo trình TTNT – Chương 2 (bản có hình)', originalName: 'Giao_trinh_TTNT_C2_hinh.pdf', originalFilename: 'Giao_trinh_TTNT_C2_hinh.pdf', createdAt: nowIso() }; state.documents.unshift(d); return ok(d); }
    if (path === '/api/v1/documents') return page(state.documents);
    if (path === '/api/v1/ai/generate/questions' && method === 'POST') {
      const n = ++state.seq;
      const job = { ...D.jobs[0], id: U(9700 + n), jobId: U(9700 + n), jobCode: 'AI-' + (2500 + n), status: 'PROCESSING', progress: 10, progressPercent: 10, currentStep: 'Đang trích xuất học liệu và ảnh', generatedCount: 0, createdAt: nowIso(), startedAt: nowIso(), completedAt: null, durationSeconds: null, _doneAt: Date.now() + state.aiJobDelayMs, context: { ...D.jobs[0].context, imageMode: body?.imageMode || 'NONE', questionCount: body?.count || 4 } };
      state.jobs.unshift(job);
      return { __status: 202, ...ok({ jobId: job.jobId, status: 'PROCESSING' }, 'AI_JOB_ACCEPTED') };
    }
    if (path === '/api/v1/ai/jobs' || path === '/api/v1/admin/ai/jobs') return page(state.jobs.map(refreshJob));
    const jm = path.match(/^\/api\/v1\/(?:admin\/)?ai\/jobs\/([^/]+)(\/result)?$/);
    if (jm) {
      const job = refreshJob(state.jobs.find((j) => j.jobId === jm[1]) || state.jobs[1]);
      if (jm[2]) return ok(job.status === 'COMPLETED' ? aiResultFor(job) : null);
      if (path.startsWith('/api/v1/admin/')) return ok({ summary: job, config: job.context, result: job.status === 'COMPLETED' ? aiResultFor(job) : null });
      return ok(job);
    }
    if (path === '/api/v1/ai/system-help' && method === 'POST') {
      return ok({ answer: 'Để tạo câu hỏi bằng AI, thầy/cô làm như sau:\n1. Mở “Không gian AI” → “Tạo câu hỏi bằng AI”.\n2. Chọn tài liệu đã tải lên, môn học và chương.\n3. Chọn số câu, độ khó và nguồn ảnh minh họa (nếu cần).\n4. Bấm “Gửi tác vụ” và theo dõi tiến độ; câu hỏi AI sẽ vào trạng thái nháp để chỉnh sửa và gửi duyệt.', actions: [{ label: 'Mở Không gian AI', url: '/ai/generate' }] });
    }

    // ---- notifications
    if (path === '/api/v1/notifications') return ok(state.notifications[me.id] || []);
    if (path === '/api/v1/notifications/unread-count') return ok({ count: (state.notifications[me.id] || []).filter((n) => !n.read).length });
    if (path.endsWith('/read-all')) { (state.notifications[me.id] || []).forEach((n) => { n.read = true; }); return ok(null); }
    if (/^\/api\/v1\/notifications\/[^/]+\/read$/.test(path)) { const n = (state.notifications[me.id] || []).find((x) => path.includes(x.id)); if (n) n.read = true; return ok(n || null); }
    if (path.includes('unread-count')) return ok(0);
    if (path === '/api/v1/notifications/channels') return ok({ email: true, telegram: true });
    if (path.startsWith('/api/v1/telegram')) return ok({ linked: true, connected: true, botUsername: 'hau_exam_bot', preferences: {} });
    if (path.startsWith('/api/v1/support') || path.startsWith('/api/v1/admin/support') || path.startsWith('/api/v1/admin/contact')) return page([]);
    if (path.startsWith('/api/v1/ai/chat/conversations')) return ok([]);
    return method === 'GET' ? ok([]) : ok(null);
  };
}
module.exports = { makeRouter, sessionFor, createState, IMG_BASE };
