# Changelog

Theo [Keep a Changelog](https://keepachangelog.com/vi/1.1.0/); phiên bản theo [SemVer](https://semver.org/lang/vi/).
Lịch sử chi tiết: `git log`. PROGRESS.md chỉ giữ trạng thái hiện tại.

## [Chưa phát hành]
### Thêm
- Nền tảng Baseline: AGENTS/CLAUDE, hook SessionStart/PreToolUse/PreCompact, subagent, skill, mẫu tài liệu, ADR.
- CI: `quality` (qua `scripts/gate.sh`), `pr-title`, `gitleaks`; Dependabot cho GitHub Actions.
- `scripts/gate.sh`: một cổng dùng chung cho cục bộ và CI.

### Sửa
- `pre-bash-guard`: chặn refspec `+x`/`refs/heads/main`, `commit -n`, `-c core.hooksPath`, `reset --hard`,
  `clean -f`, curl|python, đọc `.env` qua shell; không chặn nhầm chữ trong `-m "…"`/heredoc/echo.
- `pre-edit-guard`: kiểm MultiEdit và Write ghi đè file test; cho phép `.env.example`.
- `install.sh`: chép docs cốt lõi, `gate.sh`, `git-hooks/`; tạo PROGRESS trống; CI ở dự án đích không còn đỏ.
