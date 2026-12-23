# Chỉ thị làm việc cho Codex

## Chọn context tối thiểu

- Chưa biết project: `docs/PROJECT_CONTEXT.md`.
- Workflow/API/schema/storage: `docs/ARCHITECTURE.md`.
- Agent/class/method/dependencies/test: `docs/AGENT_MAP.md`.
- Handoff, bằng chứng test và hạn chế: `docs/DEVELOPMENT_STATUS.md`.
- Định hướng/ưu tiên: `docs/ROADMAP.md`; trạng thái quyết định: `docs/DECISIONS.md`.
- Chỉ đọc tài liệu, section, class, method và test cần cho nhiệm vụ. Dùng `rg` tìm vị trí trước khi mở rộng context; không phân tích lại toàn repository nếu không cần.
- Không đọc lại file đã có đủ context, trừ khi cần xác minh hoặc file đã thay đổi.

## Trước nhiệm vụ

1. Xác định mục tiêu, phạm vi, ràng buộc và handoff liên quan; không tự tạo công việc chưa được giao.
2. Chọn context tối thiểu; chỉ đọc source/caller/callee/contract/test bị ảnh hưởng khi nhiệm vụ cần.
3. Với thay đổi kiến trúc lớn, phân tích và trình bày phương án, trade-off, ảnh hưởng contract và cách kiểm chứng trước khi triển khai; chỉ xin xác nhận nếu chưa được người dùng chấp thuận phương án.

## Trong nhiệm vụ

- Làm đúng phạm vi, tránh refactor hoặc đọc module không liên quan; mở rộng context khi có phụ thuộc hoặc điểm chưa rõ cụ thể.
- Kiến trúc hiện tại là **baseline**, không bất biến. Được cải tiến theo yêu cầu người dùng; không coi CURRENT_BASELINE là quyết định ACCEPTED hay lệnh cấm thay đổi.
- Source hiện tại phân xử trạng thái triển khai khi khác docs; đọc method body/assertion vì tên test/docstring/phase có thể cũ.
- Phân biệt có code, có test, test đã chạy PASS, người dùng nghiệm thu và đề xuất; không biến checklist thành bằng chứng PASS.
- Tuân thủ phạm vi từng phiên; không tự commit/push, train/seed/purge DB khi chỉ sửa tài liệu.

## Sau nhiệm vụ

- Rà soát diff trong phạm vi thay đổi; chạy kiểm tra phù hợp, không chạy lại toàn suite nếu không cần.
- Sau sửa code, **chỉ cập nhật tài liệu có nội dung bị ảnh hưởng**; dùng link thay cho sao chép.
- Cập nhật Current Task / Session Handoff khi có thông tin bàn giao thay đổi; ghi đúng việc hoàn tất/còn lại, file sửa, kiểm tra thực tế, blocker và next action. Không tạo nhiệm vụ phát triển giả định.
- Báo cáo kết quả, kiểm tra chưa chạy/lý do và điều cần xác minh; giữ bằng chứng cũ có mốc phiên rõ ràng.

## Nghiệp vụ và tài nguyên

- Demo học thuật: nhãn dataset/score chưa hiệu chuẩn không phải chẩn đoán hay xác suất mắc bệnh; không suy ra type bệnh, thuốc, liều hoặc điều trị.
- Giữ provenance và semantics của prediction/rule flags/evidence/report; không bịa kết quả hay fallback im lặng khi dependency lỗi. Cải tiến LLM vẫn phải kiểm soát an toàn y khoa và căn cứ bằng chứng.
- Audit hiện chỉ persist metadata whitelist; không thêm features/question/prediction/evidence/report text/raw exception vào audit hoặc log.
- Không đọc `.env`, credentials, môi trường ảo, dependencies đã cài, cache, model binary, raw dataset lớn hoặc audit DB nếu không cần; không đưa bí mật vào output.
- Chỉ đọc `.env.example` khi cần tên config, không suy ra runtime từ mẫu. Lệnh chạy/check và tác dụng phụ ở PROJECT_CONTEXT; health có thể tạo SQLite, backend test có thể tạo DB/train artifact tạm.
- Không cài dependencies hoặc train lại chỉ để kiểm chứng Markdown.

## Duy trì context

- ARCHITECTURE sở hữu contract/workflow; AGENT_MAP điều hướng source; DEVELOPMENT_STATUS giữ handoff/bằng chứng; ROADMAP giữ định hướng/đề xuất; DECISIONS giữ trạng thái/lý do quyết định.
- Hướng dẫn GIAI_DOAN_*, DL_K* và KG là lịch sử/chuyên sâu, chỉ đọc khi cần. Quy trình phase/ZIP và PDF giảng viên chưa được xác minh còn áp dụng; không tự nhận đã đối chiếu.
- Viết tiếng Việt, giữ class/method/thuật ngữ kỹ thuật; ghi nguồn/mốc kiểm chứng, không tự gán ACCEPTED. Giữ AGENTS.md dưới 150 dòng nếu có thể.
