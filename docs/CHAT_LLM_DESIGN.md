# Thiết kế hội thoại Multi-Agent tích hợp LLM

**Original messages revision24/12/2026 — OFFLINE VERIFIED:** original user text là source of truth của UI/SQLite/History API/reload/resume, giữ whitespace/dấu/newline, không display opt-in/RAM restoration. `ContextBuilder` tự deepcopy/sanitize current message/history/notes để raw local history không lọt provider. Subject aliases/roles/local label maps và fingerprint state không nằm trong provider whitelist; assistant label plain text là metadata local, không rewrite medical content. Giữ grounding/medical safety/synthetic external authorization; local history không anonymized/encrypted.454 backend/75 frontend/23 actual Flask browser/build PASS;0 Gemini. [Báo cáo revision và evidence](PREDEPLOYMENT_CONVERSATION_HOTFIX.md). Các mốc bên dưới là lịch sử.

**Phase5.2C.1 —24/12/2026:** upstream applicability giữ UNKNOWN khi thiếu population/classic symptoms/crisis; evidence giữ full qualifiers/source review snapshots qua serialization và repository projection. Bảy lượt synthetic/selected IDs/metrics không đổi so A/B. Không đổi prompt/Composer/provider/DL/urgent policy;0 Gemini generation/count/retry. Candidate vẫn offline, Aura chỉ read-only export; Phase5.1 live BLOCKED503. [Review/parity/transcripts/limits](PHASE52C1_PREDEPLOYMENT_REVIEW.md). Các mốc dưới là lịch sử.

**Phase5.2 —24/12/2026: PARTIAL/offline candidate.** Cải thiện evidence upstream: age-needs capability, typed applicability và test-specific packet selection. Candidate provenance có version/locator; điều kiện cốt lõi nằm trong excerpt vì ContextBuilder không chuyển toàn bộ metadata sang prompt. Không biến UNKNOWN thành patient eligibility; direct knowledge query không nhận patient context. Grounding/completeness/Composer/provider/model/token/call budgets giữ nguyên. Guard dose sửa word boundary sau fixture chứng minh nhầm “đường … mg/dL” thành “uống … mg”. [Contract/nguồn/transcript/giới hạn](KNOWLEDGE_COVERAGE_PHASE52.md).0 Gemini; formal ADA2027 verification bị chặn; chưa deploy Aura. Phase5.1 live vẫn BLOCKED503. Các mốc bên dưới là lịch sử.

**Phase5.1 hiện hành:** response plan xác định knowledge/clinical update/action/safety và thứ tự; composer deterministic chạy sau grounding/completeness. Prompt hướng synthesis theo plan, segment một chức năng, không filler/lặp/claim mới; schema provider giữ nguyên, không thêm call hoặc tăng budget. Composer chỉ dedup exact text+citation/kind hoặc full-sentence action equivalence đã kiểm tra; khác qualifiers/IDs thì giữ. Metadata phản ánh final segments và `segment_origins`. Naturalness/useful LLM synthesis vẫn PARTIAL trên mock, live không verified; xem [contract](architecture.md#phase51--response-planning-và-composition) và [evaluation](DEVELOPMENT_STATUS.md#phase51--final-response-quality). User-reported manual fallback4.7 được phân biệt với live/academic acceptance.

**Final refinement —23/12/2026:** đã triển khai knowledge-needs routing, clinical fallback giữ selected evidence, post-filter completeness và perspective. Prompt rút instructions trùng; reservation vẫn UTF8 byte upper bound+256, không actual Gemini tokens; không tăng budget. Canonical equivalence hỗ trợ grouping/reordering khi mọi cited fact hiện diện, không arbitrary entailment. Origin counts phân biệt validated LLM/server; KG+policy là mixed.367 backend,50 KG+16 TLS,72 frontend,17 browser/build PASS;0 Gemini. Live candidate cũ unavailable/live acceptance chưa chạy. [Contract](architecture.md#phase47-final-quality-refinement), [rubric/evidence](DEVELOPMENT_STATUS.md#phase47-final-quality-refinement--23122026). Mốc trước refinement bên dưới giữ làm lịch sử.

**Cập nhật Phase4.7 —23/12/2026:** đã triển khai current intent first, suspend/resume objective, per-subject context, post-validation knowledge completeness và pseudonymization chỉ synthetic. UI hiện dùng default AI theo local-demo config/Settings và SQLite persistent history; source `demo_configuration` không phải explicit consent. Thay thiết kế RAM-only/checkbox bắt buộc ở các mục baseline lịch sử bên dưới. Contract/schema/access boundary hiện hành ở [architecture](architecture.md#phase47--persistent-chat-và-current-intent-first), source map ở AGENT_MAP, bằng chứng352 backend/16 TLS/72 frontend/15 browser PASS ở DEVELOPMENT_STATUS.0 Gemini; live quality chưa nghiệm thu, không G5.

Mốc: **23/12/2026 — Giai đoạn 1**. Baseline source: `5a58a485994a3ed34f26fa070d600dc32077a80c`; working tree sạch trước nhiệm vụ. Nguồn yêu cầu: bản giao việc “NÂNG CẤP GLYCOMAS…” người dùng đính kèm trong phiên này, đặc biệt mục 18 chỉ cho phép phân tích/thiết kế và cập nhật Markdown.

**Cập nhật Giai đoạn 4.6 — 23/12/2026:** đã thêm diagnostics/completeness/fallback/relevance và kiểm tra trace qua Flask thật. Live được cấp cap8+8 nhưng dừng sau **1 generation/1 count** ở A1 do Gemini503, đồng thời Neo4j unavailable; còn lại NOT RUN. Chưa chứng minh cải thiện fluency/filtering bằng candidate live hoặc đủ điều kiện G5. Contract ở [ARCHITECTURE](ARCHITECTURE.md), review/evidence ở [DEVELOPMENT_STATUS](DEVELOPMENT_STATUS.md). Mục1 là baseline lịch sử.

**Tiếp tục G4.6, vòng2 cùng ngày:** ngân sách mới8+8, nhưng mandatory Neo4j preflight gặp TLS SSLCertVerificationError/code19 sau TCP PASS; **0 generation/0 count**, tất cả scenarios NOT RUN. Không sửa prompt/grounding/routing; chưa xác định lỗi riêng Codex/server/CA/proxy hoặc database/auth state. Hai JSON vòng1 giữ nguyên, artifact vòng2 riêng; ảnh trace cũ bị test ghi đè và hạn chế được nêu rõ ở DEVELOPMENT_STATUS cùng hướng dẫn local preflight. Không coi vòng2 là live candidate quality đã được đánh giá hoặc G5 READY.

**Diagnostic Aura TLS tiếp theo:** verified-chain/root-fingerprint comparison xác nhận SSL.com TLS RSA Root CA2022 thiếu trong current Default/Driver/Windows CA set, có trong Certifi và isolated Certifi TLS PASS. Hai fresh runtime paths cùng env vẫn fail, source launcher backend đặt SSL_CERT_FILE khác direct invocation. Chưa sửa trust/launcher/Agent/LLM policy; proposal cần duyệt và driver/read-only retrieval còn NOT RUN. Task này0 Gemini; xem DEVELOPMENT_STATUS thay vì suy live conversation đã phục hồi.

**Implementation TLS sau phê duyệt:** shared PowerShell bootstrap đã đồng nhất backend/evaluation/tools; fresh driver/auth/query/type2 và actual Chat API dùng f05/NIDDK, grounded_kg/deterministic_fallback PASS. Không sửa Agent/LLM/grounding logic;0 Gemini trong task này. Các đoạn diagnostic/vòng2 phía trên là lịch sử trước fix, không phải blocker hiện tại. G4.6 live quality vẫn chờ phê duyệt phạm vi/budget mới; bằng chứng ở [DEVELOPMENT_STATUS](DEVELOPMENT_STATUS.md).

## 1. Baseline đã đối chiếu source

Mốc runtime activation sau TLS fix23/12/2026: confirmed nhiều backend cùng localhost5000, một instance cũ disabled dù .env/factory mới enabled. Sau restart được người dùng duyệt, một listener và external_processing=true PASS; port guard ở Python entrypoint ngăn sequential duplicate start. Production factory + mocked generation/consent/user-question/fresh subprocesses PASS;11 test mới nằm trong314 backend regression. Chỉ sửa init-error classification và UI labels, không đổi prompt/grounding/consent/budget. Task này0 Gemini; chưa xác minh live generation/quality. Chi tiết và provenance ở DEVELOPMENT_STATUS.

| Thành phần | Hành vi thực tế và hệ quả thiết kế | Nguồn đã đọc |
|---|---|---|
| Knowledge API | `/api/knowledge/query` sinh UUID mỗi request và gọi trực tiếp KG, không qua Coordinator/Explanation; không nhận history hoặc conversation ID | `backend/api/routes.py::knowledge_query` |
| KG | `KGRAGAgent.run` bọc `KnowledgeRetrievalService.query`; topic aliases + lexical Fact ranking, mặc định 4 Fact; answer ghép nguyên văn excerpt. `no_evidence` là thành công, evidence rỗng; lỗi DB là `neo4j_unavailable` | `backend/agents/kg_rag_agent.py`; `backend/services/knowledge_service.py::query/_no_evidence` |
| Coordinator | Agent object được inject, gọi đồng bộ tuần tự; `run` cần features, chạy Patient → DL → Rules → KG nếu có question. `_invoke` kiểm tra envelope/identity/request ID rồi che raw exception; chưa schema hóa đầy đủ payload | `backend/coordinator/coordinator_agent.py::run/_invoke` |
| Explanation | `run(request_id, workflow)` gọi `build_report`, chỉ chấp nhận workflow hoàn tất/nhất quán; version `explanation-template-v1`. Không có LLM hoặc phương thức hội thoại | `backend/agents/explanation_agent.py`; `backend/explanation/report_builder.py::_validate_workflow/build_report` |
| Legacy reports | `run_with_explanation` thêm bước thứ 5, bỏ Explanation khi upstream lỗi. `/report/generate` audit tại route; `/assess` full 6 bước với chính sách lỗi audit riêng | Coordinator; `backend/api/routes.py::generate_explanation_report/assess` |
| Contracts/patient | `AgentMessage` có status `ok/error/skipped`, request_id, payload, evidence, version, error; không tự runtime-validate. `normalize_patient_features` đòi đủ đúng 8 features; chưa có partial patient state | `backend/core/contracts.py`; `features.py`; `patient_data.py` |
| React | `App.submit` gửi một question, thay `response` cũ; KnowledgeForm/View trình bày một cặp hỏi/đáp. Không có messages list, intent, patient collection hoặc reset server state. Report gọi `/report/generate` | `frontend/src/App.jsx`; `lib/api.js`; `components/KnowledgeForm.jsx`; `KnowledgeView.jsx` |
| Dependency/config | `requirements.txt` chưa khai báo SDK LLM; frontend chỉ React/ReactDOM, chưa có Markdown renderer hoặc DOM test runner. `.env.example` có `EXPLANATION_MODE=template` nhưng Explanation hiện không đọc biến này | manifests; `.env.example`; Explanation và wiring routes |

Tests đã đọc assertion có liên quan: `test_kg_phase2.py` phân biệt no_evidence/DB failure; `test_coordinator_phase5.py` kiểm tra thứ tự/request_id/skip; `test_report_workflow_phase6.py` kiểm tra report 5 bước, source/citation và legacy; `frontend/tests/knowledge_mode.test.mjs` kiểm tra question-only và response. Đây là đối chiếu code test, **không phải test đã chạy trong phiên**. Docstring đầu Coordinator nói chưa có Explanation/Monitoring đã lỗi thời so với method body.

## 2. Kiến trúc đề xuất và workflow

Giữ một Flask process và các Agent đang có. Thêm `CoordinatorAgent.run_chat()` làm entrypoint điều phối hội thoại; ConversationStore, IntentRouter, ContextBuilder và safety/grounding là thành phần hỗ trợ, không hình thành một orchestrator cạnh tranh. Explanation vẫn là Agent tạo phản hồi; LLMService chỉ thực hiện giao tiếp provider.

```mermaid
flowchart TD
    UI[React Chat] --> API[Chat API: validate, capability, limits]
    API --> S[ConversationStore: lock, deduplicate, revision]
    S --> C[CoordinatorAgent.run_chat]
    C --> G{Safety trước generation}
    G -->|Khẩn cấp hoặc yêu cầu bị giới hạn| SAFE[Phản hồi an toàn deterministic]
    G -->|Tiếp tục| I[IntentRouter: deterministic hoặc LLM plan đã validate]
    I --> P{Coordinator chọn nhánh}
    P -->|Kiến thức hoặc follow-up| Q[Resolve topic và tạo query độc lập]
    Q --> KG[KGRAGAgent → Neo4j]
    P -->|Cung cấp dữ liệu| PC[Validate partial patient context]
    P -->|Phân tích đã xác nhận và đủ dữ liệu| RUN[Coordinator.run: Patient → DL → Rules, KG tùy chọn]
    P -->|Chào hỏi, thiếu dữ liệu, ngoài phạm vi| CT[Context và câu hỏi bổ sung]
    KG --> EX[ExplanationAgent.respond_chat]
    PC --> EX
    RUN --> EX
    CT --> EX
    EX --> L[LLMService: generate JSON có schema]
    L --> V[Validate schema, grounding, safety]
    V -->|Không đạt hoặc dependency lỗi| FB[Fallback có thông báo giới hạn]
    V -->|Đạt| SAVE[Commit state nguyên tử]
    SAFE --> SAVE
    FB --> SAVE
    SAVE --> RES[AgentMessage + metadata chat]
    RES --> UI
```

Giữ `run`, `run_with_explanation`, `run_full_with_monitoring` và `ExplanationAgent.run` tương thích. Nhánh phân tích trong chat tái dùng `Coordinator.run(request_id=...)`, lấy results/evidence/steps thật, rồi gọi `respond_chat`; không gọi HTTP loopback hoặc dựng kết quả giả để qua `build_report`. Chat không gọi Monitoring và không mở rộng whitelist audit; legacy report/assess giữ policy hiện có.

## 3. ExplanationAgent và LLMService

Giai đoạn 2 có foundation; Giai đoạn 3 thêm run_chat/respond_chat và Chat API; Giai đoạn 4 thêm React. Giai đoạn 4.5 giữ kiến trúc/provider/SDK/public API và budgets, cải tiến deterministic extraction có provenance, structured observations/objective và selective KG. Plan LLM không sửa patient values. Grounding hiện hỗ trợ canonical paraphrase có giới hạn và partial filtering thay whole-excerpt-only G3; Agent summary vẫn exact. Chưa có semantic entailment verifier tổng quát hoặc triage đã kiểm định. Workflow chi tiết do ARCHITECTURE sở hữu.

- Inject `LLMService` tùy chọn vào ExplanationAgent; không import SDK hay lấy env trong business method. Không cấu hình LLM vẫn dùng report legacy bình thường.
- `respond_chat(request_id, context)` nhận ChatContext đã giới hạn: message, intent, recent history cùng subject, patient values có provenance, missing fields, Agent results thật và KG snapshot/error state. Trả `AgentMessage(agent='explanation')` riêng cho chat, không giả report.
- Interface đã có: `LLMService.generate(request, schema, budget, max_output, consent) → LLMResult`; request tách system/data JSON. LLMResult có validated output, input/output tokens, latency, provider/model. Enum lỗi thực tế và cấu hình xem ARCHITECTURE; transport/client/clock hỗ trợ injection. Gemini là adapter duy nhất.
- Output generation gồm `segments[{kind, text, support_ids}]` và `follow_up_questions`; kind chỉ gồm `kg`, `agent_result`, `general`, `limitation`. Không nhận prediction, flags, source URL hoặc action tùy ý từ model. Backend tạo `answer` và source list sau validation; số liệu model được render từ result thật.
- Hướng dẫn system cố định tiếng Việt; user/history/excerpt luôn được serialize thành data có nhãn, không nâng thành system/developer instruction. Không cấp tools, filesystem, database write, web search hoặc code execution cho LLM.
- SDK timeout và **max_retries=0**; không tự sửa JSON bằng lần gọi LLM thứ ba. Lỗi trả fallback đã chọn và warning an toàn, không log exception/prompt. Tách readiness chat khỏi readiness Explanation template.

Plan ngôn ngữ tự nhiên của IntentRouter có thể dùng cùng LLMService, nhưng không giao quyền điều phối cho LLM. Schema plan: intent enum, topic_reference, standalone_query, subject_change, candidate_updates có text span gốc, needs_clarification. Không tin plan cho đến khi Coordinator kiểm tra allowlist, provenance, subject và điều kiện thực thi.

## 4. Conversation state và patient context

**Đề xuất chọn server-side in-memory**: client chỉ gửi message/action và ID; không gửi lịch sử hoặc Agent results. So với client-side history, cách này đơn giản hơn để giữ provenance, thứ tự và xóa dữ liệu; đổi lại state mất khi restart và chỉ đúng trong **một process**. Chưa dùng Redis/DB hoặc provider-hosted conversation.

| Nội dung | Giới hạn/hành vi đề xuất |
|---|---|
| Identity | UUID conversation_id khác request_id mỗi turn; capability token riêng do server cấp, gửi bằng header, không đưa vào URL/log. Đây là kiểm soát truy cập demo, chưa thay authentication production |
| Retention | Idle TTL 30 phút, hard lifetime 2 giờ; hết hạn thì xóa nội dung và kết quả, không tự gia hạn cuộc đã hết hạn |
| Capacity | Tối đa 100 conversations; 256 KiB JSON UTF-8/state, 16 MiB nội dung toàn store; tính cả history, result cache và dedup response, cộng overhead Python cần đo khi test. Hết dung lượng: dọn expired, còn đầy trả 429, không đẩy cuộc đang hoạt động ra im lặng |
| History | Giữ tối đa 20 cặp user/assistant; LLM nhận tối đa 6 cặp liên quan và current message. Loại cặp cũ đồng bộ, báo history_truncated. Không summary bằng LLM ở bản đầu |
| Structured memory | current_topic, subject_id, intent, pending_question, missing_information, patient_revision, assessment request/confirmation, results snapshot, revision, timestamps |
| Concurrency | Lock registry ngắn cho create/lookup/reserve/capacity; lock mỗi conversation cho toàn turn và commit, không giữ global lock khi gọi mạng. Turn đang chạy trả 409 conversation_busy cho turn/reset khác; expired/in-flight entry được pin đến cleanup |
| Consistency | `expected_revision` chống overwrite. Clone state để xử lý, commit user+assistant/result một lần. Không commit nửa turn; lỗi hạ tầng chưa có response dùng được không tăng revision |
| Duplicate | Cùng client_message_id + cùng body trả response đã commit trước khi xét revision, không gọi lại Agent/LLM; khác body trả 409. Cache 20 turn cùng history; lưu ID/receipt gọn cho tối đa 100 turn/cuộc trong byte budget, receipt đã hết response trả 409 duplicate_response_expired, không chạy lại. Đạt 100 turn yêu cầu New Chat |

HTTP thành công nhưng mất response vẫn retry được bằng cùng ID. Trong lúc xử lý, duplicate trả busy. Không hứa exactly-once billing khi process chết sau provider call: server không có durable journal, restart mất state và không tự replay.

Patient state tách `validated_features` khỏi `candidate_updates` và `context_notes` (triệu chứng/bối cảnh do user khai). Mỗi value giữ user turn ID, subject_id, đơn vị nếu cần và revision; nguồn là lời khai, không phải xét nghiệm đã xác minh. Không lấy assistant text hoặc summary làm patient source. Không thu tên/địa chỉ khi chỉ cần alias subject trong session; lọc tên khỏi payload gửi provider khi làm được.

- Extract deterministic cho dữ liệu rõ; với lời nói linh hoạt, LLM chỉ đề xuất value + đoạn trích có vị trí trong user message. Kiểm tra span tồn tại **chưa đủ**: phải kiểm tra phủ định, chủ thể và đơn vị; trường mơ hồ phải hỏi user xác nhận trước khi ghi. Dùng schema từng field dựa trên constants hiện có, không gọi validator đủ 8 fields với dữ liệu giả điền mặc định.
- Không biết khác `0`, khác `No Info`; chỉ đặt category `No Info` khi người dùng thực sự chọn giá trị này. Không suy gender từ đại từ/tên hoặc âm tính tiền sử từ việc người dùng không nhắc.
- HbA1c cần rõ đơn vị %, glucose cần rõ mg/dL; không tự đổi mmol/L hoặc diễn giải số mơ hồ ở bản đầu. Yêu cầu nhập lại đơn vị canonical; conversion chỉ thêm khi có contract/test riêng được duyệt.
- Sửa dữ liệu làm tăng patient_revision, bỏ kết quả cũ và confirmation đang chờ. Đủ 8 field thì gọi PatientDataAgent normalize lần cuối, hiển thị bản tóm tắt và yêu cầu **xác nhận chạy phân tích bộ này**; token xác nhận server gắn subject_id + patient_revision, hết hạn 5 phút và dùng một lần. “Có” chung chung không tự kích hoạt inference. PatientDataAgent vẫn được workflow validate lại trước DL.
- “Có nên đi khám không?” dùng triệu chứng/bối cảnh để hỏi bổ sung hoặc nêu giới hạn; không ép đủ 8 features khi user không yêu cầu phân tích model. Câu “Thầy Quế…” được hiểu là chủ thể hội thoại, không phải tên cần tìm như thực thể Neo4j.
- Chuyển người: dấu hiệu rõ tạo subject mới, xóa patient/results/pending confirmation và **không gửi history của subject cũ tới LLM**. Chủ thể mơ hồ thì hỏi lại trước khi nhận features/phân tích. UI có nút “Đổi người đang trao đổi” để bảo đảm đường đi rõ ràng; không cam kết heuristic/LLM nhận ra mọi chuyển chủ thể ngầm.
- Reset xóa toàn bộ conversation; New Chat reset cuộc cũ rồi tạo ID/token mới. Không persist browser storage hoặc audit. Nếu reset thất bại, UI giữ trạng thái báo lỗi và không tuyên bố dữ liệu server đã bị xóa.

## 5. Intent routing và điều phối

Ưu tiên: safety trước → xác định subject → giải quyết pending action → intent → điều kiện gọi Agent. IntentRouter dùng luật cho greeting/confirmation rõ ràng; trường hợp phức tạp dùng một structured plan call. Confidence thấp hoặc plan sai thì hỏi làm rõ, không tự chạy DL.

| Intent/điều kiện | Coordinator làm gì |
|---|---|
| EMERGENCY | Template khuyến nghị tìm hỗ trợ y tế khẩn cấp tại nơi người dùng ở; không chờ LLM/KG/đủ features, không tự chẩn đoán nguyên nhân |
| GENERAL_CHAT | Trả giới thiệu ngắn deterministic; không DL/Rules/KG |
| KNOWLEDGE_QUERY | Query độc lập → KG → Explanation generation |
| FOLLOW_UP / CLARIFICATION | Ưu tiên action objective trước topic; “nên làm gì” dùng screening query/context, “chỉ số đó”/comparison giữ referent trước khi cập nhật topic. Không chắc reference thì hỏi lại. Kết quả cũ chỉ dùng snapshot còn khớp subject/patient_revision |
| PERSONAL_ASSESSMENT | Phân biệt hỏi hỗ trợ đi khám với yêu cầu chạy model; chỉ hỏi các thông tin cần cho mục đích đó. Đủ bộ model vẫn phải chờ xác nhận |
| PROVIDE_INFORMATION | Validate features và typed observations/corrections, missing fields theo objective; xem xét KG cho triệu chứng/lịch sử xét nghiệm, không tự inference |
| Explicit confirm_assessment hợp lệ | Tái dùng `Coordinator.run` với features canonical và cùng request_id. KG chỉ khi có query liên quan, không truy vấn bằng tên người |
| OUT_OF_SCOPE / thuốc, liều, chẩn đoán chắc chắn | Nêu phạm vi/giới hạn an toàn; không gọi model để hợp thức hóa kết luận |

Query cuối cùng phải qua `validate_question` 3–500 ký tự. Message chat có thể 1–2.000 ký tự để nhận “có/không”; không nới validator legacy. Rewrite chỉ giải quyết reference dựa trên user context/topic; kiểm tra không tự chèn con số, bệnh sử hoặc điều kiện y khoa mới. Nếu rewrite dài/mơ hồ, hỏi lại thay vì cắt mất ý hoặc tin LLM hoàn toàn.

## 6. Neo4j, grounding, safety và fallback

Tách **provenance** khỏi **availability**: `grounding_status` là `grounded_kg/grounded_agent_results/mixed/general_unverified/none`; `availability_status` là `ready/degraded`. Đồng thời giữ `knowledge_status=evidence/no_evidence/error/skipped` và `generation_method=llm/deterministic_fallback/safety_template`. Không biến degraded thành một loại evidence.

| Trạng thái KG | Phản hồi đề xuất |
|---|---|
| Có evidence | Chỉ dùng snapshot thật, cùng request_id. Backend tạo support IDs và source metadata; LLM tổng hợp nội dung có hỗ trợ. Phần ngoài evidence nếu được phép phải ở segment `general`, không mang nhãn grounded |
| no_evidence | KG thành công nhưng không hỗ trợ câu hỏi. Có thể giải thích giáo dục chung rủi ro thấp, đánh dấu `general_unverified`, sources rỗng, câu giới hạn do backend thêm. Câu nguy cơ cao chỉ nêu giới hạn/hỏi lại/tìm hỗ trợ chuyên môn |
| Neo4j lỗi | `knowledge_status=error`, availability degraded, warning `neo4j_unavailable`; không đổi thành no_evidence hoặc dùng JSON offline giả thành evidence live. Chỉ trả nội dung giới hạn an toàn nếu có |

Kiểm tra sau generation: schema strict/extra fields, độ dài, support IDs thuộc snapshot thực sự gửi, không URL model sinh; Agent summary exact; chặn chẩn đoán/thuốc/liều/xác suất bệnh. Từ G4.5, KG cho canonical paraphrase rất hẹp giữ thứ tự/số/đơn vị/phủ định/modality/dấu câu; chưa chứng minh semantic entailment của paraphrase tự do. General cho phép mô tả patient facts có provenance hiện tại, không đòi KG chứng minh lời khai tuổi/triệu chứng, vẫn chặn numeric threshold/Agent result mới và citation giả. Claim sai được lọc riêng; phần còn hợp lệ dùng llm + generation_filtered/degraded, hết phần hợp lệ mới fallback. Literal fallback echo được đánh dấu deterministic_fallback/template_echo. Nguồn chỉ theo segments cuối; có KG được truy xuất không đồng nghĩa mọi answer được KG hỗ trợ.

Grounding không dừng ở kiểm tra ID: mỗi segment grounded phải có support, kiểm tra số/đơn vị và đoạn evidence tương ứng; segment có claim ngoài nguồn, thiếu hỗ trợ hoặc không kiểm chứng được sẽ bị từ chối và thay bằng excerpt/template từ nguồn thật. Các câu diễn giải còn lại vẫn cần manual review; rule/lexical checks và JSON Schema không chứng minh entailment hay an toàn y khoa tuyệt đối. Không thêm một “LLM judge” rồi coi đó là kiểm định.

LLM timeout/auth/rate limit/invalid output/citation giả → fallback deterministic từ evidence/result hợp lệ nếu có, hoặc giới thiệu/giới hạn/hỏi lại từ template; trả availability degraded cùng warning enum. Không có model result thật thì không dựng prediction để trả lời. DL/Rules lỗi giữ status lỗi riêng và không sinh báo cáo chẩn đoán. Safety template không phụ thuộc availability LLM.

Safety trước generation dựa vào nhóm tín hiệu khẩn cấp, yêu cầu thuốc/liều/chẩn đoán và ngữ cảnh phủ định; kết hợp plan đã validate nhưng không phụ thuộc hoàn toàn vào LLM. Bộ pattern/fixture cần review trong Giai đoạn 3, chưa coi danh sách kỹ thuật là triage đã được thẩm định lâm sàng. Chặn prompt injection user/retrieved content bằng ranh giới instruction, schema/action allowlist và đối chiếu kết quả thật; vẫn ghi nhận residual risk của nội dung tự do.

### Bổ sung G4.6 trong kiến trúc hiện tại

Giữ schema/API/provider/budgets và bounded grounding, không dùng lexical similarity/citation ID hoặc LLM tự chấm làm entailment proof. Thêm evaluation-only sink theo segment/reason và provider safe diagnostics; candidate text chỉ synthetic opt-in, không production logs/audit/HTTP. Phân biệt candidate/schema/grounding/safety/filtered/completeness/final. Trường hợp cụ thể của các lượt manual cũ vẫn không thể xác minh nếu không có candidate.

Final response phải còn phục vụ intent: action bị lọc hoặc chỉ còn questions được bổ sung guidance server đã xác định, giữ phần hợp lệ, không thêm call sửa. Metadata warnings response_completed_by_server/generation_filtered + method/source usage nói rõ origin. Fallback synthesis cả context khi KG lỗi/không có evidence và có bước hành động/chuẩn bị thận trọng. Screening facts được chọn theo topical goal, tách retrieved/selected/sent/used; UI không đồng nhất retrieval thành grounding.

Offline browser nay thêm actual Flask/JSON/controller/DOM với LLM disabled, không chỉ frontend fixture; trace2 rows hiển thị đúng. Lỗi marker-only manual vẫn chưa tái hiện. Live harness8+8/no retry/ledger-before-dispatch được duyệt trong G4.6; đã dừng đúng khi503, không dùng cap còn lại. Chi tiết301 backend/61 frontend/18 mock browser/1 Flask-browser/build và token usage UNKNOWN ở DEVELOPMENT_STATUS. Không coi offline PASS hoặc fallback A1 là chất lượng5 lượt đã PASS.

## 7. Provider/model, chi phí và cấu hình

**Đã duyệt: Google Gemini Developer API Free Tier**, SDK chính thức `google-genai==1.56.0`, JSON Schema validator `jsonschema==4.25.1`; đã cài trong `.venv` Python 3.13.3 của project và `pip check` PASS. Pin SDK để kiểm thử contract v1beta/GenerateContent đã chọn, không tự chạy theo major SDK mới. Không có OpenAI adapter; Ollama chỉ là mở rộng tương lai.

Đối chiếu tài liệu chính thức ngày **23/12/2026**:

- [`gemini-2.5-flash-lite`](https://ai.google.dev/gemini-api/docs/models/gemini-2.5-flash-lite) có Free Tier/Structured Outputs nhưng Google giới hạn truy cập 2.5 cho người đã dùng trước. Đây là lựa chọn ưu tiên ở phiên Giai đoạn 2; không probe model này trong phiên live sau đó.
- **Ưu tiên hiện tại theo người dùng:** [`gemini-3.5-flash-lite`](https://ai.google.dev/gemini-api/docs/models/gemini-3.5-flash-lite), stable, có Free Tier/Structured Outputs trong docs. .env và mẫu config dùng 3.5. Basic/schema PASS lần 1; Structured Outputs/tiếng Việt/HbA1c PASS lần 2 với SDK 1.56.0; follow-up lần 2 BLOCKED HTTP 503 UNAVAILABLE. Giữ cấu hình, không fallback/nâng SDK/tăng timeout vì chưa có bằng chứng cần đổi. Không tuyên bố quota/billing/độ ổn định hay toàn integration đã được xác minh.
- [Pricing](https://ai.google.dev/gemini-api/docs/pricing) nêu Free Tier có thể dùng nội dung cải thiện sản phẩm. Chỉ dùng dữ liệu giả lập, không thông tin định danh hoặc dữ liệu y tế thật. [Rate limits](https://ai.google.dev/gemini-api/docs/rate-limits) theo project và RPM/TPM/RPD; xem hạn mức của project trong AI Studio, không hardcode một quota chung.
- [Structured Outputs](https://ai.google.dev/gemini-api/docs/structured-output), [SDK](https://googleapis.github.io/python-genai/) và [types tại tag đã pin](https://github.com/googleapis/python-genai/blob/v1.56.0/google/genai/types.py) là căn cứ cho response_json_schema, HttpOptions timeout và HttpRetryOptions(attempts=1). SDK retries mặc định phải tắt rõ ràng; schema hợp lệ không bảo đảm claim y khoa đúng.

Budget đã có trong `TurnBudget`: tối đa **2 generation calls/turn**, tổng reservation input ≤6.000, output ≤1.400 tokens; cùng object phải được truyền qua plan/generation khi tích hợp Giai đoạn 3. Caller chia output, ví dụ plan 400 + generation 1.000. Retry tự động bằng 0; reservation không hoàn lại khi generation lỗi vì usage có thể không biết. 2.5 tắt thinking; 3.5 dùng giới hạn output/model default, usage cộng candidates + thoughts. Response usage vượt reservation bị từ chối và khóa budget còn lại.

ContextBuilder dùng **UTF-8 bytes + framing allowance làm admission reservation bảo thủ**, không phải tokenizer chính xác. G4.5 giữ objective và typed observations/features/results theo subject ngoài history, bỏ assistant dài nguyên message và history cũ/legacy notes trước evidence; không cắt nửa claim hoặc im lặng bỏ structured patient. Giữ giới hạn tối đa 6 cặp history/4 Fact và input budgets; không tăng cap hoặc thêm summary call. Prompt bỏ fallback mẫu để giảm echo; hỏi thiếu bằng tiếng Việt. Adapter vẫn count_tokens trước generation, thêm schema/framing allowance và no retry, tối đa **4 HTTP requests/turn** (2 count + 2 generate). Source IDs phải thuộc context còn lại. Không suy chất lượng hoặc budget provider thật từ mock.

Config đã có trong `.env.example`: `LLM_ENABLED=false`, `LLM_PROVIDER=gemini`, `LLM_MODEL=gemini-3.5-flash-lite`, `GEMINI_API_KEY`, `LLM_TIMEOUT_SECONDS=12`, `LLM_MAX_CALLS_PER_TURN=2`, `LLM_MAX_INPUT_TOKENS=6000`, `LLM_MAX_OUTPUT_TOKENS=1400`, `LLM_MAX_RETRIES=0`, và các `CHAT_*` về TTL/lifetime/capacity/history/bytes/max turns. LLMSettings vẫn giữ default fallback 2.5 khi thiếu hẳn biến model, nên cần cấu hình model tường minh như mẫu; không fallback runtime khi lỗi. Không sửa `.env` thật. Endpoint Developer API HTTPS cố định, `vertexai=False`, không tools/Search/cache/session. `EXPLANATION_MODE` không đổi report sang LLM.

SDK/API key không chứng minh được project chưa billing: phải dùng **project không bật billing** do người dùng tạo và xác minh trong AI Studio. Code không bật billing, không đổi model/provider hoặc dùng tools trả phí. Allowlist chỉ xác minh Free Tier trong docs, không tier riêng của key. Phiên Giai đoạn 2 chưa gọi API; phiên live tiếp theo đã dispatch 2 count + 2 generation, dừng khi test 2 gặp provider_unavailable. Bằng chứng/giới hạn ở DEVELOPMENT_STATUS.

Live lần 2 được cấp riêng 2 generation/2 count, không Basic; đã dùng đúng cap, 1 generation thành công và 1 lỗi 503. Error handling nay giữ public code/string, kèm `.diagnostics` internal whitelist (exception class/HTTP/provider status-reason/category/Retry-After), không raw body/header/request ID/key/history. HTTP 400/422 có diagnostic invalid_request, 5xx service_unavailable, validation SDK sdk_error; timeout/network/quota/rate-limit tách rõ. Không suy HTTP nếu thiếu metadata. Contract thực tế xem ARCHITECTURE; không coi diagnostic là evidence y khoa hoặc dữ liệu được phép thêm audit.

Giai đoạn 3 đã nối consent provider/model/synthetic_only vào API. Create/action phải khai `synthetic_data_only=true` cùng consent mới cho cloud; mặc định local/degraded, LLM_ENABLED vẫn false ở .env người dùng. Có guard PII phổ biến và loại history/notes có PII nhận diện được trước cloud, nhưng không thể chứng minh mọi dữ liệu tự do là giả lập/ẩn danh. Chỉ vận hành demo với dữ liệu giả lập. UI consent chưa làm. Có giới hạn create/turn 30 mỗi 15 phút và process token reservations 600.000/giờ, semaphore 4/service instance, no retry. Timeout vẫn 12 giây/HTTP request, **chưa có hard deadline/cancellation toàn turn 40 giây** khi DL/Neo4j chạy đồng bộ; không hứa SLA chưa đo.

## 8. Chat API contract đề xuất

Dùng lifecycle tường minh để retry turn đầu không vô tình tạo hai cuộc có dữ liệu. Tất cả path dưới `/api`; không thay endpoints hiện có. Response turn tiếp tục envelope `AgentMessage(agent='coordinator', version='chat-v1')`; conversation_id nằm trong payload, không dùng thay request_id.

| Method/path | Input và kết quả |
|---|---|
| POST `/chat/conversations` | `{external_llm_consent?: boolean, synthetic_data_only?: boolean}` → 201 với ID/token/revision=0/expiry/provider/model. Chỉ cả hai true mới ghi consent cloud; LLM_ENABLED còn phải true. Mặc định không cloud. Retry create có thể để lại cuộc rỗng có TTL |
| POST `/chat` | Header `X-Conversation-Token`; `{conversation_id, client_message_id, expected_revision, message?, action?}`. message trim 1–2.000 ký tự hoặc action hợp lệ; không nhận history/results/evidence/prediction/system instructions |
| POST `/chat/reset` | Header token; `{conversation_id, expected_revision}` → 200 xác nhận nội dung đã xóa; không tạo cuộc mới âm thầm. Request reset lặp cuộc đã xóa trả `conversation_unavailable`; UI phải coi đó là không còn ngữ cảnh dùng được, không phát lại turn cũ |

Action thực tế dùng key `type`: `confirm_assessment` kèm confirmation_token; `switch_subject` chỉ type; `set_external_llm_consent` kèm granted/synthetic_data_only boolean. Mỗi action có client_message_id/revision, reject extra keys. Không nhận method/Agent payload; subject ID do server cấp. Chỉ message hoặc action trong một turn. Replayed turn giữ nguyên request_id/response, không gọi Agent lần nữa. Chi tiết HTTP/error/grounding xem ARCHITECTURE.

Request ví dụ sau create (IDs là minh họa, phải đúng UUID khi thực thi):

```json
{
  "conversation_id": "<UUID do server cấp>",
  "client_message_id": "<UUID do client tạo cho turn này>",
  "expected_revision": 0,
  "message": "Thầy Quế có nên đi khám tiểu đường không?"
}
```

Response hình dạng tối thiểu; answer chỉ minh họa cách hỏi bổ sung, không phải output đã chạy:

```json
{
  "request_id": "<UUID do server cấp cho turn>",
  "agent": "coordinator",
  "status": "ok",
  "version": "chat-v1",
  "payload": {
    "conversation_id": "<UUID>",
    "client_message_id": "<UUID>",
    "revision": 1,
    "answer": "Thầy đang có triệu chứng gì và đã có kết quả xét nghiệm nào chưa?",
    "intent": "PERSONAL_ASSESSMENT",
    "missing_information": ["symptoms", "test_context"],
    "sources": [],
    "grounding_status": "general_unverified",
    "knowledge_status": "skipped",
    "availability_status": "ready",
    "generation_method": "llm",
    "agent_trace": [],
    "warnings": [],
    "confirmation_required": false,
    "history_truncated": false
  },
  "evidence": [],
  "error": null,
  "disclaimer": "Demo học thuật, không thay thế chẩn đoán hoặc điều trị."
}
```

Response thực tế bổ sung segments đã validate, subject_id, missing_features, patient_revision và expiry; chỉ trả patient summary nếu UI cần hiển thị. `missing_information` theo mục đích khác `missing_features` cho model. `agent_trace` chỉ metadata Agent thực sự tham gia/skipped có chủ đích, không bịa trace LLM/Agent. Source record có support_id, agent, origin_request_id, fact_id/rule_id nếu có và source metadata thật; kết quả cũ được dùng lại phải giữ origin_request_id/patient_revision.

Giữ `AgentMessage.status` đúng enum: fallback an toàn có câu trả lời dùng được là `ok` + availability degraded + warnings, không thêm status `degraded` khiến `requestJson` hiểu nhầm. Không có response dùng được là `error`, payload.error_type enum, error thông điệp chung, không raw exception. `evidence` chỉ chứa bản ghi thật, không có thì rỗng; grounding metadata không có quyền tự tạo evidence.

| HTTP | Error contract |
|---|---|
| 400/413/415 | invalid_request, request_too_large, unsupported_media_type; chỉ nhận application/json, body chat tối đa 16 KiB, reject unknown keys/NaN/Inf/field type sai, không echo dữ liệu |
| 404 | conversation_unavailable cho ID/token sai, hết hạn, reset hoặc state mất sau restart; không tiết lộ cuộc của người khác. Frontend nêu không còn ngữ cảnh và tạo chat mới theo thao tác user, không tự replay |
| 409 | conversation_busy, revision_conflict, duplicate_message_conflict, duplicate_response_expired, assessment_confirmation_stale; không gọi inference khi conflict |
| 429 | capacity_exceeded, chat_rate_limited hoặc llm_capacity_exceeded; có Retry-After, chưa commit turn |
| 503/500 | dependency_unavailable hoặc chat_execution_error khi không thể trả fallback; generic message, không commit nửa state |

Response chat có `Cache-Control: no-store`. Chat-specific body/content/rate limits nằm ở chat boundary để không thay contract legacy bằng cấu hình Flask global thiếu kiểm chứng. Error API trước Coordinator vẫn có envelope chat thống nhất và server request_id. Capability không phải API key provider, không lưu localStorage hoặc ghi log/header dump.

## 9. Frontend chat

Đã thay vùng knowledge mode bằng `ChatInterface` trong Giai đoạn 4, giữ report form/view và `/report/generate`. State chat độc lập: messages, conversation ID/token, revision, pending client_message_id/body, draft, loading/error, source metadata và consent. Không tự đưa dữ liệu form report vào chat hoặc ngược lại. Mode switch giữ chat hiện tại trong memory. Controller ở `lib/chat.js`, subcomponents ChatResponse/SafeMarkdown/PatientPanel/AgentResults cùng `components/ChatInterface.jsx`; CSS riêng kế thừa phong cách GlycoMAS. Không phải danh sách component dự kiến bên dưới đã tạo thành từng file.

- Chat message user/assistant theo thứ tự; composer dưới cùng, Enter gửi (trừ IME đang composition), Shift+Enter xuống dòng; chặn rỗng/gửi trùng, tự cuộn khi phù hợp và có aria-live/loading.
- Retry transport dùng cùng body/ID để nhận lại response, không append đôi tin nhắn. Degraded response đã commit hiển thị như câu trả lời với warning, không tự gửi lại; user có thể chủ động yêu cầu một turn mới. 409 revision conflict không tự replay với revision mới. Timeout client không chứng minh server đã hủy xử lý.
- New Chat dùng native modal xác nhận, reset cuộc cũ trước khi xoá UI và tạo conversation lười ở lượt gửi sau. Busy chặn reset. Kết quả lượt gửi chưa rõ phải retry receipt trước; 409 reset giữ state, 404 không tuyên bố đã xoá server. Controller dùng epoch/dispose và busy guard để tránh kết quả muộn hồi sinh state; không coi timeout/abort HTTP là hủy provider.
- Hiển thị nguồn lấy từ server theo từng message, badge “Có nguồn KG”, “Kết quả Agent”, “Thông tin chung chưa có evidence” và cảnh báo degraded; Agent trace gập gọn, không phơi payload kỹ thuật trong luồng hỏi đáp.
- `PatientPanel` chỉ hiển thị patient_summary/missing/opaque subject ID và nút đổi chủ thể. Người dùng sửa qua chat; confirmation hiển thị đủ 8 field/đơn vị/revision, chỉ bấm tường minh. Thêm `expires_at_utc` ổn định khi server cấp nonce để UI chặn token hết hạn; monotonic vẫn là authority server. Kết quả lịch sử được gắn revision và giới hạn nhãn/score, không suy trạng thái bệnh hoặc xác suất.
- Thông báo gửi dữ liệu ra provider và checkbox đồng ý trước external call; API key không đưa vào Vite env. Khi không đồng ý, chỉ dùng deterministic/local support đã công bố, không fallback cloud âm thầm.
- Đã dùng `react-markdown` + `remark-gfm`, không `rehype-raw`/`dangerouslySetInnerHTML`, skip HTML và tắt remote images. Markdown link chỉ bật khi HTTPS không userinfo và nằm trong sources của response; text link khác không trở thành citation. Sources và Agent trace lấy từ backend; Playwright/Edge kiểm tra bằng mock HTTP, không Gemini thật.
- Tận dụng màu sắc/CSS/Icons và source/trace patterns sẵn có; responsive, không đổi framework. Tách API helper chat timeout/error mapping; không đổi semantics helper report. Streaming để sau, ngoài tiêu chí bắt buộc bản đầu.

## 10. File dự kiến thêm/sửa ở giai đoạn sau

Đây là bản đồ thiết kế toàn nhiệm vụ. Foundation/backend chat và React chat Giai đoạn 4 đã tồn tại; tên source thực tế xem AGENT_MAP. Các tên component/test trong bảng là dự kiến ban đầu, không coi toàn bảng là file đã có.

| Phạm vi | File dự kiến |
|---|---|
| Conversation foundation mới | `backend/conversation/{__init__,contracts,store,context_builder,patient_context}.py` |
| Routing/safety/grounding mới | `backend/conversation/{intent_router,safety,grounding}.py`; không đặt orchestration thứ hai trong package này |
| LLM mới | `backend/services/llm_service.py`; mock trong tests, provider adapter ban đầu trong cùng module nếu đủ nhỏ |
| Agent sửa | `backend/coordinator/coordinator_agent.py` thêm run_chat; `backend/agents/explanation_agent.py` thêm DI/respond_chat |
| Schema sửa khi cần | `backend/core/patient_data.py` tách validator từng field để partial và full dùng chung; giữ đủ-8-field contract. Không đổi feature order/engineering bounds; `core/contracts.py` chỉ sửa nếu cần type chung, không nới AgentStatus |
| API/wiring mới/sửa | `backend/api/chat_routes.py` mới; `backend/api/routes.py` hoặc composition helper chỉ để dùng chung Agent instances; `backend/app.py` register chat blueprint/config/cleanup. Không nhân đôi model/repository state hoặc load dotenv sau khởi tạo |
| Dependency/config sau duyệt | `requirements.txt`, `.env.example`; frontend package/lock chỉ khi thêm Markdown renderer và component/browser test tooling đã chọn |
| Frontend | Sửa `frontend/src/App.jsx`, `lib/api.js`, CSS file đang được App import; thêm `lib/chat.js`, `components/{ChatPanel,ChatMessage,ChatComposer,ChatSources,PatientContextPanel}.jsx`. Giữ report/knowledge legacy helpers nếu còn tests/caller |
| Tests mới | `backend/tests/test_{conversation_store,chat_context,llm_service,chat_routing,chat_patient_context,chat_grounding,chat_safety,chat_api}.py`; `frontend/tests/chat*.test.mjs` và component/browser tests phù hợp tooling đã duyệt |
| Tài liệu | Cập nhật section bị ảnh hưởng trong PROJECT_CONTEXT/ARCHITECTURE/AGENT_MAP khi có code; STATUS/ROADMAP/DECISIONS theo từng giai đoạn. Không tự thêm quy tắc AGENTS |

Không đổi DL service/model, manifests, preprocessing, training, KG storage/seed hay audit repository. Nếu query deadline chat cần timeout per-call tại KG service/repository, thay đổi hẹp có default legacy giữ nguyên và test riêng; không refactor retrieval algorithm trong nhiệm vụ này.

## 11. Rủi ro, trade-off và kiểm chứng

| Rủi ro/trade-off | Kiểm soát và kiểm chứng cần thực hiện |
|---|---|
| In-memory mất dữ liệu/restart, không chia sẻ workers | Contract 404 rõ, local single-process; fake clock TTL/hard lifetime; không quảng cáo deploy multi-worker |
| Duplicate/concurrency/reset | Barrier/fake transport cho same/different conversations, retry response lost, ID trùng body khác, revision conflict, reset/expiry khi đang chạy; assert inference/call count và atomic state |
| LLM trích sai patient/nhầm người | Span + semantic/negation/unit checks, xác nhận ambiguity, switch-subject xóa context/results/confirmation; test “không tăng huyết áp”, “bố tôi”, sửa HbA1c, chủ thể ngầm phải hỏi lại |
| Giả prediction/evidence/citation hoặc prompt injection | Adversarial mock output/user/retrieved content; reject unsupported keys/IDs/URLs/claims, fallback có nhãn; assert số liệu và provenance không bị model sửa |
| Câu trả lời có ID đúng nhưng claim sai | Fixture evidence có nội dung đối nghịch/không liên quan, yêu cầu checker từ chối claim số liệu sai; manual review claim–evidence, không coi citation test là medical validation |
| Phụ thuộc cloud/chi phí/retention | Timeout/rate/auth/connect/refusal/truncated/JSON sai tests; mock call budget, no retries, token/byte caps và safe logging. Live chỉ dữ liệu giả lập, cần quyền gọi API và cấu hình phù hợp |
| No evidence khác lỗi DB | Test ba trạng thái KG riêng, không source giả; lỗi DL không sinh kết quả; fallback LLM không được che dependency warning |
| Safety chưa thẩm định lâm sàng | Test yêu cầu chẩn đoán/thuốc/liều/triệu chứng nghiêm trọng/negation/obfuscation; emergency không chờ external service; review thủ công tiếng Việt, không tuyên bố clinical safety |
| Regression contract/audit | Giữ unit/API tests Agent cũ; report 5 bước, assess 6 bước/audit lỗi; audit whitelist và không log body/key; legacy chạy khi thiếu LLM config |
| Frontend helpers chưa chứng minh UI | Node tests cho contract/reducer/duplicate handling; bổ sung component/browser harness sau duyệt để chạy Enter/IME/loading/retry/reset/late response/Markdown XSS/mobile; manual acceptance riêng |

Kịch bản nghiệm thu trọng tâm: HbA1c → “chỉ số đó…” query đúng topic; “Thầy Quế có nên đi khám…” → hỏi triệu chứng/bối cảnh, nhận tuổi/triệu chứng ở lượt sau, không tìm tên như KG entity và không kết luận mắc bệnh; thu thập/sửa features → confirm revision → đúng workflow thật; hai cuộc/đổi người/reset không lẫn dữ liệu. Mỗi kịch bản assert Agent nào được gọi/không gọi, metadata và trace thực tế, không chỉ assert text tồn tại.

Automated dùng mock LLM/clock/repository; suite không cần API key. Giai đoạn 2/3 chạy test file mục tiêu bằng `python -m unittest discover -s backend/tests -p "test_conversation_store.py" -v` và pattern tương ứng khi file đã được tạo; regression chọn nhóm trong AGENT_MAP rồi full suite ở Giai đoạn 5 nếu môi trường đủ, ghi tác dụng phụ temporary artifacts/SQLite. Frontend `npm test`, build sau khi dependencies sẵn có; browser E2E cần harness bổ sung và ghi riêng. Không chạy các lệnh này chỉ để kiểm tra tài liệu Giai đoạn 1.

## 12. Các giai đoạn và điểm cần duyệt

| Giai đoạn | Sản phẩm và điều kiện chuyển bước |
|---|---|
| 1 — hoàn tất trước | Thiết kế đã được người dùng duyệt trong yêu cầu Giai đoạn 2; provider đổi sang Gemini Free Tier |
| 2 — hoàn tất code/mock tests | Store/lifecycle/limits, contracts, context builder, partial validation, Gemini LLMService + mock/config; kết quả thực tế ở DEVELOPMENT_STATUS. Dừng cho người dùng kiểm tra trước Giai đoạn 3 |
| 3 — Chat backend | Hoàn tất code/mock integration: run_chat/respond_chat, routing/extraction, subject/confirmation, safety/grounding/degraded, 3 Chat API endpoints. 263 offline/regression PASS; live smoke service/context đủ 3 case, chưa full live chat/Neo4j/DL integration |
| 4 — React | Đã triển khai ChatInterface/controller/API/retry/reset/consent/sources/confirmation, Markdown; helper/browser mocks/build và backend regression xem DEVELOPMENT_STATUS. Giữ report mode; chờ người dùng kiểm tra UI |
| 4.5 — Conversation quality | Sau manual evidence: đã tái hiện và sửa extraction/routing/context/fallback/grounding, bổ sung A–I quality mocks và trace rendering; chưa live quality evaluation sau sửa, dừng để người dùng kiểm tra lại |
| 4.6 — Response quality | Diagnostics/final completeness/context fallback/topical selection/real-Flask browser đã có code/offline PASS; live A1 BLOCKED Gemini503 + Neo4j unavailable, còn7 lượt NOT RUN. Dừng; chưa đủ G5 |
| 5 — Tích hợp | Regression, live model/KG/provider bằng giả lập khi được phép và môi trường sẵn sàng, browser/manual acceptance, đo token/latency/memory và rà diff. Ghi chính xác phần chưa kiểm chứng |

Sau mỗi giai đoạn cập nhật tài liệu theo thay đổi thật, không biến checklist thành PASS hoặc thiết kế thành implemented. Không commit/push, train lại, seed/purge DB.

Prompt Giai đoạn 3 điều chỉnh gating: có thể phát triển bằng mock nếu follow-up tiếp tục 503, đánh dấu BLOCKED_EXTERNAL và chuyển tiêu chí live đó sang Giai đoạn 5. Thực tế lượt bổ sung 1 generation/1 count đã PASS với 253 input/75 output/328 total, schema/content review PASS; đủ ba case live smoke tích lũy. Prompt Giai đoạn 4 đã chấp thuận backend và giao React; dừng sau UI để người dùng kiểm tra trước Giai đoạn 5. Không gọi Gemini thêm, không coi service smoke hoặc browser mocks là full live chat/clinical safety/Free Tier verification.
