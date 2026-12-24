import { test } from 'node:test';
import assert from 'node:assert/strict';
import { ApiError } from '../src/lib/api.js';
import { createHistoryController } from '../src/lib/chatHistory.js';

const tick = () => new Promise(resolve => setTimeout(resolve, 0));
const ok = payload => ({ status: 'ok', payload });

test('original submitted text survives reply, resume and controller reload without display opt-in', async () => {
  const f = fixture(), c = f.controller; await c.initialize();
  const originalSend = f.api.send;
  f.api.send = async body => {
    const reply = await originalSend(body);
    reply.payload.user_message_display = body.message.replace('Thầy Quế', 'Subject_1');
    reply.payload.subject_label = 'Thầy Quế';
    return reply;
  };
  const text = '  Thầy Quế 60 tuổi.\n  Chưa có triệu chứng!\t ';
  c.send(text); assert.equal(c.getSnapshot().messages[0].text, text); await tick();
  assert.equal(c.getSnapshot().messages[0].text, text);
  assert.equal(f.calls.find(row => row[0] === 'send')[1].message, text);
  assert.equal(c.getSnapshot().messages[1].payload.answer, 'Câu trả lời có căn cứ.');
  assert(!JSON.stringify([...f.values]).includes('Quế'));
  const id = c.getSnapshot().activeId;
  await c.openConversation(id);
  assert.equal(c.getSnapshot().messages[0].text, text);
  const fresh = createHistoryController({ api: f.api, storage: f.storage }); await fresh.initialize();
  assert.equal(fresh.getSnapshot().messages[0].text, text);
  assert.equal(typeof c.setLocalSyntheticDisplay, 'undefined');
});

test('provider privacy warning never replaces an accepted original local message', async () => {
  const f = fixture(), c = f.controller; await c.initialize();
  const originalSend = f.api.send;
  f.api.send = async body => {
    const reply = await originalSend(body);
    reply.payload.user_message_display = '[Nội dung riêng tư không được lưu.]';
    reply.payload.warnings = ['privacy_guard'];
    return reply;
  };
  c.send('Nội dung giả lập bị chặn'); await tick();
  assert.equal(c.getSnapshot().messages[0].text, 'Nội dung giả lập bị chặn');
});
function fixture({ storage: stored, ...overrides } = {}) {
  const values = stored || new Map();
  const storage = { getItem: key => values.get(key) ?? null, setItem: (key, value) => values.set(key, value), removeItem: key => values.delete(key) };
  let next = 0, room = 0;
  const calls = [], rooms = new Map();
  const api = {
    policy: async () => ok({ ai_available: true, default_ai_mode: true, demo_mode: true, history_available: true }),
    workspace: async () => { calls.push(['workspace']); return ok({ workspace_token: 'synthetic-workspace-capability' }); },
    list: async () => ok({ conversations: [...rooms.values()].map(({ messages, ...row }) => row) }),
    create: async mode => { calls.push(['create', mode]); const row = { conversation_id: 'room-' + ++room,
      conversation_token: 'synthetic-conversation-token', revision: 0, title: 'Cuộc trò chuyện mới',
      patient_summary: {}, patient_revision: 0, subject_id: 'subject-' + room, ai_mode: mode, messages: [], updated_at: new Date().toISOString() };
      rooms.set(row.conversation_id, row); return ok({ ...row }); },
    resume: async id => { calls.push(['resume', id]); if (!rooms.has(id)) throw new ApiError('Gone', { status: 404 }); return ok(structuredClone(rooms.get(id))); },
    send: async body => { calls.push(['send', body]); const r = rooms.get(body.conversation_id);
      const p = { ...body, revision: body.expected_revision + 1, answer: 'Câu trả lời có căn cứ.',
        patient_summary: { age: body.message?.includes('60') ? 60 : 25 }, patient_revision: 1,
        subject_id: r.subject_id, missing_features: [], missing_information: [], warnings: [], sources: [],
        agent_trace: [], agent_results: {}, confirmation_required: false, confirmation: null,
        ai_mode: body.action?.enabled ?? r.ai_mode };
      Object.assign(r, { revision: p.revision, patient_summary: p.patient_summary, patient_revision: p.patient_revision, ai_mode: p.ai_mode });
      r.messages.push({ id: body.client_message_id, role: 'user', text: body.message || 'Cập nhật AI', historical: true },
        { id: body.client_message_id + '-answer', role: 'assistant', payload: p, historical: true });
      return ok(p); },
    rename: async (id, title, revision) => { calls.push(['rename', id, revision]); rooms.get(id).title = title; return ok({ renamed: true }); },
    delete: async (id, revision) => { calls.push(['delete', id, revision]); rooms.delete(id); return ok({ deleted: true }); },
    ...overrides,
  };
  const controller = createHistoryController({ api, storage, uuid: () => 'mid-' + ++next });
  return { controller, api, calls, rooms, values, storage };
}

test('history defaults to authorized AI mode and stores capability/preferences only', async () => {
  const f = fixture(), c = f.controller; await c.initialize();
  assert.equal(c.getSnapshot().aiMode, true);
  assert(c.send('60 tuổi')); await tick();
  assert.deepEqual(f.calls.find(row => row[0] === 'create'), ['create', true]);
  assert.equal(c.getSnapshot().session.revision, 1);
  assert(!JSON.stringify([...f.values]).includes('60 tuổi'));
  assert(!JSON.stringify([...f.values]).includes('patient_summary'));
});

test('server disabled cannot be overridden by settings', async () => {
  const f = fixture({ policy: async () => ok({ history_available: true, ai_available: false, default_ai_mode: false }) });
  await f.controller.initialize(); f.controller.setAiMode(true);
  assert.equal(f.controller.getSnapshot().aiMode, false);
  await f.controller.newConversation();
  assert.deepEqual(f.calls.find(row => row[0] === 'create'), ['create', false]);
});

test('reload restores backend messages and patient state without patient localStorage', async () => {
  const f = fixture(); await f.controller.initialize(); f.controller.send('60 tuổi'); await tick();
  const reloaded = createHistoryController({ api: f.api, storage: f.storage }); await reloaded.initialize();
  assert.equal(reloaded.getSnapshot().latest.patient_summary.age, 60);
  assert.equal(reloaded.getSnapshot().messages.length, 2);
  assert.equal(reloaded.getSnapshot().session.revision, 1);
  assert.equal(f.calls.filter(row => row[0] === 'workspace').length, 1);
});

test('switch while generating waits for commit and ignores stale reply from other room', async () => {
  const f = fixture(); const c = f.controller; await c.initialize();
  await c.newConversation(); const first = c.getSnapshot().activeId;
  await c.newConversation(); const second = c.getSnapshot().activeId;
  await c.openConversation(first);
  let finish; const original = f.api.send;
  f.api.send = body => new Promise(resolve => { finish = async () => resolve(await original(body)); });
  c.send('60 tuổi'); const switching = c.openConversation(second);
  assert.equal(c.getSnapshot().latest, null); assert.equal(c.getSnapshot().messages.length, 0);
  await tick(); await finish(); await switching;
  assert.equal(c.getSnapshot().activeId, second);
  assert.equal(c.getSnapshot().messages.length, 0);
  assert.equal(c.getSnapshot().latest, null);
  await c.openConversation(first);
  assert.equal(c.getSnapshot().latest.patient_summary.age, 60);
});

test('rapid navigation serializes resume and only shows latest selected conversation', async () => {
  const f = fixture(), c = f.controller; await c.initialize();
  await c.newConversation(); const a = c.getSnapshot().activeId;
  await c.newConversation(); const b = c.getSnapshot().activeId;
  const first = c.openConversation(a), second = c.openConversation(b);
  await Promise.all([first, second]); assert.equal(c.getSnapshot().activeId, b);
  assert.equal(c.getSnapshot().session.conversation_id, b);
});

test('uncertain retry preserves exact body and does not duplicate user bubble', async () => {
  const f = fixture(), c = f.controller; await c.initialize(); let firstBody;
  const original = f.api.send;
  f.api.send = async body => { firstBody = body; throw new ApiError('Offline', { kind: 'network' }); };
  c.send('60 tuổi'); await tick(); assert(c.getSnapshot().pending);
  f.api.send = async body => { assert.strictEqual(body, firstBody); return original(body); };
  c.retry(); await tick(); assert.equal(c.getSnapshot().messages.length, 2);
  assert.equal(c.getSnapshot().session.revision, 1);
});

test('rename/delete failures preserve history and successful delete clears only active room', async () => {
  const f = fixture(), c = f.controller; await c.initialize(); await c.newConversation();
  const first = c.getSnapshot().activeId; await c.newConversation(); const second = c.getSnapshot().activeId;
  const original = f.api.delete; f.api.delete = async () => { throw new ApiError('storage failed', { status: 503 }); };
  assert.equal(await c.deleteConversation(second), false); assert.equal(c.getSnapshot().activeId, second);
  f.api.delete = original; assert.equal(await c.renameConversation(second, 'Tên mới'), true);
  assert.equal(c.getSnapshot().conversations.find(row => row.conversation_id === second).title, 'Tên mới');
  assert.equal(await c.deleteConversation(second), true); assert.equal(c.getSnapshot().session, null);
  assert.equal(c.getSnapshot().conversations[0].conversation_id, first);
});

test('failed restore clears previous patient context and retains explicit error', async () => {
  const f = fixture(), c = f.controller; await c.initialize(); c.send('60 tuổi'); await tick();
  await c.openConversation('deleted-room');
  assert.equal(c.getSnapshot().latest, null); assert.equal(c.getSnapshot().messages.length, 0);
  assert.equal(c.getSnapshot().session, null); assert.equal(c.getSnapshot().unavailable, true);
});

test('AI off is persisted as preference and applied to new conversations without repeated checkbox', async () => {
  const f = fixture(), c = f.controller; await c.initialize(); c.setAiMode(false);
  await c.newConversation(); assert.equal(c.getSnapshot().aiMode, false);
  assert.deepEqual(f.calls.find(row => row[0] === 'create'), ['create', false]);
  c.setAiMode(true); await tick();
  assert.equal(c.getSnapshot().aiMode, true);
  assert.equal(c.getSnapshot().latest.action.type, 'set_ai_mode');
});

test('disposed controller cannot publish late result', async () => {
  let resolve;
  const f = fixture({ list: () => new Promise(done => { resolve = done; }) });
  const pending = f.controller.initialize(); await tick(); f.controller.dispose();
  resolve(ok({ conversations: [] })); await pending;
  assert.equal(f.controller.getSnapshot().conversations.length, 0);
});

test('unavailable browser storage cannot silently create an unrecoverable workspace', async () => {
  let creates = 0;
  const c = createHistoryController({ storage: null, api: { workspace: async () => { creates++; } } });
  await c.initialize();
  assert.equal(creates, 0); assert.equal(c.getSnapshot().initialized, false);
  assert.match(c.getSnapshot().error, /khóa workspace/);
});
