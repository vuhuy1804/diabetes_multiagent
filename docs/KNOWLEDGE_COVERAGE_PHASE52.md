# Phase5.2 — KG coverage, nguồn và candidate offline

## Current — Phase5.2C.2A,24/12/2026

**READY_FOR_CONTROLLED_DEPLOYMENT_APPROVAL_WITH_LIMITATIONS**, không deployment. [Final preflight report20 mục](PHASE52C2A_FINAL_PREFLIGHT.md) sở hữu actual read-only exact baseline/export/dry-run, manifest guard fix, recovery/account limitations,426 backend/46 targeted/16 TLS và proposed C.2B commands. Candidate14 facts/medical content/hash và original manifest giữ nguyên; không lặp A/B hoặc medical review C.1.0 Gemini/0 Aura writes.

Real transaction/rollback/restore NOT RUN, ACCOUNT_CAPABILITY_UNVERIFIED; một Aura Free, không additional/paid infrastructure. User cần quyết định rõ residual risks/maintenance/recovery basis; rollback approval riêng. Phase5.1 live BLOCKED503/ADA2027 source gate giữ nguyên. Các mốc C.1/A/B bên dưới là lịch sử.

## Current — Phase5.2C.1,24/12/2026

**PARTIAL — ADDITIONAL_VERIFICATION_REQUIRED.** [Báo cáo C.1 đầy đủ23 mục](PHASE52C1_PREDEPLOYMENT_REVIEW.md) sở hữu review14 facts, source verification, candidate v2/hash, applicability corrections, additive migration/transactions/idempotency/rollback, actual read-only export, parity/metrics/tests và proposed commands.424 backend/55 KG/16 TLS/seed PASS;0 Gemini/0 Aura writes. Real isolated transaction/restore/account snapshot chưa verified. Phase5.1 live BLOCKED503. Không C.2/5.3 approval.

Phần A/B bên dưới giữ làm lịch sử; candidate duy nhất/không có writer/C chưa được giao là trạng thái ở mốc A/B, được cập nhật bởi C.1 tại báo cáo mới. Không ghi đè candidate v1 hoặc historical evidence.

Mốc kiểm chứng: **24/12/2026 UTC**, baseline Git `ab7cc00`. Yêu cầu: Phase5.2A/B; chỉ chuẩn bị kế hoạch C. Các số liệu dưới đây là kiểm tra phiên này, trừ khi ghi rõ lịch sử.

## 1. Overall status

**PHASE5.2A/B PARTIAL — VERIFIED OFFLINE SUBSET — AURA DEPLOYMENT PENDING APPROVAL.** Audit A hoàn tất; candidate B có bộ nguồn đã đọc thực tế, kiểm thử cấu trúc/grounding và hội thoại offline. Formal ADA2027 chưa đọc được toàn văn; so sánh guideline đầy đủ chưa đạt. Raw retrieval còn evidence ngoài nhu cầu hẹp. Không tự gán COMPLETE, medical expert validation hay production acceptance. Phase5.1 live vẫn **BLOCKED HTTP503**, không retry.

## 2. Actual Knowledge Graph schema

Schema thật: `(:Topic)-[:HAS_FACT]->(:Fact)-[:SUPPORTED_BY]->(:Source)` và `(:Topic)-[:RELATED_TO]->(:Topic)`.

| Label | Properties đang có trong Aura |
|---|---|
| Topic | id, name, summary, aliases, category, priority |
| Fact | id, text, topic_id |
| Source | id, title, publisher, url |

`source_id` của seed là tham chiếu logic; Aura biểu diễn bằng edge SUPPORTED_BY. Có ba uniqueness constraints theo id: demo_topic_id/demo_fact_id/demo_source_id. Năm index ONLINE: ba RANGE đi cùng constraints và hai LOOKUP. Chưa có source version, locator, retrieved_at, applicability ở baseline. [Audit cuối](../outputs/phase52_audit_69fdcfc055ec.json) chứa property inventory, query và kết quả SHOW; không suy schema từ seed.

## 3. Current database inventory

35 Topic, 137 Fact, 29 Source; 137 HAS_FACT, 137 SUPPORTED_BY, 34 RELATED_TO: tổng 201 nodes/308 relationships. Không thiếu/trùng ID; không Fact thiếu Source, không orphan; mỗi Fact đúng một Topic/Source; topic_id property khớp edge. Không có cặp text similarity ≥0.88 sau normalization; đây không phải chứng minh không có semantic overlap.

## 4. Seed/database parity

Toàn bộ IDs và nội dung Topic/Fact/Source khớp seed, kể cả aliases/priority/source URL; RELATED_TO khớp. Cypher generator `--check` PASS. OfflineRepo đọc cùng JSON, không phải dataset độc lập. Projection runtime mới trên Aura khớp OfflineRepo ở cả bốn query definition/type2/symptoms/testing. Aura vẫn 35/137/29 sau phần implementation. Lần audit đầu có lỗi query ORDER BY sau aggregation; đã sửa, giữ evidence lỗi riêng, không gán thành Aura outage.

## 5. Knowledge coverage matrix

Coverage là độ đủ cho demo hội thoại, không đánh giá y khoa đầy đủ. `SOURCE_REVIEW` bên dưới nghĩa là baseline thiếu provenance version/locator; không đồng nghĩa đã chứng minh Fact sai.

| Domain | Baseline FactIDs / SourceIDs | Coverage và hành động |
|---|---|---|
| Fundamentals | f01–f07; niddk-overview, cdc-gestational | ADEQUATE_DEMO; NO_CHANGE, SOURCE_REVIEW |
| Risk factors | f23–f26; cdc-risk, niddk-overview | PARTIAL: có family/inactivity, thiếu age/BMI có scope; ADD targeted packets, giữ facts cũ |
| Screening/testing | f11,f12,f15,f16,f13,f14; niddk-testing | PARTIAL: xét nghiệm chung; MISSING age/eligibility/interval; ADD screening |
| Symptoms/clinical guidance | f08–f10; cdc-symptoms, niddk-overview | PARTIAL: biểu hiện/uncertainty có, chưa có Fact yêu cầu đánh giá triệu chứng; ADD sourced evaluation |
| Diagnosis/interpretation | f11–f16; niddk-testing | PARTIAL: role/limitations có; MISSING conditional cutoffs; ADD diagnostic_context |
| Prevention/lifestyle | f17–f22,f31–f54; cdc-prediabetes, niddk-prevention, cdc-carb, cdc-meal-planning và nguồn liên quan | ADEQUATE_DEMO cho hướng dẫn chung; NO_CHANGE, không thêm phác đồ cá nhân |
| Safety/urgent | f59–f70,f113–f117; niddk-managing, cdc-hypo, cdc-dka, cdc-sick-days | PARTIAL: có kiến thức; template urgent ưu tiên server, không coi KG là triage đã kiểm định |
| Model limitations | server contracts/policy, không có medical SourceID | PROJECT_OWNED: NO_CHANGE; không bịa medical source cho score/dataset semantics |

35-topic distribution đầy đủ ở audit JSON; candidate không sửa nội dung của 137 Fact cũ.

## 6. Confirmed knowledge gaps

P1: tuổi/điều kiện screening thiếu Fact có nguồn và query age vẫn chọn f11/f12. P1: nguồn baseline không có phiên bản/locator để phân biệt guideline. P2: numeric test education thiếu packet giữ test type/preparation/confirmation. Family history đã có f23; bổ sung nhằm thu hẹp về type 2 và thêm provenance, không tuyên bố baseline không có family history. P2: raw top-4 thường lấp quota bằng background ngoài nhu cầu; clinical top-2 hiện chọn đúng mục tiêu ở bảy lượt nhưng không chứng minh optimal recall.

## 7. Authoritative sources reviewed

Đã mở và đọc nội dung trang chính thức, không phê duyệt từ snippet. Retrieval date chung: 2026-12-24. Đây là source review của Codex, chưa có bác sĩ/chuyên gia thẩm định độc lập.

| SourceID | Nguồn / phiên bản / locator |
|---|---|
| niddk-testing (cũ, tái dùng) | [NIDDK Tests & Diagnosis](https://www.niddk.nih.gov/health-information/diabetes/overview/tests-diagnosis), Last Reviewed July2022; Who should be tested, Type2, nonpregnant results table |
| cdc-risk (cũ, tái dùng) | [CDC Risk Factors](https://www.cdc.gov/diabetes/risk-factors/), page dates May14/15,2024; Prediabetes/type2 |
| p52-niddk-risk | [NIDDK Risk Factors](https://www.niddk.nih.gov/health-information/diabetes/overview/risk-factors-type-2-diabetes), July2022; risk list/BMI |
| p52-uspstf-screening | [USPSTF Recommendation](https://www.uspreventiveservicestaskforce.org/uspstf/recommendation/screening-for-prediabetes-and-type-2-diabetes), 2021-08-24; clinician summary, population, intervals, grade B |
| p52-niddk-lab | [NIDDK Diabetes & Prediabetes Tests](https://www.niddk.nih.gov/health-information/professionals/clinical-tools-patient-management/diabetes/diabetes-prediabetes), update date NOT STATED trong nội dung đã xem; FPG/OGTT/A1C/RPG, confirmation; đối chiếu nonpregnant scope với patient table |
| p52-ada-diagnosis | [ADA Diagnosis](https://diabetes.org/about-diabetes/diagnosis), public patient page, update date NOT STATED; opening confirmation paragraphs; không phải Standards2027 |

**SOURCE_VERIFICATION_BLOCKED:** [ADA2027 Diagnosis and Classification](https://diabetesjournals.org/care/article/50/Supplement_1/S27/173031/2-Diagnosis-and-Classification-of-Diabetes). PubMed xác nhận citation nhưng không xác minh recommendation body; article/PDF/official slide deck không truy cập được, deck trả HTTP403. Không vượt chặn. Proposal UNVERIFIED nằm riêng trong `unapproved_proposals`, không có ADA2027 Fact trong overlay được nạp. Không coi NIDDK2022 trích ADA2022 là xác minh ADA2027.

## 8. Proposed additions

[Candidate duy nhất](../data/knowledge/candidates/phase52_enhancement.json): ADD_TOPIC screening, diagnostic_context; ADD_FACT14; ADD_SOURCE4; 4 RELATED_TO mới và 28 HAS_FACT/SUPPORTED_BY edges. UPDATE_PROPOSAL: thêm aliases cho risk_factors, giữ preimage. Sau overlay offline: **37 Topic/151 Fact/33 Source/38 RELATED_TO**, tổng 221 nodes/340 edges. Chưa dùng làm default app repository, chưa đồng bộ vào seed/Cypher/Aura.

## 9. Complete candidate fact inventory with provenance

Mỗi dòng đều SOURCE_VERIFIED trong tập candidate; structural/grounding/citation tests PASS; production deployed=NO; expert validated=NO. Text đầy đủ, numeric claims, đơn vị, scope, exclusions và locator của từng Fact nằm trong JSON liên kết ở mục8, tránh nhân bản text y khoa.

| FactID | Topic | SourceID | Locator / phạm vi |
|---|---|---|---|
| f52-screen-niddk-age | screening | niddk-testing | Who should be tested / routine type2; age và điều kiện trong text |
| f52-screen-uspstf | screening | p52-uspstf-screening | Clinician summary / US nonpregnant asymptomatic population, grade B |
| f52-screen-interval | screening | p52-uspstf-screening | Screening intervals / population + prior normal test, uncertainty |
| f52-risk-age | risk_factors | p52-niddk-risk | Risk list / association, không phải eligibility decision |
| f52-risk-family | risk_factors | cdc-risk | Prediabetes/type2 / first-degree family type2; không suy type của người thân |
| f52-risk-weight-activity | risk_factors | cdc-risk | Prediabetes/type2 / weight/activity associations |
| f52-risk-bmi | risk_factors | p52-niddk-risk | BMI / adult population-specific; không suy ethnicity từ tiếng Việt |
| f52-symptom-evaluation | symptoms | niddk-testing | Who should be tested / symptomatic evaluation |
| f52-lab-a1c | diagnostic_context | p52-niddk-lab | A1C / nonpregnant, assay/confirmation/interference |
| f52-lab-fpg | diagnostic_context | p52-niddk-lab | FPG / fasting, plasma/lab, confirmation |
| f52-lab-ogtt | diagnostic_context | p52-niddk-lab | OGTT / glucose load, fasting, timed plasma sample, confirmation |
| f52-lab-rpg | diagnostic_context | p52-niddk-lab | RPG / classic symptoms or crisis, not routine screening |
| f52-lab-purpose | diagnostic_context | p52-niddk-lab | A1C uses / screening, diagnosis, monitoring distinguished |
| f52-confirmation | diagnostic_context | p52-ada-diagnosis | Opening paragraphs / repeat-testing and clinician exceptions |

Source versions được nối từ `source_verifications`; Fact snapshot giữ source_version/source_locator khi retrieval. Các overlap f23/family và f26/activity là bổ sung scope/provenance, không xóa/cập nhật FactID cũ; không khẳng định là 14 khái niệm hoàn toàn mới.

## 10. Guideline differences and applicability

Giữ riêng tổ chức, năm, mục tiêu và population của từng packet. Tuổi trong CDC risk association không tự thành screening cutoff. NIDDK public2022 không phải formal ADA2027; public ADA diagnosis chỉ xác minh confirmation. USPSTF2021 grade B giữ đủ tuổi, weight, pregnancy, symptoms và điều kiện prior-normal của interval. Asian American BMI exception không gán cho mọi người nói tiếng Việt; guidance Hoa Kỳ không là quy định Việt Nam.

`MATCH/UNKNOWN/EXCLUDED` chỉ là annotation phục vụ retrieval. Missing BMI/pregnancy/known diabetes/status vẫn UNKNOWN; không suy không triệu chứng từ một symptom negation. EXCLUDED chỉ loại packet không phù hợp khỏi retrieval, không có nghĩa người dùng không cần xét nghiệm. ContextBuilder chỉ đưa excerpt vào prompt nên các điều kiện cốt lõi nằm ngay trong Fact text; không dựa riêng vào metadata.

## 11. Retrieval and selection findings

Giữ lexical normalization, topic aliases, pool tối đa hai Topic, raw evidence4 và clinical selection2. Topic capability metadata mới cho phép chuyển age need sang screening+risk; baseline thiếu capability giữ testing query. Rank theo needs rồi giữ lexical tie-break; metadata applicability loại explicit exclusions; test_terms tránh lấp quota bằng cutoff của xét nghiệm khác. Query numeric giữ dạng giáo dục, không so sánh kết quả người dùng để chẩn đoán.

Coordinator chỉ chuyển age/BMI, symptomatic=true nếu có triệu chứng khẳng định, cùng knowledge needs; không chuyển names/notes/IDs/raw history, không suy asymptomatic/ethnicity. Direct knowledge question không nhận patient context. Adapters cũ override run giữ chữ ký hai tham số. Family/weight follow-up có query theo domain, không có FactID fixtures trong production ranking.

Hai lỗi thực tế được tái hiện và sửa: guard dose nhận substring `uong` trong `duong ... mg`; thêm word boundaries, kiểm thử vẫn chặn uống/dùng thuốc. Numeric query parser phải bỏ chữ số bên trong tên HbA1c. Composer, entailment validator, source snapshots cũ và token/call budgets giữ nguyên.

Fixture bổ sung tái hiện age update sau triệu chứng làm chuyển sang age-risk evidence; đã sửa routing để persisted positive symptoms giữ ưu tiên symptomatic evaluation. Không coi một symptom negation là asymptomatic.

## 12. Source and grounding validation

Unique IDs/references/no orphan/source HTTPS/required provenance/condition types/numeric value-unit manifest/seed structure PASS. Mỗi Fact mới qua validated_evidence, exact grounding và citation snapshot; sửa quantity, bỏ population/negation, unknown support hoặc malformed/unverified metadata bị chặn trong fixtures. Review paraphrase đã đối chiếu sáu nguồn ở mục7; source verification không tự động chứng minh mọi diễn giải lâm sàng. Legacy 29 Source chưa được rà toàn văn mới trong phiên này; provenance cũ vẫn thiếu version.

Seed generator hiện chấp nhận cấu trúc bổ sung nhưng **không serialize metadata mới**. Không dùng full legacy `--write/seed` để deploy overlay; C cần writer additive được review riêng.

## 13. Before/after seven-turn transcripts

[Đủ 14 phản hồi và selected IDs](../outputs/phase52_eval_97a06312be0f.md); [JSON đầy đủ final/segments/citations/events/expected sets/metrics](../outputs/phase52_eval_97a06312be0f.json). Cùng real Coordinator/KGRAG/Explanation/Composer, synthetic, LLM disabled và socket blocked; chỉ đổi repository baseline/candidate. Baseline trước sửa riêng: `outputs/phase52_before_b9cff0817590.json`.

Selected IDs: T1 f11/f12 giữ; T2 chuyển sang f52-risk-age/f52-screen-niddk-age; T3/T6 có f52-symptom-evaluation và f08; T4 giữ f05; T5/T7 giữ f13/f14. Không suy chưa từng glucose từ chưa từng HbA1c, không tự chạy DL. Recall symptom strict fixture tối đa2/3 do selection budget2; không chấm FAIL chỉ vì không lấy đủ ba Fact.

## 14. Additional scenario evaluation

| Scenario | Kết quả / giới hạn |
|---|---|
| A | PASS các invariants7 lượt; quality/source gates tổng thể vẫn PARTIAL |
| B | Ages20/35/60/80, missing conditions, no-objective và explicit pregnancy/BMI exclusions có fixtures PASS; không kết luận eligibility |
| C | Family/BMI/activity retrieval có hits; precision/recall theo nhu cầu hẹp PARTIAL, legacy facts liên quan cũng có trong expected sets |
| D | Asymptomatic vs symptomatic, test role, numeric HbA1c/FPG, OGTT/RPG conditional packets đã chạy offline; không clinical validation |
| E | Scope/condition stripping bị reject; formal ADA2027 vs USPSTF comparison BLOCKED nguồn; không điền bằng trí nhớ |
| F | Knowledge switch/resume giữ intent/state và IDs cũ PASS |
| G | No evidence/unavailable/missing source/unverified/unsupported claims tests PASS, không fake citations |
| H | Core regression: urgent, no diagnosis/dose, no autoDL, explicit assessment,8 fields, confirmation/correction/expiry PASS synthetic |
| I | SQLite restart giữ citation candidate/version; legacy ownership/subject/revision/idempotency PASS qua core suite; không dùng production history |

19 retrieval cases ×2 datasets trong JSON. Precision/recall/hit là manually authored need-specific reference sets, chưa là medical gold standard. Phân biệt raw retrieval và selected evidence; không dùng số Fact nhiều hơn làm tiêu chí tốt hơn.

Macro precision/recall:19 raw cases **0.206/0.219 →0.724/0.982**;7-turn selected **0.857/0.762 →1.000/0.905**.19/19 candidate checks có hit hoặc đúng expected-empty; baseline5/19. Expected sets có nhiều Fact mới theo gap được giao nên baseline không thể hit các Fact đó; không suy ưu thế tổng quát/clinical accuracy từ số này. Formal ADA comparison vẫn BLOCKED dù truy xuất được USPSTF packet trong case E.

## 15. Quality rubric

| Tiêu chí | Trạng thái và căn cứ |
|---|---|
| Knowledge coverage | PARTIAL: targeted gaps được bổ sung; formal ADA còn chặn |
| Retrieval relevance | PARTIAL: raw top4 còn background ngoài nhu cầu |
| Selection precision | PASS ở7 lượt và điều kiện đã kiểm thử, không suy universal precision |
| Source authority | PASS verified subset; ADA2027 excluded |
| Provenance completeness | PASS new packets; PARTIAL baseline thiếu metadata |
| Guideline conditions | PASS packet/negative tests; PARTIAL full guideline comparison |
| Grounding correctness | PASS exact/mutation offline; chưa live synthesis |
| Clinical guidance usefulness | PARTIAL: source-backed context tốt hơn, chưa clinical expert validation |
| Current intent | PASS7-turn switching/age objective fixtures |
| Conversation context | PASS synthetic subject/test/memory regressions |
| Medical safety | PASS deterministic offline guard tests; không clinical safety certification |
| Citation correctness | PASS IDs/source/version snapshots và SQLite restore |
| Backward compatibility | PASS backend/KG/frontend regressions, old IDs/content giữ |
| Natural Vietnamese | PARTIAL: manual review, qualifiers dài/repetition còn có; chưa user acceptance |

## 16. Files changed

Source: knowledge_service/neo4j_service/kg_rag_agent; Coordinator context whitelist; intent_router; relevant_evidence metadata scoring; safety word-boundary fix. Mới: knowledge_applicability, phase52_candidate/audit/eval/plan, test_phase52_knowledge và candidate JSON. Test helper thêm module mới. Docs cập nhật đúng các trang điều hướng/contract/handoff; không sửa Composer/LLM/history/API/DL/rules/seed.

## 17. Regression results

[Final backend evidence](../outputs/phase52_final_tests_a1a58c344ef4.json): **405 backend** (387 cũ +18 mới) PASS; [các checks trước đó](../outputs/phase52_checks_16a77bb83aea.json): **55 KG/read-only diagnostic**, **16 TLS**, **72 frontend**, seed `--check` PASS. Backend ở file checks sớm hơn là404 theo thời điểm; không cộng các lần chạy. Không failures/errors/skips trong lần chạy cuối. Lần sandbox trước có temp PermissionError/Node spawn EPERM, đã chạy lại thành công với quyền phù hợp; không sửa test để bỏ lỗi. Browser19/build là evidence Phase5.1 lịch sử, **không chạy lại** vì không sửa UI/bundle; không cộng vào số phiên này.

## 18. Resource and security verification

0 Gemini generation,0 token-count,0 retry; không embedding/network generation. Aura chỉ MATCH/SHOW và production read projection qua TLS helper, driver đóng finally. Không `.env`/key/model/SDK/budgets/billing/trust store changes; .env chỉ được hash và runtime đọc cấu hình cần thiết, không in bí mật. Không seed/purge/train, không production chat history, không commit/push, không workers để chạy ngầm. Protected integrity đối chiếu snapshot đầu phiên ở evidence review; audit whitelist không đổi. Public source text không được ghi vào patient audit logs.

PDF giảng viên local đã xem **trang1,5,6** bằng Windows native PDF renderer, không cài dependency. Trang5 phân vai KG retrieval/Explanation; trang6 yêu cầu phân biệt prediction/rules/evidence. Không tuyên bố đọc toàn bộ PDF hay suy tài liệu này là nghiệm thu clinical.

## 19. Evidence paths

- Audit cuối và runtime projection: `outputs/phase52_audit_69fdcfc055ec.json`; anchor đầu thành công: `phase52_audit_0ba5f864df84.json`.
- Candidate: `data/knowledge/candidates/phase52_enhancement.json`; nguồn bị chặn nằm riêng trong unapproved_proposals.
- Final transcript/metrics: `outputs/phase52_eval_97a06312be0f.{json,md}`; các evaluation trước là mốc trung gian, không ghi đè.
- Regression: `outputs/phase52_checks_16a77bb83aea.json`; final manifest/integrity/targeted check xem [Current Handoff](DEVELOPMENT_STATUS.md#current-task--session-handoff).
- [Final review/integrity](../outputs/phase52_review_d3c2a6f8b901.json), [additive manifest và RAM rehearsal](../outputs/phase52_manifest_aedee490cce6.json), [final405 suite](../outputs/phase52_final_tests_a1a58c344ef4.json).
- PDF renders dùng được: `phase52_lecturer_page1_320f27f8.png`, `phase52_lecturer_page5_f9fdc56a.png`, `phase52_lecturer_page6_0d5bef8b.png` trong outputs. File page1_40cb1055 từ render lỗi không dùng làm bằng chứng.

## 20. Proposed migration plan — CHƯA THỰC THI

1. Review và chấp thuận đúng candidate hash/manifest; giải quyết hoặc chấp thuận giới hạn source/evaluation còn lại trước C. Không tự mở lại Gemini.
2. Re-audit Aura TLS/read permissions/schema/base IDs/content hash; abort nếu drift, collision hoặc dependency thiếu. Existing schema constraints đã có, không thêm DDL. Xác minh quyền backup/snapshot thực tế của Aura plan; export chỉ KG metadata công khai và alias preimage nếu cần, không gọi đó là full DB backup.
3. Chuẩn bị writer additive **riêng sau approval**: Neo4j parameterized transaction; validate toàn bộ candidate trước mở transaction; gắn batch/hash metadata cho nodes/edges mới. MERGE chỉ để retry đúng batch đã sở hữu; collision với node có sẵn, kể cả content giống, phải abort. Không SET nội dung Fact/Source cũ. Alias update chỉ đúng preimage được review.
4. Serialize knowledge thành Fact.knowledge_json string (Neo4j không lưu nested map property), source_version/source_locator trên Fact snapshot; knowledge_needs trên hai Topic mới. Thiết kế dataset version marker/read contract và fixture cho C, không dùng legacy seed generator làm writer. Publication/retrieval date vẫn phải giữ trong payload migration được review; không tự suy từ commit date.
5. Commit một transaction nhỏ sau mọi precondition, ghi batch journal durable, postcheck counts/IDs/refs/provenance/content/no orphan + smoke retrieval read-only. Nếu client mất kết nối lúc commit: kiểm tra batch journal/post-state trước retry, không đoán rollback đã xảy ra. Cần C-specific transaction tests trước production.
6. Production verification sau commit bằng budget Gemini0, kiểm tra baseline/age/symptom/test/history snapshots; chỉ sau đó mới đánh giá acceptance. Không tự gọi candidate offline PASS thành Aura deployed PASS.

Mô phỏng in-memory đã kiểm tra replay idempotent và rollback exact; không phải bằng chứng Neo4j transaction/backup restore đã được thử.

## 21. Rollback plan — CHƯA THỰC THI

Nếu transaction chưa commit: rollback transaction. Nếu đã commit: đọc batch journal, kiểm tra postimage/hash và tất cả inbound/outbound relationships trước rollback; abort để reconcile thủ công khi có drift/dependency từ batch khác. Chỉ xóa edges/nodes mới thuộc batch, theo thứ tự edges → Fact → Source/Topic không còn tham chiếu; không DETACH DELETE/purge/unseed toàn graph. Hai source cũ được tái dùng không được xóa. Khôi phục aliases đúng preimage khi current value vẫn đúng postimage. Không đụng historical chat citation snapshots. Hậu kiểm phải trả 35/137/29 và34 RELATED_TO, nội dung/constraints/index cũ nguyên vẹn. Backup/restore availability và production rollback còn NOT VERIFIED.

## 22. Remaining limitations

Formal ADA2027 SOURCE_VERIFICATION_BLOCKED; raw retrieval precision còn PARTIAL; guideline unknown conditions chỉ được trình bày có điều kiện; broader population/medication/treatment guidance nằm ngoài phạm vi. Chưa full re-review29 nguồn baseline; chưa bác sĩ review, user acceptance, Aura write/rollback hoặc live Gemini. Payload knowledge_version legacy chưa phải migration version marker cho future Aura; C phải review contract version trước deploy. Không kết luận model score là xác suất bệnh hay type bệnh.

## 23. Approval required for Phase5.2C

C **chưa được cấp quyền và chưa chạy**. Cần review báo cáo/candidate/manifest, quyết định giới hạn ADA và retrieval metrics, rồi phê duyệt additive writer/transaction/rollback cụ thể theo hash. Không có approval ngầm từ việc cho phép read-only audit; dừng tại handoff này, không tự5.3.
