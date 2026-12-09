import { readFile, writeFile } from 'node:fs/promises'
import { join, resolve } from 'node:path'
import { tmpdir } from 'node:os'
import { setTimeout as wait } from 'node:timers/promises'

const config = Object.fromEntries((await readFile(new URL('../../.env.integrations.local', import.meta.url), 'utf8'))
  .split(/\r?\n/).flatMap(line => {
    const match = /^([A-Z0-9_]+)=(.*)$/.exec(line)
    return match ? [[match[1], match[2].trim().replace(/^(['"])(.*)\1$/, '$2')]] : []
  }))
const source = JSON.parse(await readFile(process.argv[2] || join(tmpdir(), 'hau-rag-15', 'contexts.json'), 'utf8'))
const output = process.argv[3] ? resolve(process.argv[3]) : new URL('./ket-qua-doi-chung-rag.json', import.meta.url)
const report = { started: new Date().toISOString(), execution: 'repository context selector and direct provider requests', attempts: [] }
const providers = [
  { name: 'OPENAI', model: 'gpt-4.1-mini', input: 0.40, cached: 0.10, output: 1.60 },
  { name: 'GEMINI', model: 'gemini-3.1-flash-lite' },
]
const wanted = 3
const instruction = `Tạo đúng 3 câu hỏi trắc nghiệm bằng tiếng Việt ở mức MEDIUM cho giảng viên. Mỗi câu phải có đúng bốn phương án phân biệt, một đáp án đúng duy nhất và giải thích ngắn. Câu hỏi cần bám yêu cầu và có thể đọc độc lập. Nếu có nguồn, dùng các đoạn nguồn làm căn cứ. Nếu thiếu nguồn thì dựa vào kiến thức của bạn. Chỉ trả JSON dạng {"questions":[{"question":"...","options":[{"label":"A","content":"..."},{"label":"B","content":"..."},{"label":"C","content":"..."},{"label":"D","content":"..."}],"correctAnswer":"A","difficulty":"MEDIUM","explanation":"..."}]}.`
const normalize = value => String(value ?? '').normalize('NFC').replace(/\s+/gu, ' ').trim().toLocaleLowerCase('vi')

function structurallyValid(item) {
  const options = item?.options ?? []
  return Boolean(normalize(item?.question) && normalize(item?.explanation) && item?.difficulty === 'MEDIUM'
    && options.length === 4 && options.every(option => normalize(option.content))
    && options.map(option => option.label).sort().join('') === 'ABCD'
    && new Set(options.map(option => normalize(option.content))).size === 4
    && ['A', 'B', 'C', 'D'].includes(item.correctAnswer))
}

function checkEvidence(item, context) {
  const quote = normalize(item?.evidenceQuote)
  const exactQuote = quote.length >= 20 && context.split(/\[SOURCE_CHUNK_\d+ score=[^\]]+\]\n/).slice(1).some(passage => normalize(passage).includes(quote))
  const rationales = item?.optionRationales ?? []
  const allRationales = Array.isArray(rationales) && rationales.map(x => x.label).sort().join('') === 'ABCD' && rationales.every(x => normalize(x.reason))
  return { exactQuote, allRationales }
}

async function trial(provider, item) {
  const { name, model } = provider
  const isGemini = name === 'GEMINI'
  const evidence = item.mode === 'EVIDENCE_RAG'
  const formula = item.task.startsWith('math-') ? ' Mỗi câu phải là bài tính có dữ kiện cụ thể và thể hiện công thức đã dùng trong lời giải bằng ký hiệu toán.' : ''
  const prompt = `${instruction}${formula}\n${evidence ? source.evidenceInstructions : ''}\nYêu cầu nội dung: ${item.query}\nHọc liệu:\n${item.context || '(không cung cấp)'}`
  const result = { provider: name, model, task: item.task, contextMode: item.mode, requested: wanted, trace: item.trace, retries: 0 }
  const start = performance.now()
  const url = isGemini
    ? 'https://generativelanguage.googleapis.com/v1beta/models/' + model + ':generateContent'
    : 'https://api.openai.com/v1/chat/completions'
  const headers = { 'Content-Type': 'application/json', ...(isGemini ? { 'x-goog-api-key': config.GEMINI_API_KEY } : { Authorization: 'Bearer ' + config.OPENAI_API_KEY }) }
  const payload = isGemini
    ? { contents: [{ parts: [{ text: prompt }] }], generationConfig: { temperature: 0.2, maxOutputTokens: 2400, responseMimeType: 'application/json', thinkingConfig: { thinkingBudget: 0 } } }
    : { model, messages: [{ role: 'user', content: prompt }], temperature: 0.2, max_completion_tokens: 2400, response_format: { type: 'json_object' } }
  try {
    let response
    for (;;) {
      response = await fetch(url, { method: 'POST', headers, body: JSON.stringify(payload), signal: AbortSignal.timeout(65000) })
      if (response.status !== 429 || result.retries > 0) break
      result.retries++
      await response.body.cancel()
      await wait(9000)
    }
    result.http = response.status
    const body = await response.json()
    if (!response.ok) {
      result.status = 'HTTP_ERROR'
      result.errorCode = body.error?.status || body.error?.code
    } else {
      result.actualModel = isGemini ? body.modelVersion : body.model
      result.finishReason = isGemini ? body.candidates?.[0]?.finishReason : body.choices?.[0]?.finish_reason
      const usage = isGemini ? body.usageMetadata : body.usage
      result.tokens = isGemini ? {
        input: usage?.promptTokenCount, cached: usage?.cachedContentTokenCount ?? 0,
        output: (usage?.candidatesTokenCount ?? 0) + (usage?.thoughtsTokenCount ?? 0),
      } : { input: usage?.prompt_tokens, cached: usage?.prompt_tokens_details?.cached_tokens ?? 0, output: usage?.completion_tokens }
      const { input, cached, output } = result.tokens
      if (!isGemini && Number.isFinite(input) && Number.isFinite(output)) {
        result.estimatedUsd = ((input-cached) * provider.input + cached * provider.cached + output * provider.output) / 1e6
      }
      const content = isGemini ? body.candidates?.[0]?.content?.parts?.filter(part => !part.thought).map(part => part.text).join('') : body.choices?.[0]?.message?.content
      const parsed = JSON.parse(content ?? '')
      result.candidates = Array.isArray(parsed.questions) ? parsed.questions : []
      result.checks = result.candidates.map(candidate => ({
        valid: structurallyValid(candidate), ...(evidence && checkEvidence(candidate, item.context)),
      }))
      result.status = result.candidates.length ? 'RETURNED' : 'EMPTY'
    }
  } catch (error) {
    result.status = result.http === 200 ? 'INVALID_JSON' : 'NETWORK_ERROR'
    result.errorCode = error.name
  }
  result.waitMs = Math.round(performance.now() - start)
  return result
}

for (const provider of providers) {
  if (!config[provider.name + '_API_KEY']) throw new Error('Missing key for ' + provider.name)
}
for (const [index, item] of source.cases.entries()) {
  const batch = await Promise.all(providers.map(provider => trial(provider, item)))
  report.attempts.push(...batch)
  console.log(index + 1, item.task, item.mode, batch.map(x => x.provider + ':' + x.status + ':' + (x.candidates?.length ?? 0)).join(' '))
  await writeFile(output, JSON.stringify(report, null, 2) + '\n')
}
report.finished = new Date().toISOString()
await writeFile(output, JSON.stringify(report, null, 2) + '\n')
