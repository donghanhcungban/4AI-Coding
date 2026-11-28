# DEBT.md — nợ review

> 🔴 không ghi nợ — sửa trước merge. Ngưỡng (AGENTS.md §2b): 10 🟡 hoặc 30 🟢 nợ mở → sửa toàn bộ nợ mở mọi mức trước việc mới.
> Một dòng mỗi nợ, bắt đầu đúng bằng `- 🟡` hoặc `- 🟢` để đếm: `grep -c '^- 🟢' DEBT.md`. Sửa xong thì xoá dòng.

## Nợ mở

## Giới hạn đã chấp nhận (không tính nợ)
- `scripts/context.py` — `password: supersecret` (khoảng trắng, chữ thường < 16) lọt: chặt hơn thì che câu văn ("fix token: expiry").
- `scripts/context.py` — câu có nháy lẻ bị che lố (`password: "x, see "docs" ok`): miễn thì lọt bí mật (`Set password="my secret pass".`), xem #19.
