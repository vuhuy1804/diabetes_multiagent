# Project Context — diabetes-multiagent

**Current — Original messages revision24/12/2026: COMPLETE / OFFLINE VERIFIED.** Original accepted message giữ nguyên văn trong UI/SQLite/History API/reload/resume; bỏ synthetic-display checkbox và RAM restoration. Provider data sanitize trên bản sao; local history có thể chứa thông tin cá nhân, không anonymized/encrypted.454 backend/75 frontend/23 actual Flask browser/build PASS;0 Gemini/Aura writes. Giữ subject/symptom/composition/safety/DL gating. C.2A là lịch sử; cần compatibility/config-drift review trước deployment, C.2B chưa approved/executed. [Báo cáo revision](PREDEPLOYMENT_CONVERSATION_HOTFIX.md). Các mốc bên dưới là lịch sử.

**Current — Phase5.2C.2A,24/12/2026:** READY_FOR_CONTROLLED_DEPLOYMENT_APPROVAL_WITH_LIMITATIONS; chưa C.2B. Exact Aura baseline/read-only export/manifest-bound dry-run PASS, before/after201 KG nodes/308 edges không đổi.426 backend/46 targeted/16 TLS PASS. Một Aura Free, không Docker/additional instance/paid infrastructure. Real transaction/rollback/restore và account snapshot permissions vẫn UNVERIFIED/NOT RUN. [Report/hash/commands/residual risks](PHASE52C2A_FINAL_PREFLIGHT.md), [handoff](DEVELOPMENT_STATUS.md#current-task--session-handoff).

Dedicated migration apply/rollback/verify nay cần `--manifest` và `--approved-manifest-sha256` để bind đúng reviewed operations/images trước connection; C.1 command block là lịch sử, dùng command plan mới. Preflight script chỉ dispatch exact read allowlist qua shared TLS, không write-shaped EXPLAIN/PROFILE.0 Gemini/0 Aura writes; Phase5.1 live BLOCKED503 giữ nguyên. User approval vẫn là next action, không tự C.2B/5.3.

**Current — Phase5.2C.1,24/12/2026: PARTIAL — ADDITIONAL_VERIFICATION_REQUIRED.** Candidate v2 và additive migration implemented/offline/mock verified;424 backend/55 KG/16 TLS/seed PASS. Actual baseline read-only export201 KG nodes/308 edges exact parity;0 Aura writes/0 Gemini. Real isolated transaction/restore và account recovery permissions chưa xác minh. [Review/hash/commands](PHASE52C1_PREDEPLOYMENT_REVIEW.md), [handoff](DEVELOPMENT_STATUS.md#current-task--session-handoff).

Default offline plan: `.venv/Scripts/python.exe -X utf8 -B backend/scripts/phase52_migrate.py`; launcher `start_knowledge_migration.ps1` dùng shared TLS. Export chỉ KG/schema/identity, không full DB backup. Mutations cần approval/exclusive maintenance; legacy seed fail fast với scoped metadata. C.2/5.3 chưa chạy; Phase5.1 Live Acceptance vẫn BLOCKED503. Các mốc A/B dưới là lịch sử.

**Current — Phase5.2A/B,24/12/2026: PARTIAL; chưa deploy Aura.** Baseline graph thật35/137/29 khớp seed; overlay37/151/33 chỉ inject trong evaluation offline. Scoped provenance/applicability, age-needs routing và dose-guard word boundary đã triển khai.405 backend/55 KG+diagnostic/16 TLS/72 frontend/seed check PASS; formal ADA2027 source gate và raw retrieval relevance còn hạn chế.0 Gemini/0 Aura writes. [Báo cáo](KNOWLEDGE_COVERAGE_PHASE52.md), [handoff](DEVELOPMENT_STATUS.md#current-task--session-handoff). Phase5.1 live BLOCKED503 giữ nguyên; lệnh không tự5.2 ở các mốc23/12 bên dưới là lịch sử trước yêu cầu mới. Chưa có quyền C/5.3.

Offline candidate: `.venv/Scripts/python.exe -X utf8 -B backend/scripts/phase52_eval.py`; manifest/mô phỏng RAM: `backend/scripts/phase52_plan.py`. Hai lệnh tạo evidence tên mới dưới outputs, không ghi Aura/seed/history, không Gemini. `phase52_kg_audit.py` là read-only live Aura, phải dùng shared TLS helper như contract hiện có; không gọi health. Candidate không phải default runtime dataset.

**Mốc mới nhất — Controlled live acceptance5.1,23/12/2026: BLOCKED.** User đã chấp thuận offline technical implementation. Shared TLS/runtime/Aura preflight PASS; actual generation T1 trả HTTP503/UNAVAILABLE, đã dừng sau1 generation/1 count,0 retries. Chat T1 có sourced server fallback, không Gemini candidate; T2–T7 NOT RUN. Không full live/academic acceptance. [Ledger/report/handoff](DEVELOPMENT_STATUS.md#phase51-controlled-live-acceptance--23122026); chỉ evaluation harness/docs đổi, không production Agent logic. Chờ quyền mới, không resume/5.2.

**Mốc implementation — Phase5.1,23/12/2026:** response planning/composition sau grounding đã triển khai: deterministic ordering, conservative dedup, final validation và per-segment origins.387 backend (20 mới),50 KG+16 TLS,72 frontend và build PASS ở phiên implementation; browser/evidence xem [handoff](DEVELOPMENT_STATUS.md#phase51--final-response-quality).0 Gemini trong phiên implementation; live outcome mới ở trên. Không Phase5.2, không mở rộng KG. Các mốc4.7 dưới đây là lịch sử.

**Mốc mới nhất — Phase4.7 final quality refinement,23/12/2026:** implemented/offline verified;367 backend,50 KG +16 TLS,72 frontend,17 browser/build PASS.0 Gemini generation/count. Knowledge-needs routing, clinical completeness/evidence-aware fallback, perspective và context diagnostics đã triển khai; giữ history architecture. [Handoff](DEVELOPMENT_STATUS.md#phase47-final-quality-refinement--23122026) chứa root causes/transcript/rubric/limits. Live quality chưa verified; counts352/15 dưới đây là lịch sử trước refinement.

Mốc đối chiếu source: **23/12/2026**. Context dành cho phiên Codex sau; không thay source và không xác nhận hệ thống đang chạy trên máy người dùng.

**Hiện tại — Phase4.7 IMPLEMENTATION COMPLETE — OFFLINE VERIFIED:** current intent/context/completeness, synthetic subject pseudonyms, local demo default AI và persistent SQLite history đã triển khai.352 backend (38 tests Phase4.7 mới),16 TLS,72 frontend,15 browser tests và build PASS;0 Gemini generation/count. Session handoff mới ở [DEVELOPMENT_STATUS](DEVELOPMENT_STATUS.md), contracts/schema/authorization ở [architecture](architecture.md#phase47--persistent-chat-và-current-intent-first). Các mốc4.6/TLS/activation dưới đây là lịch sử; không suy live quality/G5 acceptance.

## Mục tiêu và phạm vi

Bài tập lớn môn **Phát triển các hệ thống thông minh**, xây dựng hệ đa Agent hybrid hỗ trợ tìm hiểu bệnh tiểu đường. Giao diện mang tên GlycoMAS. Phạm vi là demo học thuật, không chẩn đoán, kê đơn hoặc quyết định điều trị.

Các tình huống sử dụng hiện có:

1. Hỏi kiến thức: gửi question tiếng Việt, không cần đặc trưng bệnh nhân; trả Fact có nguồn từ Neo4j hoặc thông báo không có bằng chứng.
2. Phân tích dữ liệu mẫu: gửi 8 features và question tùy chọn; nhận nhãn dataset, score kỹ thuật, cờ luật, evidence và báo cáo giải thích.
3. **React Chat + cải tiến Giai đoạn 4.5–4.6**: typed patient context/objective, selective KG/partial grounding, final completeness/context fallback, nguồn thực dùng/trace/degraded/retry/reset. Evaluation diagnostics chỉ opt-in nội bộ, không trong UI thường. Chat mặc định; report độc lập/API cũ.

Chưa có quản lý hồ sơ bệnh án, dữ liệu thời gian liên tục, phân biệt type 1/type 2 hoặc xác suất bệnh đã hiệu chuẩn. RL chỉ có trong catalog tùy chọn.

Ngày 23/12/2026, sau diagnostic và phê duyệt D30: shared process-scoped Certifi bootstrap đã triển khai; **NEO4J CONNECTIVITY RESTORED** trong môi trường đã kiểm tra. Fresh driver/auth/RETURN1/type2, evaluation preflight và actual backend Chat API (f05/NIDDK, grounded_kg, deterministic_fallback) PASS.16 bootstrap tests và303 backend regression PASS. Không sửa Agent/dependencies/.env/system trust;0 Gemini. Vòng1/2 live quality vẫn chưa hoàn tất, không tự resume. Bằng chứng có mốc ở [DEVELOPMENT_STATUS](DEVELOPMENT_STATUS.md).

Phiên LLM activation tiếp theo cùng ngày: **LLM RUNTIME ACTIVATION FIXED — OFFLINE VERIFIED**, **LIVE GEMINI GENERATION NOT VERIFIED**. Root cause là nhiều backend Windows cùng port5000, có instance cũ giữ enabled=false; fresh factory/DI đọc đúng true. Đã dừng các instance trùng theo chấp thuận mất hội thoại RAM của người dùng, chạy một backend mới có external_processing=true; app entrypoint chặn sequential duplicate start bằng port precheck.11 tests mới được tích hợp vào314 backend regression PASS;16 TLS,61 frontend và build PASS. Chỉ sửa port guard/error classification/UI warning labels, không prompt/grounding/consent/TLS/config/dependencies. .env giữ true,0 generation/count; backend mới được để chạy cho người dùng. Diagnostic không gọi provider: `.\.venv\Scripts\python.exe backend/scripts/diagnose_llm_runtime.py --compare-local`; xem handoff để lấy PID/evidence hiện tại thay vì suy từ phiên cũ.

## Công nghệ và cấu trúc

| Khu vực | Công nghệ / trách nhiệm | Điểm vào |
|---|---|---|
| Backend/API | Python, Flask 3.x, python-dotenv; REST JSON | `backend/app.py`, `backend/api/routes.py` |
| Agent | Python object, dataclass contract, Coordinator đồng bộ | `backend/agents/`, `backend/coordinator/`, `backend/core/` |
| Inference | sklearn MLP hoặc TensorFlow 2.21.0/Keras; pandas/numpy/joblib | `backend/services/dl_service.py`, `keras_dl_service.py` |
| Tri thức | Neo4j driver, lexical retrieval có provenance | `backend/services/knowledge_service.py`, `neo4j_service.py` |
| Rules/Report | Rule engine và deterministic template | `backend/rules/`, `backend/explanation/` |
| Audit | SQLite chuẩn Python, chỉ metadata | `backend/monitoring/` |
| Chat history | SQLite riêng, synthetic privacy-handled messages/state/receipts, capability-owned workspace | `backend/conversation/history_repository.py` |
| Chat/LLM | In-memory state/context, selective Coordinator/Explanation chat, google-genai 1.56.0 + jsonschema 4.25.1 | `backend/conversation/`, `backend/services/llm_service.py`, `backend/api/chat_routes.py` |
| Training/Evaluation | sklearn/Keras/matplotlib; model/workflow/KG evaluation riêng | `backend/training/`, `backend/evaluation/`, `backend/scripts/` |
| Frontend | React 19, Vite 7, JavaScript/CSS, Node >=20.19 | `frontend/src/App.jsx`, `lib/`, `components/` |
| Test | unittest/unittest.mock; Node built-in runner; Playwright/Edge headless mock HTTP | `backend/tests/`, `frontend/tests/`, `frontend/browser-tests/` |
| Data/config | Schema dataset, manifest mẫu | `data/raw/README.md`, `config/model_manifest.example.json` |
| Knowledge/fixtures | JSON curated, Cypher sinh tự động, dữ liệu mẫu giả lập | `data/knowledge/`, `data/samples/` |
| Artifacts | Binary model/preprocessor; audit và output sinh khi chạy | `models/`, `outputs/` |
| Docs | Context, hướng dẫn phase, metrics lưu sẵn | `docs/`, `docs/reports/` |

Phiên bản dependency xem `requirements.txt`, `frontend/package.json` và lockfile. Neo4j lưu tri thức; SQLite audit chỉ metadata, SQLite chat riêng lưu state/history synthetic. Chưa có clinical patient records/database hoặc quyền xử lý bệnh nhân thật. Không đổi dependencies trong Phase4.7.

## Điều hướng tài liệu

- [ARCHITECTURE.md](ARCHITECTURE.md): workflow/API/contracts/storage/frontend/config.
- [AGENT_MAP.md](AGENT_MAP.md): Agent, class/method/dependencies và test theo vấn đề.
- [DEVELOPMENT_STATUS.md](DEVELOPMENT_STATUS.md): phần đã có code, kết quả check, hạn chế và điều chưa xác minh.
- [ROADMAP.md](ROADMAP.md): ưu tiên đề xuất và yêu cầu đã xác nhận.
- [DECISIONS.md](DECISIONS.md): quyết định có căn cứ và câu hỏi mở.

Chỉ đọc chuyên sâu khi cần: `docs/DL_K2_TICH_HOP_TENSORFLOW_KERAS.md`, `docs/DL_K3_DANH_GIA_DEEP_LEARNING.md`, `docs/HUONG_DAN_NANG_CAP_KG_RAG_AGENT_V2.md`, `docs/HUONG_DAN_CAP_NHAT_HOI_DAP_KIEN_THUC.md`. Hướng dẫn phase cũ không đại diện trạng thái source hiện tại.

## Khởi chạy

Runtime kiểm chứng 23/12/2026: `run_backend.txt` gọi `start_backend.ps1`; backend/evaluation/Neo4j launchers dùng chung [TLS helper](../scripts/Initialize-TlsEnvironment.ps1). Python mặc định `.venv/Scripts/python.exe`, có thể chọn bằng `-PythonExecutable`; cwd child luôn root. Mặc định `-TlsPolicy Preserve` giữ custom SSL_CERT_FILE hợp lệ, unset/rỗng thì dùng certifi.where(); custom lỗi fail fast, chỉ `-TlsPolicy Certifi` mới override tường minh. Helper validate import/file/read/SSLContext, đặt biến Process trước child rồi restore finally (cả nonzero/throw), không User/Machine/.env writes. Child process có thể dùng CA này cho TLS consumers khác; Windows default CA stores vẫn có thể được nạp cùng bundle. Direct Python không tự bootstrap: dùng launcher hoặc dot-source helper và gọi `Invoke-WithProjectTlsEnvironment` quanh Action, không set biến sau driver init. Chi tiết contract ở [architecture](architecture.md).

Lệnh tham khảo cho phiên được giao chạy/cài đặt, từ root với Python environment đã chọn; không thực hiện cài đặt/train/seed trong phiên tạo context này:

```powershell
python -m pip install -r requirements.txt
# Chỉ khi chưa có .env; không ghi đè cấu hình đang dùng:
Copy-Item .env.example .env
.\start_backend.ps1
```

Cấu hình Neo4j và model trong `.env` tại máy, không ghi giá trị vào context. Terminal thứ hai:

```powershell
cd frontend
npm ci
npm run dev
```

UI mặc định `http://127.0.0.1:5173`; Flask `http://127.0.0.1:5000`. Máy clone mới cần dataset/artifacts đáng tin cậy. Chỉ khi cần khôi phục theo README, chạy `python backend/training/train_dl.py` rồi `python backend/training/keras_dlk1.py`. Các lệnh ghi model/metrics; sklearn có thể thay artifacts cũ, Keras mặc định từ chối khi outputs đã tồn tại. Không tự thêm `--overwrite`.

Kiểm tra UI hiện tại: sidebar/history và Settings thay checkbox lặp lại. Local demo mặc định AI khi server LLM_ENABLED cho phép, source=demo_configuration; không giả explicit consent và không override server disabled. `CHAT_LOCAL_DEMO=false` tắt default-demo grant; `CHAT_HISTORY_PATH` chọn DB chat riêng, không trỏ audit. Dữ liệu chỉ synthetic; thay tên không cho phép dữ liệu thật. Mở cùng browser profile/origin để giữ workspace capability. Tạo/gửi chat khi AI thực sự enabled có thể gọi Gemini; agent muốn live vẫn cần budget/phạm vi riêng. Dùng offline runner/browser fixtures để kiểm thử0 requests, không coi mở UI là live evaluation ngầm.

Mốc G4.5 cần kiểm tra lại: age trong câu hỏi, triệu chứng và test history không tạo giá trị xét nghiệm, action follow-up không bị rewrite về HbA1c; xem trường hợp A–I trong test_conversation_quality.py và manual evidence trong DEVELOPMENT_STATUS. Các state assertions/mock outputs không thay manual review câu trả lời thật.

G4.6: `test_response_quality.py` kiểm tra reason codes/final completeness/fallback/source use; diagnostics không trả qua Chat API. UI nói rõ KG trả facts và số nguồn thực dùng, kể cả không dùng nguồn nào. Trace đã PASS ở actual Flask/JSON/controller/DOM, nhưng marker-only của phiên manual chưa tái hiện. Không tự chạy lại live sau BLOCKED; ledger tồn tại khóa harness, cap còn lại không là quyền retry. Live facts/usage hiện UNKNOWN/không có, không suy Neo4j thiếu dữ liệu từ unavailable.

Evaluation: chạy `.\start_evaluation.ps1 --preflight-only --round-two --preflight-evidence outputs/preflight_<new-id>.json`, tên phải mới. PowerShell forwarding đã kiểm thử với đúng các flags, Unicode/spaces/quotes/empty args. Không arguments chỉ hiện hướng dẫn; live cần opt-in và quyền riêng. Preflight hiện PASS Neo4j/Chat API,0 generation/count; **harness hiện trả exit2 vì các live turns là NOT RUN**, launcher giữ nguyên semantics này. SDK/key/model chỉ static-checked, Gemini auth/availability/Free Tier chưa xác minh. Ledger vòng1/2 cũ vẫn giữ nguyên trạng thái, không tự resume; xem handoff.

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

Runner chặn socket, mock dotenv/readiness và dùng SQLite tạm, không DB audit/history production/train/seed. Nếu sandbox Windows chặn temp (WinError5), chạy trong terminal có quyền phù hợp; không sửa audit policy để qua test. Lệnh user chạy backend là `.\start_backend.ps1` để giữ TLS bootstrap/port guard; direct Python không tự bootstrap TLS.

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
| Backend regression offline | `.\.venv\Scripts\python.exe backend/scripts/check_chat_backend.py` |352 tests gồm legacy workflows +38 Phase4.7, provider network blocked, temp SQLite; không train/seed/audit-history production |
| Inference từng backend | `python backend/scripts/dl_k2_check.py --backend keras` hoặc `--backend sklearn` | Load model thật; cần artifacts; không kiểm tra toàn workflow |
| Frontend helper contracts | Trong frontend: `npm test` | Node, request có mock fetch; không chứng minh browser/UI/API thật |
| Frontend browser mock | Trong frontend: `npm run test:browser` | Playwright dùng Edge cài sẵn, tự chạy Vite port 5173; mọi /api bị mock; không cần Flask/key/Neo4j. Port phải rảnh. Outputs/screenshot trong outputs/phase4-* |
| Conversation quality | Từ root: `.\.venv\Scripts\python.exe backend/scripts/check_chat_backend.py --quality-only` | Chỉ old quality module; bỏ --quality-only để có cả Phase4.7 intelligence/history trong352-test regression. Mock/tempDB, không cloud/model train/seed |
| Neo4j check / focused verification | `.\start_neo4j.ps1 -Tool cli check` / `.\start_neo4j.ps1 -Tool verify` | Cùng TLS helper; read-only,0 Gemini, verify tạo evidence mới. `-Tool verify --application-only` khởi chạy backend thật, chỉ chạy khi LLM đã tắt và port trống; dừng tree của chính test, không dùng/kill server sẵn có. Cần quyền local process/socket trên Windows |
| Aura TLS/runtime diagnostic khi tái diễn lỗi | `.\start_neo4j.ps1 -Tool diagnostic` | Tối đa3 verified raw TLS probes/2 fresh driver paths; read-only,0 Gemini, unique run_id. Chạy qua cùng helper; không cần lặp toàn diagnostic khi verification hiện tại đã PASS |
| TLS bootstrap offline tests | `.\.venv\Scripts\python.exe -m unittest discover -s backend/tests -p test_tls_bootstrap.py -v` |16 tests PowerShell thật, fixture dưới outputs (kể cả Unicode/spaces), CA lỗi/custom/restoration/args/exit; không network/Gemini. Sandbox Windows có thể chặn temp subdirectories; lần chạy được cấp quyền đã PASS |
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
