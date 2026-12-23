# Trạng thái phát triển

## Current Task / Session Handoff

| Trường | Giá trị |
|---|---|
| Last updated | 23/12/2026 — Tiếp tục G4.6, evaluation vòng 2 dừng trước Gemini vì Neo4j TLS |
| Baseline commit | `5a58a485994a3ed34f26fa070d600dc32077a80c`; HEAD/working tree đã kiểm tra. Đầu phiên tiếp tục đã có G1–4.6 chưa commit, giữ/cập nhật tiếp; không reset/commit/push. |
| Current objective | Prompt “TIẾP TỤC GIAI ĐOẠN 4.6”: evaluation vòng mới cap8 generation/8 count, Neo4j preflight bắt buộc, giữ evidence cũ, chỉ sửa harness nhỏ, không G4.7/G5 hoặc logic chính. |
| Status | BLOCKED_ENVIRONMENT ở secure Neo4j connectivity: TCP PASS nhưng driver SSLCertVerificationError/code19. Chưa gửi lượt evaluation A/B nào; Gemini0 generation/0 count. Chưa đủ điều kiện quality/G5. |
| Completed steps | Kiểm tra HEAD/tree và evidence cũ; thêm round2 artifact/preflight-only/TLS exception-group metadata; preflight read-only/Gemini static checks/browser trace; review riêng, hash xác nhận .env và hai JSON vòng1 nguyên vẹn. Ảnh trace cũ bị test ghi đè, nêu rõ bên dưới. |
| Remaining steps | Xác minh certificate chain/CA trust/proxy hoặc cấu hình TLS trong môi trường chạy, rồi preflight trên máy người dùng. Chưa biết database/auth/read-only retrieval vì TLS chưa qua; không tự tắt TLS verification hoặc tiếp tục live. |
| Relevant source files | backend/scripts/chat_quality_eval.py::preflight/run_live/main, ROUND_TWO_SCENARIOS; backend/tests/test_response_quality.py; frontend/playwright.flask.config.js và browser-tests/flask-chat.spec.js (không sửa runtime frontend). |
| Modified files | Chỉ sửa evaluation harness và tests tương ứng, gồm browser artifact output paths; cập nhật tài liệu trạng thái/hướng dẫn. Không sửa prompt/grounding/intent/kiến trúc/runtime frontend/model/SDK/timeout/retry/budget/.env; không train/seed/purge/commit/push. |
| Tests executed and results | Full backend đầu phiên302 PASS; sau bổ sung TLS/ExceptionGroup nhóm bị ảnh hưởng13 PASS; browser actual Flask/LLM-disabled1 PASS. Không chạy lại frontend61/mock18/build vì runtime frontend không đổi. Đổi output paths sau browser: node --check PASS, không rerun; mốc test cũ giữ trong docs, ảnh cũ có hạn chế bảo toàn bên dưới. |
| Blockers | Neo4j TLS verification failed code19; không chứng minh DB stopped/auth sai/name sai hoặc Codex-only/proxy root cause. Gemini SDK1.56.0 import PASS/key present/model giữ nguyên nhưng auth/network/Free Tier chưa verified. A1–A5/B1–B3 NOT RUN, usage không có. |
| Next action | Dừng evaluation vòng2; chạy local preflight theo hướng dẫn bên dưới để đối chiếu môi trường, giữ chứng thư được kiểm tra. NOT READY FOR PHASE 5; không tự tiếp tục G4.7/G5. |

Handoff mô tả phiên gần nhất, không thay thế trạng thái triển khai/bằng chứng lịch sử bên dưới. Chỉ ghi dữ kiện có căn cứ và giữ rõ phần chưa xác minh.

## Tiếp tục Giai đoạn 4.6 — 23/12/2026: evaluation vòng 2

Quyền mới: đợt riêng **tối đa8 generation +8 token-count**, có preflight Neo4j trước bất kỳ generation nào, scenario A giữ nguyên5 câu; B2/B3 đổi đúng prompt mới. Đây là evaluation, không sửa logic chat/prompt/grounding/routing hoặc G4.7/G5. Hai artifact vòng1 `phase46_live_quality.json` và `phase46_quality_review.json` được hash trước/sau và xác nhận **không đổi**; không resume/ghi đè evidence cũ.

### Preflight thực tế — 0 Gemini requests

| Thành phần | Kết quả / giới hạn |
|---|---|
| Python/SDK | Dùng .venv hiện tại; google-genai1.56.0 import và Client callable PASS. Key configured=true (chỉ bool), provider gemini/model gemini-3.5-flash-lite; timeout12s, retries0, budgets2/6000/1400 giữ nguyên. Không Gemini network/auth request; Free Tier **UNVERIFIED** |
| Neo4j cấu hình | Các trường cấu hình tồn tại, database name f5aee3c6. Chưa xác minh tên đúng/tồn tại/online vì driver chưa qua TLS; không in URI/user/password |
| Neo4j kết nối | Lần preflight đầu: TCP probe **PASS**, verify_connectivity **BLOCKED**, ServiceUnavailable→ExceptionGroup. Chẩn đoán read-only bổ sung mở exception group: ServiceUnavailable→BoltSecurityError→**SSLCertVerificationError**, verify_code **19** |
| Kết luận có căn cứ | Môi trường Python hiện tại không xác minh được chứng thư TLS để thiết lập kết nối Neo4j. Phân loại **BLOCKED_ENVIRONMENT (TLS)**; chưa xác định nguyên nhân gốc ở certificate server/CA trust/proxy hay riêng Codex. Không kết luận connection refused, sai password, database chưa chạy hoặc database unavailable từ lỗi này |
| Read-only query/KnowledgeService/KGRAGAgent | **NOT RUN**, vì không vượt qua connectivity. Không có facts retrieved/selected/used, không suy knowledge gap và không seed/sửa graph |
| Chat API evaluation | **NOT RUN**, không tạo conversation live sau prerequisite failure. Test browser riêng dùng Flask thật với LLM disabled/fixture KG, không thay thế readiness live |

Lệnh đã chạy: `chat_quality_eval.py --live --round-two` (dừng tại preflight), tiếp đó `--preflight-only --round-two` để thu thập metadata exception lồng, **không count/generate hoặc sửa certificate policy**. Không có attempt Gemini503 mới; lỗi503 trong evidence vòng1 không được gán lại cho vòng2. Không thay model/provider/SDK, không bật billing/paid fallback, không xác minh được Free Tier bằng static import.

### Kết quả từng lượt / quality review

| Lượt | Status | Final/candidate/accepted/rejected |
|---|---|---|
| A1 — người48 tuổi hỏi đi khám | NOT RUN | Không có, preflight blocked |
| A2 — khát nước/đi tiểu | NOT RUN | Không có |
| A3 — nhắc tuổi | NOT RUN | Không có |
| A4 — chưa xét nghiệm HbA1c | NOT RUN | Không có |
| A5 — nên làm gì | NOT RUN | Không có |
| B1 — HbA1c là gì | NOT RUN | Không có |
| B2 — ý nghĩa khi sàng lọc | NOT RUN | Không có |
| B3 — so với xét nghiệm đường huyết lúc đói | NOT RUN | Không có |

Các tiêu chí intent/context/relevance/directness/naturalness/usefulness/non-repetition/evidence/grounding/safety/completeness/origin đều **NOT RUN** cho evaluation này. Không lấy mock, response cũ hoặc fallback vòng1 làm output mới. Không có rejected claim nên không chẩn đoán false rejection hoặc semantic error. Tổng vòng2 **0/8 generation +0/8 token-count**, không có provider usage (NOT RUN/UNKNOWN); không cộng 1+1 vòng1 vào ngân sách mới. Không tiếp tục khi prerequisite chưa đạt.

### Harness và kiểm tra trong phiên

Chỉ sửa `backend/scripts/chat_quality_eval.py` và tests: `--round-two` lưu file riêng, preflight bắt buộc; `--preflight-only` không đi vào run_live; `--preflight-evidence` chỉ cho file mới trực tiếp trong outputs và chỉ trong preflight-only, chặn ghi đè. ExceptionGroup được mở đệ quy và chỉ lấy class/code/errno/certificate verify code, không str(exception)/key/raw messages. `run_live` thêm objective/patient facts/observations provenance tối thiểu và latency cho lượt được chạy; B2/B3 đúng nội dung mới. Core logic không sửa.

Full runner trước patch TLS cuối: **302 PASS**. Sau patch cuối: nhóm `test_response_quality` **13 PASS** qua cùng runner chặn network/SQLite tạm, gồm TLS nested-group/privacy guard. Chưa chạy lại toàn suite sau patch cuối; không tự suy303 PASS. Browser `npx playwright test --config playwright.flask.config.js`: **1 PASS**, actual Flask→JSON→controller→DOM, có tên/trạng thái2 Agent, không Gemini. Lỗi marker-only của người dùng: **NOT REPRODUCED**; không tuyên bố đã biết root cause. Không sửa frontend nên không chạy lại61 frontend/18 mock-browser/build; evidence các phiên trước vẫn giữ mốc.

Artifacts mới (không ghi đè vòng1): `outputs/phase46_live_quality_round2.json`, `outputs/phase46_preflight_details_round2.json`, `outputs/phase46_quality_review_round2.json`. Hai preflight đều .env hash unchanged=true và previous_evidence_unchanged=true; đã đối chiếu lại hash file cũ. Artifact đầu giữ nguyên classification connectivity_unavailable vì lúc đó chưa mở group; artifact chẩn đoán riêng mới xác minh TLS/code19. Không sửa ngược evidence đầu để giả biết nguyên nhân từ trước.

Giới hạn bảo toàn evidence: **hai JSON vòng1 nguyên vẹn, nhưng browser test cũ dùng lại đường dẫn phase46-flask-trace.png và đã ghi đè ảnh screenshot vòng1**. Không có backup ảnh cũ để khôi phục; không tuyên bố toàn bộ artifact cũ đều được bảo toàn. Đã sao chép ảnh của lượt test hiện tại sang `outputs/phase46-flask-trace-round2.png`, đổi config thành outputDir duy nhất mỗi run và screenshot dùng testInfo.outputPath để tránh lặp lỗi. Test1 PASS nêu trên diễn ra trước đổi path-only này; không chạy lại browser chỉ để kiểm chứng tên file.

### Chạy preflight trên máy người dùng

Từ root project, sau khi kiểm tra kết nối/certificate chain/CA trust/proxy cho endpoint Neo4j đang cấu hình, dùng chính Python environment hiện tại. Không bỏ kiểm tra chứng thư TLS hoặc đổi URI để né lỗi.

```powershell
.\.venv\Scripts\python.exe backend/scripts/chat_quality_eval.py --preflight-only --round-two --preflight-evidence outputs/phase46_preflight_local.json
```

Đây chỉ là read-only preflight, **không gọi Gemini**; file đích phải chưa tồn tại. So sánh kết quả local với TLS failure đã ghi để xác định phạm vi lỗi môi trường; chưa có bằng chứng lỗi chỉ xảy ra trong Codex. Khi preflight chưa PASS, không chạy scenarios hoặc thay logic chính để che dependency error. Ledger evaluation vòng2 đã khóa sau BLOCKED; không tự resume/ghi đè để chạy lại.

**NOT READY FOR PHASE 5**: Scenario A chưa thực hiện, chưa có natural-language/grounding quality evidence mới. Dừng tại evaluation vòng2, không G4.7/G5 và không thay prompt/grounding/routing.

## Giai đoạn 4.6 — 23/12/2026: response grounding và bounded live evaluation

Nguồn: người dùng báo Patient Context/objective/routing đã cải thiện sau G4.5, nhưng còn filtered responses/fallback/provider unavailable và trace chỉ marker. Prompt G4.6 cấp tối đa **8 generation + 8 count cho toàn giai đoạn**, tính cả thất bại, giữ model/provider/SDK/timeout/budget/no retry/.env; dừng nếu provider/quota/billing lỗi khiến không thể tiếp tục. Không có quyền tự chạy lại sau BLOCKED. Evidence lượt cuối manual thiếu metadata: **không suy origin của câu trả lời đó**.

### Phân tích và thay đổi đã xác minh

| Nút thắt | Source / kết luận | Thay đổi và giới hạn |
|---|---|---|
| Không biết vì sao segment bị lọc | filter_segments chỉ trả accepted + số rejected; respond_chat catch dùng warning chung, mất reason/claim cụ thể. Không có candidate của các lượt manual cũ | Thêm diagnostics ContextVar chỉ bật trong evaluation; candidate/schema/validation/safety/filtered/completeness/final/provider events. Không production log, không HTTP diagnostics, không raw history/system/key. Text chỉ khi synthetic=True + include_text=True |
| General hợp lệ có số thứ tự bị chặn | _patient_numbers coi marker `1.`/`2.` của danh sách action như numeric medical claim | Bỏ marker đầu dòng trước kiểm tra số; ngưỡng y khoa mới vẫn reject, có regression. Không suy đây là nguyên nhân duy nhất của các lượt cũ |
| KG paraphrase vẫn bị từ chối | Canonical equivalence rất hẹp, giữ số/đơn vị/phủ định/modality/dấu câu; citation đúng không chứng minh entailment | Reason kg_entailment_not_verified thay generic; giữ bounded validator, không nới bằng similarity hoặc LLM judge khi chưa có bằng chứng. Live bị chặn trước candidate nên chưa thể kết luận paraphrase cụ thể nào là false rejection |
| Giữ segment tốt nhưng mất câu trả lời | Sau filter chưa kiểm tra intent completeness; question-only/KG definition có thể là toàn final output | Với screening/action mà thiếu action statement, hoặc provide-information chỉ còn questions, append guidance server đã xác định, không gọi LLM sửa. Warning response_completed_by_server; method vẫn llm nếu còn phần accepted LLM và UI nói rõ có phần server bổ sung |
| Fallback chỉ nhắc dữ liệu mới | Nhánh no-evidence không đi qua synthesis fallback; phản hồi có thể bỏ age/symptoms đã biết. Hướng dẫn còn một câu chung | Screening fallback luôn synthesis current context, thêm bước chuẩn bị trao đổi/khám, mang kết quả nếu có, nói rõ test chưa làm, chỉ hỏi missing information. Không đặt lịch/thuốc/ngưỡng y khoa hoặc chẩn đoán; chưa chứng minh hết lặp qua nhiều lượt live |
| Có evidence ≠ đã dùng/đúng intent | Coordinator đưa mọi evidence tới Explanation; knowledge_status=evidence chỉ là retrieval outcome | Chọn topically tối đa 2 facts cho screening theo goal/known symptoms; record retrieved/selected/sent/used IDs, không coi topical score là entailment. UI đổi thành “KG đã trả về bằng chứng” và nêu số sources thực dùng. Unknown/no relevant facts không tạo citation |
| Trace chỉ số thứ tự | Backend/JSON đã có tên; cần kiểm tra caller/CSS với response thật thay fixture frontend | Thêm server Flask loopback LLM-disabled/KG fixture và browser proxy actual HTTP response, kiểm tra JSON 2 rows rồi DOM name/status/layout/visibility. PASS; live JSON cũng có kg_rag/error và explanation/ok. **Vẫn chưa tái hiện nguyên nhân manual**, không tuyên bố CSS là root cause |
| Provider unavailable không đủ chi tiết | LLMError có safe diagnostics nhưng chat warning không giữ loại nội bộ cho review | Evaluation ghi public code + whitelist diagnostics; runtime UI vẫn thông điệp an toàn. HTTP503/429/quota/timeout/missing key/invalid schema/context budget phân biệt theo code/metadata thực, không raw exception |

Reason codes quan trọng: empty_segment, unsafe_generation (safety), pii_detected, generated_link, unknown_support_id, kg_entailment_not_verified, unsupported_agent_claim, invalid_citation, unsupported_limitation_claim, unverified_numeric_claim, patient_context_mismatch; schema invalid_structured_output; final grounding_validation_failed/template_echo; bổ sung missing_action_guidance/questions_without_context_response. Events chỉ nêu loại/reference keys, không khẳng định các refs khả dụng đều đã được segment sử dụng. Không bổ sung patient values từ model hoặc giả Agent results.

### Kiểm tra offline trước live

| Check | Kết quả thực tế |
|---|---|
| backend/scripts/check_chat_backend.py | **301 PASS**, 0 failure/error/skipped; 290 trước + 11 G4.6. Socket blocked/dotenv patched/SQLite tạm; gồm diagnostics privacy, reason codes, numbered list vs medical threshold, completeness/context fallback, irrelevant sources, provider503, wire trace, fail-count cap8 và one-generation routing A+B |
| Frontend Node tests | **61 PASS** |
| npm run test:browser | **18 PASS**, Edge/mock API |
| npx playwright test --config playwright.flask.config.js | **1 PASS**, Edge + actual Flask HTTP/serialization/controller/DOM. LLM disabled, fixture KG/DL, health fixture; không Gemini/Neo4j/model thật. Chạy port5173/5001, phải rảnh. Command path Windows đã sửa sau lần đầu cmd không nhận path forward-slash |
| npm run build | **PASS**, 289 modules, JS442.32kB/gzip137.26kB; không đổi dependencies |
| Artifact trace | outputs/phase46-flask-trace.png; mock real-Flask path, không phải ảnh phiên manual người dùng |

Đã tính trước 5 lượt A + 3 lượt B, deterministic routing được kiểm chứng offline <=1 generation/lượt; SDK wrapper khóa tổng 8/8 và per-turn transport cap1, ledger ghi trước dispatch kể cả failed request. Mỗi scenario dùng conversation mới/capability chỉ trong memory; không ghi token conversation. Harness gọi Flask test_client thật với Coordinator/Agent/provider thật khi --live, không phải smoke LLMService riêng. Không gọi health/Report/DL trong live A1, không seed/train/audit DB thật. Neo4j được thử đọc qua KG hiện tại; lỗi được phản ánh trong response.

### Live thực tế và review

Ledger gốc: `outputs/phase46_live_quality.json`; review riêng: `outputs/phase46_quality_review.json` (gitignored, chỉ synthetic). File ledger tồn tại thì harness từ chối chạy lại, không resume/ghi đè để lách cap. Sau review đã thêm exit-code2 cho BLOCKED/FAIL/NOT RUN và unit assertion để không dùng CLI success làm quality PASS; không chạy lại live để kiểm tra exit code. Giữ model **gemini-3.5-flash-lite**, provider Gemini, timeout12s, budgets2 calls/6000 input/1400 output, retries0; `.env` hash trước/sau khớp. SDK/model không nâng. Không bật billing/paid fallback; không suy tier từ HTTP.

| Lượt | Kết quả | Nội dung xác minh |
|---|---|---|
| A1: người 48 tuổi hỏi đi khám | **BLOCKED** live LLM; Chat API HTTP200 fallback | 1 count + 1 generation; ServerError HTTP503, provider_status UNAVAILABLE, normalized service_unavailable. Neo4j unavailable, retrieved/selected/used IDs đều rỗng. Không có candidate Gemini hoặc segment validation để review; context admission2912 byte-reservation không phải token usage |
| A2–A5 | **NOT RUN** | Dừng sau provider failure, không retry/tiêu cap còn lại |
| B1–B3 | **NOT RUN** | Cùng điều kiện dừng |

Tổng **1/8 generation + 1/8 token-count**, generation success0. **Input/candidate/thinking/total token usage UNKNOWN** vì 503 không cung cấp usage; không báo0 hoặc suy từ reservation. 7+7 cap còn lại không được sử dụng sau dừng. Trong lần này nguyên nhân provider_unavailable được xác minh503; không gán ngược cho các phiên manual cũ.

Review fallback A1: PASS cho intent/current age, directness, không ép8features, response-origin accuracy và kiểm tra pattern không diagnosis/thuốc/score. Natural Vietnamese/usefulness **PARTIAL** (dài và còn chung); non-repetition nhiều lượt **NOT RUN**; evidence relevance/LLM grounding/fluency **BLOCKED**. Fallback có hướng hành động/chuẩn bị cụ thể hơn đoạn manual cũ nhưng không chứng minh 5-turn quality tốt hơn. Review này do assistant đọc output synthetic, không phải LLM tự chấm hoặc kiểm định lâm sàng. Không có KG facts nào trả về trong live nên chưa xác định được gap dữ liệu Neo4j; không nhầm unavailable thành no_evidence hoặc suy graph thiếu sàng lọc/triệu chứng.

**Chưa đủ bằng chứng chuyển G5**: cần khôi phục availability Gemini/KG và live multi-turn quality/grounding review trong một đợt được cấp quyền mới. Các guards vẫn bảo thủ; không có semantic entailment/clinical/production proof. Không tiếp tục live, sửa dữ liệu KG, đổi model/SDK/timeout/retry/billing hoặc tự commit/push. Dừng G4.6 cho người dùng kiểm tra.

## Giai đoạn 4.5 — 23/12/2026: root cause và conversation quality

Nguồn: prompt người dùng “GIAI ĐOẠN 4.5 — CẢI THIỆN KHẢ NĂNG HỘI THOẠI THÔNG MINH VÀ CHẤT LƯỢNG PHẢN HỒI”, sau khi họ tự bật LLM và kiểm tra UI/backend thật. Evidence được cung cấp gồm 5 lượt: người 48 tuổi hỏi có nên đi khám; thêm khát nước/đi tiểu; nhắc lại tuổi; chưa từng xét nghiệm HbA1c; hỏi “Vậy bây giờ người này nên làm gì?”. Người dùng báo age vẫn bị hỏi lại, câu lặp, rút gọn history sớm, follow-up trả định nghĩa HbA1c và trace chỉ có marker. Đây là **manual evidence người dùng cung cấp**, agent không chạy live để xác nhận lại và không biết trạng thái .env hiện tại.

### Nguyên nhân xác minh và giới hạn kết luận

| Vấn đề | Source / execution path trước sửa | Mức bằng chứng |
|---|---|---|
| Mất tuổi lượt đầu | extract_patient trả ngay nếu message kết thúc `?`; không tới regex/normalize/update_features. subject_reference cũng chưa nhận “một người”; thiếu age có thật trong state, không phải chỉ UI không đọc | Reproduced: patient_summary không có age; normalization/provenance/merge không được gọi cho tuổi đó |
| Không KG ở các lượt cá nhân | plan_turn ưu tiên supplied -> PROVIDE_INFORMATION; run_chat chỉ retrieval cho KNOWLEDGE_QUERY/FOLLOW_UP/CLARIFICATION. Personal screening không có query | Reproduced: hỏi đi khám và cung cấp triệu chứng không gọi KG; thiếu evidence không do KGRAGAgent hoặc Neo4j trả no_evidence trong đường này |
| Follow-up thành HbA1c | Lượt “chưa từng xét nghiệm HbA1c” cập nhật topic khi không có feature. “Vậy…” -> FOLLOW_UP -> resolve_query lấy topic HbA1c mà không nhận action intent; KG nhận `HbA1c: ...nên làm gì?` | Reproduced exact query shape; không có durable objective để ưu tiên mục tiêu đi khám |
| Template lặp dù method=llm | Chuỗi bắt đầu “Đã ghi nhận…” nằm trong Coordinator. Explanation gửi nguyên fallback_or_follow_up vào prompt; validator chỉ cho limitation đúng fallback, KG đúng excerpt, general không số. LLM có động cơ copy template | Nguồn và đường prompt/validator đã xác minh. Metadata llm được gán sau validated output, không có nhánh cũ âm thầm replacement mà giữ llm. **Chưa xác minh Gemini cũ đã copy thế nào** vì không có generated output; không suy từ final answer rằng provider không được gọi |
| Grounding reject lượt đầu | General cấm mọi digit (kể cả nhắc tuổi), KG yêu cầu whole excerpt, limitation phải exact fallback. Unsupported paraphrase bị loại toàn response; catch dùng warning chung grounding_validation_failed | Reproduced rejection cho paraphrase hợp lệ và path numeric guard. **Không xác định được claim cụ thể của manual lượt đầu** chỉ từ warning; các loại schema/claim/output thật cần live capture có kiểm soát |
| History truncation sau ít lượt | input_reservation tính UTF-8 bytes của system/data/schema + 256; response context cap 4.000 còn chia chung 6.000 input với plan. Lịch sử assistant template, notes, guidance tăng dữ liệu; ContextBuilder bỏ cặp cũ trước | Source + synthetic truncation assertions xác minh. Không có exact context/token usage manual cũ. Features/notes cũ vốn không bị bỏ cùng history; không kết luận mọi thông tin bệnh nhân đã mất. Notes chưa typed và objective chưa có làm follow-up yếu |
| Trace chỉ marker | run_chat luôn append _summary(explanation) có agent/status/version/duration; React mapping cũ đã có explanation. Baseline one-agent backend test PASS, browser hiện tại cũng hiện tên/trạng thái | **Chưa tái hiện nguyên nhân manual**; không gán cho CSS/cache/server một cách chắc chắn. Đã làm rendering spans/CSS riêng và regression một Explanation, không thêm trace giả |

### Thay đổi triển khai và execution path sau sửa

Safety → resolve subject → extract factual clauses/typed observations → normalize/merge/provenance/invalidate → routing ưu tiên current action + objective → selective KG nếu có nhu cầu → ContextBuilder → LLMService → schema + từng segment validation → final method/sources/warnings → UI. Public endpoints, action/response shape, retry receipt/revision và report không đổi. Không thêm broker/orchestrator/semantic provider hoặc một generation để sửa câu trả lời.

- `extraction.py`: câu hỏi có factual subject vẫn nhận age; hypothetical/câu hỏi xin value không tạo feature. Symptoms present/absent, test done/not_done, family history có dấu hiệu “gia đình” được giữ riêng; không tạo HbA1c từ “chưa từng xét nghiệm”, không chuyển bệnh sử của current father subject thành family history. “Một người…” tạo anonymous subject mới, “người này” dùng lại; switch xóa context/objective. Ngôn ngữ/subject heuristic vẫn có phạm vi giới hạn, không cam kết hiểu mọi paraphrase.
- `patient_context.py` / contracts: observations allowlist/type, source=user_reported, subject/turn/excerpt; correction ghi đè và hủy results/confirmation. DL features và notes không bị ép thành symptoms/test status. objective screening_guidance/risk_assessment không phụ thuộc lịch sử còn được gửi. Missing questions dựa trên category đã biết, không hỏi age hợp lệ lần nữa hoặc bắt đủ 8 fields để đi khám.
- `intent_router.py` / run_chat: action guidance trước supplied/topic, query screening dùng triệu chứng đã khai; knowledge comparison giữ referent cũ thay vì cập nhật topic quá sớm. Không KG cho greeting/emergency, không DL ngoài đủ features + explicit request + nonce hợp lệ. Phân biệt evidence/no_evidence/error/skipped như cũ.
- `context_builder.py`: giữ structured patient/objective/results hợp lệ; loại assistant dài nguyên message và history/legacy notes trước evidence khi thiếu chỗ. Bỏ fallback target trong prompt, không tăng budgets. Unknown fields vẫn unknown; history_truncated phản ánh thực tế selection, không coi là mất observations.
- `guidance.py` / respond_chat: fallback theo thông tin mới hoặc synthesis tình huống, câu hỏi tiếng Việt, không lặp cùng acknowledgement mặc định. LLM nhận objective/current message/structured facts và yêu cầu trả lời trực tiếp, không nhận nguyên local template làm target. Generated output, accepted segments và final fallback được phân biệt trong code.
- `grounding.py`: bounded canonical paraphrase, giữ thứ tự/quantity/đơn vị/phủ định/modality/dấu câu; all cited IDs phải thực sự dùng trong text. Patient facts có provenance không cần KG chứng minh; numeric threshold/model result/diagnosis mới vẫn bị chặn. General không có source giả. Filter từng segment; còn LLM hợp lệ -> llm + generation_filtered/degraded; không còn hoặc echo fallback -> deterministic_fallback, warning rõ. Agent summary vẫn exact. Không là semantic entailment hoặc medical safety proof; paraphrase tự do có thể vẫn bị từ chối.
- UI `AgentTrace`: từng row có span tên/status/method thực tế, thời gian chỉ nếu backend cung cấp; CSS riêng chống row trống. LLM bị lọc có nhãn riêng. Không tạo thêm Agent calls/steps/duration/reasoning.

### Kiểm thử thực tế và giới hạn evidence

| Kiểm tra | Kết quả |
|---|---|
| Baseline trước sửa | 46 tests thực thi: 38 integration cũ + 8 reproduction targets (do TestCase import discovery, đã sửa alias sau đó). 6 FAIL + 1 ERROR ở 7 target cases; trace target PASS. Không coi baseline là kết quả cuối |
| Backend runner bản cuối | `.venv/Scripts/python.exe backend/scripts/check_chat_backend.py`: **290 PASS**, 0 failure/error/skipped; 264 regression trước + **26 quality** mới. Chặn socket, mock dotenv/readiness, SQLite tạm; không real Gemini/KG/DL hoặc audit DB thật |
| Quality A–I | A state/intent/action guidance và không DL; B reference/comparison; C correction/provenance; D general/no_evidence không nguồn giả; E full confirmation/orchestration; F provider_unavailable giả lập; G emergency; H subject isolation; I truncation. Thêm numeric provenance, hypothesis, family context, negation/decimal/unit/modality/punctuation, multisource/filtered/echo metadata. Kết hợp state/routing/grounding/concept acceptance; không chỉ exact string |
| Frontend unit | `node --test --test-isolation=none tests/*.test.mjs`: **61 PASS** |
| Browser mock | `npm run test:browser`: **18 PASS**, Edge headless, mock mọi /api; 16 regression cũ + single Explanation visibility/method/duration và filtered LLM labels. Không lỗi page/console bất ngờ ngoài HTTP/network lỗi chủ động mô phỏng |
| Build | `npm run build`: **PASS**, 289 modules, JS 441.62 kB / gzip 137.08 kB, CSS 27.13 kB; không thêm dependency hoặc nâng version |
| Trace artifact | `outputs/phase45-single-trace.png` (mock, gitignored); computed visibility assertions PASS. Không phải screenshot phiên manual cũ |

Provider trong semantic scenario A là **scripted mock đọc structured context**, không phải Gemini thật và không chứng minh fluency/generalization. Đã review synthetic behavior/accepted concepts trong assertions; chưa manual review response Gemini sau sửa. Assertion cũ được đổi có chủ đích ở hai chỗ: personal screening giờ có KG; segment sai không bắt buộc thay cả response nếu còn claim tốt. Safety/nonce/legacy report assertions vẫn PASS. Trong quá trình sửa, regression cũ bắt lỗi canonicalization làm mất dấu thập phân; đã sửa và thêm adversarial guards, không chấp nhận bản lỗi.

### Đề xuất live quality evaluation — CHƯA ĐƯỢC CHẠY

Đề xuất đợt nhỏ A (5 lượt evidence) + B (3 lượt knowledge follow-up), mỗi lượt đi deterministic routing với tối đa 1 response generation: **tối đa 8 generation requests + 8 token-count requests**. Giữ Gemini/model/SDK/timeout/budgets/no retry, synthetic-only và explicit consent. Ghi ledger metadata trước dispatch, dừng khi provider/quota/budget/schema/safety lỗi, không tự gửi lại để “đạt PASS”. Review final response/context selection/intent/Agent calls/grounding/source/final method và tính trực tiếp/không lặp, không chỉ HTTP/schema. Không log/persist raw prompts, patient thật hoặc secrets. Chỉ thu preview synthetic tối thiểu phục vụ review nếu được cấp quyền cùng đợt; không mở audit whitelist.

Đây là đề xuất chờ quyền riêng, **0 Gemini calls trong G4.5 này**. C/E/F/G/H/I đã có mock coverage; mở rộng live phải chốt cap khác, không tự gộp vào 8+8 hoặc G5. Người dùng kiểm tra lại G4.5 sau restart backend/refresh UI; agent dừng tại đây, không tự triển khai G5 hoặc bật billing/train/seed/purge/commit/push.

## Giai đoạn 4 — 23/12/2026: React chat và kiểm thử mock

Nguồn quyền: prompt Giai đoạn 4 chấp thuận backend Giai đoạn 3, giao React Chat Interface và các dependency/check cần thiết; dừng sau UI. Không live calls trong phiên này; .env không được đọc/sửa, giữ trạng thái LLM_ENABLED=false người dùng đã thông báo, không kiểm tra lại secret/runtime từ mẫu.

Đã triển khai chat mặc định, message list, gợi ý dùng thật send path, composer 2.000 ký tự/IME/pending guard, loading không streaming giả; memory-only capability/revision/immutable receipt. Retry không nhân đôi bubble, không force revision; uncertain turn cần resolve receipt trước reset. Native reset modal hỗ trợ focus/keyboard, chỉ clear sau kết quả đã biết; 404 chỉ bỏ local context sau thao tác tạo mới và thông báo không chứng minh server xoá. Epoch/dispose chống kết quả muộn; busy chặn reset khi turn đang chạy. UI phản ánh consent đã được server xác nhận, không gán “LLM online”.

Patient panel dùng metadata backend, không trích xuất answer; confirmation hiển thị 8 giá trị/revision và explicit action, chặn hết hạn bằng expires_at_utc mới. Sources/grounding/generation/KG/degraded/trace có nhãn và nguồn thật, không dựng steps/duration/reasoning. Markdown HTML/images bị chặn, link chỉ HTTPS không userinfo và khớp nguồn cùng response. Report giữ form/kết quả độc lập, không tự đưa dữ liệu vào chat. Contract chi tiết xem ARCHITECTURE; source navigation xem AGENT_MAP.

### Bằng chứng chạy thực tế của phiên Giai đoạn 4

| Kiểm tra | Kết quả / phạm vi |
|---|---|
| `node --test --test-isolation=none tests/*.test.mjs` trong frontend | **61 PASS**, 0 fail/skipped; 15 chat/controller/API tests mới + 46 legacy helpers. Kiểm tra malformed metadata, lifecycle, immutable retry, revision/conflict/reset, consent, 404/429, late reply/dispose, URL/IME/scroll helpers. Dùng isolation=none để tránh sandbox spawn; không mock clock bằng live backend. |
| `npm run test:browser` trong frontend | **16 PASS**, Edge headless, Playwright 1.66.1, toàn bộ /api mock. Lifecycle/send/suggestions, token/revision, consent/action/8-field snapshot/expired nonce, reset/cancel/409/404, retry mạng đúng body, IME/ShiftEnter/pending/double click, autoscroll, HTTP 400/409/429/503, XSS/unsafe sources/storage, report API/state và responsive 390px. |
| JavaScript / console | Browser checks không phát hiện pageerror hoặc console error bất ngờ; cố tình bỏ qua network/HTTP errors của các case mô phỏng. Không phải kiểm tra mọi trình duyệt hoặc backend live. |
| `npm run build` | **PASS**, Vite 7.3.8, 289 modules; JS khoảng 440.85 kB / gzip 136.87 kB; CSS 26.82 kB. Không có lỗi/warning build. |
| `npm install` / lock review | Chỉ thêm react-markdown 10.1.0, remark-gfm 4.0.1, @playwright/test 1.66.1 cùng transitive dependencies. npm báo **0 vulnerabilities** lúc cài; so version các dependency đã có trong HEAD: **không đổi**. Không mass upgrade/framework change. |
| `.venv/Scripts/python.exe backend/scripts/check_chat_backend.py` | **264 PASS**, 0 failure/error/skipped; thêm 1 UTC-deadline regression, giữ 263 tests từ phiên Giai đoạn 3. Runner chặn socket connect, patch dotenv/readiness, SQLite tạm trong outputs; không model/Neo4j/Gemini thật. |
| Browser artifacts | `outputs/phase4-chat-desktop.png`, `outputs/phase4-chat-mobile.png`, runner artifacts `outputs/phase4-playwright/`. Screenshot chỉ dữ liệu mock, outputs bị gitignore. Đã xem ảnh desktop/mobile, không tràn ngang; chụp trước chỉnh copy cuối của nhãn bộ đếm report. |

Các lượt browser đầu có lỗi test selector/đợi checkbox consent bất đồng bộ; đã sửa. Khi thêm kiểm tra metadata, một lượt mock thiếu missing_information bị chặn đúng và đã dừng để sửa fixture. Lượt cuối 16/16 PASS trên code hiện tại. Build ban đầu bị sandbox spawn EPERM, cài package ban đầu bị offline cache; chạy lại với quyền phù hợp đã PASS. Không gọi Flask thật chỉ để kiểm chứng UI, không seed/train/ghi audit DB thật. Các run PASS không xác nhận full backend suite, full live pipeline hay nghiệm thu người dùng.

Giới hạn: state mất khi reload; không refresh/resync endpoint nên revision conflict không thể tự sửa từ UI; reset khi kết quả turn chưa rõ cần retry receipt; nếu server không truy cập được lâu dài phải chờ phục hồi/TTL. Hết hạn capability không chứng minh server đã xoá. Đồng hồ client có thể lệch, server vẫn quyết định expiry. Patient results cũ chỉ được hiển thị theo snapshot/revision tại lượt cũ. Chưa streaming, multi-worker, auth production, test browser khác, full NLP/PII hoặc kiểm định lâm sàng. Giai đoạn 5 và kiểm tra trực tiếp của người dùng còn chờ, không gán PASS từ mocks.

## Giai đoạn 3 — 23/12/2026: kết quả và evidence

Nguồn quyền: prompt mới chấp thuận Giai đoạn 2, cho phép phát triển Giai đoạn 3 dù live 503 tạm thời; nếu 503 tiếp thì BLOCKED_EXTERNAL và giữ nghiệm thu Giai đoạn 5. Thực tế đã dùng đúng **1 generation attempt/1 token-count request** với model gemini-3.5-flash-lite, SDK 1.56.0, timeout 12 giây, no retry: **follow-up PASS**. Không gọi Gemini thêm trong triển khai/test backend.

### Live follow-up bổ sung

Evidence riêng `outputs/gemini_live_smoke_20261223_followup.json`; giữ nguyên hai artifact trước, kiểm tra hash liên kết qua previous_evidence. Case dùng ContextBuilder/LLMService/GeminiProvider thật, history giả lập cùng chủ thể. Response hiểu “chỉ số này” là HbA1c và nói đúng vai trò sàng lọc/đường huyết dài hạn ở mức phổ thông, không đòi nhắc lại chủ đề, không chẩn đoán cá nhân hoặc tạo DL/KG/source giả. Schema và assistant content review **PASS**; không phải người dùng nghiệm thu nội dung/clinical validation.

| Model | Latency service | Input | Candidate/output | Thinking | Total do provider báo | Cap requests |
|---|---|---|---|---|---|---|
| gemini-3.5-flash-lite | **1.184,675 ms** | **253** | **75** | Không cung cấp, không suy là 0 | **328** | **1 generation thành công/1 attempt/1 count** |

Reservation input 1.672/output 1.000; actual trong budget 6.000/1.400 mỗi turn. Tích lũy: Basic PASS lần 1 (102 tokens), Structured/tiếng Việt PASS lần 2 (151), follow-up PASS lượt bổ sung (328). Tổng **581 tokens đã được báo cho ba response thành công**, không phải tổng usage mọi request (hai request lỗi trước không có usage). Ba đợt có 5 generation attempts/3 thành công/5 count. Không suy Free Tier/billing/clinical safety/full MAS integration từ smoke.

Lệnh live duy nhất trong phiên:

```powershell
.venv/Scripts/python.exe -B backend/scripts/gemini_live_smoke.py --live --followup-only --model gemini-3.5-flash-lite --preview-synthetic-answer
```

### Backend và automated tests

Các phần đã có code: selective intent + contextual query; deterministic patient extraction với units/provenance; subject isolation/correction/unknown measurement; explicit confirmation bind patient revision; actual Agent workflow qua Coordinator.run; KG evidence/no_evidence/error riêng; Explanation LLM DI + strict snapshot validation và fallback; three Chat endpoints/capability/revision/idempotency/rate+byte budgets. Legacy run/report/audit/frontend không đổi. Mô tả contract/workflow duy nhất ở ARCHITECTURE, bản đồ source/tests AGENT_MAP.

Chạy cuối bằng `backend/scripts/check_chat_backend.py`: **263 tests PASS, FAIL 0, ERROR 0, SKIPPED 0**. Gồm 157 tests nền tảng/smoke trước, 38 mock chat integration, 2 harness selector/cap tests mới và 66 HTTP legacy regression. Socket connect bị chặn, dotenv/readiness được mock, audit dùng SQLite **tạm** trong workspace; không real cloud/Neo4j/DL inference, không train/seed hoặc ghi DB audit hiện có.

```powershell
.venv/Scripts/python.exe -B backend/scripts/check_chat_backend.py
.venv/Scripts/python.exe -m pip check
git diff --check
```

Lịch sử kiểm tra trong phiên: nhóm core ban đầu 193 PASS, rồi mở rộng và siết guard thành 263. Hai lần mở rộng 66 HTTP tests trong sandbox báo **10 FAIL/16 ERROR** do WinError 5 với thư mục temp/SQLite/cleanup (có case vừa fail vừa cleanup error, không suy số PASS bằng phép trừ). Đổi temp vào workspace vẫn bị sandbox; chạy lại cùng 66 tests với quyền phù hợp **66 PASS**, sau đó runner đầy đủ **263 PASS**. Không sửa audit policy hoặc assertion legacy để che lỗi; chỉ assertion cũ “chưa có /api/chat” được đổi vì endpoint mới là thay đổi có chủ đích. Temp paths đã được kiểm tra ở trong workspace, không đụng model/audit DB thật. Không blocker test môi trường còn lại trong lần chạy cuối.

Nhóm 38 chat tests kiểm tra: nhiều lượt/HbA1c topic, Thầy Quế không KG person lookup/PII ra cloud, tuổi/triệu chứng/unknown Hb, change subject, invalid correction hủy nonce, đủ 8 fields nhưng thiếu request/confirm không DL, confirmed workflow/partial KG/cached result, no evidence vs error, fake citation/unsupported claim/drop negation/numeric punctuation/limitation bypass, provider failure/replay, emergency/Rx/prompt injection, consent/PII/history/notes, schema/size/action/duplicate/revision/expiry/reset/capacity/quota/concurrency và không Monitoring chat. Đây là mock integration, không full live integration hoặc bằng chứng mọi câu tiếng Việt/an toàn y khoa đều đúng.

Hạn chế bàn giao Giai đoạn 3: single-process/restart mất state; regex NLP/PII không đầy đủ; synthetic-only là attestation bắt buộc chứ không chứng minh mọi dữ liệu là giả; grounded response giữ nguyên text có thể reject paraphrase đúng; general numeric/medical claim guard bảo thủ; không hard deadline toàn turn khi DL/Neo4j đồng bộ; chưa production auth/CORS/deployment/load review. LLM_ENABLED vẫn false như ban đầu, `.env` không sửa. Cần manual/full live integration được phép ở Giai đoạn 5; không tự thêm live budget ngoài một lượt đã dùng. Giai đoạn 4–5 **chưa triển khai**.

Rà soát cuối phiên Giai đoạn 3: **263 PASS/0 FAIL/0 ERROR/0 SKIPPED**, exit 0 sau thay đổi code cuối; pip check/diff check/AST 18 Python và 7 Markdown/21 local links/fences/Unicode đều PASS. Kiểm tra hash hai evidence trước không đổi, ba evidence không chứa key, LLM_ENABLED=false; đúng 1 generation/1 count mới. Không có source blocker đã biết trong phạm vi kiểm chứng; không suy PASS toàn suite/lâm sàng hoặc người dùng nghiệm thu từ các kiểm tra này.

## Live Smoke Test lần 2 — 23/12/2026

Nguồn quyền: prompt “LIVE SMOKE TEST LẦN 2 — HOÀN TẤT KIỂM THỬ GEMINI SAU GIAI ĐOẠN 2”. Giữ model **gemini-3.5-flash-lite**, SDK **1.56.0**, timeout **12 giây**, max **2 generation attempts + 2 count requests**, không retry. Không Basic, không nâng dependency hoặc đổi .env. LLM_ENABLED ban đầu/sau smoke **false**; enabled chỉ override trong object.

Phân tích trước live: SDK APIError 1.56.0 cung cấp code/status/details/response. Provider trước đây đổi HTTP 400/5xx/exception bất ngờ thành provider_unavailable và không giữ diagnostic; LLMService chỉ giữ public category chung. Nay public `.code`/`str(error)` giữ tương thích, thêm `.diagnostics` đã lọc: exception_class, http_status (khi thực sự có), provider_status/reason enum, normalized_category, retry_after_seconds. Không body, headers thô, request ID, key, prompt hoặc history. Invalid request/service unavailable/SDK/network/timeout/quota/rate-limit có category riêng; bổ sung nhận HTTP 408 là timeout và reason QUOTA_EXCEEDED. Harness giữ stage/model/latency, không tự suy HTTP status.

| Case live lần 2 | Kết quả | Latency | Input | Output | Thinking | Total | Schema/nội dung |
|---|---|---|---|---|---|---|---|
| 2 — Structured Outputs/tiếng Việt/HbA1c | **PASS** | 1.469,207 ms | 85 | 66 | Không cung cấp | 151 | Schema PASS; review tiếng Việt/kiến thức phổ thông PASS |
| 3 — Context Builder/follow-up | **BLOCKED** | 2.186,853 ms tới lỗi | Chưa biết | Chưa biết | Chưa biết | Chưa biết | Không có response để validate/review |

Case 2: response nói đúng vai trò phản ánh đường huyết trung bình khoảng 2–3 tháng và gắn đường vào hồng cầu ở mức diễn giải phổ thông; tiếng Việt rõ, không chẩn đoán cá nhân, không URL/citation/prediction/evidence/Agent result giả. Review bằng assistant, **không phải người dùng nghiệm thu nội dung hoặc kiểm định lâm sàng**; đối chiếu [NIDDK A1C](https://www.niddk.nih.gov/health-information/diagnostic-tests/a1c-test). Reference này phục vụ review độc lập, không giả làm evidence Neo4j. Không lưu answer/raw prompt trong JSON evidence. Input reservation **866**, output reservation **1.000**, actual 85/66 trong budget; không suy thinking=None thành 0.

Case 3 chỉ được gọi sau khi case 2 schema và content review PASS. ContextBuilder thật dựng đúng hai message giả lập cùng subject và câu hỏi tiếp nối; token counting thành công, generation trả lỗi. Diagnostic thực tế:

```json
{"exception_class":"ServerError","http_status":503,"provider_status":"UNAVAILABLE","provider_reason":null,"normalized_category":"service_unavailable","retry_after_seconds":null}
```

Đây là bằng chứng lỗi dịch vụ của provider ở lần 2, không phải bằng chứng quota/auth/billing/timeout/SDK error. Google không cung cấp trong telemetry lý do sâu hơn hay Retry-After/usage; không suy overload cụ thể, không gán 503 cho lỗi opaque ở lần 1. Đã dừng ngay, không retry/call thêm. [Google troubleshooting](https://ai.google.dev/gemini-api/docs/troubleshooting) coi 503 UNAVAILABLE là lỗi có thể retry trong chính sách chung, nhưng phiên này giữ **no retry** theo yêu cầu người dùng.

Evidence riêng: `outputs/gemini_live_smoke_20261223_round2.json`; ledger giữ cap trước dispatch, **2 generation attempts, 1 generation thành công qua service/schema, 2 token-count requests**. Lần 1 `outputs/gemini_live_smoke_20261223.json` giữ nguyên, đối chiếu SHA-256 PASS. Tích lũy hai lần: 4 generation attempts, 2 response thành công, 4 count requests; **không biết tổng token usage của các request lỗi**, chỉ có 102 + 151 = 253 tokens đã được báo cho hai response thành công. Không coi API thành công là chứng minh Free Tier.

Lệnh live lần 2 thực sự chạy (không chạy lại khi chưa có quyền mới):

```powershell
.venv/Scripts/python.exe -B backend/scripts/gemini_live_smoke.py --live --round-two --case structured_vietnamese --model gemini-3.5-flash-lite --preview-synthetic-answer
# Review nội dung trong memory; chỉ lưu flags review vào ledger trước case tiếp:
.venv/Scripts/python.exe -B backend/scripts/gemini_live_smoke.py --live --round-two --case context_follow_up --model gemini-3.5-flash-lite --preview-synthetic-answer
```

Sau sửa, **157 offline/regression tests PASS, FAIL 0, ERROR 0, SKIPPED 0**, gồm 149 tests trước + 5 diagnostic tests + 3 round-two harness tests; không API thật trong automated suite. Trước live đã chạy 37 tests LLM/harness PASS. `pip check` và `git diff --check` PASS. Lệnh tái kiểm tra offline:

```powershell
.venv/Scripts/python.exe -B -c "import sys,unittest; sys.path.insert(0,'backend/tests'); names=['test_gemini_live_smoke','test_conversation_store','test_chat_patient_context','test_chat_context','test_llm_service','test_llm_legacy_compatibility','test_contracts','test_patient_data_phase3','test_coordinator_phase5','test_explanation_phase6','test_report_workflow_phase6']; result=unittest.TextTestRunner(verbosity=1).run(unittest.defaultTestLoader.loadTestsFromNames(names)); sys.exit(not result.wasSuccessful())"
```

Tiêu chí tích lũy: Basic **PASS**; Structured Outputs/tiếng Việt **PASS**; live follow-up **BLOCKED**; budget request thành công **PASS**, usage lỗi chưa biết; regression **PASS**; blocker HTTP 503 còn tồn tại. Kết luận **NOT READY FOR PHASE 3** theo tiêu chí người dùng. Không có run_chat/respond_chat/Chat API/React mới; cần quyền mới để kiểm chứng riêng follow-up, không đổi config vì chưa có bằng chứng cần đổi. Bằng chứng lần 1 và Giai đoạn 2 giữ riêng dưới đây.

Rà soát cuối lần 2: chạy lại toàn nhóm **157 PASS/0 FAIL/0 ERROR/0 SKIPPED** sau sửa cuối; pip check/diff check/AST 4 Python và 7 Markdown/21 local links/fences/Unicode đều **PASS**. Evidence lần 1 hash không đổi, hai evidence không chứa key, `.env` không đổi, LLM_ENABLED sau kiểm thử false. Không có thêm network request sau HTTP 503.

## Live Smoke Test — 23/12/2026, sau Giai đoạn 2

Nguồn quyền: prompt “KIỂM THỬ TÍCH HỢP GEMINI API THỰC TẾ SAU GIAI ĐOẠN 2”. Người dùng đã chấp thuận foundation, xác nhận project Free Tier chưa bật billing/key trong .env, cho tối đa 3 generation, yêu cầu dừng nếu provider lỗi. Không coi xác nhận của người dùng hoặc response thành công là kiểm chứng độc lập billing tier.

Runtime kiểm tra: Python **3.13.3**, google-genai **1.56.0**, jsonschema **4.25.1**, model `.env` **gemini-3.5-flash-lite**, key **đã được cấu hình**, LLM_ENABLED ban đầu **false**, timeout **12 giây/request**, no retry, budget mỗi turn **2 generation/6.000 input reservation/1.400 output**. Không in key; không cần nâng SDK. Smoke dùng replace(settings, enabled=True) cục bộ, không đổi environment hoặc .env. Không gọi Neo4j/DL hoặc bật tools/Search/billing.

| Case qua LLMService/GeminiProvider | Kết quả live cuối | Latency service | Input | Output (candidate + thinking) | Thinking do provider báo | Tổng usage do provider báo | Schema |
|---|---|---|---|---|---|---|---|
| 1 — Basic Connectivity | **PASS** | 2.244,924 ms | 76 | 26 | Không cung cấp | 102 | PASS, đủ answer/language, không extra fields |
| 2 — Structured Outputs/tiếng Việt/HbA1c | **BLOCKED**, provider_unavailable | 1.662,387 ms tới lỗi | Chưa biết | Chưa biết | Chưa biết | Chưa biết | Chưa có response để validate |
| 3 — Context Builder/follow-up | **BLOCKED**, dừng sau lỗi case 2; chưa gọi | — | — | — | — | — | Chưa live xác minh |

Basic response báo model_version gemini-3.5-flash-lite. Budget admission case 1: input reservation 821, output reservation 1.000; actual 76/26 đều trong cap. Basic có dấu tiếng Việt theo kiểm tra kỹ thuật, không marker URL/citation; không đánh đồng với manual review độ tự nhiên hay correctness y khoa. Preview case 1 không hiển thị được, case 2 chưa có answer; do đó **chưa xác minh chất lượng diễn giải tiếng Việt/HbA1c hoặc live follow-up**. Context Builder case 3 đã dựng history giả lập trong memory và được test mock, chưa gửi live.

Ledger: `outputs/gemini_live_smoke_20261223.json` chỉ metadata whitelist. Đã reserve/dispatch tại SDK boundary **2 generation attempts**, **2 count requests**, không retries. Request lỗi chưa có usage nên không thể cộng 102 thành tổng token usage cả phiên; không suy unknown thành 0. Không có HTTP status được ghi tại thời điểm lỗi test 2 nên không kết luận đó là HTTP 503, quota, permission hoặc SDK bug. Một response Basic thành công chứng minh key/model có hoạt động ở thời điểm đó, không chứng minh availability ổn định/Free Tier.

Sự cố harness và sửa tối thiểu:

1. Test 1 đã nhận LLMResult và schema PASS, sau đó console Windows **cp1258** lỗi khi in preview Unicode. Harness ban đầu đánh dấu FAIL và chặn case 2–3. Đã sửa preview thành ASCII-safe và bảo vệ callback để lỗi hiển thị không làm sai kết quả generation; ledger giữ incident, sửa trạng thái chức năng case 1 theo response metadata đã có. Không gọi lại case 1.
2. Cờ resume hẹp chỉ chấp nhận đúng lỗi post-schema preview, dùng ledger giữ request count và chỉ chạy case chưa gọi. Sau đó case 2 gặp provider_unavailable, harness dừng; không retry/call case 3 dù còn 1 lượt trong trần.
3. Sau khi dừng, thêm whitelist HTTP status/exception kind vào harness để chẩn đoán an toàn cho lần được phép sau; không raw exception/payload. Không quay lại gọi API để lấy HTTP status còn thiếu. Không sửa LLMService/GeminiProvider/ContextBuilder hoặc SDK.

Lệnh live thực sự đã thực hiện (không chạy lại khi chưa có quyền mới):

```powershell
.venv/Scripts/python.exe -B backend/scripts/gemini_live_smoke.py --live --model gemini-3.5-flash-lite --preview-synthetic-answer
.venv/Scripts/python.exe -B backend/scripts/gemini_live_smoke.py --live --model gemini-3.5-flash-lite --preview-synthetic-answer --resume-preview-failure
```

Regression sau sửa harness: **149 PASS, FAIL 0, ERROR 0, SKIPPED 0**, gồm 9 harness tests và 140 tests Giai đoạn 2 trước đây; không Internet/key trong automated tests. Test giả lập ServerError(503) chỉ kiểm chứng telemetry, **không phải HTTP status của lỗi live**. Lệnh:

```powershell
.venv/Scripts/python.exe -B -c "import sys,unittest; sys.path.insert(0,'backend/tests'); names=['test_gemini_live_smoke','test_conversation_store','test_chat_patient_context','test_chat_context','test_llm_service','test_llm_legacy_compatibility','test_contracts','test_patient_data_phase3','test_coordinator_phase5','test_explanation_phase6','test_report_workflow_phase6']; result=unittest.TextTestRunner(verbosity=1).run(unittest.defaultTestLoader.loadTestsFromNames(names)); sys.exit(not result.wasSuccessful())"
```

Kết luận: foundation đã được người dùng chấp thuận và đường live Basic/schema đã thông, nhưng **chưa đủ bằng chứng hoàn tất ba live smoke cases để chốt chuyển Giai đoạn 3**. Không tuyên bố multi-turn MAS, claim-grounding, safety y khoa, billing tier hoặc toàn integration đã PASS. Chưa triển khai run_chat/respond_chat/Chat API/React. Bằng chứng các phiên trước giữ nguyên bên dưới.

Rà soát cuối phiên smoke: LLM_ENABLED sau kiểm thử vẫn **false**; đối chiếu key nội bộ xác nhận không có key trong artifact (chỉ ghi PASS, không in giá trị). `pip check`, AST 2 Python mới, `git diff --check` và 7 Markdown/21 local links/fences/Unicode checks đều **PASS**. Không sửa file .env hoặc thực hiện thêm live request sau lỗi case 2.

## Bằng chứng Giai đoạn 2 — 23/12/2026

Python project: `.venv/Scripts/python.exe`, 3.13.3. Đã cài riêng `google-genai==1.56.0` và `jsonschema==4.25.1` cùng dependencies cần thiết trong `.venv`, không cài global/nâng hàng loạt ML dependencies. Pip mặc định/sandbox không tìm được distribution; chạy pip `--isolated --index-url https://pypi.org/simple` với quyền network đã được auto-review cho phép thì cài thành công. Không phải blocker còn tồn tại. Không đọc `.env`, không live Gemini/countTokens, không train/seed/purge.

| Kiểm tra thực tế | Kết quả cuối | Giới hạn |
|---|---|---|
| 5 module test mới: test_conversation_store, test_chat_patient_context, test_chat_context, test_llm_service, test_llm_legacy_compatibility | **51 PASS** | Fake clock/transport/SDK HTTP; không kiểm chứng project key/quota/khả dụng thật |
| Regression: test_contracts, test_patient_data_phase3, test_coordinator_phase5, test_explanation_phase6, test_report_workflow_phase6 | **89 PASS** | Phạm vi liên quan normalization/contracts/workflow/report; không full backend, live model/KG/audit suite |
| Chạy chung 10 module trên sau sửa code cuối | **140 PASS, FAIL 0, ERROR 0, SKIPPED 0**, exit 0 | 2,009 giây là thời gian test mock, không phải latency sản phẩm |
| `.venv/Scripts/python.exe -m pip check` | **PASS**, No broken requirements found | Không thay kiểm thử inference TensorFlow/Keras/sklearn thật |
| `git diff --check`, Python AST và Markdown local links/fences | **PASS**: 12 Python parse được; 7 Markdown/21 local links, fences cân bằng, không Unicode replacement; diff không lỗi whitespace | Có cảnh báo LF/CRLF của Git; không chứng minh ứng dụng end-to-end |

Lần chạy đầu test_llm_service có 2 subtest FAIL: đọc sai thuộc tính details của SDK khiến auth/quota mapping sai. Đã sửa theo SDK 1.56.0 và chạy lại; kết quả cuối ở trên, không còn failure. Kiểm thử SDK thực tế dùng httpx.MockTransport, xác nhận HTTPS Developer API, responseJsonSchema, attempts=1, không retry 503/tools và usage có thinking; model 3.5 chỉ được chọn qua config, không fallback tự động.

Lệnh tái chạy chính xác nhóm kiểm tra cuối từ root (một Python process, không cần key/Internet):

```powershell
.venv/Scripts/python.exe -B -c "import sys,unittest; sys.path.insert(0,'backend/tests'); names=['test_conversation_store','test_chat_patient_context','test_chat_context','test_llm_service','test_llm_legacy_compatibility','test_contracts','test_patient_data_phase3','test_coordinator_phase5','test_explanation_phase6','test_report_workflow_phase6']; result=unittest.TextTestRunner(verbosity=1).run(unittest.defaultTestLoader.loadTestsFromNames(names)); sys.exit(not result.wasSuccessful())"
```

Tests legacy compatibility patch dotenv loading và SDK lookup/client, dùng Flask test client cho validation/workflow lỗi, không khởi tạo cloud client hoặc audit DB. Automated suite không dùng dữ liệu thật. Chưa chạy frontend/build/full suite/live provider/triage/claim-grounding/manual acceptance vì ngoài scope Giai đoạn 2; đây là **chưa chạy**, không phải test bị SKIPPED hoặc PASS. Không có test BLOCKED trong lần chạy cuối.

Giới hạn handoff: state một process mất khi restart; bytes là serialized content, chưa đo RAM RSS; cleanup không có background scheduler. Consent synthetic-only là contract, chưa có UI/PII pipeline. Span validation chưa chứng minh semantic extraction/phủ định, caller Giai đoạn 3 phải resolve/confirm. Token admission bảo thủ + remote count + kiểm tra usage chưa thay live overhead verification. SDK không xác minh billing riêng của key; phải dùng project chưa billing. Giai đoạn 3 phải dùng chung TurnBudget và commit fallback khi hợp lý để retry turn lỗi không tạo generation ngoài ý muốn. Không nhận định lâm sàng từ test mock.

## Lịch sử Giai đoạn 1 và phiên tinh chỉnh

Mốc Giai đoạn 1 **23/12/2026**: đã xác minh Git/source như bảng; chưa có chat API, ConversationStore, LLMService hoặc frontend chat. Tài liệu thiết kế tại [CHAT_LLM_DESIGN](CHAT_LLM_DESIGN.md), quyết định D14–D19 còn PROPOSED. Kiểm tra tài liệu: `git diff --check` exit 0; PowerShell kiểm tra **5 Markdown, 12 local links, fences cân bằng, không ký tự Unicode replacement: PASS**. Git có cảnh báo LF/CRLF, không có lỗi whitespace. Không dùng kết quả này làm bằng chứng chạy ứng dụng. Handoff phiên tinh chỉnh trước cùng ngày: đã rút gọn AGENTS và phân loại context/định hướng; không đọc source, không xác minh Git commit và không chạy test ứng dụng trong phiên đó.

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
| Conversation/LLM foundation | Giai đoạn 2: state/context/patient helpers/Gemini adapter/config; 51 offline tests PASS. Chưa nối Coordinator/Explanation/API/UI chat |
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

Phiên tạo context/tinh chỉnh và Giai đoạn 1 chỉ sửa tài liệu. Người dùng đã duyệt thiết kế, thay provider Gemini và giao Giai đoạn 2; foundation đã có code/tests như handoff mới. Chưa chuyển sang Giai đoạn 3. Bằng chứng cũ bên trên được giữ theo mốc, không nâng thành live verification mới.

Cần xác minh trong phiên phù hợp:

- Interpreter/venv sử dụng thật, dependencies đã cài, backend model được chọn trong cấu hình riêng.
- Artifacts/manifest đáng tin cậy có hiện diện và inference được cả hai backend hay không.
- Neo4j live đã seed đúng version/count/content; credentials/quyền truy cập chỉ kiểm tra tại máy, không ghi vào docs.
- Full backend suite, build/browser/API smoke, assess audit success/failure và tình trạng nghiệm thu hiện tại.
- PDF yêu cầu chính thức được docs cũ dẫn, nội dung/phạm vi bắt buộc, giấy phép dataset và quy trình phase còn áp dụng hay không. Phiên này không mở PDF hoặc xác thực các URL nguồn y khoa.
- Có cần chuyển UI sang assess, audit knowledge-only, hoặc triển khai ngoài môi trường demo không.

