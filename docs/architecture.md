# Kiến trúc và data contracts

## Final limited fix — 24/12/2026

`safety.precheck` nhận tổ hợp dấu cảnh báo được khẳng định, phân biệt phủ định/giáo dục/giả định trong phạm vi rules đã thử; vẫn chạy trước privacy/subject/features/routing và dùng existing emergency template, độc lập KG/LLM/DL. Không chẩn đoán hoặc thay đổi schema/API. `resolve_query` nhận explicit “tiểu đường/đái tháo đường”; knowledge reference chưa rõ trả CLARIFICATION nhất quán để không tạo empty required answer. Medical bypass và chủ đề sửa xe dùng boundary hiện có. Chỉ2 runtime files đổi; grounding/Composer/storage/retrieval budgets giữ nguyên. [Root causes, tests, repeat benchmark và giới hạn](FINAL_LIMITED_FIX_REVIEW.md).

## Original messages revision — 24/12/2026

Original accepted user text giữ nguyên trong UI/SQL/History API/reload/resume. `ContextBuilder` deepcopy/sanitize current message/history/notes trước provider serialization; không mutate local text. Internal aliases/roles và `subject_display_labels` là local-only, assistant `subject_label` render plain text riêng với medical Markdown. Không checkbox/RAM-display workaround. State JSON fields có default, SQLite schema1 không đổi. Giữ symptom.status UNKNOWN/REPORTED_ABSENT/PRESENT, per-subject displayed fingerprints, guideline applicability/grounding/safety/DL gating. [Contract/evidence/limits](PREDEPLOYMENT_CONVERSATION_HOTFIX.md); C.2A source hashes là lịch sử, C.2B chưa approved/executed.

## Phase5.2C.2A — manifest approval binding và read-only preflight

24/12/2026: dedicated migration CLI bắt buộc `--manifest`/`--approved-manifest-sha256` với apply/rollback/verify; kiểm tra manifest byte hash và exact operations/baseline/post/rollback/aliases/journal sau khi build validated plan, trước driver connection. Snapshot-bound offline plan cũng có thể enforce manifest; default no-snapshot plan vẫn non-mutating/no connection. Guard này sửa approval-binding gap C.1, không thay candidate hoặc writer transaction/rollback images.

`phase52c2a_preflight` dùng shared TLS, explicit READ sessions/transactions, exact read allowlist trước dispatch, result update-counter checks và before/after snapshots. Procedure duy nhất là read-only db.info; không arbitrary queries/write EXPLAIN/PROFILE/apply/rollback. Fresh export chỉ được persist sau exact reviewed public baseline match, metadata timestamp/hash ở recovery sidecar. Không schema/runtime/Agent changes.

[Report/contracts/evidence/limitations](PHASE52C2A_FINAL_PREFLIGHT.md): readiness WITH_LIMITATIONS chỉ là đề xuất user review; real migration/rollback/restore chưa verified, account capability UNVERIFIED, exclusive maintenance còn là precondition vận hành. C.1 command blocks là lịch sử; dùng command plan mới.0 Aura writes/0 Gemini, chưa C.2B.

## Phase5.2C.1 — applicability, serialization và additive migration

24/12/2026: [contract/review/commands/giới hạn](PHASE52C1_PREDEPLOYMENT_REVIEW.md). Baseline JSON/Cypher giữ nguyên; candidate v2 tách biệt. `uspstf_bmi_scope` giữ UNKNOWN cho BMI23–<25 khi thiếu explicit Asian-American context; `classic_symptoms_or_crisis` là OR ba trạng thái, không suy từ any symptom. Hai predicates cố định, backward-compatible với legacy numeric/bool conditions; không rule engine mới. Whitelist patient context/subject isolation giữ nguyên, không thu thập/suy ethnicity/pregnancy/crisis/diabetes status.

Shared serializer giữ Fact `knowledge_json`, `source_version`, `source_locator`, `source_retrieved_at`, `source_verification_json`; Source mới giữ `verification_json`/`retrieved_at`; Topic giữ `knowledge_needs`. Batch nodes/edges giữ `batch_id`, `candidate_sha256`, `dataset_version`. `_safe_evidence` giữ full qualifiers và reject malformed/missing scoped provenance; legacy rows tiếp tục dùng được. OfflineRepo/CandidateRepository giữ cùng per-topic pool với Neo4j repository.

Dedicated tool mặc định offline plan; export/verify read-only; apply/rollback cần approved candidate/base/export hashes, target identity, batch, execution/maintenance flags. Exact baseline/postimage/schema/relationship checks; một explicit transaction, no managed retry. `KnowledgeMigration` journal commit cùng batch; rollback exact KG và giữ tombstone journal. Anchor lock chỉ serialize cooperating migrations, exclusive maintenance là precondition vận hành. Unknown commit phải reconcile; drift/external dependencies abort. Chưa real write/restore verified.

Runtime `knowledge_version` đọc active journal version và đối chiếu batch-owned nodes; orphan/multiple/version mismatch báo lỗi. Không marker/owned rows giữ baseline version. Candidate chưa publish production canonical; legacy seed generator fail fast với scoped metadata. Không đổi Agent/API/history/audit/LLM/DL/rules/TLS. Các mốc A/B dưới là lịch sử.

## Phase5.2 — scoped knowledge metadata,24/12/2026

Trạng thái PARTIAL/offline candidate, Aura chưa deploy. [Schema thực tế, provenance và gate C](KNOWLEDGE_COVERAGE_PHASE52.md). Baseline giữ35 Topic/137 Fact/29 Source; không đổi seed/API/history schema.

Neo4j repository đọc nullable Topic.knowledge_needs và Fact.knowledge_json/source_version/source_locator; null giữ semantics legacy, đã đối chiếu bốn query Aura. Nested metadata phải serialize JSON string nếu C được cấp quyền. `_safe_evidence` reject explicit UNVERIFIED, malformed JSON/conditions hoặc missing version/locator/source; Fact legacy không metadata tiếp tục qua whitelist cũ. Citation source có thể thêm version/locator; old FactID/text/source snapshot giữ nguyên.

Coordinator chỉ truyền knowledge context cho KGRAGAgent hỗ trợ chữ ký mới, khi có current clinical needs. Whitelist age/BMI và symptomatic=true từ observation khẳng định; missing conditions giữ UNKNOWN. Không chuyển notes/names/IDs/history; direct knowledge query không nhận context cá nhân. Retrieval dùng Topic capability, needs/conditions/test_terms; không eligibility/diagnosis engine, không tăng evidence/token/call budget. EXCLUDED loại packet, không kết luận người dùng không cần thăm khám. Clinical selection ưu tiên needs trong budget2; entailment/Composer giữ nguyên. Adapter override run cũ giữ chữ ký hai tham số.

Overlay chỉ được inject trong evaluation, không nối default app. Dataset version marker/additive transaction writer cho future Aura C còn phải review theo [kế hoạch](KNOWLEDGE_COVERAGE_PHASE52.md#20-proposed-migration-plan--chưa-thực-thi). Phase5.1 live vẫn BLOCKED503. Các mốc dưới là lịch sử.

Mốc hiện hành trước5.2: [Phase4.7 final quality refinement](#phase47-final-quality-refinement); bổ sung quality routing/completeness/perspective, giữ persistent history architecture bên dưới.

Mốc mới nhất: [Phase5.1 response planning và composition](#phase51--response-planning-và-composition); thay final assembly, không đổi retrieval/history/ownership/schema SQL.

Đối chiếu source ngày 23/12/2026. [AGENT_MAP](AGENT_MAP.md) điều hướng class/test; [DEVELOPMENT_STATUS](DEVELOPMENT_STATUS.md) ghi bằng chứng kiểm chứng.

**Hiện tại — Phase4.7:** chat UI dùng persistent workspace/history và demo AI authorization; contract mới ở [Phase4.7](#phase47--persistent-chat-và-current-intent-first). Các mục G2–G4.6 bên dưới giữ foundation/legacy path và lịch sử, không còn là mô tả toàn bộ chat storage/consent UI. Offline verified; chưa live Gemini/quality acceptance.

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

Runtime Aura TLS, kiểm chứng 23/12/2026: `start_backend.ps1`, `start_evaluation.ps1`, `start_neo4j.ps1` → `scripts/Initialize-TlsEnvironment.ps1::Invoke-WithProjectTlsEnvironment` → validate CA bằng interpreter được chọn → SSL_CERT_FILE (Process) → Python child → lazy Neo4j driver → Aura. Interpreter mặc định `.venv/Scripts/python.exe`; `-PythonExecutable` chọn interpreter khác, cwd child luôn là project root. Helper lấy Certifi qua `certifi.where()` khi biến unset/rỗng; mặc định Preserve giữ custom CA hợp lệ, custom lỗi thì fail fast, chỉ `-TlsPolicy Certifi` mới override tường minh. Snapshot biến và restore trong finally khi child thành công/thất bại/Action throw; không User/Machine/.env/system-store writes. Native runner giữ Unicode, spaces, quotes, empty arguments và exit code; backend check thất bại thì không chạy Flask. Evaluation không arguments chỉ hiện hướng dẫn, live vẫn phải opt-in và được cấp quyền.

Factory/application contracts giữ nguyên: `Neo4jKnowledgeRepository._get_driver`, neo4j+s, TrustSystemCAs/load_default_certs, CERT_REQUIRED, hostname verification; Windows CA store có thể được nạp cùng bundle, không gọi đây là Certifi-only trust. SSL_CERT_FILE được đặt trước driver/context init, không monkeypatch SSL/SDK. Pool cache SSLContext nên phải khởi động process mới sau thay đổi CA. Direct Python invocation không tự bootstrap: dùng launcher hoặc gọi helper quanh Action; không sửa env sau khi pool đã tạo. Fresh driver/auth/RETURN1/type2 và actual backend Chat API/evaluation preflight PASS; bằng chứng có mốc ở [DEVELOPMENT_STATUS](DEVELOPMENT_STATUS.md), không suy Gemini availability. KnowledgeService vẫn không offline JSON fallback; ConversationStore chỉ có receipt replay cho cùng UUID/body.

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

LLM runtime diagnostic23/12/2026: init path giữ nguyên `app.py load_dotenv(override=False)` trước routes → `create_app` → `create_chat_blueprint` → `LLMSettings.from_env/LLMService` → cùng service cho Coordinator/Explanation. Settings là snapshot immutable theo service/factory, không hot reload `.env`; Gemini adapter và SDK client vẫn lazy ở generation. Không ép enable hoặc đổi precedence môi trường. Phân loại warning: `not_configured` chỉ configuration disabled; Explanation thiếu service dùng `llm_service_unavailable`; lỗi constructor adapter dùng `adapter_initialization_failed` (trước bị gán nhầm grounding failure); ImportError SDK dùng `sdk_unavailable`; missing_api_key/consent_required/provider errors/grounding errors giữ nguyên điều kiện riêng. Không gửi raw exception hoặc thêm audit fields/public diagnostic endpoint.

`backend/scripts/diagnose_llm_runtime.py` khởi tạo factory thật trong network guard, đọc metadata whitelist/key boolean, lưu evidence mới. `--compare-local` chỉ POST create conversation tới loopback5000 để đối chiếu external_processing; không chat turn/count/generate. Script phân biệt factory mới với listener hiện hữu, không chứng minh settings nội bộ của listener hoặc Gemini live. Bằng chứng/mock tests và phần runtime còn cần xác minh ở DEVELOPMENT_STATUS.

Root cause thực tế23/12/2026: nhiều backend cũ cùng LISTENING127.0.0.1:5000 trên Windows, một process giữ LLM_ENABLED=false từ trước khi .env được sửa. Restart một process mới không thay thế listener cũ. Sau khi người dùng cho phép mất hội thoại RAM, các instance trùng được dừng, launcher nguyên bản chạy một backend mới, metadata consent/external_processing=true và duy nhất một listener được xác minh. Entrypoint `__main__` hiện gọi `ensure_backend_port_available` trước chat factory: Windows probe socket dùng SO_EXCLUSIVEADDRUSE để phát hiện cả listener dùng SO_REUSEADDR, địa chỉ bận/unavailable thì báo lỗi an toàn và exit2. Không thay host/port, launcher, TLS, factory DI/consent/grounding. Precheck đóng socket trước Flask bind nên không phải lock chống race giữa các launch đồng thời; WSGI server gọi factory riêng tự sở hữu socket policy.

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

### Chat API contract foundation/legacy memory

Mọi response dùng AgentMessage coordinator/version chat-v1 + disclaimer, Cache-Control:no-store. Chỉ JSON, body ≤16 KiB, reject duplicate keys/NaN/Inf/extra keys. Message 1–2.000 ký tự hoặc action, không nhận history/features/prediction/evidence/rule results từ client. conversation_id/client_message_id là UUID; request_id server cấp cho turn và giữ khi replay. Header X-Conversation-Token là capability, không phải key Gemini.

| Endpoint | Request / kết quả |
|---|---|
| POST `/api/chat/conversations` | `{external_llm_consent?:bool,synthetic_data_only?:bool}`; cả hai true mới consent cloud, LLM_ENABLED còn phải true. 201: ID/token/revision=0/expires_at/provider/model/data policy/external_processing |
| POST `/api/chat` | `{conversation_id,client_message_id,expected_revision,message}` hoặc thay message bằng action. 200: payload answer/segments/intent/sources/missing_information/missing_features/trace/grounding/availability/warnings/subject/patient_revision/patient_summary/confirmation/agent_results/revision/expiry |
| POST `/api/chat/reset` | `{conversation_id,expected_revision}` + capability; 200 reset=true, xóa server context. Không tự tạo cuộc mới |

Actions exact keys: `{type:'switch_subject'}`; `{type:'confirm_assessment',confirmation_token}`; `{type:'set_external_llm_consent',granted,synthetic_data_only}`. Confirmation object chứa token/subject_id/patient_revision/`expires_at` monotonic và từ Giai đoạn 4 thêm `expires_at_utc` ISO UTC ổn định lúc cấp token. UI chỉ so sánh trường UTC; replay không gia hạn nonce. Server vẫn quyết định hạn bằng monotonic; đồng hồ trình duyệt có thể lệch. Confirmation không được gửi tới LLM. Bare “có” không chạy DL. Payload agent_results chỉ snapshot từ Agent thật với subject/revision/origin request ID. Rule flags/model score không đổi nghĩa thành nhãn chẩn đoán.

HTTP 400 invalid_request/action; 413 oversized; 415 wrong media type; 404 conversation_unavailable (ID/token sai, reset/expired); 409 busy/revision/duplicate conflict/confirmation stale/turn limit; 429 state/capacity/rate cap; 503 chat_not_configured; unexpected execution lỗi chung 500 không raw exception. Retry-After=900 cho 429. Không tự replay sau revision conflict hoặc hết hạn. expires_at là thông tin wall clock, TTL authority dùng monotonic.

Operational limits: 30 creates và 30 turns/cuộc mỗi rolling 15 phút, 100 conversations/TTL/bytes/history theo foundation; token reservations toàn app process tối đa CHAT_PROCESS_TOKEN_BUDGET mặc định 600.000/rolling giờ. Replay không tiêu quota/calls lần nữa. Không background scheduler/patient DB/audit chat. Memory mất khi restart, không multi-worker/production auth; capability/PII guard không thay kiểm soát truy cập production hoặc chứng minh dữ liệu giả. Có guard tên/email/điện thoại phổ biến, nhưng yêu cầu vận hành chỉ dùng dữ liệu giả lập với consent minh bạch. HTTP timeout 12 giây vẫn giữ; chưa hứa deadline hard toàn turn với DL/Neo4j đồng bộ.

## Phase4.7 — Persistent chat và current intent first

### Luồng và storage boundary

```mermaid
flowchart LR
  UI[React history controller] -->|workspace capability + conversation session| API[Chat API]
  API --> History[PersistentConversationStore]
  History --> DB[(SQLite chat history)]
  History -->|draft state in transaction| Coordinator[Coordinator.run_chat]
  Coordinator --> KG[KG Agent]
  Coordinator --> Explanation[Explanation + grounding/completeness]
  Explanation -->|authorized synthetic data only| LLM[Existing LLMService]
  Coordinator -->|explicit valid confirmation only| Assessment[Existing assessment agents]
```

`ChatHistoryRepository` và `PersistentConversationStore` ở `backend/conversation/history_repository.py` sở hữu SQL/serialization, không SQL trong API/Coordinator. DB mặc định `outputs/chat_history.sqlite3`, override `CHAT_HISTORY_PATH`; tạo lazy ở lần dùng workspace đầu tiên. DB này **tách audit.sqlite3**, không lưu history vào Neo4j, không thay audit whitelist. Constructor từ chối path trùng AUDIT_DB_PATH. Production history DB không được tạo trong automated verification; toàn bộ test dùng DB tạm.

SQLite schema v1, `PRAGMA user_version`; migration0→1 chỉ cho DB trống, trong transaction. Schema/version lạ hoặc DB khác có tables bị từ chối an toàn (503), không drop/reseed/overwrite. Test xác minh unknown version và unrelated DB unchanged. Dùng foreign keys, WAL, busy timeout150ms; quota không tự xóa dữ liệu. Các file SQLite/WAL/SHM đã được .gitignore hiện tại bao phủ.

| Table | Nội dung chính |
|---|---|
| chat_workspaces | owner UUID, workspace token hash, created UTC |
| chat_conversations | owner FK, title/custom-title, created/updated, revision, versioned structured state JSON, session hash/issued/expires |
| chat_messages | conversation FK/cascade, message ID, order, role, original accepted user text nguyên văn hoặc final assistant text, UTC created, final assistant metadata JSON |
| chat_receipts | conversation/client-message composite key, request digest, committed final response/revision; không raw request/provider debug |

State JSON chứa typed patient/provenance/results, subject revision, original-text history window, current/suspended objective, current topic, structured summary, processed subject references và authorization source. Alias lookup key vẫn là SHA256 của NFC/case-fold/whitespace-normalized reference (giữ dấu để không nhập Lan/Lân), value là Subject_n; local `subject_display_labels` giữ label và được persist. Original user text/labels có thể chứa thông tin cá nhân, không anonymized/encrypted. Không gửi name/role/display/hash maps hoặc raw history tới provider. Confirmation object/token bị loại khỏi state, subject snapshots, historical metadata và durable receipt; chỉ active runtime giữ nonce và một số replay responses trong giới hạn RAM. Legacy state thiếu label field có default; không reconstruct original names bị mất.

### Transaction, session và restore

Mỗi turn dùng `BEGIN IMMEDIATE`: kiểm tra owner/session/expiry → durable receipt → expected revision → chạy operation trên draft → ghi state/messages/receipt/title/counters → quota → commit. Lỗi/khởi động lại giữa write rollback cả nhóm. SQLite serializes writes kể cả trong thời gian mock/provider operation; request khác có thể nhận409 busy, không retry generation tự động. Read details dùng read transaction để message list và state/revision cùng snapshot. Test bao gồm commit giữa hai read, storage/quota failure, crash process trước commit và reopen từ process khác.

Durable receipt replay không thêm message hoặc chạy operation lại sau commit; body khác cùng client ID trả409. Không tuyên bố exactly-once external provider qua process crash **trước** durable commit. Memory legacy receipts cũng chỉ giữ request digest, không raw rejected request. Confirmation replay sau restore không khôi phục nonce có thể thực thi; trong runtime nonce còn hợp lệ vẫn bound subject/revision/expiry.

TTL chỉ áp dụng runtime conversation session/capability, không delete history. Resume bằng owner workspace capability xoay conversation token, giữ conversation revision/state/messages; state monotonic timestamps rebase sang process mới, persistent timestamps dùng UTC wall clock. Confirmation cache không rehydrate; old nonce không chạy assessment. Một session token hiện hành/cuộc: resume từ client khác làm token cũ hết hiệu lực, CAS vẫn chặn stale turns. Frontend serialize navigation và chờ turn đang chạy kết thúc, nên late reply không ghi đè cuộc đang chọn.

Giới hạn hiện tại:100 conversations/workspace,1000 turns/conversation, tối đa64MiB logical persisted state/message/receipt bytes (không phải hard file/WAL size), state/window/cache theo StoreLimits. Full history lưu ở messages, history window trong state và prompt bounded; không gửi toàn bộ transcript dài. Khi đầy, báo429; không tự prune lịch sử. Create/turn rate caps và LLM budgets foundation giữ nguyên.

### Access control và demo AI policy

History management chỉ cho loopback bind + loopback remote/Host/Origin phù hợp; không bật CORS hoặc mở host/public network. `POST /workspaces` cấp random capability cho local browser profile. DB chỉ giữ token hash, browser localStorage giữ workspace capability, last conversation ID và AI preference; không lưu transcript/patient data ở localStorage. List/get/rename/delete/resume đều cần `X-Workspace-Token`; gửi turn persistent cần thêm `X-Conversation-Token`. Biết conversation ID không đủ quyền truy cập. Workspace token mất/đổi browser origin/profile thì không có auto-recovery hoặc public list; đây không phải production authentication.

`CHAT_LOCAL_DEMO=true` mặc định trong local academic scope được người dùng phê duyệt; ngoài loopback không tự bật. New history conversation có demo authorization khi backend LLM_ENABLED cho phép và ai_mode không opt-out. `state.consent` vẫn None nếu không có explicit consent; demo grant ở `demo_authorization`, metadata `authorization_source=demo_configuration`. Explicit consent dùng source riêng. `synthetic_data_only=false` nay tạo local-only history với privacy_hold, không cấp consent/demo grant; enable AI/set consent không vượt hold. Explicit external_llm_consent=false/ai_mode=false được tôn trọng. `set_ai_mode` tắt grant và generation, không sửa server config hoặc override LLM_ENABLED=false. Settings của cuộc được khôi phục khi resume; local text persistence không phải external consent.

Privacy giữ hard block phone/email/address/identity codes/secrets/real-data declarations cho external processing; current message/history/notes gửi provider luôn qua sanitization, không dùng thay tên để hợp thức hóa dữ liệu thật. Khi khai dữ liệu thật, privacy_hold và follow-up external/extraction restrictions vẫn giữ sau restore. Accepted local message được lưu nguyên văn kể cả khi provider bị chặn; validation có thể từ chối invalid request nhưng không rewrite accepted text. Privacy detection là bounded heuristics, không chứng nhận DLP; chỉ dùng dữ liệu giả lập với external AI. SQLite local không được ứng dụng mã hóa; filesystem/browser profile là trusted boundary, UI công khai local privacy implications.

### Conversation intelligence và final response

Router tái dùng taxonomy hiện có: explicit definition/comparison/symptoms ưu tiên kiến thức hiện tại; deictic follow-up giữ referent, topic mới tường minh không bị topic cũ rewrite. Chuyển kiến thức suspend objective cá nhân, không xóa patient state; resume/cập nhật cá nhân lấy lại objective và đúng subject. Subject snapshots cho phép trở lại named subject đã xử lý, không trộn tuổi/state giữa người/cuộc.

ContextBuilder chọn context theo intent: knowledge request không mang patient fields/notes/objective/missing questions cũ, chỉ relevant non-patient history/topic; personal request dùng validated typed facts/provenance và bounded summary. Prompt ưu tiên current request, không yêu cầu đủ8 fields cho knowledge/screening. DL vẫn cần explicit assessment request và valid confirmation cho đủ8 features.

Sau validator, Explanation kiểm tra câu trả lời kiến thức còn nội dung KG phù hợp hay chỉ còn question. Nếu LLM bỏ/làm mất phần chính, restore selected/sent validated KG excerpts, không generate lần nữa, method=deterministic_fallback khi toàn bộ final content do server tạo. So sánh thiếu coverage restore các facts có sẵn và nêu limitation nếu thiếu object; no-evidence question-only trả local limitation, không bịa định nghĩa/citation. Grounding Validator không bị nới lỏng. `retrieval_summary` tách retrieved/selected/used counts, sources chỉ từ final used claims. Safety/provider/SDK/privacy/AI-disabled/grounding reasons tách biệt.

### API bổ sung cho history

Responses dùng AgentMessage/chat-v1 envelope như API cũ, payload dưới đây. Các management routes dùng workspace header và local-access gate.

| Method/path dưới /api/chat | Request → payload chính |
|---|---|
| GET /policy | → ai_available, default_ai_mode, demo_mode, history_available (product policy, không key/config diagnostics) |
| POST /workspaces | `{}` → workspace_token (chỉ trả plaintext khi cấp) |
| GET /conversations | → conversations sorted updated descending, ID/title/UTC timestamps/revision/status |
| POST /conversations | Workspace header + `{ai_mode?:bool}`; explicit consent fields còn tương thích → ID/session token/revision/authorization_source/ai_mode/external_processing |
| GET /conversations/{id} | → details + ordered messages + current patient summary/objective/AI mode |
| GET /conversations/{id}/messages | → ordered messages với final metadata/trace/sources, historical=true |
| POST /conversations/{id}/resume | `{}` → details/messages/current revision + new conversation token/expiry; không assessment/generation |
| PATCH /conversations/{id} | `{title,expected_revision}` → updated title/details; privacy-checked title, không generation |
| DELETE /conversations/{id} | `{expected_revision}` → deleted=true; cascade messages/state/receipts, invalidate sessions/cache |
| POST /api/chat (đường dẫn đầy đủ) | Body cũ + hai capability headers cho persistent conversations; extra response retrieval_summary/user_message_display/authorization_source/ai_mode |
| POST /reset | Còn tương thích, explicit reset xóa đúng conversation đã authorize; UI “Cuộc trò chuyện mới” dùng create và giữ history cũ |

Action mới `{type:'set_ai_mode',enabled:bool}`. Management401 workspace required,404 not-owned/deleted/expired session,409 busy/revision/idempotency/confirmation,429 capacity/rate/turn cap,503 storage/schema unavailable; errors không raw SQL/exception. Rename không đổi turn revision, nhưng kiểm tra current revision để tránh update stale; delete kiểm tra revision và không đụng audit/Neo4j/model. Xóa là logical SQL deletion, không hứa secure erase tệp/WAL/backups.

POST create/turn/reset **không có workspace header** vẫn là legacy capability/in-memory flow để giữ compatibility; UI mới luôn dùng workspace history. ChatRepository không migrate RAM conversations của phiên cũ. Khởi động lại backend sau nâng cấp rồi refresh UI cùng origin; không tự dùng server/test process cũ. Source map/test commands/evidence ở AGENT_MAP, PROJECT_CONTEXT và DEVELOPMENT_STATUS.

## Phase4.7 final quality refinement

Đối chiếu23/12/2026; supersede phần quality/completeness trước refinement, không đổi history/API authorization/SQLite schema.

- Coordinator dùng `guidance_knowledge` theo current intent + active objective + processed update, chỉ query khi cần knowledge. Một query có scope mỗi guidance turn: symptoms, testing options hoặc HbA1c role; age trong screening objective cần evidence nhưng không tự tạo age-based recommendation. Không query vô điều kiện hoặc tái dùng snapshot chéo chủ thể.
- Selector nhận knowledge_needs, chọn bằng nội dung có liên quan, không chấp nhận chỉ trùng “tuổi”. Bundled KG chưa có validated age screening guideline; không ép dùng fact type1 thay thế.
- `clinical_fallback` tổng hợp patient reports, exact validated excerpts và server policy thành segments riêng. `complete_clinical` giữ validated LLM text và thêm phần thiếu sau filter: explanation/known context/safe next step/uncertainty/follow-up cần thiết. Không gắn citation cho server safety/report/question. Provider/KG failure giữ policy, không fake knowledge.
- Canonical equivalence hữu hạn giữ quantities/negation/modality/conditions/population; hỗ trợ nhiều câu đảo thứ tự khi mọi cited fact đều hiện diện. Không semantic-overlap entailment, không thêm verifier call. General medical assertions có thể bị unsupported_medical_claim; SELF bị gọi “người này” là patient_context_mismatch.
- State JSON thêm `subject_perspective` mặc định GENERAL khi đọc state cũ; SELF chỉ từ lời khai rõ, THIRD_PARTY theo subject resolution. Subject memory lưu/restore field bằng `.get` tương thích snapshot cũ. SQL schema vẫn1, không migration phá dữ liệu hoặc thay history_repository. Upgrade đọc được JSON cũ; không tuyên bố rollback binary cũ đọc field mới.
- Context giữ objective và typed current-subject data qua history trimming; knowledge scope GENERAL/patient rỗng. System/prompt tránh instruction lặp. `BuiltContext.metrics` chứa component UTF8 bytes, initial/final local reservation và history entries removed; chỉ evaluation sink nhận diagnostics này. Reservation là serialized byte bound+256, không actual token count; không tăng default cap4000 hoặc turn budget.
- Response bổ sung `content_origin:{validated_llm_segments,server_segments}`. `generation_method=llm` khi còn model content, all-server là deterministic_fallback; kg+policy/report là mixed. Sources chỉ lấy IDs trong final segments, không theo retrieved count.
- Actual chat trace bổ sung `action` retrieve_knowledge/compose_response và `result_summary` count fields từ thực thi; UI map labels cố định, giữ status/duration/error. Metadata được persistent cùng response; không raw prompt/candidate/debug/chain-of-thought trong API/audit. Native clipboard và restored trace trong Edge PASS; chưa tái hiện bare markers môi trường user.

Evidence, before/after byte costs, rubric mỗi lượt, tests và knowledge gaps ở [DEVELOPMENT_STATUS](DEVELOPMENT_STATUS.md#phase47-final-quality-refinement--23122026). Đây là offline verification, không live quality acceptance.

## Phase5.1 — Response planning và composition

Đối chiếu23/12/2026, baseline commit c088853. Luồng trước: validated LLM segments → append clinical supplements → join. Luồng mới: deterministic response plan → generation với plan hint → schema/claim validation → completeness → deterministic composer → final checks → metadata/citations/rendering. Composer thuộc Explanation flow, không Agent mới/provider call mới.

`plan_response` chọn safety/knowledge/clinical/conversation. Safety giữ nguyên server action. Knowledge trả lời trực tiếp, không follow-up ép buộc; clarification chưa rõ vẫn được hỏi. Clinical action question ưu tiên main trước; information update ưu tiên context mới rồi main/explanation. Questions xuống cuối.

`compose_response` nhận validated model segments, trusted server segments, state/evidence/plan. Internal Part giữ origin và role; không dựa vào việc text giống nhau để gán origin sau composition. Server policy được tách ở ranh giới câu hoàn chỉnh; model/KG claims không bị cắt làm mất điều kiện. Chỉ layout whitespace được reflow cho prose KG và các nhóm evidence/next_step/uncertainty; list Markdown được giữ. Không thêm câu nối, suy luận hay medical claim mới. Segment text/IDs vẫn nguyên vẹn dù answer trình bày gọn hơn.

Dedup policy: exact text (case/whitespace normalized nhưng giữ dấu/numbers/units/negation), cùng kind và cùng support IDs; hoặc full-sentence variants đã kiểm tra của một hành động đi khám với cùng subject. Ưu tiên giữ model wording hợp lệ khi đúng equivalence. Khác citation, điều kiện, thời hạn, specialist scope hoặc chưa chứng minh tương đương thì giữ riêng. Không keyword overlap/LLM dedup. Chấp nhận còn trùng gần nghĩa khi cần giữ safety/qualification.

Sau composition: kiểm tra safety/PII, revalidate model/KG/agent/general patient reports, xác minh server fragments nằm trong authored content và clinical required components còn đủ. Grouped validated KG coverage được nhận theo support IDs đã kiểm chứng. Failure phát cảnh báo `composition_validation_failed` rồi dùng composed trusted fallback đã kiểm tra; không im lặng báo success của model. Provider categories không đổi.

Contract tương thích:

- `segments`, `sources`, `generation_method`, `content_origin`, grounding/availability/retrieval_summary/history_truncated giữ ý nghĩa, được tính lại theo final content.
- Thêm optional `segment_origins`: array song song final segments, mỗi phần tử `validated_llm` hoặc `server`. Counts ở content_origin cộng đúng số segments; số segments không đo giá trị LLM.
- `answer` là rendered text của final segments; có thể gộp whitespace giữa các đoạn cùng role, không còn cam kết bằng literal double-newline join. Citations vẫn ánh xạ qua support IDs của segments, sources_for chạy sau composition.
- Toàn bộ model content bị thay/xóa → deterministic_fallback. Safety giữ safety_template. Mixed clinical KG/report/policy vẫn mixed; không gắn grounded_kg cho toàn câu trả lời hỗn hợp.

Provider response schema/SDK/model/timeouts/retries/token caps không đổi. Prompt thêm plan/one-function-per-segment, main-first/questions-last và cấm filler/duplicate/new claims; không yêu cầu model sinh lại entire server fallback. Cause/specialist assertions không được lách qua general/question; hướng dẫn trao đổi để bác sĩ đánh giá nguyên nhân không bị coi là causal assertion.

SQLite/history repository/workspace authorization, privacy/default AI, Coordinator/KG/DL/rules/monitoring/legacy report/TLS/port guard không đổi. User đã báo manual fallback4.7 tốt7/7; live Gemini/UI metadata còn filtered/provider issues. Không suy HTTP503 hoặc validator lỗi nếu original diagnostics/candidate không có. Offline results/rubric/remaining limits ở [handoff](DEVELOPMENT_STATUS.md#phase51--final-response-quality); live/academic acceptance pending, không tự Phase5.2.
