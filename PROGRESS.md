# PROGRESS.md — 4AI-Coding

> Cập nhật: 2026-11-28 · Nhánh: seeker/intelligent-ride-pmk5gs

## Đang làm
- PR nhỏ trả nợ review: AGENTS.md §5b + README mô tả đúng lớp hỏi pre-edit-guard (tắt mặc định); `git-hooks/commit-msg` dự phòng `wc -m` khi thiếu python3. PR #2 đã squash merge (9203abd), #1 đã đóng.

## Tiếp theo
1. (người làm) Xoá nhánh từ xa `feat/agents-ci-quality`, `feat/baseline-extras` trên GitHub — guard chặn xoá nhánh từ xa có chủ đích.
2. GitHub (người làm): import `.github/rulesets/main.json` khi `quality`, `pr-title`, `gitleaks` xanh trên main; tắt auto-merge; chỉ squash; bật secret scanning + push protection.
3. (tuỳ chọn) Luật đọc bí mật của `pre-bash-guard` chặn nhầm lệnh chỉ nhắc tên file env (vd. `grep` trong `.gitignore`, `tar --exclude`, cả văn bản trong heredoc) — nới có kèm test.
4. Ruff 0.16 mặc định báo 9 lỗi có sẵn (BLE001, SIM115, PLW1510) — quyết định có đưa ruff vào `gate.sh` không.

## Quyết định
- 2026-11-28 Chỉ lấy phần cơ bản, bỏ engine `xt.py`/guard lớn; guard viết lại gọn, chỉ dùng thư viện chuẩn.
- 2026-11-28 Tên bộ nền tảng: Baseline, tiền tố biến `BASELINE_` (đọc dự phòng `BASE_MAIN_BRANCH`).
- 2026-11-28 Một cổng `scripts/gate.sh` cho cả cục bộ và CI; dự án đích thêm lệnh vào `project_checks`.
- 2026-11-28 (người dùng yêu cầu) Cho phép mọi Bash + thao tác file trong repo không hỏi; hàng rào còn lại: `permissions.deny`, `pre-bash-guard` (lệnh cấm, đọc/chép bí mật), `pre-edit-guard` deny ghi bí mật. Lớp HỎI của `pre-edit-guard` (CI/hook/quyền, migration, làm yếu test) TẮT theo yêu cầu; bật lại: `BASELINE_EDIT_GUARD_ASK=1`. Hệ quả: lỗ của guard không còn người duyệt chặn — CI + review là lớp cuối. `install.sh` chép quyền này sang dự án đích.
- 2026-11-28 Guard chặn `git reset --hard` và `git clean -f` (mất việc chưa commit) — nới nếu quá phiền, ghi lý do.
- 2026-11-28 Đã xác minh trên code.claude.com/docs: `autoCompactWindow`, `CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH`, frontmatter `maxTurns`/`effort`, stdout PreCompact đều hợp lệ.

## Bàn giao phiên
- Commit cuối trên nhánh chính: xem `git log -1 origin/main` · Đang chặn: không · Câu hỏi cần người: ruleset (mục 2), ruff (mục 4)
