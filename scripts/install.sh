#!/usr/bin/env bash
# Cài base4Claude vào một dự án: chép-nếu-chưa-có, không ghi đè. Dùng: install.sh <dự-án> [--plan]
set -euo pipefail
src="$(cd "$(dirname "$0")/.." && pwd)"
dst="${1:?dùng: install.sh <thư-mục-dự-án> [--plan]}"; plan="${2:-}"
[ -d "$dst" ] || { echo "không có thư mục $dst" >&2; exit 2; }
dst="$(cd "$dst" && pwd)"
files=(AGENTS.md CLAUDE.md PROGRESS.md
  .claude/settings.json .claude/hooks/session-start.sh .claude/hooks/pre-bash-guard.py
  .claude/agents/explore.md .claude/agents/executor.md .claude/agents/reviewer.md
  .claude/skills/handover/SKILL.md .claude/skills/review/SKILL.md
  scripts/jobs.py .github/rulesets/main.json .github/PULL_REQUEST_TEMPLATE.md)
for f in "${files[@]}"; do
  if [ -e "$dst/$f" ]; then echo "giữ nguyên : $f"; continue; fi
  echo "chép       : $f"
  [ "$plan" = "--plan" ] && continue
  mkdir -p "$(dirname "$dst/$f")"; cp -p "$src/$f" "$dst/$f"
done
# git hook: chỉ cài khi dự án là repo git và chưa có hook riêng
if git -C "$dst" rev-parse --git-dir >/dev/null 2>&1; then
  hd="$(git -C "$dst" rev-parse --git-path hooks)"; case "$hd" in /*) ;; *) hd="$dst/$hd";; esac
  for h in commit-msg pre-push; do
    if [ -e "$hd/$h" ]; then echo "giữ hook   : $h (đã có)"; continue; fi
    echo "cài hook   : $h"
    [ "$plan" = "--plan" ] && continue
    mkdir -p "$hd"; cp "$src/git-hooks/$h" "$hd/$h"; chmod +x "$hd/$h"
  done
fi
echo "Xong. Việc kế: điền mục Lệnh trong AGENTS.md; import .github/rulesets/main.json — xem docs/cai-dat.md"
