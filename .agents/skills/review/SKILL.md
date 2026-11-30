---
name: review
description: Rà diff/PR độc lập trước khi merge, theo thứ tự đúng spec → logic & ca biên → bảo mật → test → thống nhất. Dùng khi gõ /review hoặc PR rủi ro cao cần review.
---

# /review

1. Lấy diff thật: `git diff <base>...HEAD` (hoặc `gh pr diff <N>`); ghi **SHA head** đã rà.
2. Đối chiếu spec/mô tả: thiếu hoặc thừa phạm vi?
3. Logic & ca biên: rỗng/null/0, lỗi I/O, đồng thời, thời gian, Unicode, tràn.
4. Bảo mật: đầu vào không tin cậy, xác thực/phân quyền, bí mật, phụ thuộc mới.
5. Test: thay đổi hành vi có test; test có thật sự fail khi code sai không?
6. Chạy lệnh kiểm (test/lint) — đọc output thật.
7. Báo cáo: mỗi phát hiện `file:dòng` · mức 🔴/🟡/🟢 · đường tái hiện · đề xuất. 🔴 phải sửa trước merge; 🟡/🟢 chưa sửa thì ghi nợ vào `DEBT.md`; đạt ngưỡng 10 🟡 hoặc 30 🟢 thì sửa toàn bộ nợ mở mọi mức trước việc mới (`AGENTS.md` §2b). Review **một lần** mỗi PR ở đúng head; push thêm commit mới → head đổi → báo lại phần delta.
8. Kết luận: APPROVE / REQUEST CHANGES / INCONCLUSIVE. Người rà phải mạnh hơn hoặc bằng người viết.
