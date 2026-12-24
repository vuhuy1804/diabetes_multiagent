import { test } from 'node:test';
import assert from 'node:assert/strict';
import { ApiError } from '../src/lib/api.js';
import { chatApi, createChatController, nearBottom, safeChatUrl, shouldSend, validChatReply } from '../src/lib/chat.js';

const tick = () => new Promise(resolve => setTimeout(resolve, 0));
function fixture(overrides = {}) {
  let next = 0;
  const calls = [];
  const api = {
    create: async consent => { calls.push(['create', consent]); return { payload: { conversation_id: 'cid', conversation_token: 'secret', revision: 0 } }; },
    send: async (body, token) => { calls.push(['send', body, token]); return { status: 'ok', payload: { ...body, revision: body.expected_revision + 1, answer: 'Trả lời', patient_summary: {}, subject_id: 'sid', patient_revision: 0, missing_features: [], missing_information: [], warnings: [], sources: [], agent_trace: [], agent_results: {}, confirmation_required: false, confirmation: null } }; },
    reset: async (body, token) => { calls.push(['reset', body, token]); return { payload: { reset: true } }; }, ...overrides,
  };
  return { controller: createChatController(api, () => `id-${++next}`), api, calls };
}
test('create on first send, token capability, revision and ordered messages', async () => {
  const { controller: c, calls } = fixture();
  assert.equal(c.getSnapshot().consent, false); assert.equal(c.send(' Câu hỏi '), true); await tick();
  assert.deepEqual(calls[0], ['create', false]); assert.equal(calls[1][2], 'secret');
  assert.equal(c.getSnapshot().session.revision, 1); assert.deepEqual(c.getSnapshot().messages.map(m => m.role), ['user', 'assistant']);
  c.send('Tiếp'); await tick(); assert.equal(calls[2][1].expected_revision, 1);
});
test('empty/oversize and synchronous double send blocked', async () => {
  const { controller: c } = fixture();
  assert.equal(c.send(' '), false); assert.equal(c.send('a'.repeat(2001)), false);
  assert.equal(c.send('Q'), true); assert.equal(c.send('Q'), false); await tick();
  assert.equal(c.getSnapshot().messages.length, 2);
});

test('legacy chat controller also preserves original accents, multiline text and outer whitespace', async () => {
  const { controller: c, calls } = fixture();
  const text = '  Thầy Quế, 60 tuổi!\n\t Chưa có triệu chứng.  ';
  assert.equal(c.send(text), true);
  assert.equal(c.getSnapshot().messages[0].text, text);
  await tick();
  assert.equal(calls[1][1].message, text);
  assert.equal(c.getSnapshot().messages[0].text, text);
});
test('uncertain network retry preserves exact immutable body/id/revision and bubble', async () => {
  const { controller: c, api } = fixture(); const original = api.send; let body;
  api.send = async b => { body = b; throw new ApiError('network', { kind: 'network' }); };
  c.send('Q'); await tick(); assert.equal(c.getSnapshot().session.revision, 0);
  assert(Object.isFrozen(body)); await c.reset(); assert(c.getSnapshot().error.includes('Chưa xác nhận'));
  api.send = async (b, token) => { assert.strictEqual(b, body); return original(b, token); };
  c.retry(); c.retry(); await tick(); assert.equal(c.getSnapshot().messages.length, 2); assert.equal(c.getSnapshot().session.revision, 1);
});
test('invalid reply cannot advance revision and is retryable', async () => {
  const { controller: c } = fixture({ send: async () => ({ status: 'ok', payload: { answer: 'bad', revision: 99 } }) });
  c.send('Q'); await tick(); assert.equal(c.getSnapshot().session.revision, 0); assert(c.getSnapshot().pending);
});
test('malformed metadata cannot reach renderer or advance state', async () => {
  const { api } = fixture(); const body = { conversation_id: 'cid', client_message_id: 'mid', expected_revision: 0 };
  const { payload } = await api.send(body, 'secret'); assert(validChatReply(payload, body));
  for (const change of [{ sources: [null] }, { missing_features: 'age' }, { agent_results: { dl_prediction: null } }, { patient_summary: [] }, { confirmation_required: true, confirmation: null }, { confirmation: { token: 'x', expires_at_utc: 'invalid' } }]) assert.equal(validChatReply({ ...payload, ...change }, body), false);
});
test('consent is explicit, mutable only through action after create', async () => {
  const { controller: c, calls } = fixture(); c.setConsent(true); c.send('Q'); await tick();
  assert.deepEqual(calls[0], ['create', true]); c.setConsent(false); await tick();
  assert.deepEqual(calls[2][1].action, { type: 'set_external_llm_consent', granted: false, synthetic_data_only: false }); assert.equal(c.getSnapshot().consent, false);
});
test('reset success clears capability and data after server acknowledges', async () => {
  const { controller: c, calls } = fixture(); c.send('Q'); await tick(); await c.reset();
  assert.deepEqual(calls[2], ['reset', { conversation_id: 'cid', expected_revision: 1 }, 'secret']);
  assert.equal(c.getSnapshot().messages.length, 0); assert.equal(c.getSnapshot().session, null); assert.equal(c.getSnapshot().consent, false);
});
test('reset failure retains all data and never claims erased', async () => {
  const { controller: c } = fixture({ reset: async () => { throw new ApiError('conflict', { status: 409 }); } });
  c.send('Q'); await tick(); await c.reset(); assert.equal(c.getSnapshot().messages.length, 2); assert.equal(c.getSnapshot().session.revision, 1); assert(c.getSnapshot().error);
});
test('404 expires capability, refuses copying old data; local discard tells truth', async () => {
  const { controller: c } = fixture({ send: async () => { throw new ApiError('expired', { status: 404 }); } });
  c.send('Q'); await tick(); assert.equal(c.send('Q2'), false); await c.reset();
  assert.equal(c.getSnapshot().session, null); assert.equal(c.getSnapshot().messages.length, 0); assert(c.getSnapshot().notice.includes('chưa xác nhận máy chủ'));
});
test('409 conflict does not advance revision; reset may fail without wiping', async () => {
  const { controller: c } = fixture({ send: async () => { throw new ApiError('conflict', { status: 409 }); } });
  c.send('Q'); await tick(); assert.equal(c.getSnapshot().session.revision, 0); assert.equal(c.getSnapshot().pending.body.expected_revision, 0); await c.reset(); assert.equal(c.getSnapshot().session, null);
});
test('429 creation capacity exposes bounded manual retry', async () => {
  const { controller: c } = fixture({ create: async () => { throw new ApiError('capacity', { status: 429 }); } });
  c.send('Q'); await tick(); assert(c.getSnapshot().error.includes('giới hạn')); assert(c.getSnapshot().pending); assert.equal(c.getSnapshot().session, null);
});
test('late reply after disposal cannot mutate state', async () => {
  let resolve; const { controller: c } = fixture({ send: () => new Promise(r => { resolve = r; }) });
  c.send('Q'); await tick(); const snapshot = c.getSnapshot(); c.dispose(); resolve({ status: 'ok', payload: { conversation_id: 'cid', client_message_id: 'id-1', revision: 1, answer: 'Late' } }); await tick(); assert.strictEqual(c.getSnapshot(), snapshot);
});
test('Enter, ShiftEnter and IME, near-bottom behavior', () => {
  assert(shouldSend({ key: 'Enter' })); assert(!shouldSend({ key: 'Enter', shiftKey: true })); assert(!shouldSend({ key: 'Enter', isComposing: true })); assert(!shouldSend({ key: 'Enter', nativeEvent: { isComposing: true } })); assert(!shouldSend({ key: 'Enter', keyCode: 229 }));
  assert(nearBottom({ scrollHeight: 1000, scrollTop: 650, clientHeight: 300 })); assert(!nearBottom({ scrollHeight: 1000, scrollTop: 0, clientHeight: 300 }));
});
test('links prohibit script/data/http/relative and credential-bearing URLs', () => {
  for (const url of ['javascript:alert(1)', 'data:text/html,x', 'http://a.test', '/api/health', 'https://u:p@a.test', null]) assert.equal(safeChatUrl(url), false);
  assert(safeChatUrl('https://example.org/source'));
});
test('API helpers use exact routes, whitelist payload and token header, never query string', async () => {
  const calls = []; const fetchImpl = async (url, init) => { calls.push({ url, init }); return { ok: true, status: 200, text: async () => JSON.stringify({ status: 'ok', payload: {} }) }; };
  await chatApi.create(false, { fetchImpl }); await chatApi.send({ conversation_id: 'c', client_message_id: 'm', expected_revision: 0, message: 'Q' }, 'secret', { fetchImpl }); await chatApi.reset({ conversation_id: 'c', expected_revision: 1 }, 'secret', { fetchImpl });
  assert.deepEqual(calls.map(c => c.url), ['/api/chat/conversations', '/api/chat', '/api/chat/reset']); assert.equal(calls[1].init.headers['X-Conversation-Token'], 'secret'); assert.equal(calls[1].init.cache, 'no-store'); assert.deepEqual(JSON.parse(calls[0].init.body), { external_llm_consent: false, synthetic_data_only: false });
});
