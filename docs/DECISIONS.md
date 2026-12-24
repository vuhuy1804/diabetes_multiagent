# Quyết định kỹ thuật và vấn đề mở

## Original messages revision — 24/12/2026

**USER-APPROVED DESIGN trong yêu cầu revision:** original accepted user messages giữ nguyên văn ở local UI/persistent history; external provider sanitization là boundary xử lý riêng. Thay sanitized-history/fictional-checkbox/RAM-display design trước đây. Local text có thể chứa thông tin cá nhân, không anonymized/encrypted; không suy local storage là external consent. `synthetic_data_only=false` được lưu local nhưng privacy_hold chặn grant/provider; workspace/ownership/audit giữ nguyên. Internal aliases/roles vẫn phục vụ subject isolation, local label metadata tách medical Markdown. Trạng thái triển khai **OFFLINE VERIFIED**, chưa user/runtime/live/clinical/deployment ACCEPTED. Legacy aliases không reconstruct; không schema/production migration. [Lý do, evidence và giới hạn](PREDEPLOYMENT_CONVERSATION_HOTFIX.md).

## Phase5.2C.2A —24/12/2026

- ACCEPTED SCOPE theo prompt C.2A: final read-only preflight cho một Aura Free hiện có, local recovery artifacts/static review/offline tests. Không approval database writes/C.2B/rollback. User không Docker/paid/upgrade/additional instance/infrastructure; không tiếp tục đề xuất hoặc tự cài.
- CURRENT_BASELINE: CLI thêm mandatory approved manifest file/hash cho online batch modes; exact full-plan comparison trước connection. Read-only preflight exact allowlist + explicit read tx + counters và before/after snapshot comparison. Source/operations của candidate giữ nguyên.
- Readiness assessment: READY_FOR_CONTROLLED_DEPLOYMENT_APPROVAL_WITH_LIMITATIONS theo rubric C.2A; đây là technical recommendation để user xem xét, không gán ACCEPTED deployment/clinical design. C.1 thiếu real transaction/rollback/restore vẫn ghi NOT RUN; ACCOUNT_CAPABILITY_UNVERIFIED không chuyển thành PASS. [Evidence/risk/commands](PHASE52C2A_FINAL_PREFLIGHT.md).
- User decision pending: controlled C.2B với exact hash/target/batch/maintenance và acceptance residual risks; rollback approval riêng. Giữ0 writes/Gemini trong C.2A, Phase5.1 live BLOCKED503.

Các mốc C.1 bên dưới là lịch sử trước prompt mới.

## Phase5.2C.1 —24/12/2026

- ACCEPTED SCOPE theo prompt C.1: knowledge validation/pre-deployment hardening/tooling/offline tests; không approval apply/rollback Aura, C.2 hoặc5.3.
- CURRENT_BASELINE: candidate v2 tách v1; conservative applicability; lossless shared serializer; approved hash/target/batch-bound migration, exact pre/post checks, explicit transaction/no retry và journal/tombstone. Exclusive maintenance cần thiết vì anchor lock chỉ phối hợp giữa các tool invocation.
- PARTIAL: actual read-only export/offline/mock checks đã có; real isolated transaction/restore/account snapshot capability và user deployment review chưa hoàn tất. Không gán ACCEPTED cho technical design hoặc clinical validation.
- UNCHANGED: ADA2027 SOURCE_VERIFICATION_BLOCKED; Phase5.1 live BLOCKED503;0 Gemini/0 Aura writes. [Review/readiness](PHASE52C1_PREDEPLOYMENT_REVIEW.md).

Các trạng thái A/B dưới là lịch sử, không phải quyền deployment hiện tại.

## Phase5.2 —24/12/2026: trạng thái quyết định

- IMPLEMENTED/OFFLINE TESTED, chưa user accepted: giữ lexical retrieval/budget, thêm optional scoped metadata/context theo fixtures age/symptom/test; fail closed với metadata lỗi. Overlay tách khỏi baseline/Aura; old FactIDs/text/source snapshots giữ nguyên.
- SOURCE_VERIFICATION_BLOCKED: formal ADA2027 không đọc được toàn văn; proposal UNVERIFIED không vào loaded facts. Không thay bằng snippet/NIDDK2022. Sáu trang chính thức đã đọc cho verified subset, chưa medical expert validation.
- PROPOSED/PENDING APPROVAL: C additive writer/version marker/transaction/batch ownership/rollback; rehearsal hiện chỉ RAM. Không coi metadata là patient eligibility hoặc guidance Hoa Kỳ là quy định Việt Nam.
- UNCHANGED: Phase5.1 live BLOCKED503; Composer/LLM/history/API/DL/rule/seed/TLS/config và budgets giữ.0 Gemini/0 Aura writes phiên5.2.

[Căn cứ schema/nguồn/tests và trade-offs](KNOWLEDGE_COVERAGE_PHASE52.md). Các mốc bên dưới là lịch sử, không tự nâng thành acceptance cho candidate mới.

**Controlled live5.1 —23/12/2026:** user ACCEPTED offline technical implementation và cấp evaluation cap7 generation/7 count,0 retry, current Free Tier/no-billing confirmation. Kết quả LIVE ACCEPTANCE BLOCKED: actual1/1, first generation verified503/UNAVAILABLE, T2–T7 NOT RUN; safe fallback không đồng nghĩa live LLM quality acceptance. Nguyên nhân sâu hơn và các provider errors manual cũ vẫn UNKNOWN. Chỉ thay evaluation harness/dispatch/tests/docs; production design không đổi. Ledger đã chạy không resume; bước tiếp theo cần quyền mới. [Evidence/handoff](DEVELOPMENT_STATUS.md#phase51-controlled-live-acceptance--23122026).

**Phase5.1 —23/12/2026:** user chấp thuận scope final response quality/composition, không phải phê duyệt live calls hoặc academic acceptance. CURRENT_BASELINE: deterministic plan/composer thuộc Explanation flow, schema provider giữ, không thêm Agent/call; dedup chỉ exact/audited equivalence và giữ different citations/qualifiers. Trade-off: giữ đoạn gần nghĩa khi không chứng minh an toàn, chưa arbitrary semantic dedup/entailment. Segment origins tính từ provenance sau composition. Manual fallback4.7 là user-reported; live provider unavailable nguyên nhân UNKNOWN nếu thiếu diagnostics. Xem [handoff](DEVELOPMENT_STATUS.md#phase51--final-response-quality); không tự Phase5.2.

**Final refinement —23/12/2026:** user đã giao triển khai quality refinement (scope approved), không đồng nghĩa nghiệm thu live. CURRENT_BASELINE: knowledge-needs routing, evidence-aware clinical fallback/completeness, bounded canonical grounding, perspective trong state JSON tương thích cũ và content_origin/trace metadata; giữ SQLite schema/repository/API/adapter/budgets.367 backend,50 KG+16 TLS,72 frontend,17 browser/build PASS;0 Gemini. Trade-off: không arbitrary semantic paraphrase, không bù age-screening knowledge gap bằng fact không liên quan. Chi tiết/evidence ở [handoff](DEVELOPMENT_STATUS.md#phase47-final-quality-refinement--23122026); live acceptance chưa verified, không tự gán ACCEPTED cho lựa chọn mới. Mốc352/15 bên dưới giữ lịch sử.

Cập nhật implementation Aura TLS — 23/12/2026, HEAD `75e3da3`: người dùng đã duyệt shared process-scoped Certifi bootstrap (D30). Fresh driver/auth/RETURN1/type2, evaluation preflight và actual backend Chat API PASS; **NEO4J CONNECTIVITY RESTORED** trong môi trường đã kiểm tra. Task này 0 Gemini; G4.6 live quality chưa hoàn tất. Xem [DEVELOPMENT_STATUS](DEVELOPMENT_STATUS.md).

## Trạng thái quyết định

Phiên Phase4.7 đã được người dùng giao triển khai đầy đủ (D32); current offline result352/16/72/15 PASS không phải live quality acceptance. Implementation details D33 là CURRENT_BASELINE, không gán ACCEPTED cho lựa chọn kỹ thuật chưa được review riêng.

| Status | Ý nghĩa / căn cứ cần có |
|---|---|
| ACCEPTED | Quyết định kỹ thuật đã được người dùng chấp thuận rõ ràng; ghi phạm vi và nguồn xác nhận. |
| CURRENT_BASELINE | Cách triển khai được ghi nhận hiện tại, chưa có bằng chứng người dùng chấp thuận như quyết định kiến trúc. Có thể cải tiến theo yêu cầu. |
| PROPOSED | Đề xuất hoặc hướng thiết kế chưa được chấp thuận thành phương án kỹ thuật/triển khai. |
| SUPERSEDED | Quyết định đã được thay thế; giữ lịch sử và trỏ quyết định thay thế có căn cứ. |

D14–D19 có căn cứ ACCEPTED từ yêu cầu Giai đoạn 2 của người dùng, với thay đổi provider ở D18. Các baseline D01–D13 không tự đổi trạng thái chỉ vì code mới tồn tại; chưa mục baseline nào bị SUPERSEDED bởi foundation.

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
| D08 | CURRENT_BASELINE | Neo4j retrieval deterministic, extractive; Explanation template | Đã đối chiếu lại trong Giai đoạn 1: chưa có LLM/embedding runtime. Thiết kế mới giữ nhánh legacy này; chưa SUPERSEDED | knowledge_service.py; agents/explanation_agent.py; explanation/report_builder.py |
| D09 | CURRENT_BASELINE | JSON curated sinh seed Cypher; runtime đọc Neo4j | Build script kiểm tra parity; JSON OfflineRepo phục vụ evaluation, không là fallback DB lúc runtime | scripts/build_kg_seed.py; neo4j_service.py; scripts/faq_knowledge_p0.py |
| D10 | CURRENT_BASELINE | Audit whitelist metadata trong SQLite | Docstring/schema/record loại patient values, câu hỏi và report khỏi persistence; response không nằm trong phạm vi bảo đảm đó | monitoring/audit_repository.py |
| D11 | CURRENT_BASELINE | Giữ legacy endpoints và trace | Comment routes nêu tương thích UI/tests: workflow 4 bước, report 5 bước; assess full 6 bước và audit lỗi trả 503 | api/routes.py; Coordinator.run_full_with_monitoring |
| D12 | CURRENT_BASELINE | JSON ensure_ascii=True, Vite proxy local | Comment nêu tương thích Windows PowerShell 5.1; proxy tránh cần thay CORS khi local dev | app.py::create_app; frontend/vite.config.js |
| D13 | CURRENT_BASELINE | RL optional, chưa triển khai | Catalog ghi optional và status not_implemented; chưa có class/simulation | core/registry.py; api/routes.py::agents_status |

Đường dẫn backend trong bảng rút gọn tương đối với `backend/`, trừ frontend/README được ghi riêng. Chi tiết hợp đồng và cách thực hiện chỉ ghi ở ARCHITECTURE/AGENT_MAP, không lặp tại đây.

## Thiết kế hội thoại đã được chấp thuận

| ID | Status | Nội dung | Căn cứ / giới hạn |
|---|---|---|---|
| D14 | ACCEPTED | Thiết kế hội thoại/LLM và phân kỳ 2–5 | Prompt Giai đoạn 2 duyệt thiết kế; prompt Giai đoạn 4 chấp thuận backend và giao React, dừng sau UI trước Giai đoạn 5/full live integration. |
| D15 | ACCEPTED | Mở rộng Coordinator.run_chat và Explanation.respond_chat, giữ legacy | Đã có code/mock integration Giai đoạn 3; cùng class Coordinator và Agent objects, không broker/orchestrator mới hoặc đổi report/audit policy. |
| D16 | ACCEPTED | In-memory một process, limits/capability/revision/idempotency/provenance | Đã nối HTTP lifecycle và subject/confirmation qua Chat API; state mất khi restart, không multi-worker/patient DB. |
| D17 | ACCEPTED | Hybrid routing, safety deterministic ưu tiên, structured plan allowlist | Đã triển khai intent/query resolution, plan không thực thi method/sửa features; chung TurnBudget tối đa hai generation/turn, no retry, có app quotas. |
| D18 | ACCEPTED | Gemini Developer API, gemini-3.5-flash-lite, SDK 1.56.0 | Lượt follow-up bổ sung PASS với 253 input/75 output/328 total; đủ ba smoke cases tích lũy. Giữ timeout 12 giây/no-retry/config; không suy full live chat/Free Tier/production stability từ smoke. |
| D19 | ACCEPTED | Backend grounding/degraded/consent, không thêm nội dung vào audit/log | Đã nối safety/grounding/fallback/consent vào chat; frontend consent/metadata UI có ở Giai đoạn 4. Không tools hoặc LLM sửa kết quả; schema/ID/text checks không là kiểm định lâm sàng. |
| D20 | ACCEPTED | Không trì hoãn phát triển Giai đoạn 3 chỉ vì live follow-up bị provider 503 | Nguồn: prompt “HOÀN TẤT LIVE SMOKE TEST VÀ TRIỂN KHAI GIAI ĐOẠN 3”. Nếu 503 tiếp thì BLOCKED_EXTERNAL, phát triển bằng mock và giữ live follow-up bắt buộc Giai đoạn 5. Thực tế lượt bổ sung đã PASS; không dùng quyết định này để bỏ qua lỗi source/config không an toàn. |
| D21 | SUPERSEDED | Baseline G3 whole-excerpt grounding và extraction bảo thủ | Thay phần whole-excerpt-only/extraction trong phạm vi G4.5 theo D25–D26; giữ exact Agent summary, provenance, synthetic-only consent và giới hạn medical safety. Không xoá evidence/heuristic G3 khỏi lịch sử. |
| D22 | ACCEPTED | Giai đoạn 4 thay knowledge UI bằng chat, giữ report và không gọi Gemini thật | Prompt “TRIỂN KHAI GIAI ĐOẠN 4 — REACT MULTI-AGENT CHAT INTERFACE”, chấp thuận Giai đoạn 3; memory-only, consent mặc định tắt, retry/reset/revision, nguồn/trace/patient/confirmation thật và dừng cho người dùng kiểm tra UI. |
| D23 | CURRENT_BASELINE | External store thuần JS + React, react-markdown/GFM và Playwright/Edge mock | Lựa chọn triển khai trong phạm vi đã giao: immutable receipt, synchronous busy guard, validate metadata, native reset dialog, HTTPS source URL allowlist. Không đổi version dependency cũ; tên/component granularity không là quyết định được duyệt riêng. |
| D24 | CURRENT_BASELINE | Bổ sung confirmation.expires_at_utc ổn định, giữ monotonic authority | Fix backend tối thiểu cần cho UI xác nhận hết hạn; nonce bind/consume/TTL không đổi. Có regression UTC và suite backend; UI phụ thuộc clock local, server kiểm tra cuối. |
| D25 | ACCEPTED | Giai đoạn 4.5 phân tích/tái hiện rồi cải thiện chất lượng hội thoại | Prompt G4.5 cho phép trong kiến trúc hiện tại: natural factual extraction/provenance, objective/follow-up, selective KG, generation có giá trị mới, content-aware grounding/partial filtering và trace thật. Không đổi provider/model/SDK/budget, không live calls hoặc G5. |
| D26 | CURRENT_BASELINE | Typed observations/objective, bounded paraphrase và final-method metadata | Lựa chọn code G4.5: symptoms/test/family tách DL features, history selection, bỏ fallback echo target; canonical equivalence giữ số/phủ định/modality/dấu câu; lọc từng segment, generation_filtered/template_echo dùng warnings sẵn có, không đổi public API. Không coi lexical checks là semantic/clinical proof hoặc chất lượng LLM thật. |
| D27 | ACCEPTED | G4.6 response optimization và live cap toàn giai đoạn | Prompt G4.6 cho diagnostics synthetic-only, completeness/fallback/relevance/real-Flask trace và tối đa8 generation +8 count kể cả failed, no retry/đổi provider/model/SDK/timeout/budget/.env; dừng khi provider không thể tiếp tục. Đã dừng1+1 ở503; không tự dùng7+7 còn lại. |
| D28 | CURRENT_BASELINE | Evaluation ContextVar + final supplementation + retrieved/used separation | Implementation trong phạm vi G4.6: không production logs/audit/HTTP diagnostics, reason codes từng segment, heuristic topical selection không entailment, server append guidance không thêm generation; framework/API giữ nguyên. Real-Flask browser PASS không giải thích chắc lỗi trace manual; live quality vẫn BLOCKED. |
| D29 | ACCEPTED | Tiếp tục G4.6 bằng đợt evaluation mới, preflight trước Gemini | Prompt “TIẾP TỤC GIAI ĐOẠN 4.6 — LIVE CONVERSATION QUALITY EVALUATION” cấp8 generation/8 count mới, ưu tiên A, B đúng wording mới; giữ artifact cũ, chỉ sửa harness nhỏ, dừng nếu Neo4j chưa ready, không đổi logic chính/G4.7/G5. Vòng2 dừng0+0 ở TLS preflight, không dùng ngân sách cũ hoặc giả đã chạy scenarios. |
| D30 | ACCEPTED | Shared process-scoped Certifi TLS bootstrap cho backend/evaluation/Neo4j tools | Nguồn: prompt “IMPLEMENTATION TASK — NEO4J AURA TLS FIX & SHARED RUNTIME BOOTSTRAP”, 23/12/2026, thay proposal evaluation-only bằng helper chung. Chỉ installed CA bundle, biến Process + child, khôi phục finally, giữ+s/CERT_REQUIRED/hostname; không .env/system store/dependencies/Agent changes, chỉ read-only verification và0 Gemini. Đã triển khai/kiểm chứng, xem handoff; không cấp quyền live quality/G5. |
| D31 | CURRENT_BASELINE | Custom CA được ưu tiên; Certifi override phải tường minh | Ba launcher mặc định `-TlsPolicy Preserve`: giữ và validate SSL_CERT_FILE có giá trị, dùng certifi.where() khi unset/rỗng. CA custom không hợp lệ thì fail fast; `-TlsPolicy Certifi` mới chủ động thay custom trong thời gian Action và restore giá trị cũ. Đây là lựa chọn triển khai trong phạm vi D30, không gán thêm quyết định ACCEPTED. |
| D32 | ACCEPTED | Scope Phase4.7: current intent/context/completeness, privacy-safe synthetic references, default AI local demo và persistent history/management UI | Nguồn: prompt “DEVELOPMENT TASK — PHASE4.7”,23/12/2026. User yêu cầu bỏ checkbox lặp lại và phân biệt demo authorization/explicit consent, backend/privacy/safety gates giữ; persistent state/history, CRUD/restore/ownership và offline scenarios A–L.0 Gemini, không đổi .env/dependencies/model/budget/TLS/legacy report, không G5. Đây là phê duyệt phạm vi triển khai, không tự gán user nghiệm thu chất lượng/live. |
| D33 | CURRENT_BASELINE | SQLite chat riêng + local workspace capability và single-writer atomic turns | `outputs/chat_history.sqlite3`, schema user_version1/lazy empty-DB migration, hashed capabilities/receipts, current session rotation, nonce chỉ RAM, workspace key trong localStorage tối thiểu. Gate loopback, no public listing; default CHAT_LOCAL_DEMO chỉ local. Writes serialized qua SQLite transaction (có409 busy), reads consistent snapshots, reject quota không auto-delete. Không migration audit/RAM cũ, không production auth/encryption/secure erase; xem architecture cho API/limitations. |

D14–D29 không thay thế D08 cho legacy: report vẫn template, KG retrieval vẫn extractive; chỉ chat dùng generation/degraded mới. D18 thay đề xuất OpenAI chưa triển khai. Contracts ở ARCHITECTURE, evidence ở DEVELOPMENT_STATUS. G4.6 offline PASS/live hoặc preflight BLOCKED không là quality acceptance/G5.

Điều chỉnh diagnostic theo yêu cầu live lần 2: giữ public LLMError.code/string, thêm `.diagnostics` internal whitelist; không persist body/headers/key/history hoặc mở audit whitelist. Phân biệt category invalid_request/service_unavailable/sdk_error thay vì suy root cause từ provider_unavailable. Đây là thay đổi kỹ thuật tối thiểu trong phạm vi người dùng cho phép, không tự coi là một quyết định kiến trúc mới đã được duyệt riêng. Cơ chế đã có mock tests và HTTP 503 thực tế tại follow-up; không gán ngược status cho lỗi lần 1.

## Chưa có quyết định/xác nhận

- Giai đoạn 4 giữ report legacy theo yêu cầu; nếu sau này chuyển assess thì cần giao phạm vi mới, kể cả audit failure policy.
- Có cần audit knowledge-only, persist lỗi Monitoring hoặc retention tự động không? Hiện chưa triển khai.
- Có yêu cầu auth, deployment production, xử lý đồng thời hoặc lưu hồ sơ bệnh nhân không?
- Có cần calibration/external validation hoặc mục tiêu recall cụ thể không? Không tự đặt tiêu chí nghiệm thu y khoa.
- G4.6 live đã được cấp và dừng đúng sau503, cần provider/KG khả dụng cùng quyền mới trước evaluation tiếp; không tự dùng cap còn lại. Full5-turn/manual clinical/full integration G5 chưa hoàn tất; không suy tier/billing/ổn định từ smoke cũ.
- PDF giảng viên chính thức, tiêu chí nghiệm thu và quy trình phase/ZIP cũ có còn ràng buộc không? Docs cũ trỏ `references/project_architecture_multiagent_diabet_v1.pdf`; phiên này chưa kiểm tra nội dung hoặc vị trí thực tế của PDF.

Đề xuất ưu tiên nằm ở [ROADMAP](ROADMAP.md). Không diễn giải câu hỏi mở thành yêu cầu phát triển đã được duyệt.

