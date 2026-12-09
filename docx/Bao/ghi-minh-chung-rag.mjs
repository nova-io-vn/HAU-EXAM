import assert from 'node:assert/strict'
import { createRequire } from 'node:module'
import { readFile, unlink } from 'node:fs/promises'
import { fileURLToPath } from 'node:url'

const require = createRequire(new URL('../../hau-exam/package.json', import.meta.url))
const { chromium } = require('playwright')
const out = new URL('./', import.meta.url)
const data = JSON.parse(await readFile(new URL('./ket-qua-pilot-rag.json', out), 'utf8'))
const completed = data.attempts.filter(attempt => attempt.status === 'COMPLETED')
const chosen = completed.find(attempt => attempt.provider === 'OPENAI' && attempt.contextMode === 'AUDITED_RAG') ?? completed[0]
assert.ok(chosen, 'A completed local AI job is required for the evidence')
assert.ok(process.env.HAU_LOCAL_TEST_PASSWORD, 'A local test password is required')

const browser = await chromium.launch()
try {
  const login = await browser.newContext()
  const signIn = await login.newPage()
  await signIn.goto('http://localhost:3000/login')
  await signIn.getByLabel('Mã giảng viên').fill('C130124')
  await signIn.getByLabel('Mật khẩu', { exact: true }).fill(process.env.HAU_LOCAL_TEST_PASSWORD)
  await signIn.getByRole('button', { name: 'Đăng nhập hệ thống' }).click()
  await signIn.waitForURL('**/dashboard')
  const skip = signIn.getByRole('button', { name: 'Bỏ qua', exact: true })
  if (await skip.isVisible()) await skip.click()
  const storageState = await login.storageState()
  await login.close()

  const recorded = await browser.newContext({
    storageState, viewport: { width: 1440, height: 900 },
    recordVideo: { dir: fileURLToPath(out), size: { width: 1440, height: 900 } },
  })
  const page = await recorded.newPage()
  const video = page.video()
  try {
    await page.goto('http://localhost:3000/dashboard')
    await page.getByRole('navigation', { name: 'Điều hướng chính' }).or(page.locator('aside.sidebar')).first().waitFor()
    const dismiss = page.getByRole('button', { name: 'Bỏ qua', exact: true })
    if (await dismiss.isVisible()) await dismiss.click()
    await page.evaluate(path => {
      window.history.pushState(null, '', path)
      window.dispatchEvent(new PopStateEvent('popstate'))
    }, `/ai/jobs/${chosen.jobId}`)
    await page.getByText('Dấu vết thực nghiệm RAG', { exact: true }).click({ timeout: 20000 })
    const trace = page.getByText('Phương pháp truy xuất', { exact: true }).first()
    await trace.waitFor({ timeout: 20000 })
    await trace.scrollIntoViewIfNeeded()
    await page.locator('.ai-job-panel').screenshot({ path: fileURLToPath(new URL('minh-chung-rag.png', out)) })
    await page.waitForTimeout(3000)
    const result = page.locator('article.question-preview').first()
    if (await result.count()) await result.scrollIntoViewIfNeeded()
    await page.waitForTimeout(3000)
  } catch (error) {
    console.error('Evidence page:', new URL(page.url()).pathname)
    console.error('Evidence page headings:', await page.getByRole('heading').allTextContents())
    console.error('Evidence page alerts:', await page.getByRole('alert').allTextContents())
    throw error
  } finally {
    await recorded.close()
  }
  await video.saveAs(fileURLToPath(new URL('minh-chung-rag.webm', out)))
  await unlink(await video.path())
} finally {
  await browser.close()
}
