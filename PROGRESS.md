# PROGRESS.md — 4AI-Coding

> Cập nhật: 2026-11-28 · Nhánh: seeker/intelligent-ride-pmk5gs

## Đang làm
- PR: guard không chặn nhầm lệnh chỉ nêu tên file bí mật; test `commit-msg`; ruff vào `gate.sh lint` + job CI `lint`. Đã merge: #2 (9203abd), #3 (c29ae9d); #1 đã đóng; 2 nhánh cũ đã xoá.

## Tiếp theo
1. GitHub (người làm): import `.github/rulesets/main.json` khi `quality`, `pr-title`, `gitleaks` xanh trên main; tắt auto-merge; chỉ squash; bật secret scanning + push protection.
2. Nâng ruff: chỉ đổi `RUFF_VERSION` ở `.github/workflows/ci.yml` (luật mặc định đổi theo phiên bản — sửa lỗi mới cùng PR).

## Quyết định
- 2026-11-28 Chỉ lấy phần cơ bản, bỏ engine `xt.py`/guard lớn; guard viết lại gọn, chỉ dùng thư viện chuẩn.
- 2026-11-28 Tên bộ nền tảng: Baseline, tiền tố biến `BASELINE_` (đọc dự phòng `BASE_MAIN_BRANCH`).
- 2026-11-28 Một cổng `scripts/gate.sh` cho cả cục bộ và CI; dự án đích thêm lệnh vào `project_checks`.
- 2026-11-28 (người dùng yêu cầu) Cho phép mọi Bash + thao tác file trong repo không hỏi; hàng rào còn lại: `permissions.deny`, `pre-bash-guard` (lệnh cấm, đọc/chép bí mật), `pre-edit-guard` deny ghi bí mật. Lớp HỎI của `pre-edit-guard` (CI/hook/quyền, migration, làm yếu test) TẮT theo yêu cầu; bật lại: `BASELINE_EDIT_GUARD_ASK=1`. Hệ quả: lỗ của guard không còn người duyệt chặn — CI + review là lớp cuối. `install.sh` chép quyền này sang dự án đích.
- 2026-11-28 Guard chặn `git reset --hard` và `git clean -f` (mất việc chưa commit) — nới nếu quá phiền, ghi lý do.
- 2026-11-28 Đã xác minh trên code.claude.com/docs: `autoCompactWindow`, `CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH`, frontmatter `maxTurns`/`effort`, stdout PreCompact đều hợp lệ.
- 2026-11-28 Ruff luật mặc định, chỉ lint Python của Baseline (`.claude/hooks`, `scripts`, 3 file test của Baseline); CI ghim 0.16.9 và đỏ nếu thiếu ruff; cục bộ thiếu ruff thì cảnh báo. Lỗi có sẵn sửa thật, chỉ `noqa: BLE001` ở 2 chỗ fail-open có chủ đích của hook.
- 2026-11-28 Luật bí mật của guard bỏ qua token chỉ nêu tên: PATTERN đầu của grep/rg và giá trị LOẠI TRỪ (`--exclude`, `--exclude-dir`, glob `!x` của rg), chỉ với grep/rg/tar/rsync. `--include`/`--glob` dương chọn file để đọc nên vẫn chặn. Có `\` hoặc dấu tách trong nháy → so nguyên văn. Heredoc đưa vào trình thông dịch vẫn không kiểm được nội dung — `permissions.deny` mới là hàng rào chính.

## Bàn giao phiên
- Commit cuối trên nhánh chính: xem `git log -1 origin/main` · Đang chặn: không · Câu hỏi cần người: ruleset (mục 1)
