import { ApiError, requestJson } from './api.js';
import { MAX_MESSAGE, validChatReply, chatError } from './chat.js';

const WORKSPACE = 'glycomas.workspace.v1', LAST = 'glycomas.last-conversation.v1', AI = 'glycomas.ai-mode.v1';
export function historyApi(workspace) {
  const request = (path, options = {}) => requestJson('/api/chat' + path, {
    ...options, headers: { ...(workspace() ? { 'X-Workspace-Token': workspace() } : {}), ...options.headers },
  });
  return {
    policy: () => request('/policy'), workspace: () => request('/workspaces', { payload: {} }),
    list: () => request('/conversations'), create: enabled => request('/conversations', { payload: { ai_mode: enabled } }),
    resume: id => request(`/conversations/${id}/resume`, { payload: {} }),
    rename: (id, title, revision) => request(`/conversations/${id}`, { method: 'PATCH', payload: { title, expected_revision: revision } }),
    delete: (id, revision) => request(`/conversations/${id}`, { method: 'DELETE', payload: { expected_revision: revision } }),
    send: (body, token) => request('', { payload: body, headers: { 'X-Conversation-Token': token } }),
  };
}

const initial = () => ({ initialized: false, initializing: false, historyLoading: false, loadingConversation: false,
  conversations: [], activeId: null, policy: null, aiMode: false,
  session: null, messages: [], latest: null, pending: null, busy: false, error: null, notice: '', unavailable: false, uncertain: false });
const payload = response => {
  if (response?.status !== 'ok' || !response.payload) throw new ApiError('Invalid history reply', { kind: 'contract' });
  return response.payload;
};

function browserStorage() {
  try { return globalThis.localStorage; } catch { return null; }
}
export function createHistoryController({ api: provided, storage = browserStorage(), uuid = () => crypto.randomUUID() } = {}) {
  let state = initial(), workspaceToken = '', epoch = 0, disposed = false, initPromise, navigation = Promise.resolve(), listEpoch = 0, activeTurn = Promise.resolve();
  const listeners = new Set(), pendingByConversation = new Map();
  const api = provided || historyApi(() => workspaceToken);
  const update = patch => { if (!disposed) { state = { ...state, ...patch }; listeners.forEach(fn => fn()); } };
  const save = (key, value) => {
    try { if (!storage) throw new Error(); if (value === null) storage.removeItem(key); else storage.setItem(key, value); }
    catch { throw new ApiError('Workspace storage unavailable', { kind: 'storage' }); }
  };
  const read = key => {
    try { if (!storage) throw new Error(); return storage.getItem(key); }
    catch { throw new ApiError('Workspace storage unavailable', { kind: 'storage' }); }
  };
  function errorMessage(error) {
    if (error.kind === 'storage') return 'Trình duyệt không thể lưu khóa workspace. Cho phép bộ nhớ local rồi tải lại trang; lịch sử chưa được thay thế bằng phiên tạm.';
    if (error.data?.payload?.error_type === 'history_storage_unavailable') return 'Không thể đọc hoặc lưu lịch sử. Chưa xác nhận thay đổi; thử lại sau.';
    if (error.status === 401) return 'Khóa workspace không hợp lệ hoặc không được phép truy cập lịch sử local.';
    if (error.status === 404) return 'Hội thoại không còn truy cập được. Mở lại từ lịch sử để khôi phục phiên; hội thoại đã xóa không thể khôi phục.';
    return chatError(error);
  }
  async function refreshHistory() {
    const current = ++listEpoch;
    update({ historyLoading: true });
    try {
      const data = payload(await api.list());
      if (!Array.isArray(data.conversations)) throw new ApiError('Invalid list', { kind: 'contract' });
      if (current === listEpoch) update({ conversations: data.conversations, ...(!state.pending ? { error: null } : {}) });
    } catch (error) { if (current === listEpoch) update({ error: errorMessage(error) }); }
    finally { if (current === listEpoch) update({ historyLoading: false }); }
  }
  async function initialize() {
    if (state.initialized) return;
    if (initPromise) return initPromise;
    initPromise = Promise.resolve().then(async () => {
      update({ initializing: true, error: null });
      try {
        workspaceToken = read(WORKSPACE) || '';
        const policy = payload(await api.policy());
        if (!policy.history_available) throw new ApiError('Local history unavailable', { status: 503 });
        if (!workspaceToken) {
          workspaceToken = payload(await api.workspace()).workspace_token;
          if (typeof workspaceToken !== 'string') throw new ApiError('Invalid workspace', { kind: 'contract' });
          save(WORKSPACE, workspaceToken);
        }
        const preference = read(AI);
        update({ initialized: true, policy, aiMode: policy.ai_available && (preference === null || preference === undefined ? policy.default_ai_mode : preference === 'true') });
        await refreshHistory();
        const last = read(LAST);
        if (last && state.conversations.some(item => item.conversation_id === last)) await openConversation(last);
      } catch (error) { update({ error: errorMessage(error) }); }
      finally { update({ initializing: false }); initPromise = null; }
    });
    return initPromise;
  }
  function clearView(id) {
    if (state.pending && state.session) pendingByConversation.set(state.session.conversation_id, state.pending);
    update({ activeId: id, session: null, messages: [], latest: null, pending: null,
      busy: false, unavailable: false, uncertain: false, error: null, notice: '' });
  }
  function openConversation(id) {
    const current = ++epoch;
    clearView(id); update({ loadingConversation: true });
    navigation = navigation.catch(() => {}).then(async () => {
      await activeTurn.catch(() => {});
      if (current !== epoch || disposed) return;
      try {
        const p = payload(await api.resume(id));
        if (current !== epoch || disposed) return;
        if (p.conversation_id !== id || !p.conversation_token || !Array.isArray(p.messages)) throw new ApiError('Invalid restore', { kind: 'contract' });
        let pending = pendingByConversation.get(id) || null;
        if (pending && p.messages.some(item => item.payload?.client_message_id === pending.id)) { pending = null; pendingByConversation.delete(id); }
        const messages = p.messages;
        if (pending && !messages.some(item => item.id === pending.id)) messages.push({ id: pending.id, role: 'user', text: pending.content.message || 'Thao tác hội thoại đang chờ kết quả.' });
        const last = [...messages].reverse().find(item => item.role === 'assistant')?.payload;
        update({ session: p, messages, pending, uncertain: !!pending,
          latest: last ? { ...last, patient_summary: p.patient_summary, patient_revision: p.patient_revision,
            subject_id: p.subject_id, confirmation: null, confirmation_required: false } : null,
          aiMode: !!p.ai_mode && !!state.policy?.ai_available, notice: 'Đã khôi phục lịch sử và ngữ cảnh từ máy chủ.' });
        save(LAST, id);
      } catch (error) { if (current === epoch) update({ error: errorMessage(error), unavailable: error.status === 404 }); }
      finally { if (current === epoch) update({ loadingConversation: false }); }
    });
    return navigation;
  }
  async function newConversation() {
    const current = ++epoch;
    clearView(null); update({ loadingConversation: true });
    try {
      await activeTurn.catch(() => {});
      if (current !== epoch || disposed) return;
      const p = payload(await api.create(!!state.aiMode));
      if (current !== epoch || disposed) return;
      if (!p.conversation_id || !p.conversation_token) throw new ApiError('Invalid create', { kind: 'contract' });
      update({ session: p, activeId: p.conversation_id }); save(LAST, p.conversation_id);
      await refreshHistory();
    } catch (error) { if (current === epoch) update({ error: errorMessage(error) }); }
    finally { if (current === epoch) update({ loadingConversation: false }); }
  }
  async function run(pending) {
    const current = epoch;
    update({ busy: true, error: null });
    try {
      let session = state.session;
      if (!session) {
        session = payload(await api.create(!!state.aiMode));
        if (current !== epoch || disposed) return;
        update({ session, activeId: session.conversation_id }); save(LAST, session.conversation_id);
      }
      const body = pending.body || Object.freeze({ conversation_id: session.conversation_id,
        client_message_id: pending.id, expected_revision: session.revision, ...pending.content });
      pending = Object.freeze({ ...pending, body });
      pendingByConversation.set(session.conversation_id, pending); update({ pending });
      const response = await api.send(body, session.conversation_token), p = payload(response);
      if (!validChatReply(p, body)) throw new ApiError('Invalid chat reply', { kind: 'contract' });
      pendingByConversation.delete(session.conversation_id);
      if (current !== epoch || disposed) return;
      update({ session: { ...session, revision: p.revision }, latest: p, pending: null,
        aiMode: typeof p.ai_mode === 'boolean' ? p.ai_mode && !!state.policy?.ai_available : state.aiMode,
        messages: [...state.messages.map(item => item.id === pending.id && typeof p.user_message_display === 'string'
          ? { ...item, text: p.user_message_display } : item),
          { id: pending.id + '-reply', role: 'assistant', payload: p }], uncertain: false });
      await refreshHistory();
    } catch (error) {
      if (current === epoch) update({ error: errorMessage(error), unavailable: error.status === 404,
        uncertain: !error.status || error.status >= 500 });
    } finally { if (current === epoch) update({ busy: false }); }
  }
  function submit(content, label) {
    if (!state.initialized || state.initializing || state.loadingConversation || state.busy || state.pending || state.unavailable) return false;
    const pending = Object.freeze({ id: uuid(), content: Object.freeze(content) });
    update({ pending, messages: [...state.messages, { id: pending.id, role: 'user', text: label }] });
    activeTurn = run(pending); return true;
  }
  return {
    getSnapshot: () => state, subscribe: fn => { listeners.add(fn); return () => listeners.delete(fn); },
    initialize, refreshHistory, openConversation, newConversation,
    send(text) { const value = typeof text === 'string' ? text.trim() : ''; return !!value && value.length <= MAX_MESSAGE && submit({ message: value }, value); },
    action(action, label) { return submit({ action }, label); },
    retry() { if (state.pending && !state.busy && !state.unavailable) activeTurn = run(state.pending); },
    setAiMode(enabled) {
      if (!state.policy?.ai_available || state.busy || state.pending) return;
      try { save(AI, String(enabled)); } catch (error) { update({ error: errorMessage(error) }); return; }
      if (state.session) submit({ action: { type: 'set_ai_mode', enabled } }, enabled ? 'Bật AI cho dữ liệu giả lập.' : 'Tắt AI.');
      else update({ aiMode: enabled });
    },
    async renameConversation(id, title) {
      try { const row = state.conversations.find(item => item.conversation_id === id);
        payload(await api.rename(id, title, row?.revision)); await refreshHistory(); return true;
      } catch (error) { update({ error: errorMessage(error) }); return false; }
    },
    async deleteConversation(id) {
      try { const row = state.conversations.find(item => item.conversation_id === id);
        payload(await api.delete(id, row?.revision)); pendingByConversation.delete(id);
        if (state.activeId === id) { epoch++; clearView(null); save(LAST, null); }
        await refreshHistory(); update({ notice: 'Đã xóa hội thoại và lịch sử tương ứng.' }); return true;
      } catch (error) { update({ error: errorMessage(error) }); return false; }
    },
    dispose() { disposed = true; epoch++; listEpoch++; listeners.clear(); },
  };
}
