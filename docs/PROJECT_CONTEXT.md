# Project Context — diabetes-multiagent

Mốc đối chiếu source: **23/12/2026**. Context dành cho phiên Codex sau; không thay source và không xác nhận hệ thống đang chạy trên máy người dùng.

## Mục tiêu và phạm vi

Bài tập lớn môn **Phát triển các hệ thống thông minh**, xây dựng hệ đa Agent hybrid hỗ trợ tìm hiểu bệnh tiểu đường. Giao diện mang tên GlycoMAS. Phạm vi là demo học thuật, không chẩn đoán, kê đơn hoặc quyết định điều trị.

Các tình huống sử dụng hiện có:

1. Hỏi kiến thức: gửi question tiếng Việt, không cần đặc trưng bệnh nhân; trả Fact có nguồn từ Neo4j hoặc thông báo không có bằng chứng.
2. Phân tích dữ liệu mẫu: gửi 8 features và question tùy chọn; nhận nhãn dataset, score kỹ thuật, cờ luật, evidence và báo cáo giải thích.
3. **React Chat + cải tiến Giai đoạn 4.5–4.6**: typed patient context/objective, selective KG/partial grounding, final completeness/context fallback, nguồn thực dùng/trace/degraded/retry/reset. Evaluation diagnostics chỉ opt-in nội bộ, không trong UI thường. Chat mặc định; report độc lập/API cũ.

Chưa có quản lý hồ sơ bệnh án, dữ liệu thời gian liên tục, phân biệt type 1/type 2 hoặc xác suất bệnh đã hiệu chuẩn. RL chỉ có trong catalog tùy chọn.

Ngày 23/12/2026, tiếp tục G4.6: evaluation vòng2 được cấp ngân sách mới8+8 nhưng preflight Neo4j dừng ở TLS SSLCertVerificationError/code19; **0 generation/0 count**, A1–A5/B1–B3 NOT RUN. TCP PASS không chứng minh database/auth/readiness; chưa xác định TLS failure chỉ ở Codex hoặc do server/CA/proxy. Vòng1 trước đó1+1/503 vẫn giữ nguyên evidence. `.env` và hai artifact vòng1 được hash xác nhận không đổi; không sửa logic chat hoặc G4.7/G5. Chi tiết: [DEVELOPMENT_STATUS](DEVELOPMENT_STATUS.md).

## Công nghệ và cấu trúc

| Khu vực | Công nghệ / trách nhiệm | Điểm vào |
|---|---|---|
| Backend/API | Python, Flask 3.x, python-dotenv; REST JSON | `backend/app.py`, `backend/api/routes.py` |
| Agent | Python object, dataclass contract, Coordinator đồng bộ | `backend/agents/`, `backend/coordinator/`, `backend/core/` |
| Inference | sklearn MLP hoặc TensorFlow 2.21.0/Keras; pandas/numpy/joblib | `backend/services/dl_service.py`, `keras_dl_service.py` |
| Tri thức | Neo4j driver, lexical retrieval có provenance | `backend/services/knowledge_service.py`, `neo4j_service.py` |
| Rules/Report | Rule engine và deterministic template | `backend/rules/`, `backend/explanation/` |
| Audit | SQLite chuẩn Python, chỉ metadata | `backend/monitoring/` |
| Chat/LLM | In-memory state/context, selective Coordinator/Explanation chat, google-genai 1.56.0 + jsonschema 4.25.1 | `backend/conversation/`, `backend/services/llm_service.py`, `backend/api/chat_routes.py` |
| Training/Evaluation | sklearn/Keras/matplotlib; model/workflow/KG evaluation riêng | `backend/training/`, `backend/evaluation/`, `backend/scripts/` |
| Frontend | React 19, Vite 7, JavaScript/CSS, Node >=20.19 | `frontend/src/App.jsx`, `lib/`, `components/` |
| Test | unittest/unittest.mock; Node built-in runner; Playwright/Edge headless mock HTTP | `backend/tests/`, `frontend/tests/`, `frontend/browser-tests/` |
| Data/config | Schema dataset, manifest mẫu | `data/raw/README.md`, `config/model_manifest.example.json` |
| Knowledge/fixtures | JSON curated, Cypher sinh tự động, dữ liệu mẫu giả lập | `data/knowledge/`, `data/samples/` |
| Artifacts | Binary model/preprocessor; audit và output sinh khi chạy | `models/`, `outputs/` |
| Docs | Context, hướng dẫn phase, metrics lưu sẵn | `docs/`, `docs/reports/` |

Phiên bản dependency xem `requirements.txt`, `frontend/package.json` và lockfile. README hướng dẫn Windows 11/Python 3.13.3 CPU; đây chưa phải runtime đã kiểm chứng trong phiên này. Neo4j lưu tri thức, SQLite lưu audit; chưa có patient database.

## Điều hướng tài liệu

- [ARCHITECTURE.md](ARCHITECTURE.md): workflow/API/contracts/storage/frontend/config.
- [AGENT_MAP.md](AGENT_MAP.md): Agent, class/method/dependencies và test theo vấn đề.
- [DEVELOPMENT_STATUS.md](DEVELOPMENT_STATUS.md): phần đã có code, kết quả check, hạn chế và điều chưa xác minh.
- [ROADMAP.md](ROADMAP.md): ưu tiên đề xuất và yêu cầu đã xác nhận.
- [DECISIONS.md](DECISIONS.md): quyết định có căn cứ và câu hỏi mở.

Chỉ đọc chuyên sâu khi cần: `docs/DL_K2_TICH_HOP_TENSORFLOW_KERAS.md`, `docs/DL_K3_DANH_GIA_DEEP_LEARNING.md`, `docs/HUONG_DAN_NANG_CAP_KG_RAG_AGENT_V2.md`, `docs/HUONG_DAN_CAP_NHAT_HOI_DAP_KIEN_THUC.md`. Hướng dẫn phase cũ không đại diện trạng thái source hiện tại.

## Khởi chạy

Lệnh tham khảo cho phiên được giao chạy/cài đặt, từ root với Python environment đã chọn; không thực hiện cài đặt/train/seed trong phiên tạo context này:

```powershell
python -m pip install -r requirements.txt
# Chỉ khi chưa có .env; không ghi đè cấu hình đang dùng:
Copy-Item .env.example .env
python backend/app.py
```

Cấu hình Neo4j và model trong `.env` tại máy, không ghi giá trị vào context. Terminal thứ hai:

```powershell
cd frontend
npm ci
npm run dev
```

UI mặc định `http://127.0.0.1:5173`; Flask `http://127.0.0.1:5000`. Máy clone mới cần dataset/artifacts đáng tin cậy. Chỉ khi cần khôi phục theo README, chạy `python backend/training/train_dl.py` rồi `python backend/training/keras_dlk1.py`. Các lệnh ghi model/metrics; sklearn có thể thay artifacts cũ, Keras mặc định từ chối khi outputs đã tồn tại. Không tự thêm `--overwrite`.

Kiểm tra UI: mở Hội thoại đa Agent, gửi gợi ý/câu hỏi, xem nguồn/trace/degraded theo dependency thật; chỉ dữ liệu giả lập. Consent mặc định tắt, bật checkbox không tự bật backend config hoặc chứng minh Gemini online. Người dùng đã tự bật LLM khi manual testing trước G4.5; agent không đọc/sửa runtime config hoặc gọi API thật trong phiên sửa. Để kiểm tra offline, dùng runner/browser mocks dưới đây. Nếu kiểm tra UI với cấu hình LLM đang bật và consent, backend có thể gọi Gemini; việc agent tự chạy live cần quyền riêng, không dùng lệnh mở UI như một live evaluation ngầm.

Mốc G4.5 cần kiểm tra lại: age trong câu hỏi, triệu chứng và test history không tạo giá trị xét nghiệm, action follow-up không bị rewrite về HbA1c; xem trường hợp A–I trong test_conversation_quality.py và manual evidence trong DEVELOPMENT_STATUS. Các state assertions/mock outputs không thay manual review câu trả lời thật.

G4.6: `test_response_quality.py` kiểm tra reason codes/final completeness/fallback/source use; diagnostics không trả qua Chat API. UI nói rõ KG trả facts và số nguồn thực dùng, kể cả không dùng nguồn nào. Trace đã PASS ở actual Flask/JSON/controller/DOM, nhưng marker-only của phiên manual chưa tái hiện. Không tự chạy lại live sau BLOCKED; ledger tồn tại khóa harness, cap còn lại không là quyền retry. Live facts/usage hiện UNKNOWN/không có, không suy Neo4j thiếu dữ liệu từ unavailable.

Evaluation vòng2 chỉ sửa harness: `--round-two` lưu ledger mới, Neo4j connectivity/read-only/KnowledgeService/KGRAGAgent phải qua trước generation; `--preflight-only` không gọi Gemini. Local check từ root: `.\.venv\Scripts\python.exe backend/scripts/chat_quality_eval.py --preflight-only --round-two --preflight-evidence outputs/phase46_preflight_local.json` (file mới, không ghi đè). Không tắt TLS verification hoặc sửa logic chat để che lỗi môi trường. SDK/key/model chỉ static-checked, Gemini auth/availability/Free Tier chưa xác minh. Ledger round2 đã BLOCKED, không tự resume; xem handoff để đối chiếu lỗi local.

Seed parity: `python backend/scripts/build_kg_seed.py --check` không ghi DB. `python backend/scripts/neo4j_cli.py seed` ghi Neo4j; chỉ chạy khi có nhiệm vụ/quyền cập nhật graph. `neo4j_cli.py check` kiểm tra live graph. Cypher đồng bộ không chứng minh DB đã seed.

## Kiểm thử và đánh giá

Foundation Giai đoạn 2: dependency đã cài/kiểm tra trong `.venv` project Python 3.13.3. Nếu môi trường project chưa có SDK/validator, chỉ cài vào đúng môi trường đó:

```powershell
.venv/Scripts/python.exe -m pip install google-genai==1.56.0 jsonschema==4.25.1
.venv/Scripts/python.exe -m pip check
.venv/Scripts/python.exe -B -m unittest discover -s backend/tests -p "test_conversation_store.py" -v
.venv/Scripts/python.exe -B -m unittest discover -s backend/tests -p "test_chat_*.py" -v
.venv/Scripts/python.exe -B -m unittest discover -s backend/tests -p "test_llm_*.py" -v
```

Các tests foundation dùng mock, không `.env`/cloud/Neo4j thật. Gemini SDK lazy; legacy không cần LLM config. App nạp dotenv trước wiring; LLMSettings.from_env chỉ đọc environment. Key giữ trong .env tại máy, không gửi vào chat. LLM_ENABLED=false mặc định vẫn chạy Chat API bằng deterministic/degraded; chỉ cloud khi backend bật và session có consent + synthetic_data_only. Phiên Giai đoạn 3 không đổi .env/flag. Mẫu config có process reservation budget; không tự bật billing.

Chỉ dữ liệu giả lập được phép gửi Gemini Free Tier và cần consent bind provider/model/synthetic_only. Model ưu tiên hiện tại theo người dùng và `.env.example` là `gemini-3.5-flash-lite`; set LLM_MODEL tường minh vì default của LLMSettings khi thiếu biến vẫn là 2.5. Không tự fallback model/provider. API key/response thành công không chứng minh Free Tier, không tự bật billing/tools/Search. Token reservation/count/usage và giới hạn một process/restart xem [ARCHITECTURE](ARCHITECTURE.md).

Live smoke sau Giai đoạn 2 có CLI opt-in, chỉ gọi qua LLMService/GeminiProvider, không SDK standalone:

```powershell
# CHỈ chạy sau khi có quyền live mới; phiên 23/12/2026 đã dừng do provider lỗi.
.venv/Scripts/python.exe -B backend/scripts/gemini_live_smoke.py --live --model gemini-3.5-flash-lite
.venv/Scripts/python.exe -B -m unittest discover -s backend/tests -p "test_gemini_live_smoke.py" -v
```

Không có `--live` thì script không đọc key/gọi network. Script nạp `.env` nhưng chỉ bật LLM trong object cấu hình, không đổi LLM_ENABLED/environment/file. Tối đa 3 generation, dừng ngay sau lỗi, không retry; ledger metadata được ghi trước dispatch. Evidence mặc định `outputs/gemini_live_smoke_20261223.json`; file đã tồn tại thì chặn chạy lại. `--evidence` chỉ dành cho phiên được cấp quyền mới, không dùng để vượt cap phiên cũ. Cờ resume hẹp chỉ xử lý lỗi preview đã có schema-valid response, không cho tiếp tục sau provider/quota/timeout/auth error. Không log key/prompt/full payload; preview tùy chọn chỉ answer giả lập, encoding ASCII-safe. Không mặc định persist answer.

Kết quả live **lần 1** ngày 23/12/2026: Basic generation/schema PASS; test tiếng Việt/HbA1c nhận provider_unavailable, follow-up chưa gọi. Đã dispatch 2 generation + 2 count, không retry; không suy HTTP status cho lỗi opaque này. Evidence cũ giữ nguyên.

Live **lần 2** cùng ngày được cấp riêng 2 generation + 2 count, không Basic; model/SDK/timeout/no-retry giữ nguyên. Harness thêm chế độ từng case để review tiếng Việt/HbA1c trước khi cho follow-up. Các lệnh đã dùng dưới đây chỉ để tái hiện quy trình khi có quyền phù hợp, **không chạy lại phiên đã dùng hết cap**:

```powershell
.venv/Scripts/python.exe -B backend/scripts/gemini_live_smoke.py --live --round-two --case structured_vietnamese --model gemini-3.5-flash-lite --preview-synthetic-answer
# Sau schema PASS và review nội dung PASS được ghi trong ledger mới:
.venv/Scripts/python.exe -B backend/scripts/gemini_live_smoke.py --live --round-two --case context_follow_up --model gemini-3.5-flash-lite --preview-synthetic-answer
```

Evidence mới `outputs/gemini_live_smoke_20261223_round2.json`: Structured Outputs/tiếng Việt **PASS**, follow-up **BLOCKED HTTP 503 UNAVAILABLE**, tổng 2 attempts/1 generation thành công/2 count. **NOT READY FOR PHASE 3** vì thiếu follow-up PASS; chỉ case đó cần kiểm thử tiếp sau quyền mới, không tự retry hoặc đổi config. Không tự sửa/xóa ledger để phát lại các request cũ. Cờ round-two không dùng đường resume-preview legacy; Basic không chạy lại. Khi thiếu `content_review.status=PASS` của case 2, harness chặn case 3 trước network; review là đánh giá thật, không phải bật flag để bỏ qua kiểm tra.

LLMError public code/string giữ nguyên; diagnostic nội bộ whitelist giúp phân biệt HTTP/SDK/network/quota, không body/header/key/history hoặc suy HTTP từ text. 503 lần 2 có bằng chứng thực, không chứng minh root cause lỗi lần 1. Mốc live 2 có **157 PASS** và chưa Chat API; trạng thái Giai đoạn 3 mới ở section tiếp theo. Không kết luận Free Tier từ response thành công.

### Backend chat và kiểm thử hiện tại — Giai đoạn 3

Đoạn kết quả 157 tests bên trên là mốc **lần live 2**. Mốc Giai đoạn 3 tiếp theo: backend chat triển khai, **263 automated tests PASS**, live follow-up bổ sung PASS (1 generation/1 count, 253 input/75 output/328 total); đủ ba smoke cases và không còn live follow-up BLOCKED. Mốc hiện tại Giai đoạn 4 đã có React chat và checks bổ sung, xem DEVELOPMENT_STATUS; full live integration vẫn chưa thực hiện. Không nâng SDK hoặc gọi Gemini thêm trong automated tests.

```powershell
.venv/Scripts/python.exe -B backend/scripts/check_chat_backend.py
```

Runner chặn socket, mock dotenv/readiness, chỉ SQLite giả lập tại `outputs/chat_test_tmp`, không DB audit thật/train/seed. Nếu sandbox Windows chặn temp (WinError 5), chạy trong terminal có quyền phù hợp; không sửa audit policy để qua test. Lệnh start backend vẫn `python backend/app.py`, không đổi frontend.

Ví dụ gọi chat local, không cloud/KG/DL vì greeting và consent=false:

```powershell
$chatSession = (Invoke-RestMethod -Method Post -Uri http://127.0.0.1:5000/api/chat/conversations -ContentType 'application/json' -Body '{"external_llm_consent":false,"synthetic_data_only":true}').payload
$chatHeaders = @{'X-Conversation-Token'=$chatSession.conversation_token}
$chatBody = @{conversation_id=$chatSession.conversation_id;client_message_id=[guid]::NewGuid().ToString();expected_revision=0;message='Xin chào'} | ConvertTo-Json
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:5000/api/chat -ContentType 'application/json; charset=utf-8' -Headers $chatHeaders -Body ([Text.Encoding]::UTF8.GetBytes($chatBody))
```

Response AgentMessage coordinator/chat-v1, payload có answer/intent/revision/source/trace/grounding/availability/patient_summary/confirmation. Gửi turn sau dùng revision mới; transport retry giữ nguyên ID/body/revision cũ để nhận cached response. Reset: POST `/api/chat/reset` với ID/expected_revision và cùng capability. Không lưu capability vào URL/log hoặc browser storage lâu dài.

Chỉ dùng dữ liệu giả lập. Create phải cả external_llm_consent=true và synthetic_data_only=true mới bind consent; set/revoke bằng action type=set_external_llm_consent. Không có bảo đảm tự phát hiện mọi PII hoặc dữ liệu thật. DL chỉ sau đủ fields hợp lệ, yêu cầu phân tích và action confirm_assessment với token đang còn hạn/đúng patient revision. Form nhắn mẫu đủ fields: `gender=Male; age=50; hypertension=0; heart_disease=0; smoking_history=never; bmi=25; HbA1c_level=5.5 %; blood_glucose_level=100 mg/dL`. Không xác định gender/tiền sử bằng suy luận.

Grounded generation hiện bảo thủ: giữ nguyên excerpt/server result summary; text không chứng minh hỗ trợ thì fallback có warning. Không coi JSON/citation checker là triage hoặc kiểm định lâm sàng. Contract/API/errors/quotas và các hạn chế vận hành một process ở ARCHITECTURE; next action là người dùng kiểm tra Giai đoạn 3 trước khi giao React chat Giai đoạn 4.

| Mục tiêu | Lệnh (từ root trừ khi ghi khác) | Điều kiện / tác dụng phụ |
|---|---|---|
| Backend regression | `python -m unittest discover -s backend/tests -v` | Dependencies; test có thể tạo/train artifact tạm; health/API có thể mở/tạo SQLite |
| Inference từng backend | `python backend/scripts/dl_k2_check.py --backend keras` hoặc `--backend sklearn` | Load model thật; cần artifacts; không kiểm tra toàn workflow |
| Frontend helper contracts | Trong frontend: `npm test` | Node, request có mock fetch; không chứng minh browser/UI/API thật |
| Frontend browser mock | Trong frontend: `npm run test:browser` | Playwright dùng Edge cài sẵn, tự chạy Vite port 5173; mọi /api bị mock; không cần Flask/key/Neo4j. Port phải rảnh. Outputs/screenshot trong outputs/phase4-* |
| Conversation quality G4.5 | Từ root: `.\.venv\Scripts\python.exe backend/scripts/check_chat_backend.py --quality-only` | 26 synthetic quality tests A–I; bỏ --quality-only chạy **301** mock/regression tests tới G4.6. Chặn network/dotenv/SQLite tạm; không Gemini/model/KG thật hoặc train/seed |
| Browser actual Flask G4.6 | Trong frontend: `npx playwright test --config playwright.flask.config.js` | Edge + Vite5173/Flask5001 LLM-disabled fixture KG; actual HTTP/JSON/controller/DOM, không frontend response fixture; không live provider/DB. Ports phải rảnh |
| Live Chat API G4.6 | `backend/scripts/chat_quality_eval.py --live` | **ĐÃ DỪNG/BLOCKED**, không chạy lại. Ledger outputs/phase46_live_quality.json khóa repeat; cap8+8 toàn giai đoạn đã dùng1+1. Đây là mô tả entrypoint, không cấp quyền live mới |
| Build UI | Trong frontend: `npm run build` | Dependencies, sinh dist |
| API smoke thật | Trong frontend: `npm run smoke:api` | Flask/model/Neo4j; gọi report nên có thể ghi audit; chưa kiểm tra full assess |
| Seed parity | `python backend/scripts/build_kg_seed.py --check` | Chỉ đọc JSON/Cypher |
| Retrieval v2 | `python backend/scripts/evaluate_kg_retrieval_v2.py --offline` | JSON; bỏ offline để đọc Neo4j thật, không seed |
| KG P1 | `python backend/scripts/evaluate_kg_p1.py --offline --no-write` | 90 FAQ; bỏ offline để đọc live; bỏ no-write sẽ lưu output |
| Workflow scenarios | `python backend/scripts/evaluate_phase8.py` | Model/Neo4j; ghi outputs/evaluation_phase8.json; chưa chạy Monitoring |

Training dedup trước split, stratified test 20%, seed 42. sklearn fit preprocess trên outer train, MLP early stopping nội bộ. Keras tách validation 10% của outer train, preprocess chỉ fit trên fit partition (72/8/20). MLP hidden layers 64/32; Keras sigmoid output, threshold 0.5. Metrics gồm accuracy, precision, recall, F1, ROC-AUC, average precision, confusion matrix. Căn cứ: `backend/training/train_dl.py`, `keras_dlk1.py`.

Model metrics đo classification dataset; FAQ đo retrieval trên fixture; Phase 8 evaluation đo contract/status/latency trên vài kịch bản giả lập. Không loại nào tự chứng minh hiệu quả lâm sàng. Kết quả thực sự chạy trong phiên này chỉ ghi ở DEVELOPMENT_STATUS.
