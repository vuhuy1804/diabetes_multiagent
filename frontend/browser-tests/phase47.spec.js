import { test, expect } from '@playwright/test';
import { DEMO_FORM } from '../src/lib/patient.js';

const fixture = 'http://127.0.0.1:5017';
const browserErrors = new WeakMap();
const input = page => page.getByRole('textbox', { name: 'Tin nhắn cho GlycoMAS' });
async function configure(request, data) {
  const response = await request.post(fixture + '/__test__/configure', { data });
  expect(response.ok()).toBe(true);
}
async function ready(page) {
  await page.goto('/');
  await expect(input(page)).toBeEnabled();
}
async function send(page, text) {
  const before = await page.locator('.chat-message.assistant').count();
  await input(page).fill(text);
  await page.getByRole('button', { name: 'Gửi tin nhắn', exact: true }).click();
  await expect(page.locator('.chat-message.assistant')).toHaveCount(before + 1);
  await expect(input(page)).toBeEnabled();
  return page.locator('.chat-message.assistant').last();
}
async function metrics(request) { return (await request.get(fixture + '/__test__/metrics')).json(); }

test('revision original messages persist verbatim without confirmation through actual SQLite, reload, restart and resume', async ({ page, request, context }, testInfo) => {
  await configure(request, { mode: 'phase51', enabled: false });
  await context.grantPermissions(['clipboard-read', 'clipboard-write']);
  await ready(page);
  await expect(page.locator('.chat-shell input[type=checkbox]')).toHaveCount(0);
  const wires = [];
  const originals = ['Thầy Quế có nên đi khám tiểu đường không?', 'Thầy Quế 60 tuổi, chưa có triệu chứng.', 'Thầy chưa từng xét nghiệm đường huyết.'];
  for (const text of originals) {
    const response = page.waitForResponse(r => new URL(r.url()).pathname === '/api/chat' && r.ok());
    await send(page, text); const wire = (await (await response).json()).payload; wires.push(wire);
    expect(wire.user_message_display).toBe(text);
    expect(await page.locator('.chat-user-text').last().textContent()).toBe(text);
  }
  expect(new Set(wires.map(p => p.subject_id)).size).toBe(1);
  expect(wires[1].patient_summary.age).toBe(60);
  expect(wires[1].answer).not.toContain('có triệu chứng gì');
  expect(await page.locator('.chat-user-text').allTextContents()).toEqual(originals);
  await expect(page.locator('.chat-message.assistant').last().locator('.chat-subject-label')).toHaveText('Về Thầy Quế');
  const cid = wires[0].conversation_id;
  const persisted = await (await request.get(fixture + '/__test__/persisted/' + cid)).json();
  expect(persisted.user_messages).toEqual(originals);
  expect(persisted.state_user_history).toEqual(originals);
  const answer = page.locator('.chat-message.assistant').last();
  await answer.getByText('Hoạt động Agent (2)', { exact: true }).click();
  const trace = answer.locator('.chat-agent-trace');
  await expect(trace.locator('li')).toHaveCount(2);
  await trace.evaluate(element => { const range = document.createRange(); range.selectNodeContents(element); const selection = getSelection(); selection.removeAllRanges(); selection.addRange(range); });
  await page.keyboard.press('Control+c');
  expect(await page.evaluate(() => navigator.clipboard.readText())).toContain('Tổng hợp phản hồi');
  await page.screenshot({ path: testInfo.outputPath('revision-original-trace.png'), fullPage: true });
  await page.reload(); await expect(input(page)).toBeEnabled();
  expect(await page.locator('.chat-user-text').allTextContents()).toEqual(originals);
  await expect(page.locator('.chat-message.assistant').last().locator('.chat-subject-label')).toHaveText('Về Thầy Quế');
  await expect(page.locator('.chat-patient')).toContainText('60');
  await page.locator('.chat-message.assistant').last().getByText('Hoạt động Agent (2)', { exact: true }).click();
  await expect(page.locator('.chat-message.assistant').last().locator('.chat-agent-trace')).toContainText('Tổng hợp phản hồi');
  expect((await metrics(request)).mock_generation_calls).toBe(0);
  await configure(request, { restart_factory: true });
  await page.reload(); await expect(input(page)).toBeEnabled();
  expect(await page.locator('.chat-user-text').allTextContents()).toEqual(originals);
  const restored = await (await request.get(fixture + '/__test__/persisted/' + cid)).json();
  expect(restored.user_messages).toEqual(originals);
  await testInfo.attach('original-message-persistence', { body: JSON.stringify({ originals, persisted, restored,
    same_subject: new Set(wires.map(p => p.subject_id)).size === 1, gemini_calls: 0 }, null, 2), contentType: 'application/json' });
  await page.screenshot({ path: testInfo.outputPath('revision-reloaded-originals.png'), fullPage: true });
});

test('revision original text escapes HTML and Markdown label injection without display opt-in', async ({ page, request }) => {
  await configure(request, { mode: 'phase51', enabled: false }); await ready(page);
  const text = 'Thầy Quế 60 tuổi <img src=x onerror="window.hotfixInjected=1"> [nhãn](javascript:alert(1))';
  await send(page, text);
  await expect(page.locator('.chat-user-text').last()).toHaveText(text);
  await expect(page.locator('.chat-user-text img, .chat-user-text a, .chat-user-text script')).toHaveCount(0);
  expect(await page.evaluate(() => window.hotfixInjected)).toBeUndefined();
});

test('revision exact whitespace and Vietnamese text survive actual API SQLite and browser reload', async ({ page, request }, testInfo) => {
  await configure(request, { mode: 'phase51', enabled: false }); await ready(page);
  const text = '  Thầy Quế, 60 tuổi.\n\t Chưa có triệu chứng!  \n';
  const sent = page.waitForRequest(r => new URL(r.url()).pathname === '/api/chat' && r.method() === 'POST');
  const reply = page.waitForResponse(r => new URL(r.url()).pathname === '/api/chat' && r.ok());
  await send(page, text);
  expect((await sent).postDataJSON().message).toBe(text);
  expect(await page.locator('.chat-user-text').last().textContent()).toBe(text);
  const cid = (await (await reply).json()).payload.conversation_id;
  const persisted = await (await request.get(fixture + '/__test__/persisted/' + cid)).json();
  expect(persisted.user_messages).toEqual([text]);
  await page.reload(); await expect(input(page)).toBeEnabled();
  expect(await page.locator('.chat-user-text').last().textContent()).toBe(text);
  await testInfo.attach('exact-whitespace-persistence', { body: JSON.stringify({ submitted: text, persisted,
    reloaded_dom: await page.locator('.chat-user-text').last().textContent() }, null, 2), contentType: 'application/json' });
});

test('revision two named subjects preserve original names and separate context after reload', async ({ page, request }) => {
  await configure(request, { mode: 'phase51', enabled: true }); await ready(page);
  const originals = ['Thầy Quế 60 tuổi, chưa có triệu chứng.', 'Cô Lan 40 tuổi, hay khát nước.', 'Thầy chưa từng xét nghiệm đường huyết.'];
  const wires = [];
  for (const text of originals) {
    const response = page.waitForResponse(r => new URL(r.url()).pathname === '/api/chat' && r.ok());
    await send(page, text); wires.push((await (await response).json()).payload);
  }
  expect(wires[0].subject_id).not.toBe(wires[1].subject_id);
  expect(wires[0].subject_id).toBe(wires[2].subject_id);
  expect(wires[2].patient_summary.age).toBe(60);
  await page.reload(); await expect(input(page)).toBeEnabled();
  expect(await page.locator('.chat-user-text').allTextContents()).toEqual(originals);
  await expect(page.locator('.chat-subject-label').last()).toHaveText('Về Thầy Quế');
  expect((await metrics(request)).identifiers_leaked).toBe(false);
});

test('phase51 I/A actual Flask composed seven turns, citations and provenance after restore', async ({ page, request }, testInfo) => {
  await configure(request, { mode: 'phase51' });
  await ready(page);
  const turns = ['Tôi có nên đi khám tiểu đường không?', 'Tôi năm nay 60 tuổi.',
    'Gần đây tôi thường xuyên khát nước và đi tiểu nhiều.', 'Tiểu đường type 2 là gì?',
    'HbA1c là gì?', 'Vậy với trường hợp của tôi thì có nên đi khám không?', 'Tôi chưa từng xét nghiệm HbA1c.'];
  for (let i = 0; i < turns.length; i++) {
    const waiting = page.waitForResponse(response => new URL(response.url()).pathname === '/api/chat' && response.ok());
    const answer = await send(page, turns[i]);
    const wire = (await (await waiting).json()).payload;
    expect(wire.warnings).not.toContain('composition_validation_failed');
    expect(wire.segment_origins.length).toBe(wire.segments.length);
    expect(wire.content_origin.validated_llm_segments).toBeGreaterThan(0);
    expect(wire.retrieval_summary.used_count).toBe(wire.sources.length);
    const questions = wire.segments.filter(segment => segment.text.endsWith('?'));
    if (questions.length) expect(wire.segments.at(-1).text).toBe(questions.at(-1).text);
    if (i === 0 || i === 5) expect(wire.segments[0].text).toContain('đi khám');
    if (i === 6) {
      expect(wire.answer).not.toContain('60 tuổi');
      await expect(answer.locator('.chat-markdown')).toContainText('chưa từng xét nghiệm HbA1c');
    }
    expect(wire.segments.filter(segment => /nên.*đi khám/.test(segment.text)).length).toBeLessThanOrEqual(1);
  }
  const calls = (await metrics(request)).mock_generation_calls;
  await page.reload(); await expect(input(page)).toBeEnabled();
  const last = page.locator('.chat-message.assistant').last();
  await last.getByText('Nguồn tham khảo (2)', { exact: true }).click();
  await expect(last.getByRole('link', { name: 'Mở nguồn HTTPS' })).toHaveCount(2);
  await last.getByText('Hoạt động Agent (2)', { exact: true }).click();
  await expect(last.locator('.chat-agent-trace')).toContainText('Tổng hợp phản hồi');
  await expect(page.locator('.chat-patient')).toContainText('60');
  expect((await metrics(request)).mock_generation_calls).toBe(calls);
  await page.screenshot({ path: testInfo.outputPath('phase51-composed-restored.png'), fullPage: true });
});

test('phase51 I fallback composition when backend LLM disabled', async ({ page, request }) => {
  await configure(request, { mode: 'phase51', enabled: false });
  await ready(page);
  let wire;
  page.on('response', async response => { if (new URL(response.url()).pathname === '/api/chat' && response.ok()) wire = (await response.json()).payload; });
  const answer = await send(page, 'Tôi có nên đi khám tiểu đường không?');
  expect(wire.generation_method).toBe('deterministic_fallback');
  expect(wire.content_origin.validated_llm_segments).toBe(0);
  expect(wire.segments[0].text).toContain('đi khám');
  await expect(answer.locator('.chat-markdown')).toContainText('đánh giá trực tiếp');
  expect((await metrics(request)).mock_generation_calls).toBe(0);
});

test('refinement K/A seven-turn actual Flask and bundled KG, metadata and restored trace', async ({ page, request }, testInfo) => {
  await configure(request, { mode: 'refine_filtered' });
  await ready(page);
  const turns = ['Tôi có nên đi khám tiểu đường không?', 'Tôi năm nay 60 tuổi.',
    'Gần đây tôi thường xuyên khát nước và đi tiểu nhiều.', 'Tiểu đường type 2 là gì?',
    'HbA1c là gì?', 'Vậy với trường hợp của tôi thì có nên đi khám không?', 'Tôi chưa từng xét nghiệm HbA1c.'];
  const wires = [];
  for (let index = 0; index < turns.length; index++) {
    const waiting = page.waitForResponse(response => new URL(response.url()).pathname === '/api/chat' && response.ok());
    const answer = await send(page, turns[index]);
    const wire = (await (await waiting).json()).payload; wires.push(wire);
    expect(wire.answer).not.toContain('chắc chắn mắc');
    expect(wire.retrieval_summary.selected_count).toBeGreaterThan(0);
    expect(wire.retrieval_summary.used_count).toBeGreaterThan(0);
    if (![3, 4].includes(index)) {
      expect(wire.answer).not.toContain('người này');
      await expect(answer.locator('.chat-markdown')).toContainText('khám');
      expect(wire.grounding_status).toBe('mixed');
    }
    if (index >= 1) expect(wire.patient_summary.age).toBe(60);
  }
  const last = page.locator('.chat-message.assistant').last();
  await expect(last.locator('.chat-markdown')).toContainText('chưa từng xét nghiệm HbA1c');
  await expect(last.locator('.chat-markdown')).toContainText('ba tháng');
  await last.getByText('Hoạt động Agent (2)', { exact: true }).click();
  await expect(last.locator('.chat-agent-trace')).toContainText('Tổng hợp phản hồi');
  expect(wires[6].agent_trace[0].action).toBe('retrieve_knowledge');
  const generations = (await metrics(request)).mock_generation_calls;
  await page.reload(); await expect(input(page)).toBeEnabled();
  const restored = page.locator('.chat-message.assistant').last();
  await restored.getByText('Hoạt động Agent (2)', { exact: true }).click();
  await expect(restored.locator('.chat-agent-trace')).toContainText('Tổng hợp phản hồi');
  await expect(page.locator('.chat-patient')).toContainText('60');
  expect((await metrics(request)).mock_generation_calls).toBe(generations);
  await page.screenshot({ path: testInfo.outputPath('seven-turn-clinical-restored.png'), fullPage: true });
});

test('refinement K trace native selection copy and clipboard contain labels', async ({ page, context }) => {
  await context.grantPermissions(['clipboard-read', 'clipboard-write']);
  await ready(page);
  const answer = await send(page, 'Tiểu đường type 2 là gì?');
  const detail = answer.locator('.chat-agent-trace');
  await expect(detail).not.toBeVisible();
  await answer.getByText('Hoạt động Agent (2)', { exact: true }).click();
  await expect(detail).toBeVisible();
  await detail.evaluate(element => {
    const range = document.createRange(); range.selectNodeContents(element);
    const selection = getSelection(); selection.removeAllRanges(); selection.addRange(range);
  });
  await page.keyboard.press('Control+C');
  const copied = await page.evaluate(() => navigator.clipboard.readText());
  expect(copied).toContain('Truy xuất KG');
  expect(copied).toContain('Giải thích');
  expect(copied).toContain('Tổng hợp phản hồi');
});

test.beforeEach(async ({ request, page }) => {
  const errors = []; browserErrors.set(page, errors);
  page.on('pageerror', error => errors.push(error.message));
  page.on('console', message => { if (message.type() === 'error' && !/Failed to load resource: (net::ERR_FAILED|the server responded with a status of (400|401|404|409|429|503))/.test(message.text())) errors.push(message.text()); });
  await configure(request, { mode: 'normal', enabled: true, delay: 0, storage_failure: false,
    restart_factory: true, reset_calls: true });
});
test.afterEach(async ({ request, page }) => {
  const m = await metrics(request);
  expect(m.gemini_generation_requests).toBe(0); expect(m.gemini_token_count_requests).toBe(0);
  expect(m.identifiers_leaked).toBe(false);
  expect(browserErrors.get(page)).toEqual([]);
});

test('A/L direct definition, real JSON trace, CSS/DOM/copy text and sources', async ({ page, request }, testInfo) => {
  const consoleErrors = []; page.on('pageerror', error => consoleErrors.push(error.message));
  let wire;
  page.on('response', async response => { if (new URL(response.url()).pathname === '/api/chat' && response.ok()) wire = await response.json(); });
  await ready(page);
  await expect(page.locator('.chat-shell input[type=checkbox]')).toHaveCount(0);
  const answer = await send(page, 'Tiểu đường type 2 là gì?');
  await expect(answer.locator('.chat-markdown')).toContainText('Type 2 liên quan');
  expect(wire.payload.agent_trace.map(row => row.agent)).toEqual(['kg_rag', 'explanation']);
  await answer.getByText('Hoạt động Agent (2)', { exact: true }).click();
  const rows = answer.locator('.chat-agent-trace li'); await expect(rows).toHaveCount(2);
  for (const row of await rows.all()) {
    await expect(row).toContainText('Hoàn tất');
    expect(await row.innerText()).not.toMatch(/^\s*\d*[.\s]*$/);
    expect(await row.locator('.chat-agent-name').evaluate(element => {
      const css = getComputedStyle(element), box = element.getBoundingClientRect();
      return css.visibility === 'visible' && css.opacity !== '0' && box.width > 0 && box.height > 0;
    })).toBe(true);
  }
  const copied = await answer.locator('.chat-agent-trace').evaluate(element => {
    const range = document.createRange(); range.selectNodeContents(element);
    const selection = getSelection(); selection.removeAllRanges(); selection.addRange(range);
    const text = selection.toString(); selection.removeAllRanges(); return text;
  });
  expect(copied).toContain('Truy xuất KG'); expect(copied).toContain('Giải thích');
  await answer.getByText('Nguồn tham khảo (1)', { exact: true }).click();
  await expect(answer.getByRole('link', { name: 'Mở nguồn HTTPS' })).toHaveAttribute('href', 'https://example.org/f05');
  expect(consoleErrors).toEqual([]);
  const beforeRestore = (await metrics(request)).mock_generation_calls;
  await page.reload(); await expect(input(page)).toBeEnabled();
  await expect(page.locator('.chat-historical')).toHaveCount(2);
  await page.locator('.chat-message.assistant').getByText('Hoạt động Agent (2)', { exact: true }).click();
  await expect(page.locator('.chat-agent-trace li').first()).toContainText('Truy xuất KG');
  await page.locator('.chat-message.assistant').getByText('Nguồn tham khảo (1)', { exact: true }).click();
  await expect(page.locator('.chat-message.assistant').getByRole('link', { name: 'Mở nguồn HTTPS' })).toHaveAttribute('href', 'https://example.org/f05');
  expect((await metrics(request)).mock_generation_calls).toBe(beforeRestore);
  await page.screenshot({ path: testInfo.outputPath('definition-trace.png'), fullPage: true });
});

test('B/D topic switching, synthetic alias and resume preserve age without leaking name', async ({ page, request }) => {
  await ready(page);
  await send(page, 'Thầy Quế có nên đi khám tiểu đường không?');
  await send(page, 'Thầy Quế năm nay 60 tuổi.');
  await expect(page.getByRole('complementary', { name: 'Ngữ cảnh bệnh nhân giả lập' })).toContainText('60');
  const symptoms = await send(page, 'Bệnh tiểu đường có những triệu chứng gì?');
  await expect(symptoms.locator('.chat-markdown')).toContainText('khát nước');
  const definition = await send(page, 'Tiểu đường type 2 là gì?');
  await expect(definition.locator('.chat-markdown')).toContainText('Type 2 liên quan');
  const ambiguous = await send(page, 'Tôi cần biết tiểu đường type là gì?');
  await expect(ambiguous.locator('.chat-markdown')).toContainText('Type 2 liên quan');
  const resumed = await send(page, 'Vậy quay lại trường hợp thầy Quế thì sao?');
  await expect(resumed.locator('.chat-markdown')).not.toContainText('Người này bao nhiêu tuổi');
  const before = (await metrics(request)).mock_generation_calls;
  await send(page, 'Bệnh nhân thật có email user@example.org, số điện thoại 0901234567.');
  await expect(page.locator('.chat-user-text').last()).toHaveText('Bệnh nhân thật có email user@example.org, số điện thoại 0901234567.');
  await send(page, 'Người này 70 tuổi.');
  expect((await metrics(request)).mock_generation_calls).toBe(before);
  await expect(page.getByRole('complementary', { name: 'Ngữ cảnh bệnh nhân giả lập' })).toContainText('60');
});

for (const mode of ['filtered', 'provider_unavailable', 'timeout']) {
  test(`A/C/K definition stays grounded when ${mode}`, async ({ page, request }) => {
    await configure(request, { mode }); await ready(page);
    const answer = await send(page, 'Tiểu đường type 2 là gì?');
    await expect(answer.locator('.chat-markdown')).toContainText('Type 2 liên quan');
    await expect(answer.locator('.chat-badges')).toContainText('Phản hồi dự phòng theo quy tắc');
    await expect(answer.locator('.chat-badges')).toContainText('Đã dùng 1 nguồn KG');
  });
}

test('E settings toggles AI without checkbox, backend false always wins', async ({ page, request }) => {
  await ready(page); await page.getByRole('button', { name: 'Cài đặt AI', exact: true }).click();
  const toggle = page.getByRole('switch', { name: 'Chế độ AI' }); await expect(toggle).toBeChecked();
  await toggle.click(); await expect(toggle).not.toBeChecked();
  const before = (await metrics(request)).mock_generation_calls;
  const answer = await send(page, 'HbA1c là gì?');
  await expect(answer.locator('.chat-badges')).toContainText('Phản hồi dự phòng');
  expect((await metrics(request)).mock_generation_calls).toBe(before);
  await configure(request, { enabled: false }); await page.reload(); await expect(input(page)).toBeEnabled();
  await page.getByRole('button', { name: 'Cài đặt AI', exact: true }).click();
  await expect(page.getByRole('switch', { name: 'Chế độ AI' })).toBeDisabled();
  await send(page, 'Tiểu đường type 2 là gì?');
  expect((await metrics(request)).mock_generation_calls).toBe(before);
});

test('F/G/L refresh and factory restart restore two separate conversations and continue', async ({ page, request }, testInfo) => {
  await ready(page); await send(page, 'Một người 60 tuổi có nên đi khám tiểu đường không?');
  await page.getByRole('button', { name: 'Cuộc trò chuyện mới', exact: true }).click();
  await expect(input(page)).toBeEnabled(); await expect(page.locator('.chat-message')).toHaveCount(0);
  await send(page, 'Một người 25 tuổi có nên đi khám tiểu đường không?');
  await expect(page.locator('.chat-history-open')).toHaveCount(2);
  await page.locator('.chat-history-open').last().click(); await expect(input(page)).toBeEnabled();
  await expect(page.getByRole('complementary', { name: 'Ngữ cảnh bệnh nhân giả lập' })).toContainText('60');
  await configure(request, { restart_factory: true }); await page.reload();
  await expect(input(page)).toBeEnabled(); await expect(page.locator('.chat-history-open')).toHaveCount(2);
  await expect(page.getByRole('complementary', { name: 'Ngữ cảnh bệnh nhân giả lập' })).toContainText('60');
  await expect(page.locator('.chat-historical')).toHaveCount(2);
  await send(page, 'Quay lại trường hợp lúc nãy.');
  await expect(page.getByRole('complementary', { name: 'Ngữ cảnh bệnh nhân giả lập' })).toContainText('60');
  const keys = await page.evaluate(() => Object.keys(localStorage));
  expect(keys.every(key => ['glycomas.workspace.v1', 'glycomas.last-conversation.v1', 'glycomas.ai-mode.v1'].includes(key))).toBe(true);
  await page.screenshot({ path: testInfo.outputPath('restored-history.png'), fullPage: true });
});

test('H/L rename, cancel delete, confirm delete and empty history', async ({ page }) => {
  await ready(page); await send(page, 'HbA1c là gì?');
  await page.getByRole('button', { name: 'Đổi tên Ý nghĩa chỉ số HbA1c', exact: true }).click();
  await page.getByRole('textbox', { name: 'Tiêu đề hội thoại' }).fill('Kiến thức tổng hợp');
  await page.getByRole('button', { name: 'Lưu tên', exact: true }).click();
  await expect(page.getByRole('dialog')).toHaveCount(0);
  await expect(page.locator('.chat-history-open')).toContainText('Kiến thức tổng hợp');
  await page.getByRole('button', { name: 'Xóa Kiến thức tổng hợp', exact: true }).click();
  await page.getByRole('button', { name: 'Giữ hội thoại', exact: true }).click();
  await expect(page.locator('.chat-history-open')).toHaveCount(1);
  await page.getByRole('button', { name: 'Xóa Kiến thức tổng hợp', exact: true }).click();
  await page.getByRole('button', { name: 'Xác nhận xóa', exact: true }).click();
  await expect(page.locator('.chat-history-open')).toHaveCount(0);
  await expect(page.locator('.chat-message')).toHaveCount(0);
  await page.reload(); await expect(input(page)).toBeEnabled();
  await expect(page.locator('.chat-history-open')).toHaveCount(0);
});

test('I/L switch during generation shows only selected conversation', async ({ page, request }) => {
  await ready(page); await send(page, 'Một người 60 tuổi có nên đi khám tiểu đường không?');
  await page.getByRole('button', { name: 'Cuộc trò chuyện mới', exact: true }).click(); await expect(input(page)).toBeEnabled();
  await send(page, 'Một người 25 tuổi có nên đi khám tiểu đường không?');
  await page.locator('.chat-history-open').last().click(); await expect(input(page)).toBeEnabled();
  await configure(request, { delay: .8 });
  await input(page).fill('Tiểu đường type 2 là gì?'); await page.getByRole('button', { name: 'Gửi tin nhắn', exact: true }).click();
  await expect(page.locator('.chat-wait')).toBeVisible();
  await page.locator('.chat-history-open').first().click();
  await expect(input(page)).toBeEnabled();
  await expect(page.getByRole('complementary', { name: 'Ngữ cảnh bệnh nhân giả lập' })).toContainText('25');
  await expect(page.locator('.chat-message.assistant')).toHaveCount(1);
});

test('I/L storage failure is visible and saved conversation can be reopened', async ({ page, request }) => {
  await ready(page); await send(page, 'HbA1c là gì?');
  await configure(request, { storage_failure: true });
  await page.locator('.chat-history-open').click();
  await expect(page.getByRole('alert')).toContainText('Không thể đọc hoặc lưu lịch sử');
  await expect(page.locator('.chat-message')).toHaveCount(0);
  await configure(request, { storage_failure: false });
  await page.getByRole('button', { name: 'Mở lại hội thoại', exact: true }).click();
  await expect(input(page)).toBeEnabled(); await expect(page.locator('.chat-message')).toHaveCount(2);
});

test('L responsive sidebar and safe markdown remain usable on mobile', async ({ page }, testInfo) => {
  await page.setViewportSize({ width: 390, height: 844 }); await ready(page);
  await send(page, 'Tiểu đường type 2 là gì?');
  await page.getByRole('button', { name: 'Ẩn lịch sử', exact: true }).click();
  await expect(page.getByRole('complementary', { name: 'Lịch sử hội thoại' })).toHaveCount(0);
  await page.getByRole('button', { name: 'Mở lịch sử', exact: true }).click();
  await expect(page.getByRole('complementary', { name: 'Lịch sử hội thoại' })).toBeVisible();
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1)).toBe(true);
  expect(await page.locator('.chat-markdown script,.chat-markdown iframe').count()).toBe(0);
  await page.screenshot({ path: testInfo.outputPath('mobile-history.png'), fullPage: true });
});

test('J/L assessment confirmation remains explicit and history restore does not rerun DL', async ({ page, request }) => {
  await ready(page);
  await send(page, 'gender=Male; age=50; hypertension=0; heart_disease=0; smoking_history=never; bmi=25; HbA1c_level=5.5 %; blood_glucose_level=100 mg/dL');
  expect((await metrics(request)).mock_dl_calls).toBe(0);
  await send(page, 'Phân tích nguy cơ từ dữ liệu giả lập này.');
  expect((await metrics(request)).mock_dl_calls).toBe(0);
  const button = page.getByRole('button', { name: 'Xác nhận phân tích', exact: true });
  await expect(button).toBeEnabled(); await button.click();
  await expect(input(page)).toBeEnabled(); expect((await metrics(request)).mock_dl_calls).toBe(1);
  await configure(request, { restart_factory: true }); await page.reload(); await expect(input(page)).toBeEnabled();
  expect((await metrics(request)).mock_dl_calls).toBe(0);
  await send(page, 'HbA1c là gì?'); expect((await metrics(request)).mock_dl_calls).toBe(0);
});

test('J/L expired confirmation is disabled in DOM and never auto-submitted', async ({ page, request }) => {
  await page.route('**/api/chat', async route => {
    const response = await route.fetch(), data = await response.json();
    if (data.payload?.confirmation) data.payload.confirmation.expires_at_utc = new Date(Date.now() - 1000).toISOString();
    await route.fulfill({ response, json: data });
  });
  await ready(page);
  await send(page, 'gender=Male; age=50; hypertension=0; heart_disease=0; smoking_history=never; bmi=25; HbA1c_level=5.5 %; blood_glucose_level=100 mg/dL');
  await send(page, 'Phân tích nguy cơ từ dữ liệu giả lập này.');
  await expect(page.getByRole('button', { name: 'Xác nhận phân tích', exact: true })).toBeDisabled();
  expect((await metrics(request)).mock_dl_calls).toBe(0);
});

test('legacy report mode stays isolated from chat and retains its result', async ({ page }) => {
  let reportBody;
  await page.route('**/api/report/generate', async route => {
    reportBody = route.request().postDataJSON();
    await route.fulfill({ json: { request_id: 'OFFLINE_REPORT_FIXTURE', agent: 'coordinator', status: 'ok',
      payload: { workflow_status: 'completed', report_ready: true, steps: [], report: {
        report_kind: 'educational_evidence_grounded_not_diagnosis', text: 'Báo cáo giả lập kiểm tra giao diện cũ.',
        sections: { prediction: { dataset_label: 0, model_score_class_1: .2 }, knowledge: {} } } } } });
  });
  await ready(page); await send(page, 'Tiểu đường type 2 là gì?');
  await page.getByRole('button', { name: 'Phân tích dữ liệu & báo cáo' }).click();
  await page.getByRole('button', { name: 'Nạp mẫu', exact: true }).click();
  await page.getByRole('button', { name: 'Tạo báo cáo', exact: true }).click();
  await expect(page.getByRole('heading', { name: 'Báo cáo tham khảo' })).toBeVisible();
  expect(Object.keys(reportBody.features)).toHaveLength(8); expect(reportBody.features.age).toBe(Number(DEMO_FORM.age));
  await page.getByRole('button', { name: 'Hội thoại đa Agent' }).click();
  await expect(page.locator('.chat-message.assistant')).toHaveCount(1);
  await expect(page.getByRole('complementary', { name: 'Ngữ cảnh bệnh nhân giả lập' })).toContainText('Chưa ghi nhận đặc trưng');
  await page.getByRole('button', { name: 'Phân tích dữ liệu & báo cáo' }).click();
  await expect(page.getByRole('heading', { name: 'Báo cáo tham khảo' })).toBeVisible();
});

test('L SafeMarkdown refuses executable HTML and unsafe links from a forged API body', async ({ page }) => {
  await page.route('**/api/chat', async route => {
    const response = await route.fetch(); const data = await response.json();
    data.payload.answer = '**Nội dung thử**\n\n<script>window.hacked=1</script>\n[unsafe](javascript:alert(1))\n<img src=x onerror="window.hacked=1">';
    await route.fulfill({ response, json: data });
  });
  await ready(page); await send(page, 'Tiểu đường type 2 là gì?');
  expect(await page.evaluate(() => window.hacked)).toBeUndefined();
  await expect(page.locator('.chat-markdown script,.chat-markdown img,.chat-markdown a[href^="javascript:"]')).toHaveCount(0);
});
