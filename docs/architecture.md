# Kiến trúc và data contracts

Đối chiếu source ngày 23/12/2026. [AGENT_MAP](AGENT_MAP.md) điều hướng class/test; [DEVELOPMENT_STATUS](DEVELOPMENT_STATUS.md) ghi bằng chứng kiểm chứng.

Đối chiếu Giai đoạn 4.6 ngày 23/12/2026: đã thêm response diagnostics/final completeness/evidence selection và browser qua Flask thật. Offline PASS; live Chat API dừng ở A1 vì Gemini503 và Neo4j unavailable, dùng1 generation/1 count, các lượt sau NOT RUN. Chưa đủ live quality/full integration G5. [CHAT_LLM_DESIGN](CHAT_LLM_DESIGN.md) giữ thiết kế, DEVELOPMENT_STATUS giữ evidence. Legacy API/report/audit không đổi.

## Mô hình thực thi

Một tiến trình Flask giữ các Python Agent object tại `backend/api/routes.py`. Coordinator gọi method đồng bộ, tuần tự qua `AgentMessage`; không message broker, scheduler phân tán hay mạng giao tiếp liên Agent.

```mermaid
flowchart TD
    UI[React App] --> API[Flask API]
    API -->|knowledge/query| KG[KGRAGAgent]
    API -->|workflow/run, report/generate, assess| C[CoordinatorAgent]
    C --> PD[PatientDataAgent]
    PD --> DL[DLPredictionAgent]
    DL --> RB[RuleBasedAgent]
    RB --> Q{Có question?}
    Q -->|Có| KG
    Q -->|Không| SK[KG skipped]
    DL --> DS[DLPredictionService]
    DS --> M[sklearn hoặc Keras artifacts]
    KG --> KS[KnowledgeRetrievalService]
    KS --> N[(Neo4j)]
    KG --> AG[Coordinator tổng hợp]
    SK --> AG
    AG --> EX[Explanation nếu cần report]
    EX --> MON[Monitoring cho report và assess]
    MON --> DB[(SQLite metadata)]
    MON --> RES[JSON response]
```

Mũi tên giữa các Agent biểu diễn thứ tự do Coordinator điều khiển, không phải Agent tự gọi nhau. Endpoint standalone cho phép gọi từng nhánh riêng; workflow/run kết thúc ở tổng hợp trước Explanation.

## Workflow và xử lý lỗi

1. API nhận JSON. Endpoint điều phối chỉ nhận `features`, `question` tùy chọn; từ chối prediction/evidence/report client chèn vào. Mỗi lượt sinh UUID `request_id`.
2. `CoordinatorAgent.run()` gọi Patient Data. Dữ liệu sai thì bỏ qua các bước sau. Question nếu có phải hợp lệ trước inference; gửi `question:null` là không hợp lệ, khác bỏ key.
3. Features chuẩn hóa đi vào DL; prediction thật cùng features đi vào Rules. DL/Rules lỗi thì dừng downstream.
4. Có question thì gọi KG, không có thì `skipped`. KG lỗi sau DL/Rules trả `partial` và giữ kết quả thành công. `no_evidence` là KG thành công với 0 Fact, khác lỗi DB.
5. `run()` trả 4 bước. `run_with_explanation()` thêm bước 5; chỉ tạo report nếu upstream hoàn tất và nhất quán, nếu không thì Explanation skipped.
6. `/report/generate` gọi Monitoring ở route qua `_with_monitoring()`, giữ trace 5 bước. `/assess` gọi `run_full_with_monitoring()`, thêm bước Monitoring thứ 6 kể cả upstream lỗi. Request bị API từ chối trước Coordinator không được audit.
7. `/assess` coi audit lỗi là `status=error`, HTTP 503; report có thể vẫn tồn tại và `report_ready=true`. `/report/generate` giữ status/HTTP theo upstream, thêm `monitoring_status`, `audit_recorded`, và `audit_error_type` nếu audit lỗi.

`_invoke()` kiểm tra identity/request ID/cấu trúc message, đổi exception thành lỗi chung, không tự dựng kết quả thay thế. Validation runtime này chưa phải schema validator đầy đủ cho mọi payload.

## API

Nguồn: `backend/api/routes.py`; mọi path dưới prefix `/api`, POST dùng JSON. Lỗi body sơ bộ có thể không có envelope AgentMessage đầy đủ.

| Method/path | Request | Response / HTTP |
|---|---|---|
| GET `/health` | Không | status/phase/integrations/disclaimer; 200 dù integration chưa ready |
| GET `/agents/status` | Không | 8 catalog entries: 7 Agent + RL tùy chọn; 200 |
| POST `/patient/validate` | `{features}` | Patient Data message; 200/400 |
| POST `/predict` | `{features}` canonical | DL message; 200/400/503, không chạy Patient Data normalization |
| POST `/knowledge/query` | `{question}` | KG message; 200/400/503, không cần features |
| GET `/knowledge/topics` | Không | count/topics; 200/503 |
| GET `/rules/catalog` | Không | Định nghĩa 7 luật; 200 |
| POST `/rules/evaluate` | `{features,prediction}` | Rules message; 200/400; prediction client chưa được xác thực |
| POST `/workflow/run` | `{features,question?}` | Coordinator, 4 bước, không audit; 200/400/503/500 |
| POST `/report/generate` | Như trên | Coordinator/report, 5 bước, trạng thái audit; 200/400/503/500 |
| POST `/assess` | Như trên | Full flow, 6 bước, audit; 200/400/503/500 |

Thông thường `invalid_patient_data`/`invalid_question` →400, model/Neo4j/Explanation unavailable →503, lỗi thực thi nội bộ →500. `/assess` ưu tiên 503 nếu Monitoring lỗi, kể cả lỗi đầu vào upstream.

## Contracts

### Envelope và features

`backend/core/contracts.py::AgentMessage`: `request_id: str`, `agent: str`, `status: ok|error|skipped`, `payload: dict`, `evidence: list[dict]`, `version: str`, `error: str|null`; API thường thêm disclaimer. Dataclass/type hints không tự validate lúc khởi tạo.

Thứ tự đúng theo `backend/core/features.py::FEATURE_NAMES`:

| Field | Kiểu canonical / miền code chấp nhận |
|---|---|
| gender | Female / Male / Other |
| age | Số hữu hạn 0–120 |
| hypertension, heart_disease | Integer 0/1, không boolean |
| smoking_history | No Info / current / ever / former / never / not current |
| bmi | Số hữu hạn 0–150 |
| HbA1c_level | Số hữu hạn 0–30 |
| blood_glucose_level | Số hữu hạn 0–1000 |

Đủ đúng 8 field; không missing/extra/null. Đây là engineering bounds, không phải khoảng tham chiếu y khoa. Patient Data parse numeric string dấu chấm, canonicalize category/case/whitespace; không đoán missing, không nhận dấu phẩy/NaN/Inf. `/predict` strict, không có normalization này. Đơn vị glucose mg/dL là giả định trong rule, input không có bối cảnh lấy mẫu xét nghiệm.

### Payload theo nhánh

| Nhánh | Field chính |
|---|---|
| Patient Data | valid, features, feature_order, normalizations; lỗi có issues[{field,code,message}] |
| DL | prediction (0/1), model_score_class_1 ([0,1]), score_is_calibrated=false, output_kind=dataset_label_classification, model_version, input_feature_names |
| Rules | rule_set_version, evaluation_kind, model_version, rules_evaluated, triggered_rules_count, review_required, flags, evaluations, limitations |
| KG | question đã trim, answer, matched_topics, retrieved_fact_count, response_kind=grounded_extractive hoặc no_evidence, knowledge_version, retrieval_method=topic_fact_lexical_v2 |
| Coordinator | workflow_status=completed/partial/failed; results theo Agent (null khi lỗi/skipped), steps, problems, error_type, question_provided, knowledge_status, explanation_status, monitoring_status, report_ready |
| Report | report_kind=educational_evidence_grounded_not_diagnosis; generation_method=deterministic_template; section_order, sections, sources, text |

KG evidence gồm `fact_id`, `topic_id`, `topic_name`, `excerpt`, `source{id,title,publisher,url}`. `_evidence` nội bộ service được Agent tách ra envelope. Rule evidence là `rule_reference`; Coordinator gắn provenance `agent` cho evidence thành công, không trộn flag thành nhãn model.

Report có sections prediction/rule_assessment/knowledge/limitations, citations R1..n/K1..n; nằm ở `payload.report` và payload Explanation trong `results`. Trace chỉ có agent/status/version/duration_ms/error_type. Response đầy đủ vẫn có features/question/report/evidence; không đồng nhất response với metadata audit.

## Knowledge Graph và retrieval

`data/knowledge/curated_knowledge.json` là nguồn curated; `build_kg_seed.py` sinh `DB_diabet.cypher` với unique ID constraints. Schema `(Topic)-[:HAS_FACT]->(Fact)-[:SUPPORTED_BY]->(Source)`, thêm `Topic-[:RELATED_TO]->Topic`. Retrieval hiện không duyệt RELATED_TO.

`KnowledgeRetrievalService.query()` normalize tiếng Việt, chấm Topic theo aliases/priority, chọn tối đa 2 Topic; lấy pool Fact mỗi Topic qua Cypher parameterized, lọc HTTPS, rank lexical với query expansion, round-robin mặc định 4 Fact. Answer trích nguyên văn Fact. Không embedding/vector DB/LLM; không fallback runtime sang JSON. JSON offline chỉ là công cụ test. Service cho max_facts 1–8, report builder cho tối đa 6; route hiện dùng mặc định 4.

## SQLite và monitoring

`AuditRepository` dùng `AUDIT_DB_PATH`, mặc định `outputs/audit.sqlite3`:

- audit_runs: request_id PK, UTC timestamp, route, result/workflow status, report_ready, question_provided, coordinator version, error token, tổng duration.
- audit_steps: request_id FK cascade delete, stage_index, agent/status/version/duration/error token.

Repository lọc whitelist/token; không persist features/question/prediction/evidence/report text/raw exception. DB chỉ ghi 4–5 bước upstream; Monitoring được thêm vào response sau khi ghi nên không nằm trong audit_steps. Có CLI summary/recent/purge, chưa có HTTP audit endpoint hoặc retention scheduler. Monitoring readiness mở connection và tạo schema nếu cần; health có thể tạo DB.

## Frontend và cấu hình

`frontend/src/App.jsx` mặc định hiển thị `ChatInterface`; report mode vẫn dùng FeatureForm/ReportView và `/api/report/generate`, chưa chuyển sang assess. Hai vùng giữ state độc lập trong memory khi đổi mode, không chuyển dữ liệu giữa form và chat. `lib/patient.js` validate form, `lib/api.js` fetch/timeout/lỗi; legacy knowledge helpers/API còn để tương thích.

### React Chat Interface — Giai đoạn 4

`components/ChatInterface.jsx` chứa ChatResponse/SafeMarkdown, PatientPanel, composer, consent và native reset dialog. `lib/chat.js::createChatController` là external store dùng `useSyncExternalStore`: ID/token/revision, messages, latest metadata, pending immutable body, busy/error/unavailable/consent; không Web Storage. `chat.css` dùng cùng màu sắc/Icons, responsive. Các ranh giới subcomponent giữ trong một module, chưa cần package/component framework mới.

Luồng UI: gửi nội dung → tạo conversation nếu chưa có (consent mặc định false) → POST chat với X-Conversation-Token và expected_revision → kiểm tra ID/revision/shape metadata → thêm assistant message và cập nhật revision. Busy được đặt đồng bộ để chặn double click; không streaming giả. Enter gửi trừ IME, Shift+Enter xuống dòng, giới hạn 2.000 ký tự. Chỉ tự cuộn khi đang gần đáy; khi quay lại chat áp dụng cùng điều kiện.

Mất mạng/timeout/response sai contract giữ pending và revision cũ; retry thủ công dùng cùng UUID/body/revision, không thêm user bubble. Không tự retry/ép revision sau 409. Khi chưa rõ kết quả lượt gửi, reset yêu cầu giải quyết receipt trước. HTTP 4xx đã biết có thể thử reset với revision đang giữ; 409 reset giữ nguyên state. Reset thành công mới xoá state; 404 đánh dấu không truy cập được, lần tạo mới tiếp theo chỉ bỏ state local và nói rõ chưa xác nhận server đã xoá. Busy chặn reset, generation epoch/dispose loại kết quả muộn; không coi abort client là hủy server. Conversation mới được tạo lười ở lần gửi kế tiếp.

Consent sau khi có conversation là action riêng, checkbox phản ánh kết quả đã được server xác nhận. Không chứng minh provider online từ checkbox/health; chỉ backend quyết định external_processing. UI yêu cầu synthetic-only và thông báo bộ lọc không loại được mọi PII. Không API key/direct SDK call trên frontend.

Patient panel chỉ đọc patient_summary/subject_id/patient_revision/missing fields từ backend. Confirmation hiển thị 8 giá trị và revision; chỉ nút xác nhận tường minh gửi token. Hết hạn, pending, đổi dữ liệu hoặc subject làm nút mất hiệu lực; không parse answer. Kết quả Agent nằm ở từng message, ghi rõ revision lịch sử; panel chỉ xác nhận kết quả có trong response gần nhất và khớp subject/revision, không suy kết quả cũ còn hiệu lực.

`react-markdown` + `remark-gfm` render bảng/list, skip HTML, không remote images. Link trong Markdown chỉ bật khi HTTPS, không userinfo và trùng URL nguồn của chính response; danh sách sources dùng cùng URL guard. Grounding/KG/availability/generation enums được gắn nhãn tiếng Việt; trace chỉ dùng agent_trace thật, không dựng tiến độ/reasoning. Source hợp lệ không có nghĩa mọi phát biểu đúng. Test/evidence ở DEVELOPMENT_STATUS; Playwright chỉ mock HTTP, không chứng minh full integration.

`backend/app.py::create_app()` nạp dotenv trước services, ensure_ascii=True tương thích PowerShell 5.1; Flask debug tắt. FLASK_HOST/FLASK_PORT mặc định 127.0.0.1:5000. Vite 127.0.0.1:5173 proxy `/api` tới cổng 5000 cố định. VITE_API_BASE_URL hỗ trợ base khác; deployment khác origin cần cấu hình tương ứng.

Tên config, không ghi giá trị bí mật: DL_MODEL_BACKEND, MODEL_MANIFEST_PATH (sklearn), NEO4J_URI, NEO4J_USER (fallback NEO4J_USERNAME), NEO4J_PASSWORD, NEO4J_DATABASE, AUDIT_DB_PATH. Services ở module scope; đổi backend cần restart. Default trong source nếu không có biến là sklearn; không suy ra backend runtime từ README.

## Conversation/LLM foundation — Giai đoạn 2 đã triển khai

Foundation đã được nối vào workflow chat riêng ở Giai đoạn 3; không đưa vào workflow legacy/report/audit. Sơ đồ/API ở đầu tài liệu giữ hành vi legacy, Chat API mô tả ở section cuối.

- `conversation/contracts.py`: ConversationState/PatientContext/Message và handle/turn result. Conversation ID, subject ID và user message ID tách biệt; state giữ patient revision/provenance, confirmation, consent và receipts. Dataclass nội bộ không thay validation HTTP boundary ở Giai đoạn 3.
- `ConversationStore.create/snapshot/execute/reset/cleanup`: capability token so sánh an toàn, snapshot/response tách bản sao; registry lock ngắn và per-conversation nonblocking lock. `execute` clone state, gọi operation tin cậy, commit response/history/revision một lần. Conflict/busy/exception/byte overflow không commit nửa state. Chưa có transaction bền vững cho provider call nếu process chết.
- `StoreLimits.from_env`: idle TTL 1.800 giây, lifetime 7.200 giây, 100 conversations, 20 history pairs, 100 turn receipts, 256 KiB/state và 16 MiB serialized content toàn store. Tính cả receipt request/response; không phải giới hạn RAM RSS Python. Cleanup theo thao tác và gọi tường minh, chưa scheduler. In-flight state được pin; quá TTL khi operation xong thì xóa, không hồi sinh.
- Idempotency: UUID/JSON request canonical; duplicate cùng nội dung trả response/revision cũ trước revision check, khác nội dung lỗi. Sau 20 turn chỉ giữ request receipt, không giữ response; duplicate cũ trả duplicate_response_expired. Byte cap có thể đạt trước max turn count. Reset xóa entry; mất/reset/hết hạn cùng conversation_unavailable. Operation lỗi chưa có fallback/response commit vẫn có thể được gọi lại; Giai đoạn 3 phải commit fallback phù hợp và không tự replay khi provider outcome không chắc.
- `patient_context`: partial values dùng chung normalization với full validator, không thêm default/inference. Helper nhận updates đã được caller resolve chủ thể/phủ định, kiểm tra span/unit nhưng chưa có NLP extraction. Mỗi update/note tăng patient revision và xóa results/confirmation. Subject switch xóa patient/history/topic/pending information; receipts còn phục vụ retry nhưng không gửi LLM. Confirmation đủ schema, bind subject/revision, TTL ≤300 giây, one-use; chưa nối API chạy DL.
- `ContextBuilder.build`: system do server cố định, user/history/excerpts JSON là untrusted data; tối đa 6 history pairs cùng subject, 4 Fact. Patient fields phải có provenance cùng subject; Agent result whitelist có request ID/subject/patient revision. Không gửi raw workflow/source URL/receipts/confirmation token. Bỏ history xa rồi evidence khi thiếu budget, trả truncation flags; không cắt patient/current message hoặc giả summary. Chưa kiểm tra entailment/claim grounding sau generation.

`services/llm_service.py` có LLMSettings.from_env, LLMService.new_turn_budget/generate, LLMTransport Protocol và GeminiProvider.generate. SDK import lazy, LLM_ENABLED mặc định false; thiếu key/SDK vẫn chạy legacy và chat fallback, không cloud lúc startup. Model/key/provider/timeout/caps từ config, không đổi model/provider khi lỗi. Allowlist gồm 2.5/3.5 Flash-Lite có Free Tier theo docs; 2.5 là default khi thiếu biến, mẫu/runtime hiện chọn 3.5. Không xác minh được billing tier riêng của key; người dùng phải chọn project chưa billing.

Điều chỉnh Giai đoạn 3: SDK vẫn lazy, LLM_ENABLED=false vẫn cho backend/Chat API chạy local/degraded; wiring không gọi cloud khi startup. Model mẫu/runtime người dùng là 3.5; default khi thiếu biến model vẫn 2.5 như code foundation, cần cấu hình tường minh.

Adapter dùng google-genai 1.56.0, Developer API v1beta/HTTPS, vertexai=False, HttpRetryOptions(attempts=1), timeout 12 giây/request, một candidate, JSON Schema, không tools/Search/automatic function calling. Consent phải đúng provider/model + synthetic_only, không đồng nghĩa tự phát hiện mọi PII. Backend validate JSON Schema offline bằng jsonschema 4.25.1, từ chối remote refs/duplicate keys/NaN. Output là LLMResult, không tạo evidence hoặc fallback text ở lớp service.

TurnBudget dùng chung toàn turn: tối đa 2 generation, reservation input 6.000/output 1.400, lock khi reserve/record, lỗi vẫn giữ reservation. Local admission dùng UTF-8 byte count + 256 allowance, không phải tokenizer chính xác; adapter count_tokens trước generation, thêm schema allowance rồi mới generate. Tối đa 4 HTTP requests cho 2 generation; automated tests mock cả hai. Usage cộng candidate + thoughts (2.5 tắt thinking); usage sai/vượt reservation bị từ chối. Chưa live-verify provider overhead; đối chiếu actual usage sau response và khóa budget nếu vượt. Semaphore 4 theo service instance; quotas process/per-conversation/deadline toàn turn chưa có.

LLMError.code chỉ gồm enum an toàn: not_configured/missing_api_key, authentication_error, model_not_allowed/model_unavailable, consent_required, rate_limited/quota_exhausted, timeout/network_error/provider_unavailable/provider_busy, invalid_configuration/invalid_request/invalid_schema/invalid_budget, token_budget_exceeded, invalid_provider_response/invalid_structured_output/response_limit_exceeded, safety_block. Không chứa raw exception/response/prompt/key; chưa map HTTP/degraded ở Giai đoạn 2.

Sau live lần 2: public `.code`/string giữ tương thích, `.diagnostics` bổ sung nội bộ qua `provider_diagnostics` + `_safe_diagnostics`, chỉ chứa enum/number/null cho exception_class, http_status, provider_status/reason, normalized_category, retry_after_seconds. SDK APIError.code/status/response được đọc chọn lọc; không giữ body, headers thô, request ID, key hoặc history trong metadata. HTTP status thiếu thì null, không suy từ message. Public provider_unavailable vẫn dùng cho HTTP 400/5xx/exception bất ngờ, nhưng diagnostic phân biệt invalid_request/service_unavailable/sdk_error/unexpected_provider_error; timeout/network/quota/rate-limit giữ category riêng. 408 map timeout, explicit QUOTA_EXCEEDED map quota_exhausted. Metadata không tự đưa ra HTTP response hoặc audit; chưa có error mapping Chat API.

Config thêm ở `.env.example`: LLM_ENABLED, LLM_PROVIDER, LLM_MODEL, GEMINI_API_KEY, LLM_TIMEOUT_SECONDS, LLM_MAX_CALLS_PER_TURN, LLM_MAX_INPUT_TOKENS, LLM_MAX_OUTPUT_TOKENS, LLM_MAX_RETRIES, CHAT_IDLE_TTL_SECONDS, CHAT_MAX_LIFETIME_SECONDS, CHAT_MAX_CONVERSATIONS, CHAT_HISTORY_TURNS, CHAT_MAX_TURNS, CHAT_MAX_STATE_BYTES, CHAT_MAX_STORE_BYTES. Không sửa `.env` thật. Official links và thiết kế đích xem CHAT_LLM_DESIGN mục 7–9.

Live smoke lần 1 sau Giai đoạn 2 ngày 23/12/2026 chọn model 3.5 như `.env` người dùng; mẫu config đổi 3.5, SDK/core defaults không đổi. CLI opt-in dùng LLMService/GeminiProvider thật, quan sát metadata SDK boundary, không nối API. Ledger không prompt/key/answer/raw exception, cap 3 generation, stop-on-error. Basic/schema PASS với SDK 1.56.0, test 2 provider_unavailable nên không gọi follow-up. LLM_ENABLED vẫn false, enabled chỉ override trong object.

Live lần 2 dùng CLI `--round-two --case ...`, cap riêng **2 generation + 2 count**, không Basic, evidence file khác. Test Structured tiếng Việt sau schema PASS cần content review PASS trước khi harness cho follow-up. Generation successes tách attempts; mỗi case dùng TurnBudget riêng. Case đầu PASS, follow-up HTTP 503 UNAVAILABLE, stop-on-error; không retry, billing hoặc model/SDK/timeout change. Ledger cũ được đối chiếu SHA-256, `.env` kiểm tra không đổi. Đây vẫn là smoke service/context, không multi-turn MAS/full integration/Free Tier verification. Tích lũy chưa đạt readiness Giai đoạn 3, xem DEVELOPMENT_STATUS.

## Multi-Agent chat backend — Giai đoạn 3 đã triển khai

`create_app` register Chat Blueprint và giữ runtime trong `app.extensions['chat_runtime']`. Chat dùng instance **cùng class CoordinatorAgent**, inject cùng Patient/DL/Rules/KG objects của legacy và ExplanationAgent(llm_service) riêng; không nhân đôi model/repository, không thay Coordinator legacy. Factory hỗ trợ store/llm/coordinator/clock injection để kiểm thử. Cấu hình chat sai trả 503 riêng cho chat, không làm app/legacy crash.

```mermaid
flowchart TD
    A[Chat HTTP validate JSON/capability] --> S[ConversationStore.execute: dedup/lock/revision]
    S --> C[CoordinatorAgent.run_chat trên draft]
    C --> G{Deterministic safety/subject}
    G -->|Emergency/giới hạn| T[Safety template]
    G -->|Bình thường| P[Extract rõ ràng + intent/query resolution]
    P -->|Intent chưa rõ| L[Structured LLM plan đã validate]
    L --> P2[Coordinator kiểm tra allowlist/preconditions]
    P --> P2
    P2 -->|Knowledge/follow-up| K[KGRAGAgent/Neo4j]
    P2 -->|Confirmation đúng revision| W[Coordinator.run: Patient/DL/Rules/KG tùy topic]
    P2 -->|Thiếu dữ liệu/general| F[Follow-up/giới hạn]
    K --> E[ExplanationAgent.respond_chat]
    W --> E
    F --> E
    E --> V[Bounded context + LLMService + grounding/safety validation]
    V --> D[Response hoặc deterministic fallback + warnings]
    T --> D
    D --> S2[Commit user/assistant/result/revision một lần]
```

Routing: greeting/out-of-scope/safety rõ dùng deterministic. Từ Giai đoạn 4.5, câu hỏi hành động/đi khám được xét trước supplied-information và topic follow-up. `guidance_query` dựng query screening từ mục tiêu và các triệu chứng đã khai, không ghép HbA1c cũ thay câu hỏi hiện tại. Provide-information có triệu chứng/test context có thể gọi KG, không gọi mọi Agent ở mọi lượt. Knowledge comparison giữ topic trước khi cập nhật topic mới; không chắc reference thì hỏi lại. Trường hợp ngôn ngữ chưa rõ dùng tối đa một plan LLM call, schema intent/query/needs_clarification; query đề xuất không được tự thêm token ngoài user/topic. Plan không được xác nhận inference, sửa patient data hoặc tự gọi method. Tổng plan+response vẫn tối đa 2 generation/6.000 input/1.400 output; không retry.

Patient: `extraction.py` nhận key=value rõ ràng (8 canonical fields, ngăn bằng dấu chấm phẩy), tuổi/BMI/giới tính/tiền sử/đơn vị viết rõ bằng tiếng Việt. Không suy gender từ tên/đại từ, không fill No Info/0; glucose mg/dL và HbA1c % bắt buộc rõ. Câu hỏi có lời khai xác định như “Một người 48 tuổi có nên đi khám?” được giữ age; hypothetical/câu hỏi xin giá trị/đơn vị mơ hồ không trở thành feature. Subject reference nhận self/thầy/bố/mẹ... và tạo subject ẩn danh mới cho “một người”; “người này” tiếp tục subject hiện tại. Dấu hiệu family history trong câu “Gia đình…” không tự chuyển sang người thân. Đây là parser bảo thủ, chưa hiểu mọi cách diễn đạt/chủ thể ngầm.

`PatientContext.observations` nội bộ tách symptoms (present/absent), test_history (done/not_done), family_history khỏi features. Mỗi entry giữ category/value/source=user_reported/subject_id/turn_id/excerpt; `update_observations` kiểm tra allowlist/type, merge theo key, tăng patient revision, hủy results/confirmation. Không phải chẩn đoán hoặc kết quả xét nghiệm đã được xác minh. “Chưa từng xét nghiệm HbA1c/đường huyết” giữ lịch sử và xóa số đo cũ liên quan, không tạo giá trị. Notes vẫn cho prose cũ. `ConversationState.objective` giữ screening_guidance/risk_assessment độc lập history. Đổi subject xóa features/observations/objective/history/results/confirmation; nhiều subject mơ hồ hỏi lại trước khi ghi. Correction sai giữ pending_patient_fields và chặn DL đến khi resolve. Các trường nội bộ mới không mở input client hoặc đổi Chat API response schema.

Phân biệt nhu cầu đi khám với chạy model: hỏi đi khám chỉ thu thập tuổi/triệu chứng/test context, không ép đủ 8 features. Yêu cầu model đặt assessment_requested; khi đủ features và không pending issues, server cấp confirmation token bind subject/patient revision, TTL 300 giây. Chỉ action confirm hợp lệ gọi Coordinator.run thật. Nếu user đã hỏi topic, KG có thể được gọi trong cùng workflow. KG lỗi sau DL/Rules vẫn giữ hai kết quả thật, trả degraded; DL/Rules lỗi không tạo result thay. Snapshot lưu origin request ID/revision; clarification dùng lại chỉ khi còn khớp, không chạy DL lại.

Explanation: `run()`/VERSION report giữ nguyên. `respond_chat()` dùng LLMService inject và ContextBuilder tách system/data. Giai đoạn 4.5 bỏ `fallback_or_follow_up` khỏi dữ liệu mẫu gửi LLM, thay bằng mục tiêu trả lời hiện tại/câu hỏi tiếng Việt và ràng buộc theo loại claim; system yêu cầu không lặp acknowledgement. Local fallback do `guidance.py` tạo từ dữ liệu mới hoặc synthesis context, không đưa field key kỹ thuật vào answer. Screening fallback trả lời hướng hành động trước, không thay bằng một loạt định nghĩa KG. Safety deterministic và kết quả Agent thật vẫn được giữ.

Grounding kiểm tra từng segment: KG dùng support IDs từ snapshot thực sự được gửi; cho bounded paraphrase qua canonical equivalence rất hẹp (phản ánh/cho biết, khoảng ba/3 tháng), giữ thứ tự token/số thập phân/đơn vị/dấu so sánh/phủ định/modality/dấu câu. Multi-source chỉ chấp nhận tổng hợp tương đương toàn chuỗi nguồn được trích, không gắn thêm citation không dùng. Đây không phải semantic entailment verifier tổng quát; paraphrase khác vẫn có thể bị từ chối. Agent segment phải khớp toàn server summary, limitation chỉ từ canonical server text. General không citation/claim kết quả/thuốc/ngưỡng mới; số mô tả tuổi/BMI/measurement chỉ được dùng khi đúng feature có provenance của subject hiện tại, không cần KG chứng minh lời khai. Guard triệu chứng cá nhân đối chiếu observations; không là bộ kiểm định y khoa/NLP đầy đủ.

`filter_segments` bỏ claim không đạt, giữ phần hợp lệ thay vì thay toàn bộ câu trả lời. Còn phần LLM hợp lệ: generation_method=llm, warning=generation_filtered và availability=degraded; UI hiển thị “Đã lọc nội dung”. Không còn phần hợp lệ hoặc LLM lặp nguyên fallback: dùng deterministic_fallback, warning grounding_validation_failed/template_echo. Chỉ gán llm sau validation, nguồn chỉ từ segment được giữ; có general thì gắn general_unverified/mixed và giới hạn. Không có evidence vẫn có thể trả thông tin giáo dục chung thận trọng, không tạo nguồn giả. Không biến mã method thành bằng chứng chất lượng ngôn ngữ.

ContextBuilder giữ objective/current patient features có provenance/observations/missing information/results hợp lệ riêng khỏi history. Không đưa excerpts/identity của observations vào provider; chỉ value/category/source/turn_id hiện tại. History giữ user statements và các assistant message ngắn nguyên câu; bỏ assistant dài/lặp trước khi gửi, rồi bỏ history cũ/legacy notes/evidence nếu quá reservation. Structured context không bị bỏ im lặng; không đủ chỗ thì context_budget_exceeded. Reservation là UTF-8 bytes + framing, không phải số token thật; giữ giới hạn response 4.000 admission/6.000 tổng, không tăng quota hoặc thêm generation để summary. History truncation vẫn được báo thật, không đồng nghĩa mất typed patient facts.

Neo4j: knowledge_status=evidence/no_evidence/error/skipped tách biệt. No evidence có thể trả thông tin chung chưa kiểm chứng; lỗi DB không đổi thành no_evidence. Source ID/URL từ snapshot thật, HTTPS/identity/text được kiểm tra, không source do LLM dựng. `grounding_status` grounded_kg/grounded_agent_results/mixed/general_unverified/none; mixed gồm grounded kèm general hoặc KG+Agent. `availability_status=degraded` và warnings khi dependency/LLM/grounding lỗi; generation_method=llm/deterministic_fallback/safety_template. LLM disabled/missing key/503/quota/timeout/invalid output/safety block/budget exhausted đều có fallback an toàn, không stack trace hoặc fake result. Fallback usable được commit và cache, retry cùng message ID trả đúng response/request_id cũ.

### Response evaluation và completeness — Giai đoạn 4.6

`conversation/diagnostics.py` dùng ContextVar sink chỉ bật bằng context manager nội bộ, không config/HTTP debug mode. Production mặc định không ghi gì. Evaluation metadata ghi stage/outcome/reason/type/support IDs/available patient reference keys và safe provider diagnostics; không system prompt/raw history/key. Text candidate/accepted/rejected/final chỉ khi synthetic=True và include_text=True; harness chỉ dùng SCENARIOS cố định. Diagnostics được whitelist lại; không trả events qua Chat API hoặc thêm vào audit.

`filter_segments` có reason riêng cho missing/unknown source, canonical entailment chưa xác minh, patient mismatch, numeric threshold, unsafe generation, PII và link. Content type gợi ý phục vụ review (question/action/user fact/general), không phải semantic proof. Numbered list markers được loại khỏi numeric check nhưng số liệu y khoa mới vẫn bị chặn. Bounded KG paraphrase không nới bằng similarity hoặc citation hợp lệ.

Sau validation, `respond_chat` kiểm tra screening/action có statement hành động; provide-information chỉ còn questions cũng được bổ sung local guidance đã xác định. Giữ phần LLM hợp lệ, append phần server thay vì thêm generation. `response_completed_by_server` phân biệt output được bổ sung với llm unchanged/generation_filtered/deterministic_fallback; availability degraded khi có warning. Patient fallback luôn synthesis context kể cả khi không có evidence và có bước chuẩn bị trao đổi/khám thận trọng, không thêm diagnosis/thuốc/ngưỡng.

`relevant_evidence` chỉ chọn topically tối đa2 facts cho screening, record retrieved/selected/sent/used riêng; đây là lexical selection, không chứng minh medical relevance/entailment. knowledge_status=evidence nghĩa KG trả facts, không có nghĩa chúng được dùng. UI nêu “KG đã trả về bằng chứng” và số sources thực dùng; nguồn chỉ theo segment final có support. KG error vẫn khác no_evidence; không suy graph gap khi dependency unavailable.

`scripts/chat_quality_eval.py --serve-mock` chạy actual Flask routes/Coordinator/serialization với disabled LLM/fixture KG, browser dùng HTTP thực qua proxy test. `--live` dùng Chat API test_client và Gemini/KG thật, ledger charge SDK trước dispatch, khóa1 transport/lượt và tổng8 generation/8 count, không resume nếu ledger tồn tại. Chỉ script được phép nạp config nội bộ, không in key hoặc đổi .env. Đây không phải service smoke; không đồng nghĩa browser live E2E. Kết quả/checks và giới hạn dừng xem DEVELOPMENT_STATUS.

Bổ sung harness trong phiên tiếp tục G4.6: `--live --round-two` dùng artifact riêng và bắt buộc preflight Neo4j trước generation (read-only connectivity/query/KnowledgeService/KGRAGAgent). `--preflight-only --round-two` chỉ chẩn đoán, không run_live; `--preflight-evidence` chỉ nhận tên file mới trực tiếp trong outputs. Safe exception metadata mở cả ExceptionGroup để không mất TLS cause; không log raw exception/URI/credentials hoặc thay TLS policy. Static Gemini SDK/key checks không xác minh auth/network/Free Tier. Snapshot patient/objective/latency chỉ lưu synthetic khi lượt live thực sự chạy, không thêm vào HTTP diagnostics. Đây không thay API/grounding/intent policy. Vòng2 bị TLS blocked trước Gemini; evidence ở handoff.

### Chat API contract thực tế

Mọi response dùng AgentMessage coordinator/version chat-v1 + disclaimer, Cache-Control:no-store. Chỉ JSON, body ≤16 KiB, reject duplicate keys/NaN/Inf/extra keys. Message 1–2.000 ký tự hoặc action, không nhận history/features/prediction/evidence/rule results từ client. conversation_id/client_message_id là UUID; request_id server cấp cho turn và giữ khi replay. Header X-Conversation-Token là capability, không phải key Gemini.

| Endpoint | Request / kết quả |
|---|---|
| POST `/api/chat/conversations` | `{external_llm_consent?:bool,synthetic_data_only?:bool}`; cả hai true mới consent cloud, LLM_ENABLED còn phải true. 201: ID/token/revision=0/expires_at/provider/model/data policy/external_processing |
| POST `/api/chat` | `{conversation_id,client_message_id,expected_revision,message}` hoặc thay message bằng action. 200: payload answer/segments/intent/sources/missing_information/missing_features/trace/grounding/availability/warnings/subject/patient_revision/patient_summary/confirmation/agent_results/revision/expiry |
| POST `/api/chat/reset` | `{conversation_id,expected_revision}` + capability; 200 reset=true, xóa server context. Không tự tạo cuộc mới |

Actions exact keys: `{type:'switch_subject'}`; `{type:'confirm_assessment',confirmation_token}`; `{type:'set_external_llm_consent',granted,synthetic_data_only}`. Confirmation object chứa token/subject_id/patient_revision/`expires_at` monotonic và từ Giai đoạn 4 thêm `expires_at_utc` ISO UTC ổn định lúc cấp token. UI chỉ so sánh trường UTC; replay không gia hạn nonce. Server vẫn quyết định hạn bằng monotonic; đồng hồ trình duyệt có thể lệch. Confirmation không được gửi tới LLM. Bare “có” không chạy DL. Payload agent_results chỉ snapshot từ Agent thật với subject/revision/origin request ID. Rule flags/model score không đổi nghĩa thành nhãn chẩn đoán.

HTTP 400 invalid_request/action; 413 oversized; 415 wrong media type; 404 conversation_unavailable (ID/token sai, reset/expired); 409 busy/revision/duplicate conflict/confirmation stale/turn limit; 429 state/capacity/rate cap; 503 chat_not_configured; unexpected execution lỗi chung 500 không raw exception. Retry-After=900 cho 429. Không tự replay sau revision conflict hoặc hết hạn. expires_at là thông tin wall clock, TTL authority dùng monotonic.

Operational limits: 30 creates và 30 turns/cuộc mỗi rolling 15 phút, 100 conversations/TTL/bytes/history theo foundation; token reservations toàn app process tối đa CHAT_PROCESS_TOKEN_BUDGET mặc định 600.000/rolling giờ. Replay không tiêu quota/calls lần nữa. Không background scheduler/patient DB/audit chat. Memory mất khi restart, không multi-worker/production auth; capability/PII guard không thay kiểm soát truy cập production hoặc chứng minh dữ liệu giả. Có guard tên/email/điện thoại phổ biến, nhưng yêu cầu vận hành chỉ dùng dữ liệu giả lập với consent minh bạch. HTTP timeout 12 giây vẫn giữ; chưa hứa deadline hard toàn turn với DL/Neo4j đồng bộ.
