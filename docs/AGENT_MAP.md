# Bản đồ Agent và source

## Final limited fix — 24/12/2026

`conversation/safety.py::{_emergency_signs,precheck,injection}`: emergency groups/negation/educational scope và bypass boundary. `intent_router.py::{resolve_query,plan_turn}`: explicit disease subject, unresolved knowledge → clarification, engine/vehicle out-of-scope. `tests/test_final_limited_fix.py`:17 methods; registered trong full backend runner471 PASS;50 KG tests PASS riêng, counts overlap. `scripts/final_limited_fix_check.py` capture sanitized reproduction; `final_limited_fix_review.py` so sánh frozen100. [Báo cáo/evidence/giới hạn](FINAL_LIMITED_FIX_REVIEW.md). Không Agent/API mới.

## Original messages revision — 24/12/2026

Local originals: `store.execute`, `PersistentConversationStore.execute`, `encode_state` và History API giữ nguyên text; `chat.js`/`chatHistory.js` không trim hoặc thay bằng sanitized echo. Provider boundary: `ContextBuilder.build` deepcopy/sanitize current message/history/notes; `privacy.sanitize_message` giữ aliases/roles, tùy chọn record local label. Coordinator trả `subject_label`, `ChatInterface` render plain text tách Markdown. Existing extraction/patient_context/guidance/intent/composition giữ các cải tiến trước. Tests: `test_original_messages`9 cases, previous hotfix/privacy/history suites, frontend helpers và actual Flask browser; `original_messages_revision_eval.py` chụp actual temporary SQL/API/provider evidence. Fixture-only `/__test__/persisted` không phải production endpoint. [Báo cáo](PREDEPLOYMENT_CONVERSATION_HOTFIX.md).

## Phase5.2C.2A — điều hướng24/12/2026

- `scripts/phase52_migrate.py`: thêm `validate_manifest` và CLI flags binding approved manifest; apply/rollback/verify thiếu manifest/hash phải fail trước connection.
- `scripts/phase52c2a_preflight.py`: `assert_read_only`, `ReadOnlyTransaction`, `read_live`, `structured_diff`, `validate_references`, `run`; exact Aura reads, logical export và offline CLI plan, không migration writes.
- `tests/test_phase52_migration.py`:21 tests; mới manifest/image tampering và missing approval guards. `tests/test_phase52_preflight.py`:7 tests allowlist/counters/drift/privacy/references/explicit read adapter.46 targeted/426 backend/16 TLS PASS, counts overlap.

[Final report/hash/commands](PHASE52C2A_FINAL_PREFLIGHT.md). Runtime Agent/KG/applicability/grounding source giữ C.1; real candidate Aura acceptance NOT RUN vì chưa deploy. User một Aura Free,0 Aura writes/Gemini, C.2B/rollback cần approval riêng. Các mốc dưới là lịch sử.

## Phase5.2C.1 — điều hướng24/12/2026

- `services/knowledge_applicability.py`: `valid_conditions`, `applicability`, hai fixed predicates và whitelist context.
- `services/knowledge_serialization.py`: canonical JSON/property validation, `node_properties`, `evidence_row`; không DB I/O.
- `services/neo4j_service.py`: full scoped Fact projection/`knowledge_version`; KnowledgeService giữ full qualifiers/source review/version.
- `scripts/phase52_migrate.py`: `read_snapshot`, `validate_baseline`, `make_plan`, `classify`, explicit `execute`, exact `write_apply/write_rollback`; default offline plan.
- `scripts/phase52c1_prepare.py`: deterministic v2 builder; `phase52c1_verify.py`: regression evidence; `start_knowledge_migration.ps1`: shared TLS launcher.
- `tests/test_phase52_migration.py`:19 offline/mock tests,55 apply/38 rollback failure points, three-repository parity; không real transaction tests.

[Report/actual checks/limits](PHASE52C1_PREDEPLOYMENT_REVIEW.md). C.1 PARTIAL; C.2 chưa chạy;0 Aura writes/Gemini. Không Agent mới. Các mốc A/B dưới là lịch sử.

## Phase5.2 — điều hướng24/12/2026

| Nhu cầu | Điểm vào, tương đối backend/ |
|---|---|
| Live read-only inventory/parity | scripts/phase52_kg_audit.py::main, QUERIES |
| Overlay/validation | scripts/phase52_candidate.py::load_candidate, CandidateRepository; JSON ở data/knowledge/candidates/ |
| Expected sets/transcript/metrics | scripts/phase52_eval.py::evaluate, conversation; FactIDs chỉ ở fixtures |
| Manifest/rollback RAM | scripts/phase52_plan.py::manifest, simulate, rollback; không Aura writer |
| Context/applicability | services/knowledge_applicability.py::chat_knowledge_context, applicability; Coordinator → KGRAGAgent.run(context) |
| Metadata/rank/selection | knowledge_service._safe_evidence/query, neo4j_service nullable projection, grounding.relevant_evidence, intent_router.guidance_knowledge |
| Guards/regression | tests/test_phase52_knowledge.py18 tests + helper selector; safety.unsafe_answer word boundaries |

[Báo cáo](KNOWLEDGE_COVERAGE_PHASE52.md). Phase5.2B PARTIAL/formal ADA source gate; C chưa chạy. Không Agent mới; Composer/LLM/history/API/DL/rule giữ nguyên. Các mốc bên dưới là lịch sử.

**Controlled live5.1 evaluation:** `scripts/phase51_live_acceptance.py::{Ledger,client_factory,prepare,execute}`; `chat_quality_eval.main` thêm dispatch3 dòng cho existing launcher, không đổi production Agents. `tests/test_phase51_live_acceptance.py`:7 guard tests PASS riêng (không tự cộng vào387 regression cũ). Live mới cap7/7, actual1/1 và verified503/UNAVAILABLE → BLOCKED, không retry; details [handoff](DEVELOPMENT_STATUS.md#phase51-controlled-live-acceptance--23122026). Workspace/SQLite tạm, per-request fsynced reservation, one-shot marker; không tự gọi lại.

**Phase5.1:** mới `conversation/composition.py::{ResponsePlan,plan_response,Part,ComposedResponse,compose_response}`; Explanation.respond_chat gọi plan trước generation và compose sau validation/completeness. `guidance.clinical_fallback` tách server action/next-step/uncertainty; test update chỉ nhắc context mới. `grounding.validate_segments` chặn causal/specialist assertion lách qua general/question nhưng vẫn cho hướng dẫn trao đổi để đánh giá nguyên nhân. `scripts/phase51_eval.py`:6 modes, before/after tương đương; `tests/test_phase51_composition.py`:20 tests, tích hợp helper tổng387. Browser fixture/spec thêm2 cases composition qua Flask. Không đổi Coordinator/repository/API/KG retrieval/DL/rules. Chi tiết [handoff](DEVELOPMENT_STATUS.md#phase51--final-response-quality).

**Final refinement —23/12/2026:** `intent_router.guidance_knowledge` lập knowledge need; Coordinator áp dụng theo objective/patient update; `grounding.relevant_evidence(..., knowledge_needs)` chọn đúng need. `guidance.{clinical_fallback,complete_clinical}` phục hồi KG/report/policy riêng; `_supported` chỉ bounded equivalence, không semantic overlap. `subject_perspective`/switch_subject giữ perspective qua JSON restore; ContextBuilder.metrics chỉ local costs. Explanation trả content_origin; trace có action/result_summary thực. Mới `scripts/refine47_eval.py`, `tests/test_phase47_refinement.py`15 tests; core367,50 KG+16 TLS,72 frontend,17 browser/build PASS. Counts352/15 bên dưới là mốc trước refinement. [Handoff](DEVELOPMENT_STATUS.md#phase47-final-quality-refinement--23122026).

Đối chiếu 23/12/2026. Contract field chi tiết ở [ARCHITECTURE](ARCHITECTURE.md); bảng này hướng dẫn chọn source cần đọc. Mọi Agent dùng `run()` trả `AgentMessage`, Coordinator có các entrypoint riêng.

## Phase4.7 — Điều hướng nhanh hiện tại

| Phạm vi | Symbols/files cần đọc |
|---|---|
| History storage/schema/restore | `conversation/history_repository.py::{ChatHistoryRepository,PersistentConversationStore,encode_state,decode_state,without_confirmation}`; SQLite riêng, lazy schema v1, transaction/read snapshot/receipts/capabilities/quota |
| State và subject identity | `conversation/contracts.py::ConversationState`; `patient_context.py::switch_subject`; current/suspended objective, subject_memory, privacy_hold, authorization sources, non-restorable nonce |
| Privacy | `conversation/privacy.py::{sanitize_message,safe_history,hard_private,permission}`; NFC/case-fold stable aliases, giữ dấu để không merge người; no raw identifying history/DB input; `safety.py::cloud_allowed` |
| Intent/context/completeness | `intent_router.py::{plan_turn,resolve_query,comparison_targets,update_topic}`; `context_builder.py::build`; Coordinator.run_chat; Explanation.respond_chat (restore trusted fallback after filter) |
| History API/policy | `api/chat_routes.py::create_chat_blueprint`; workspace management + persistent flow khi có workspace header; legacy memory flow còn tương thích. Contract chi tiết chỉ ở architecture |
| UI history/Settings | `frontend/src/lib/chatHistory.js::{historyApi,createHistoryController}`; ChatInterface sidebar/dialogs/AI switch, SafeMarkdown/AgentTrace giữ actual metadata; `lib/chat.js` giữ legacy helpers/controller tests |
| Backend tests | `test_phase47_intelligence.py`:15 tests; `test_phase47_history.py`:23 tests; đã tích hợp vào `check_chat_backend.py` tổng352 PASS. Các count là mốc phiên, xem assertions/handoff nếu source đổi |
| Browser/current regression | `frontend/browser-tests/phase47.spec.js`15 cases; `playwright.phase47.config.js`/`vite.phase47.config.js`; `backend/scripts/phase47_mock_server.py` synthetic/tempDB/network block; default và Flask config alias cùng suite mới, không ghi đè old evidence |

Paths Python ở bảng trên tương đối backend trừ frontend. Artifact/test proof và giới hạn copy workflow/live quality ở DEVELOPMENT_STATUS; không suy clinical/live PASS từ fixtures.

| Agent / class | Nhiệm vụ; input → output | Method/source chính | Dependencies |
|---|---|---|---|
| Patient Data / PatientDataAgent | features thô → features canonical, change log hoặc issues; không inference/DB | `backend/agents/patient_data_agent.py::run`; `backend/core/patient_data.py::normalize_patient_features` | `core/features.py::validate_features`, FEATURE_NAMES/NUMERIC_BOUNDS |
| DL Prediction / DLPredictionAgent | features strict → nhãn dataset và score chưa hiệu chuẩn; lỗi model rõ ràng | `backend/agents/dl_prediction_agent.py::run`; `backend/services/dl_service.py::DLPredictionService.predict/readiness/_read_and_verify/_get_pipeline` | pandas/joblib, schema, manifest/artifact; dispatch Keras khi được chọn |
| Rule-Based / RuleBasedAgent | features canonical + DL payload → flags/evaluations/evidence, không thay nhãn DL | `backend/agents/rule_based_agent.py::run`; `backend/rules/rule_engine.py::evaluate_rules`, `_validated_prediction`, `rule_catalog`, RuleSpec/RULES | Strict features/prediction validation; 7 luật nội bộ, nguồn NIDDK hoặc schema project |
| KG/RAG / KGRAGAgent | question 3–500 ký tự searchable → answer extractive/no_evidence + sources | `backend/agents/kg_rag_agent.py::run`; `backend/services/knowledge_service.py::KnowledgeRetrievalService.query` | Neo4jKnowledgeRepository; validate_question, normalize, score_topic, _topic_matches, _select_topic_ids, _rank_facts, _safe_evidence |
| Coordinator / CoordinatorAgent | Legacy features → workflow/report/audit; chat draft+intent/context → Agent chọn lọc và response | `backend/coordinator/coordinator_agent.py::run`, `run_with_explanation`, `run_full_with_monitoring`, `run_chat`, `_invoke`, `_summary` | Inject Agent objects; chat_llm/TurnBudget, conversation helpers; run_chat không Monitoring |
| Explanation / ExplanationAgent | Legacy workflow → report template; chat context/Agent results/evidence → LLM hoặc fallback đã validate | `backend/agents/explanation_agent.py::__init__/run/respond_chat`; report_builder chỉ cho run legacy | LLMService DI, ContextBuilder, grounding/safety; không gọi SDK trực tiếp, không đổi template report |
| Monitoring / MonitoringAgent | Coordinator message cùng request_id + route_kind → audit write status | `backend/agents/monitoring_agent.py::run/readiness`; `backend/monitoring/audit_repository.py::AuditRepository.record/_connect/summary/recent/purge_older_than` | SQLite, whitelist metadata, UTC clock; readiness có thể tạo DB |
| RL | Catalog tùy chọn, chưa có class/runtime | `backend/core/registry.py::AGENT_CATALOG` | Chưa có |

## Inference và model lifecycle

- `backend/services/keras_dl_service.py::KerasDLPredictionService`: `predict`, `readiness`, `_read_and_verify`, `_trusted_path`, `_load`. Keras model 64/32/1 + preprocessor riêng, validate shape/schema/hash, lazy import TensorFlow, cached model.
- Keras artifact paths cố định: `models/keras_dlk1/diabetes_keras_v1.keras`, `models/keras_dlk1/preprocessor.joblib`; manifest `outputs/keras_dlk1/experiment_manifest.json`. Version diabetes_keras_v1. Manifest vẫn yêu cầu status EXPERIMENT_ONLY_NOT_INTEGRATED do tương thích DL-K1, không có nghĩa runtime chưa tích hợp.
- sklearn: `models/diabetes_mlp_v1.joblib` chứa preprocess + MLP pipeline; manifest `config/model_manifest.json` (có MODEL_MANIFEST_PATH override), status READY; version diabetes_mlp_v1.
- `backend/training/train_dl.py::load_training_data/train_model` tạo baseline. `backend/training/keras_dlk1.py::split_and_preprocess/train_keras_experiment/evaluate_predictions` tạo Keras experiment. Training không nằm trong request workflow.
- `backend/services/neo4j_service.py::Neo4jKnowledgeRepository`: lazy driver; `list_topics`, `evidence_for_topics`, `_read`, `readiness`, `counts`, `close`. Đọc DB bằng driver chính thức, Cypher parameterized. Seed là CLI riêng.
- Runtime TLS: `scripts/Initialize-TlsEnvironment.ps1::{Invoke-WithProjectTlsEnvironment,Invoke-ProjectPython,ConvertTo-ProjectNativeArguments}`; `start_backend.ps1`, `start_evaluation.ps1`, `start_neo4j.ps1` dùng chung CA policy/restoration. `backend/tests/test_tls_bootstrap.py`:16 tests PASS (PowerShell thật, offline, Unicode/spaces/quotes/exit/custom/CA errors/restoration). Không thay Agent/factory/contract.
- LLM runtime activation: `backend/scripts/diagnose_llm_runtime.py::{inspect_factory,compare_local}` tạo production factory/network guard, optional loopback create metadata + Windows netstat listener count, không provider call/public diagnostic endpoint. `backend/app.py::ensure_backend_port_available` chặn sequential duplicate start trước chat factory, không interprocess lock. `backend/tests/test_llm_runtime_activation.py::exercise/RuntimeActivationTests`:11 tests trong regression runner, A–H + SDK/service injection/main entrypoint/occupied reusable port; synthetic credentials, network/DNS blocked trước app import, fresh enabled/disabled subprocesses. Phân biệt error codes ở `LLMService.generate`, `GeminiProvider.generate`, `ExplanationAgent.respond_chat`; metadata labels ở ChatInterface. Kết quả/runtime mismatch cụ thể xem handoff.
- Diagnostic Aura TLS: `backend/scripts/neo4j_tls_diagnostic.py` (isolated verified TLS/app/evaluation workers, read-only, unique artifacts;0 Gemini); `backend/tests/test_neo4j_tls_diagnostic.py` (5 tests PASS ở phiên diagnostic). `backend/scripts/verify_neo4j_tls_bootstrap.py::main/verify_application` kiểm chứng read-only driver/type2 hoặc actual backend launcher/Chat, không LLM; application mode cần Windows process/socket permission và dừng tree do chính nó tạo. Evidence/status hiện tại ở DEVELOPMENT_STATUS; không suy env historical process từ source.

## Luật đang có

Định nghĩa duy nhất ở `backend/rules/rule_engine.py::RULES`, version edu-rule-set-v1:

| ID | Điều kiện code tóm tắt |
|---|---|
| RB001 | 5.7 <= HbA1c_level < 6.5 |
| RB002 | HbA1c_level >= 6.5 |
| RB003 | blood_glucose_level >= 200, ghi rõ thiếu bối cảnh xét nghiệm |
| RB004 | smoking_history == No Info |
| RB005 | prediction == 1 |
| RB006 | prediction == 0 và HbA1c_level >= 6.5 |
| RB007 | score_is_calibrated == false |

Đây là mô tả điều kiện source cho demo, không phải hướng dẫn y khoa. Criterion/source/message/severity đầy đủ xem RULES hoặc API catalog.

## Chọn test và công cụ theo nhiệm vụ

Foundation Giai đoạn 2 đã được nối chat backend Giai đoạn 3; không thêm Agent catalog mới:

| Thành phần | Source/method | Dependencies và test |
|---|---|---|
| State contracts | `backend/conversation/contracts.py`: ConversationState, PatientContext, Message, ConversationError | dataclasses; store/patient/context tests bên dưới |
| In-memory lifecycle | `backend/conversation/store.py`: StoreLimits.from_env; ConversationStore.create/snapshot/execute/reset/cleanup | threading, clock/UUID/token; `backend/tests/test_conversation_store.py` |
| Patient/provenance | `backend/conversation/patient_context.py`: update_features/add_note/switch_subject/missing_features/issue_confirmation/consume_confirmation/set_consent | `core/patient_data.py::normalize_partial_patient_features` mới dùng chung `_normalize_features` với full normalizer; `test_chat_patient_context.py`, regression `test_patient_data_phase3.py` |
| Context builder | `backend/conversation/context_builder.py::ContextBuilder.build` | state/provenance, LLMRequest/input_reservation; `backend/tests/test_chat_context.py` |
| LLM/provider | `backend/services/llm_service.py`: LLMSettings.from_env, TurnBudget.reserve/record, LLMService.new_turn_budget/generate, LLMTransport, GeminiProvider.generate; mới provider_diagnostics/_safe_diagnostics và LLMError.diagnostics | lazy google-genai 1.56.0, jsonschema 4.25.1; `test_llm_service.py` gồm error mapping/diagnostic whitelist, `test_llm_legacy_compatibility.py` |
| Live smoke opt-in | `backend/scripts/gemini_live_smoke.py`: prepare_cases, new_report(round_two), run_smoke(case_names), observed_factory, resume_after_preview_failure, main | Service/adapter/ContextBuilder thật; CLI --round-two --case có cap 2 generation + 2 count, skip Basic, follow-up chỉ sau content review. Legacy mode cap 3 giữ cho lịch sử; `backend/tests/test_gemini_live_smoke.py` mock, không live |

Thành phần Giai đoạn 3 mới:

| Thành phần | Source/method | Test/giới hạn |
|---|---|---|
| Intent/query | `backend/conversation/intent_router.py::plan_turn/resolve_query/update_topic`, ChatPlan/PLAN_SCHEMA | deterministic trước, structured plan fallback, không execute method; `test_chat_backend.py` |
| Extraction/subject | `backend/conversation/extraction.py::extract_patient/subject_reference` | G4.5: giữ factual age trong câu hỏi, typed observations, anonymous subjects/family context; không dùng LLM ghi feature |
| Local guidance | `backend/conversation/guidance.py::local_guidance/questions/observation_text` | Câu hỏi tiếng Việt từ missing fields, synthesis hoặc thông tin mới; không thay clinician hoặc inference |
| Safety/grounding | `backend/conversation/safety.py::precheck/unsafe_answer/contains_pii`; `grounding.py::validated_evidence/validate_segments/filter_segments/sources_for` | G4.5: bounded canonical paraphrase giữ số/phủ định/modality/dấu câu, patient provenance, partial filtering; Agent summary exact; không clinical/semantic entailment proof |
| Quotas | `backend/conversation/limits.py::ChatLimits.take/budget` | app-local rolling limits, shared TurnBudget; không production rate limiter |
| Chat boundary | `backend/api/chat_routes.py::create_chat_blueprint`, create/turn/reset; `backend/app.py::create_app` DI/registration | JSON/capability/lifecycle/action validation, no audit; tests HTTP in-process mock |
| Regression runner | `backend/scripts/check_chat_backend.py::main` | G4.6: 301 tests gồm test_response_quality.py (11 mới); --quality-only vẫn chọn26 quality G4.5; socket blocked/dotenv patched/SQLite tạm |
| Evaluation diagnostics | `backend/conversation/diagnostics.py::evaluation_capture/observe` | ContextVar opt-in, metadata whitelist/text synthetic-only, không log/audit/HTTP diagnostics; test_response_quality.py |
| Final response quality | `grounding.py::filter_segments/relevant_evidence`; `guidance.py::has_action/needs_action/local_guidance`; `ExplanationAgent.respond_chat` | Reason codes, topical selection, numbered-list guard, server completeness; không semantic entailment proof |
| Bounded Chat API live | `backend/scripts/chat_quality_eval.py::run_live/main` | SCENARIOS A+B, actual Flask test_client/Gemini/KG, ledger8+8/no retry/per-turn1; hiện khóa sau1+1/503; không dùng lại khi ledger tồn tại |
| Evaluation vòng2 / preflight | `chat_quality_eval.py::preflight`, ROUND_TWO_SCENARIOS; --round-two/--preflight-only/--preflight-evidence | Chỉ harness: Neo4j read-only + safe nested exception/TLS metadata, SDK static check, artifact riêng, không ghi đè/auto-resume. Vòng2 dừng0+0; 13 tests response/harness cuối PASS, không suy full suite303 PASS |
| Actual Flask browser harness | `chat_quality_eval.py::mock_app`; `frontend/playwright.flask.config.js`; `browser-tests/flask-chat.spec.js` | LLM disabled/fixture KG, actual wire response qua controller/DOM; không frontend JSON fixture, khác live provider test |

`test_chat_backend.py` có 38 mock integration tests, dùng PatientDataAgent/RuleBasedAgent thật, fixtures DL/KG và Mock LLM transport. `test_conversation_quality.py` bổ sung 26 tests G4.5 (A–I, guard/metadata/provenance/trace); runner `--quality-only` chọn nhóm này, run mặc định gồm cả legacy (290 tests ở mốc G4.5). Hai assertion cũ đổi theo yêu cầu mới: screening gọi KG và partial filtering giữ claim tốt. Legacy compatibility vẫn kiểm chứng thiếu SDK/key không phá report. Frontend đã có từ G4; contracts ở ARCHITECTURE, evidence ở DEVELOPMENT_STATUS.

| Vấn đề | Test cần đọc trước | CLI/fixture liên quan |
|---|---|---|
| Schema/normalization | `backend/tests/test_patient_data_phase3.py`, `test_patient_data_api_phase3.py`, `test_contracts.py` | `backend/scripts/patient_data_cli.py`, `data/samples/patient_input_*.json` |
| DL/backend selection | `backend/tests/test_dl_phase1.py`, `test_keras_dlk1.py`, `test_keras_dlk2.py` | `backend/scripts/dl_k2_check.py`, `backend/training/keras_smoke_dlk1.py` |
| Rules | `backend/tests/test_rule_based_phase4.py`, `test_rule_based_api_phase4.py` | `backend/scripts/rules_cli.py`, `data/samples/rule_input_*.json` |
| KG | `backend/tests/test_kg_phase2.py`, `test_kg_p0_expanded.py`, `test_kg_p1_expanded.py`, `test_kg_retrieval_v2.py`, `test_kg_nutrition_patch.py` | `backend/scripts/build_kg_seed.py`, `neo4j_cli.py`, `faq_knowledge_p0.py`, `evaluate_kg_p1.py`, `evaluate_kg_retrieval_v2.py` |
| Coordinator | `backend/tests/test_coordinator_phase5.py`, `test_coordinator_api_phase5.py`, `test_full_coordinator_phase8.py` | `backend/scripts/workflow_cli.py`, workflow samples |
| Explanation | `backend/tests/test_explanation_phase6.py`, `test_explanation_api_phase6.py`, `test_report_workflow_phase6.py` | `backend/scripts/report_cli.py`, report samples |
| Monitoring/Evaluation | `backend/tests/test_monitoring_phase8.py`, `test_monitoring_api_phase8.py`, `test_evaluation_phase8.py` | `backend/scripts/audit_cli.py`, `evaluate_phase8.py`; `backend/evaluation/evaluator.py::load_cases/evaluate_cases` |
| HTTP/Unicode | `backend/tests/test_api.py`, `test_unicode_api.py` | `backend/app.py`, `backend/api/routes.py` |
| Frontend | `frontend/tests/{api,patient,report,knowledge_mode,chat}.test.mjs`; `frontend/browser-tests/chat.spec.js` | `frontend/src/lib/`; `frontend/playwright.config.js` (Edge + mock HTTP); legacy `frontend/scripts/api-smoke.mjs` gọi API thật |

API wiring ở `backend/api/routes.py`; thay contract phải đọc cả caller `frontend/src/lib/api.js`, extraction helpers và component dùng dữ liệu. Danh sách test không đồng nghĩa tất cả đã chạy PASS; xem DEVELOPMENT_STATUS.

## Frontend chat — Giai đoạn 4

| Thành phần | Source / caller | Contract và test liên quan |
|---|---|---|
| Mode integration | `frontend/src/App.jsx` | Chat mặc định, giữ state report, không chuyển dữ liệu; browser regression report API cũ |
| Chat controller/API | `frontend/src/lib/chat.js`: chatApi, createChatController, validChatReply, chatError, safeChatUrl, shouldSend, nearBottom | Ba chat endpoints, capability header, immutable receipt/revision/reset/consent; `tests/chat.test.mjs` |
| Shared HTTP | `frontend/src/lib/api.js::requestJson` | Thêm custom headers; semantics report/knowledge giữ nguyên; api/knowledge_mode tests |
| UI và metadata | `frontend/src/components/ChatInterface.jsx`: ChatInterface, ChatResponse, SafeMarkdown, PatientPanel, AgentResults, AgentTrace | G4.5: trace spans/CSS riêng và final method/filtered warning, 1 Explanation trace browser regression; `browser-tests/chat.spec.js` |
| Layout / tooling | `frontend/src/chat.css`; `frontend/playwright.config.js`; package + lock | React Markdown/GFM; Edge headless mock API; không đổi framework hoặc version dependency cũ |
| Confirmation deadline | `backend/conversation/patient_context.py::issue_confirmation` | Thêm expires_at_utc, giữ monotonic authority; `test_chat_patient_context.py::test_confirmation_has_stable_utc_deadline_for_browser`, backend runner |

Enum hiển thị thuộc UI; provenance/agent_results và điều phối vẫn do backend tạo. Các component con cùng module giúp giữ phạm vi thay đổi nhỏ. Bằng chứng chạy thực tế xem DEVELOPMENT_STATUS.
