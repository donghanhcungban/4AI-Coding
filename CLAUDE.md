# CLAUDE.md

@AGENTS.md

## Riêng cho Claude Code
- Hook (`.claude/settings.json`): SessionStart nạp `PROGRESS.md`; PreToolUse Bash chạy `pre-bash-guard.py` chặn lệnh không đảo ngược (force-push, đẩy thẳng main, `--no-verify`, auto-merge, `sudo`, `rm -rf /`). Bị chặn là kết luận (AGENTS.md §2).
- `autoCompactWindow` 400000 và `CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH=1` đã đặt trong settings.
- Việc lớn: bắt đầu ở Plan Mode (`claude --permission-mode plan` hoặc `Shift+Tab`), duyệt kế hoạch rồi mới sửa.
- Skill: `/handover` (bàn giao phiên), `/review` (rà diff độc lập). Subagent: `explore`, `executor`, `reviewer` (`.claude/agents/`).
- Chạy headless trong CI: **không** dùng `--bare` (mất hook/skill/CLAUDE.md).
