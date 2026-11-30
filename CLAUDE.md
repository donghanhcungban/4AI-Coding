# CLAUDE.md

@AGENTS.md

## Riêng cho Claude Code
- Hook (`.claude/settings.json`): SessionStart nạp `PROGRESS.md`; PreToolUse Bash chạy `pre-bash-guard.py` chặn lệnh không đảo ngược (force-push, đẩy thẳng main, `--no-verify`, auto-merge, `sudo`, `rm -rf /`). Bị chặn là kết luận (AGENTS.md §2).
- `autoCompactWindow` 400000 và `CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH=1` đã đặt trong settings.
- Việc lớn: bắt đầu ở Plan Mode (`claude --permission-mode plan` hoặc `Shift+Tab`), duyệt kế hoạch rồi mới sửa.
- Hook thêm: PreToolUse Edit/Write chạy `pre-edit-guard.py`; PreCompact in chỉ dẫn giữ trạng thái + flush checkpoint (`pre-compact.sh`); PostCompact ghi sự kiện nén (`post-compact.sh`); cả hai luôn exit 0. Vòng đời context: AGENTS.md §6b.
- Hook thêm: PreToolUse `mcp__.*[Mm]erge.*` chạy `pre-mcp-guard.py` (chặn bật auto-merge, merge PR/MR thiếu `expectedHeadSha`; chỉ nhận diện tên tool đã biết); SubagentStop chạy `subagent-stop.py` (báo cáo `executor*` thiếu lệnh + exit code → bắt làm tiếp một lần).
- Codex dùng chung guard qua `codex-adapter.py` (`.codex/hooks.json` sinh bởi `scripts/sync_codex.py`).
- Skill: xem AGENTS.md §5b. Subagent: 8 agent trong `.claude/agents/`.
- Chạy headless trong CI: **không** dùng `--bare` (mất hook/skill/CLAUDE.md).
