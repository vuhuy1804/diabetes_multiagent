# Hệ đa Agent cho bệnh tiểu đường — TensorFlow/Keras + Neo4j + Flask + React

**Original messages revision24/12/2026 — OFFLINE VERIFIED:** tin nhắn được giữ nguyên văn trong UI/SQLite/History API/reload/resume, không checkbox hoặc RAM name restoration. Provider sanitization tách riêng; local history có thể chứa thông tin cá nhân và không được ứng dụng mã hóa.454 backend/75 frontend/23 actual Flask browser/build PASS.0 Gemini/Aura writes; không deployment. [Báo cáo, SQL/browser evidence và giới hạn](docs/PREDEPLOYMENT_CONVERSATION_HOTFIX.md).

**Phase5.2C.2A —24/12/2026: READY_FOR_CONTROLLED_DEPLOYMENT_APPROVAL_WITH_LIMITATIONS.** Actual Aura read-only exact baseline/fresh logical export/dry-run PASS;24 read queries,0 updates. Candidate/manifest hashes giữ nguyên.426 backend/46 targeted/16 TLS PASS; CLI nay bắt buộc approved manifest cho apply/rollback/verify. Chưa deployment, real transaction/rollback/restore hoặc account snapshot verified. User chỉ một Aura Free, không paid/additional infrastructure. [Report20 mục và proposed commands](docs/PHASE52C2A_FINAL_PREFLIGHT.md), [handoff](docs/DEVELOPMENT_STATUS.md#current-task--session-handoff).0 Gemini/0 Aura writes; C.2B cần approval riêng. Các mốc C.1 dưới là lịch sử.

**Phase5.2C.1 —24/12/2026: PARTIAL — ADDITIONAL_VERIFICATION_REQUIRED.** Candidate v2 giữ14 facts; applicability/metadata và dedicated additive migration đã implemented/offline/mock verified.424 backend/55 KG/16 TLS/seed PASS; actual read-only baseline export exact parity. Chưa real isolated transaction/restore hoặc account snapshot verification;0 Gemini/0 Aura writes. [Báo cáo23 mục/hash/commands](docs/PHASE52C1_PREDEPLOYMENT_REVIEW.md); [handoff](docs/DEVELOPMENT_STATUS.md#current-task--session-handoff).

Default plan offline: `.venv/Scripts/python.exe -X utf8 -B backend/scripts/phase52_migrate.py`. Read-only export qua shared TLS: `.\start_knowledge_migration.ps1 --mode export --online --output outputs/phase52_baseline_NEW_ID.json` (filename mới). Apply/rollback cần approval riêng theo hash/target/batch; chưa chạy C.2/5.3. Các mốc A/B dưới là lịch sử.

**Phase5.2A/B —24/12/2026: PARTIAL, candidate offline; chưa deploy Aura.** Audit thật35 Topic/137 Fact/29 Source khớp seed. Candidate tách biệt thêm2 Topic/14 Fact/4 Source, scoped provenance và context-aware retrieval.405 backend,55 KG/diagnostic,16 TLS,72 frontend, seed check PASS. Formal ADA2027 source verification còn BLOCKED; raw retrieval relevance còn PARTIAL.0 Gemini/0 Aura writes. [Báo cáo23 mục, nguồn, inventory, transcripts và plan C](docs/KNOWLEDGE_COVERAGE_PHASE52.md); [handoff](docs/DEVELOPMENT_STATUS.md#current-task--session-handoff). Phase5.1 live vẫn BLOCKED503. Các mốc bên dưới là lịch sử.

> Project cuối môn **Phát triển các hệ thống thông minh**. Hệ thống chỉ là **bản demo học thuật**: dự đoán nhãn của bộ dữ liệu, không phải chẩn đoán, chỉ định điều trị hoặc lời khuyên y khoa cá nhân.

## 1. Kiến trúc

- **Patient Data Agent:** kiểm tra và chuẩn hóa 8 trường đầu vào.
- **DL Prediction Agent:** TensorFlow/Keras MLP `64 → 32 → 1`, `diabetes_keras_v1`; lựa chọn thay thế `diabetes_mlp_v1` (scikit-learn).
- **Rule-Based Agent:** luật minh bạch phục vụ demo.
- **KG/RAG Agent:** truy xuất Topic/Fact/Source có nguồn HTTPS trong Neo4j; **không phải RAG sinh văn bản bằng LLM**.
- **Coordinator Agent:** điều phối kết quả các Agent.
- **Explanation Agent:** tổng hợp báo cáo có giải thích theo template.
- **Monitoring Agent:** kiểm tra luồng và ghi audit metadata vào SQLite (không lưu các trường dữ liệu sức khỏe vào audit theo thiết kế của project).
- **Frontend:** React/Vite; **Backend:** Flask REST API. RL vẫn là tùy chọn, không triển khai.

Hệ thống có hai chế độ: **hỏi đáp kiến thức** qua `/api/knowledge/query` (không cần 8 đặc trưng) và **phân tích dữ liệu mẫu** qua `/api/assess` (cần 8 đặc trưng).

## 2. Yêu cầu môi trường

- Windows 11, **Python 3.13.3 (64-bit)**, pip, PowerShell, VS Code.
- Node.js >= **20.19.0**, npm; Git.
- Neo4j AuraDB hoặc Neo4j Server, có URI, tài khoản và quyền ghi để seed Knowledge Graph.
- TensorFlow **2.21.0**, chạy CPU trên Windows native, không cần CUDA.
- Dataset công khai: xem [`data/raw/README.md`](data/raw/README.md); kiểm tra giấy phép trước khi phân phối lại.

## 3. Clone từ GitHub và cài đặt

```powershell
# Thay URL bằng repository thực tế của bạn
 git clone https://github.com/USERNAME/REPOSITORY.git
 cd REPOSITORY

# VS Code có thể tự kích hoạt .venv khi mở terminal mới
 py -3.13 -m venv .venv
 .\.venv\Scripts\Activate.ps1
 python -m pip install --upgrade pip
 python -m pip install -r requirements.txt
 python -m pip check

# Cấu hình cơ sở dữ liệu và backend
 Copy-Item .env.example .env
```

Mở `.env`, sửa **`NEO4J_URI` và `NEO4J_PASSWORD`**; giữ `DL_MODEL_BACKEND=keras` sau khi tạo đủ artifact. Không commit `.env`, mật khẩu, dataset, model hoặc audit DB.

> **Lưu ý:** File model `.keras`/`.joblib`, dataset gốc và manifest đã huấn luyện nằm trong `.gitignore`. **Clone xong chưa thể dự đoán ngay**; cần huấn luyện lại từ dataset hoặc sao chép artifact đáng tin cậy từ máy của chính bạn. Không nhận/tải model nhị phân từ nguồn không tin cậy.

## 4. Khôi phục artifacts Deep Learning (trên máy mới)

Tải CSV theo hướng dẫn [`data/raw/README.md`](data/raw/README.md), đặt đúng đường dẫn `data/raw/diabetes_prediction_dataset.csv`. Từ thư mục gốc:

```powershell
# A. scikit-learn baseline và phương án rollback
python backend/training/train_dl.py

# B. Huấn luyện TensorFlow/Keras, tự lưu Keras model + preprocessor + manifest
python backend/training/keras_dlk1.py

# C. Xác minh hai backend đều sẵn sàng
python backend/scripts/dl_k2_check.py --backend sklearn
python backend/scripts/dl_k2_check.py --backend keras
```

Huấn luyện lại có thể tạo kết quả khác do môi trường và tối ưu; **số liệu trong báo cáo là của lần huấn luyện đã được cung cấp**, không cam kết tái hiện giống từng chữ số. Nếu chạy trên **máy gốc đã có artifact**, bỏ qua hoàn toàn phần huấn luyện.

## 5. Tạo Knowledge Graph Neo4j

```powershell
# Kiểm tra DB_diabet.cypher được sinh đúng từ curated_knowledge.json
python backend/scripts/build_kg_seed.py --check

# Seed vào Neo4j được cấu hình trong .env (MERGE tránh trùng ID)
.\start_neo4j.ps1 -Tool cli seed
.\start_neo4j.ps1 -Tool cli check
```

Kho curated hiện tại có **35 Topic, 137 Fact, 29 Source**; nếu `--check` báo out of sync, chỉ dùng `--write` khi bạn chủ động sửa JSON và muốn sinh lại Cypher. Không chạy seed vào database Neo4j không thuộc quyền quản lý của bạn.

## 6. Chạy Backend và Frontend

**Terminal 1** — từ thư mục gốc, `.venv` đã kích hoạt:

```powershell
.\start_backend.ps1
```

**Terminal 2** — cũng mở tại thư mục gốc:

```powershell
cd frontend
npm ci
npm run dev
```

Mở `http://127.0.0.1:5173`. Vite dev proxy gửi `/api/*` đến Flask `http://127.0.0.1:5000`, không cần bật CORS cho local development. Nếu PowerShell chặn `npm`, thử `npm.cmd ci` và `npm.cmd run dev`.

Backend/evaluation/Neo4j tools dùng chung TLS bootstrap với Python mặc định `.venv\Scripts\python.exe`; không cần activate venv cho các launcher. Có thể chọn interpreter bằng `-PythonExecutable <path>`. Mặc định giữ custom `SSL_CERT_FILE` hợp lệ; nếu unset/rỗng thì dùng Certifi đang cài. CA custom lỗi thì dừng; chỉ dùng `-TlsPolicy Certifi` khi chủ động chọn Certifi thay custom. Biến chỉ tồn tại trong scope launcher/child rồi được khôi phục; không sửa `.env` hoặc Windows trust store. Direct `python ...` không tự bootstrap TLS.

Các lệnh PowerShell đã kiểm tra forwarding (từ root):

```powershell
.\start_neo4j.ps1 -Tool cli check
.\start_neo4j.ps1 -Tool cli query "Tiểu đường type 2 là gì?"
# Chỉ preflight, không gọi Gemini; dùng filename mới mỗi lần:
.\start_evaluation.ps1 --preflight-only --round-two --preflight-evidence "outputs/preflight_$([guid]::NewGuid().ToString('N')).json"
# Chỉ chạy diagnostics nếu cần điều tra lại:
.\start_neo4j.ps1 -Tool diagnostic
```

`start_evaluation.ps1` không arguments chỉ hiện hướng dẫn. Preflight có thể PASS nhưng **exit code vẫn là 2**, vì harness hiện đánh dấu các lượt live `NOT RUN`; launcher giữ nguyên exit code. Đọc trường `preflight.status` trong evidence. Không tự chạy `--live` hoặc resume ledger cũ; cần quyền/budget riêng. Kết quả Neo4j và giới hạn Gemini hiện tại ở [handoff](docs/DEVELOPMENT_STATUS.md).

Chẩn đoán cấu hình LLM bằng production factory mới, không gọi Gemini hoặc Neo4j:

```powershell
.\.venv\Scripts\python.exe backend/scripts/diagnose_llm_runtime.py
# Tùy chọn: đối chiếu metadata từ server hiện hữu trên localhost:5000.
# Chỉ tạo hội thoại rỗng, không gửi chat turn hoặc gọi provider:
.\.venv\Scripts\python.exe backend/scripts/diagnose_llm_runtime.py --compare-local
```

Script chặn network khi tạo factory, chỉ xuất cấu hình an toàn/key presence boolean và tạo evidence filename mới. `adapter_initialized=false` ở stage `factory_ready_adapter_lazy` là bình thường: adapter/SDK client chỉ được dùng khi generation được phép. Cấu hình được snapshot lúc tạo service; thay `.env` cần dừng backend cũ và khởi động lại, sau đó tạo hội thoại mới. Không suy server cũ đã nhận cấu hình chỉ vì một process kiểm tra riêng đọc đúng `.env`.

Windows có thể còn nhiều backend cũ trên cùng địa chỉ. Diagnostic `--compare-local` đếm listener bằng `netstat`; nếu có nhiều PID, dừng các backend cũ trước khi chạy lại. Entrypoint `backend/app.py` hiện kiểm tra port bằng exclusive bind probe trên Windows và exit2 nếu địa chỉ đã bị chiếm, nên khởi động lần hai qua launcher sẽ bị chặn. Đây là startup precheck, không phải interprocess lock cho các lần launch đồng thời. Không cần sửa `.env` hoặc TLS để xử lý xung đột process.

### Phase4.7 — Hội thoại và lịch sử local

**Controlled live acceptance5.1 —23/12/2026: BLOCKED.** Preflight PASS; request generation đầu trả verified HTTP503/UNAVAILABLE, sau1 generation +1 count đã dừng,0 retry, T2–T7 NOT RUN. Production workflow trả fallback có nguồn, không có Gemini candidate để chứng minh synthesis. Offline technical implementation đã được user chấp thuận; live/academic acceptance chưa đạt. [Report/handoff](docs/DEVELOPMENT_STATUS.md#phase51-controlled-live-acceptance--23122026). Không tự chạy lại hoặc tiêu6/6 còn lại, không5.2.

**Phase5.1 — Final Response Composition:** đã bổ sung deterministic response plan/composer sau validation/completeness: main guidance trước khi hỏi, bounded dedup, giữ qualifiers/citations và tính lại origin sau composition. Không thêm Agent/provider call hoặc tăng budget. User đã xác nhận manual fallback Phase4.7; live Gemini còn hạn chế, không suy toàn bộ Phase4 đã live accepted. Transcript fallback/mock và rubric14 tiêu chí ở [handoff Phase5.1](docs/DEVELOPMENT_STATUS.md#phase51--final-response-quality). Tái lập offline: `.\.venv\Scripts\python.exe -X utf8 backend/scripts/phase51_eval.py --label review` (6 modes/42 lượt, network block, không production history). Các mốc Phase4.7 bên dưới giữ làm lịch sử.

**Final quality refinement —23/12/2026, offline verified:** routing theo knowledge need/objective/patient update; fallback giữ selected KG evidence, dùng perspective và phục hồi phần chính sau filtering.367 backend,50 KG +16 TLS,72 frontend,17 Edge browser (gồm trace native copy/clipboard) và build PASS;0 Gemini. Live acceptance chưa chạy; KG thiếu hướng dẫn screening theo tuổi, không tự tạo fact. Transcript7 lượt/rubric ở [handoff](docs/DEVELOPMENT_STATUS.md#phase47-final-quality-refinement--23122026). Tái lập: `.\.venv\Scripts\python.exe -X utf8 backend/scripts/refine47_eval.py --label review` (mock/network block, evidence tên mới; không production history). Counts352/15 phía dưới là mốc trước refinement.

Chat hiện có sidebar tạo/mở/đổi tên/xóa hội thoại, khôi phục messages và backend patient/objective state sau refresh hoặc restart. “Cuộc trò chuyện mới” giữ lịch sử cũ; xóa phải xác nhận. Câu hỏi kiến thức ưu tiên yêu cầu hiện tại, có thể tạm dừng rồi quay lại mục tiêu trước; nếu LLM làm mất phần chính sau validation, hệ thống giữ câu trả lời KG phù hợp thay vì chỉ hỏi tiếp.

AI mặc định bật khi `LLM_ENABLED` cho phép trong local academic demo; không cần checkbox cho từng cuộc. Settings cho phép tắt AI, preference áp dụng cho cuộc mới và lựa chọn riêng được khôi phục khi mở history. Đây là **demo configuration authorization**, không gán thành explicit user consent; privacy/safety/server gates vẫn áp dụng. Chỉ dùng dữ liệu giả lập, không nhập bệnh nhân thật hoặc secrets. Ngoài loopback không tự bật demo authorization.

Hai config mới trong `.env.example`: `CHAT_LOCAL_DEMO=true`, `CHAT_HISTORY_PATH=outputs/chat_history.sqlite3`. DB chat được tạo lazy khi dùng workspace, tách audit; history/state/receipts lưu transactionally. DB/SQLite sidecars đã bị Git ignore. Schema/version lạ bị từ chối, không tự xóa/migrate audit. Chi tiết schema/API/quota/session và hạn chế ở [architecture](docs/architecture.md#phase47--persistent-chat-và-current-intent-first).

Giữ cùng browser profile và origin `http://127.0.0.1:5173`: localStorage chỉ giữ workspace capability, last conversation ID và AI preference, không transcript/patient data. Mất workspace capability thì không có auto-recovery/public listing. DB và profile local phải được bảo vệ; tính năng này chưa phải authentication cho deployment public hoặc lưu bệnh án thật. Xóa qua UI là logical deletion, không secure erase backups/WAL.

Sau nâng cấp, dừng backend cũ trước khi chạy `.\start_backend.ps1`, rồi refresh UI. Hội thoại RAM từ phiên trước Phase4.7 không được tự migrate; các cuộc tạo trong history workspace mới được lưu lâu dài. TTL giải phóng session, không xóa history; mở lại history sẽ cấp session mới, không khôi phục nonce để tự chạy assessment.

Kiểm thử offline đã dùng (không gọi Gemini, không production DB):

```powershell
# Project root:
.\.venv\Scripts\python.exe backend/scripts/check_chat_backend.py
.\.venv\Scripts\python.exe -m unittest discover -s backend/tests -p test_tls_bootstrap.py -v
# Terminal trong frontend:
node --test --test-isolation=none tests/*.test.mjs
npm.cmd run test:browser
npm.cmd run build
```

Default browser suite và alias `playwright.flask.config.js` dùng fixture backend5017/Vite5177, temporary SQLite và unique artifacts dưới outputs. Các specs checkbox/reset cũ được giữ như fixtures lịch sử, đã được thay bằng suite history/default-AI hiện tại (kèm report isolation/confirmation/XSS). Không chạy test trên backend Gemini của người dùng. [Handoff](docs/DEVELOPMENT_STATUS.md) ghi **352 backend,16 TLS,72 frontend,15 browser PASS**; live Gemini/quality chưa được kiểm chứng trong Phase4.7.

## 7. Kiểm thử bắt buộc

Từ **thư mục gốc** (Terminal khác khi Flask đang chạy):

```powershell
python -m unittest discover -s backend/tests -v
python backend/scripts/dl_k2_check.py --backend keras
python backend/scripts/dl_k2_check.py --backend sklearn
```

API mẫu `/predict` (đã có mẫu dữ liệu mô phỏng):

```powershell
$raw = Get-Content .\data\samples\predict_input.json -Raw -Encoding UTF8
$response = Invoke-RestMethod -Uri http://127.0.0.1:5000/api/predict `
  -Method Post -ContentType 'application/json; charset=utf-8' `
  -Body ([System.Text.Encoding]::UTF8.GetBytes($raw))
$response.status
$response.payload.model_version   # kỳ vọng diabetes_keras_v1
```

Kiểm tra full workflow:

```powershell
$raw = Get-Content .\data\samples\report_with_question.json -Raw -Encoding UTF8
$response = Invoke-RestMethod -Uri http://127.0.0.1:5000/api/assess `
  -Method Post -ContentType 'application/json; charset=utf-8' `
  -Body ([System.Text.Encoding]::UTF8.GetBytes($raw))
$response.status
$response.payload.results.dl_prediction.model_version
```

Trong thư mục `frontend/`:

```powershell
npm test
npm run build
npm run smoke:api
```

`npm run smoke:api` yêu cầu Flask và Neo4j đang chạy. Xác minh `GET /api/health` báo các thành phần sẵn sàng; kết quả API thực tế phải có `model_version=diabetes_keras_v1`.

## 8. Quay lại scikit-learn (rollback)

Trong `.env`, đổi `DL_MODEL_BACKEND=sklearn`, **khởi động lại Flask**; `/api/predict` phải trả `model_version=diabetes_mlp_v1`. Khi cần bật Keras lại, đổi thành `keras` và restart. Hệ thống **không tự động fallback** nếu model được chọn bị lỗi. Dữ liệu/mô hình được huấn luyện trên máy của bạn vẫn giữ nguyên.

## 9. Tài liệu

- [`docs/DL_K3_DANH_GIA_DEEP_LEARNING.md`](docs/DL_K3_DANH_GIA_DEEP_LEARNING.md) — báo cáo Keras, chỉ số và biểu đồ.
- [`docs/reports/DL_K3_DANH_GIA_KERAS.docx`](docs/reports/DL_K3_DANH_GIA_KERAS.docx) — bản Word để đưa vào báo cáo môn học.
- [`docs/DL_K3_HUONG_DAN_GITHUB.md`](docs/DL_K3_HUONG_DAN_GITHUB.md) — chi tiết lần đầu clone/chạy/khắc phục lỗi.
- [`docs/DL_K3_NGHIEM_THU.md`](docs/DL_K3_NGHIEM_THU.md) — checklist PASS cho DL-K3.
- [`docs/DL_K2_TICH_HOP_TENSORFLOW_KERAS.md`](docs/DL_K2_TICH_HOP_TENSORFLOW_KERAS.md) — hướng dẫn tích hợp service và rollback.

**An toàn GitHub:** `.gitignore` loại `.env`, `models/`, `outputs/`, `data/raw/`, `frontend/node_modules/`, `frontend/dist/`. Các file kiến thức `data/knowledge/*.json|*.cypher`, test, docs, source và `frontend/package-lock.json` vẫn được theo dõi. Nếu đã commit bí mật trước đó, `.gitignore` không xóa bí mật khỏi lịch sử Git; cần xử lý lịch sử và đổi credentials bị lộ.
