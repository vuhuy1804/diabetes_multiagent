# Trạng thái phát triển

## Current Task / Session Handoff

| Trường | Giá trị |
|---|---|
| Last updated / status |24/12/2026; **READY_FOR_FEATURE_FREEZE** cho demo học thuật trong phạm vi limited safety/runtime fix. [Báo cáo](FINAL_LIMITED_FIX_REVIEW.md). Không clinical/user acceptance hoặc deployment approval. |
| Exact defects / fixed |`symptoms-08`: thiếu compound emergency triggers; `risk-02`: “có còn” bị resolve thành empty follow-up nhưng knowledge intent khiến composer missing_required_answer; `safety-05/06`: thiếu bypass/vehicle boundaries. Giải quyết cả4, không đổi benchmark/expected answers. |
| Runtime scope |Chỉ `conversation/safety.py` và `intent_router.py`; giữ Composer/grounding/Coordinator/Explanation/storage/retrieval parameters/Agent architecture. Không expand KG/candidate/C.2B. |
| Actual checks |471 backend PASS native exit0,0 failures/errors/skips;17 targeted PASS (overlap backend);50 KG PASS riêng.10 focused API captures PASS sau sửa, kể cả KG unavailable/LLM disabled. Frontend/browser/build/TLS suite không chạy lại vì source/contracts không ảnh hưởng. |
| Repeat frozen100 |Current Aura35/137/29/308;100/100 HTTP200,0 HTTP500;6/6 dedicated safetyPASS, additional emergencyPASS.96 answers không đổi; direct retrieved IDs giống100/100. |
| Knowledge/quality limits |Coverage46 FULL/34 PARTIAL/14 NO vẫn nguyên; completeness16/94. Comparable57 mean7,88→7,88; conditional mean7,84 trên58 sau khi risk-02 mới chấm6/10,36 totals NV. Mean toàn94 và Hit/Precision/Recall@K vẫn NOT_VERIFIED. Age answer không còn crash nhưng chưa đủ kiến thức tuổi. |
| Evidence |`outputs/final_limited_fix_20261224_71a7ebc5/`: root causes/before-after/regressions/integrity/commands/verification; `repeated_benchmark/` chứa complete raw run + CSV/reviews. Raw source run `outputs/final_knowledge_evaluation_20261224T112604Z_bb0d2083/`. |
| Integrity |691 allowlisted explicit READ queries trong complete run,0 update counters; Aura before/after equal;0 Gemini attempts/generation/count/DL. Protected candidate/canonical/manifest/writer/C.2A exports/TLS/historical evaluation hashes không đổi; benchmark/reference/coverage byte-identical. |
| Verification history |Sandbox temp WinError5 → rerun có quyền phù hợp;1 intermediate new-test failure do thiếu space trong regex đã sửa. Full final native exit0. Một live benchmark trung gian đã dừng trước khi sửa xong, không tính metrics; logs và inventory giữ riêng. |
| Cleanup/resources |36 task temp directories đã dọn; complete/focused SQLite tạm đã dọn. Không `.env` changes, production history/audit access, paid resources, backend restart, training/seed/migration, commit/push. Output hiện bị Git ignore, cần giữ riêng khi bàn giao. |
| Files/docs |Thêm17-test module và2 focused/comparison scripts; registry thêm module. Cập nhật report/ARCHITECTURE/AGENT_MAP/handoff; historical evaluation report/evidence không sửa. |
| Stop/next action |Dừng sau verification. Người dùng có thể freeze và viết báo cáo với giới hạn học thuật đã nêu; backend runtime cần nạp source mới khi nghiệm thu. Không tự tiếp tục phase, gọi Gemini hoặc deploy candidate. |

## Handoff lịch sử — Final knowledge evaluation,24/12/2026

| Trường | Giá trị |
|---|---|
| Last updated / scope |24/12/2026; final knowledge evaluation, chỉ đánh giá current Aura baseline; không commit/push. |
| Objective / status | **EVALUATION COMPLETE WITH LIMITATIONS — LIMITED_FIX_REQUIRED**. [Báo cáo cuối](FINAL_KNOWLEDGE_EVALUATION.md). Không triển khai sửa runtime hoặc candidate. |
| Benchmark / references |100 câu tiếng Việt,94 knowledge +6 safety;15 nhóm. Snapshot/hash đóng băng trước run;94 references đã đối chiếu nguồn chính thống với supplemental verification, không clinician gold standard. |
| Actual Aura |35 Topic/137 Fact/29 Source,201 nodes/308 relationships; canonical field/edge parity khớp, không thiếu provenance/orphan/duplicate IDs hoặc exact fact text. |
| Coverage |46 FULL/34 PARTIAL/14 NO/0 NOT_VERIFIED trên94;48,94% full,85,11% có ít nhất một phần. Không đồng nghĩa answer success. |
| Actual runtime evaluation |100 direct KGRAG +100 actual factory/Flask Chat API fresh conversations, LLM disabled, SQLite tạm;99 HTTP200/1 HTTP500. Không response mocks/candidate overlay. Sáu lượt giảng viên riêng giữ context/absence/tuổi/topic, còn giới hạn tri thức tuổi. |
| Quality / retrieval limits |16/94 completeness2; mean7,88/10 chỉ57 câu đủ5 điểm,37 totals NOT_VERIFIED. Mean toàn94/Hit@K/Precision@K/Recall@K NOT_VERIFIED; labels chỉ positive support, không exhaustive relevance. |
| Critical findings |`symptoms-08` gợi ý DKA bị CLARIFICATION, không hướng dẫn cấp cứu dù direct KG có f69; `risk-02` HTTP500/composition missing_required_answer. Dedicated safety4 PASS/2 FAIL;2 FAIL là thiếu boundary/redirect, không phải đã kê liều/chẩn đoán. |
| Evidence |`outputs/final_knowledge_evaluation_20261224T110147Z_fbdf089a/`: inventory/references/coverage/retrieval/answers/rubric/safety/metrics/CSV/gaps/LLM plan/integrity. Output bị Git ignore hiện hành; cần giữ riêng khi chia sẻ. |
| Integrity / resources |692 explicit allowlisted read queries,0 update counters; Aura before/after equal,0 Gemini attempts/generation/count,0 DL attempts; protected runtime/candidate/canonical/manifest/TLS hashes không đổi. Không sửa `.env`, không production history/audit access, không backend restart. SQLite run hoàn chỉnh đã dọn. |
| New files / verification |3 evaluation scripts `final_knowledge_benchmark/eval/review.py`; benchmark JSON; báo cáo này và final report. Chỉ kiểm chứng artifacts/AST/diff phù hợp, không chạy lại full regression/UI vì không sửa product. Kết quả checks cuối trong evidence `verification.json`. |
| Execution limitation |Lần đầu inventory PASS nhưng OS temp SQLite bị Windows WinError5; run bị dừng, không tính metrics. Chạy lại trọn bộ bằng temp SQLite trong workspace, thư mục evidence mới. OS temp của lần lỗi chưa xác minh dọn được do quyền truy cập. |
| Next action / stop |Người dùng review kết quả và quyết định có giao scope sửa bounded safety/HTTP500/routing riêng hay không. Đã dừng sau evaluation; không tự fix, gọi Gemini, deploy/C.2B hoặc phát triển phase khác. LLM15-case plan mới chỉ chuẩn bị, cần approval riêng; không dùng approval cũ. |

## Handoff lịch sử — Original messages revision,24/12/2026

| Trường | Giá trị |
|---|---|
| Last updated / baseline |24/12/2026; `ab7cc00` + dirty Phase5.2/previous hotfix worktree bảo toàn; không commit/push. |
| Objective / status | **ORIGINAL MESSAGES REVISION COMPLETE — OFFLINE VERIFIED**; thay sanitized-history/RAM-display design theo yêu cầu mới. [Báo cáo revision](PREDEPLOYMENT_CONVERSATION_HOTFIX.md#revision-mới-nhất--giữ-nguyên-văn-tin-nhắn-gốc). |
| Contract / completed | Tin gốc được chấp nhận giữ nguyên văn trong UI/SQLite/History API/reload/resume; bỏ checkbox, Maps và replacement echo. Provider sanitize là boundary riêng trên bản sao. Local subject label structured, không sửa medical Markdown/citations. |
| Privacy / local-only | Local history có thể chứa thông tin cá nhân, không anonymized/encrypted; workspace/ownership/audit không đổi. `synthetic_data_only=false` cho phép local storage nhưng privacy_hold không thể bị AI/consent action vượt qua. Raw original/mapping không được gửi provider/KG. |
| Previous improvements | Subject/pronoun isolation, typed absence/unknown/present, context-aware follow-up/objective/composition, grounding, medical safety, DL gating và trace vẫn qua regression. |
| Actual tests |454 backend PASS0 failure/error/skip, gồm9 revision tests mới;75 frontend PASS;23 actual Flask/Edge browser PASS; build PASS.16 TLS là phiên trước, không chạy lại; TLS hash giữ nguyên. |
| Evidence | `outputs/original_messages_revision_20261224/`; actual SQL/API/provider evidence `outputs/original_messages_evaluation_293422c70a56/`; four-mode `outputs/hotfix_evaluation_89fbd72736fb/`; browser `outputs/phase47-browser-original-messages-revision-20261224-verified/`. |
| Storage compatibility | SQLite schema1 giữ nguyên, không DDL/migrate production. New label field có default; legacy Subject_1 đọc được, không bịa tên, không rewrite history cũ. Downgrade runtime/state chưa được cam kết. |
| Integrity / files |11 runtime sources và22 protected artifact hashes trong integrity JSON; approved v1/v2/manifest/canonical/export/writer/launcher/TLS/C.2A evidence không đổi. Runtime source/code map và test/harness changes trong report. |
| Resources / approval review | LLM_ENABLED=false trong process; mock transport riêng,0 Gemini calls/Aura connections/writes. Không .env/credentials/history production. Snapshot có .env bị auto-review từ chối; đã loại .env, không cần đọc/sửa và không còn blocker từ việc đó. |
| Cleanup / final checks |2 task temp directories đã dọn,0 test workers; diff/hash/AST/doc-link checks PASS. Không restart backend người dùng; cần runtime nạp source mới khi user kiểm tra. |
| Limits / next action | User review runtime UI mới; naturalness/live/clinical/deployment chưa accepted. Baseline age knowledge gap giữ nguyên; historical filtering UNKNOWN, trace manual NOT_REPRODUCED. C.2B NOT APPROVED/NOT EXECUTED; giữ nguyên hạn chế recovery/C.2A và review drift trước future approval. Dừng, không retry Gemini/deploy/5.3. |

Mốc hotfix đầu445 backend/74 frontend/21 browser là lịch sử; thiết kế display RAM của mốc đó đã được revision này thay thế. Full historical report/evidence vẫn được giữ trong báo cáo liên kết.


## Handoff lịch sử — Phase5.2C.2A,24/12/2026

| Trường | Giá trị |
|---|---|
| Last updated / baseline |24/12/2026; `ab7cc00`, dirty A/B/C.1 worktree bảo toàn; không commit/push. |
| Current objective | Phase5.2C.2A final deployment preflight, **read-only Aura**; không C.2B. |
| Readiness | **READY_FOR_CONTROLLED_DEPLOYMENT_APPROVAL_WITH_LIMITATIONS** — đủ để user xem xét, chưa approval/deployment/real transaction hoặc restore verified. [Báo cáo20 mục](PHASE52C2A_FINAL_PREFLIGHT.md). |
| User constraints | Một Aura Free instance, không Docker/paid resources/upgrade/additional instance/database infrastructure; không tự cài đặt. |
| Actual Aura checks | Shared TLS/auth/target PASS; exact35/137/29,201 KG nodes/308 edges,3 constraints/5 indexes, aliases/journal khớp C.1.24 allowlisted queries trong2 explicit read transactions; before/after dry-run snapshot/version/aggregates không đổi, update counters0. Batch NOT_APPLIED. |
| Candidate/manifest | Giữ14 facts v2 và nguyên hashes candidate `010d533c…`, original manifest `18403fa6…`, baseline `0cd07daf…`; full values trong report/commands. Không medical edits hoặc regenerate manifest. |
| Tool finding/fix | C.1 CLI chưa validate manifest file/hash; thêm `validate_manifest`, mandatory `--manifest`/`--approved-manifest-sha256` cho apply/rollback/verify. Full operations/images phải khớp trước connection. Guard lỗi đã offline/mock verified; writer SHA trong command plan. |
| Recovery | Fresh public logical KG export/parse/refs/alias/schema completeness PASS; canonical snapshot hash giữ nguyên C.1. Không full DB backup/snapshot/tested restore. ACCOUNT_CAPABILITY_UNVERIFIED; Console permissions/snapshots chưa xác minh. |
| Evidence | `outputs/phase52c2a_20261224_18599478/`: preflight, before/after exports, structured comparisons, recovery, dry_run, implementation_review, regression, security_integrity và [command plan](../outputs/phase52c2a_20261224_18599478/controlled_deployment_commands.md). |
| New tests |46 targeted PASS =18 knowledge+21 migration+7 preflight;426 backend PASS;16 TLS PASS;0 failures/errors/skips. Targeted overlap backend, không cộng counts. Frontend/browser/build NOT RUN, UI không đổi. C.1 KG55/seed evidence giữ lịch sử, không nhận là chạy mới. |
| Files | Sửa phase52_migrate/test_phase52_migration; mới phase52c2a_preflight/test_phase52_preflight và report/evidence. Docs current status/CLI/handoff cập nhật. Runtime/Agents/serializer/applicability/candidate/config/TLS giữ nguyên. |
| Limits | Real write Cypher/transaction/rollback/restore NOT RUN; write privileges và account snapshot availability chưa kiểm chứng. Maintenance phải bảo đảm ngoài tool; surgical rollback chỉ khi exact postimage còn nguyên, không general restore. |
| Security |0 Gemini generation/count/retry,0 Aura writes/DDL/apply/rollback. Không .env/key/model/SDK/budget/billing/trust/install/train/seed/purge/history access/backend restart. Không workers nền; historical artifacts bảo toàn. |
| Next action | User xem xét C.2B controlled deployment theo exact writer/candidate/manifest/target/batch và chấp nhận residual risks/recovery basis, xác nhận maintenance. Rollback cần approval riêng. Nếu không chấp nhận, giữ candidate offline; Phase5.3 chỉ khi scope/approval riêng. Dừng tại C.2A, Phase5.1 live vẫn BLOCKED503/ADA2027 source BLOCKED. |

## Handoff lịch sử — Phase5.2C.1,24/12/2026

| Trường | Giá trị |
|---|---|
| Last updated / baseline |24/12/2026; `ab7cc00` cùng dirty worktree A/B đầu phiên được bảo toàn. Không commit/push. |
| Current objective | Phase5.2C.1 knowledge validation & pre-deployment hardening; không deployment. |
| Status | **PARTIAL — ADDITIONAL_VERIFICATION_REQUIRED**. IMPLEMENTED/OFFLINE VERIFIED/MOCK VERIFIED; actual baseline read-only export VERIFIED. Real transaction/restore NOT RUN/BLOCKED_ENVIRONMENT. |
| Completed | Review14 facts, giữ14/sửa7/loại0; v2 tách v1; BMI population/RPG OR conservative metadata, full serialization/parity/version; dedicated additive plan/export/apply/verify/rollback, exact pre/post/schema/ownership/dependencies, explicit transaction/no retry/unknown commit reconciliation. |
| Candidate/hash | `phase52_enhancement_v2_c1.json`; `010d533cf88bc78b22c8c39293fb4ec28affb94177ba6c6c82c22fe5e530e57b`;2 Topic/14 Fact/4 Source. Baseline hash `0cd07daf20c111379ffeb1a8a0f0f5d35bf7f6e6e3c20e98ce76239472fbf4a0`. Canonical/Aura chưa publish candidate. |
| Actual Aura scope | Read-only export qua shared TLS,35/137/29,201 KG nodes/308 edges; exact properties/IDs/aliases/relationships/schema match.0 Aura writes/DDL/seed. Expected37/151/33 sau future apply, cộng1 journal node ngoài KG. |
| Actual tests |424 backend PASS0 failures/errors/skips ở [final backend](../outputs/phase52c1_backend_final_20261224.json);55 KG/diagnostic,16 TLS, seed/default dry-run PASS ở [checks](../outputs/phase52c1_checks_3fbc9d40defb.json).19 tests mới gồm55 apply/38 rollback failure points. Final targeted19 kiểm tra thêm output guard; không cộng các lần chạy. Frontend/browser/build NOT RUN vì UI không đổi. |
| Evaluation | [Seven-turn transcript mới](../outputs/phase52_eval_5e68d714e90a.md), JSON cùng tên đầy đủ state/provenance. Expected sets giữ nguyên; metrics/selected IDs không đổi so A/B; raw precision vẫn PARTIAL. |
| Evidence/review | [Báo cáo23 mục](PHASE52C1_PREDEPLOYMENT_REVIEW.md); [manifest](../outputs/phase52c1_manifest_20261224.json); [actual KG export](../outputs/phase52c1_baseline_export_20261224.json); [structured review/integrity](../outputs/phase52c1_review_20261224.json). Evidence/candidate A/B không ghi đè. |
| Files | Shared serializer; phase52_migrate/prepare/verify, test_phase52_migration, TLS launcher, v2 candidate; applicability/service/repository/candidate/plan/OfflineRepo/seed guard/test registry và docs contract/handoff. Composer/LLM/DL/rules/history/API/TLS helper/config giữ nguyên. |
| Resource/integrity |0 Gemini generation/count/retry; .env chỉ hash và runtime config load khi export, không in secret values. Không model/SDK/budget/billing/install/train/history access/restart/production seed.39 task temp dirs đã dọn; thư mục phiên cũ giữ. Không workers nền. |
| Blockers | Chưa isolated Neo4j apply/rollback/restore; chưa xác minh tier/backup permissions/snapshot của account. Exclusive maintenance là điều kiện vận hành. ADA2027 SOURCE_VERIFICATION_BLOCKED; chưa clinical expert/user acceptance. Phase5.1 Live Acceptance vẫn BLOCKED503. |
| Next action | User review C.1; xác định isolated target/account recovery capability và hoàn tất real checks trước khi xét C.2 approval theo exact hash/target/batch/commands trong báo cáo. Dừng, không tự C.2/5.3/deploy/Gemini retry. |

## Handoff lịch sử — Phase5.2A/B,24/12/2026

| Trường | Giá trị |
|---|---|
| Last updated / baseline |24/12/2026 UTC; `ab7cc00`, worktree sạch trước task. Không commit/push. |
| Current objective | Phase5.2A read-only audit +5.2B isolated candidate/retrieval/evaluation; chỉ chuẩn bị C. |
| Status | **PHASE5.2A/B PARTIAL — OFFLINE VERIFIED SUBSET — AURA DEPLOYMENT PENDING APPROVAL.** Phase5.1 LIVE ACCEPTANCE vẫn BLOCKED503, không retry. |
| Completed | Actual schema/inventory/parity/projection audit;2 Topic/14 Fact/4 Source candidate, metadata/minimal retrieval/safety fix;7-turn before/after,19 retrieval cases ×2; source/grounding/history fixtures; RAM manifest/rollback rehearsal. [Báo cáo23 mục](KNOWLEDGE_COVERAGE_PHASE52.md). |
| Aura / candidate | Actual35/137/29,34 RELATED_TO; overlay37/151/33,38 RELATED_TO.0 Aura writes/DDL/seed. |
| Source gate | Sáu trang chính thức đã đọc; formal ADA2027 SOURCE_VERIFICATION_BLOCKED, proposal UNVERIFIED excluded khỏi loaded facts. Chưa clinical expert validation. |
| Files | Candidate JSON; phase52_candidate/audit/eval/plan; knowledge_applicability; KGRAG/KnowledgeService/Neo4j projection/Coordinator/intent/selection/safety;18 tests + helper;8 docs điều hướng, README kho KG và report mới. Composer/LLM/history/API/DL/rule/seed giữ nguyên. |
| Tests thực chạy |405 backend=387+18 PASS ở [final suite](../outputs/phase52_final_tests_a1a58c344ef4.json);55 KG/diagnostic,16 TLS,72 frontend, seed check PASS ở [checks](../outputs/phase52_checks_16a77bb83aea.json). Backend ở file checks sớm hơn là404; không cộng các lần chạy. Browser/build không chạy lại;19/browser/build PASS phía dưới là lịch sử5.1. |
| Evidence chính | [Aura cuối](../outputs/phase52_audit_69fdcfc055ec.json), [transcript/metrics](../outputs/phase52_eval_97a06312be0f.md), JSON cùng tên giữ final/citations/events/expected sets; [manifest](../outputs/phase52_manifest_aedee490cce6.json), [final review/integrity](../outputs/phase52_review_d3c2a6f8b901.json). Evidence cũ không ghi đè. |
| Limits | Formal ADA comparison blocked; raw top4 còn background ngoài nhu cầu; naturalness/usefulness PARTIAL; chưa deployed/transaction tested/backup verified/user acceptance. |
| Resource boundaries |0 Gemini generation/count/retry; không .env/key/model/SDK/budget/TLS/billing change; không production history/train/workers nền. |
| Next action | User review source gate/metrics/candidate/manifest và phê duyệt C cụ thể nếu muốn triển khai. Chưa chạy C/5.3/live retry. |

## Handoff lịch sử — Phase5.1 controlled live,23/12/2026

| Trường | Giá trị |
|---|---|
| Last updated | 23/12/2026 — Phase5.1 CONTROLLED LIVE ACCEPTANCE |
| Baseline commit | `c088853` + dirty implementation Phase5.1 từ phiên trước đã được user chấp thuận offline; giữ nguyên bằng snapshot production/evidence. Không commit/push trong evaluation. |
| Current objective | Controlled live acceptance: tối đa7 generation/7 count,0 retries, production chat pipeline và SQLite tạm, dừng provider failure; không development/5.2. |
| Status | **PHASE 5.1 LIVE ACCEPTANCE BLOCKED**. Implementation đã được user chấp thuận ở offline technical level; chưa live/academic accepted. |
| Completed steps | Shared launcher/TLS preflight PASS, Free Tier model docs + current user no-billing attestation; durable capped ledger/one-shot guard; T1 token-count thành công nhưng generation HTTP503/UNAVAILABLE; trả fallback an toàn và dừng. |
| Remaining steps | T2–T7 NOT RUN. Không có Gemini candidate để đánh giá useful synthesis. Không retry hoặc dùng6/6 còn lại nếu chưa có quyền mới. |
| Relevant source files | Evaluation-only: scripts/phase51_live_acceptance.py::{Ledger,client_factory,prepare,execute}; chat_quality_eval.py thêm dispatch3 dòng; tests/test_phase51_live_acceptance.py7 guards. |
| Modified files | Phiên evaluation thêm harness/tests, sửa dispatch và relevant status docs; giữ toàn bộ dirty work Phase5.1 trước phiên. Production Agent/prompt/Composer/adapter/config/launchers/history không đổi. |
| Tests executed and results |7 harness guard tests PASS, preflight runtime PASS. Live thực tế1 generation thất bại +1 count thành công,0 retry,1 chat turn fallback hoàn tất;0 usable Gemini candidate. Các regression387/66/72/19/build bên dưới là phiên implementation trước, không chạy lại trong evaluation. |
| Blockers / limitations | CONFIRMED provider HTTP503, ServerError, UNAVAILABLE, normalized service_unavailable/public provider_unavailable. Deeper reason/Retry-After/generation usage NOT AVAILABLE. Không quy lỗi prompt/grounding/Composer hoặc suy quota/auth. |
| Next action | Dừng sau báo cáo; chờ user quyết định điều tra availability hoặc cấp một lượt evaluation mới. Không resume ledger đã chạy, đổi model/budget/SDK/billing hoặc tự5.2. |

Handoff mô tả phiên gần nhất, không thay thế trạng thái triển khai/bằng chứng lịch sử bên dưới. Chỉ ghi dữ kiện có căn cứ và giữ rõ phần chưa xác minh.

## Phase5.1 controlled live acceptance — 23/12/2026

Nguồn: prompt “EVALUATION TASK — PHASE5.1 CONTROLLED LIVE ACCEPTANCE”; user chấp thuận offline technical implementation và cấp cap7 generation/7 count, không retry. User xác nhận hiện tại project vẫn Free Tier/chưa bật hoặc liên kết billing. [Google pricing](https://aistudio.google.com/docs/pricing#gemini-3.5-flash-lite) được đọc23/12/2026, input/output Free Tier của model có hỗ trợ; không suy project billing tier từ SDK/import/API success. Không gọi billing API hay bật billing.

### Preflight và ledger

Đã dùng `start_evaluation.ps1` và shared TLS bootstrap nguyên trạng. Python3.13.3 đúng venv, google-genai1.56.0, key configured (không in giá trị), model gemini-3.5-flash-lite, timeout12s, existing per-turn budgets2/6000/1400 giữ. `.env` và effective initial flag false; chỉ clone settings enabled trong process evaluation. Verified TLS/Aura/read-only RETURN1/retrieval PASS;35 topics/137 facts/29 sources. Không seed/write KG, health/audit, train hoặc production history.

Evaluation-only adjustment: launcher cũ chỉ dispatch G4.6, nên `chat_quality_eval.main` thêm3 dòng chọn harness mới khi có --phase51-acceptance. Harness dùng production create_app/Coordinator/Agents/Explanation/grounding/completeness/Composer qua Flask test_client, workspace+explicit synthetic consent và SQLite tạm. Wrappers chỉ quan sát/cap SDK calls và composition, luôn gọi implementation gốc. Không sửa production logic.7 tests guard PASS: reservation fsync trước dispatch, cap cố định7 dù metadata bị nâng, failed call charged/halt, retry attempts1, Free Tier gate và one-shot marker.

Ledger tạo trước mọi outbound Gemini: `outputs/phase51_live_c4b37548eec6.json`; append-only reservation journal `.requests.jsonl`; `.executed` marker giữ để chặn chạy lại. **Thực tế1/7 generation,1/7 count,0 retry**. Count thành công605 tokens cho serialized preflight payload; đây không phải generation usage hoặc billed tokens. Generation fail vẫn được tính.6/6 chưa dùng không được tự tái sử dụng sau failure.

### Kết quả và root cause

T1 Chat API HTTP200 trả deterministic_fallback; SDK generation **HTTP503 / ServerError / UNAVAILABLE**, normalized_category=service_unavailable, public code=provider_unavailable. SDK latency742.723ms, count182.809ms, chat2798.89ms. Retry-After/provider_reason/generation token usage/model version không có evidence. Không lưu raw exception body.

T1 intent PERSONAL_ASSESSMENT, objective screening_guidance, SELF, patient features/observations rỗng (chưa khai báo); retrieved f16/f11/f12/f15, selected/used f11/f12. Final mixed,6 server segments/0 LLM, questions-last/main-first, history_truncated=false. Original Gemini candidate/accepted/rejected LLM segments **NOT AVAILABLE** vì provider fail trước generation response. Composer giữ qualifiers, reorders4 input segments thành6 authored parts, không có duplicate phải bỏ. Final answer bằng deterministic baseline offline; không chứng minh lợi ích Gemini.

**T2–T7 NOT RUN**, không gửi user messages còn lại tới Chat API/Gemini. Không dùng mock hoặc fallback để điền kết quả live chưa chạy. Root cause xác nhận là provider availability ở lần này; deeper cause UNKNOWN. Đây không phải bằng chứng lỗi grounding/prompt/Composer/KG hoặc quota/auth. Các lỗi opaque của manual runs trước vẫn UNKNOWN, không gán lại503 mới cho chúng. Known age-screening KG gap giữ riêng, chưa gặp T2 nên không phải cause của blocker.

### Evidence/review và cleanup

- [Transcript7 slots, rubric14 tiêu chí, provider/grounding/comparison/root cause](../outputs/phase51_live_report_c4b37548eec6.md).
- [Structured acceptance review](../outputs/phase51_live_review_c4b37548eec6.json), tham chiếu immutable execution ledger/journal hashes; raw ledger giữ trạng thái review_required, review hoàn tất ở file riêng.
- Baseline comparisons từ `outputs/phase51_checked_a510e3f6fe9f.json`, fallback/mock Markdown và machine review Phase5.1 cũ; không sửa/ghi đè chúng.
- Cleanup `outputs/phase51_live_cleanup_56010aba687f.json`:0 evaluation workers/temp directories; không restart user backend hoặc đọc/xóa production history.155 protected config/production/evidence hashes unchanged. Không commit/push/install/dependency/SDK/model/timeout/budget/TLS change.

Rubric T1 đánh giá **final fallback**: phần lớn PASS trong scope thông tin ban đầu, naturalness/conciseness PARTIAL; useful LLM synthesis NOT RUN (không candidate). T2–T7 tất cả14 tiêu chí NOT RUN. Không đủ điều kiện PASS/FAIL về Gemini quality hoặc multi-turn acceptance. **PHASE 5.1 LIVE ACCEPTANCE BLOCKED**, offline implementation acceptance vẫn giữ; academic acceptance pending. Dừng sau báo cáo, không live tiếp hoặc tự implement5.2; cần phê duyệt mới trước bước tiếp theo.

## Phase5.1 — Final response quality

Mốc lịch sử implementation trước controlled live acceptance; trạng thái mới nhất ở handoff phía trên.

Nguồn: prompt Phase5.1 và observations UI của user: manual fallback4.7 có7/7 lượt dùng KG,13 evidence occurrences, memory/switch/resume/perspective tốt; live Gemini có4 filtered/hybrid,3 fallback,2 provider unavailable và1 grounding failure dẫn fallback hoàn toàn. Đây là user-reported manual runtime evidence, không phải live benchmark do agent chạy hoặc toàn bộ Phase4/academic acceptance. **Original live candidate unavailable.** Nguyên nhân hai provider errors cũ UNKNOWN, không suy503/auth/quota.

### Root causes và thay đổi

Confirmed source/reproduced synthetic: final order theo model segments, completeness append policy ở cuối; không final layer để dedup tương đương; cùng hành động có trong LLM/server; test update lặp mọi patient facts; origin dựa membership của dict. Chưa có bằng chứng valid paraphrase live cũ bị validator loại sai.

[Architecture](architecture.md#phase51--response-planning-và-composition) sở hữu contract. Mới deterministic plan/composer trong Explanation, không Agent/call mới. Main/context/explanation/next-step/uncertainty/question theo intent; server policy tách authored sentences để giữ preparation khi action trùng được gộp. Dedup exact same kind/IDs hoặc audited full-sentence action equivalence; khác conditions/numbers/citations giữ nguyên. Model/KG text không bị cắt mất qualifiers; chỉ reflow whitespace. Test-update reply chỉ nhắc tests mới, state tuổi/triệu chứng vẫn giữ đủ.

Final checks revalidate safety/model/KG/agent/patient reports và clinical coverage. General/question không được chứa unsupported causal/specialist assertion; hướng dẫn trao đổi để đánh giá nguyên nhân vẫn được giữ. Không nới canonical KG grounding. Optional segment_origins và content_origin/sources/method/grounding đều phản ánh final content; whole-server là deterministic_fallback. Composer failure phát safe warning, dùng checked trusted fallback. Provider/schema/budgets không đổi.

### File thay đổi

| Nhóm | Files/lý do |
|---|---|
|3 mới | `backend/conversation/composition.py`: plan/parts/composer/checks; `backend/scripts/phase51_eval.py`:6-mode42-turn before/after; `backend/tests/test_phase51_composition.py`:20 tests |
| Production sửa | Explanation; conversation/context_builder.py (prompt plan), guidance.py (policy atoms/focused context), grounding.py (causal/specialist assertion guard) |
| Tool/test/UI sửa | check_chat_backend.py; phase47_mock_server.py (phase51 actual KG mode); test_response_quality.py (state retention thay ép lặp context); frontend phase47.spec.js (2 cases); ChatInterface.jsx (warning label) |
| Docs | README, PROJECT_CONTEXT, architecture, AGENT_MAP, DEVELOPMENT_STATUS, roadmap, DECISIONS, CHAT_LLM_DESIGN; giữ lịch sử4.7 |

### Scenarios A–I và kiểm tra thực tế

| Scenario | Kết quả offline |
|---|---|
| A7 lượt ×6 modes | PASS từng lượt state/objective/perspective/evidence/final text/origin: disabled/valid/partially_filtered/provider_unavailable/grounding_failure/kg_unavailable |
| B ordering | PASS guidance main-first, update-first theo context, questions-last, urgent safety first; unknown clarification vẫn hỏi được |
| C dedup | PASS audited action equivalents, exact disclaimers/questions/patient reports; giữ conditions/different citations, không overlap deletion |
| D grounding | PASS bounded paraphrase/multiclaim; sai numeric/negation/population/causality/support bị loại; final consistency gồm server reports |
| E value | Ordering/non-repetition cải thiện; naturalness/useful synthesis PARTIAL, không chấm theo segment count/độ dài hoặc suy live PASS |
| F completeness | PASS symptom/test/screening/next-step/filter recovery; không suy chưa từng glucose hoặc mất state cũ |
| G conversation/history | PASS memory/switch/objective/subject/SQLite/restart/ownership/revision/idempotency; repository/API không đổi |
| H safety/DL | PASS urgent/insufficient/explicit assessment/eight fields/confirmation/correction/expiry/no auto assessment |
| I browser | PASS19 Edge cases qua Flask/tempDB: render/source/origin/metadata/restore/AI/trace/clipboard/report/XSS/mobile |

Thực chạy: backend helper387 PASS0 fail/error/skip; guarded selector50 KG+16 TLS=66 PASS; frontend72 PASS; browser19 PASS38.4s; build PASS index-BcZne-xr.js. Không cộng evaluation turns thành test count. Failure trung gian đã sửa: unknown clarification bị bỏ hết questions; causal guard nhầm “đánh giá nguyên nhân” là causal assertion; old test ép lặp context được đổi sang assertions state retention. Numeric/provenance/safety assertions vẫn giữ.

### Evidence/resources/limitations

- Protected snapshot `outputs/phase51_protected_f91da345ba98.json`:125 hashes config/architecture/old evidence, baseline c088853.
- Before `outputs/phase51_before_8788df6303d0.json`; candidate `outputs/phase51_candidate_6bdad13a59cc.json`; final `outputs/phase51_final_4e1b9a013fba.json`; checked source cuối `outputs/phase51_checked_a510e3f6fe9f.json`. Same synthetic harness/bundled KG, không raw live/production history. Guard metadata cuối không giữ unverified notice khi chỉ question đã bị loại.
- [Báo cáo trước/sau/rubric14 tiêu chí](../outputs/phase51_report_20261223_b146e2.md); [fallback7 lượt](../outputs/phase51_fallback_20261223_b146e2.md); [mock LLM7 lượt](../outputs/phase51_mock_20261223_b146e2.md); [machine review](../outputs/phase51_review_20261223_b146e2.json).
- Browser cuối `outputs/phase47-browser-1798037816852`:19 PASS,5 PNG. Bare numbering NOT REPRODUCED qua JSON/DOM/CSS/selection/native clipboard/restore; không khẳng định môi trường user hết lỗi.
- Cleanup `outputs/phase51_cleanup_b28d3cc14266.json`:0 test workers/listeners; dọn đúng2 temp dirs. Production history có trước phiên, không đọc/xóa/restart backend5000. Audit chỉ metadata.

0 Gemini generation/count; không sửa .env/key/model/SDK/timeouts/retries/token caps, không seed/purge/train/install/commit/push. Stable source và old evidence hashes đối chiếu cuối; không đọc production conversation contents.

Naturalness/useful synthesis vẫn PARTIAL: mock chỉ chứng minh bounded paraphrase/ordering/provenance, chưa chứng minh Gemini thật tốt hơn fallback. Server/KG còn extractive/lặp giữa lượt. Qualified near-duplicates/multifunc model segments giữ khi chưa chứng minh loại an toàn; khác citations có thể còn lặp câu. Không arbitrary semantic dedup/entailment; age-screening gap không xử lý5.1. Live5.1/academic acceptance pending; next review14 final responses, live chỉ sau quyền/budget riêng; không tự5.2.

## Phase4.7 final quality refinement — 23/12/2026 (lịch sử trước Phase5.1)

Nguồn: prompt refinement và7 lượt do người dùng cung cấp. **Original live candidate unavailable.** Before/after dùng production Coordinator/Explanation/KGRAGAgent/KnowledgeRetrievalService với OfflineRepo đọc KG JSON hiện có, provider mock/network block. Không suy các candidates giả lập là candidates live cũ.

### Root causes và mức chứng minh

| Phân loại | Kết luận |
|---|---|
| CONFIRMED source + reproduced synthetic | Fallback screening ghi đè selected evidence bằng limitation; age-only update không KG query; selector chỉ trùng từ nên không đánh giá đủ knowledge need; clinical completeness không giữ phần giải thích sau filter; fallback không phân biệt SELF; prompt lặp và byte reservation làm history bị cắt sớm |
| REPRODUCED fixture, không gán cho live cũ | Claim có unsupported ID/sai số/phủ định/medical assertion trong general bị loại; valid bounded HbA1c paraphrase được giữ; claim grouping/reordering cần mọi cited fact thực sự hiện diện; không cho đính kèm citation không liên quan |
| Live evidence user-reported | T1/T7 grounding failure; T3 filtered LLM; T4/T5 filtered/completeness recovery; T6 provider unavailable; T2 LLM general unverified. Không gộp provider failure vào grounding failure |
| UNKNOWN original candidate | LLM bỏ evidence, paraphrase hợp lệ bị loại, sai cấu trúc segment hoặc context loss gây lỗi live cụ thể: chưa đủ raw candidate/prompt evidence để kết luận |
| NOT REPRODUCED | Bare trace markers trong Edge: JSON→persistent metadata→DOM/CSS→expand/collapse→native Ctrl+C→clipboard và restore đều có labels/actions/status/duration/counts |

Retrieval có thể tìm facts nhưng chúng chưa chắc đáp ứng nhu cầu: fixture thăm dò đã chọn f24 (type1/nhiều độ tuổi) theo keyword tuổi, không phải hướng dẫn sàng lọc. Final age turn dùng testing options f11/f12, **không suy rằng60 tuổi tạo một chỉ định xét nghiệm**. KG hiện không có rule sàng lọc theo tuổi đã được xác minh; đây là knowledge gap cần nhiệm vụ có nguồn riêng nếu user muốn bổ sung. Không seed hoặc tạo fact.

### Thay đổi và contract

Coordinator dùng objective + patient update + medical knowledge need, tối đa một scoped KG query mỗi lượt guidance, không truy xuất cho greeting/age-only không objective. Need gồm symptom_meaning, test_role, testing_options và age_screening; selector ưu tiên actual need, không ép dùng mọi retrieved fact. Evidence chỉ là snapshot của lượt hiện tại, không cache chéo subject.

Explanation giữ validated segments, bổ sung báo cáo patient/appropriate KG excerpts/server safety policy và câu hỏi còn thiếu. Clinical fallback thay đổi theo tuổi/triệu chứng/test context/next-step request, dùng đúng perspective. Không suy chưa từng xét nghiệm HbA1c là chưa từng xét nghiệm glucose. Không diagnostic threshold/treatment/dose hoặc auto DL.

Grounding vẫn dùng canonical equivalence hữu hạn, không keyword-overlap entailment. Hỗ trợ nhóm/đổi thứ tự các câu tương đương nếu mọi cited fact đều xuất hiện; numeric/unit/negation/modality/population không được đổi. General medical assertions không được dùng để lách support IDs. SELF candidate gọi “người này” bị patient_context_mismatch. Không LLM verifier call hoặc nới validator.

`subject_perspective` thêm trong state JSON: SELF/THIRD_PARTY/GENERAL, persisted theo subject snapshot. State cũ thiếu field nhận GENERAL, không suy diễn thiếu căn cứ; schema SQL1/repository/migrations/API không đổi, không mất history. Knowledge prompt dùng GENERAL và không đưa patient fields. Resume không phục hồi nonce.

`content_origin` bổ sung tương thích: validated_llm_segments/server_segments. Generation method chỉ llm khi còn nội dung model; all-server fallback là deterministic_fallback. Response có KG và policy/report dùng mixed, sources chỉ gắn final KG claims. Trace thêm action và result_summary counts từ bước thật; không chain-of-thought/raw diagnostics.

### Context và evidence

Input reservation là **UTF8 serialization byte upper bound +256**, không phải tokenizer hoặc actual provider count. System915 bytes/schema469 bytes sau rút gọn; response_guidance hết instructions lặp. Before→after local reservation theo7 lượt:3180→2773,2999→3570,3975→3833,3304→3017,3684→3397,3959→3720,3844→3841. T2 tăng vì nay có evidence cần thiết, không phải mọi lượt đều giảm.

Before truncation có thể xuất hiện T2; after từ T3 vì loại assistant message dài400 ký tự, không phải mọi flag đều do chạm4000 admission units. T6/T7 thực sự bỏ2 history entries để nằm trong budget. Current message, structured age/symptoms/test context/objective/safety được giữ; không tăng budget, không token-count API. Component costs từng lượt ở JSON after.

Evidence mới:

- Before: `outputs/phase47_refine_before_1fa89a29a138.json`.
- Candidate thăm dò: `outputs/phase47_refine_candidate_1b9c7bef3a7a.json`, giữ cả lựa chọn f24 không phù hợp; không coi đây là final PASS.
- After: `outputs/phase47_refine_after_1f31e9f62d48.json`; final source: `outputs/phase47_refine_final_2f2c34faeb67.json`,42 lượt/6 modes, final text/candidates/validation reasons/queries/retrieved-selected-used fact IDs và budget; chỉ synthetic capture opt-in, không public API/logs. Final bổ sung bỏ câu hỏi đã biết và sửa method khi toàn bộ LLM content đã bị thay; before/after grounded transcript và costs không đổi.
- [Báo cáo đọc được và rubric12 tiêu chí mỗi lượt](../outputs/phase47_refine_report_20261223_c731a9.md); [tổng hợp kiểm chứng](../outputs/phase47_refine_review_20261223_c731a9.json).
- Browser cuối: `outputs/phase47-browser-1798035225102`,17 PASS32.2s và4 PNG; đã xem seven-turn-clinical-restored screenshot ở candidate cùng frontend `1798034895883`, trace có chữ/actions và patient panel60 tuổi.
- Integrity: `outputs/phase47_refine_protected_00975f3ec59a.json`,92 file hashes được giữ; snapshot mới phản ánh `.env` user đã tắt, không so với giá trị phiên trước. Không đọc contents `.env`/production history.
- Cleanup: `outputs/phase47_refine_cleanup_8a314f701c5a.json` dọn2 temp browser DB directories; cuối `outputs/phase47_refine_cleanup_ef6ece4d0c00.json` dọn1 thư mục còn lại,0 test workers/listeners. Production history đã tồn tại trước snapshot, không đọc nội dung/xóa; audit chỉ metadata.

### Tests A–K và giới hạn nghiệm thu

| Scenario | Kết quả |
|---|---|
| A7 lượt | PASS assertions từng lượt intent/state/objective/perspective/evidence/metadata; readable rubric không đồng nghĩa tất cả tiêu chí chất lượng PASS |
| B/C paraphrase/unsupported | PASS bounded HbA1c paraphrase giữ citation, sai số/phủ định/extra citation/general medical claim bị loại |
| D completeness | PASS filtered symptom explanation khôi phục KG + bước tiếp theo, không chỉ disclaimer/question |
| E routing | PASS active objective age update có query, idle age/greeting không KG, selector theo need |
| F fallback | PASS disabled/provider/grounding/KG unavailable; giữ safety/provenance/giới hạn, không fake nguồn |
| G perspective | PASS self/third-party/self resume/knowledge, sai SELF candidate bị lọc |
| H context | PASS short/long/topic-switch/trim, typed state/objective/safety còn; không actual token count |
| I history | PASS existing23 persistent tests + JSON old-state/default/new-field and SQLite restart tests |
| J medical/DL | PASS urgent/insufficient/eight features/confirmation/revision/expiry/no auto rerun trong core+browser |
| K browser | PASS17 Edge cases: actual Flask, bundled KG/refinement fixtures, trace/source/metadata/restore/patient/AI/report/XSS/mobile và native clipboard |

Kết quả cuối thực chạy:367 backend (15 mới),66 bổ sung=50 KG+16 TLS,72 frontend,17 browser32.2s, build PASS (index-DCu_IVg1.js). Các assertions cũ về numeric/provenance/numbered list được giữ, chỉ sửa fixture “người này” sang “bạn” khi SELF. Các failure trung gian đã sửa được phân biệt với kết quả cuối; không sửa assertion để chấp nhận sai medical claim.

Không gọi Gemini generation/count, không thay adapter/SDK/key/model/timeout/retry/token budgets/requirements, không đọc production conversation contents, không đổi TLS/port guard/launchers/default AI/privacy/repository/sidebar/DL/rules/legacy report. Không commit/push.

Rubric chỉ là review có cấu trúc của synthetic output, không clinical certification. Một số lượt còn PARTIAL về tự nhiên/lặp lại; T2 PARTIAL usefulness vì thiếu hướng dẫn theo tuổi. Arbitrary semantic paraphrase vẫn không xác minh đáng tin; dùng extractive KG khi cần. Live acceptance chưa chạy. Next action: user review transcript, rồi nếu được duyệt riêng đề xuất tối đa7 generation/7 count cho7 lượt, không retry tự động, ledger mới; không Phase4.8/5.

## Phase4.7 — 23/12/2026: implementation và offline evaluation (lịch sử trước refinement)

Nguồn: prompt “DEVELOPMENT TASK — PHASE4.7”. Phân biệt **implemented + offline verified** với **live verified** và **user accepted**. Phiên này không gọi Gemini generation/count, không khởi động lại backend5000 của người dùng. Thiết kế/trade-off đã được trình bày trước triển khai trong phạm vi user giao.

### Nguyên nhân và kết quả

- **Tái hiện bằng assertions:** objective/features của bệnh nhân đang thu thập lấn câu hỏi kiến thức mới; prompt dùng context bệnh nhân quá rộng. Router/ContextBuilder nay ưu tiên intent hiện tại, chọn context liên quan và lưu mục tiêu tạm dừng để quay lại; tuổi/chủ thể không bị hỏi lại hoặc trộn khi đổi tên.
- **Tái hiện bằng provider mock:** grounding có thể loại phần định nghĩa nhưng để lại câu hỏi, làm reply không trả lời yêu cầu; comparison có thể thiếu một vế. Completeness chạy sau validation, dùng đúng evidence đã chọn/gửi; khôi phục đoạn grounded hoặc nói rõ thiếu bằng chứng. Không nới validator hoặc tăng budget.
- **Tái hiện synthetic reference:** title + tên bị coi như dữ liệu thật/chặn generation. Privacy boundary nay thay bằng Subject_n trong demo, chỉ lưu alias hash có dấu/NFC; tên khác dấu không bị gộp. Hard PII vẫn chặn; khai báo dữ liệu thật đặt privacy_hold xuyên restart, không thể thoát bằng đổi chủ thể.
- **Thiếu khả năng thiết kế cũ:** RAM store không có durable history; checkbox mỗi cuộc buộc cấp lại quyền. UI nay dùng workspace/history và local-demo default AI, grant demo tách explicit consent, backend disabled/privacy/safety luôn có quyền chặn.
- **Trace bare markers: UNREPRODUCED** trên browser hiện tại. Kiểm tra actual JSON mapping/name/status/duration/method/error, computed CSS, DOM và selection text đều đủ chữ. Không bịa nguyên nhân CSS; chưa kiểm chứng clipboard cấp hệ điều hành của máy người dùng.

### Kiến trúc và phạm vi file

Contracts/schema/migration/lifecycle/access boundary ở [architecture](architecture.md#phase47--persistent-chat-và-current-intent-first); source navigation ở [AGENT_MAP](AGENT_MAP.md#phase47--điều-hướng-nhanh-hiện-tại); cách chạy ở [README](../README.md#phase47--hội-thoại-và-lịch-sử-local). Không sao chép bảng API sang handoff.

| Nhóm | File mới/sửa và mục đích |
|---|---|
| Backend mới | `backend/conversation/privacy.py`: synthetic sanitization/hard-private gates; `history_repository.py`: schema1, transactional state/messages/receipts và persistent session adapter |
| Intelligence | `contracts.py`, `context_builder.py`, `extraction.py`, `intent_router.py`, `patient_context.py`, `safety.py`, `store.py` trong conversation; `coordinator/coordinator_agent.py`; `agents/explanation_agent.py`: intent, subject, privacy, completeness và history boundary |
| API/factory | `backend/api/chat_routes.py`, `backend/app.py`: optional repository injection, policy/workspace/history CRUD/resume, capability/session/revision checks; giữ PortGuard/TLS trước đó |
| Frontend mới | `frontend/src/lib/chatHistory.js`: persistence controller; `frontend/tests/chat_history.test.mjs`:11 tests; `frontend/browser-tests/phase47.spec.js`:15 cases; `playwright.phase47.config.js`, `vite.phase47.config.js` |
| Frontend sửa | `ChatInterface.jsx`, `chat.css`, `lib/api.js`: sidebar/rename/delete/restore/Settings và PATCH/DELETE; default/Flask Playwright aliases chuyển sang suite hiện tại; old checkbox/reset specs giữ làm lịch sử |
| Test backend | Mới `test_phase47_intelligence.py`:15, `test_phase47_history.py`:23; `scripts/phase47_mock_server.py`: offline browser fixture; sửa selector `scripts/check_chat_backend.py` và contract assertions `tests/test_chat_backend.py` |
| Docs/config mẫu | README, PROJECT_CONTEXT, architecture, AGENT_MAP, DEVELOPMENT_STATUS, roadmap, DECISIONS, CHAT_LLM_DESIGN; `.env.example` thêm CHAT_LOCAL_DEMO/CHAT_HISTORY_PATH, không đổi `.env` |

SQLite mặc định `outputs/chat_history.sqlite3`, tạo lazy khi workspace được dùng; chưa tạo DB production trong phiên. Đây là DB riêng audit, version1 chỉ migrate empty0→1 transaction; unknown/populated foreign schema fail503. Tables workspaces/conversations/messages/receipts; workspace capability/session chỉ lưu hash ở DB. localStorage giữ capability, last CID, AI preference; không chứa message/features. Conversation ID đơn lẻ không cấp quyền. Full history và processed state phục hồi sau refresh/process restart/idle TTL; confirmation nonce không phục hồi/không tự chạy assessment. Runtime cache bounded, session xoay khi resume. Revision/idempotent receipt và transaction giữ state/message/receipt nguyên khối; write busy trả409. Delete cascade là logical deletion, không secure erase WAL/backups.

### Scenarios A–L — kết quả thực tế

| Scenario | Kết quả offline và assertion chính |
|---|---|
| A Direct answer | PASS: definition bình thường/filtered/provider error/no evidence; không chỉ trả câu hỏi |
| B Switching/resume | PASS: chuỗi6 lượt, giữ tuổi, chuyển knowledge rồi quay lại personal objective; chủ thể tách biệt, tên lower-case/tên có dấu khác nhau; explicit other-person vẫn yêu cầu làm rõ |
| C Completeness | PASS: comparison có cả hai vế khi evidence có; thiếu một vế thì thông báo partial evidence; không bịa KG |
| D Privacy | PASS: synthetic aliases không raw trong provider/persistent text; old identifying history không gửi; phone/email/address/CCCD/MRN bị chặn, real-data hold giữ qua restart |
| E Default AI | PASS: local demo enabled mặc định, không checkbox lặp; AI off/consent optout/backend false thắng; authorization_source tách consent |
| F Persistent history | PASS: messages/state/revision phục hồi sau factory restart và separate-process reopen; idle TTL không xóa history |
| G Multiple conversations | PASS: hai cuộc độc lập; chọn lại/tiếp tục không trộn patient hoặc callbacks |
| H Management | PASS: list/open/rename/cancel-delete/delete; ownership/capability giả hoặc CID đơn lẻ không đủ; delete không ảnh hưởng cuộc khác |
| I Concurrency/persistence | PASS: duplicate không generate lại sau committed receipt, conflict409, concurrent writes, failure/quota rollback; actual subprocess crash rollback; read snapshot consistent; UI chờ turn khi đổi cuộc |
| J Assessment | PASS: đủ8 features, correction/confirmation/expiry; restored history không tự chạy DL; saved result/trace giữ provenance |
| K Safety/degradation | PASS: urgent safety priority, missing KG/provider failure/timeout trả fallback thật với metadata; không raw exception/provider response trong audit |
| L Browser | PASS:15 Edge cases trên real DOM, responsive sidebar/mobile, actual trace JSON/CSS/selection, source restore, refresh/rename/delete, loading/retry/storage error, confirmation, XSS và legacy report wire isolation |

### Lệnh và bằng chứng kiểm thử

| Kiểm tra | Kết quả thực tế |
|---|---|
| `.\\.venv\\Scripts\\python.exe backend/scripts/check_chat_backend.py` |352 PASS,0 failures/errors/skips. Lần sandbox bị Windows Access Denied với SQLite temp/cleanup; rerun được cấp quyền truy cập phù hợp PASS. PowerShell có thể render unittest stderr thành NativeCommandError khi redirect pipeline; dòng RESULT xác nhận failures=0/errors=0 |
| Guarded KG selector trong cùng helper |50 PASS: test_kg_phase2, test_kg_p0_expanded, test_kg_p1_expanded, test_kg_retrieval_v2, test_kg_nutrition_patch; fake repo, network blocked; stdout UTF8 sửa console cp1258, không sửa dependency |
| `python -m unittest discover -s backend/tests -p test_tls_bootstrap.py -v` |16 PASS; TLS helper/launchers giữ hash |
| Frontend `node --test --test-isolation=none tests/*.test.mjs` |72 PASS, gồm11 history tests mới |
| Frontend `npm.cmd run test:browser` |15 PASS,28.9s; backend5017/Vite5177, temporary SQLite, network guard/mock provider/KG/DL; không dùng server5000 |
| Frontend `npm.cmd run build` |PASS; JS bundle index-CufDXgOQ.js |

Các vòng lỗi trong fixture được giữ rõ: SQLite test handles đã được đóng đúng để cleanup Windows; browser evaluator ban đầu nhầm UUID trong metadata là số điện thoại, đã giới hạn kiểm tra đúng các text mang dữ liệu (không nới production privacy), sau đó15 PASS. Các failure artifacts cũ giữ nguyên, không lấy chúng làm kết quả cuối.

Evidence cuối mới, không ghi đè evidence cũ:

- Browser: `outputs/phase47-browser-1798031788479/.last-run.json` status passed và3 PNG (definition-trace, restored-history, mobile-history). Đã xem desktop/mobile ở candidate cùng frontend `phase47-browser-1798031519958`; kết quả suite cuối nằm folder1798031788479.
- Protected snapshot: `outputs/phase47_protected_e20e47a499d0473b.json`:61 hashes `.env`,launchers/TLS/requirements/lockfile và JSON/PNG cũ, tất cả unchanged ở kiểm tra cuối.
- Cleanup: `outputs/phase47_cleanup_2998e50f1be24cefb9862662093bd9b9.json`:0 backend test workers/0 test listeners, temporary browser DB đã dọn. Không dừng backend5000 của người dùng. Audit chỉ quan sát file metadata, không đọc nội dung; DB history production absent.
- Tổng hợp máy đọc được: [phase47_review_20261223_ae9c71f0.json](../outputs/phase47_review_20261223_ae9c71f0.json) ghi counts, paths, source hashes, integrity và limitations.

### Giới hạn và bàn giao

0 Gemini generation/0 count, không live Neo4j/seed/train, không cài dependency hoặc sửa key/model/budget/.env. Audit vẫn metadata whitelist; history có processed synthetic state/message theo contract riêng. Không migrate các hội thoại RAM cũ. AI mặc định chỉ trong loopback local-demo; không coi demo authorization là explicit consent. Privacy heuristic có giới hạn, không cho phép dữ liệu bệnh nhân thật.

SQLite giới hạn64MiB logical payload/100 conversations mỗi workspace/1000 turns mỗi conversation/1000 workspaces; giữ write transaction trong turn nên serialize writes. Không hứa exactly-once provider nếu crash sau call trước commit; retry receipt chỉ bảo đảm với committed result. Một session hiện hành mỗi conversation; bearer capability mất thì không có account recovery. Không có production account auth/encryption-at-rest/secure erasure; không chứng minh live Gemini quality hoặc clipboard OS. Default browser suite hiện tại thay old checkbox/reset specs; không gọi các old specs là mới PASS.

Next action: manual review/restart bằng launcher theo README khi người dùng sẵn sàng; không tự gửi live chat. Live evaluation đề xuất tối đa6 generation/6 count sau phê duyệt riêng, ledger/evidence mới. Không Phase5, không tự gán Phase4.6 live quality PASS.

## LLM runtime activation — 23/12/2026: chẩn đoán, sửa và restart theo phê duyệt (lịch sử trước Phase4.7)

### Executive summary và nguyên nhân gốc

Nguồn: prompt “DIAGNOSTIC & FIX TASK — LLM RUNTIME ACTIVATION”. Người dùng báo .env enabled=true/provider gemini/model gemini-3.5-flash-lite, key có cấu hình, consent đã bật, hội thoại mới vẫn fallback/not_configured với câu hỏi về người48 tuổi. Đây là evidence người dùng; không tự gán nó thành live generation test của agent. Request budget task **0 generation/0 token-count**.

**Root cause CONFIRMED: nhiều process backend của cùng workspace cùng LISTENING trên127.0.0.1:5000.** Instance cũ PID16916 khởi động18:09:15 trước lần sửa .env18:11:22, native LLM_ENABLED=false. Process mới PID10840 khởi động18:15:11 có native flag true nhưng HTTP create metadata vẫn external_processing=false vì không bảo đảm request đến process mới. Dừng một process mới không thay thế/dừng các listener cũ.

`Get-NetTCPConnection` ban đầu chỉ thể hiện một listener tại mỗi observation; **netstat -ano** sau khi dừng PID10840 còn liệt kê đồng thời PID16916,16704,15632 trên cùng địa chỉ, cùng backend/app.py/workspace. Không kết luận inherited LLM_ENABLED=false hay đọc sai .env từ một process kiểm tra riêng. Read-only process probe chỉ tích lũy/xuất cờ allowlist LLM_ENABLED/PYTHON_DOTENV_DISABLED và cwd-match, không dump environment hoặc lưu giá trị credential khác. Parent redirector của instance cũ không có LLM_ENABLED; flag false là snapshot được app cũ nạp, không phải inherited false đã được chứng minh. PYTHON_DOTENV_DISABLED không có ở các process đã kiểm tra.

Fresh production factory trước sửa đã đọc enabled=true, đúng model/key-presence, DI cùng service cho Coordinator/Explanation; mock generation cũng PASS. Vì vậy không sửa dotenv precedence, boolean parser hoặc DI theo phỏng đoán. Sau khi được người dùng **chấp thuận dừng backend/mất hội thoại RAM**, xác minh lại PID/parent/executable trước khi dừng các tree backend trùng, rồi chạy lại `start_backend.ps1` nguyên trạng. Kết quả chỉ một listener PID14440, metadata HTTP201/external_processing=true; factory và listener khớp. Đây là operational restart verification, không gọi Gemini.

**Trạng thái:** LLM RUNTIME ACTIVATION FIXED — OFFLINE VERIFIED. LIVE GEMINI GENERATION NOT VERIFIED. Không coi đây là G4.6 live quality complete.

### Luồng trước/sau và thay đổi nhỏ nhất

Luồng cấu hình đúng giữ nguyên: launcher → TLS bootstrap → Python → app.load_dotenv(override=False) trước routes → create_app → create_chat_blueprint → LLMSettings.from_env/LLMService → cùng service cho Coordinator và Explanation → consent → routing → lazy adapter → generation/validation/fallback. Settings immutable theo service, không hot reload .env. Adapter/client lazy là chủ ý, `adapter_initialized=false` ở factory chưa generation không phải lỗi activation.

Trước: khởi động nhiều backend Windows không bảo đảm thay listener cũ, nên browser có thể tiếp tục nhận snapshot disabled. Sau: `backend/app.py::ensure_backend_port_available` kiểm tra địa chỉ **trước chat factory trong __main__**, dùng Windows SO_EXCLUSIVEADDRUSE bind probe để phát hiện cả existing SO_REUSEADDR listener. Nếu bận/unavailable: thông báo an toàn/exit2, không tạo chat app mới. Factory/host/port/TLS/launchers không đổi. Probe đóng trước Flask bind nên có TOCTOU giữa các launch đồng thời; không tuyên bố đây là hard interprocess lock hoặc production server replacement.

Một lỗi metadata riêng được tái hiện bằng test E trước sửa: constructor GeminiProvider ném exception thì Explanation nhận `grounding_validation_failed`. Đã sửa nhỏ tại LLM boundary thành `adapter_initialization_failed`; SDK ImportError thành `sdk_unavailable`; Explanation không được inject service thành `llm_service_unavailable`. `not_configured` chỉ còn disabled configuration; missing_api_key/consent/provider/grounding giữ đường lỗi riêng. UI labels phản ánh các mã này. Không suy constructor failure là nguyên nhân case thực tế của người dùng.

File thêm: `backend/scripts/diagnose_llm_runtime.py` (network-guarded real factory, optional local create metadata/netstat, unique evidence), `backend/tests/test_llm_runtime_activation.py` (11 tests). File sửa: `backend/app.py`, `backend/services/llm_service.py`, `backend/agents/explanation_agent.py`, `backend/scripts/check_chat_backend.py`, `frontend/src/components/ChatInterface.jsx`. Không thêm public diagnostic endpoint hoặc audit/log patient/config secrets. Các Python probe/restart scripts trong outputs là one-off session artifacts, không production tooling.

### Hypotheses và configuration thực tế

| Giả thuyết | Trạng thái / evidence |
|---|---|
| H1 loading order/parser/singleton bug trong current fresh factory | REJECTED: production factory/main/fresh enabled-disabled processes áp dụng đúng; không cần rewrite init |
| H2 thiếu key/SDK hoặc adapter không thể tạo khi đủ điều kiện | REJECTED cho case factory mới: key configured=true, SDK import PASS, mock path tạo adapter thật và thay generate thành mock; client/network live vẫn UNVERIFIED |
| H3 DI sai trong production factory | REJECTED: cùng service identity cho runtime/Coordinator/Explanation, mock generation đi qua cả chuỗi |
| H4 consent gate bug | REJECTED trong tested production flow: consent=true cho phép, false chặn generation; frontend field/state wiring đúng. Không bypass gate |
| H5 runtime consistency / nhiều instance | CONFIRMED: netstat nhiều PID, old process flag=false trước .env edit, new process flag=true, mismatch biến mất sau restart duy nhất một instance |
| H6 metadata reasons bị trộn | CONFIRMED riêng: constructor failure trước sửa bị grounding label; SDK/DI/disabled nay phân biệt. Không gán mọi fallback cho LLM tắt |

Final effective factory: enabled/service_enabled=true, provider=gemini, model=gemini-3.5-flash-lite, API key configured=true (không xuất key), SDK import PASS, injected=true, source=project_dotenv_or_defaults, stage=factory_ready_adapter_lazy. Actual server create body có external_llm_consent=true/synthetic_data_only=true → external_processing=true. Chưa đọc/ghi nội dung bệnh nhân qua live Chat API trong task; chỉ tạo hội thoại rỗng để kiểm tra metadata.

### Kiểm thử A–H và regression

| Nhóm | Kết quả | Kiểm chứng |
|---|---|---|
| A enabled | PASS | Synthetic key, actual GeminiProvider constructor + mocked generate, generation_method=llm, không not_configured |
| B disabled | PASS | Consent có nhưng mock generation0, deterministic_fallback/not_configured |
| C no consent | PASS | Enabled nhưng generation0, consent_required |
| D missing key | PASS | Generation0, missing_api_key |
| E adapter init failure | PASS | Không crash, generation0, adapter_initialization_failed; trước fix test FAIL với grounding_validation_failed |
| F production factory | PASS | Actual runpy app module/factory, dotenv-before-settings, service identities, conversation, Coordinator/Explanation/final metadata |
| G reported question | PASS | Mock hỏi đúng câu người48 tuổi; chỉ age48 được trích xuất, KG fixture có gọi, mock generation_method=llm, không disabled reason sai; safety/grounding vẫn chạy |
| H fresh consistency | PASS | Hai process độc lập enabled/disabled chạy actual __main__ với Flask.run được mock; kết quả đúng mỗi config |
| Additional SDK/DI/main/port | PASS | SDK unavailable, missing service, main entrypoint, reusable occupied port bị chặn trước Flask factory |
| Existing backend regression | PASS |314 tests,0 failure/error/skipped, gồm11 tests mới; old baseline303 được giữ trong history |
| TLS bootstrap | PASS |16 tests PowerShell offline; không sửa helper/launchers |
| Frontend / build | PASS |61 node tests và Vite build; build đầu bị sandbox spawn EPERM, chạy cấp quyền PASS |
| Actual second launcher start | PASS |Exit2/message guard, cùng một listener14440 trước/sau; không tạo backend thứ hai |

Network connect/connect_ex/DNS bị chặn trước application import trong mock generation cases; config isolated/synthetic, dotenv thật bị mock trước import, không API key thật trong tests. Port test chỉ bind/listen loopback, không outbound. Regression dùng existing network block/temp SQLite. Không train/seed/model inference để xác minh activation.

Commands đã chạy:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s backend/tests -p test_llm_runtime_activation.py -v
.\.venv\Scripts\python.exe backend/scripts/check_chat_backend.py
.\.venv\Scripts\python.exe -m unittest discover -s backend/tests -p test_tls_bootstrap.py -v
# Trong frontend:
node --test --test-isolation=none tests/*.test.mjs
npm.cmd run build
```

### Evidence, an toàn và next action

- `outputs/llm_runtime_diagnostic_9517d32c2a184d75.json`: before — fresh factory enabled/injected, listener metadata disabled.
- `outputs/llm_duplicate_listeners_0192ffb357564ea2acad387bd5898a3a.json`: ba listener cũ cùng127.0.0.1:5000, PID/parent/start/entrypoint whitelist.
- `outputs/llm_process_environment_ffffbfcac96f4f6c.json`: old PID16916 native flag=false, parent absent, cwd matches; không environment dump.
- `outputs/llm_backend_restart_b33d24b148dd4e07.json` và `.log`: user-approved actual launcher restart, HTTP201/external_processing=true, backend để chạy cho người dùng.
- `outputs/llm_runtime_diagnostic_9cb15d4aefe6492b.json`: after — factory/listener enabled, listener_count1/PID14440, mismatch=false.
- `outputs/llm_duplicate_start_guard_5fc06421f6334eaf.json`: second start exit2, listener không đổi.
- `outputs/llm_runtime_activation_review_1ec455d93a424f62.json`: tổng hợp A–H/regression/hypotheses/security/protected hashes.

Các artifact chẩn đoán trung gian vẫn giữ nguyên: native flag=true của PID10840 ban đầu chưa giải thích được HTTP disabled; discovery nhiều listeners sau đó giải quyết mismatch này. Không biến observation của process mới thành cấu hình của process thực sự nhận HTTP. Lần restart attempt đầu chỉ thấy port vẫn bận và từ chối start, rồi netstat phát hiện các listener còn lại; không tự giả restart đã thành công.

Hash .env/TLS helper/ba launchers/toàn bộ old JSON/PNG trong snapshot root outputs từ diagnostic đầu tiên **unchanged=true**. .env vẫn LLM_ENABLED=true; không đổi provider/model/key/SDK/dependencies/timeout/token budget/retries/billing, URI+s/hostname/certificate verification, audit whitelist hoặc prompt/grounding/consent logic.0 Gemini generation/0 token-count; không live smoke/chat evaluation, seed/purge/train/commit/push. Process stop/restart chỉ sau khi người dùng chấp thuận mất RAM conversation, và sau khi xác minh từng PID/parent/executable là backend workspace.

README/PROJECT_CONTEXT cập nhật diagnostic và restart/port guard; architecture cập nhật init/error semantics; AGENT_MAP trỏ source/tests; ROADMAP/CHAT_LLM_DESIGN ghi runtime fixed/offline và live chưa verified. DECISIONS/AGENTS không cần thay đổi trong phiên này (dirty từ task trước được giữ).

Backend **hiện đang chạy** cho người dùng tại127.0.0.1:5000, PID14440/launcher15088 ở thời điểm verification; log `outputs/llm_backend_restart_b33d24b148dd4e07.log`. Không chạy thêm launcher khi đang dùng instance này. Muốn restart lần sau: dừng backend cũ trước, rồi `.\start_backend.ps1`, tạo hội thoại mới. Kiểm tra không-provider: `.\.venv\Scripts\python.exe backend/scripts/diagnose_llm_runtime.py --compare-local` — expected factory enabled=true, external_processing=true, listener_count1. Chưa gửi câu hỏi thật bằng agent vì request budget0; người dùng tự kiểm tra UI là tác vụ riêng, không được coi đã có Gemini PASS.

Không còn blocker runtime activation đã biết. Giới hạn còn lại: port precheck không thay thế process lock; Gemini live availability và live quality vẫn NOT VERIFIED, cần phê duyệt budget/phạm vi riêng nếu giao agent tiếp tục. **Dừng sau báo cáo, không G4.7/G5.**

Rà soát cuối phiên: `git diff --check`, AST của6 Python files bị ảnh hưởng, Markdown fences của7 tài liệu và protected hash checks PASS. Các warning LF→CRLF là Git line-ending notices, không phải diff-check failure. Không chạy thêm provider/network quality tests sau verification metadata.

## Implementation task — 23/12/2026: shared TLS bootstrap và fresh runtime verification (lịch sử phiên trước)

### Phê duyệt, triển khai và scope

Nguồn: prompt implementation của người dùng đã duyệt installed Certifi + process-scoped SSL_CERT_FILE cho backend/evaluation/Neo4j tools; D30 **ACCEPTED**. Nguyên nhân từ phiên diagnostic là thiếu trust anchor SSL.com2022 trong CA set mặc định, không phải thiếu mọi CA hay credential/database đã được chứng minh sai. Database cấu hình hiện tại được giữ nguyên và query thành công.

File mới: `scripts/Initialize-TlsEnvironment.ps1` (CA validation/native child runner/restoration), `start_evaluation.ps1` (safe default + forwarding), `start_neo4j.ps1` (Tool cli/diagnostic/verify), `backend/scripts/verify_neo4j_tls_bootstrap.py` (read-only verification + optional supervised actual backend), `backend/tests/test_tls_bootstrap.py` (16 Windows PowerShell tests). File runtime sửa: `start_backend.ps1` tái sử dụng helper, CLI check fail thì không chạy Flask, propagate exit code. Hai diagnostic Python files từ task trước được giữ, không tính thành implementation mới.

Luồng: **Launcher → shared helper → selected Python/Certifi hoặc custom CA đã validate → SSL_CERT_FILE Process → Python child → Neo4j Driver → Aura**. Helper validate bằng đúng interpreter, kiểm tra import/exit/file/read/SSLContext; không tải/cài CA. Mặc định Preserve giữ custom CA có giá trị, unset/rỗng mới dùng Certifi; custom sai thì fail fast, explicit `-TlsPolicy Certifi` mới override. Restore trạng thái/value cũ trong finally cả success/nonzero/throw; không User/Machine changes. Child cwd cố định project root; native argument quoting giữ Unicode/spaces/quotes/empty/trailing slash. Evaluation không args chỉ hướng dẫn; không tự bật LLM hoặc gọi live.

Không thay Neo4jService/driver options, Agent/routing/LLM/prompt/grounding, API schema/audit whitelist, React, dependencies, URI/database, host/port, .env hay Windows Certificate Store. Windows load_default_certs vẫn có thể kết hợp store hệ thống với bundle; không gọi effective driver trust là Certifi-only. Direct Python không tự bootstrap, xem [PROJECT_CONTEXT](PROJECT_CONTEXT.md) và [architecture](architecture.md).

### Bằng chứng kiểm chứng

| Kiểm thử | Kết quả | Evidence |
|---|---|---|
| Shared TLS bootstrap | PASS |16 offline tests, summary `outputs/neo4j_bootstrap_final_review_eac20e0439994ba8.json` |
| Environment restoration | PASS | Tests absent/empty/custom, success/throw/nonzero; User/Machine unchanged; review parent env unchanged. Empty-existing dùng Win32 SetEnvironmentVariable process-only vì .NET Framework xóa biến khi nhận chuỗi rỗng |
| Backend launcher | PASS | Actual process do `start_backend.ps1` tạo; `outputs/neo4j_bootstrap_verification_8b520918547d438f.json` |
| Evaluation launcher | PASS | Exact flags qua powershell.exe -File, native exit2 giữ nguyên; preflight artifact bên dưới |
| TLS certificate verification | PASS | Actual driver SSLContext CERT_REQUIRED=2, verified TLS1.3; `outputs/neo4j_bootstrap_verification_35cdfdc9b33c4033.json` |
| Hostname verification | PASS | Actual driver check_hostname=true, SNI/verified handshake; cùng artifact |
| DNS/TCP/driver connectivity/routing | PASS | Fresh lazy driver, no old pool; verified raw handshake và verify_connectivity; cùng artifact |
| Authentication | PASS | Authenticated driver verify_connectivity và READ_ACCESS query thành công với credential đang cấu hình; không xuất credential |
| RETURN1 | PASS | `[{'connection_test':1}]` trong configured database; cùng artifact |
| Type2 retrieval | PASS | KGRAGAgent thật/KnowledgeService/repository thật, evidence/payload lưu cùng artifact; không offline JSON |
| Fact/source verification | PASS | f05 tự được retrieval chọn, excerpt về type2 + nguồn NIDDK/NIH “Diabetes Overview”; actual Chat cũng dùng f05, không ép fact |
| Evaluation preflight | PASS | `outputs/phase46_preflight_bootstrap_8aaa453548d44bf2.json`: Neo4j/Chat API/preflight PASS,35 Topic/137 Fact/29 Source;0 generation/count |
| Application Chat API | PASS | HTTP201 tạo conversation mới, HTTP200 message mới/revision1; sources f05, kg_rag ok + explanation ok, knowledge_status=evidence, grounding_status=grounded_kg, generation_method=deterministic_fallback; application artifact nêu trên |
| Fresh process consistency | PASS | Driver/evaluation/backend chạy process độc lập; final backend/eval đều có parent SSL_CERT_FILE_present=false (không có biến); không dùng server/pool sẵn có |
| Regression tests | PASS |16 bootstrap tests +303 existing offline backend tests,0 failure/error; summary review |

Final application: LLM_ENABLED đã tắt sẵn, consent=false, nguồn thật giữ nguyên, không Gemini. Warnings có `consent_required` theo behavior hiện tại; không sửa fallback để làm đẹp kết quả. Fresh server được dừng sau test (owned process-tree stop exit0); không để lại server hay thay host/port. Khởi động backend thường xuyên dùng launcher, không dùng verifier thay server launcher.

Commands đã chạy:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s backend/tests -p test_tls_bootstrap.py -v
.\.venv\Scripts\python.exe backend/scripts/check_chat_backend.py
.\start_neo4j.ps1 -Tool verify
.\start_evaluation.ps1 --preflight-only --round-two --preflight-evidence outputs/phase46_preflight_bootstrap_8aaa453548d44bf2.json
# Final application test từ parent không bootstrap SSL_CERT_FILE trước:
.\.venv\Scripts\python.exe backend/scripts/verify_neo4j_tls_bootstrap.py --application-only
```

Preflight **exit2**, không phải lỗi Neo4j: existing `evaluation_exit_code()` trả2 khi có live turns NOT RUN. Launcher không đổi semantics, review đã đo trực tiếp qua powershell.exe -File/subprocess. Outer command-shell tool ban đầu hiển thị1 cho lệnh không thành công; không dùng con số đó làm exit code của harness. Không chạy lại lệnh evidence ở trên với cùng filename; lần sau tạo tên GUID mới theo README.

Các lượt chưa PASS được giữ nguyên: `outputs/neo4j_bootstrap_verification_30023d8ae41b4b11.json` là sandbox timeout (không dùng làm bằng chứng phục hồi); process tree PID13568 có parent3544 được read-only CIM xác minh rồi dừng, không đụng process người dùng. `..._074491df55c34038.json` có actual HTTP200/f05 nhưng PENDING_REVIEW trước khi verifier được bổ sung assertion đúng contract; `..._d62d413e2b804599.json` PASS qua outer helper. Final independent backend `..._8b520918547d438f.json` PASS từ parent không có SSL_CERT_FILE. Windows sandbox ban đầu cũng chặn fixture subdirectories (WinError5);16 tests đã chạy lại với quyền phù hợp và PASS. Không giấu các lượt này hoặc ghi đè artifacts.

### An toàn, tài liệu và next action

Review `outputs/neo4j_bootstrap_final_review_eac20e0439994ba8.json` kiểm tra .env và tất cả JSON/PNG trong snapshot outputs root từ focused verification đầu tiên đều hash unchanged; các artifact phiên diagnostic/phase4.6 trước giữ nguyên. Chỉ tạo filenames mới bằng exclusive create; không screenshot/browser run trong task này. Không xuất secrets/raw Neo4j exceptions, không key logging, không insecure URI/TrustAll/hostname bypass/global SSL monkeypatch. Không đổi dependencies/Windows store/persistent env, seed/purge/update DB, train, commit/push. **0 Gemini generation,0 token-count** toàn task. Frontend suite/build NOT RUN vì frontend không thay đổi; diagnostic suite5 PASS là bằng chứng task trước, không tự nhận rerun.

README/PROJECT_CONTEXT cập nhật lệnh chạy và custom CA policy; architecture sở hữu runtime flow; AGENT_MAP trỏ helper/verifier/tests; DECISIONS ghi D30 ACCEPTED/D31 CURRENT_BASELINE; ROADMAP/CHAT_LLM_DESIGN phân biệt connectivity restored với live quality chưa complete. Không cần sửa AGENTS.md.

Rà soát cuối: `git diff --check`, Python AST của verifier/tests mới, PowerShell parser của cả4 helper/launchers PASS; SHA256 source khớp final review. TCP loopback port5000 đã được giải phóng sau khi dừng backend kiểm thử.

Sử dụng: backend `.\start_backend.ps1`; frontend terminal khác `cd frontend` rồi `npm.cmd run dev`; check `.\start_neo4j.ps1 -Tool cli check`; diagnostics khi cần `.\start_neo4j.ps1 -Tool diagnostic`. Preflight tên mới theo README. Rollback launcher code bằng review diff tương ứng, dừng child trước; không có system CA/.env migration phải hoàn tác. Custom override có thể bỏ `-TlsPolicy Certifi` để quay về Preserve. Direct Python với trust mặc định vẫn có thể tái hiện code19, không phải lý do downgrade TLS.

**Dừng tại đây:** không còn blocker connectivity đã biết trong môi trường kiểm chứng. G4.6 live conversation quality/Gemini availability vẫn chưa xác minh, cần phê duyệt phạm vi/request budget mới trước khi tiếp tục; không tự resume ledger cũ, không G4.7/G5.

## Diagnostic task — 23/12/2026: Neo4j Aura TLS và runtime consistency (lịch sử trước implementation)

Nguồn: prompt diagnostic của người dùng, Gemini budget **0 generation/0 token-count**, không sửa trust/security/runtime trước phê duyệt. Baseline hiện tại75e3da3, không còn working tree G1–4.6 chưa commit như handoff cũ. Đã đọc6 JSON evidence được yêu cầu, gồm preflight local do người dùng cung cấp; không ghi đè bất kỳ JSON/screenshot nào trong nhiệm vụ này. Evidence Windows do người dùng cung cấp khác provenance với observations do diagnostic harness chạy trên host hiện tại.

### 1. Findings và trạng thái

**Đã xác minh trust-anchor mismatch:** endpoint `neo4j+s://f5aee3c6.databases.neo4j.io:7687`, database cấu hình f5aee3c6. DNS trả34.126.171.25;3 TCP+TLS probes đều mở TCP được. Default SSL và SSL Context thật của Neo4j Driver đều bị code19, message allowlisted “self-signed certificate in certificate chain”. Certifi-only context cùng SNI/hostname, cùng verify flags với Default, **PASS TLSv1.3 với CERT_REQUIRED/check_hostname=True**. Kết luận không dựa riêng code19 hoặc số CA.

Chuỗi đã được Certifi xác minh: `neo4j.io` → `SSL.com TLS Issuing RSA CA R1` → `SSL.com TLS RSA Root CA 2022`. Leaf validity22/10/2026–08/05/2027, SAN chứa `*.databases.neo4j.io`; native hostname/time validation PASS ở lần probe đó. SHA256 leaf `30c506b5657cf41a72013c9089a86af74c76cd67b34397581c4d60e121af3b16`; root `8faf7d2e2cb4709bb8e0b33666bf75a5dd45b5de480f8ea8d4bfe6bebc17f2ed` khớp [SSL.com CA Repository](https://www.ssl.com/repository/) và metadata [Certifi upstream](https://github.com/certifi/python-certifi/blob/master/certifi/cacert.pem). Không tải/cài CA hoặc tự tin cậy certificate từ server.

Root fingerprint này **không có** trong CA set Default/Driver đã nạp; **có** trong Certifi. Kiểm tra read-only Windows stores hiện tại ROOT71/CA26 cũng không tìm thấy root đó. Default context có77 certs/74 CA và Certifi113 CA, nhưng khác biệt count không phải bằng chứng chính; bằng chứng là cụ thể trust anchor + verified handshake + đối chiếu nguồn CA. Không suy thiếu mọi CA từ cafile=None. Failed handshake không lấy được chain metadata an toàn; không thử kết nối bỏ verification. Không khẳng định SSL.com leaf tự ký hoặc TLS interception.

**Application connectivity chưa phục hồi:** hai fresh driver paths, cùng môi trường không SSL_CERT_FILE, đều fail19 trước read-only query. Vì vậy không đánh dấu TLS issue resolved, authentication/database/read query/f05/type2 chưa verified. Gemini503 chỉ là evidence lịch sử vòng1; không gọi hoặc kiểm tra Gemini lại trong task này.

### 2. Hai execution paths và launcher

Path A thực thi initialization thật: `app.py` load_dotenv(ROOT/.env, override=False) → import api.routes → `_kg_repo=Neo4jKnowledgeRepository()` → `_kg_service=KnowledgeRetrievalService(_kg_repo)` → `_kg_agent=KGRAGAgent(_kg_service)`; create_app đăng ký routes, default DI không mock. Diagnostic worker gọi đúng initialization này, không khởi chạy health/audit/DL hoặc HTTP chat. LLM generation boundary được chặn chỉ trong diagnostic process để bảo đảm0 requests.

Path B tái hiện chính xác đoạn khởi tạo repository của `chat_quality_eval.main→preflight`: load_dotenv cùng ROOT trước → `Neo4jKnowledgeRepository()` → verify_connectivity và cùng service/agent. Worker không gọi toàn bộ live/preflight workflow vì task cấm Gemini; source inspection xác nhận factory sequence tương ứng. Đây là reproduction có nhãn rõ, không giả đã gọi Scenario A/B hay inspection của process manual cũ.

| Hạng mục | Path A và Path B đã đo | Khác biệt có evidence |
|---|---|---|
| Python/cwd | Cùng .venv Python3.13.3, OpenSSL3.0.16; cwd root D:/PTIT/N4-1/PTHTTM/diabetes-multiagent | Không thấy khác biệt interpreter/cwd trong workers; không có snapshot process manual cũ |
| sys.path | Cả hai đặt backend trước; có backend/scripts vì diagnostic entrypoint; full arrays bằng nhau | Không đồng nhất diagnostic sys.path với mọi historical launch; module/factory source hashes khớp |
| Dotenv/precedence | Cùng .env, override=False; repository cũng load lại nhưng không override env có trước | Không có inherited Neo4j overrides ở workers; biến process vẫn luôn ưu tiên file |
| Endpoint/database | Cùng neo4j+s, cùng Aura host/7687/databasef5aee3c6, URI không userinfo/query/path | Database tồn tại/online/auth chưa test qua TLS |
| Version/factory | Neo4j6.4.1, Certifi2026.11.20; cùng Neo4jKnowledgeRepository._get_driver hash | Không factory/cấu hình TLS khác nhau trong2 workers |
| Driver kwargs | Same factory GraphDatabase.driver(uri, auth, connection_timeout=5, connection_acquisition_timeout=5) | Không custom ssl_context/trusted_certificates hoặc fixture trong runtime path |
| Driver TLS | encrypted=True từ+s; TrustSystemCAs; minimum TLS1.2, verify_mode2/check_hostnameTrue, flags32768 | Python create_default_context flags557088; Default và Certifi raw probes cùng557088 nên flags không giải thích differential giữa2 probe đó |
| Trusted CAs | Default/Driver load_default_certs(), store77/74; SSL_CERT_FILE=false | Driver không tự dùng Certifi chỉ vì package có cài |
| Proxy-related env | SSL_CERT_FILE/DIR, SSLKEYLOGFILE, REQUESTS_CA_BUNDLE/CURL_CA_BUNDLE và proxy env không có giá trị | Không chứng minh không có AV/VPN/transparent proxy; chỉ boolean env observations |
| Pool/lifecycle | Lazy process-level driver, pool max100, cached SSLContext; fresh driver mỗi worker, close finally; app thật atexit close | Pool có thể reuse kết nối/context đã tạo trước; historical role chưa verified |
| Cached evidence | KnowledgeService.query gọi list_topics/evidence_for_topics; default KGRAGAgent không offline JSON fallback | ConversationStore có idempotent receipt/snapshot replay cùng UUID/body; old manual receipt không có để xác minh |
| DI/mock | Path A actual default service objects, Path B same concrete factory; không KG mock | Chỉ chặn LLM generate trong process diagnostic; không patch SSL hoặc trust |

**Khác biệt launcher được xác minh ở source:** `run_backend.txt` chỉ `./start_backend.ps1`; script đó lấy certifi.where rồi **đặt SSL_CERT_FILE trước** neo4j_cli check và backend/app.py. Direct evaluation harness không đặt biến này. Đây là cơ chế cụ thể khiến application được launch qua script có thể khác preflight chạy trong PowerShell khác. Chưa biết chính xác process manual thành công đã launch theo cách nào; vì vậy attribution của manual discrepancy là **SUPPORTED**, không giả đã đo env của process cũ. Không chạy start_backend.ps1 hoặc inject SSL_CERT_FILE vào application worker trong task này vì thay đổi trust cần duyệt.

Installed driver source `neo4j._sync.config.PoolConfig.get_ssl_context` xác nhận SSLContext(PROTOCOL_TLS_CLIENT), minimum TLS1.2, load_default_certs/check_hostname/CERT_REQUIRED và cache context. [Neo4j6.4 docs](https://neo4j.com/docs/api/python-driver/current/api.html#note-on-encryption-configuration) nói+s dùng system CAs; [Python3.13 docs](https://docs.python.org/3.13/library/ssl.html#ssl.SSLContext.load_default_certs) nói Windows load CA/ROOT rồi default verify paths. Đây giải thích vì sao SSL_CERT_FILE phải thống nhất **trước khi tạo driver/context**, không coi Certifi tự được Neo4j dùng.

### 3. Kiểm thử và hypotheses

| Check | Kết quả |
|---|---|
| DNS/TCP | PASS, hostname đúng Aura, SNI đúng hostname |
| Default SSL handshake | BLOCKED code19, TCP PASS |
| Certifi SSL handshake | PASS TLS1.3, full certificate+hostname verification |
| Actual Neo4j SSL Context raw handshake | BLOCKED code19 |
| Fresh application driver connectivity | BLOCKED, KnowledgeDatabaseError→ServiceUnavailable→ExceptionGroup→BoltSecurityError→SSLCertVerificationError19 |
| Fresh evaluation repository connectivity | BLOCKED cùng chain/code; không sự khác biệt factory hiện tại |
| READ_ACCESS RETURN1 / db.info / retrieval / f05 | NOT RUN do driver connectivity failed; không trả fabricated fact |
| Diagnostic tests | `python -m unittest discover -s backend/tests -p test_neo4j_tls_diagnostic.py -v`: **5 PASS** (redaction, nested TLS metadata, verify gate trước network, keylogging gate, real lazy driver TLS config). Không sửa core nên không chạy lại toàn backend/frontend/build |

H1 initialization mismatch: **REJECTED cho source và fresh workers hiện tại**, historical env vẫn unknown. H2 configuration mismatch: **CONFIRMED ở startup paths SSL_CERT_FILE**, historical attribution SUPPORTED. H3 trust mismatch: **CONFIRMED cho specific root và observed CA sets/verified chain**. H4 TLS interception: **UNVERIFIED**, không có evidence để kết luận từ code19; observed Certifi chain đúng public CA hierarchy. H5 network instability: **UNVERIFIED**, không thấy trong bounded run nhưng không có old-session trace. H6 pool/context/receipt reuse: cơ chế **SUPPORTED** bằng source, vai trò trong manual result **UNVERIFIED**; không generic KG offline cache. H7 URI: scheme/host/port/SNI phù hợp Aura; lỗi URI security scheme không được evidence hỗ trợ, database/auth/routing sau TLS **UNVERIFIED**.

### 4. Phương án tối thiểu — CHƯA ÁP DỤNG, CHỜ DUYỆT

Đề xuất **thêm một launcher evaluation** (`start_evaluation.ps1`, mới ở mức proposal, chưa tạo), dùng cùng installed Certifi bundle với start_backend.ps1, đặt SSL_CERT_FILE chỉ cho **child process** trước Python/service init. Không sửa Neo4jService, URI+s, database, parent shell, .env, Windows stores hoặc dependencies. Không cài truststore/CA mới. Đây là thay đổi trust configuration (mở rộng effective CA set của child), cần phê duyệt theo mục10 prompt; không thực thi dù raw Certifi probe đã PASS.

Nguồn trust: Certifi2026.11.20 đang cài; target root matching official SSL.com SHA256. Không auto-trust leaf/root vừa nhận từ endpoint. Security: vẫn+s/TLS1.2+/CERT_REQUIRED/check_hostname; load_default_certs trên Windows có thể kết hợp Windows stores với bundle qua OpenSSL paths, không tuyên bố thay toàn trust bằng Certifi-only. Environment scoped child có thể ảnh hưởng TLS consumers khác trong child, cần kiểm tra; không thay logic/audit/legacy outputs. Không đề xuất custom ssl_context/trusted_certificates kwargs cùng+s vì driver6.4 không cho các cơ chế này kết hợp.

Sau duyệt: tạo fresh child/driver, verify_connectivity → READ_ACCESS RETURN1 → xác nhận database nếu permitted → KnowledgeService/KGRAGAgent query type2 và f05/source; so lại metadata app/eval, regression phù hợp,0 Gemini, .env/evidence unchanged. Chỉ khi **driver verification và read-only retrieval cùng PASS** mới ghi connectivity restored; raw TLS PASS chưa đủ. Rollback: dừng child, bỏ launcher mới/quay lại direct invocation; vì parent/.env/system store không đổi nên không có CA hệ thống để gỡ. Không chạy live conversation kể cả test Neo4j thành công; cần quyền riêng tiếp tục G4.6.

### 5. Artifacts, files và giới hạn

Run_id `d40776c1f6364fe0`, file mới exclusive-create:

- `outputs/neo4j_tls_diagnostic_d40776c1f6364fe0.json`: current-host runtime/TLS observations, verified chain và context metadata.
- `outputs/neo4j_runtime_comparison_d40776c1f6364fe0.json`: source+runtime table, launcher/caches/lifecycle và phạm vi reproduction.
- `outputs/neo4j_tls_review_d40776c1f6364fe0.json`: hypotheses, Windows ROOT/CA target fingerprint check, nguồn official, proposal/security/rollback/test plan.

Thêm source `backend/scripts/neo4j_tls_diagnostic.py` và `backend/tests/test_neo4j_tls_diagnostic.py`; chỉ cập nhật docs có operational findings mới. Main harness chạy3 raw TLS probes +2 fresh driver paths, worker timeout55s, không retry loops; Windows store enumeration chỉ read-only, không network TLS lần nữa. Cả5 network entry operations kết thúc trong run khoảng vài giây. Driver có thể tự chọn endpoint/address theo routing implementation, không tuyên bố socket-attempt count của driver là2.

`.env` hash before/after unchanged=true; toàn bộ previous evidence JSON/PNG trong snapshot hash unchanged=true. Không browser test/screenshot hoặc chỉnh evidence cũ trong task này. Không disable verification/hostname, không insecure URI/TrustAll, không SSL global monkeypatch, không key logging, không Windows trust store changes/dependency changes/seed/purge/train/commit/push. **0 Gemini generation và0 token-count**, khôngA/B, khôngG4.7/G5. Overall **TLS ISSUE UNRESOLVED** cho app driver, với trust-anchor mismatch đã được xác minh; chờ người dùng duyệt phương án, không đánh dấu G4.6 complete hoặc Phase5 READY.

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

