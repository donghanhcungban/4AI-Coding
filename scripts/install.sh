#!/usr/bin/env bash
# baseline-file: base-ai-coding
# Cài Base-AI-Coding vào một dự án: chép-nếu-chưa-có, không ghi đè. Dùng: install.sh <dự-án> [--plan]
set -euo pipefail
src="$(cd "$(dirname "$0")/.." && pwd)"
dst="${1:?dùng: install.sh <thư-mục-dự-án> [--plan]}"; plan="${2:-}"
[ -d "$dst" ] || { echo "không có thư mục $dst" >&2; exit 2; }
dst="$(cd "$dst" && pwd)"
files=(AGENTS.md CLAUDE.md .gitattributes
  .claude/settings.json .claude/hooks/session-start.sh .claude/hooks/pre-bash-guard.py .claude/hooks/pre-edit-guard.py .claude/hooks/pre-compact.sh .claude/hooks/post-compact.sh .claude/context-policy.json
  .claude/agents/explore.md .claude/agents/executor.md .claude/agents/reviewer.md
  .claude/agents/researcher.md .claude/agents/executor-mech.md .claude/agents/executor-deep.md .claude/agents/reviewer-alt.md .claude/agents/acceptance-author.md
  .claude/skills/handover/SKILL.md .claude/skills/review/SKILL.md
  .claude/skills/debug/SKILL.md .claude/skills/tdd/SKILL.md .claude/skills/research/SKILL.md .claude/skills/adr/SKILL.md
  .claude/skills/gate/SKILL.md .claude/skills/incident/SKILL.md .claude/skills/upgrade/SKILL.md .claude/skills/migrate-db/SKILL.md
  git-hooks/commit-msg git-hooks/pre-push scripts/jobs.py scripts/context.py scripts/gate.sh .github/rulesets/main.json .github/PULL_REQUEST_TEMPLATE.md .github/workflows/ci.yml .github/workflows/pr-title.yml .github/workflows/secret-scan.yml .github/lint/requirements.txt .github/dependabot.yml
  docs/cai-dat.md docs/toi-uu-token.md docs/git-merge.md docs/dieu-phoi.md docs/phan-bo-tai-nguyen.md
  docs/nguyen-tac.md docs/context-lifecycle.md docs/templates/PLAN.md docs/templates/SPEC.md docs/templates/POST-MORTEM.md docs/templates/RUNBOOK.md docs/adr/0000-mau.md)
for f in "${files[@]}"; do
  if [ -e "$dst/$f" ]; then echo "giữ nguyên : $f"; continue; fi
  if [ "$f" = .github/dependabot.yml ] && [ -e "$dst/.github/dependabot.yaml" ]; then
    echo "giữ nguyên : .github/dependabot.yaml (không chép $f)"; continue
  fi
  echo "chép       : $f"
  [ "$plan" = "--plan" ] && continue
  mkdir -p "$(dirname "$dst/$f")"; cp -p "$src/$f" "$dst/$f"
done
# DEBT.md: sổ nợ review trống cho dự án đích (AGENTS.md §2b)
if [ -e "$dst/DEBT.md" ]; then echo "giữ nguyên : DEBT.md"
else
  echo "tạo mới    : DEBT.md"
  [ "$plan" = "--plan" ] || printf '%s\n' "# DEBT.md — nợ review" "" \
    "> 🔴 không ghi nợ — sửa trước merge. Ngưỡng (AGENTS.md §2b): 10 🟡 hoặc 30 🟢 nợ mở → sửa toàn bộ nợ mở mọi mức trước việc mới." \
    "> Một dòng mỗi nợ, bắt đầu đúng bằng \`- 🟡\` hoặc \`- 🟢\` để đếm: \`grep -c '^- 🟢' DEBT.md\`. Sửa xong thì xoá dòng." "" \
    "## Nợ mở" "" "## Giới hạn đã chấp nhận (không tính nợ)" > "$dst/DEBT.md"
fi
# PROGRESS.md: tạo bản trống cho dự án đích (không chép trạng thái của repo nguồn)
if [ -e "$dst/PROGRESS.md" ]; then echo "giữ nguyên : PROGRESS.md"
else
  echo "tạo mới    : PROGRESS.md"
  [ "$plan" = "--plan" ] || cat > "$dst/PROGRESS.md" <<EOF
# PROGRESS.md — $(basename "$dst")

> Cập nhật: $(date +%F) · Nhánh: $(git -C "$dst" symbolic-ref --short HEAD 2>/dev/null || echo "?")

## Đang làm
- Vừa cài Baseline; chưa có việc.

## Tiếp theo
1. Điền mục **Lệnh** trong \`AGENTS.md\` và hàm \`project_checks\` trong \`scripts/gate.sh\`.
2. Import \`.github/rulesets/main.json\` sau khi CI \`quality\` xanh trên một PR.

## Quyết định
- $(date +%F) Cài Baseline từ Base-AI-Coding.

## Bàn giao phiên
- Commit cuối trên nhánh chính: xem \`git log -1\` · Đang chặn: không · Câu hỏi cần người: không
EOF
fi
# Dấu hiệu dự án đích: gate.sh nới luật (maxTurns chỉ cảnh báo, file trùng tên được bỏ qua) chỉ khi có file này.
if [ -e "$dst/.baseline-installed" ]; then echo "giữ nguyên : .baseline-installed"
else
  echo "tạo mới    : .baseline-installed"
  [ "$plan" = "--plan" ] || echo "Cài từ Base-AI-Coding. gate.sh nới luật cho file riêng của dự án khi có file này; đừng xoá." > "$dst/.baseline-installed"
fi
# git hook: chỉ cài khi dự án là repo git và chưa có hook riêng. Có core.hooksPath (cục bộ hoặc TOÀN CỤC) thì
# không đụng: thư mục đó có thể dùng chung cho mọi repo của người dùng.
if hp="$(git -C "$dst" config core.hooksPath 2>/dev/null)"; then
  echo "bỏ qua hook: core.hooksPath=$hp đã đặt — dùng hook của Baseline: git config core.hooksPath git-hooks"
elif git -C "$dst" rev-parse --git-dir >/dev/null 2>&1; then
  hd="$(git -C "$dst" rev-parse --git-path hooks)"; case "$hd" in /*) ;; *) hd="$dst/$hd";; esac
  for h in commit-msg pre-push; do
    if [ -e "$hd/$h" ]; then echo "giữ hook   : $h (đã có)"; continue; fi
    echo "cài hook   : $h"
    [ "$plan" = "--plan" ] && continue
    mkdir -p "$hd"; cp "$src/git-hooks/$h" "$hd/$h"; chmod +x "$hd/$h"
  done
fi
echo "Xong. Việc kế: điền mục Lệnh trong AGENTS.md; import .github/rulesets/main.json — xem docs/cai-dat.md"
