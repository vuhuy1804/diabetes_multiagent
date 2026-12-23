import React, { useEffect, useRef, useState, useSyncExternalStore } from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import Icon from './Icon.jsx';
import { FIELDS } from '../lib/patient.js';
import { createChatController, MAX_MESSAGE, nearBottom, safeChatUrl, shouldSend } from '../lib/chat.js';
import '../chat.css';

const GROUNDING = { grounded_kg: 'Có căn cứ KG', grounded_agent_results: 'Có căn cứ kết quả Agent', mixed: 'Căn cứ hỗn hợp', general_unverified: 'Kiến thức chung chưa kiểm chứng', none: 'Chưa có căn cứ' };
const KNOWLEDGE = { evidence: 'KG đã trả về bằng chứng', no_evidence: 'Không tìm thấy bằng chứng KG', error: 'Truy xuất KG gặp lỗi', skipped: 'Không truy xuất KG' };
const METHODS = { llm: 'Sinh bằng LLM', deterministic_fallback: 'Phản hồi dự phòng theo quy tắc', safety_template: 'Mẫu phản hồi an toàn' };
const AGENTS = { coordinator: 'Điều phối', explanation: 'Giải thích', kg_rag: 'Truy xuất KG', patient_data: 'Kiểm tra dữ liệu', dl_prediction: 'Deep Learning', deep_learning: 'Deep Learning', rule_based: 'Đối chiếu luật', intent_router: 'Định tuyến ý định' };
const STATUS = { ok: 'Hoàn tất', error: 'Gặp lỗi', skipped: 'Bỏ qua' };
const WARNINGS = { consent_required: 'Chưa đồng ý xử lý bên ngoài', privacy_guard: 'Nội dung bị giới hạn bởi bộ lọc riêng tư', not_configured: 'LLM chưa được bật/cấu hình', missing_api_key: 'Provider chưa sẵn sàng', provider_unavailable: 'Provider chưa sẵn sàng', rate_limited: 'Provider giới hạn lượt', quota_exhausted: 'Provider hết quota', timeout: 'Quá thời gian xử lý', network_error: 'Lỗi kết nối provider', invalid_structured_output: 'Phản hồi provider không đạt schema', safety_block: 'Nội dung bị chặn an toàn', token_budget_exceeded: 'Đã chạm ngân sách token', context_budget_exceeded: 'Đã chạm giới hạn ngữ cảnh', neo4j_unavailable: 'KG chưa sẵn sàng', unsafe_or_invalid_evidence: 'Bằng chứng không hợp lệ', grounding_validation_failed: 'Phản hồi không đạt kiểm tra căn cứ' };
const SUGGESTIONS = ['Bệnh tiểu đường là gì?', 'HbA1c là chỉ số gì?', 'Tôi muốn phân tích dữ liệu giả lập, cần cung cấp gì?'];
const fieldLabel = name => FIELDS.find(field => field.name === name)?.label || ({ symptoms: 'Triệu chứng được khai báo', test_context: 'Bối cảnh xét nghiệm' })[name] || 'Thông tin cần làm rõ';
Object.assign(WARNINGS, { generation_filtered: 'Một phần phản hồi không đạt kiểm tra và đã được loại bỏ', template_echo: 'Phản hồi lặp; đang dùng hướng dẫn theo ngữ cảnh', invalid_llm_plan: 'Chưa xác định được mục đích trao đổi' });
Object.assign(WARNINGS, { response_completed_by_server: 'Hệ thống đã bổ sung hướng dẫn an toàn để trả lời đầy đủ', evidence_not_relevant: 'Tri thức trả về chưa phù hợp với mục đích hiện tại', response_limit_exceeded: 'Phản hồi provider vượt giới hạn độ dài', provider_busy: 'Provider đang bận', missing_api_key: 'Chưa cấu hình khóa provider' });

export function AgentTrace({ trace, generationMethod, filtered }) {
  if (!Array.isArray(trace) || !trace.length) return null;
  return <details className="chat-details"><summary>Hoạt động Agent ({trace.length})</summary><ol className="chat-agent-trace">{trace.map((step, i) => <li key={i}>
    <span className="chat-agent-name">{AGENTS[step.agent] || 'Tác nhân chưa có nhãn'}</span>
    <span> · {STATUS[step.status] || 'Chưa rõ'}</span>
    {step.agent === 'explanation' && METHODS[generationMethod] && <span> · {METHODS[generationMethod]}{filtered ? ' · Đã lọc nội dung' : ''}</span>}
    {Number.isFinite(step.duration_ms) && step.duration_ms >= 0 && <span> · {Math.round(step.duration_ms)} ms</span>}
  </li>)}</ol></details>;
}

export function SafeMarkdown({ text, sources = [] }) {
  const urls = new Set(sources.map(entry => entry.source?.url).filter(safeChatUrl));
  return <ReactMarkdown remarkPlugins={[remarkGfm]} skipHtml components={{
    a: ({ href, children }) => safeChatUrl(href) && urls.has(href) ? <a href={href} target="_blank" rel="noopener noreferrer">{children}</a> : <span>{children}</span>,
    img: ({ alt }) => <span>{alt || '[Hình ảnh đã ẩn]'}</span>,
  }}>{typeof text === 'string' ? text : ''}</ReactMarkdown>;
}

export function ChatResponse({ payload: p }) {
  return <>
    <div className="chat-markdown"><SafeMarkdown text={p.answer} sources={Array.isArray(p.sources) ? p.sources : []}/></div>
    <div className="chat-badges">
      <span>{GROUNDING[p.grounding_status] || 'Trạng thái căn cứ chưa xác định'}</span>
      <span>{KNOWLEDGE[p.knowledge_status] || 'Trạng thái KG chưa xác định'}</span>
      <span className={p.availability_status === 'degraded' ? 'chat-degraded' : ''}>{p.availability_status === 'ready' ? 'Xử lý sẵn sàng' : p.availability_status === 'degraded' ? 'Chế độ hạn chế' : 'Chưa rõ trạng thái'}</span>
      <span>{METHODS[p.generation_method] || 'Chưa rõ cách sinh'}{p.generation_method === 'llm' && p.warnings?.includes('generation_filtered') ? ' · Đã lọc nội dung' : ''}</span>
      {p.warnings?.includes('response_completed_by_server') && <span>Có hướng dẫn do hệ thống bổ sung</span>}
      <span>{p.sources?.length ? `Đã dùng ${p.sources.length} nguồn KG trong câu trả lời` : 'Chưa dùng nguồn KG trong câu trả lời'}</span>
    </div>
    {p.history_truncated && <p className="chat-note">Lịch sử gửi tới mô hình đã được rút gọn theo giới hạn ngữ cảnh.</p>}
    {Array.isArray(p.warnings) && p.warnings.length > 0 && <p className="chat-note">{[...new Set(p.warnings.map(code => WARNINGS[code] || 'Có giới hạn xử lý; xem trạng thái căn cứ.'))].join(' · ')}</p>}
    {Array.isArray(p.sources) && p.sources.length > 0 && <details className="chat-details"><summary>Nguồn tham khảo ({p.sources.length})</summary>
      <p>Trích dẫn hợp lệ không xác nhận mọi phát biểu trong câu trả lời là đúng.</p>
      <ul>{p.sources.map((entry, i) => <li key={i}><strong>{entry.source?.title || 'Nguồn KG'}</strong> · {entry.source?.publisher || 'Chưa có nhà xuất bản'}<br/>
        <small>Mã hỗ trợ: {entry.support_id} · Fact: {entry.fact_id} · Tác nhân: {AGENTS[entry.agent] || 'Tác nhân khác'} · Yêu cầu gốc: {entry.origin_request_id}</small><br/>
        {safeChatUrl(entry.source?.url) ? <a href={entry.source.url} target="_blank" rel="noopener noreferrer">Mở nguồn HTTPS</a> : <span>Không có liên kết an toàn</span>}</li>)}</ul>
    </details>}
    <AgentTrace trace={p.agent_trace} generationMethod={p.generation_method} filtered={p.warnings?.includes('generation_filtered')}/>
    <AgentResults payload={p}/>
  </>;
}

function AgentResults({ payload }) {
  const entries = Object.entries(payload.agent_results || {}).filter(([, result]) => result.subject_id === payload.subject_id && result.patient_revision === payload.patient_revision);
  if (!entries.length) return null;
  return <details className="chat-details"><summary>Kết quả Agent tại lượt này · revision dữ liệu {payload.patient_revision}</summary><p>Nhãn dataset và score chưa hiệu chuẩn không phải chẩn đoán hoặc xác suất mắc bệnh. Kết quả chỉ áp dụng cho dữ liệu của lượt này.</p>{entries.map(([key, result]) => <div key={key}>
    <strong>{AGENTS[key] || 'Kết quả Agent'}</strong>
    {key === 'dl_prediction' && <p>Nhãn dataset: {String(result.payload?.prediction ?? 'Chưa có')} · model_score_class_1 (chưa hiệu chuẩn): {String(result.payload?.model_score_class_1 ?? 'Chưa có')}</p>}
    {key === 'rule_based' && <><p>Số luật kích hoạt: {result.payload?.triggered_rules_count ?? 'Chưa có'}</p><ul>{(result.payload?.flags || []).map((flag, i) => <li key={i}>{flag.title}: {flag.message}</li>)}</ul></>}
  </div>)}</details>;
}

function PatientPanel({ state, controller, now }) {
  const p = state.latest;
  if (!p) return <aside className="chat-patient"><h3>Ngữ cảnh dữ liệu</h3><p>Chưa có dữ liệu từ máy chủ. Chat độc lập với form báo cáo.</p></aside>;
  const fields = FIELDS.filter(field => Object.hasOwn(p.patient_summary || {}, field.name));
  const confirmation = p.confirmation;
  const valid = !state.pending && !state.busy && !state.unavailable && p.confirmation_required && confirmation?.subject_id === p.subject_id && confirmation?.patient_revision === p.patient_revision && Date.parse(confirmation?.expires_at_utc) > now && fields.length === 8;
  return <aside className="chat-patient" aria-label="Ngữ cảnh bệnh nhân giả lập"><h3>Ngữ cảnh dữ liệu</h3>
    <p>Chủ thể: <code>{p.subject_id}</code><br/>Revision dữ liệu: {p.patient_revision}</p>
    <dl>{fields.map(field => <div key={field.name}><dt>{field.label}</dt><dd>{String(p.patient_summary[field.name])} {field.suffix || ''}</dd></div>)}</dl>
    {!fields.length && <p>Chưa ghi nhận đặc trưng.</p>}
    {!!p.missing_features?.length && fields.length > 0 && <p>Còn thiếu: {p.missing_features.map(fieldLabel).join(', ')}</p>}
    {!!p.missing_information?.length && <ul>{p.missing_information.map((item, i) => <li key={i}>{fieldLabel(item)}</li>)}</ul>}
    <p>{Object.values(p.agent_results || {}).some(result => result.subject_id === p.subject_id && result.patient_revision === p.patient_revision) ? 'Có kết quả phù hợp revision tại lượt gần nhất.' : 'Lượt gần nhất không cung cấp kết quả Agent phù hợp revision hiện tại.'}</p>
    {confirmation && <section className="chat-confirmation" aria-label="Xác nhận phân tích"><h4>Xác nhận đúng 8 đặc trưng ở trên</h4><p>Revision {confirmation.patient_revision}. Chỉ bấm khi dữ liệu giả lập đã đúng. Thay đổi dữ liệu cần xác nhận lại.</p>
      <p>{valid ? `Hạn xác nhận: ${new Date(confirmation.expires_at_utc).toLocaleTimeString('vi-VN')}` : 'Xác nhận đã hết hạn, đang chờ xử lý hoặc không còn khả dụng. Yêu cầu phân tích lại để nhận xác nhận mới.'}</p>
      <button type="button" className="button-primary" disabled={!valid} onClick={() => controller.action({ type: 'confirm_assessment', confirmation_token: confirmation.token }, 'Xác nhận phân tích 8 đặc trưng giả lập đang hiển thị.')}>Xác nhận phân tích</button>
    </section>}
    <button type="button" className="button-secondary" disabled={state.busy || !!state.pending || state.unavailable} onClick={() => controller.action({ type: 'switch_subject' }, 'Chuyển sang chủ thể giả lập khác.')}>Đổi chủ thể</button>
  </aside>;
}

export default function ChatInterface({ backendOnline, active = true, controller: supplied }) {
  const [controller] = useState(() => supplied || createChatController());
  const state = useSyncExternalStore(controller.subscribe, controller.getSnapshot);
  const [draft, setDraft] = useState(''), [resetOpen, setResetOpen] = useState(false), [now, setNow] = useState(Date.now());
  const log = useRef(null), textarea = useRef(null), follow = useRef(true), composing = useRef(false), resetCancel = useRef(null), resetDialog = useRef(null);
  useEffect(() => { const timer = setInterval(() => setNow(Date.now()), 1000); return () => clearInterval(timer); }, []);
  useEffect(() => { if (active && follow.current && log.current) log.current.scrollTop = log.current.scrollHeight; }, [active, state.messages.length, state.busy, state.error]);
  useEffect(() => { if (resetOpen) { resetDialog.current?.showModal(); resetCancel.current?.focus(); } }, [resetOpen]);
  // The component stays mounted across mode switches. Async turn guards live in the controller.
  function send(text = draft) { if (controller.send(text)) { setDraft(''); textarea.current?.focus(); } }
  async function reset() { await controller.reset(); setResetOpen(false); if (!controller.getSnapshot().error) setDraft(''); textarea.current?.focus(); }
  const blocked = state.busy || !!state.pending || state.unavailable;
  return <section className="panel chat-shell" id="chat-interface" aria-label="GlycoMAS Assistant">
    <header className="chat-header"><div><h2><Icon name="spark" size={21}/> GlycoMAS Assistant</h2><p>{state.busy ? 'Đang chờ máy chủ xử lý…' : backendOnline ? 'Backend đã phản hồi kiểm tra kết nối' : 'Chưa xác minh kết nối backend'} · {state.session ? `Revision hội thoại ${state.session.revision}` : 'Chưa tạo hội thoại'}</p></div>
      <button type="button" className="button-secondary" disabled={state.busy} onClick={() => state.messages.length || state.session ? setResetOpen(true) : void controller.reset()}>Cuộc trò chuyện mới</button>
    </header>
    <div className="chat-consent"><label><input type="checkbox" checked={state.consent} disabled={blocked} onChange={event => controller.setConsent(event.target.checked)}/> Tôi đồng ý gửi nội dung và dữ liệu giả lập tối thiểu cần thiết tới Gemini.</label><p>Chỉ dùng dữ liệu tổng hợp; không nhập thông tin bệnh nhân thật hoặc thông tin định danh. Bộ lọc không bảo đảm loại bỏ mọi PII. Không đồng ý vẫn có thể dùng phản hồi theo quy tắc/tri thức ở chế độ hạn chế. Đây là demo học thuật, không thay chuyên gia y tế.</p></div>
    {resetOpen && <dialog ref={resetDialog} aria-label="Xác nhận cuộc trò chuyện mới" className="chat-reset" onCancel={() => { setResetOpen(false); textarea.current?.focus(); }}><p>Reset hội thoại hiện tại? Chỉ xoá ngữ cảnh đang dùng sau khi biết kết quả reset. Lượt chưa rõ kết quả cần được thử lại trước.</p><button ref={resetCancel} type="button" onClick={() => { setResetOpen(false); textarea.current?.focus(); }}>Giữ hội thoại</button> <button type="button" onClick={reset} disabled={state.busy}>Xác nhận tạo mới</button></dialog>}
    <div className="chat-layout"><div className="chat-main">
      <div ref={log} className="chat-log" role="log" aria-label="Tin nhắn hội thoại" aria-live="polite" aria-relevant="additions" onScroll={() => { follow.current = nearBottom(log.current); }}>
        {!state.messages.length && <div className="chat-empty"><div className="empty-icon"><Icon name="spark" size={30}/></div><h3>Bạn muốn tìm hiểu điều gì?</h3><p>Hỏi kiến thức hoặc bắt đầu với dữ liệu giả lập. Agent chỉ chạy theo nhu cầu của lượt trao đổi.</p><div className="chat-suggestions">{SUGGESTIONS.map(text => <button type="button" key={text} disabled={blocked} onClick={() => send(text)}>{text}<Icon name="arrow" size={16}/></button>)}</div></div>}
        {state.messages.map(message => <article key={message.id} className={`chat-message ${message.role}`} aria-label={message.role === 'user' ? 'Bạn' : 'GlycoMAS'}><strong className="chat-author">{message.role === 'user' ? 'Bạn' : 'GlycoMAS'}</strong>{message.role === 'user' ? <p className="chat-user-text">{message.text}</p> : <ChatResponse payload={message.payload}/>}</article>)}
        {state.busy && <p className="chat-wait" role="status"><span className="large-spinner"/> Đang chờ phản hồi; chưa có kết quả mới.</p>}
      </div>
      {state.notice && <p className="chat-note" role="status">{state.notice}</p>}
      {state.error && <div className="chat-error" role="alert"><p>{state.error}</p>{state.pending && !state.unavailable && <button type="button" className="button-secondary" disabled={state.busy} onClick={() => controller.retry()}>Thử lại nguyên yêu cầu</button>}</div>}
      <form className="chat-composer" onSubmit={event => { event.preventDefault(); send(); }}><label className="chat-input-label" htmlFor="chat-message">Tin nhắn cho GlycoMAS</label><div><textarea id="chat-message" ref={textarea} rows={3} value={draft} maxLength={MAX_MESSAGE} disabled={blocked} onChange={event => setDraft(event.target.value)} onCompositionStart={() => { composing.current = true; }} onCompositionEnd={() => { composing.current = false; }} onKeyDown={event => { if (!composing.current && shouldSend(event)) { event.preventDefault(); send(); } }} placeholder="Chỉ nhập dữ liệu giả lập…"/><button type="submit" className="button-primary" disabled={blocked || !draft.trim() || draft.trim().length > MAX_MESSAGE} aria-label="Gửi tin nhắn"><Icon name="arrow" size={20}/></button></div><small>Enter để gửi · Shift+Enter xuống dòng · {draft.length}/{MAX_MESSAGE}</small></form>
    </div><PatientPanel state={state} controller={controller} now={now}/></div>
  </section>;
}
