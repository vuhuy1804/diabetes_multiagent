import { test, expect } from '@playwright/test';

const features = { gender: 'Female', age: 44, hypertension: 0, heart_disease: 0, smoking_history: 'never', bmi: 27.32, HbA1c_level: 5.7, blood_glucose_level: 140 };
async function setup(page, options = {}) {
  const calls = [], errors = [];
  page.on('pageerror', e => errors.push(e.message));
  page.on('console', message => { if (message.type() === 'error' && !/Failed to load resource: net::ERR_FAILED|Failed to load resource: the server responded with a status of (400|404|409|429|503)/.test(message.text())) errors.push(message.text()); });
  await page.route('**/api/**', async route => {
    const path = new URL(route.request().url()).pathname, body = route.request().postDataJSON();
    calls.push({ path, body, headers: route.request().headers() });
    if (path === '/api/health') return route.fulfill({ json: { status: 'ok', integrations: {} } });
    if (path === '/api/chat/conversations') return route.fulfill({ status: 201, json: { status: 'ok', payload: { conversation_id: 'cid', conversation_token: 'secret', revision: 0 } } });
    if (path === '/api/chat/reset') return route.fulfill({ status: options.resetError || 200, json: options.resetError ? { status: 'error' } : { status: 'ok', payload: { reset: true } } });
    if (path === '/api/report/generate') return route.fulfill({ json: { request_id: 'report-mock-1', agent: 'coordinator', status: 'ok', payload: { workflow_status: 'completed', report_ready: true, steps: [], report: { report_kind: 'educational_evidence_grounded_not_diagnosis', text: 'Báo cáo mock từ đường API report cũ.', sections: { prediction: { dataset_label: 0, model_score_class_1: 0.2 }, knowledge: {} } } } } });
    if (path === '/api/chat') {
      if (options.networkOnce && calls.filter(c => c.path === path).length === 1) return route.abort('failed');
      if (options.delay) await new Promise(r => setTimeout(r, options.delay));
      if (options.sendError) return route.fulfill({ status: options.sendError, json: { status: 'error' } });
      return route.fulfill({ json: { status: 'ok', payload: { answer: options.answer || '**Kiến thức**\n\n- Nội dung\n\n| Cột | Giá trị |\n| --- | --- |\n| A | B |\n\n<script>window.hacked=1</script>\n[Nguy hiểm](javascript:alert(1))', conversation_id: 'cid', client_message_id: body.client_message_id, revision: body.expected_revision + 1, grounding_status: 'grounded_kg', knowledge_status: 'evidence', availability_status: 'degraded', generation_method: options.filtered ? 'llm' : 'deterministic_fallback', warnings: options.filtered ? ['generation_filtered'] : ['consent_required'], agent_trace: options.singleExplanation ? [{ agent: 'explanation', status: 'ok', duration_ms: 12 }] : [{ agent: 'kg_rag', status: 'ok', duration_ms: 12 }], sources: [{ support_id: 's1', fact_id: 'f1', agent: 'kg_rag', origin_request_id: 'r1', source: { title: 'Nguồn kiểm thử', publisher: 'Tổ chức', url: 'https://example.org/evidence' } }, { source: { title: 'Nguồn không an toàn', url: 'javascript:alert(1)' } }], patient_summary: options.confirmation ? features : {}, missing_features: [], missing_information: [], subject_id: 'subject-1', patient_revision: 1, confirmation_required: !!options.confirmation, confirmation: options.confirmation ? { token: 'nonce', subject_id: 'subject-1', patient_revision: 1, expires_at_utc: new Date(Date.now() + (options.expired ? -1000 : 300000)).toISOString() } : null, agent_results: {} } } });
    }
    return route.fulfill({ status: 500, json: { status: 'error' } });
  });
  await page.goto('/');
  return { calls, errors };
}
const input = page => page.getByRole('textbox', { name: 'Tin nhắn cho GlycoMAS' });
async function send(page, message = 'Câu hỏi thử') { await input(page).fill(message); await input(page).press('Enter'); await expect(page.getByRole('article', { name: 'GlycoMAS', exact: true }).first()).toBeVisible(); }

test('empty suggestions use real API; safe Markdown, provenance, trace, degraded, privacy', async ({ page }) => {
  const { calls, errors } = await setup(page);
  await expect(page.getByRole('checkbox')).not.toBeChecked();
  await page.getByRole('button', { name: 'Bệnh tiểu đường là gì?' }).click();
  await expect(page.getByRole('table')).toBeVisible();
  await expect(page.getByText('Chế độ hạn chế', { exact: true })).toBeVisible();
  await page.getByText('Nguồn tham khảo (2)').click();
  await expect(page.getByRole('link', { name: 'Mở nguồn HTTPS' })).toHaveAttribute('href', 'https://example.org/evidence');
  await expect(page.locator('a[href^="javascript:"]')).toHaveCount(0);
  await page.getByText('Hoạt động Agent (1)').click(); await expect(page.getByText('Truy xuất KG · Hoàn tất · 12 ms')).toBeVisible();
  expect(await page.evaluate(() => window.hacked)).toBeUndefined();
  expect(calls.find(c => c.path === '/api/chat/conversations').body.external_llm_consent).toBe(false);
  expect(calls.find(c => c.path === '/api/chat').headers['x-conversation-token']).toBe('secret');
  expect(await page.evaluate(() => [localStorage.length, sessionStorage.length])).toEqual([0, 0]); expect(errors).toEqual([]);
});
test('Enter/ShiftEnter/IME, pending and double-click guard', async ({ page }) => {
  const { calls } = await setup(page, { delay: 200 });
  await input(page).fill('Dòng một'); await input(page).press('Shift+Enter'); expect(await input(page).inputValue()).toContain('\n');
  await input(page).dispatchEvent('compositionstart'); await input(page).press('Enter'); expect(calls.filter(c => c.path === '/api/chat')).toHaveLength(0);
  await input(page).dispatchEvent('compositionend'); await input(page).press('Enter');
  await expect(input(page)).toBeDisabled(); await expect(page.getByRole('button', { name: 'Gửi tin nhắn', exact: true })).toBeDisabled();
  await expect(input(page)).toBeEnabled(); expect(calls.filter(c => c.path === '/api/chat')).toHaveLength(1);
});
test('consent actions, confirmation exact snapshot, revision and subject switch', async ({ page }) => {
  const { calls } = await setup(page, { confirmation: true });
  await page.getByRole('checkbox').check(); await send(page);
  expect(calls.find(c => c.path === '/api/chat/conversations').body.synthetic_data_only).toBe(true);
  const panel = page.getByRole('complementary', { name: 'Ngữ cảnh bệnh nhân giả lập' });
  await expect(panel.locator('dd')).toHaveCount(8); await expect(panel.getByText('27.32 kg/m²')).toBeVisible();
  await page.getByRole('button', { name: 'Xác nhận phân tích', exact: true }).click(); await expect(input(page)).toBeEnabled();
  expect(calls.filter(c => c.path === '/api/chat')[1].body.action).toEqual({ type: 'confirm_assessment', confirmation_token: 'nonce' });
  await page.getByRole('checkbox').click(); await expect(page.getByRole('checkbox')).not.toBeChecked(); await expect(input(page)).toBeEnabled();
  expect(calls.filter(c => c.path === '/api/chat')[2].body.action.granted).toBe(false);
  await page.getByRole('button', { name: 'Đổi chủ thể' }).click(); await expect(input(page)).toBeEnabled();
  expect(calls.filter(c => c.path === '/api/chat')[3].body.action.type).toBe('switch_subject');
});
test('expired confirmation disabled and never auto-submitted', async ({ page }) => {
  const { calls } = await setup(page, { confirmation: true, expired: true }); await send(page);
  await expect(page.getByRole('button', { name: 'Xác nhận phân tích', exact: true })).toBeDisabled(); expect(calls.filter(c => c.path === '/api/chat')).toHaveLength(1);
});
test('new chat reset confirms before clearing; cancellation keeps messages', async ({ page }) => {
  const { calls } = await setup(page); await send(page);
  await page.getByRole('button', { name: 'Cuộc trò chuyện mới' }).click(); await page.getByRole('button', { name: 'Giữ hội thoại' }).click();
  await expect(page.getByRole('article', { name: 'Bạn', exact: true })).toHaveCount(1);
  await page.getByRole('button', { name: 'Cuộc trò chuyện mới' }).click(); await page.getByRole('button', { name: 'Xác nhận tạo mới' }).click();
  await expect(page.getByRole('article')).toHaveCount(0); expect(calls.find(c => c.path === '/api/chat/reset').body.expected_revision).toBe(1);
});
test('reset 409 retains transcript', async ({ page }) => {
  await setup(page, { resetError: 409 }); await send(page); await page.getByRole('button', { name: 'Cuộc trò chuyện mới' }).click(); await page.getByRole('button', { name: 'Xác nhận tạo mới' }).click();
  await expect(page.getByRole('alert')).toContainText('revision'); await expect(page.getByRole('article', { name: 'Bạn', exact: true })).toHaveCount(1);
});
test('404 unavailable is recoverable without claiming server erasure', async ({ page }) => {
  await setup(page, { sendError: 404 }); await input(page).fill('Q'); await input(page).press('Enter'); await expect(page.getByRole('alert')).toContainText('hết hạn');
  await page.getByRole('button', { name: 'Cuộc trò chuyện mới' }).click(); await page.getByRole('button', { name: 'Xác nhận tạo mới' }).click();
  await expect(page.getByText(/chưa xác nhận máy chủ đã xoá/)).toBeVisible(); await expect(input(page)).toBeEnabled();
});
test('report form state independent and transcript survives mode changes, responsive screenshot', async ({ page }) => {
  const { errors } = await setup(page); await send(page);
  await page.getByRole('button', { name: 'Phân tích dữ liệu & báo cáo' }).click();
  const age = page.locator('#field-age'); await age.fill('52');
  await page.getByRole('button', { name: 'Hội thoại đa Agent' }).click(); await expect(page.getByRole('article', { name: 'Bạn', exact: true })).toHaveCount(1);
  await page.getByRole('button', { name: 'Phân tích dữ liệu & báo cáo' }).click(); await expect(age).toHaveValue('52');
  await page.getByRole('button', { name: 'Hội thoại đa Agent' }).click();
  await page.screenshot({ path: '../outputs/phase4-chat-desktop.png', fullPage: true });
  await page.setViewportSize({ width: 390, height: 844 }); expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
  await page.screenshot({ path: '../outputs/phase4-chat-mobile.png', fullPage: true }); expect(errors).toEqual([]);
});
test('autoscroll follows bottom but preserves older reading position', async ({ page }) => {
  await setup(page, { answer: Array.from({ length: 60 }, (_, i) => `Đoạn ${i}. Nội dung mô phỏng.`).join('\n\n') }); await send(page);
  const log = page.getByRole('log');
  expect(await log.evaluate(e => e.scrollHeight - e.scrollTop - e.clientHeight)).toBeLessThan(100);
  await log.evaluate(e => { e.scrollTop = 0; e.dispatchEvent(new Event('scroll')); });
  await send(page, 'Lượt thứ hai'); expect(await log.evaluate(e => e.scrollTop)).toBe(0);
});

test('network uncertainty retries exact body with no duplicate bubble', async ({ page }) => {
  const { calls } = await setup(page, { networkOnce: true });
  await input(page).fill('Nội dung giả lập'); await input(page).press('Enter'); await expect(page.getByRole('alert')).toContainText('Chưa biết máy chủ');
  await page.getByRole('button', { name: 'Thử lại nguyên yêu cầu' }).click(); await expect(input(page)).toBeEnabled();
  const turns = calls.filter(c => c.path === '/api/chat'); expect(turns).toHaveLength(2); expect(turns[0].body).toEqual(turns[1].body);
  await expect(page.getByRole('article', { name: 'Bạn', exact: true })).toHaveCount(1);
});
test('report legacy request and result survive switching without transferring to chat', async ({ page }) => {
  const { calls, errors } = await setup(page);
  await page.getByRole('button', { name: 'Phân tích dữ liệu & báo cáo' }).click();
  await page.getByRole('button', { name: 'Nạp mẫu' }).click(); await page.getByRole('button', { name: 'Tạo báo cáo' }).click();
  await expect(page.getByRole('heading', { name: 'Báo cáo tham khảo' })).toBeVisible();
  const call = calls.find(c => c.path === '/api/report/generate'); expect(Object.keys(call.body.features)).toHaveLength(8); expect(call.body.features.age).toBe(44);
  await page.getByRole('button', { name: 'Hội thoại đa Agent' }).click(); await expect(page.getByRole('article')).toHaveCount(0);
  await page.getByRole('button', { name: 'Phân tích dữ liệu & báo cáo' }).click(); await expect(page.getByRole('heading', { name: 'Báo cáo tham khảo' })).toBeVisible(); expect(errors).toEqual([]);
});
test('pending creation and turn suppress synchronous button double click and reset', async ({ page }) => {
  const { calls } = await setup(page, { delay: 250 }); await input(page).fill('Q');
  await page.getByRole('button', { name: 'Gửi tin nhắn', exact: true }).evaluate(button => { button.click(); button.click(); });
  await expect(page.getByRole('button', { name: 'Cuộc trò chuyện mới' })).toBeDisabled(); await expect(input(page)).toBeEnabled();
  expect(calls.filter(c => c.path === '/api/chat')).toHaveLength(1);
});
for (const code of [400, 409, 429, 503]) test(`HTTP ${code} keeps revision and truthful error`, async ({ page }) => {
  const { calls } = await setup(page, { sendError: code }); await input(page).fill('Q'); await input(page).press('Enter'); await expect(page.getByRole('alert')).toBeVisible();
  expect(calls.filter(c => c.path === '/api/chat')).toHaveLength(1); await expect(page.getByText(/Revision hội thoại 0/)).toBeVisible(); await expect(page.getByRole('article', { name: 'GlycoMAS', exact: true })).toHaveCount(0);
});

test('one Explanation trace shows actual name/status/method instead of a bare list marker', async ({ page }) => {
  const { errors } = await setup(page, { singleExplanation: true }); await send(page);
  await page.getByText('Hoạt động Agent (1)').click();
  const row = page.locator('.chat-agent-trace li');
  await expect(row).toContainText('Giải thích'); await expect(row).toContainText('Hoàn tất');
  await expect(row).toContainText('Phản hồi dự phòng theo quy tắc'); await expect(row).toContainText('12 ms');
  await expect(row.locator('.chat-agent-name')).toBeVisible();
  expect(await row.locator('.chat-agent-name').evaluate(e => getComputedStyle(e).visibility)).toBe('visible');
  await page.screenshot({ path: '../outputs/phase45-single-trace.png', fullPage: true }); expect(errors).toEqual([]);
});

test('filtered LLM answer is distinguished from fully accepted generation and fallback', async ({ page }) => {
  await setup(page, { singleExplanation: true, filtered: true }); await send(page);
  await expect(page.getByText('Sinh bằng LLM · Đã lọc nội dung', { exact: true })).toBeVisible();
  await expect(page.getByText('Một phần phản hồi không đạt kiểm tra và đã được loại bỏ')).toBeVisible();
  await page.getByText('Hoạt động Agent (1)').click(); await expect(page.locator('.chat-agent-trace li')).toContainText('Đã lọc nội dung');
});
