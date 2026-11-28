#!/usr/bin/env bash
# baseline-file: base-ai-coding
# PostCompact: ghi nhận sự kiện nén (chỉ metadata, KHÔNG lưu bản tóm tắt) để xác minh checkpoint sau nén. LUÔN exit 0, fail-open.
root="${CLAUDE_PROJECT_DIR:-.}"
[ -f "$root/scripts/context.py" ] && python3 -I -B "$root/scripts/context.py" record compact-post --stdin >/dev/null 2>&1
exit 0
