# DEBT.md — nợ review

> 🔴 không ghi nợ — sửa trước merge. Ngưỡng (AGENTS.md §2b): 10 🟡 / 30 🟢 nợ mở cùng mức → sửa toàn bộ mức đó trước việc mới.
> Một dòng mỗi nợ, bắt đầu bằng `- <mức>` để đếm: `grep -c '^- 🟢' DEBT.md`. Sửa xong thì xoá dòng.

## Nợ mở
- 🟢 `scripts/context.py` (PR #19) — test chưa khoá lookahead cờ lồng ở mẫu nháy có khoảng trắng · tái hiện: đổi `(?!FLAG(?!VAL))` thứ hai thành `(?!FLAG)` thì test vẫn xanh, `password: "nonesuch` lọt · nguồn: review #19 vòng 2 · 2026-11-28
- 🟢 `CHANGELOG.md`, `PROGRESS.md`, `tests/test_context.py` (PR #19) — ghi "trả 4 nợ" nhưng chỉ 3 mục; tên test `test_flags_unclosed_quotes_and_scheme_urls` lệch nội dung · nguồn: review #19 vòng 2 · 2026-11-28
- 🟢 `scripts/context.py` — giá trị trông như scheme được miễn che ở dạng có khoảng trắng · tái hiện: `password: x://hunter2abc` giữ nguyên (cả main) · nguồn: review #19 vòng 2 · 2026-11-28
- 🟢 `scripts/context.py` `write_checkpoint` — checkpoint sửa tay có trường list sai kiểu chặn mọi lần ghi · tái hiện: đặt `ci.evidence_refs` = chuỗi trong `checkpoint.json` → `checkpoint write` exit 2 (`$.ci.evidence_refs: cần list`) · nguồn: review #17 vòng 1 (nghi ngờ, không tạo được từ phiên bản cũ) · 2026-11-28

## Giới hạn đã chấp nhận (không tính nợ)
- `scripts/context.py` — `password: supersecret` (khoảng trắng, chữ thường < 16) lọt: chặt hơn thì che câu văn ("fix token: expiry").
- `scripts/context.py` — câu có nháy lẻ bị che lố (`password: "x, see "docs" ok`): miễn thì lọt bí mật (`Set password="my secret pass".`), xem #19.
