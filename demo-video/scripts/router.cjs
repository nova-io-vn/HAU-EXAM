const D = require('./data.cjs');
const { ok, page, ids, people } = D;
const enc = (v) => Buffer.from(JSON.stringify(v)).toString('base64url');

function sessionFor(role) {
  const me = role === 'USER' ? people[ids.user] : role === 'SUBJECT_ADMIN' ? people[ids.subjectAdmin] : people[ids.sysAdmin];
  const token = `${enc({ alg: 'none' })}.${enc({ sub: me.id, lecturerCode: me.lecturerCode, role, facultyId: me.facultyId })}.sig`;
  return { me, session: { userId: me.id, lecturerCode: me.lecturerCode, role, currentUser: { id: me.id, lecturerCode: me.lecturerCode, role, facultyId: me.facultyId }, facultyId: me.facultyId, accessToken: token, accessTokenExpiresAt: '2099-01-01T00:00:00Z', refreshTokenExpiresAt: '2099-01-01T00:00:00Z' } };
}

function makeRouter(state) {
  return function route(method, path, url, body) {
    const role = state.role;
    const { me, session } = sessionFor(role);
    const q = (k) => url.searchParams.get(k);
    if (path === '/api/v1/auth/web/refresh') return state.signedIn ? ok(session) : { __status: 401, success: false, code: 'INVALID_REFRESH_TOKEN', data: null };
    if (path === '/api/v1/auth/web/login') { state.signedIn = true; return ok(session, 'LOGIN_SUCCESS'); }
    if (path === '/api/v1/auth/web/logout') { state.signedIn = false; return ok(null); }
    if (path === '/api/v1/public/system-branding') return ok({ systemName: 'HAU EXAM', shortName: 'HAU EXAM', logoUrl: null, faviconUrl: null });
    if (path === '/api/v1/users/me/onboarding') return ok({ role, versionCompleted: 99, completedAt: D.ago(100) });
    if (path === '/api/v1/users/me') return ok(me);
    if (path.startsWith('/api/v1/users/me/directory')) return ok(Object.values(people));
    if (path === '/api/v1/users/me/chat-contacts') return ok([]);
    if (path === '/api/v1/public/faculties' || path === '/api/v1/faculties' || path === '/api/v1/admin/faculties') return page(D.faculties);
    if (/^\/api\/v1\/(admin\/)?faculties\/[^/]+$/.test(path)) return ok(D.faculties[0]);
    if (path === '/api/v1/users') {
      let list = Object.values(people).filter(p => p.role !== 'SYSTEM_ADMIN');
      if (q('status')) list = list.filter(p => p.status === q('status'));
      return page(list);
    }
    if (path === '/api/v1/presence/online-count') return ok({ count: 27, onlineCount: 27 });
    if (path === '/api/v1/presence/online-users') return ok({ userIds: [ids.user, ids.subjectAdmin, ids.lect2, ids.lect3] });
    if (path === '/api/v1/admin/analytics/traffic') return ok({ configured: true, today: { visitors: 184, pageviews: 1240 }, lastSevenDays: { visitors: 1320, pageviews: 9875 }, monthToDate: { visitors: 2460, pageviews: 18420 } });
    if (path.startsWith('/api/v1/admin/platform')) return ok({ configured: true, tokenConfigured: true, cloudName: 'hau-exam', status: 'WORKING' });
    if (path === '/api/v1/subjects') return D.subjects;
    if (path === '/api/v1/chapters') return D.chapters.filter(c => !q('subjectId') || c.subjectId === q('subjectId'));
    if (path === '/api/v1/topics') return D.topics.filter(t => !q('chapterId') || t.chapterId === q('chapterId'));
    if (path === '/api/v1/knowledge-items') return D.knowledgeItems.filter(k => !q('topicId') || k.topicId === q('topicId'));
    if (/\/api\/v1\/subjects\/[^/]+\/lecturers$/.test(path)) return [people[ids.user], people[ids.lect2]];
    if (/\/api\/v1\/subjects\/[^/]+\/eligible-lecturers$/.test(path)) return [];
    if (path === '/api/v1/textbook-structures') return [];
    if (path.startsWith('/api/v1/coverage/subjects/')) return ok(D.coverage);
    if (path === '/api/v1/questions/statistics') { const s = (st) => D.questions.filter(x => x.status === st).length; return ok({ total: 128, draft: 12, pendingReview: 9 + s('x'), approved: 96, needRevision: 6, rejected: 5 }); }
    if (path === '/api/v1/questions' || path === '/api/v1/questions/approved') {
      let list = D.questions;
      if (path.endsWith('approved')) list = list.filter(x => x.status === 'APPROVED');
      if (q('status')) list = list.filter(x => x.status === q('status'));
      if (q('difficulty')) list = list.filter(x => x.difficulty === q('difficulty'));
      if (q('size') === '1') return ok({ items: list.slice(0, 1), page: 0, size: 1, totalElements: list.length * 7, totalPages: list.length * 7 });
      return ok({ items: list, page: 0, size: 20, totalElements: list.length, totalPages: 1 });
    }
    const qm = path.match(/^\/api\/v1\/questions\/([^/]+)(\/(approve|reject|request-revision|submit))?$/);
    if (qm) { const found = D.questions.find(x => x.id === qm[1]) || D.questions[0]; if (qm[3] === 'approve') return ok({ ...found, status: 'APPROVED' }); if (qm[3] === 'submit') return ok({ ...found, status: 'PENDING_REVIEW' }); return ok(found); }
    if (path === '/api/v1/question-assignments') return ok(role === 'USER' ? D.assignments.filter(a => a.lecturerId === ids.user) : D.assignments);
    if (path.startsWith('/api/v1/question-assignments/')) return ok(D.assignments[0]);
    if (path === '/api/v1/exam-matrices') return ok(D.matrices);
    if (path.startsWith('/api/v1/exam-matrices/')) {
      if (path.endsWith('/validate')) return ok({ valid: true, items: [] });
      if (path.includes('/capacity')) return ok({ maxVersions: 12, requestedVersions: 4, feasible: true, items: [] });
      return ok(D.matrices[0]);
    }
    if (path === '/api/v1/exams') return ok(D.exams);
    if (path.startsWith('/api/v1/exams/')) return ok(D.exams[0]);
    if (path === '/api/v1/documents') return page(D.documents);
    if (path === '/api/v1/ai/jobs' || path === '/api/v1/admin/ai/jobs') return page(D.jobs);
    if (/^\/api\/v1\/ai\/jobs\/[^/]+\/result$/.test(path)) return ok(D.aiResult);
    if (/^\/api\/v1\/ai\/jobs\/[^/]+$/.test(path)) return ok(D.jobs[1]);
    if (/^\/api\/v1\/admin\/ai\/jobs\/[^/]+$/.test(path)) return ok({ summary: D.jobs[1], config: D.jobs[1].context, result: D.aiResult });
    if (path === '/api/v1/ai/generate/questions') return { __status: 202, ...ok({ jobId: D.jobs[0].jobId, status: 'PROCESSING' }, 'AI_JOB_ACCEPTED') };
    if (path === '/api/v1/notifications') return ok(page(D.notifications).data);
    if (path === '/api/v1/notifications/unread-count') return ok(2);
    if (path.includes('unread-count')) return ok(0);
    if (path === '/api/v1/notifications/channels') return ok({ email: true, telegram: true });
    if (path.startsWith('/api/v1/telegram')) return ok({ linked: true, connected: true, botUsername: 'hau_exam_bot', preferences: {} });
    if (path.startsWith('/api/v1/support') || path.startsWith('/api/v1/admin/support') || path.startsWith('/api/v1/admin/contact')) return page([]);
    if (path.startsWith('/api/v1/ai/chat/conversations')) return ok([]);
    return method === 'GET' ? ok([]) : ok(null);
  };
}
module.exports = { makeRouter, sessionFor };
