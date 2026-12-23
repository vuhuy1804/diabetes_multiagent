# Lộ trình và ưu tiên

Cập nhật 23/12/2026. Đề xuất dưới đây chưa phải yêu cầu được phép triển khai. Bằng chứng hiện trạng: [DEVELOPMENT_STATUS](DEVELOPMENT_STATUS.md).

## Yêu cầu đã xác nhận trong nhiệm vụ này

- Phiên tinh chỉnh chỉ đọc/chỉnh Markdown hiện có liên quan; không phân tích lại repository, sửa source/dependencies/DB, tạo context mới, chạy lại toàn bộ test hoặc commit/push.
- AGENTS.md ngắn, đọc context theo nhiệm vụ, source phân xử khác biệt.
- Phân biệt implemented/tested/proposed; không suy diễn thông tin chưa kiểm chứng.

## Định hướng được repository ghi nhận

Roadmap trước chia Phase 0 nền tảng, 1 DL, 2 Neo4j, 3 Patient Data, 4 Rules, 5 Coordinator, 6 Explanation, 7 React, 8 Monitoring/Evaluation, 9 RL tùy chọn. Source đã có các phần 0–8, thêm DL-K1/K2/K3 và retrieval v2; số phase không phải bằng chứng nghiệm thu.

Bản roadmap trước ghi ngày 12/11/2026: Phase 0–5 được người học xác nhận PASS (Phase 5: 120/120 tests), Phase 6 bàn giao bản vá chờ 180 tests, Phase 7 chưa triển khai. Đây là ghi nhận lịch sử từ tài liệu cũ, không phải kết quả hiện tại hay xác nhận trong phiên này. Quy trình ZIP và xác nhận từng phase là lịch sử; chưa xác minh còn áp dụng cho công việc sau.

## Đề xuất theo ưu tiên

| Ưu tiên | Công việc đề xuất | Điều kiện đánh giá hoàn thành |
|---|---|---|
| P0 | Xác minh môi trường Python, artifacts và Neo4j máy demo | Backend tests, inference thật hai backend, live KG, assess/audit thành công; không chỉ health ready |
| P0 | Chốt UI dùng legacy report hay full assess | Quyết định trace và chính sách audit lỗi; nếu đổi thì đồng bộ UI/API smoke/tests |
| P1 | Đánh giá full Monitoring | Evaluation kiểm tra 6 bước, audit_recorded, lỗi lưu trữ, không lộ dữ liệu |
| P1 | Đồng bộ comment/README module/tên test lỗi thời | Mô tả khớp implementation, không đổi contract chỉ để khớp tài liệu cũ |
| P1 | Sửa thông điệp lỗi knowledge UI | Truyền mode vào RequestError, kiểm tra khi KG lỗi |
| P1 | Làm rõ readiness/audit/retention | Tách ý nghĩa liveness với inference thực; chốt nhu cầu theo dõi Monitoring và retention tự động |
| P2 | Đánh giá model sâu hơn | Recall/F1 từng lớp, calibration, subgroup/external validation; không suy thành kết quả lâm sàng |
| P2 | Đánh giá retrieval ngoài fixture | Câu hỏi mới/compound/OOD, parity offline/live, giới hạn pool Fact và nguồn |
| P2 | Thống nhất giới hạn Fact nếu mở rộng API | Service 8 và Report 6 có contract chung, test biên cấu hình mới |
| Theo phạm vi | Chuẩn bị triển khai ngoài demo | Chốt auth/quyền truy cập/deployment/CORS/concurrency/lưu trữ trước khi xây |
| Tùy chọn | RL trong synthetic simulation | Chỉ bắt đầu khi có yêu cầu cụ thể; không nối vào quyết định điều trị |

LLM trong ExplanationAgent và hội thoại là định hướng do người dùng cung cấp bên dưới, chưa phải yêu cầu triển khai ngay. Vector search, message broker, microservices và patient database chưa được xác nhận là yêu cầu; không tự thêm chỉ vì tên project có Multi-Agent.

## Định hướng phát triển tiếp theo của người dùng

Nguồn: yêu cầu tinh chỉnh Project Context ngày 23/12/2026. Mục tiêu là phát triển GlycoMAS từ hỏi đáp/báo cáo đơn lượt thành hệ đa Agent hỗ trợ hội thoại linh hoạt.

1. Tích hợp LLM vào `ExplanationAgent`.
2. Hỗ trợ hội thoại nhiều lượt và conversation context.
3. Nhận diện mục đích câu hỏi của người dùng.
4. Chủ động hỏi bổ sung khi thiếu thông tin cần thiết.
5. Kết hợp tri thức Neo4j, DL Prediction và Rule-Based khi phù hợp với mục đích và dữ liệu hiện có.
6. Sinh câu trả lời tự nhiên, linh hoạt, có căn cứ.
7. Duy trì cơ chế kiểm soát an toàn y khoa.
8. Cải tiến frontend theo hướng hội thoại.

Đây là **định hướng phát triển**, chưa phải yêu cầu triển khai ngay, thứ tự triển khai đã chốt hoặc phương án kiến trúc được chấp thuận. Chưa chọn provider/model LLM, cơ chế conversation state/retention, intent routing, API contract hay cách kiểm chứng grounding/an toàn. Khi có nhiệm vụ triển khai, cần phân tích và trình bày phương án cho thay đổi kiến trúc lớn trước khi thực hiện; không coi baseline hiện tại là ràng buộc bất biến. Trạng thái quyết định liên quan xem [DECISIONS](DECISIONS.md).
