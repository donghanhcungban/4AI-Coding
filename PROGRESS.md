# PROGRESS.md — Base-AI-Coding

> Nhánh làm việc: `seeker/gifted-albattani-bk6hn5` · Mốc nguồn: `d47a222` (#35 đã merge)

## Đang làm
- Tối ưu sau đợt tinh gọn #35: trả hết 4 nợ 🟢 mở trong `DEBT.md`.

## Tiếp theo
- Mở PR nháp, chờ CI, review mức cao (chạm hook), merge ghim head.

## Quyết định
- Giữ guard Claude/Codex, cổng CI, ruleset, luật nợ review, quy trình merge ghim head và checkpoint UACM-lite.
- codex-adapter xét thân patch trong Bash khi lệnh có `apply_patch` hoặc khung `*** Begin Patch`; tên lệnh che bằng nháy vẫn là giới hạn đã chấp nhận.

## Bàn giao phiên
- Đã rà: không còn tham chiếu treo tới file bị xoá ở #35; nhánh `seeker/optimistic-cray-vg4qfx` cũ hơn `main`, không có việc dở.
- Đột biến `sv > SCHEMA_VERSION + 1` làm `tests.test_context` đỏ (1 failure) — test biên có hiệu lực.
