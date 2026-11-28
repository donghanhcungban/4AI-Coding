#!/usr/bin/env bash
# baseline-file: base-ai-coding
# SessionStart: nạp 4 mục của PROGRESS.md (tối đa 8 KB) để phiên sau "tiếp tục" đúng chỗ. Chỉ đọc, fail-open.
root="${CLAUDE_PROJECT_DIR:-.}"
[ -f "$root/PROGRESS.md" ] || exit 0
echo "== PROGRESS.md (tóm tắt, đọc AGENTS.md trước khi làm) =="
awk '/^## /{keep = ($0 ~ /Đang làm|Tiếp theo|Quyết định|Bàn giao/)} NR==1 || keep {print}' "$root/PROGRESS.md" | head -c 8192
echo
branch=$(git -C "$root" rev-parse --abbrev-ref HEAD 2>/dev/null) && echo "Nhánh: $branch"
git -C "$root" log -3 --oneline 2>/dev/null
exit 0
