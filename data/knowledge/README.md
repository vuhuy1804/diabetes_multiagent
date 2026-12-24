# Knowledge Graph — P1 (`demo-kg-v1.3-p1`)

**Phase5.2C.2A,24/12/2026:** candidate v2/canonical/v1/manifest giữ nguyên; exact Aura baseline/fresh logical export/dry-run PASS. Dedicated CLI apply/rollback/verify cần approved manifest path/hash; dùng [command plan và readiness limits mới](../../docs/PHASE52C2A_FINAL_PREFLIGHT.md), không dùng C.1 command block thiếu manifest guard. Chưa deploy/publish/seed; một Aura Free,0 writes/Gemini. Real transaction/rollback/restore chưa verified.

**Phase5.2C.1,24/12/2026:** v2 ở `candidates/phase52_enhancement_v2_c1.json`; v1/canonical baseline/Cypher giữ nguyên. Default offline plan: `.venv/Scripts/python.exe -X utf8 -B backend/scripts/phase52_migrate.py`. Legacy generator fail fast cho scoped metadata để tránh mất qualifiers/provenance; không full seed deploy candidate. [Hash/rollback/readiness](../../docs/PHASE52C1_PREDEPLOYMENT_REVIEW.md);0 Aura writes, real isolated transaction/restore NOT RUN.

Phase5.2A/B,24/12/2026: baseline dưới đây vẫn khớp Aura35/137/29. `candidates/phase52_enhancement.json` là overlay offline tách biệt, chưa approved/deployed Aura; không chạy full seed để deploy vì generator chưa serialize scoped metadata. [Nguồn, inventory, validation và kế hoạch C](../../docs/KNOWLEDGE_COVERAGE_PHASE52.md). Overall PARTIAL: formal ADA2027 source gate và raw retrieval relevance;0 Gemini/0 Aura writes.

35 Topic, 137 Fact, 29 Source và 34 quan hệ `RELATED_TO`, bao gồm dữ liệu cũ từ P0/V2. Đây là kho kiến thức giáo dục được biên soạn và gắn nguồn, không phải dữ liệu y khoa đã thẩm định dùng để chẩn đoán.

- `curated_knowledge.json` là nguồn dữ liệu chuẩn.
- `DB_diabet.cypher` được tạo tự động từ JSON bằng `backend/scripts/build_kg_seed.py --write` và nạp bằng `MERGE` để tránh trùng ID.
- `priority` là metadata tùy chọn trên Topic để tăng ưu tiên alias đầy đủ của chủ đề chuyên biệt; P0 để 0. Neo4j trả `coalesce(t.priority,0)`.
- Các Agent khác không thay đổi hợp đồng. KG/RAG vẫn trả Fact có nguồn và không suy diễn từ các dữ kiện ngoài kho.

## Lệnh nhanh (chạy từ thư mục project)

```powershell
.\.venv\Scripts\python.exe backend/scripts/build_kg_seed.py --check
.\.venv\Scripts\python.exe backend/scripts/neo4j_cli.py seed
.\.venv\Scripts\python.exe backend/scripts/neo4j_cli.py check
.\.venv\Scripts\python.exe backend/scripts/evaluate_kg_p1.py --offline
.\.venv\Scripts\python.exe backend/scripts/evaluate_kg_p1.py
```

Tài liệu đầy đủ: `docs/HUONG_DAN_MO_RONG_NEO4J_P1_2026.md`.
