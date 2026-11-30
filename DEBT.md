# DEBT.md — nợ review

> 🔴 không ghi nợ — sửa trước merge. Ngưỡng (AGENTS.md §2b): 10 🟡 hoặc 30 🟢 nợ mở → sửa toàn bộ nợ mở mọi mức trước việc mới.
> Một dòng mỗi nợ, bắt đầu đúng bằng `- 🟡` hoặc `- 🟢` để đếm: `grep -c '^- 🟢' DEBT.md`. Sửa xong thì xoá dòng.

## Nợ mở
- 🟢 `tests/test_context.py` (test_legacy_invalid_values…) — chưa khoá biên `schema_version = SCHEMA_VERSION + 1` · tái hiện: đổi `sv > SCHEMA_VERSION` thành `sv > SCHEMA_VERSION + 1` ở `scripts/context.py` thì test vẫn xanh (test dùng 99) · nguồn: review #22 vòng 2 · 2026-11-28
- 🟢 `docs/context-lifecycle.md:78`, `CHANGELOG.md:18` — câu gộp làm vế "schema mới hơn thì dừng (exit 2)" đọc như "không chặn ghi"/"về giá trị mẫu" · tái hiện: đọc câu · nguồn: review #22 vòng 2 · 2026-11-28
- 🟢 `AGENTS.md:44` — `reviewDecision` có thể rỗng khi ruleset không bắt duyệt (`required_approving_review_count: 0`) nên không bắt được REQUEST CHANGES; nên kiểm review mới nhất của từng người (`reviews`) · tái hiện: chưa kiểm được trên GitHub (nghi ngờ) · nguồn: review #22 vòng 2 · 2026-11-28

- 🟡 `.claude/hooks/codex-adapter.py:91` — `cd <thư mục> && apply_patch <<EOF` qua Bash: Codex áp patch theo `cwd/<thư mục>` nhưng adapter ghép `cwd + đường`, bỏ phần `cd` · tái hiện: Bash `cd secrets && apply_patch <<'EOF'` + Add File `k.txt` → cho qua (bật `BASELINE_EDIT_GUARD_ASK=1` + `cd .github/workflows` + `x.yml` cũng lọt); tên `.env` vẫn bị chặn vì guard so theo basename; sửa: bóc `cd <đường> &&` đứng trước `apply_patch`, không phân tích chắc được thì deny · nguồn: review #33 vòng 2 · 2026-11-30
- 🟢 `.claude/hooks/codex-adapter.py:47,91` — dòng 47: điều kiện `not raw.strip().startswith("***")` không bao giờ sai (code chết); dòng 91: mọi lệnh Bash chứa `"*** "` bị phân tích như patch nên `echo "*** Delete File: .env"` hoặc commit message chứa header đó bị deny nhầm (theo hướng an toàn) · tái hiện: Bash `echo "*** Delete File: .env"` · nguồn: review #33 vòng 2 · 2026-11-30

## Giới hạn đã chấp nhận (không tính nợ)
- `scripts/context.py` — `password: supersecret` (khoảng trắng, chữ thường < 16) lọt: chặt hơn thì che câu văn ("fix token: expiry").
- `scripts/context.py` — câu có nháy lẻ bị che lố (`password: "x, see "docs" ok`): miễn thì lọt bí mật (`Set password="my secret pass".`), xem #19.
