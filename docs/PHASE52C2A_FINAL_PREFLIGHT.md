# Phase 5.2C.2A — Final deployment preflight

Mốc: 24/12/2026; commit `ab7cc00` cùng worktree A/B/C.1 chưa commit được bảo toàn. User chỉ dùng một Aura Free instance, không Docker/paid resources/additional instance hoặc database infrastructure. Phiên này chỉ read-only Aura, local artifacts và offline/mock tests. Không production deployment.

## 1. Overall readiness status

**READY_FOR_CONTROLLED_DEPLOYMENT_APPROVAL_WITH_LIMITATIONS.** Đủ căn cứ để người dùng xem xét một controlled deployment theo artifact/target/batch cụ thể; **chưa phải approval C.2B**, chưa real migration/rollback/restore verified, không zero-risk hoặc clinical acceptance.

Candidate/manifest integrity, exact Aura baseline, fresh logical export, dry-run và recovery structural completeness đều PASS; thiếu sót manifest approval binding trong CLI đã sửa và kiểm thử. Không còn critical defect chưa xử lý trong phạm vi review. Real transaction/rollback/restore và account-specific snapshot capability vẫn là residual risks cần người dùng chấp nhận rõ hoặc giữ candidate offline. Không dùng việc thiếu Docker để tuyên bố các kiểm chứng chưa chạy là PASS.

## 2. Candidate and manifest integrity

Hash được tính lại từ actual bytes, không lấy prompt làm bằng chứng:

| Artifact | SHA256 bytes — PASS |
|---|---|
| Candidate v2,14 facts | `010d533cf88bc78b22c8c39293fb4ec28affb94177ba6c6c82c22fe5e530e57b` |
| Reviewed C.1 manifest | `18403fa6c3841fb27b8af31eda9a9e4aea5c060bac648950f0334eef356a7186` |
| Canonical baseline | `0cd07daf20c111379ffeb1a8a0f0f5d35bf7f6e6e3c20e98ce76239472fbf4a0` |

Candidate medical facts, manifest, baseline và v1 không sửa. Plan mới được đối chiếu toàn bộ với manifest cũ, không regenerate manifest để che drift. [Actual checks](../outputs/phase52c2a_20261224_18599478/preflight.json).

## 3. Current Aura connectivity

**REAL AURA READ-ONLY VERIFIED:** project venv Python3.13.3, Neo4j driver6.4.1; authentication/accessibility PASS từ actual reads. Shared TLS bootstrap `Preserve` nguyên trạng; `neo4j+s`, CA certificate required và hostname verification; không thay CA/trust/config. [Neo4j connection manual](https://neo4j.com/docs/python-manual/current/connect-advanced/) mô tả `+s` dùng CA-signed certificates, mặc định cho Aura.

Target identity fingerprint vẫn `6d66663d46b68e496d0d2990316a909a48d44e1819f342ba1d936766523d0766`, khớp C.1. Không in endpoint/credentials. Runtime LLM_ENABLED=false. `knowledge_version=demo-kg-v1.3-p1` là legacy runtime fallback được đối chiếu bằng exact baseline; chưa có persisted version marker.

## 4. Exact baseline comparison

**BASELINE_VERIFIED_READ_ONLY.** [Structured comparison](../outputs/phase52c2a_20261224_18599478/baseline_comparison.json) không có differences. So exact IDs, labels, mọi projected KG node properties, relationship types/endpoints/properties, references, aliases, ba constraints, năm indexes, journal và target. Global node/relationship aggregates cũng khớp; không bỏ qua unexpected nodes ngoài KG hoặc dependencies.

Actual:35 Topic/137 Fact/29 Source =201 KG nodes;137 HAS_FACT/137 SUPPORTED_BY/34 RELATED_TO =308 edges;0 journal. Không candidate ID collision. `risk_factors.aliases` giữ đúng chín aliases cũ; plan thêm sáu aliases theo reviewed manifest. Batch `phase52-c1-20261224` vẫn **NOT_APPLIED**.

## 5. Fresh recovery export

[Fresh baseline_before.json](../outputs/phase52c2a_20261224_18599478/baseline_before.json), [baseline_after.json](../outputs/phase52c2a_20261224_18599478/baseline_after.json), [recovery metadata](../outputs/phase52c2a_20261224_18599478/recovery.json) có timestamp, dataset version/provenance, target fingerprint, hashes, inventory và alias preimage. Raw snapshot giữ full public KG properties/edges và schema/index inventory, journal state; metadata ở sidecar để không làm thay đổi approved snapshot contract.

Export parse/round-trip PASS; required properties/references/cardinality PASS; full snapshot canonical hash khớp dữ liệu đọc thật. Chỉ lưu raw export sau khi actual snapshot khớp curated public baseline, không export unexpected/sensitive properties. Drift diff nếu có chỉ ghi paths/hashes, không raw values.

- Fresh export SHA256 bytes: `073f883ac32a6327e04dfac3b0f57a0e526e0927f4d06b820049a65451a1955b`.
- Canonical snapshot SHA256: `049ef603558691e991bf7d536ccc58477725454b34736e1f4b2706b7c7262094`, giống reviewed C.1 snapshot.
- Byte hash khác file C.1 vì export mới dùng sorted JSON keys; semantic snapshot không đổi. Không đổi expected hash của candidate/manifest/baseline.

Đủ thông tin cấu trúc để tái tạo baseline KG logical properties/endpoints/aliases và bảo toàn reused Sources. Đây là **KG logical export**, không full database backup, Aura snapshot hoặc tested restore. Schema inventory không phải backup toàn bộ DBMS/users/privileges/configuration. General restore chưa có procedure đã thử thật; surgical rollback chỉ áp dụng khi approved postimage còn nguyên.

## 6. Aura Free backup/snapshot limitations

[Official Aura FAQ](https://neo4j.com/cloud/platform/aura-graph-database/faq/) mô tả Free cho export một backup snapshot tại một thời điểm, không rolling seven-day backups. [Official export instructions](https://neo4j.com/docs/aura/tutorials/migration-free/) có thao tác chọn existing instance → Snapshots → Export và giữ `.backup`. Chỉ dùng phần tài liệu về export capability; không thực hiện hoặc đề xuất các bước drop schema/upgrade/create instance trong workflow migration rộng hơn của trang đó.

| Phân loại | Trạng thái |
|---|---|
| Plan Free / một instance | USER_CONFIRMED, không tự suy quyền console |
| Documented snapshot/export capability | Đã đọc official docs |
| Account-specific permissions | **ACCOUNT_CAPABILITY_UNVERIFIED** |
| Actual available snapshot/retention | UNVERIFIED |
| User-confirmed console Export availability | Chưa được cung cấp |
| Full backup / snapshot restore / real restore | NOT RUN |

User cần kiểm tra trong Aura Console của instance hiện có: mục Snapshots/Backup & Restore khả dụng; snapshot timestamp/status; menu Export có enabled không; quyền tải artifact và restore được UI cho phép; không nâng cấp/tạo resource. Không cần cung cấp password. Nếu không có snapshot phù hợp, quyết định phải ghi rõ dựa trên logical export + guarded rollback chưa thử thật, không coi tương đương verified snapshot restore.

## 7. Migration implementation findings

[Implementation review](../outputs/phase52c2a_20261224_18599478/implementation_review.json) dựa trên method bodies và tests, không chỉ docs. Phát hiện C.1 CLI chưa đọc/validate approved manifest; reconstructed plan có thể bỏ qua thay đổi ở file manifest đã review. Đã bổ sung `validate_manifest`, `--manifest`, `--approved-manifest-sha256`: apply/rollback/verify bắt buộc có, snapshot-bound plan kiểm tra khi cung cấp. Byte hash và toàn bộ operations/images/aliases/journal/target phải khớp trước driver connection. Mọi mismatch abort.

Default plan vẫn offline, không driver/dotenv; không tự fallback database sau identity mismatch. Output filename đã tồn tại fail trước connection/mutation. Candidate, manifest và runtime Agent code giữ nguyên. Writer source SHA256 sau fix: `39edb2542790f9de311c53a45c9ca10ce8349d984cf08b6c3454647c06589375`.

## 8. Cypher compatibility findings

**STATIC REVIEWED/OFFLINE MOCK VERIFIED**, chưa compile/execute write Cypher trên Aura. Payload/IDs đều parameterized; label/type nội suy chỉ từ fixed allowlist. `CREATE` chỉ thêm nodes/edges; `SET n=$props` chỉ trên nodes mới, không overwrite node baseline theo ID. [CREATE manual](https://neo4j.com/docs/cypher-manual/current/clauses/create/) và [SET manual](https://neo4j.com/docs/cypher-manual/current/clauses/set/) mô tả map properties/parameter replacement semantics này.

Serializer dùng flat scalar/homogeneous-list properties, nested maps thành JSON strings; phù hợp [Neo4j property types](https://neo4j.com/docs/cypher-manual/current/values-and-types/property-structural-constructed/). Metadata qualifiers/source review/version/locator/retrieval date/batch giữ đủ. Alias update đúng preimage; journal trong batch; rollback xóa đúng typed endpoints/IDs/ownership. Constraints hiện có đủ unique-ID checks, không DDL.

Write EXPLAIN/PROFILE **NOT RUN**: preflight chỉ cho exact read allowlist, không dispatch bất kỳ write-shaped statement nào. Static review không chứng minh actual transaction, constraint enforcement/permissions hoặc write-path compatibility trên Aura.

## 9. Transaction and idempotency review

Một explicit transaction; full preconditions trước transient lock và sau lock, mọi KG mutation/journal cùng transaction, exact postimage trước commit. Không per-operation commits/hidden writer ngoài transaction, không managed retries. [Neo4j transaction manual](https://neo4j.com/docs/python-manual/current/transactions/) phân biệt explicit transactions với automatic retries của managed transactions.

Anchor lock chỉ serialize cooperating tool invocations; không ngăn arbitrary writers. C.2B phải bảo đảm exclusive maintenance và kiểm tra lại preconditions ngay trước ghi, không chỉ tin snapshot C.2A.

NOT_APPLIED/APPLIED_EXACT/ROLLED_BACK_EXACT dùng full journal+snapshot+target/hash. ID collision/partial state/drift abort. Unknown commit/process interruption/opaque errors phải reconnect writer-routed verify actual state, chờ transaction settle rồi mới quyết định; không blind retry. Read-only verify được dùng để kiểm tra idempotency, không cần thử repeated apply trên Aura.

## 10. Rollback review

Exact postimage/ownership/alias/schema/target và toàn bộ touching dependencies phải khớp. Xóa từng approved edge rồi added nodes, giữ reused Topic/Source và baseline nodes; khôi phục aliases đúng original list. Không DETACH DELETE, full reseed/purge hoặc sửa chat snapshots. Giữ journal tombstone `ROLLED_BACK`.

MOCK VERIFIED cả55 apply/38 rollback failure points, unknown commit hai chiều, repeated rollback, external dependency/drift/ownership rejection. **REAL ROLLBACK/RESTORE NOT RUN.** Sau tombstone, tool one-shot hiện tại không tự tạo batch mới trên journal history; migration tiếp cần review riêng. Rollback trên Aura cần approval riêng, không mặc định đi kèm approval apply.

## 11. Final dry-run result

[Dedicated CLI dry_run.json](../outputs/phase52c2a_20261224_18599478/dry_run.json) khớp toàn bộ reviewed manifest. Lệnh thực tế dùng `--mode plan`, fresh export, original manifest và approved hashes/target/batch; không `--online`, không driver connection từ dry-run child.

[Before/after comparison](../outputs/phase52c2a_20261224_18599478/dry_run_comparison.json): snapshot/aggregates/version không đổi. Hai explicit read transactions, tổng24 allowlisted query dispatches; mọi result counters `contains_updates=false`, `contains_system_updates=false`. Không coi read access mode là security boundary duy nhất: query text được kiểm tra trước dispatch. `db.info()` được [official procedure manual](https://neo4j.com/docs/operations-manual/current/procedures/built-in-procedures/) ghi mode READ.

## 12. Expected deployment operations

| Operation | Planned |
|---|---:|
| KG nodes to create |2 Topic +14 Fact +4 Source =20 |
| Relationships to create |14 HAS_FACT +14 SUPPORTED_BY +4 RELATED_TO =32 |
| Existing durable property update |1 risk_factors.aliases update |
| Baseline nodes preserved |201;737 original properties, ngoại trừ aliases bổ sung có preimage |
| Baseline edges preserved |308 |
| Journal/version operation |CREATE1 KnowledgeMigration cùng transaction |
| Transient lock |SET/REMOVE anchor property trong future transaction; không tồn tại ở postimage |
| Expected postimage |37/151/33 =221 KG nodes;151/151/38 =340 edges;1 journal ngoài KG |
| Expected rollback |35/137/29,308 edges và aliases/schema ban đầu;1 ROLLED_BACK journal |

Preconditions: exact baseline/target/schema/indexes/references, valid metadata, no collisions, correct aliases, approved hashes/manifest/batch, no previous batch và exclusive maintenance. Bất kỳ mismatch/drift/unavailable/dependency nào đều block; không tự sửa baseline hoặc manifest.

## 13. Runtime compatibility

Runtime source hashes giữ nguyên C.1; targeted tests mới chạy candidate validation, serializer/source snapshots, malformed metadata rejection, applicability, three-repository parity, grounding/conversation/history/legacy compatibility. KGRAG nhận context typed; Coordinator giữ whitelist/subject isolation; Explanation dùng grounded evidence/source snapshots; không autoDL hoặc đổi medical safety policy.

Actual production `Neo4jKnowledgeRepository.knowledge_version()` được gọi trên Aura bằng explicit allowlisted read adapter; candidate metadata live sau apply **NOT RUN**. C.2B cần live retrieval/actual Chat API LLM disabled/exact7-turn/direct knowledge/age/symptom/test/legacy checks, fresh synthetic workspace, không production history. Chỉ sau deployment verification và review mới publish versioned canonical offline release giữ source metadata/version; không full seed hoặc publish candidate ở C.2A.

## 14. Regression results

[New regression evidence](../outputs/phase52c2a_20261224_18599478/regression.json):

- **46 targeted PASS**:18 candidate/knowledge +21 migration +7 new preflight tests.
- **426 backend PASS**,0 failures/errors/skips: full relevant helper sau manifest fix; không cộng với targeted vì overlap.
- **16 TLS bootstrap PASS**,0 failures/errors/skips.
- AST4 files và diff whitespace checks PASS; link/fence/integrity checks trong final security artifact.

55 KG/diagnostic/seed/full metadata parity C.1 evidence vẫn được bảo toàn; không tuyên bố chạy lại55 ở phiên này. Frontend/browser/build NOT RUN vì không đổi frontend. Real transaction/rollback/restore, Gemini live NOT RUN. Có một lỗi quoting ở lệnh regression shell trước dispatch; đã dùng saved Python runner và chạy suites thành công, không phải lỗi test ứng dụng.

## 15. Changed files

Sửa `backend/scripts/phase52_migrate.py` và `backend/tests/test_phase52_migration.py` cho manifest binding/guards. Mới `backend/scripts/phase52c2a_preflight.py` và `backend/tests/test_phase52_preflight.py` cho allowlisted reads/recovery/integrity/dry-run. Không sửa runtime Agents, applicability/medical candidate, serializer, TLS helper/config, `.env`, canonical dataset hoặc reviewed manifest.

Docs current status/CLI/handoff cập nhật: DEVELOPMENT_STATUS, DECISIONS, KNOWLEDGE_COVERAGE_PHASE52, roadmap và context/README/architecture/AGENT_MAP liên quan. Báo cáo C.1 và evidence lịch sử giữ nguyên. Không commit/push.

## 16. Evidence paths

Thư mục duy nhất: `outputs/phase52c2a_20261224_18599478/`:

- `session_start.json`: initial worktree/protected hashes.
- `preflight.json`: integrity/runtime/TLS/identity/inventories/24 read counters/actual CLI.
- `baseline_comparison.json`, `baseline_before.json`, `baseline_after.json`, `dry_run_comparison.json`.
- `recovery.json`: timestamp/export/reference/metadata/hash completeness.
- `dry_run.json`: exact plan/operations/pre/post/rollback images, không thay original manifest.
- `implementation_review.json`: findings/fix/static Cypher/runtime/idempotency/rollback review.
- `regression.json`, `run_regression.py`: actual test results/reproducible commands.
- `controlled_deployment_commands.md`: proposed apply/verify/rollback và failure handling.
- `security_integrity.json`: protected hashes/doc checks/final classification, tạo cuối phiên.

## 17. Resource and security verification

**0 Gemini generation/count/retry;0 Aura writes/schema mutations.** Không gọi migration apply/rollback trên Aura. Không seed/purge/restore/paid resources/new instance/install/train/.env/credentials/model/SDK/budget/billing/TLS changes. Không đọc/xóa production chat history, restart backend hoặc dùng patient data thật. `.env` chỉ hash và runtime config load cần thiết, không in secret values. Không workers để chạy ngầm; test subprocesses đã kết thúc.

## 18. Residual risks

| Phân loại | Kết luận |
|---|---|
| Verified on real Aura read-only | TLS/auth/target, exact201/308 baseline/schema/indexes/aliases/journal, current runtime version, fresh logical export, before/after24 reads không updates |
| Verified offline/mock | Manifest guard, candidate/metadata/parity, atomic failure/replay/rollback safeguards, CLI dry-run exact images,426 backend/46 targeted/16 TLS |
| Not verified on real database | Write Cypher compilation/execution/permissions, atomic apply/rollback, unknown-commit real failure, snapshot/full restore, candidate live runtime |
| Remaining blockers | Không critical integrity/drift/tool defect chưa xử lý trong review; account snapshot capability và real transaction/restore vẫn UNVERIFIED, không chuyển thành PASS |
| User decision required | Chấp nhận hoặc từ chối controlled deployment với limitations, xác nhận maintenance/recovery basis và approval riêng C.2B; rollback approval riêng |

Logical export có đủ dữ liệu KG về mặt cấu trúc nhưng general restore chưa thử thật. Guarded rollback có thể abort khi có drift/dependencies; không phải cam kết luôn recovery được. Network/process failure có thể để commit outcome unknown, cần reconcile. Source clinical expert validation chưa có; ADA2027 SOURCE_VERIFICATION_BLOCKED và Phase5.1 Live Acceptance BLOCKED503 giữ nguyên. Không suy live/clinical quality từ regression PASS.

## 19. Exact proposed apply/verify/rollback commands

[Command plan đầy đủ, copyable, khóa source/hash/target/batch](../outputs/phase52c2a_20261224_18599478/controlled_deployment_commands.md). CLI flags được đối chiếu actual `--help`; từ workspace root:

```powershell
# Sau khi khai báo $approved đúng nguyên văn trong command plan:
.venv/Scripts/python.exe -X utf8 -B backend/scripts/phase52_migrate.py --mode plan @approved
.\start_knowledge_migration.ps1 --mode verify --online @approved
# ONLY AFTER SEPARATE C.2B APPROVAL + MAINTENANCE:
.\start_knowledge_migration.ps1 --mode apply --online --execute --exclusive-maintenance @approved
.\start_knowledge_migration.ps1 --mode verify --online @approved
# ONLY AFTER SEPARATE ROLLBACK APPROVAL:
.\start_knowledge_migration.ps1 --mode rollback --online --execute --exclusive-maintenance @approved
.\start_knowledge_migration.ps1 --mode verify --online @approved
```

Command plan giữ fresh export SHA, original manifest SHA, writer SHA, candidate/base SHA và target identity. Không chạy write commands này trong C.2A. Before apply phải verify NOT_APPLIED và kiểm tra lại transaction preconditions; sau commit reconnect verify APPLIED_EXACT. Unknown outcome → reconcile, không mặc định rollback. Runtime failure → điều tra trước, không tự đảo DB. Mọi drift → dừng review, không purge/reseed hoặc sửa expected hashes.

## 20. Recommendation for user approval

Có thể trình người dùng xem xét **controlled C.2B approval với limitations**, đúng candidate/manifest/source/target/batch nêu trên. User cần quyết định recovery basis khi account snapshot/real restore chưa verified và xác nhận exclusive maintenance. Nếu không chấp nhận residual risks, giữ candidate offline; có thể xem xét Phase5.3 theo scope/approval riêng mà không cập nhật Aura. Không đề xuất Docker/paid infrastructure/additional instance.

**Dừng tại C.2A. Chưa C.2B, chưa production deployment complete, chưa approval rollback, không Gemini retry.**
