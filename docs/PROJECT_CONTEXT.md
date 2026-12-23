# Project Context — diabetes-multiagent

Mốc đối chiếu source: **23/12/2026**. Context dành cho phiên Codex sau; không thay source và không xác nhận hệ thống đang chạy trên máy người dùng.

## Mục tiêu và phạm vi

Bài tập lớn môn **Phát triển các hệ thống thông minh**, xây dựng hệ đa Agent hybrid hỗ trợ tìm hiểu bệnh tiểu đường. Giao diện mang tên GlycoMAS. Phạm vi là demo học thuật, không chẩn đoán, kê đơn hoặc quyết định điều trị.

Hai tình huống sử dụng hiện có:

1. Hỏi kiến thức: gửi question tiếng Việt, không cần đặc trưng bệnh nhân; trả Fact có nguồn từ Neo4j hoặc thông báo không có bằng chứng.
2. Phân tích dữ liệu mẫu: gửi 8 features và question tùy chọn; nhận nhãn dataset, score kỹ thuật, cờ luật, evidence và báo cáo giải thích.

Chưa có quản lý hồ sơ bệnh án, dữ liệu thời gian liên tục, phân biệt type 1/type 2 hoặc xác suất bệnh đã hiệu chuẩn. RL chỉ có trong catalog tùy chọn.

## Công nghệ và cấu trúc

| Khu vực | Công nghệ / trách nhiệm | Điểm vào |
|---|---|---|
| Backend/API | Python, Flask 3.x, python-dotenv; REST JSON | `backend/app.py`, `backend/api/routes.py` |
| Agent | Python object, dataclass contract, Coordinator đồng bộ | `backend/agents/`, `backend/coordinator/`, `backend/core/` |
| Inference | sklearn MLP hoặc TensorFlow 2.21.0/Keras; pandas/numpy/joblib | `backend/services/dl_service.py`, `keras_dl_service.py` |
| Tri thức | Neo4j driver, lexical retrieval có provenance | `backend/services/knowledge_service.py`, `neo4j_service.py` |
| Rules/Report | Rule engine và deterministic template | `backend/rules/`, `backend/explanation/` |
| Audit | SQLite chuẩn Python, chỉ metadata | `backend/monitoring/` |
| Training/Evaluation | sklearn/Keras/matplotlib; model/workflow/KG evaluation riêng | `backend/training/`, `backend/evaluation/`, `backend/scripts/` |
| Frontend | React 19, Vite 7, JavaScript/CSS, Node >=20.19 | `frontend/src/App.jsx`, `lib/`, `components/` |
| Test | unittest/unittest.mock; Node built-in runner | `backend/tests/`, `frontend/tests/` |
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

Seed parity: `python backend/scripts/build_kg_seed.py --check` không ghi DB. `python backend/scripts/neo4j_cli.py seed` ghi Neo4j; chỉ chạy khi có nhiệm vụ/quyền cập nhật graph. `neo4j_cli.py check` kiểm tra live graph. Cypher đồng bộ không chứng minh DB đã seed.

## Kiểm thử và đánh giá

| Mục tiêu | Lệnh (từ root trừ khi ghi khác) | Điều kiện / tác dụng phụ |
|---|---|---|
| Backend regression | `python -m unittest discover -s backend/tests -v` | Dependencies; test có thể tạo/train artifact tạm; health/API có thể mở/tạo SQLite |
| Inference từng backend | `python backend/scripts/dl_k2_check.py --backend keras` hoặc `--backend sklearn` | Load model thật; cần artifacts; không kiểm tra toàn workflow |
| Frontend helper contracts | Trong frontend: `npm test` | Node, request có mock fetch; không chứng minh browser/UI/API thật |
| Build UI | Trong frontend: `npm run build` | Dependencies, sinh dist |
| API smoke thật | Trong frontend: `npm run smoke:api` | Flask/model/Neo4j; gọi report nên có thể ghi audit; chưa kiểm tra full assess |
| Seed parity | `python backend/scripts/build_kg_seed.py --check` | Chỉ đọc JSON/Cypher |
| Retrieval v2 | `python backend/scripts/evaluate_kg_retrieval_v2.py --offline` | JSON; bỏ offline để đọc Neo4j thật, không seed |
| KG P1 | `python backend/scripts/evaluate_kg_p1.py --offline --no-write` | 90 FAQ; bỏ offline để đọc live; bỏ no-write sẽ lưu output |
| Workflow scenarios | `python backend/scripts/evaluate_phase8.py` | Model/Neo4j; ghi outputs/evaluation_phase8.json; chưa chạy Monitoring |

Training dedup trước split, stratified test 20%, seed 42. sklearn fit preprocess trên outer train, MLP early stopping nội bộ. Keras tách validation 10% của outer train, preprocess chỉ fit trên fit partition (72/8/20). MLP hidden layers 64/32; Keras sigmoid output, threshold 0.5. Metrics gồm accuracy, precision, recall, F1, ROC-AUC, average precision, confusion matrix. Căn cứ: `backend/training/train_dl.py`, `keras_dlk1.py`.

Model metrics đo classification dataset; FAQ đo retrieval trên fixture; Phase 8 evaluation đo contract/status/latency trên vài kịch bản giả lập. Không loại nào tự chứng minh hiệu quả lâm sàng. Kết quả thực sự chạy trong phiên này chỉ ghi ở DEVELOPMENT_STATUS.
