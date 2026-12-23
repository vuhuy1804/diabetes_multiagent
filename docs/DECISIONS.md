# Quyết định kỹ thuật và vấn đề mở

Cập nhật 23/12/2026. Phân loại cách triển khai theo context đã có; phiên tinh chỉnh không đọc lại source hoặc xác minh runtime. Việc người dùng đánh giá bộ context đáp ứng yêu cầu không đồng nghĩa phê duyệt từng lựa chọn kiến trúc.

## Trạng thái quyết định

| Status | Ý nghĩa / căn cứ cần có |
|---|---|
| ACCEPTED | Quyết định kỹ thuật đã được người dùng chấp thuận rõ ràng; ghi phạm vi và nguồn xác nhận. |
| CURRENT_BASELINE | Cách triển khai được ghi nhận hiện tại, chưa có bằng chứng người dùng chấp thuận như quyết định kiến trúc. Có thể cải tiến theo yêu cầu. |
| PROPOSED | Đề xuất hoặc hướng thiết kế chưa được chấp thuận thành phương án kỹ thuật/triển khai. |
| SUPERSEDED | Quyết định đã được thay thế; giữ lịch sử và trỏ quyết định thay thế có căn cứ. |

Chưa có mục kỹ thuật nào đủ căn cứ gán ACCEPTED hoặc SUPERSEDED trong danh sách này. Khi thay trạng thái, ghi nguồn xác nhận hoặc quyết định thay thế, không suy từ sự tồn tại của code.

## Baseline hiện tại

| ID | Status | Cách triển khai hiện tại | Lý do có căn cứ và hệ quả | Nguồn |
|---|---|---|---|---|
| D01 | CURRENT_BASELINE | Demo học thuật, binary dataset-label classification | Schema/model chỉ hỗ trợ nhãn 0/1; score_is_calibrated=false. Không diễn giải thành chẩn đoán/type bệnh | README; core/features.py; services/dl_service.py; keras_dl_service.py |
| D02 | CURRENT_BASELINE | Coordinator gọi Agent object đồng bộ, tuần tự | Code kiểm soát thứ tự, validation trước inference, partial/skipped khi lỗi; không có yêu cầu phân tán được xác nhận | coordinator/coordinator_agent.py::ORDER/run/_invoke |
| D03 | CURRENT_BASELINE | Dùng AgentMessage và request_id chung | Theo dõi cùng lượt, identity/provenance và tách kết quả; contract runtime được Coordinator kiểm tra một phần | core/contracts.py; Coordinator._invoke |
| D04 | CURRENT_BASELINE | Giữ prediction, flags, evidence, report riêng | Không biến luật/tri thức thành prediction giả hoặc trộn semantics | Coordinator.finish trong run; explanation/report_builder.py |
| D05 | CURRENT_BASELINE | Chọn sklearn/Keras qua cấu hình, không fallback tự động | Code yêu cầu model được chọn hoạt động; tránh che lỗi bằng backend khác. Đổi env cần restart | services/dl_service.py; README phần rollback |
| D06 | CURRENT_BASELINE | Artifact local đáng tin, schema/path/hash checks, lazy load | Code kiểm tra tương thích và thay đổi artifact; hash không chứng minh artifact từ nguồn đáng tin. Không load model ngoài nguồn người dùng tin cậy | dl_service.py::_read_and_verify; keras_dl_service.py::_read_and_verify/_load |
| D07 | CURRENT_BASELINE | Giữ status manifest Keras EXPERIMENT_ONLY_NOT_INTEGRATED | Service cố ý tương thích format experiment DL-K1; runtime đã tích hợp qua facade, không sửa status để suy luận trạng thái mới | keras_dl_service.py; training/keras_dlk1.py |
| D08 | CURRENT_BASELINE | Neo4j retrieval deterministic, extractive; Explanation template | Chỉ dùng Fact có evidence/source, không tạo claim ngoài bằng chứng. Không có LLM/embedding trong runtime | knowledge_service.py; explanation/report_builder.py |
| D09 | CURRENT_BASELINE | JSON curated sinh seed Cypher; runtime đọc Neo4j | Build script kiểm tra parity; JSON OfflineRepo phục vụ evaluation, không là fallback DB lúc runtime | scripts/build_kg_seed.py; neo4j_service.py; scripts/faq_knowledge_p0.py |
| D10 | CURRENT_BASELINE | Audit whitelist metadata trong SQLite | Docstring/schema/record loại patient values, câu hỏi và report khỏi persistence; response không nằm trong phạm vi bảo đảm đó | monitoring/audit_repository.py |
| D11 | CURRENT_BASELINE | Giữ legacy endpoints và trace | Comment routes nêu tương thích UI/tests: workflow 4 bước, report 5 bước; assess full 6 bước và audit lỗi trả 503 | api/routes.py; Coordinator.run_full_with_monitoring |
| D12 | CURRENT_BASELINE | JSON ensure_ascii=True, Vite proxy local | Comment nêu tương thích Windows PowerShell 5.1; proxy tránh cần thay CORS khi local dev | app.py::create_app; frontend/vite.config.js |
| D13 | CURRENT_BASELINE | RL optional, chưa triển khai | Catalog ghi optional và status not_implemented; chưa có class/simulation | core/registry.py; api/routes.py::agents_status |

Đường dẫn backend trong bảng rút gọn tương đối với `backend/`, trừ frontend/README được ghi riêng. Chi tiết hợp đồng và cách thực hiện chỉ ghi ở ARCHITECTURE/AGENT_MAP, không lặp tại đây.

## Định hướng chưa chốt phương án kỹ thuật

| ID | Status | Nội dung | Căn cứ / giới hạn |
|---|---|---|---|
| D14 | PROPOSED | Phát triển ExplanationAgent có LLM và trải nghiệm hội thoại theo ROADMAP | Người dùng cung cấp định hướng trong phiên tinh chỉnh 23/12/2026; chưa chọn kiến trúc, provider/model, contract hoặc yêu cầu triển khai ngay. Chi tiết mục tiêu chỉ ghi tại ROADMAP. |

D14 chưa thay thế D08: D08 mô tả runtime baseline; D14 mô tả hướng phát triển. Duy trì an toàn y khoa là định hướng người dùng yêu cầu, nhưng cơ chế thực hiện mới chưa được chốt.

## Chưa có quyết định/xác nhận

- UI tiếp tục dùng report legacy hay chuyển assess; audit lỗi nên có cùng HTTP policy cho cả hai không?
- Có cần audit knowledge-only, persist lỗi Monitoring hoặc retention tự động không? Hiện chưa triển khai.
- Có yêu cầu auth, deployment production, xử lý đồng thời hoặc lưu hồ sơ bệnh nhân không?
- Có cần calibration/external validation hoặc mục tiêu recall cụ thể không? Không tự đặt tiêu chí nghiệm thu y khoa.
- Với định hướng LLM/hội thoại đã được người dùng nêu: chọn provider/model, vị trí orchestration, intent routing, conversation state/retention, contract và kiểm chứng grounding/an toàn như thế nào? Chưa có phương án được chấp thuận. Vector retrieval và RL vẫn chưa có yêu cầu triển khai.
- PDF giảng viên chính thức, tiêu chí nghiệm thu và quy trình phase/ZIP cũ có còn ràng buộc không? Docs cũ trỏ `references/project_architecture_multiagent_diabet_v1.pdf`; phiên này chưa kiểm tra nội dung hoặc vị trí thực tế của PDF.

Đề xuất ưu tiên nằm ở [ROADMAP](ROADMAP.md). Không diễn giải câu hỏi mở thành yêu cầu phát triển đã được duyệt.

