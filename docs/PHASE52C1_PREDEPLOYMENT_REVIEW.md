# Phase 5.2C.1 — Knowledge validation & pre-deployment hardening

Mốc kiểm chứng: 24/12/2026; baseline commit `ab7cc00` cùng worktree A/B chưa commit được giữ lại. Báo cáo này thay trạng thái bàn giao A/B cho phạm vi C.1; không thay bằng chứng lịch sử. Không phải clinical expert validation hoặc production deployment.

## 1. Overall status

**PARTIAL — ADDITIONAL_VERIFICATION_REQUIRED.** Candidate, applicability và dedicated migration tooling đã IMPLEMENTED, OFFLINE VERIFIED/MOCK VERIFIED trong phạm vi bên dưới. Export/precondition baseline đã REAL DATABASE READ-ONLY VERIFIED. Real migration transaction, restore và quyền snapshot của tài khoản Aura: NOT RUN/BLOCKED_ENVIRONMENT. Chưa đủ căn cứ dùng READY_FOR_DEPLOYMENT_APPROVAL.

## 2. Review từng candidate fact

Giữ 14/14 facts, không loại fact nào; 7 facts được sửa text hoặc scope/limitations, 7 facts giữ nội dung. Source review được refresh cho toàn tập. [Candidate v2 đầy đủ](../data/knowledge/candidates/phase52_enhancement_v2_c1.json); [v1 lịch sử giữ nguyên](../data/knowledge/candidates/phase52_enhancement.json). Đây là review nguồn của Codex, chưa có chuyên gia y tế nghiệm thu.

| Fact ID | Quyết định / lý do và locator chính thức |
|---|---|
| f52-screen-niddk-age | RETAIN: Tests & Diagnosis / Type 2 diabetes; public guidance theo yếu tố nguy cơ, giữ screening có điều kiện, không universal diagnosis. |
| f52-screen-uspstf | CORRECT: Clinician Summary / implementation; bỏ hard `bmi_min=25`, giữ phạm vi chính và thêm population considerations trong text. |
| f52-screen-interval | CORRECT: Clinician Summary / How often; cùng BMI scope, giữ prior-normal và uncertainty của interval. |
| f52-risk-age | RETAIN: NIDDK risk list; association, bệnh vẫn gặp ở người trẻ. |
| f52-risk-family | RETAIN: CDC type 2/prediabetes risk list; không suy type bệnh của người thân. |
| f52-risk-weight-activity | RETAIN: CDC risk list; association, không diagnostic criterion. |
| f52-risk-bmi | CORRECT: NIDDK / Body mass index; conservatively đổi age_min 18 thành 20 vì nguồn hướng dẫn tuổi 2–19 dùng diễn giải BMI trẻ em/teen. Không suy ethnicity. |
| f52-symptom-evaluation | RETAIN: NIDDK / Who should be tested; symptomatic evaluation tách routine screening. |
| f52-lab-a1c | CORRECT: NIDDK / A1C, Interpreting laboratory results; nói rõ lab NGSP/DCCT, bỏ hàm ý xét nghiệm xác định type bệnh; giữ interference và confirmation. |
| f52-lab-fpg | CORRECT metadata: NIDDK / FPG; giữ threshold/unit/fasting/lab, thêm giới hạn không suy type hoặc chẩn đoán cá nhân. |
| f52-lab-ogtt | CORRECT: NIDDK / OGTT; làm rõ glucose khan hòa nước; summary không thay toàn bộ quy trình chuẩn bị của lab; giữ time/load/fasting/unit/confirmation. |
| f52-lab-rpg | CORRECT metadata: NIDDK / RPG; biểu diễn classic symptoms OR crisis, bỏ any-symptom MATCH; giữ full qualifier trong text. |
| f52-lab-purpose | RETAIN: NIDDK / A1C Uses; phân biệt screening, diagnosis, monitoring. |
| f52-confirmation | RETAIN: ADA public page / opening paragraphs; clinician exceptions, không tự kết luận từ threshold. |

## 3. Official source verification

Đã đọc lại body/sections của sáu trang chính thức qua web, không dùng snippets làm bằng chứng entailment. Locator/version/retrieval date lưu trong candidate và Fact snapshot.

| Source | Phiên bản/giới hạn |
|---|---|
| [NIDDK Tests & Diagnosis](https://www.niddk.nih.gov/health-information/diabetes/overview/tests-diagnosis) | Last Reviewed July 2022; Type 2, tests, nonpregnant table, symptoms. |
| [NIDDK Risk Factors](https://www.niddk.nih.gov/health-information/diabetes/overview/risk-factors-type-2-diabetes) | July 2022; risk list/BMI, population-specific public reference. |
| [USPSTF Screening](https://uspstf.ahrq.gov/uspstf/recommendation/screening-for-prediabetes-and-type-2-diabetes) | Final 2021-08-24; Grade B population, implementation considerations, interval uncertainty. |
| [CDC Risk Factors](https://www.cdc.gov/diabetes/risk-factors/) | May 15, 2024; type 2/prediabetes sections. |
| [NIDDK Clinical Tests](https://www.niddk.nih.gov/health-information/professionals/clinical-tools-patient-management/diabetes/diabetes-prediabetes) | Update date NOT STATED; references ADA2020. Không phải ADA2027. Lab sections được đối chiếu nonpregnant table của NIDDK. |
| [ADA public Diagnosis](https://diabetes.org/about-diabetes/diagnosis) | Update date NOT STATED; public patient education, không Standards2027. |

[ADA2027 full text](https://diabetesjournals.org/care/article/50/Supplement_1/S27/173031/2-Diagnosis-and-Classification-of-Diabetes) tiếp tục **SOURCE_VERIFICATION_BLOCKED** qua công cụ hiện có. Không bypass; proposal vẫn UNVERIFIED, không nằm trong loaded facts. Không biến giới hạn này thành yêu cầu phải thêm facts chưa xác minh vào subset.

## 4. Metadata corrections

Thay hai điều kiện BMI bằng `uspstf_bmi_scope=true`: BMI ≥25 phù hợp nhánh chuẩn; khoảng 23–<25 cần explicit `asian_american`; thiếu population giữ UNKNOWN, explicit false loại nhánh này. BMI <23 loại packet này. Các cân nhắc tuổi sớm hơn vẫn ở text, không mở recommendation chính ra mọi tuổi/quần thể. EXCLUDED không nói người dùng không cần đi khám.

RPG dùng `classic_symptoms_or_crisis=true`: OR ba trạng thái giữa `classic_hyperglycemia_symptoms` và `hyperglycemic_crisis`. Không đổi parser để suy hai trạng thái này từ lời kể hoặc thu thập thêm patient data. Source clinical-tool version bổ sung rõ reference ADA2020; không tự đặt ngày cập nhật.

## 5. Applicability findings

MATCH chỉ khi đủ điều kiện xác nhận; UNKNOWN khi thiếu/invalid typed context; EXCLUDED khi có điều kiện explicit incompatible. Numeric NaN/Infinity/bool-as-number và bool-as-int không tạo false MATCH. UNKNOWN chỉ dùng nguyên packet có qualifiers trong excerpt; direct knowledge queries vẫn không đòi patient context. Persisted positive symptom giữ ưu tiên evaluation; một negation không chứng minh asymptomatic. Whitelist/subject isolation/urgent policy không đổi.

Fixtures bao gồm tuổi 20/34/35/60/70/71/80; BMI missing/22.9/23/24.9/25; population unknown/true/false; pregnancy/diabetes/symptoms/prior-normal unknown/true/false; chín tổ hợp classic/crisis và generic symptom. Adult BMI packet age 19/20 được kiểm tra riêng.

## 6. Migration implementation

[phase52_migrate.py](../backend/scripts/phase52_migrate.py) có `plan` mặc định offline, `export` read-only, `apply`, `verify`, `rollback`. [PowerShell launcher](../start_knowledge_migration.ps1) dùng shared TLS helper nguyên trạng. Không dùng legacy seed writer.

Mutations đòi `--online --execute --exclusive-maintenance`, batch ID, approved candidate/baseline/export hashes và target identity hash. Preconditions đối chiếu exact baseline nodes/properties, toàn bộ touching relationships, aliases, constraints/indexes, ID collision/references và batch journal. Unknown labels/external dependency/drift đều abort. Không sửa baseline/schema để làm check PASS.

## 7. Transaction design

Một `session.begin_transaction()` cho toàn batch, parameterized data, fixed allowlist labels/relationship types, explicit commit sau postimage check. Không `execute_write`/managed retries. [Neo4j driver manual](https://neo4j.com/docs/python-manual/current/transactions/) phân biệt explicit transaction không automatic retry với managed transactions. Không đổi driver/SDK/config/budgets.

Existing `risk_factors` Topic làm transient lock cho cooperating migrations; kiểm tra trước và sau lock. **Bắt buộc exclusive maintenance window**: lock này không bảo vệ trước arbitrary writers không tuân thủ tool. Neo4j read-committed/transaction behavior thực tế và Cypher write path chưa chạy trong isolated DB. Không coi mocked failure injection là chứng minh ACID thật.

## 8. Idempotency

`NOT_APPLIED`, `APPLIED_EXACT`, `ROLLED_BACK_EXACT` phân biệt bằng full actual snapshot, journal, batch/hash và target. Mọi trạng thái khác abort reconciliation, gồm partial state/batch collision. Repeated apply chỉ no-op ở exact postimage. Sau rollback không tự reapply cùng batch; phải review batch mới.

Lỗi lúc commit phát `UnknownCommitOutcome`, không blind retry. `verify` đọc từ writer routing với snapshot/batch gốc, không ghi; phân biệt cả commit thành công và chưa commit. Nếu verify chưa rõ hoặc đang có transaction pending, tiếp tục dừng, không coi lần đọc tạm thời là quyền retry.

## 9. Rollback implementation

Kiểm tra exact postimage/ownership/schema/target/dependencies trước deletion. Xóa đúng từng edge của approved manifest rồi đúng added Fact/Source/Topic IDs có ownership; khôi phục alias preimage; không global DETACH DELETE/purge/reseed. Reused `niddk-testing`/`cdc-risk` và mọi baseline node giữ nguyên. Journal giữ tombstone `ROLLED_BACK` để replay an toàn; vì vậy “exact baseline restoration” áp dụng **KG nodes/edges/aliases/schema**, không xóa bằng chứng journal.

MOCK VERIFIED: fail tại cả 55 operations apply và 38 operations rollback không thay committed store; replay/rollback, postimage drift/external dependencies/ownership failure và unknown commit cả hai chiều. Real rollback/restore: **NOT RUN**. Historical chat citation snapshots không thay.

## 10. Backup/recovery readiness

[Read-only KG export thật](../outputs/phase52c1_baseline_export_20261224.json) gồm 201 KG nodes/308 edges, toàn bộ properties, alias preimage, schema/index inventory, database identity và canonical hashes trong manifest. Export khớp exact canonical baseline; không chỉ so counts. Đây là **KG export**, không full database backup, snapshot hay tested restore.

[Official Aura FAQ](https://neo4j.com/cloud/platform/aura-graph-database/faq/) mô tả Free có một exportable backup snapshot, không rolling seven-day backups; [official Free migration instructions](https://neo4j.com/docs/aura/tutorials/migration-free/) mô tả console export và giữ file backup. Đây là khả năng theo tài liệu, **không xác minh tier/quyền/retention thực tế của tài khoản này**. Không truy cập console billing, không tạo resource/snapshot trả phí.

Không có isolated target được xác nhận: command discovery không thấy `neo4j`/`docker` trong PATH hoặc listener local 7474/7687; không kết luận mọi DB khác đều không tồn tại. Real transaction verification và real restore verification **BLOCKED_ENVIRONMENT / NOT RUN**. Cần export/snapshot hợp lệ theo quyền thực tế và thử restore trên môi trường cô lập trước khi cân nhắc deployment. Không dùng Aura production thử rollback.

## 11. Repository parity

[knowledge_serialization.py](../backend/services/knowledge_serialization.py) serialize nested maps thành JSON strings, kiểm tra Neo4j property types. Fact giữ full knowledge/qualifiers, source version/locator/retrieval date/verification snapshot; Source mới giữ verification/retrieval; Topic giữ knowledge_needs; nodes/edges mới giữ batch/hash/version. Hai Source tái dùng không bị sửa: Fact snapshot giữ review của lần bổ sung.

OFFLINE/MOCK VERIFIED: CandidateRepository, OfflineRepo và actual Neo4jKnowledgeRepository methods với fake read projection cho cùng rows, source snapshots và final retrieval trên definition/age/symptom/test/unknown fixtures; legacy compatibility giữ. Malformed/missing scoped metadata fail closed. Live candidate parity sau apply: **NOT RUN**. Legacy generator có fail-fast guard khi gặp scoped metadata, không silently drop metadata.

## 12. Version marker design

`KnowledgeMigration` journal có candidate/base hashes, target/pre/post hashes, dataset version và alias preimage JSON; journal commit cùng batch. Runtime knowledge_version đọc active marker và so version với batch-owned KG nodes; không marker + có owned nodes, nhiều active markers hoặc version mismatch đều error. Không marker/không owned data giữ legacy version.

Canonical baseline vẫn `demo-kg-v1.3-p1`; offline overlay v2 dùng `phase52-candidate-v2-c1`. Không publish candidate thành production baseline. Sau deployment được phê duyệt và real verification, mới publish versioned canonical release kèm source reviews, chuyển loader/version bằng change được review, và dùng writer bảo toàn metadata; không chạy legacy full seed lên release mới.

## 13. Final counts and hashes

| Nội dung | Giá trị |
|---|---|
| Candidate additions | 2 Topic / 14 Fact / 4 Source / 32 edges / 1 alias update |
| Baseline → expected KG | 35/137/29 → 37/151/33; 308 →340 edges; 1 journal node ngoài KG |
| Candidate SHA256 bytes | `010d533cf88bc78b22c8c39293fb4ec28affb94177ba6c6c82c22fe5e530e57b` |
| Baseline SHA256 bytes | `0cd07daf20c111379ffeb1a8a0f0f5d35bf7f6e6e3c20e98ce76239472fbf4a0` |
| Read-only export SHA256 bytes | `c0b7106db5dd58b4c69f8f9623abcb3fddd6985b995f911e720e5e5b5254fbd5` |
| Target identity SHA256 | `6d66663d46b68e496d0d2990316a909a48d44e1819f342ba1d936766523d0766` |

Canonical SHA256 dùng sorted keys, compact separators, UTF-8 và reject NaN; byte hashes dùng đúng bytes file. Không trộn hai loại hash.

## 14. Updated manifest

[Manifest mới](../outputs/phase52c1_manifest_20261224.json), batch `phase52-c1-20261224`; SHA256 bytes `18403fa6c3841fb27b8af31eda9a9e4aea5c060bac648950f0334eef356a7186`. Có exact baseline, additions, postimage, rollback image, journal và alias before/after. Manifest A/B không ghi đè. Manifest là proposed plan, chưa được user phê duyệt deployment.

## 15. Seven-turn transcripts

[Toàn bộ 14 responses baseline/candidate](../outputs/phase52_eval_5e68d714e90a.md); [JSON với state/intent/objective/events/provenance/citations](../outputs/phase52_eval_5e68d714e90a.json). Chạy exact bảy câu được giao bằng real Coordinator/KGRAG/Explanation/Composer, synthetic offline, LLM disabled/socket blocked. Topic switch/resume và test-history assertions giữ nguyên.

Selected evidence không đổi so A/B: T1 f11/f12; T2 f52-risk-age/f52-screen-niddk-age; T3 và T6 f52-symptom-evaluation/f08; T4 f05; T5/T7 f13/f14. Không auto DL, không suy glucose history từ HbA1c history. Production ranking không có fixture IDs.

## 16. Retrieval metrics

Giữ nguyên expected sets, không đổi để khớp kết quả; medical corrections không yêu cầu đổi reference sets hiện có. A/B candidate và C.1 cùng raw precision/recall **0.723684/0.982456**, hit-or-correct-empty **19/19**; seven-turn selected **1.000000/0.904762**. Baseline tương ứng **0.206140/0.219298**, **5/19** và **0.857143/0.761905**.

Recall symptom fixture bị giới hạn budget 2 trong expected 3. Raw precision còn PARTIAL, fixtures chưa là clinical gold standard; không suy general perfect retrieval hoặc naturalness/live synthesis. Không sửa Composer/prompt/templates để tối ưu metrics.

## 17. Regression results

[Checks](../outputs/phase52c1_checks_3fbc9d40defb.json): 422 backend tại mốc trước hai test bổ sung, 55 KG/diagnostic, 16 TLS, seed check và default offline dry-run PASS. [Backend cuối](../outputs/phase52c1_backend_final_20261224.json): **424 tests PASS, 0 failures/errors/skips**, gồm 19 tests mới C.1. Không cộng các lần chạy thành test count.

Sau full backend424, thêm fail-fast guard nếu output evidence filename đã tồn tại trước mọi connection/mutation; [targeted19 cuối](../outputs/phase52c1_targeted_final_20261224.json) PASS bao gồm guard này. Không cần chạy lại toàn regression cho thay đổi CLI guard đã kiểm tra đúng phạm vi.

Các test mới phân biệt offline projection, in-memory mocked transaction store và real database reads. Existing core regression giữ urgent safety, grounding/citations, 8-feature/explicit assessment/confirmation/correction/expiry, persistence/ownership/subject/idempotency và legacy workflows. Real transaction/restore NOT RUN; frontend/browser/build NOT RUN vì không sửa UI. Lần sandbox đầu lỗi SQLite/temp permissions; chạy lại ngoài sandbox PASS, không bỏ assertion hoặc thay test để né lỗi. 39 task temp dirs đã được dọn theo path/time, giữ thư mục phiên cũ.

## 18. Changed files

Source sửa: knowledge_applicability, knowledge_service, neo4j_service; phase52_candidate/phase52_plan; faq_knowledge_p0; build_kg_seed (guard); check_chat_backend (đăng ký tests). Mới: knowledge_serialization, phase52_migrate, phase52c1_prepare/verify, test_phase52_migration, launcher và candidate v2. Các file A/B khác trong initial dirty worktree giữ nguyên.

Docs sửa đúng contract/handoff/commands/decision status: báo cáo này, KNOWLEDGE_COVERAGE_PHASE52, DEVELOPMENT_STATUS, PROJECT_CONTEXT, architecture, AGENT_MAP, DECISIONS, roadmap, CHAT_LLM_DESIGN, README và README kho KG. Không sửa Composer/LLM/provider/DL/rules/history/API/TLS helper hoặc baseline data/Cypher.

## 19. Evidence paths

- `outputs/phase52c1_integrity_start_20261224.json`: protected hashes trước sửa; không chứa secret values.
- `outputs/phase52c1_baseline_export_20261224.json`: actual read-only KG export.
- `outputs/phase52c1_manifest_20261224.json`: proposed exact migration images.
- `outputs/phase52_eval_5e68d714e90a.{json,md}`: seven-turn/scenario evaluation mới, giữ evidence A/B.
- `outputs/phase52c1_checks_3fbc9d40defb.json` và `phase52c1_backend_final_20261224.json`: checks thực chạy.
- `outputs/phase52c1_cleanup_20261224.json`: 39 synthetic temporary directories đã dọn.
- `outputs/phase52c1_review_20261224.json`: structured fact review/metrics/applicability/parity/rehearsal/integrity cuối.

## 20. Resources and security

0 Gemini generation/count/retries, 0 Aura writes/schema mutations; chỉ read-only export trên Aura qua shared TLS. Không đổi .env/key/model/provider/SDK/timeout/budget/billing/trust; không install/embedding/train/production seed/purge/history access/restart/commit/push. `.env` chỉ hash nội bộ và repository nạp cấu hình khi export, không in nội dung/credentials. Audit whitelist không đổi. Tests không dùng patient data thật; subprocesses đã kết thúc, không để test worker nền.

## 21. Remaining blockers and limitations

Chưa có real apply/rollback/restore evidence trên isolated target hoặc xác minh account backup/snapshot. Exclusive maintenance window cần được bảo đảm ngoài tool. Export hiện tại phải được re-export/review khi có drift hoặc đổi target/schema; không bypass check. Runtime legacy version provenance còn hạn chế ở facts cũ. Chưa clinician review/user acceptance/live Gemini synthesis. ADA2027 blocked, Phase5.1 Live Acceptance tiếp tục BLOCKED503, không retry. Không tự chuyển C.2/5.3.

## 22. Exact proposed future commands — CHƯA CHẠY MUTATIONS

Các lệnh dưới chỉ là đề xuất cho **sau approval riêng** và real isolated transaction/recovery checks. `$approved` khóa export hiện tại của target Aura này; không dùng cho isolated DB hoặc snapshot mới. Nếu drift/target khác, export read-only vào filename mới, review lại target/hash/manifest và xin approval tương ứng. Không dùng test production để thay missing real isolated verification.

```powershell
$approved = @(
  '--snapshot', 'outputs/phase52c1_baseline_export_20261224.json',
  '--batch-id', 'phase52-c1-20261224',
  '--approved-candidate-sha256', '010d533cf88bc78b22c8c39293fb4ec28affb94177ba6c6c82c22fe5e530e57b',
  '--approved-baseline-sha256', '0cd07daf20c111379ffeb1a8a0f0f5d35bf7f6e6e3c20e98ce76239472fbf4a0',
  '--approved-export-sha256', 'c0b7106db5dd58b4c69f8f9623abcb3fddd6985b995f911e720e5e5b5254fbd5',
  '--expected-target-sha256', '6d66663d46b68e496d0d2990316a909a48d44e1819f342ba1d936766523d0766'
)
# Offline review; zero DB writes or connections:
.venv/Scripts/python.exe -X utf8 -B backend/scripts/phase52_migrate.py --mode plan @approved
# Only after separately approved deployment, tested recovery and exclusive maintenance:
.\start_knowledge_migration.ps1 --mode apply --online --execute --exclusive-maintenance @approved
# Read-only reconciliation, including unknown commit outcome:
.\start_knowledge_migration.ps1 --mode verify --online @approved
# Only after separately approved rollback and reviewed exact postimage:
.\start_knowledge_migration.ps1 --mode rollback --online --execute --exclusive-maintenance @approved
```

Re-export nếu cần (read-only, filename phải mới):

```powershell
.\start_knowledge_migration.ps1 --mode export --online --output outputs/phase52_baseline_NEW_ID.json
```

## 23. Phase 5.2C.2 readiness decision

**PARTIAL — ADDITIONAL_VERIFICATION_REQUIRED.** C.1 implementation/offline/mock checks và read-only baseline export đã có; **chưa phê duyệt/chưa thực hiện C.2**. Next action: review candidate/tool/report, xác định isolated target và account recovery capability, hoàn tất real transaction/restore checks, rồi mới quyết định approval theo đúng hash/target/batch. Dừng sau báo cáo; không tự triển khai Aura hoặc retry Gemini.
