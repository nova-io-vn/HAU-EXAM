import assert from 'node:assert/strict'
import { createHash, randomUUID } from 'node:crypto'
import { readFile, readdir, writeFile } from 'node:fs/promises'
import { setTimeout as sleep } from 'node:timers/promises'

const gateway = 'http://localhost:8080'
const evidence = new URL('./ket-qua-pilot-rag.json', import.meta.url)
const integrationFile = new URL('../../.env.integrations.local', import.meta.url)
const demo = new URL('../../demo/', import.meta.url)
const modes = ['NO_CONTEXT', 'FULL_DOCUMENT', 'RAG', 'BM25_RAG', 'COVERAGE_RAG', 'EVIDENCE_RAG', 'AUDITED_RAG']
const runId = randomUUID().slice(0, 8)
const report = { runId, startedAt: new Date().toISOString(), suite: [], attempts: [], providerChecks: [] }

async function checkpoint() {
  await writeFile(evidence, JSON.stringify(report, null, 2) + '\n')
}

function parseSettings(file) {
  return Object.fromEntries(file.split(/\r?\n/).flatMap(line => {
    const match = /^([A-Z_]+)=(.*)$/.exec(line)
    if (!match) return []
    return [[match[1], match[2].trim().replace(/^(['"])(.*)\1$/, '$2')]]
  }))
}

async function http(path, { accessToken, method = 'GET', body, form } = {}) {
  const headers = new Headers()
  if (accessToken) headers.set('Authorization', `Bearer ${accessToken}`)
  if (body !== undefined) headers.set('Content-Type', 'application/json')
  const response = await fetch(gateway + path, {
    method,
    headers,
    body: form ?? (body === undefined ? undefined : JSON.stringify(body)),
    signal: AbortSignal.timeout(30000),
  })
  const payload = await response.json().catch(() => ({}))
  return { status: response.status, code: payload.code ?? null, data: payload.data ?? null }
}

async function call(path, options) {
  const result = await http(path, options)
  if (result.status >= 400) throw new Error(`${options?.method ?? 'GET'} ${path} HTTP ${result.status} ${result.code ?? ''}`)
  return result.data
}

const login = (lecturerCode, password) => http('/api/v1/auth/login', { method: 'POST', body: { lecturerCode, password } })
const items = value => value?.content ?? value?.items ?? value ?? []
const authorized = (session, extra) => ({ accessToken: session.accessToken, ...extra })
const post = (session, path, body) => call(path, authorized(session, { method: 'POST', body }))

async function smoke(flow, exercise) {
  try {
    await exercise()
    report.suite.push({ flow, status: 'PASS' })
  } catch (error) {
    report.suite.push({ flow, status: 'FAIL', issue: error.message })
  }
  await checkpoint()
}

async function roleSession(admin, lecturerCode, password, role, faculty) {
  const current = await login(lecturerCode, password)
  if (current.data?.role === role) return current.data
  const register = await http('/api/v1/auth/register', {
    method: 'POST',
    body: { lecturerCode, password, fullName: `Thử nghiệm ${role}`, email: `${lecturerCode.toLowerCase()}@example.test`, facultyId: faculty.code },
  })
  if (register.status < 400) {
    const pending = await login(lecturerCode, password)
    assert.equal(pending.status, 403, 'Registration must require approval')
    assert.equal(pending.code, 'ACCOUNT_PENDING_APPROVAL')
    report.suite.push({ flow: `pending approval ${role}`, status: 'PASS', http: pending.status })
  }
  let profile
  for (let index = 0; index < 12 && !profile; index += 1) {
    const users = items(await call(`/api/v1/users?keyword=${encodeURIComponent(lecturerCode)}`, authorized(admin)))
    profile = users.find(user => user.lecturerCode?.toUpperCase() === lecturerCode.toUpperCase())
    if (!profile) await sleep(900)
  }
  assert.ok(profile?.id, `Local test profile was not created for ${role}`)
  await post(admin, `/api/v1/users/${profile.id}/approve`, { facultyId: faculty.code, role })
  await sleep(1600)
  const activated = await login(lecturerCode, password)
  assert.equal(activated.data?.role, role, `Unexpected role after approval (HTTP ${activated.status})`)
  return activated.data
}

async function generate(user, mode, task) {
  const started = performance.now()
  const attempt = { contextMode: mode, requestedItems: task.count, status: 'NOT_SUBMITTED' }
  try {
    const queued = await post(user, '/api/v1/ai/generate/questions', {
      ...task,
      documentId: mode === 'NO_CONTEXT' ? null : task.documentId,
      contextMode: mode,
    })
    attempt.jobId = queued.jobId
    for (let check = 0; check < 45; check += 1) {
      const detail = await call(`/api/v1/ai/jobs/${queued.jobId}`, authorized(user))
      const status = detail.summary?.status ?? detail.status
      if (['COMPLETED', 'FAILED', 'CANCELLED'].includes(status)) {
        attempt.status = status
        attempt.errorCode = detail.errorCode ?? detail.summary?.errorCode ?? null
        attempt.trace = detail.generationTrace ?? null
        if (status === 'COMPLETED') {
          const response = detail.result ?? await call(`/api/v1/ai/jobs/${queued.jobId}/result`, authorized(user))
          const candidates = Array.isArray(response) ? response : response?.questions
          attempt.candidateCount = Array.isArray(candidates) ? candidates.length : null
          attempt.candidates = candidates ?? null
        }
        break
      }
      await sleep(2000)
    }
    if (attempt.status === 'NOT_SUBMITTED') attempt.status = 'TIMED_OUT'
  } catch (error) {
    attempt.status = 'FAILED'
    attempt.error = error instanceof Error ? error.message : 'Unexpected local error'
  }
  attempt.observedWaitMs = Math.round(performance.now() - started)
  return attempt
}

async function verifyIntegrations(admin, config) {
  const put = (path, body) => call(path, authorized(admin, { method: 'PUT', body }))
  if (config.SMTP_APP_PASSWORD) {
    await smoke('SMTP settings and test delivery', async () => {
      const path = '/api/v1/admin/email-settings'
      const saved = await call(path, authorized(admin))
      const next = await put(path, {
        smtpHost: config.SMTP_HOST || saved.smtpHost,
        smtpPort: Number(config.SMTP_PORT || saved.smtpPort),
        smtpUsername: config.SMTP_USERNAME || saved.smtpUsername,
        smtpPassword: config.SMTP_APP_PASSWORD,
        fromEmail: config.SMTP_FROM_EMAIL || saved.fromEmail,
        fromName: config.SMTP_FROM_NAME || saved.fromName,
        security: config.SMTP_SECURITY?.toUpperCase() || saved.security,
        enabled: config.SMTP_ENABLED ? /^true$/i.test(config.SMTP_ENABLED) : saved.enabled,
      })
      assert.equal(next.passwordConfigured, true)
      if (config.SMTP_TEST_RECIPIENT) await post(admin, `${path}/test`, { recipient: config.SMTP_TEST_RECIPIENT })
    })
  }
  if (config.VERCEL_TOKEN) {
    await smoke('Vercel Analytics settings and connection', async () => {
      await put('/api/v1/admin/platform/vercel-analytics', {
        projectId: config.VERCEL_PROJECT_ID, teamId: config.VERCEL_TEAM_ID, token: config.VERCEL_TOKEN,
      })
      const result = await post(admin, '/api/v1/admin/analytics/test', {})
      assert.equal(result.status, 'WORKING')
    })
  }
  if (config.CLOUDINARY_API_SECRET) {
    await smoke('Cloudinary settings', async () => {
      const saved = await put('/api/v1/admin/platform/cloudinary', {
        cloudName: config.CLOUDINARY_CLOUD_NAME, apiKey: config.CLOUDINARY_API_KEY, apiSecret: config.CLOUDINARY_API_SECRET,
      })
      assert.equal(saved.apiSecretConfigured, true)
    })
  }
  if (config.TELEGRAM_BOT_TOKEN) {
    await smoke('Telegram settings and bot verification', async () => {
      await put('/api/v1/admin/telegram', {
        botUsername: config.TELEGRAM_BOT_USERNAME, botToken: config.TELEGRAM_BOT_TOKEN, enabled: true,
      })
      const result = await post(admin, '/api/v1/admin/telegram/test', {})
      assert.equal(result.configured, true)
    })
  }
}

try {
  const credentials = process.env.HAU_LOCAL_TEST_PASSWORD
  assert.ok(credentials, 'Set HAU_LOCAL_TEST_PASSWORD for the local role accounts')
  const adminCode = process.env.HAU_LOCAL_ADMIN_CODE ?? 'SYSAMIN'
  const adminLogin = await login(adminCode, credentials)
  assert.equal(adminLogin.data?.role, 'SYSTEM_ADMIN', `Local system admin login failed (HTTP ${adminLogin.status}, ${adminLogin.code})`)
  const admin = adminLogin.data
  const faculties = items(await call('/api/v1/public/faculties'))
  const faculty = faculties.find(entry => entry.code === 'CNTT') ?? await post(admin, '/api/v1/faculties', {
    code: 'CNTT', name: 'Công nghệ thông tin – Dữ liệu thử nghiệm', active: true,
  })
  const subjectAdmin = await roleSession(admin, 'A130124', credentials, 'SUBJECT_ADMIN', faculty)
  const user = await roleSession(admin, 'C130124', credentials, 'USER', faculty)
  for (const session of [admin, subjectAdmin, user]) {
    const probe = await http('/api/v1/admin/ai-settings', authorized(session))
    assert.equal(probe.status, session.role === 'SYSTEM_ADMIN' ? 200 : 403)
    report.suite.push({ flow: `AI settings permissions ${session.role}`, status: 'PASS', http: probe.status })
  }
  const subject = await post(subjectAdmin, '/api/v1/subjects', {
    code: `RAG-${runId}`, name: 'Lịch sử Đảng – học liệu thử nghiệm RAG', managingFacultyId: faculty.code,
  })
  await post(subjectAdmin, `/api/v1/subjects/${subject.id}/lecturers`, { userId: user.userId })
  const chapter = await post(subjectAdmin, '/api/v1/chapters', {
    subjectId: subject.id, code: 'C01', name: 'Cách mạng Tháng Tám', ordinal: 1,
  })
  await smoke('Assignment, draft question, review and exam PDF', async () => {
    const assignment = await post(subjectAdmin, '/api/v1/question-assignments', {
      subjectId: subject.id, chapterId: chapter.id, lecturerId: user.userId,
      requiredQuestionCount: 1, requiredEasy: 0, requiredMedium: 1, requiredHard: 0,
      deadline: new Date(Date.now() + 604800000).toISOString().slice(0, 10),
      note: 'Tác vụ thử nghiệm local',
    })
    await call(`/api/v1/question-assignments/${assignment.id}`, authorized(user))
    const draft = await post(user, '/api/v1/questions', {
      facultyId: faculty.code, subjectId: subject.id, chapterId: chapter.id, assignmentId: assignment.id,
      content: 'Hội nghị toàn quốc của Đảng tháng 8 năm 1945 diễn ra ở đâu?',
      type: 'SINGLE_CHOICE', difficulty: 'MEDIUM',
      options: ['Tân Trào', 'Pác Bó', 'Bến Tre', 'Huế'].map((content, index) => ({
        content, label: 'ABCD'[index], correct: index === 0, sortOrder: index,
      })),
    })
    await post(user, `/api/v1/questions/${draft.id}/submit`)
    const denied = await http(`/api/v1/questions/${draft.id}/approve`, authorized(user, { method: 'POST' }))
    assert.equal(denied.status, 403)
    await post(subjectAdmin, `/api/v1/questions/${draft.id}/approve`)
    const updated = await call(`/api/v1/question-assignments/${assignment.id}`, authorized(user))
    assert.equal(updated.progress.approved, 1)
    const matrix = await post(subjectAdmin, '/api/v1/exam-matrices', {
      name: `Ma trận thử ${runId}`, subjectId: subject.id, facultyId: faculty.code, totalQuestions: 1,
      rules: [{ chapterId: chapter.id, difficulty: 'MEDIUM', questionCount: 1 }],
    })
    const exam = await post(subjectAdmin, '/api/v1/exams/generate', {
      name: 'Đề thi thử local', examCode: `QA-${runId}`, durationMinutes: 15, matrixId: matrix.id,
      startCode: 1, endCode: 1,
    })
    const pdf = await fetch(`${gateway}/api/v1/exams/${exam.id}/pdf`, {
      headers: { Authorization: `Bearer ${subjectAdmin.accessToken}` }, signal: AbortSignal.timeout(30000),
    })
    assert.equal(pdf.status, 200)
    assert.ok(pdf.headers.get('content-type')?.includes('application/pdf'))
    assert.equal(Buffer.from(await pdf.arrayBuffer()).subarray(0, 5).toString(), '%PDF-')
  })
  await smoke('Direct chat and persisted notification read', async () => {
    const content = `Tin nhắn kiểm thử local ${runId}`
    const conversation = await post(admin, '/api/v1/support/conversations', {
      subject: 'Trao đổi thử nghiệm', content, recipientUserId: user.userId,
    })
    const history = items(await call(`/api/v1/support/conversations/${conversation.id}/messages`, authorized(user)))
    assert.equal(history.filter(message => message.content === content).length, 1)
    const notifications = await call('/api/v1/notifications', authorized(user))
    if (notifications.length > 0) {
      const marked = await post(user, `/api/v1/notifications/${notifications[0].id}/read`)
      assert.equal(marked.read, true)
    }
  })
  const filename = (await readdir(demo)).find(name => name.endsWith('.docx'))
  assert.ok(filename, 'Vietnamese source document missing from demo directory')
  const content = await readFile(new URL(encodeURIComponent(filename), demo))
  const form = new FormData()
  form.append('file', new Blob([content], { type: 'application/vnd.openxmlformats-officedocument.wordprocessingml.document' }), filename)
  const uploaded = await call('/api/v1/documents', authorized(user, { method: 'POST', form }))
  report.source = { filename, sha256: createHash('sha256').update(content).digest('hex') }
  report.task = {
    subjectId: subject.id, chapterId: chapter.id, count: 1, language: 'VI', difficulty: 'MEDIUM',
    description: 'Hội nghị toàn quốc ở Tân Trào và Cách mạng Tháng Tám năm 1945.',
    retrievalQuery: 'Hội nghị toàn quốc ở Tân Trào; Tổng khởi nghĩa tháng Tám năm 1945',
    chunkSize: 500, chunkOverlap: 80, retrievalTopK: 3,
  }
  const cfg = parseSettings(await readFile(integrationFile, 'utf8'))
  const settingsPath = '/api/v1/admin/ai-settings'
  const original = await call(settingsPath, authorized(admin))
  const options = await call(`${settingsPath}/options`, authorized(admin))
  const providers = ['GEMINI', 'OPENAI']
  if (cfg.AI_PROVIDER_TO_ACTIVATE === 'GEMINI') providers.reverse()
  for (const provider of providers) {
    const key = cfg[`${provider}_API_KEY`]
    const model = process.env[`HAU_PILOT_${provider}_MODEL`] || cfg[`${provider}_MODEL`]
      || (provider === 'GEMINI' ? 'gemini-2.5-flash' : 'gpt-4.1-mini')
    if (!key) {
      report.providerChecks.push({ provider, model, status: 'NO_TEST_KEY' })
      continue
    }
    if (!options.some(option => option.provider === provider && option.models.includes(model))) {
      report.providerChecks.push({ provider, status: 'UNSUPPORTED_MODEL_IN_CONFIG' })
      continue
    }
    const saved = await http(settingsPath, authorized(admin, { method: 'PUT', body: {
      provider, model, apiKey: key, persona: original.persona, personaInstructions: original.personaInstructions,
    } }))
    if (saved.status >= 400) {
      report.providerChecks.push({ provider, model, status: 'SAVE_FAILED', http: saved.status, errorCode: saved.code })
      continue
    }
    const check = await post(admin, `${settingsPath}/test`, {})
    report.providerChecks.push({ provider, model, status: check.status, errorCode: check.lastErrorCode })
    await checkpoint()
    if (check.status !== 'WORKING') continue
    for (const mode of modes) {
      const attempt = await generate(user, mode, { ...report.task, documentId: uploaded.id })
      report.attempts.push({ provider, model, ...attempt })
      await checkpoint()
      console.log(`${provider} ${mode} ${attempt.status}`)
    }
  }
  if (process.env.HAU_PILOT_SKIP_INTEGRATIONS !== 'true') await verifyIntegrations(admin, cfg)
  report.finishedAt = new Date().toISOString()
} catch (error) {
  report.blocked = error instanceof Error ? error.message : 'Unexpected local error'
  process.exitCode = 1
} finally {
  await checkpoint()
}
