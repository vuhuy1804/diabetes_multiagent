# Trạng thái phát triển

## Current Task / Session Handoff

| Trường | Giá trị |
|---|---|
| Last updated | 23/12/2026 — phiên tinh chỉnh Project Context |
| Baseline commit | Chưa xác minh; phiên này chỉ đọc/chỉnh Markdown, không tra Git commit. Không dùng ngày rà soát thay cho commit hash. |
| Current objective | Tinh chỉnh context để tiết kiệm token, bổ sung handoff, phân loại quyết định và ghi định hướng hội thoại/LLM do người dùng cung cấp; không triển khai feature. |
| Status | Hoàn tất tinh chỉnh tài liệu; không có nhiệm vụ sửa code đang thực hiện được xác nhận. |
| Completed steps | Rà soát 4 Markdown liên quan; rút gọn quy trình AGENTS; thêm handoff; phân loại baseline/đề xuất; làm rõ định hướng; kiểm tra cấu trúc và liên kết Markdown trong phạm vi sửa. |
| Remaining steps | Không còn bước triển khai trong nhiệm vụ tài liệu này. Các xác minh runtime và đề xuất bên dưới chưa thực hiện, không tự chuyển thành nhiệm vụ tiếp theo. |
| Relevant source files | Không cần đọc source trong phiên này. Nếu được giao thiết kế LLM/hội thoại, các điểm vào theo context hiện có: backend/agents/explanation_agent.py, backend/explanation/report_builder.py, backend/coordinator/coordinator_agent.py, backend/api/routes.py, frontend/src/App.jsx, frontend/src/lib/api.js; chọn phần cần đọc qua AGENT_MAP. |
| Modified files | AGENTS.md; docs/DEVELOPMENT_STATUS.md; docs/DECISIONS.md; docs/ROADMAP.md. |
| Tests executed and results | Không chạy test ứng dụng trong phiên tinh chỉnh; chỉ kiểm tra Markdown. Bằng chứng test từ phiên tạo context giữ riêng bên dưới, không phải kết quả chạy mới. |
| Blockers | Không có blocker cho nhiệm vụ tài liệu. Baseline commit và các điểm runtime/PDF bên dưới còn chưa xác minh. |
| Next action | Chờ nhiệm vụ tiếp theo của người dùng; nếu được yêu cầu phát triển LLM/hội thoại, phân tích và trình bày phương án trước khi triển khai thay đổi kiến trúc lớn. |

Handoff mô tả phiên gần nhất, không thay thế trạng thái triển khai/bằng chứng lịch sử bên dưới. Chỉ ghi dữ kiện có căn cứ và giữ rõ phần chưa xác minh.

Mốc rà soát **23/12/2026**, dựa trên source và kiểm tra giới hạn trong phiên tạo context. “Có code” khác “đã kiểm thử PASS” và khác “người dùng nghiệm thu”.

## Phần đã triển khai trong source

| Hạng mục | Trạng thái xác minh qua source |
|---|---|
| Patient Data | Validate/normalize đủ 8 features, issues theo field; có unit/API tests |
| DL | sklearn baseline + Keras training/inference, chọn backend, manifest/hash/schema checks; không fallback tự động; có tests |
| Rules | 7 luật RB001–RB007, catalog, flags/evidence; có boundary/contract/API tests |
| KG | Neo4j repository thật, curated seed, aliases/priority, lexical Fact ranking v2, HTTPS evidence/no_evidence; có fixture/unit tests |
| Coordinator | 4 bước legacy, 5 bước report, 6 bước full flow; error/skipped/partial và provenance; có tests |
| Explanation | Report template 4 phần, citations và kiểm tra tính nhất quán; có tests |
| Monitoring | SQLite metadata, readiness, summary/recent/purge CLI; audit report/assess; có tests |
| Frontend | Knowledge mode và report mode, validation, sources/trace/copy report/health; helper tests và API smoke script |
| Evaluation | Model metrics, FAQ fixtures, workflow contract evaluator; không phải kiểm định lâm sàng |
| RL | Chưa triển khai; catalog trả not_implemented |

Không suy ra model/Neo4j đang ready từ sự tồn tại của code. Chi tiết class và test: [AGENT_MAP](AGENT_MAP.md).

## Kiểm tra thực sự thực hiện trong phiên tạo context ban đầu

Không đọc `.env`, raw CSV, model binary hay audit DB; không cài dependencies, train/seed/purge DB hoặc chạy server. Không chạy toàn bộ backend suite do Python hiện tại thiếu dependency và một số test có thể mở/tạo DB hoặc train artifact tạm.

| Kiểm tra | Kết quả quan sát | Giới hạn |
|---|---|---|
| `node --test frontend/tests/*.test.mjs` | Không chạy được test workers: spawn EPERM | Môi trường chặn child process; không chứng minh lỗi ứng dụng |
| `node --test --test-isolation=none frontend/tests/*.test.mjs` | **46/46 PASS**, exit 0 | Helper/contract tests trong một tiến trình; không phải browser E2E hoặc API thật |
| `python -B backend/scripts/build_kg_seed.py --check` | **PASS**, exit 0; 35 Topic, 137 Fact, 29 Source, 34 relations | Xác nhận JSON/Cypher đồng bộ, không xác nhận Neo4j live |
| `python -B backend/scripts/evaluate_kg_retrieval_v2.py --offline` | Bị chặn trước evaluation: ModuleNotFoundError: dotenv | Python được gọi trong phiên thiếu python-dotenv; chưa kết luận môi trường ứng dụng riêng thiếu dependency |

Chưa chạy backend unittest, Keras/sklearn inference thật, live KG, API smoke, frontend build hoặc kiểm thử thủ công browser. Không có bằng chứng PASS mới cho các phần này.

## Kết quả lưu sẵn, không phải lần chạy mới

`docs/reports/keras_metrics_dl_k1.json` ghi accuracy 0.96979, recall_positive 0.68632, F1 0.80028, confusion matrix [[17485,49],[532,1164]]. Baseline tại `docs/reports/sklearn_metrics_baseline.json` ghi accuracy 0.97088, recall_positive 0.68101, F1 0.80488, matrix [[17515,19],[541,1155]]. Cả hai ghi test_rows=19230. Đây là số liệu artifact báo cáo, chưa đối chiếu dataset/model đang có tại máy hay tái huấn luyện; không thể kết luận Keras vượt baseline chỉ vì dùng framework khác.

Checklist `docs/DL_K3_NGHIEM_THU.md` còn các ô chưa đánh dấu; không dùng làm bằng chứng đã nghiệm thu. Ghi nhận PASS phase cũ chỉ là lịch sử, xem ROADMAP.

## Sai lệch và lỗi đã xác nhận bằng đọc code

1. **Tài liệu/comment cũ:** docstring đầu `backend/coordinator/coordinator_agent.py` vẫn nói chưa có Explanation/Monitoring, nhưng class đã có cả hai method tích hợp. `backend/agents/__init__.py` và `models/README.md` còn mô tả phase đầu. Một số tên test nói “still_501” nhưng assertion hiện kiểm tra 400. Không dùng tên hoặc comment đó xác định trạng thái runtime. Phiên này chỉ cập nhật bộ context, không sửa source.
2. **Thông điệp lỗi UI knowledge:** `frontend/src/App.jsx` render `<RequestError error={requestError}/>` thiếu prop mode, trong khi component dùng mode để chọn tiêu đề knowledge/report. Theo code, lỗi knowledge sẽ chọn tiêu đề report; chưa tái hiện trên browser.

## Hạn chế kỹ thuật / khoảng trống kiểm chứng

- UI và API smoke đang dùng legacy report route: 5 bước, audit failure không đổi status/HTTP. Full assess có 6 bước và audit failure trả 503. Đây là khác biệt có chủ đích trong code, chưa quyết định có cần đổi UI.
- `backend/scripts/evaluate_phase8.py` gọi run_with_explanation, chưa đánh giá Monitoring hoặc chính sách audit lỗi của full assess. Smoke frontend kiểm tra 6 integration upstream và report 5 bước, chưa assert audit_recorded.
- Monitoring truyền toàn workflow in-memory tới repository; repository mới whitelist metadata. Response vẫn có features/question/report. Không được coi toàn response là dữ liệu có thể lưu audit.
- SQLite ghi trạng thái upstream trước bước Monitoring, không ghi lỗi của chính thao tác ghi DB vào DB đó. Tổng duration chỉ gồm upstream, không phải end-to-end latency; retention chỉ chạy thủ công qua CLI.
- Health luôn HTTP 200 khi handler hoàn tất; readiness model kiểm tra manifest/hash (Keras thêm TF availability), chưa deserialize/inference thật. Monitoring readiness có thể tạo SQLite/schema. Neo4j readiness chỉ kiểm tra connectivity/counts, chưa chứng minh version/content khớp curated seed.
- Service KG có lexical heuristics/query expansion và giới hạn pool Fact; chưa semantic retrieval. OfflineRepo dùng global limit khác repository live dùng per-topic limit, nên offline/live có thể khác với pool lớn. Giới hạn service max_facts=8 và report tối đa 6 hiện không ảnh hưởng route default 4, nhưng phải thống nhất nếu mở rộng.
- DL score chưa calibrated; dataset classification nhị phân, thiếu context xét nghiệm. sklearn preprocess fit cả outer train trước internal validation, khác Keras fit-only preprocessing. Số liệu lưu sẵn có recall lớp 1 thấp hơn accuracy tổng thể; chưa external/subgroup validation.
- Không có auth/authorization, rate limiting, patient persistence hoặc deployment production được triển khai trong Flask routes đã đọc. Chưa đánh giá tải đồng thời, bảo mật toàn hệ thống hay yêu cầu vận hành ngoài demo.

## Công việc đang thực hiện và thông tin cần xác minh

Trong phiên tạo context ban đầu, nhiệm vụ chỉ là tạo tài liệu và working tree được ghi nhận sạch lúc bắt đầu. Phiên tinh chỉnh hiện tại chỉ cập nhật Markdown; người dùng đã cung cấp định hướng LLM/hội thoại ở ROADMAP, chưa yêu cầu triển khai feature hoặc chấp thuận phương án kiến trúc cụ thể.

Cần xác minh trong phiên phù hợp:

- Interpreter/venv sử dụng thật, dependencies đã cài, backend model được chọn trong cấu hình riêng.
- Artifacts/manifest đáng tin cậy có hiện diện và inference được cả hai backend hay không.
- Neo4j live đã seed đúng version/count/content; credentials/quyền truy cập chỉ kiểm tra tại máy, không ghi vào docs.
- Full backend suite, build/browser/API smoke, assess audit success/failure và tình trạng nghiệm thu hiện tại.
- PDF yêu cầu chính thức được docs cũ dẫn, nội dung/phạm vi bắt buộc, giấy phép dataset và quy trình phase còn áp dụng hay không. Phiên này không mở PDF hoặc xác thực các URL nguồn y khoa.
- Có cần chuyển UI sang assess, audit knowledge-only, hoặc triển khai ngoài môi trường demo không.

