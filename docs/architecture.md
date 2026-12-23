# Kiến trúc và data contracts

Đối chiếu source ngày 23/12/2026. [AGENT_MAP](AGENT_MAP.md) điều hướng class/test; [DEVELOPMENT_STATUS](DEVELOPMENT_STATUS.md) ghi bằng chứng kiểm chứng.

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

`frontend/src/App.jsx` có knowledge mode mặc định và report mode, state trong React. `lib/patient.js` validate form; `lib/api.js` fetch/timeout/lỗi; `lib/report.js` và `lib/knowledge.js` kiểm tra response. Components hiển thị nguồn/trace/report và hỗ trợ copy text. Frontend gọi `/report/generate`, chưa gọi `/assess`.

`backend/app.py::create_app()` nạp dotenv trước services, ensure_ascii=True tương thích PowerShell 5.1; Flask debug tắt. FLASK_HOST/FLASK_PORT mặc định 127.0.0.1:5000. Vite 127.0.0.1:5173 proxy `/api` tới cổng 5000 cố định. VITE_API_BASE_URL hỗ trợ base khác; deployment khác origin cần cấu hình tương ứng.

Tên config, không ghi giá trị bí mật: DL_MODEL_BACKEND, MODEL_MANIFEST_PATH (sklearn), NEO4J_URI, NEO4J_USER (fallback NEO4J_USERNAME), NEO4J_PASSWORD, NEO4J_DATABASE, AUDIT_DB_PATH. Services ở module scope; đổi backend cần restart. Default trong source nếu không có biến là sklearn; không suy ra backend runtime từ README.
