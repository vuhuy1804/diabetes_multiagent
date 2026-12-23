# Lộ trình và ưu tiên

Cập nhật tiếp tục G4.6 — 23/12/2026: evaluation vòng2 dừng ở Neo4j TLS preflight (certificate verify code19), **0 generation/0 count**, cả8 lượt NOT RUN. Vòng1 1+1/503 và các checks cũ được giữ riêng. Trong vòng2: backend302 PASS trước patch cuối, nhóm harness cuối13 PASS, actual-Flask browser1 PASS; không sửa runtime frontend/logic chat. NOT READY FOR PHASE5. Bằng chứng: [DEVELOPMENT_STATUS](DEVELOPMENT_STATUS.md).

## Yêu cầu đã xác nhận trong nhiệm vụ này

- Prompt Giai đoạn 3 cho backend và riêng 1 generation/1 count follow-up; lượt đó đã PASS, giữ lịch sử lỗi. Prompt Giai đoạn 4 chấp thuận backend và giao React chat, giữ report mode, consent/retry/reset/confirmation/metadata thật, mock checks và dừng cho người dùng kiểm tra UI. Không thêm live calls, billing, OpenAI hoặc tự làm Giai đoạn 5.
- Prompt Giai đoạn 4.5 giao root-cause trước khi sửa, dùng 5-turn manual evidence và A–I scenarios; cải tiến trong kiến trúc hiện tại, giữ safety/emergency/grounding/confirmation, không đổi provider/SDK/model/budget hoặc live calls. Không coi HTTP/schema PASS là conversation quality acceptance.
- Prompt G4.6 giao response diagnostics/completeness/fallback/relevance/real-Flask trace và cap live8+8 toàn giai đoạn, dừng khi provider lỗi. Đã dừng đúng1+1 ở503, không retry/dùng cap còn lại. Không suy token usage hoặc origin lượt cuối manual thiếu metadata.
- Prompt tiếp tục G4.6 cấp đợt mới8+8, Neo4j preflight bắt buộc và không refactor logic. Vòng2 dừng0+0 ở TLS, không sửa graph/TLS policy hoặc tự sang G4.7/G5; nguyên nhân ở CA/proxy/server hay riêng Codex chưa xác minh.
- AGENTS.md ngắn, đọc context theo nhiệm vụ, source phân xử khác biệt.
- Phân biệt implemented/tested/proposed; không suy diễn thông tin chưa kiểm chứng.

## Định hướng được repository ghi nhận

Roadmap trước chia Phase 0 nền tảng, 1 DL, 2 Neo4j, 3 Patient Data, 4 Rules, 5 Coordinator, 6 Explanation, 7 React, 8 Monitoring/Evaluation, 9 RL tùy chọn. Source đã có các phần 0–8, thêm DL-K1/K2/K3 và retrieval v2; số phase không phải bằng chứng nghiệm thu.

Bản roadmap trước ghi ngày 12/11/2026: Phase 0–5 được người học xác nhận PASS (Phase 5: 120/120 tests), Phase 6 bàn giao bản vá chờ 180 tests, Phase 7 chưa triển khai. Đây là ghi nhận lịch sử từ tài liệu cũ, không phải kết quả hiện tại hay xác nhận trong phiên này. Quy trình ZIP và xác nhận từng phase là lịch sử; chưa xác minh còn áp dụng cho công việc sau.

## Đề xuất theo ưu tiên

| Ưu tiên | Công việc đề xuất | Điều kiện đánh giá hoàn thành |
|---|---|---|
| P0 | Xác minh môi trường Python, artifacts và Neo4j máy demo | Backend tests, inference thật hai backend, live KG, assess/audit thành công; không chỉ health ready |
| P0 | Xác minh availability và kiểm tra lại chất lượng G4.6 | Provider503/Neo4j unavailable đang chặn live; cần dependency khả dụng và đợt được cấp quyền mới trước live multi-turn/manual review. Không tự seed/đổi provider hoặc dùng7+7 cap còn lại |
| P1 | Đánh giá full Monitoring | Evaluation kiểm tra 6 bước, audit_recorded, lỗi lưu trữ, không lộ dữ liệu |
| P1 | Đồng bộ comment/README module/tên test lỗi thời | Mô tả khớp implementation, không đổi contract chỉ để khớp tài liệu cũ |
| P1 | Rà thông điệp UI khi tích hợp thật Giai đoạn 5 | Chat đã có error/degraded mapping; report RequestError nhận mode, cần đối chiếu dependency thật khi được phép |
| P1 | Làm rõ readiness/audit/retention | Tách ý nghĩa liveness với inference thực; chốt nhu cầu theo dõi Monitoring và retention tự động |
| P2 | Đánh giá model sâu hơn | Recall/F1 từng lớp, calibration, subgroup/external validation; không suy thành kết quả lâm sàng |
| P2 | Đánh giá retrieval ngoài fixture | Câu hỏi mới/compound/OOD, parity offline/live, giới hạn pool Fact và nguồn |
| P2 | Thống nhất giới hạn Fact nếu mở rộng API | Service 8 và Report 6 có contract chung, test biên cấu hình mới |
| Theo phạm vi | Chuẩn bị triển khai ngoài demo | Chốt auth/quyền truy cập/deployment/CORS/concurrency/lưu trữ trước khi xây |
| Tùy chọn | RL trong synthetic simulation | Chỉ bắt đầu khi có yêu cầu cụ thể; không nối vào quyết định điều trị |

LLM/hội thoại đã có thiết kế được duyệt và foundation có code bên dưới. Vector search, message broker, microservices và patient database nằm ngoài phạm vi nhiệm vụ.

## Nhiệm vụ phát triển hội thoại/LLM của người dùng

Nguồn ban đầu: yêu cầu tinh chỉnh Project Context ngày 23/12/2026. Yêu cầu đính kèm trong phiên Giai đoạn 1 cùng ngày đã chuyển định hướng thành nhiệm vụ phát triển GlycoMAS từ hỏi đáp/báo cáo đơn lượt thành hệ đa Agent hỗ trợ hội thoại linh hoạt.

1. Tích hợp LLM vào `ExplanationAgent`.
2. Hỗ trợ hội thoại nhiều lượt và conversation context.
3. Nhận diện mục đích câu hỏi của người dùng.
4. Chủ động hỏi bổ sung khi thiếu thông tin cần thiết.
5. Kết hợp tri thức Neo4j, DL Prediction và Rule-Based khi phù hợp với mục đích và dữ liệu hiện có.
6. Sinh câu trả lời tự nhiên, linh hoạt, có căn cứ.
7. Duy trì cơ chế kiểm soát an toàn y khoa.
8. Cải tiến frontend theo hướng hội thoại.

Thiết kế/điều chỉnh ở [CHAT_LLM_DESIGN](CHAT_LLM_DESIGN.md), được duyệt từ Giai đoạn 2; backend Giai đoạn 3 đã được người dùng chấp thuận và React Giai đoạn 4 đã triển khai. Quyết định gating/UI xem [DECISIONS](DECISIONS.md), D20–D24. Chờ người dùng trực tiếp kiểm tra UI.

| Giai đoạn nhiệm vụ mới | Tiến độ tại phiên 23/12/2026 | Bước tiếp theo |
|---|---|---|
| 1 — Phân tích và thiết kế | Hoàn tất, người dùng duyệt trong prompt Giai đoạn 2; provider đổi Gemini | Giữ lịch sử baseline `5a58a48` |
| 2 — Conversation foundation và LLMService | Foundation được chấp thuận; ba live smoke cases PASS tích lũy sau lượt follow-up bổ sung | Giữ lịch sử 503, không suy Free Tier/full integration/clinical validation |
| 3 — Multi-Agent chat workflow | Người dùng chấp thuận trong prompt Giai đoạn 4; 263 tests ở phiên trước, 264 backend regression PASS sau fix UTC tối thiểu | Giữ contract/bằng chứng, chưa full live integration |
| 4 — React Chat Interface | Hoàn tất code và 61 helper/controller + 16 browser mock tests/build PASS; report tương thích | Dừng cho người dùng kiểm tra UI; chưa tự gán nghiệm thu |
| 4.5 — Chất lượng hội thoại | Root-cause/mock reproduction và cải tiến đã có code; 290 backend gồm 26 quality + 61 helpers + 18 browser tests/build PASS | Người dùng thử lại; trace-only-marker chưa tái hiện, chưa biết raw Gemini output của manual cũ hoặc live quality sau sửa |
| 4.6 — Response grounding/live quality | Diagnostics/completeness/source usage/fallback và actual-Flask browser đã có code; 301 backend/61 frontend/18 mock browser/1 Flask browser/build PASS; A1 live BLOCKED503/KG unavailable,7 lượt NOT RUN | Dừng cho người dùng kiểm tra. Chưa đủ evidence tiến G5; cần live review sau availability recovery/quyền mới |
| 4.6 tiếp tục — Evaluation vòng2 | Chỉ bổ sung harness/preflight; TLS verification BLOCKED,0+0 API requests, A1–A5/B1–B3 NOT RUN; old evidence/.env unchanged | Local preflight để đối chiếu certificate trust/kết nối bảo mật; chưa đủ Scenario A/live quality, không G4.7/G5 |
| 5 — Tích hợp và hoàn thiện | Chưa thực hiện | Chỉ sau khi được giao: synthetic live UI–Flask–Gemini/KG/DL, regression/failure/privacy/content review, token/latency/memory và manual acceptance |

Các giai đoạn này độc lập số Phase lịch sử. Phiên Giai đoạn 3 chỉ dùng 1/1 generation + 1/1 count (PASS). Phiên Giai đoạn 4 không live calls, chỉ thêm frontend và UTC confirmation deadline tối thiểu; mock backend chặn network/SQLite tạm, browser mock toàn bộ API. Không train/seed/purge/đổi SDK/model/timeout/.env. Chưa full backend suite hoặc full live end-to-end, clinical safety/production stability/billing verification. Không gán ngược 503 cho lỗi opaque lần 1; hạn chế extraction/PII/grounding vẫn cần đánh giá khi Giai đoạn 5 được giao.

Phiên G4.5 không gọi Gemini thật; đề xuất A+B8+8 đã được cấp trong G4.6. Đã dừng1+1 ở503; usage UNKNOWN, còn lại NOT RUN. Cap còn lại không được dùng sau điều kiện dừng, không tự coi G5 PASS. Heuristic observations/canonical paraphrase/topical selection vẫn bảo thủ, không có semantic entailment/clinical proof; cần live/manual review khi có quyền mới và dependency sẵn sàng.
