#!/usr/bin/env bash
# baseline-file: base-ai-coding
# Cài Base-AI-Coding vào một dự án: chép-nếu-chưa-có, không ghi đè. Dùng: install.sh <dự-án> [--plan]
set -euo pipefail
src="$(CDPATH='' cd -- "$(dirname "$0")/.." && pwd -P)"
if [ "$#" -lt 1 ] || [ "$#" -gt 2 ] || { [ "$#" -eq 2 ] && [ "$2" != "--plan" ]; }; then
  echo "dùng: install.sh <thư-mục-dự-án> [--plan]" >&2
  exit 2
fi
dst="$1"
plan="${2:-}"
[ -d "$dst" ] || { echo "không có thư mục $dst" >&2; exit 2; }
case "$dst" in /*) ;; *) dst="./$dst";; esac
dst="$(CDPATH='' cd -- "$dst" && pwd -P)"
if [ "$dst" = "$src" ]; then
  echo "chọn dự án đích khác checkout Base-AI-Coding" >&2
  exit 2
fi
files=()
while read -r -a group; do files+=("${group[@]}"); done <<'FILES'
  AGENTS.md CLAUDE.md GEMINI.md .gitattributes .gitignore
  .claude/settings.json .codex/hooks.json
  .claude/hooks/pre-bash-guard.py .claude/hooks/pre-edit-guard.py .claude/hooks/pre-mcp-guard.py .claude/hooks/codex-adapter.py
  git-hooks/commit-msg git-hooks/pre-push scripts/check_claude_hooks.py scripts/gate.sh scripts/token_usage.py
  .github/rulesets/main.json .github/workflows/ci.yml .github/workflows/pr-title.yml .github/workflows/secret-scan.yml .github/lint/requirements.txt
  docs/cai-dat.md docs/git-merge.md docs/phien-dai.md docs/dieu-phoi.md
FILES

# Kiểm tra thư mục cha trước khi ghi, kể cả ở chế độ --plan.
for f in "${files[@]}" PROGRESS.md .baseline-installed; do
  if { [ -e "$dst/$f" ] || [ -L "$dst/$f" ]; } && [ ! -f "$dst/$f" ]; then
    echo "không thể cài: $f phải là tệp thường" >&2
    exit 2
  fi
  parent="$f"
  while [[ "$parent" == */* ]]; do
    parent="${parent%/*}"
    if [ -L "$dst/$parent" ] || { [ -e "$dst/$parent" ] && [ ! -d "$dst/$parent" ]; }; then
      echo "không thể cài: $parent phải là thư mục thật trong dự án" >&2
      exit 2
    fi
  done
done

checker=scripts/check_claude_hooks.py
if [ -e "$dst/$checker" ] || [ -L "$dst/$checker" ]; then
  if ! cmp -s "$src/$checker" "$dst/$checker"; then
    echo "⚠ $checker đã có nội dung khác. Đối chiếu và tích hợp trình kiểm tra trước khi chạy gate config." >&2
  fi
fi
for f in "${files[@]}"; do
  if [ -e "$dst/$f" ] || [ -L "$dst/$f" ]; then echo "giữ nguyên : $f"; continue; fi
  echo "chép       : $f"
  [ "$plan" = "--plan" ] && continue
  if [[ "$f" == */* && ! -d "$dst/${f%/*}" ]]; then
    mkdir -p "$dst/${f%/*}"
  fi
  cp -p "$src/$f" "$dst/$f"
done
hook_args=()
if [ "$plan" = "--plan" ]; then hook_args+=(--plan-source "$src"); fi
if ! python3 "$src/$checker" "$dst" "${hook_args[@]}"; then
  echo "⚠ kiểm tra cấu hình hook chưa hoàn tất. Xem docs/cai-dat.md." >&2
fi
if [ -e "$dst/PROGRESS.md" ] || [ -L "$dst/PROGRESS.md" ]; then
  echo "giữ nguyên : PROGRESS.md"
else
  echo "tạo mới    : PROGRESS.md"
  if [ "$plan" != "--plan" ]; then
    printf '%s\n' '# Bàn giao' '' 'Mục tiêu và tiêu chí hoàn tất, kết quả kiểm gần nhất, bước tiếp theo và trở ngại.' > "$dst/PROGRESS.md"
  fi
fi
if [ -e "$dst/.baseline-installed" ] || [ -L "$dst/.baseline-installed" ]; then
  echo "giữ nguyên : .baseline-installed"
else
  echo "tạo mới    : .baseline-installed"
  [ "$plan" = "--plan" ] || echo "Đánh dấu dự án đã cài Base-AI-Coding." > "$dst/.baseline-installed"
fi
# git hook: chỉ cài khi dự án là repo git và chưa có hook riêng. Có core.hooksPath (cục bộ hoặc TOÀN CỤC) thì
# không đụng: thư mục đó có thể dùng chung cho mọi repo của người dùng.
if top="$(git -C "$dst" rev-parse --show-toplevel 2>/dev/null)" && [ "$top" = "$dst" ]; then
  if git -C "$dst" config --get core.hooksPath >/dev/null 2>&1; then
    echo "bỏ qua hook: core.hooksPath đã đặt. Tích hợp commit-msg và pre-push vào cơ chế hiện tại."
    git -C "$dst" config --show-origin --get core.hooksPath
    git -C "$dst" rev-parse --git-path hooks
  elif [ "$(git -C "$dst" rev-parse --git-dir)" != "$(git -C "$dst" rev-parse --git-common-dir)" ]; then
    echo "bỏ qua hook: linked worktree dùng chung thư mục hook."
  else
    hd="$(git -C "$dst" rev-parse --git-path hooks)"; case "$hd" in /*) ;; *) hd="$dst/$hd";; esac
    if [ -L "$hd" ]; then
      echo "bỏ qua hook: thư mục hook là liên kết. Xem docs/cai-dat.md để tích hợp."
    else
      for h in commit-msg pre-push; do
        if [ -e "$hd/$h" ] || [ -L "$hd/$h" ]; then
          echo "giữ hook   : $h (đã có). Đối chiếu và tích hợp Baseline nếu cần."
          continue
        fi
        if [ "$plan" = "--plan" ]; then echo "sẽ cài hook: $h"; continue; fi
        mkdir -p "$hd"
        cp -p "$src/git-hooks/$h" "$hd/$h"
        echo "đã cài hook: $h"
      done
    fi
  fi
fi
echo "Tiếp theo: điền project_checks trong scripts/gate.sh, kiểm hook và CI. Xem docs/cai-dat.md."
