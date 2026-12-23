# Bản đồ Agent và source

Đối chiếu 23/12/2026. Contract field chi tiết ở [ARCHITECTURE](ARCHITECTURE.md); bảng này hướng dẫn chọn source cần đọc. Mọi Agent dùng `run()` trả `AgentMessage`, Coordinator có các entrypoint riêng.

| Agent / class | Nhiệm vụ; input → output | Method/source chính | Dependencies |
|---|---|---|---|
| Patient Data / PatientDataAgent | features thô → features canonical, change log hoặc issues; không inference/DB | `backend/agents/patient_data_agent.py::run`; `backend/core/patient_data.py::normalize_patient_features` | `core/features.py::validate_features`, FEATURE_NAMES/NUMERIC_BOUNDS |
| DL Prediction / DLPredictionAgent | features strict → nhãn dataset và score chưa hiệu chuẩn; lỗi model rõ ràng | `backend/agents/dl_prediction_agent.py::run`; `backend/services/dl_service.py::DLPredictionService.predict/readiness/_read_and_verify/_get_pipeline` | pandas/joblib, schema, manifest/artifact; dispatch Keras khi được chọn |
| Rule-Based / RuleBasedAgent | features canonical + DL payload → flags/evaluations/evidence, không thay nhãn DL | `backend/agents/rule_based_agent.py::run`; `backend/rules/rule_engine.py::evaluate_rules`, `_validated_prediction`, `rule_catalog`, RuleSpec/RULES | Strict features/prediction validation; 7 luật nội bộ, nguồn NIDDK hoặc schema project |
| KG/RAG / KGRAGAgent | question 3–500 ký tự searchable → answer extractive/no_evidence + sources | `backend/agents/kg_rag_agent.py::run`; `backend/services/knowledge_service.py::KnowledgeRetrievalService.query` | Neo4jKnowledgeRepository; validate_question, normalize, score_topic, _topic_matches, _select_topic_ids, _rank_facts, _safe_evidence |
| Coordinator / CoordinatorAgent | features + optional question → kết quả theo Agent/trace/problems; thêm report/monitoring theo entrypoint | `backend/coordinator/coordinator_agent.py::run`, `run_with_explanation`, `run_full_with_monitoring`, `_invoke`, `_summary`, `_skipped` | Inject Patient/DL/Rules/KG/Explanation; Monitoring truyền vào method full; uuid/perf_counter |
| Explanation / ExplanationAgent | Coordinator result cùng request_id, upstream hoàn tất → report 4 phần có citations | `backend/agents/explanation_agent.py::run`; `backend/explanation/report_builder.py::build_report`, `_validate_workflow` | DL/Rules payload và KG evidence nhất quán; deterministic template, không LLM/network/disk |
| Monitoring / MonitoringAgent | Coordinator message cùng request_id + route_kind → audit write status | `backend/agents/monitoring_agent.py::run/readiness`; `backend/monitoring/audit_repository.py::AuditRepository.record/_connect/summary/recent/purge_older_than` | SQLite, whitelist metadata, UTC clock; readiness có thể tạo DB |
| RL | Catalog tùy chọn, chưa có class/runtime | `backend/core/registry.py::AGENT_CATALOG` | Chưa có |

## Inference và model lifecycle

- `backend/services/keras_dl_service.py::KerasDLPredictionService`: `predict`, `readiness`, `_read_and_verify`, `_trusted_path`, `_load`. Keras model 64/32/1 + preprocessor riêng, validate shape/schema/hash, lazy import TensorFlow, cached model.
- Keras artifact paths cố định: `models/keras_dlk1/diabetes_keras_v1.keras`, `models/keras_dlk1/preprocessor.joblib`; manifest `outputs/keras_dlk1/experiment_manifest.json`. Version diabetes_keras_v1. Manifest vẫn yêu cầu status EXPERIMENT_ONLY_NOT_INTEGRATED do tương thích DL-K1, không có nghĩa runtime chưa tích hợp.
- sklearn: `models/diabetes_mlp_v1.joblib` chứa preprocess + MLP pipeline; manifest `config/model_manifest.json` (có MODEL_MANIFEST_PATH override), status READY; version diabetes_mlp_v1.
- `backend/training/train_dl.py::load_training_data/train_model` tạo baseline. `backend/training/keras_dlk1.py::split_and_preprocess/train_keras_experiment/evaluate_predictions` tạo Keras experiment. Training không nằm trong request workflow.
- `backend/services/neo4j_service.py::Neo4jKnowledgeRepository`: lazy driver; `list_topics`, `evidence_for_topics`, `_read`, `readiness`, `counts`, `close`. Đọc DB bằng driver chính thức, Cypher parameterized. Seed là CLI riêng.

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
| Frontend | `frontend/tests/api.test.mjs`, `patient.test.mjs`, `report.test.mjs`, `knowledge_mode.test.mjs` | `frontend/src/lib/`, `frontend/scripts/api-smoke.mjs` |

API wiring ở `backend/api/routes.py`; thay contract phải đọc cả caller `frontend/src/lib/api.js`, extraction helpers và component dùng dữ liệu. Danh sách test không đồng nghĩa tất cả đã chạy PASS; xem DEVELOPMENT_STATUS.
