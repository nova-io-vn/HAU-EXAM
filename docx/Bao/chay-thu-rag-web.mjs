import assert from 'node:assert/strict'
import { createHash, randomUUID } from 'node:crypto'
import { readFile, readdir, writeFile } from 'node:fs/promises'
import { setTimeout as pause } from 'node:timers/promises'

const origin = 'https://api.nova.io.vn'
const output = new URL('./ket-qua-rag-web.json', import.meta.url)
const run = randomUUID().slice(0, 8)
const results = { run, site: 'https://exam.nova.io.vn', started: new Date().toISOString(), attempts: [], configuration: [] }
const settingsPath = '/api/v1/admin/ai-settings'
const models = [['GEMINI', 'gemini-3.1-flash-lite'], ['OPENAI', 'gpt-4.1-mini']]
const modes = ['NO_CONTEXT', 'FULL_DOCUMENT', 'BM25_RAG', 'COVERAGE_RAG', 'EVIDENCE_RAG']
const tasks = [
  ['history-tan-trao', 'Hội nghị toàn quốc của Đảng ở Tân Trào; chủ trương tổng khởi nghĩa trước khi quân Đồng minh vào Đông Dương', 'history'],
  ['history-dong-khoi', 'Phong trào Đồng khởi; Hội nghị Trung ương lần thứ 15; sự kiện tại Bến Tre', 'history'],
  ['cache', 'Cache-aside; hết hạn TTL và vô hiệu hóa dữ liệu cũ', 'notes'],
  ['queue', 'RabbitMQ; xác nhận xử lý và xử lý trùng thông điệp', 'notes'],
]
const notes = `Học liệu thực nghiệm do nhóm biên soạn: bộ nhớ đệm và truyền thông điệp.

Trong cache-aside, ứng dụng đọc bộ nhớ đệm trước. Nếu không có giá trị, ứng dụng đọc từ cơ sở dữ liệu, trả kết quả và điền lại bộ nhớ đệm. Cơ sở dữ liệu là nguồn dữ liệu chính. Nếu ghi vào cơ sở dữ liệu thành công, ứng dụng có thể xóa mục cache tương ứng để lượt đọc sau lấy giá trị mới. Hết hạn theo TTL giới hạn thời gian một mục tồn tại; TTL không thay cho việc vô hiệu hóa sau khi cập nhật. Khi nhiều yêu cầu cùng đọc một khóa vừa hết hạn, các lượt đọc có thể đồng thời truy vấn cơ sở dữ liệu. Điều phối tải lại có thể giảm tình huống đó.

Trong RabbitMQ, producer gửi thông điệp tới exchange. Binding xác định quan hệ định tuyến tới queue. Consumer nhận thông điệp từ queue. Với xác nhận thủ công, consumer gửi ACK sau khi xử lý và lưu kết quả thành công. Nếu kết nối bị ngắt trước ACK, thông điệp có thể được phát lại. Vì thế, thao tác ghi nghiệp vụ cần có tính lũy đẳng. Ví dụ, một định danh sự kiện đã xử lý có thể được lưu cùng giao dịch cập nhật dữ liệu để việc nhận lại không ghi thêm bản ghi. DLQ lưu thông điệp bị loại khỏi hàng đợi chính theo cấu hình. Khả năng vào DLQ không đồng nghĩa với việc thử lại vô hạn.

Giới hạn tần suất yêu cầu sử dụng cửa sổ thời gian hoặc cơ chế token bucket. Một token được tiêu thụ khi tiếp nhận yêu cầu. Dung lượng tối đa giới hạn mức dồn dập có thể chấp nhận ngay. Tốc độ bổ sung token quyết định tốc độ lâu dài. Giới hạn theo tài khoản và theo địa chỉ kết nối phục vụ các phạm vi khác nhau. Các hệ thống có nhiều máy chủ có thể chia sẻ trạng thái giới hạn trong Redis.

Trong mô hình dữ liệu quan hệ, khóa chính định danh duy nhất từng dòng. Khóa ngoại đảm bảo bản ghi tham chiếu tồn tại trong bảng đích. Một giao dịch gom nhiều thao tác thành một đơn vị thực thi. Tính nguyên tử yêu cầu tất cả thay đổi trong giao dịch được ghi hoặc toàn bộ bị hoàn tác. Chỉ mục có thể tăng tốc truy vấn đọc và làm phát sinh chi phí khi ghi. Dữ liệu được đọc theo điều kiện có thể kết hợp nhiều chỉ mục tùy kế hoạch truy vấn.`

const save = () => writeFile(output, JSON.stringify(results, null, 2) + '\n')
const settings = Object.fromEntries((await readFile(new URL('../../.env.integrations.local', import.meta.url), 'utf8')).split(/\r?\n/).flatMap(line => {
  const entry = /^\s*([A-Z0-9_]+)\s*=\s*(.*?)\s*$/.exec(line)
  return entry ? [[entry[1], entry[2].replace(/^(['"])(.*)\1$/, '$2')]] : []
}))
const password = process.env.HAU_WEB_BENCH_PASSWORD
assert.ok(password, 'Missing HAU_WEB_BENCH_PASSWORD')

async function api(path, token, payload, method = payload === undefined ? 'GET' : 'POST') {
  const form = payload instanceof FormData
  const res = await fetch(origin + path, {
    method,
    headers: { ...(token && { Authorization: 'Bearer ' + token }), ...(payload !== undefined && !form && { 'Content-Type': 'application/json' }) },
    body: form ? payload : payload === undefined ? undefined : JSON.stringify(payload),
    signal: AbortSignal.timeout(35000),
  })
  const data = await res.json().catch(() => ({}))
  if (!res.ok || data.success === false) throw new Error(`${method} ${path} HTTP ${res.status} ${data.code || ''}`)
  return data.data
}

async function login(lecturerCode, role) {
  const result = await api('/api/v1/auth/login', null, { lecturerCode, password })
  assert.equal(result.role, role)
  return result
}

async function upload(token, filename, contents, type) {
  const form = new FormData()
  form.append('file', new Blob([contents], { type }), filename)
  const uploaded = await api('/api/v1/documents', token, form)
  return { id: uploaded.id, filename, sha256: createHash('sha256').update(contents).digest('hex') }
}

async function configure(admin, provider, model, original) {
  const key = settings[provider + '_API_KEY']
  assert.ok(key, `Missing supplied ${provider} credential`)
  await api(settingsPath, admin, { provider, model, apiKey: key, persona: original.persona, personaInstructions: original.personaInstructions }, 'PUT')
  const outcome = await api(settingsPath + '/test', admin, {})
  results.configuration.push({ provider, model, status: outcome.status, error: outcome.lastErrorCode })
  await save()
  return outcome.status === 'WORKING'
}

async function job(user, provider, model, task, mode, base, source) {
  const attempt = { task: task[0], contextMode: mode, provider, model, requested: 3, status: 'NOT_SUBMITTED' }
  const start = performance.now()
  try {
    const queued = await api('/api/v1/ai/generate/questions', user, {
      ...base, count: attempt.requested, difficulty: 'MEDIUM', language: 'VI', includeImages: false,
      description: 'Soạn câu hỏi kiến thức tiếng Việt, mỗi câu có bốn lựa chọn và một đáp án đúng. Chủ đề: ' + task[1],
      retrievalQuery: task[1], contextMode: mode, documentId: mode === 'NO_CONTEXT' ? null : source.id,
      chunkSize: 100, chunkOverlap: 15, retrievalTopK: 2,
    })
    attempt.jobId = queued.jobId
    attempt.status = 'TIMED_OUT'
    for (let check = 0; check < 75; check++) {
      const detail = await api('/api/v1/ai/jobs/' + attempt.jobId, user)
      const status = detail.summary?.status ?? detail.status
      if (['COMPLETED', 'FAILED', 'CANCELLED'].includes(status)) {
        attempt.status = status
        attempt.trace = detail.generationTrace ?? null
        attempt.errorCode = detail.errorCode ?? detail.summary?.errorCode ?? null
        if (status === 'COMPLETED') {
          const data = detail.result ?? await api('/api/v1/ai/jobs/' + attempt.jobId + '/result', user)
          attempt.candidates = Array.isArray(data) ? data : data?.questions ?? []
        }
        break
      }
      await pause(2000)
    }
  } catch (failure) {
    attempt.status = 'HTTP_OR_COLLECTION_ERROR'
    attempt.error = failure.message
  }
  attempt.waitMs = Math.round(performance.now() - start)
  console.log(provider, task[0], mode, attempt.status, attempt.candidates?.length ?? 0)
  return attempt
}

let admin
let original
let configured = false
try {
  const adminAccount = await login('SYSADMIN', 'SYSTEM_ADMIN')
  await pause(1800)
  const subjectAdmin = await login('A130124', 'SUBJECT_ADMIN')
  await pause(1800)
  const lecturer = await login('C130124', 'USER')
  admin = adminAccount.accessToken
  original = await api(settingsPath, admin)
  results.initial = { provider: original.provider, model: original.model, status: original.status }
  assert.ok(settings[original.provider + '_API_KEY'], 'Cannot reapply the original provider after the comparison')
  assert.equal(original.apiKeyConfigured, false, 'An existing production key should be preserved')
  const options = await api(settingsPath + '/options', admin)
  assert.ok(models.every(([p,m]) => options.some(o => o.provider === p && o.models.includes(m))))
  const faculty = subjectAdmin.facultyId ?? JSON.parse(Buffer.from(subjectAdmin.accessToken.split('.')[1], 'base64url')).facultyId
  assert.ok(faculty, 'Subject admin does not have a faculty')
  const subject = await api('/api/v1/subjects', subjectAdmin.accessToken, { code: 'RAG-' + run, name: 'Thực nghiệm RAG ' + run, managingFacultyId: faculty })
  results.subjectId = subject.id
  await api(`/api/v1/subjects/${subject.id}/lecturers`, subjectAdmin.accessToken, { userId: lecturer.userId })
  const chapter = await api('/api/v1/chapters', subjectAdmin.accessToken, { subjectId: subject.id, code: 'C01', name: 'Học liệu đối chiếu', ordinal: 1 })
  const demo = new URL('../../demo/', import.meta.url)
  const historyName = (await readdir(demo)).find(name => name.endsWith('.docx'))
  const history = await readFile(new URL(encodeURIComponent(historyName), demo))
  const sources = {
    history: await upload(lecturer.accessToken, `RAG-${run}-${historyName}`, history, 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'),
    notes: await upload(lecturer.accessToken, `RAG-${run}-he-thong.txt`, Buffer.from(notes), 'text/plain'),
  }
  results.sources = sources
  results.taskQueries = tasks.map(([id, query, source]) => ({ id, query, source }))
  results.design = { modes, questionsPerJob: 3, chunkSize: 100, chunkOverlap: 15, topK: 2 }
  await save()
  for (const [provider, model] of models) {
    configured = true
    if (!await configure(admin, provider, model, original)) continue
    for (const mode of modes) {
      for (let offset = 0; offset < tasks.length; offset += 2) {
        const group = await Promise.all(tasks.slice(offset, offset + 2).map(task =>
          job(lecturer.accessToken, provider, model, task, mode, { subjectId: subject.id, chapterId: chapter.id }, sources[task[2]]),
        ))
        results.attempts.push(...group)
        await save()
      }
      if (results.attempts.slice(-4).every(x => x.status === 'HTTP_OR_COLLECTION_ERROR')) break
    }
  }
} catch (failure) {
  results.blocker = failure.message
  console.error(results.blocker)
  process.exitCode = 1
} finally {
  if (configured) {
    try {
      results.reappliedOriginalProviderModel = await configure(admin, original.provider, original.model, original)
    } catch (failure) {
      results.restoreError = failure.message
      process.exitCode = 1
    }
  }
  results.finished = new Date().toISOString()
  await save()
}
