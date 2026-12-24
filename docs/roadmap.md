# Lộ trình và ưu tiên

## Mốc original messages revision — 24/12/2026

**REVISION COMPLETE — OFFLINE VERIFIED:** original user messages giữ nguyên văn từ submission đến SQLite/History API/reload/resume; thay RAM-display workaround. User review UI runtime/naturalness còn chờ; không mở thêm development task. Phase5.1 live BLOCKED_HTTP503 giữ nguyên, candidate vẫn offline; C.2B NOT APPROVED/NOT EXECUTED, không Phase5.3. Trước future deployment vẫn cần review source/config drift và recovery constraints; không dùng C.2A hashes lịch sử làm current acceptance. [Báo cáo/handoff](PREDEPLOYMENT_CONVERSATION_HOTFIX.md).

## Current — Phase5.2C.2A,24/12/2026

**READY_FOR_CONTROLLED_DEPLOYMENT_APPROVAL_WITH_LIMITATIONS.** Read-only Aura exact baseline/fresh logical export/manifest-bound dry-run PASS; CLI manifest integrity fix đã verified,426 backend/46 targeted/16 TLS PASS.0 Aura writes/0 Gemini. [Report/risks/commands](PHASE52C2A_FINAL_PREFLIGHT.md).

Next action chỉ thuộc user: xét controlled C.2B approval theo exact source/candidate/manifest/target/batch, maintenance và residual risk/recovery acceptance. Real transaction/rollback/restore và account snapshot chưa verified; rollback approval riêng. Một Aura Free, không Docker/paid/additional instance/infrastructure. Nếu không chấp nhận limits, giữ candidate offline và chỉ xem Phase5.3 sau scope/approval riêng; không tự chuyển phase. Phase5.1 live BLOCKED503 giữ nguyên. Các mốc C.1 bên dưới là lịch sử.

## Current — Phase5.2C.1,24/12/2026

**PARTIAL — ADDITIONAL_VERIFICATION_REQUIRED.** Candidate/applicability/migration/parity implemented/offline/mock verified; actual read-only baseline export PASS.424 backend/55 KG/16 TLS/seed PASS. [Readiness/nguồn/blockers/commands](PHASE52C1_PREDEPLOYMENT_REVIEW.md).

Next action: user review C.1; xác định isolated target và account recovery capability, hoàn tất real transaction/restore checks trước khi xét C.2 approval theo exact hash/target/batch. Chưa có quyền deployment/C.2/5.3; không tự retry Gemini hoặc tạo task phát triển giả định. Các mốc A/B dưới là lịch sử. Phase5.1 live BLOCKED503 giữ nguyên.

## Current — Phase5.2A/B,24/12/2026

Audit A hoàn tất; B verified-source subset và offline candidate đã triển khai/kiểm thử, **overall PARTIAL** vì formal ADA2027 source gate và raw retrieval relevance. [Coverage/evaluation/giới hạn](KNOWLEDGE_COVERAGE_PHASE52.md). Candidate37/151/33 chưa là Aura hiện tại35/137/29. Phase5.1 live vẫn BLOCKED503.

Next action thuộc user review: xử lý/chấp thuận giới hạn nguồn/metrics và review candidate/manifest/hash; chỉ sau phê duyệt mới mở C additive writer/transaction/preconditions/rollback. Chưa có quyền C/5.3; không tự retry Gemini, seed hay đổi budget. Các giới hạn scope5.1 bên dưới là lịch sử trước task5.2 được giao.

**Controlled live acceptance5.1 —23/12/2026: BLOCKED**, offline technical implementation đã được user chấp thuận. Preflight PASS, T1 actual generation HTTP503/UNAVAILABLE; dừng sau1 generation/1 count,0 retry, T2–T7 NOT RUN. Không có Gemini candidate/useful synthesis evidence. Next action: chờ user duyệt điều tra availability hoặc một đợt evaluation mới; không tự dùng6/6 dư, đổi model/SDK/budget hay implement5.2. [Handoff](DEVELOPMENT_STATUS.md#phase51-controlled-live-acceptance--23122026); các đề xuất live cũ phía dưới là lịch sử, không phải quyền retry hiện tại.

**Current Phase5.1 —23/12/2026:** triển khai final response planning/composition, ordering/dedup/final provenance trong phạm vi user giao, không tiếp tục mở rộng4.7. Offline results/rubric ở [handoff](DEVELOPMENT_STATUS.md#phase51--final-response-quality). Manual fallback4.7 do user xác nhận, live Gemini synthesis/quality còn hạn chế; academic acceptance pending. Next action: review14 final responses (fallback/mock), đề xuất live7 generation/7 count chỉ sau quyền riêng/ledger mới. Không tự Phase5.2; age-screening KG gap để xét sau, không seed trong phiên này. Các dòng “không Phase5” phía dưới là ràng buộc lịch sử của phiên4.7, không phủ nhận scope5.1 mới.

**Mốc mới nhất — Phase4.7 FINAL QUALITY REFINEMENT,23/12/2026:** implementation/offline verified,367 core backend +50 KG +16 TLS,72 frontend,17 Edge browser/build PASS.0 Gemini. Knowledge-needs routing/clinical completeness/fallback/perspective/context/trace đã triển khai; rubric còn PARTIAL về naturalness và age-related usefulness vì knowledge gap, không live acceptance. Next action chỉ review transcript; live đề xuất tối đa7 generation/7 count sau quyền riêng, ledger mới, không retry tự động. Không Phase4.8/5. Các mốc/counts/đề xuất6+6 bên dưới là lịch sử trước refinement. [Handoff](DEVELOPMENT_STATUS.md#phase47-final-quality-refinement--23122026).

**Current Phase4.7 — IMPLEMENTATION COMPLETE / OFFLINE VERIFIED (23/12/2026):** current-intent/context switching, privacy-safe synthetic references, definition/comparison completeness và persistent history/sidebar/Settings đã triển khai.352 backend,16 TLS,72 frontend,15 browser và build PASS;0 Gemini generation/count. Gemini live quality/Phase4.6 live vẫn chưa verified; không G5. Contracts ở architecture, evidence/handoff ở DEVELOPMENT_STATUS.

Next action: người dùng review/manual synthetic demo; chỉ đề xuất một đợt live mới tối đa6 generation/6 count nếu được phê duyệt riêng, dùng ledger/evidence mới và giữ per-turn budgets hiện tại. Chưa chạy, không resume ledger Phase4.6 hoặc dùng budget cũ.

Cập nhật implementation Aura TLS — 23/12/2026: D30 đã được duyệt; shared bootstrap cho backend/evaluation/Neo4j tools đã triển khai. **NEO4J CONNECTIVITY RESTORED** qua fresh driver/auth/query/type2, evaluation preflight và actual backend Chat API;16 bootstrap tests +303 backend regression PASS,0 Gemini. G4.6 live quality vẫn chưa hoàn tất, NOT READY FOR PHASE5. Bằng chứng: [DEVELOPMENT_STATUS](DEVELOPMENT_STATUS.md).

Phiên LLM runtime activation tiếp theo: nhiều backend Windows cùng port làm HTTP tiếp tục gặp instance disabled; đã restart theo duyệt, một listener/enabled metadata PASS, thêm port guard và phân biệt warning reasons. **LLM RUNTIME ACTIVATION FIXED — OFFLINE VERIFIED** (314 backend/16 TLS/61 frontend/build PASS); **LIVE GEMINI GENERATION NOT VERIFIED**,0 generation/count. Không tự mở live evaluation/budget mới hoặc sang G5; xem handoff.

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
| P0 | Chờ phạm vi/request budget mới để tiếp tục G4.6 live quality | D30 shared TLS bootstrap đã triển khai và read-only verification PASS. Không tự resume ledger cũ, gọi Gemini, seed/đổi provider hoặc sang G4.7/G5; Neo4j PASS không chứng minh chất lượng live conversation |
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
