import { ApiError, requestJson } from './api.js';

export const MAX_MESSAGE = 2000;
export const chatApi = {
  create: (consent, options) => requestJson('/api/chat/conversations', { ...options, payload: { external_llm_consent: consent, synthetic_data_only: consent } }),
  send: (payload, token, options) => requestJson('/api/chat', { ...options, payload, headers: { 'X-Conversation-Token': token } }),
  reset: (payload, token, options) => requestJson('/api/chat/reset', { ...options, payload, headers: { 'X-Conversation-Token': token } }),
};
export function safeChatUrl(value) {
  try { const url = new URL(value); return url.protocol === 'https:' && !url.username && !url.password; } catch { return false; }
}
export function nearBottom(element) { return element.scrollHeight - element.scrollTop - element.clientHeight < 100; }
export function shouldSend(event) { return event.key === 'Enter' && !event.shiftKey && !event.isComposing && !event.nativeEvent?.isComposing && event.keyCode !== 229; }
const record = value => !!value && typeof value === 'object' && !Array.isArray(value);
const strings = value => Array.isArray(value) && value.every(item => typeof item === 'string');
export function validChatReply(p, body) {
  return record(p) && p.conversation_id === body.conversation_id && p.client_message_id === body.client_message_id
    && p.revision === body.expected_revision + 1 && typeof p.answer === 'string'
    && typeof p.subject_id === 'string' && Number.isInteger(p.patient_revision) && p.patient_revision >= 0
    && (p.subject_label === undefined || p.subject_label === null || typeof p.subject_label === 'string')
    && record(p.patient_summary) && Object.values(p.patient_summary).every(value => ['string', 'number', 'boolean'].includes(typeof value))
    && strings(p.missing_features) && strings(p.missing_information) && strings(p.warnings)
    && Array.isArray(p.sources) && p.sources.every(entry => record(entry) && (!entry.source || record(entry.source)))
    && Array.isArray(p.agent_trace) && p.agent_trace.every(step => record(step) && typeof step.agent === 'string' && typeof step.status === 'string')
    && record(p.agent_results) && Object.values(p.agent_results).every(result => record(result) && record(result.payload))
    && typeof p.confirmation_required === 'boolean'
    && (p.confirmation === null ? !p.confirmation_required : record(p.confirmation) && typeof p.confirmation.token === 'string' && Number.isFinite(Date.parse(p.confirmation.expires_at_utc)));
}
export function chatError(error) {
  if (error.status === 404) return 'Hội thoại hết hạn hoặc token không còn hợp lệ. Tạo cuộc trò chuyện mới; dữ liệu cũ sẽ không được chuyển tiếp.';
  if (error.status === 409) return 'Hội thoại đang bận, revision xung đột hoặc xác nhận đã cũ. Không tự thay revision; thử lại nguyên yêu cầu hoặc tạo mới khi reset được xác nhận.';
  if (error.status === 429) return 'Đã chạm giới hạn lượt hoặc dung lượng. Chờ trước khi thử lại thủ công.';
  if (error.status === 503) return 'Chat backend chưa sẵn sàng.';
  if (!error.status || error.status >= 500) return 'Chưa biết máy chủ đã xử lý hay chưa. Thử lại nguyên yêu cầu để nhận đúng kết quả; không gửi lượt khác.';
  return 'Yêu cầu không được chấp nhận. Kiểm tra nội dung hoặc bắt đầu lại sau khi reset thành công.';
}
const initial = () => ({ session: null, messages: [], latest: null, pending: null, busy: false, error: null, unavailable: false, uncertain: false, consent: false, notice: '' });
// Memory only. A pending turn is immutable and remains the sole retry receipt.
export function createChatController(api = chatApi, uuid = () => crypto.randomUUID()) {
  let state = initial(), epoch = 0, disposed = false;
  const listeners = new Set();
  const update = (patch) => { if (!disposed) { state = { ...state, ...patch }; listeners.forEach(fn => fn()); } };
  async function run(pending) {
    if (state.busy || state.unavailable) return;
    const current = epoch;
    update({ busy: true, error: null });
    try {
      let session = state.session;
      if (!session) {
        const result = await api.create(state.consent);
        const p = result?.payload;
        if (!p?.conversation_id || !p?.conversation_token || p.revision !== 0) throw new ApiError('Invalid create', { kind: 'contract' });
        if (current !== epoch || disposed) return;
        session = p;
        update({ session });
      }
      const body = pending.body || Object.freeze({ conversation_id: session.conversation_id, client_message_id: pending.id, expected_revision: session.revision, ...pending.content });
      pending = Object.freeze({ ...pending, body });
      update({ pending });
      const response = await api.send(body, session.conversation_token);
      if (current !== epoch || disposed) return;
      const p = response?.payload;
      if (response.status !== 'ok' || !validChatReply(p, body)) throw new ApiError('Invalid reply', { kind: 'contract' });
      update({ session: { ...session, revision: p.revision }, latest: p, pending: null,
        consent: pending.content.action?.type === 'set_external_llm_consent' ? pending.content.action.granted : state.consent,
        messages: [...state.messages, { id: p.client_message_id + '-reply', role: 'assistant', payload: p }], notice: '', uncertain: false });
    } catch (error) {
      if (current === epoch) update({ error: chatError(error), unavailable: error.status === 404, uncertain: !error.status || error.status >= 500 });
    } finally { if (current === epoch) update({ busy: false }); }
  }
  return {
    getSnapshot: () => state,
    subscribe: fn => { listeners.add(fn); return () => listeners.delete(fn); },
    send(message) {
      const text = typeof message === 'string' ? message : '';
      if (state.busy || state.pending || state.unavailable || !text.trim() || text.length > MAX_MESSAGE) return false;
      const id = uuid(), pending = Object.freeze({ id, content: Object.freeze({ message: text }) });
      update({ pending, messages: [...state.messages, { id, role: 'user', text }] });
      void run(pending); return true;
    },
    action(action, label) {
      if (state.busy || state.pending || state.unavailable) return;
      const id = uuid(), pending = Object.freeze({ id, content: Object.freeze({ action: Object.freeze({ ...action }) }) });
      update({ pending, messages: [...state.messages, { id, role: 'user', text: label }] }); void run(pending);
    },
    setConsent(value) {
      if (state.busy || state.pending || state.unavailable) return;
      if (!state.session) update({ consent: value });
      else this.action({ type: 'set_external_llm_consent', granted: value, synthetic_data_only: value }, value ? 'Đồng ý gửi dữ liệu giả lập tối thiểu tới Gemini.' : 'Thu hồi đồng ý xử lý bên ngoài.');
    },
    retry() { if (state.pending) void run(state.pending); },
    async reset() {
      if (state.busy) return;
      // Unknown turn outcome must be resolved before reset's expected_revision is safe.
      if (state.pending && state.uncertain && !state.unavailable) { update({ error: 'Cần thử lại lượt chưa rõ kết quả trước khi reset. Chưa xác nhận xoá trên máy chủ.' }); return; }
      const current = epoch;
      update({ busy: true, error: null });
      try {
        if (state.session && !state.unavailable) {
          const response = await api.reset({ conversation_id: state.session.conversation_id, expected_revision: state.session.revision }, state.session.conversation_token);
          if (response?.payload?.reset !== true) throw new ApiError('Invalid reset', { kind: 'contract' });
        }
        const unavailable = state.unavailable;
        epoch++; update({ ...initial(), notice: unavailable ? 'Đã bỏ ngữ cảnh không truy cập được trên trình duyệt; chưa xác nhận máy chủ đã xoá.' : 'Đã bắt đầu phiên mới; reset máy chủ đã được xác nhận nếu có hội thoại.' });
      } catch (error) {
        if (current === epoch) update({ error: chatError(error), unavailable: error.status === 404 });
      } finally { update({ busy: false }); }
    },
    dispose() { disposed = true; epoch++; listeners.clear(); },
  };
}
